"""Market — orquestador del simulador.

Une order book, agentes, comisiones y métricas. Loop principal de simulación.

PERSONA A: extender con:
    - Comisiones diferenciadas (maker/taker fees).
    - Latencia entre acciones del mismo agente.
    - Auction periods al inicio/fin.
    - Halts cuando spread > umbral.

Ejecutable directamente para debugging: `python -m market_microstructure.engine.market`
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field

import numpy as np

from market_microstructure.agents.base import BaseAgent
from market_microstructure.engine.order_book import OrderBook
from market_microstructure.interfaces import (
    AgentAction,
    AgentPosition,
    EpisodeResult,
    MarketState,
    OrderType,
    Side,
    Trade,
)

logger = logging.getLogger(__name__)


@dataclass
class MarketConfig:
    """Configuración del mercado. Las elecciones aquí impactan la iteración 1."""
    n_steps: int = 1000
    tick_size: float = 0.01
    fee_rate: float = 0.0          # PERSONA A: subir esto si hay arbitrajes triviales
    max_inventory: int = 100       # restricción de inventario absoluto
    initial_cash: float = 10_000.0
    initial_mid_price: float = 100.0
    recent_trades_window: int = 20
    seed: int = 42


@dataclass
class MarketHistory:
    """Historial de la simulación para análisis posterior."""
    trade_prices: list[float] = field(default_factory=list)
    mid_prices: list[float] = field(default_factory=list)
    spreads: list[float] = field(default_factory=list)
    timestamps: list[int] = field(default_factory=list)


class Market:
    """Mercado discreto con agentes que actúan en cada paso."""

    def __init__(self, agents: list[BaseAgent], config: MarketConfig | None = None) -> None:
        self.config = config or MarketConfig()
        self.agents = {a.agent_id: a for a in agents}
        self.order_book = OrderBook(tick_size=self.config.tick_size)
        self.positions = {
            a.agent_id: AgentPosition(
                agent_id=a.agent_id,
                cash=self.config.initial_cash,
                inventory=0,
                realized_pnl=0.0,
            )
            for a in agents
        }
        self.history = MarketHistory()
        self.rng = np.random.default_rng(self.config.seed)
        self.t = 0
        self._last_trade_price: float | None = self.config.initial_mid_price
        self._recent_trade_prices: list[float] = []

    # ------------------------------------------------------------------ public

    def run(self) -> EpisodeResult:
        """Corre la simulación completa."""
        for _ in range(self.config.n_steps):
            self.step()
        return self._episode_result()

    def step(self) -> list[Trade]:
        """Un paso de mercado: cada agente toma una acción en orden aleatorio."""
        agent_order = list(self.agents.keys())
        self.rng.shuffle(agent_order)
        all_trades: list[Trade] = []

        state = self._observe()
        for agent_id in agent_order:
            agent = self.agents[agent_id]
            action = agent.act(state, self.positions[agent_id])
            trades = self._apply_action(agent_id, action)
            all_trades.extend(trades)
            # Refrescar estado entre agentes (mercado cambia con cada acción)
            state = self._observe()

        self._record_history()
        self.t += 1
        return all_trades

    # ----------------------------------------------------------------- helpers

    def _observe(self) -> MarketState:
        depth_bid = self.order_book.depth(Side.BUY)
        depth_ask = self.order_book.depth(Side.SELL)
        return MarketState(
            timestamp=self.t,
            best_bid=self.order_book.best_bid,
            best_ask=self.order_book.best_ask,
            bid_depth=depth_bid,
            ask_depth=depth_ask,
            last_trade_price=self._last_trade_price,
            recent_trade_prices=list(self._recent_trade_prices),
            last_trade_volume=0,
        )

    def _apply_action(self, agent_id: str, action: AgentAction) -> list[Trade]:
        position = self.positions[agent_id]

        if action.action_type == "noop":
            return []

        if action.action_type == "cancel":
            if action.order_id_to_cancel is not None:
                self.order_book.cancel(action.order_id_to_cancel)
                position.active_orders.pop(action.order_id_to_cancel, None)
            return []

        if action.action_type == "submit":
            # Restricción de inventario
            if not self._inventory_allows(agent_id, action):
                logger.debug(f"Agent {agent_id} blocked by inventory cap")
                return []

            order, trades = self.order_book.submit(
                agent_id=agent_id,
                side=action.side,  # type: ignore[arg-type]
                quantity=action.quantity,  # type: ignore[arg-type]
                price=action.price,
                order_type=action.order_type,
                timestamp=self.t,
            )

            if order.quantity > 0 and action.order_type == OrderType.LIMIT:
                position.active_orders[order.order_id] = order

            for trade in trades:
                self._settle_trade(trade)
            return trades

        raise ValueError(f"Tipo de acción desconocido: {action.action_type}")

    def _inventory_allows(self, agent_id: str, action: AgentAction) -> bool:
        if action.quantity is None or action.side is None:
            return True
        pos = self.positions[agent_id]
        delta = action.quantity if action.side == Side.BUY else -action.quantity
        new_inv = pos.inventory + delta
        return abs(new_inv) <= self.config.max_inventory

    def _settle_trade(self, trade: Trade) -> None:
        buyer = self.positions[trade.buy_agent_id]
        seller = self.positions[trade.sell_agent_id]
        gross = trade.price * trade.quantity
        fee = gross * self.config.fee_rate

        buyer.cash -= gross + fee
        buyer.inventory += trade.quantity
        seller.cash += gross - fee
        seller.inventory -= trade.quantity

        self._last_trade_price = trade.price
        self._recent_trade_prices.append(trade.price)
        if len(self._recent_trade_prices) > self.config.recent_trades_window:
            self._recent_trade_prices.pop(0)

    def _record_history(self) -> None:
        self.history.timestamps.append(self.t)
        if self.order_book.mid_price is not None:
            self.history.mid_prices.append(self.order_book.mid_price)
        if self.order_book.spread is not None:
            self.history.spreads.append(self.order_book.spread)
        if self._last_trade_price is not None:
            self.history.trade_prices.append(self._last_trade_price)

    def _episode_result(self) -> EpisodeResult:
        # Mark-to-market final
        final_mid = self.order_book.mid_price or self._last_trade_price
        agent_pnls = {}
        for aid, pos in self.positions.items():
            unrealized = pos.inventory * (final_mid or 0.0)
            agent_pnls[aid] = pos.cash + unrealized - self.config.initial_cash

        # Volatility realizada (log returns)
        prices = np.array(self.history.mid_prices)
        if len(prices) > 1:
            log_returns = np.diff(np.log(prices[prices > 0]))
            realized_vol = float(np.std(log_returns)) if len(log_returns) > 0 else 0.0
        else:
            realized_vol = 0.0

        avg_spread = float(np.mean(self.history.spreads)) if self.history.spreads else 0.0
        return EpisodeResult(
            agent_pnls=agent_pnls,
            n_trades=len(self.history.trade_prices),
            final_mid_price=final_mid,
            realized_volatility=realized_vol,
            average_spread=avg_spread,
        )


def main() -> None:
    """Demo: corre una simulación corta con noise traders."""
    from market_microstructure.agents.heuristic.noise import NoiseTrader

    logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
    agents = [NoiseTrader(agent_id=f"noise_{i}", seed=42 + i) for i in range(5)]
    market = Market(agents, MarketConfig(n_steps=500, seed=42))
    result = market.run()

    print("\n" + "=" * 60)
    print("DEMO — 500 pasos con 5 noise traders")
    print("=" * 60)
    print(f"Trades ejecutados:      {result.n_trades}")
    print(f"Precio mid final:       {result.final_mid_price}")
    print(f"Volatilidad realizada:  {result.realized_volatility:.4f}")
    print(f"Spread promedio:        {result.average_spread:.4f}")
    print("\nPnL por agente:")
    for aid, pnl in sorted(result.agent_pnls.items()):
        print(f"  {aid:20s}  ${pnl:>10.2f}")
    print("=" * 60)


if __name__ == "__main__":
    main()

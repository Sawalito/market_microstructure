"""Gymnasium environment wrapper.

PERSONA B: ITERAR sobre este archivo.

Iteración 2 (agente aprende a no operar):
    - Reward shaping: agregar componentes (PnL, inventory penalty, action penalty,
      liquidity provision bonus).
    - Curriculum: empezar con comisiones bajas, subirlas.
    - Action masking: forzar exploración de submit actions.

Iteración 3 (multi-agente inestable):
    - Self-play wrapper.
    - Population sampling.

Diseño actual:
    - Observation: vector de features fijo (mid, spread, position, recent returns).
    - Action: Discrete(5) — {noop, buy_limit, sell_limit, buy_market, sell_market}.
    - Reward: cambio en mark-to-market PnL del paso.
"""

from __future__ import annotations

import gymnasium as gym
import numpy as np
from gymnasium import spaces

from market_microstructure.agents.base import BaseAgent
from market_microstructure.engine.market import Market, MarketConfig
from market_microstructure.interfaces import (
    AgentAction,
    AgentPosition,
    MarketState,
    OrderType,
    Side,
)


class TradingEnv(gym.Env):
    """Gym wrapper donde el agente entrenable es un agente más en un mercado multi-agente.

    Convención:
        - El agente entrenable tiene agent_id = "rl_agent".
        - Los demás agentes (heurísticos) son parte del entorno.
    """

    metadata = {"render_modes": ["human", "ansi"]}

    DEFAULT_TRADE_QUANTITY = 1
    DEFAULT_PRICE_OFFSET = 0.05  # ticks alrededor del mid

    def __init__(
        self,
        background_agents: list[BaseAgent],
        market_config: MarketConfig | None = None,
        feature_window: int = 20,
        inventory_penalty: float = 0.01,  # PERSONA B: iterar este valor
        action_penalty: float = 0.0,
        render_mode: str | None = None,
    ) -> None:
        super().__init__()
        self.background_agents = background_agents
        self.market_config = market_config or MarketConfig()
        self.feature_window = feature_window
        self.inventory_penalty = inventory_penalty
        self.action_penalty = action_penalty
        self.render_mode = render_mode

        # Espacios
        self.action_space = spaces.Discrete(5)
        self.observation_space = spaces.Box(
            low=-np.inf, high=np.inf, shape=(8,), dtype=np.float32
        )

        self.market: Market | None = None
        self.rl_agent_id = "rl_agent"
        self._last_pnl = 0.0

    # ------------------------------------------------------------------ gym API

    def reset(
        self,
        seed: int | None = None,
        options: dict | None = None,
    ) -> tuple[np.ndarray, dict]:
        super().reset(seed=seed)
        if seed is not None:
            self.market_config.seed = seed

        # Crear placeholder agent que solo no-op; las acciones del RL agent llegan en step()
        from market_microstructure.agents.heuristic.noise import NoiseTrader
        placeholder = NoiseTrader(agent_id=self.rl_agent_id, p_action=0.0, seed=0)

        all_agents = self.background_agents + [placeholder]
        self.market = Market(all_agents, self.market_config)
        self._last_pnl = 0.0
        return self._observe(), {}

    def step(self, action: int) -> tuple[np.ndarray, float, bool, bool, dict]:
        assert self.market is not None
        agent_action = self._decode_action(action)

        # Aplicar la acción del agente RL primero
        self.market._apply_action(self.rl_agent_id, agent_action)

        # Luego correr el step normal (agentes del entorno actúan)
        self.market.step()

        # Calcular reward
        position = self.market.positions[self.rl_agent_id]
        current_pnl = self._mark_to_market(position)
        delta_pnl = current_pnl - self._last_pnl
        self._last_pnl = current_pnl

        reward = (
            delta_pnl
            - self.inventory_penalty * abs(position.inventory)
            - self.action_penalty * (1.0 if action != 0 else 0.0)
        )

        terminated = False
        truncated = self.market.t >= self.market_config.n_steps

        info = {
            "pnl": current_pnl,
            "inventory": position.inventory,
            "cash": position.cash,
        }
        return self._observe(), float(reward), terminated, truncated, info

    def render(self) -> None:
        if self.render_mode == "ansi" and self.market is not None:
            print(self.market.order_book)

    # ----------------------------------------------------------------- helpers

    def _observe(self) -> np.ndarray:
        """Construye el feature vector. PERSONA B: iterar sobre este."""
        assert self.market is not None
        state = self.market._observe()
        position = self.market.positions[self.rl_agent_id]

        mid = state.mid_price or self.market_config.initial_mid_price
        spread = state.spread or 0.0

        # Returns recientes
        prices = state.recent_trade_prices
        if len(prices) >= 5:
            ret_5 = (prices[-1] - prices[-5]) / prices[-5] if prices[-5] > 0 else 0.0
        else:
            ret_5 = 0.0

        # Imbalance del LOB
        bid_total = sum(state.bid_depth.values())
        ask_total = sum(state.ask_depth.values())
        imbalance = (bid_total - ask_total) / max(bid_total + ask_total, 1)

        normalized_inventory = position.inventory / max(self.market_config.max_inventory, 1)

        features = np.array(
            [
                mid / 100.0 - 1.0,            # mid normalizado
                spread,                        # spread bruto
                normalized_inventory,          # posición
                position.cash / self.market_config.initial_cash - 1.0,  # cash normalizado
                ret_5,                         # momentum reciente
                imbalance,                     # imbalance LOB
                float(bid_total),              # liquidez bid
                float(ask_total),              # liquidez ask
            ],
            dtype=np.float32,
        )
        return features

    def _decode_action(self, action: int) -> AgentAction:
        """Mapeo de Discrete(5) a AgentAction. PERSONA B: extender si cambia action space."""
        assert self.market is not None
        state = self.market._observe()
        mid = state.mid_price or self.market_config.initial_mid_price

        if action == 0:
            return AgentAction(action_type="noop")
        if action == 1:  # buy limit cerca del bid
            return AgentAction(
                action_type="submit",
                side=Side.BUY,
                quantity=self.DEFAULT_TRADE_QUANTITY,
                price=round(mid - self.DEFAULT_PRICE_OFFSET, 2),
                order_type=OrderType.LIMIT,
            )
        if action == 2:  # sell limit cerca del ask
            return AgentAction(
                action_type="submit",
                side=Side.SELL,
                quantity=self.DEFAULT_TRADE_QUANTITY,
                price=round(mid + self.DEFAULT_PRICE_OFFSET, 2),
                order_type=OrderType.LIMIT,
            )
        if action == 3:  # buy market
            return AgentAction(
                action_type="submit",
                side=Side.BUY,
                quantity=self.DEFAULT_TRADE_QUANTITY,
                price=None,
                order_type=OrderType.MARKET,
            )
        if action == 4:  # sell market
            return AgentAction(
                action_type="submit",
                side=Side.SELL,
                quantity=self.DEFAULT_TRADE_QUANTITY,
                price=None,
                order_type=OrderType.MARKET,
            )
        raise ValueError(f"Acción desconocida: {action}")

    def _mark_to_market(self, position: AgentPosition) -> float:
        assert self.market is not None
        mid = self.market.order_book.mid_price or self.market_config.initial_mid_price
        return position.cash + position.inventory * mid - self.market_config.initial_cash

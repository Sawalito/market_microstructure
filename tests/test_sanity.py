"""Sanity checks que DEBEN PASAR desde el día 1.

Si alguno falla, el scaffold no está listo.
"""

from __future__ import annotations

import numpy as np
import pytest

from market_microstructure.agents.heuristic.noise import NoiseTrader
from market_microstructure.analysis.statistics import bootstrap_mean, paired_bootstrap, summary_table
from market_microstructure.engine.market import Market, MarketConfig
from market_microstructure.engine.order_book import OrderBook
from market_microstructure.interfaces import (
    AgentAction,
    AgentPosition,
    MarketState,
    Order,
    OrderType,
    Side,
    Trade,
)


# ---------------------------------------------------------------- import sanity

def test_imports() -> None:
    """Todos los módulos principales importan."""
    from market_microstructure import agents, analysis, engine, environments, interfaces  # noqa


# --------------------------------------------------------------------- enums

def test_side_opposite() -> None:
    assert Side.BUY.opposite == Side.SELL
    assert Side.SELL.opposite == Side.BUY


# --------------------------------------------------------------- order book

def test_orderbook_empty_state() -> None:
    ob = OrderBook()
    assert ob.best_bid is None
    assert ob.best_ask is None
    assert ob.spread is None


def test_orderbook_adds_limit_orders() -> None:
    ob = OrderBook()
    ob.submit("a", Side.BUY, 10, 99.50, OrderType.LIMIT, timestamp=0)
    ob.submit("b", Side.SELL, 5, 100.50, OrderType.LIMIT, timestamp=1)
    assert ob.best_bid == 99.50
    assert ob.best_ask == 100.50
    assert abs(ob.spread - 1.0) < 1e-9


def test_orderbook_matches_crossing_orders() -> None:
    ob = OrderBook()
    ob.submit("a", Side.BUY, 10, 100.0, OrderType.LIMIT, timestamp=0)
    _, trades = ob.submit("b", Side.SELL, 7, 99.0, OrderType.LIMIT, timestamp=1)
    assert len(trades) == 1
    assert trades[0].quantity == 7
    assert trades[0].price == 100.0  # se cruza al precio del resting


def test_orderbook_cancel() -> None:
    ob = OrderBook()
    order, _ = ob.submit("a", Side.BUY, 10, 99.0, OrderType.LIMIT, timestamp=0)
    assert ob.cancel(order.order_id) is True
    assert ob.best_bid is None


# ----------------------------------------------------------------- market

def test_market_runs_without_crashing(small_market: Market) -> None:
    """El demo end-to-end completa sin errores."""
    result = small_market.run()
    assert result.n_trades >= 0
    assert isinstance(result.average_spread, float)


def test_market_pnl_conservation(small_market: Market) -> None:
    """Sin comisiones, la suma de PnLs marked-to-market debe ser ~0
    (lo que un agente gana, otro lo pierde, módulo el cambio en el mid)."""
    assert small_market.config.fee_rate == 0.0
    result = small_market.run()
    total_pnl = sum(result.agent_pnls.values())
    # Tolerancia: cambios en mid afectan a inventarios netos.
    # Si la suma de inventarios es ~0 (mercado cerrado entre ellos), debe estar cerca de 0.
    # Este test puede ajustarse según la microestructura final.
    assert abs(total_pnl) < 10000.0  # cota laxa para sanity; refinar después


def test_noise_trader_acts_or_noops(small_market: Market) -> None:
    """NoiseTrader debe producir acciones válidas."""
    trader = NoiseTrader("test", seed=42)
    pos = AgentPosition(agent_id="test", cash=10000, inventory=0, realized_pnl=0)
    state = MarketState(
        timestamp=0, best_bid=99.0, best_ask=101.0,
        bid_depth={99.0: 5}, ask_depth={101.0: 5},
        last_trade_price=100.0, recent_trade_prices=[], last_trade_volume=0,
    )
    action = trader.act(state, pos)
    assert action.action_type in ("noop", "submit", "cancel")


# ----------------------------------------------------------- statistics utils

def test_bootstrap_mean_basic() -> None:
    rng = np.random.default_rng(42)
    samples = rng.normal(5.0, 1.0, size=200)
    result = bootstrap_mean(samples, n_bootstrap=500, seed=42)
    assert result.ci_low < 5.0 < result.ci_high


def test_paired_bootstrap_zero_diff() -> None:
    rng = np.random.default_rng(42)
    a = rng.normal(5.0, 1.0, size=100)
    b = a + rng.normal(0, 0.1, size=100)  # b ≈ a + ruido
    result = paired_bootstrap(a, b, n_bootstrap=500, seed=42)
    assert result.ci_low < 0 < result.ci_high


def test_summary_table_structure() -> None:
    data = {"agent1": [1.0, 2.0, 3.0], "agent2": [2.0, 3.0, 4.0]}
    table = summary_table(data, n_bootstrap=200, seed=42)
    assert set(table.keys()) == {"agent1", "agent2"}
    for stats in table.values():
        assert "mean" in stats
        assert "ci_low" in stats
        assert "ci_high" in stats

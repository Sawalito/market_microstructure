"""Tests para agentes heurísticos (Persona A)."""

from __future__ import annotations

import pytest

from market_microstructure.agents.heuristic.market_maker import MarketMaker
from market_microstructure.agents.heuristic.mean_reversion import MeanReversionTrader
from market_microstructure.agents.heuristic.momentum import MomentumTrader
from market_microstructure.interfaces import AgentPosition, MarketState, Side


def _make_state(
    bid: float = 99.0,
    ask: float = 101.0,
    recent_prices: list[float] | None = None,
) -> MarketState:
    return MarketState(
        timestamp=0, best_bid=bid, best_ask=ask,
        bid_depth={bid: 5}, ask_depth={ask: 5},
        last_trade_price=100.0,
        recent_trade_prices=recent_prices or [100.0],
        last_trade_volume=0,
    )


def _make_position(inventory: int = 0) -> AgentPosition:
    return AgentPosition(agent_id="test", cash=10000, inventory=inventory, realized_pnl=0)


@pytest.mark.skip(reason="Persona A — implementar MarketMaker")
def test_market_maker_quotes_both_sides() -> None:
    mm = MarketMaker(agent_id="mm")
    action = mm.act(_make_state(), _make_position())
    # MM debería querer cotizar; al menos no devolver noop con LOB normal
    assert action.action_type == "submit"


@pytest.mark.skip(reason="Persona A — implementar MarketMaker con inventory skew")
def test_market_maker_skews_when_long() -> None:
    """Con inventario positivo, MM debería preferir vender (skew negativo)."""
    mm = MarketMaker(agent_id="mm", inventory_skew_intensity=0.1)
    action = mm.act(_make_state(), _make_position(inventory=50))
    # Esperamos que el side preferido sea SELL
    assert action.side == Side.SELL


@pytest.mark.skip(reason="Persona A — implementar MomentumTrader")
def test_momentum_trader_follows_uptrend() -> None:
    """Con precios en tendencia ascendente, momentum debe comprar."""
    rising_prices = [100.0 + 0.5 * i for i in range(30)]
    mt = MomentumTrader(agent_id="mt", threshold=0.001)
    action = mt.act(_make_state(recent_prices=rising_prices), _make_position())
    assert action.action_type == "submit"
    assert action.side == Side.BUY


@pytest.mark.skip(reason="Persona A — implementar MeanReversionTrader")
def test_mean_reversion_sells_above_reference() -> None:
    """Si el precio actual está muy por encima del mean reciente, vender."""
    stable_prices = [100.0] * 50
    state = _make_state(bid=104.0, ask=106.0, recent_prices=stable_prices)
    mr = MeanReversionTrader(agent_id="mr", deviation_threshold=2.0)
    action = mr.act(state, _make_position())
    assert action.action_type == "submit"
    assert action.side == Side.SELL

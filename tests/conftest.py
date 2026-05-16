"""Fixtures compartidos para tests."""

from __future__ import annotations

import pytest

from market_microstructure.agents.heuristic.noise import NoiseTrader
from market_microstructure.engine.market import Market, MarketConfig


@pytest.fixture
def small_market() -> Market:
    """Mercado pequeño con noise traders para tests de integración."""
    agents = [NoiseTrader(agent_id=f"noise_{i}", seed=42 + i) for i in range(3)]
    config = MarketConfig(n_steps=100, seed=42)
    return Market(agents, config)


@pytest.fixture
def empty_market_config() -> MarketConfig:
    return MarketConfig(n_steps=50, seed=42, fee_rate=0.0)

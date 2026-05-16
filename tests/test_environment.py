"""Tests para el gym environment y entrenamiento RL (Persona B)."""

from __future__ import annotations

import numpy as np
import pytest

from market_microstructure.agents.heuristic.noise import NoiseTrader
from market_microstructure.engine.market import MarketConfig
from market_microstructure.environments.gym_env import TradingEnv


def test_env_reset_returns_valid_observation() -> None:
    """Sanity check del wrapper gym."""
    bg = [NoiseTrader(agent_id=f"noise_{i}", seed=i) for i in range(3)]
    env = TradingEnv(background_agents=bg, market_config=MarketConfig(n_steps=50))
    obs, info = env.reset(seed=42)
    assert obs.shape == (8,)
    assert obs.dtype == np.float32
    assert isinstance(info, dict)


def test_env_step_returns_correct_shape() -> None:
    """Step debe respetar el API de gymnasium."""
    bg = [NoiseTrader(agent_id=f"noise_{i}", seed=i) for i in range(3)]
    env = TradingEnv(background_agents=bg, market_config=MarketConfig(n_steps=50))
    env.reset(seed=42)
    obs, reward, terminated, truncated, info = env.step(0)  # noop
    assert obs.shape == (8,)
    assert isinstance(reward, float)
    assert isinstance(terminated, bool)
    assert isinstance(truncated, bool)


def test_env_terminates_after_n_steps() -> None:
    """truncated=True después de n_steps."""
    bg = [NoiseTrader(agent_id=f"noise_{i}", seed=i) for i in range(2)]
    env = TradingEnv(background_agents=bg, market_config=MarketConfig(n_steps=10))
    env.reset(seed=42)
    truncated = False
    for _ in range(20):
        _, _, _, truncated, _ = env.step(0)
        if truncated:
            break
    assert truncated


@pytest.mark.skip(reason="Persona B — implementar entrenamiento PPO")
@pytest.mark.training
@pytest.mark.slow
def test_ppo_agent_beats_random() -> None:
    """Después de entrenamiento, PPO supera a un agente aleatorio (Iteración 2)."""
    raise NotImplementedError("Persona B — implementar test de superioridad sobre random")


@pytest.mark.skip(reason="Persona B — implementar self-play")
@pytest.mark.training
@pytest.mark.slow
def test_self_play_does_not_diverge() -> None:
    """Dos agentes RL en self-play no deben tener PnL que diverge a infinito (Iteración 3)."""
    raise NotImplementedError("Persona B — implementar test de estabilidad multi-agente")

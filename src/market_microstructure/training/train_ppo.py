"""Entrenamiento de agente RL con PPO.

PERSONA B — Implementar.

Iteración 2: agente debe aprender a no quedarse en noop.
    - Si después de 100k pasos solo elige noop, hay un problema de reward.
    - Soluciones: aumentar entropy coefficient, reward shaping, curriculum.

Iteración 3: introducir self-play.
    - Ver `self_play.py` para el wrapper.

Ejecutable: `python -m market_microstructure.training.train_ppo`
"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def train_ppo(
    total_timesteps: int = 100_000,
    n_background_noise_traders: int = 5,
    n_background_market_makers: int = 1,
    learning_rate: float = 3e-4,
    output_dir: str | Path = "checkpoints/",
    seed: int = 42,
) -> None:
    """Entrena PPO contra un panel de agentes heurísticos.

    Persona B — implementar usando stable_baselines3.PPO.
    Sugerencia: red pequeña (2 hidden layers, 64 units), batch size 64, gamma 0.99.
    """
    raise NotImplementedError("Persona B — implementar PPO training loop")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
    parser = argparse.ArgumentParser()
    parser.add_argument("--timesteps", type=int, default=100_000)
    parser.add_argument("--output", type=str, default="checkpoints/")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    train_ppo(
        total_timesteps=args.timesteps,
        output_dir=args.output,
        seed=args.seed,
    )


if __name__ == "__main__":
    main()

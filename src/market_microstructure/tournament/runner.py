"""Tournament infrastructure.

PERSONA C — Implementar.

Iteración 4: resultados no significativos.
    - Cada matchup debe correrse con n_seeds ≥ 10.
    - Reportar bootstrap CIs, no solo medias.
    - Paired comparisons cuando se compara con baseline común.

Esquemas de torneo:
    1. Round-robin: cada agente vs cada agente.
    2. Population mixing: todos los agentes en un mismo mercado.
    3. Elo: matchups dinámicos por rating.

Paralelización:
    - multiprocessing.Pool para correr matchups en paralelo (libera el cuello CPU).
"""

from __future__ import annotations

import argparse
import logging
from dataclasses import dataclass
from pathlib import Path

from market_microstructure.interfaces import EpisodeResult

logger = logging.getLogger(__name__)


@dataclass
class TournamentConfig:
    """Configuración de un torneo."""
    n_seeds: int = 10
    n_steps_per_episode: int = 1000
    n_parallel_workers: int = 4
    output_dir: Path = Path("results/")


@dataclass
class MatchupResult:
    """Resultado de un matchup con múltiples seeds."""
    agent_names: list[str]
    pnls_per_seed: dict[str, list[float]]
    metadata: dict


def run_round_robin(
    agent_factory_dict: dict[str, callable],
    config: TournamentConfig,
) -> list[MatchupResult]:
    """Round-robin: cada pareja de agentes corre n_seeds episodios.

    Parameters
    ----------
    agent_factory_dict : {nombre: callable que retorna una instancia nueva del agente}.
        Usar factories porque los agentes son stateful entre episodios.
    config : TournamentConfig.

    Returns
    -------
    Lista de MatchupResult.
    """
    raise NotImplementedError("Persona C — implementar round-robin")


def run_population_mix(
    agent_factories: list[callable],
    config: TournamentConfig,
) -> list[EpisodeResult]:
    """Todos los agentes en un mismo mercado. n_seeds repeticiones."""
    raise NotImplementedError("Persona C — implementar population mixing")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["round_robin", "population"], default="population")
    parser.add_argument("--n-seeds", type=int, default=10)
    parser.add_argument("--output", type=str, default="results/")
    args = parser.parse_args()

    raise NotImplementedError("Persona C — wire-up al main")


if __name__ == "__main__":
    main()

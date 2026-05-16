"""Tests para tournament infrastructure (Persona C)."""

from __future__ import annotations

import pytest


@pytest.mark.skip(reason="Persona C — implementar round-robin")
def test_round_robin_runs_all_matchups() -> None:
    """Round-robin debe correr cada par una vez por seed."""
    raise NotImplementedError("Persona C — implementar")


@pytest.mark.skip(reason="Persona C — implementar population mix")
def test_population_mix_runs() -> None:
    """Population mix produce un EpisodeResult por seed."""
    raise NotImplementedError("Persona C — implementar")


@pytest.mark.skip(reason="Persona C — implementar paralelización")
@pytest.mark.slow
def test_tournament_parallel_consistent_with_serial() -> None:
    """Resultado paralelo (con mismo seed por worker) debe coincidir con serial."""
    raise NotImplementedError("Persona C — implementar test de reproducibilidad")

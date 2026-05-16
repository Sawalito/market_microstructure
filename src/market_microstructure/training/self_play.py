"""Self-play infrastructure.

PERSONA B — Implementar (Iteración 3).

Esquemas a considerar:

1. Naive self-play: dos copias del agente entrenan simultáneamente.
   Problema: ciclo piedra-papel-tijera (rock-paper-scissors dynamics).

2. Frozen self-play: periódicamente congelas un snapshot y los nuevos
   entrenan contra él. Reduce inestabilidad.

3. League play (Vinyals 2019): mantienes un pool diverso de versiones;
   muestreo de oponentes. Más robusto pero costoso.

4. Fictitious self-play: agente entrena contra la mezcla histórica
   de sus propias estrategias.

Documentar cuál se eligió y por qué.
"""

from __future__ import annotations

from pathlib import Path


def train_self_play(
    total_iterations: int = 10,
    timesteps_per_iteration: int = 50_000,
    snapshot_interval: int = 2,
    output_dir: str | Path = "checkpoints/self_play/",
    seed: int = 42,
) -> None:
    """Entrena múltiples agentes en self-play con snapshots."""
    raise NotImplementedError("Persona B — implementar self-play loop")


class FrozenOpponentPool:
    """Pool de snapshots de agentes pasados para muestreo durante entrenamiento."""

    def __init__(self, max_size: int = 10) -> None:
        self.max_size = max_size
        self.snapshots: list[Path] = []

    def add(self, checkpoint_path: Path) -> None:
        raise NotImplementedError("Persona B — implementar")

    def sample(self) -> Path:
        """Muestrea un snapshot del pool (uniforme o weighted)."""
        raise NotImplementedError("Persona B — implementar sampling strategy")

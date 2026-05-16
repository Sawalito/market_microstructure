"""RL Agent — STUB. Persona B implementa.

Esta clase envuelve un agente entrenado de stable-baselines3 para que pueda
participar en el simulador como cualquier otro agente.

Estrategia:
    - El modelo SB3 (PPO o DQN) recibe un vector de features del MarketState.
    - Convierte la salida del modelo en una AgentAction.
    - El feature engineering es CRÍTICO y requiere iteración (Iteración 2).

PERSONA B:
    1. Definir feature vector a partir de MarketState (mid, spread, depth, momentum, position).
    2. Definir action space discreto o continuo.
    3. Implementar load_from_checkpoint para usar modelos entrenados.
    4. Implementar predict que mapee features -> AgentAction.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from market_microstructure.agents.base import BaseAgent
from market_microstructure.interfaces import AgentAction, AgentPosition, MarketState


class RLAgent(BaseAgent):
    """Agente envolvente para modelos entrenados de stable-baselines3."""

    def __init__(self, agent_id: str, checkpoint_path: str | Path | None = None, seed: int = 42) -> None:
        super().__init__(agent_id, seed)
        self.checkpoint_path = checkpoint_path
        self.model = None  # SB3 model, cargado vía load_from_checkpoint

    def load_from_checkpoint(self, path: str | Path) -> None:
        """Carga un modelo SB3 entrenado."""
        raise NotImplementedError("Persona B — implementar load_from_checkpoint")

    def featurize(self, state: MarketState, position: AgentPosition) -> np.ndarray:
        """Convierte MarketState + AgentPosition en un vector de features para el modelo.

        Sugerencia inicial (iterar):
            - normalized mid price
            - normalized spread
            - position normalizada por max_inventory
            - log return reciente (1, 5, 20 pasos)
            - imbalance del LOB (bid_depth - ask_depth) / total
        """
        raise NotImplementedError("Persona B — implementar featurize")

    def decode_action(self, model_action: int | np.ndarray, state: MarketState) -> AgentAction:
        """Convierte el output del modelo en una AgentAction válida."""
        raise NotImplementedError("Persona B — implementar decode_action")

    def act(self, state: MarketState, position: AgentPosition) -> AgentAction:
        """Predicción del modelo."""
        if self.model is None:
            raise RuntimeError(f"Modelo no cargado para {self.agent_id}. Llamar load_from_checkpoint primero.")
        features = self.featurize(state, position)
        model_action, _ = self.model.predict(features, deterministic=True)
        return self.decode_action(model_action, state)

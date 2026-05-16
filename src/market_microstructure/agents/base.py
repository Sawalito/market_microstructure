"""BaseAgent — interfaz común para heurísticos y agentes RL."""

from __future__ import annotations

from abc import ABC, abstractmethod

from market_microstructure.interfaces import AgentAction, AgentPosition, MarketState


class BaseAgent(ABC):
    """Todos los agentes implementan esta interfaz.

    Convención:
        - act() recibe el estado de mercado público y la posición privada del agente.
        - Retorna una sola AgentAction (puede ser noop).
        - No tiene acceso a posiciones u órdenes de otros agentes.
    """

    def __init__(self, agent_id: str, seed: int = 42) -> None:
        self.agent_id = agent_id
        self.seed = seed

    @abstractmethod
    def act(self, state: MarketState, position: AgentPosition) -> AgentAction:
        """Decide qué hacer dado el estado de mercado y mi posición."""
        ...

    def reset(self) -> None:
        """Hook opcional para resetear estado interno entre episodios."""
        pass

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(agent_id={self.agent_id!r})"

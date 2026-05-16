"""Momentum Trader — STUB. Persona A implementa.

Estrategia esperada:
    - Calcular momentum reciente (e.g., diferencia de medias móviles de precios).
    - Si momentum positivo y fuerte → comprar.
    - Si momentum negativo y fuerte → vender.
    - Si momentum débil → no operar.

Parámetros típicos:
    - short_window, long_window: ventanas de medias móviles.
    - threshold: cuánto debe ser el momentum para gatillar trade.
    - trade_quantity.
"""

from __future__ import annotations

from market_microstructure.agents.base import BaseAgent
from market_microstructure.interfaces import AgentAction, AgentPosition, MarketState


class MomentumTrader(BaseAgent):
    """Apuesta por continuación de tendencia reciente."""

    def __init__(
        self,
        agent_id: str,
        short_window: int = 5,
        long_window: int = 20,
        threshold: float = 0.005,
        trade_quantity: int = 3,
        seed: int = 42,
    ) -> None:
        super().__init__(agent_id, seed)
        self.short_window = short_window
        self.long_window = long_window
        self.threshold = threshold
        self.trade_quantity = trade_quantity

    def act(self, state: MarketState, position: AgentPosition) -> AgentAction:
        raise NotImplementedError("Persona A — implementar momentum trader")

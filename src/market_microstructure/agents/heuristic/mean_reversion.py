"""Mean Reversion Trader — STUB. Persona A implementa.

Estrategia esperada:
    - Mantener una estimación del "precio fundamental" (e.g., EMA de largo plazo).
    - Si precio actual >> fundamental → vender.
    - Si precio actual << fundamental → comprar.
    - Apostar por reversión a la media.

Parámetros típicos:
    - reference_window: ventana para estimar el precio fundamental.
    - deviation_threshold: desviación mínima para gatillar trade.
    - trade_quantity.
"""

from __future__ import annotations

from market_microstructure.agents.base import BaseAgent
from market_microstructure.interfaces import AgentAction, AgentPosition, MarketState


class MeanReversionTrader(BaseAgent):
    """Apuesta contra desviaciones grandes del precio fundamental."""

    def __init__(
        self,
        agent_id: str,
        reference_window: int = 50,
        deviation_threshold: float = 1.0,
        trade_quantity: int = 3,
        seed: int = 42,
    ) -> None:
        super().__init__(agent_id, seed)
        self.reference_window = reference_window
        self.deviation_threshold = deviation_threshold
        self.trade_quantity = trade_quantity

    def act(self, state: MarketState, position: AgentPosition) -> AgentAction:
        raise NotImplementedError("Persona A — implementar mean reversion trader")

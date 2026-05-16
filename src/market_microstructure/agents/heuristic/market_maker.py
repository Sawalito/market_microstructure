"""Market Maker — STUB. Persona A implementa.

Estrategia esperada:
    - Cotiza bid y ask con spread fijo o adaptativo alrededor del mid.
    - Gana del spread cuando ambas piernas se ejecutan.
    - Gestiona inventario: si acumula long, baja precios; si acumula short, los sube
      (esto se llama "inventory skew" o "skewing quotes").

Parámetros típicos:
    - spread_ticks: tamaño del spread cotizado (en ticks).
    - max_quote_qty: cantidad por cotización.
    - inventory_skew_intensity: cuánto mover precios por unidad de inventario.

Referencias:
    - Avellaneda & Stoikov (2008), "High-frequency trading in a limit order book".
    - Glosten & Milgrom (1985), "Bid, ask and transaction prices".
"""

from __future__ import annotations

from market_microstructure.agents.base import BaseAgent
from market_microstructure.interfaces import AgentAction, AgentPosition, MarketState


class MarketMaker(BaseAgent):
    """Provee liquidez en ambos lados del LOB."""

    def __init__(
        self,
        agent_id: str,
        spread_ticks: int = 4,
        quote_quantity: int = 5,
        inventory_skew_intensity: float = 0.05,
        seed: int = 42,
    ) -> None:
        super().__init__(agent_id, seed)
        self.spread_ticks = spread_ticks
        self.quote_quantity = quote_quantity
        self.inventory_skew_intensity = inventory_skew_intensity

    def act(self, state: MarketState, position: AgentPosition) -> AgentAction:
        raise NotImplementedError("Persona A — implementar market maker")

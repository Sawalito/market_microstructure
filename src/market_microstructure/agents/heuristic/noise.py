"""Noise Trader — actúa aleatoriamente. Provee liquidez de fondo.

IMPLEMENTADO. Persona A puede ajustar parámetros pero no es prioritario.
"""

from __future__ import annotations

import numpy as np

from market_microstructure.agents.base import BaseAgent
from market_microstructure.interfaces import (
    AgentAction,
    AgentPosition,
    MarketState,
    OrderType,
    Side,
)


class NoiseTrader(BaseAgent):
    """Decide acciones por proceso aleatorio simple.

    Lógica:
        - Con probabilidad `p_action` toma acción; si no, noop.
        - Si actúa: elige side aleatorio, precio cerca del mid, cantidad ~Uniform(1, max_qty).
    """

    def __init__(
        self,
        agent_id: str,
        p_action: float = 0.3,
        max_quantity: int = 5,
        price_std: float = 0.5,
        seed: int = 42,
    ) -> None:
        super().__init__(agent_id, seed)
        self.p_action = p_action
        self.max_quantity = max_quantity
        self.price_std = price_std
        self.rng = np.random.default_rng(seed)

    def act(self, state: MarketState, position: AgentPosition) -> AgentAction:
        if self.rng.random() > self.p_action:
            return AgentAction(action_type="noop")

        side = Side.BUY if self.rng.random() < 0.5 else Side.SELL

        # Anclar precio al mid si existe, si no a último trade
        anchor = state.mid_price if state.mid_price is not None else 100.0
        price_offset = self.rng.normal(0, self.price_std)
        price = anchor + price_offset
        price = max(0.01, round(price, 2))

        quantity = int(self.rng.integers(1, self.max_quantity + 1))

        return AgentAction(
            action_type="submit",
            side=side,
            quantity=quantity,
            price=price,
            order_type=OrderType.LIMIT,
        )

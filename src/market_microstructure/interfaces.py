"""Interfaces y dataclasses compartidas.

CONTRATO entre los tres módulos. No modificar sin acuerdo en daily standup.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Side(Enum):
    """Lado de una orden."""
    BUY = "buy"
    SELL = "sell"

    @property
    def opposite(self) -> "Side":
        return Side.SELL if self == Side.BUY else Side.BUY


class OrderType(Enum):
    """Tipos de orden soportados."""
    LIMIT = "limit"     # ejecutar al precio dado o mejor
    MARKET = "market"   # ejecutar al precio actual (puede no completar si no hay liquidez)


@dataclass
class Order:
    """Una orden enviada al order book."""
    order_id: int
    agent_id: str
    side: Side
    order_type: OrderType
    quantity: int
    price: float | None  # None para market orders
    timestamp: int

    def __post_init__(self) -> None:
        assert self.quantity > 0
        if self.order_type == OrderType.LIMIT:
            assert self.price is not None and self.price > 0


@dataclass
class Trade:
    """Ejecución registrada por el matching engine."""
    trade_id: int
    buy_order_id: int
    sell_order_id: int
    buy_agent_id: str
    sell_agent_id: str
    price: float
    quantity: int
    timestamp: int


@dataclass
class MarketState:
    """Snapshot del estado de mercado expuesto a los agentes.

    NO debe exponer información privada de otros agentes. Solo lo que sería
    público en un mercado real: order book, últimas trades, tiempo.
    """
    timestamp: int
    best_bid: float | None
    best_ask: float | None
    bid_depth: dict[float, int]      # {precio: cantidad agregada}
    ask_depth: dict[float, int]
    last_trade_price: float | None
    recent_trade_prices: list[float] # ventana móvil para features de momentum
    last_trade_volume: int

    @property
    def mid_price(self) -> float | None:
        if self.best_bid is None or self.best_ask is None:
            return self.last_trade_price
        return (self.best_bid + self.best_ask) / 2.0

    @property
    def spread(self) -> float | None:
        if self.best_bid is None or self.best_ask is None:
            return None
        return self.best_ask - self.best_bid


@dataclass
class AgentAction:
    """Acción que un agente puede tomar en un paso de mercado.

    Convención:
        - Para hacer nada: action_type=NOOP.
        - Para enviar orden: action_type=SUBMIT con side, quantity, price.
        - Para cancelar: action_type=CANCEL con order_id.
    """
    action_type: str           # "noop" | "submit" | "cancel"
    side: Side | None = None
    quantity: int | None = None
    price: float | None = None
    order_type: OrderType = OrderType.LIMIT
    order_id_to_cancel: int | None = None


@dataclass
class AgentPosition:
    """Posición actual de un agente (privada para el agente)."""
    agent_id: str
    cash: float
    inventory: int
    realized_pnl: float
    unrealized_pnl: float = 0.0
    active_orders: dict[int, Order] = field(default_factory=dict)

    @property
    def total_pnl(self) -> float:
        return self.realized_pnl + self.unrealized_pnl


@dataclass
class EpisodeResult:
    """Resultado agregado de un episodio para análisis posterior."""
    agent_pnls: dict[str, float]
    n_trades: int
    final_mid_price: float | None
    realized_volatility: float
    average_spread: float
    metadata: dict[str, Any] = field(default_factory=dict)

"""Limit Order Book — versión mínima funcional.

PERSONA A: extender y optimizar.
    - Vectorización con numpy para performance.
    - Estructuras de datos eficientes (sorted containers o heaps).
    - Cancelaciones masivas.
    - Stop orders, iceberg orders (opcionales).
    - Mejores métricas de microestructura.

Diseño actual (mínimo viable):
    - bids: dict[price -> deque[Order]] con prioridad precio-tiempo.
    - asks: idem para ventas.
    - Matching FIFO por nivel de precio.

Esta versión es CORRECTA pero LENTA para listas largas.
B y C la usan sin problema; A la optimiza durante la semana.
"""

from __future__ import annotations

from collections import defaultdict, deque
from typing import Iterable

from market_microstructure.interfaces import Order, OrderType, Side, Trade


class OrderBook:
    """Limit Order Book con prioridad precio-tiempo."""

    def __init__(self, tick_size: float = 0.01) -> None:
        self.tick_size = tick_size
        self._bids: dict[float, deque[Order]] = defaultdict(deque)
        self._asks: dict[float, deque[Order]] = defaultdict(deque)
        self._orders_by_id: dict[int, Order] = {}
        self._next_order_id = 1
        self._next_trade_id = 1

    # ------------------------------------------------------------------ queries

    @property
    def best_bid(self) -> float | None:
        return max(self._bids.keys()) if self._bids else None

    @property
    def best_ask(self) -> float | None:
        return min(self._asks.keys()) if self._asks else None

    @property
    def mid_price(self) -> float | None:
        if self.best_bid is None or self.best_ask is None:
            return None
        return (self.best_bid + self.best_ask) / 2.0

    @property
    def spread(self) -> float | None:
        if self.best_bid is None or self.best_ask is None:
            return None
        return self.best_ask - self.best_bid

    def depth(self, side: Side, levels: int = 5) -> dict[float, int]:
        """Profundidad agregada por nivel de precio."""
        book = self._bids if side == Side.BUY else self._asks
        sorted_prices = sorted(book.keys(), reverse=(side == Side.BUY))[:levels]
        return {p: sum(o.quantity for o in book[p]) for p in sorted_prices}

    # -------------------------------------------------------------- operations

    def submit(
        self,
        agent_id: str,
        side: Side,
        quantity: int,
        price: float | None,
        order_type: OrderType,
        timestamp: int,
    ) -> tuple[Order, list[Trade]]:
        """Envía una orden y retorna trades ejecutados.

        Para LIMIT: matchea contra contrapartes con precio compatible; resto se queda.
        Para MARKET: matchea hasta agotar liquidez disponible.
        """
        order = Order(
            order_id=self._next_order_id,
            agent_id=agent_id,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            timestamp=timestamp,
        )
        self._next_order_id += 1
        trades = self._match(order, timestamp)
        if order.quantity > 0 and order_type == OrderType.LIMIT:
            self._add_to_book(order)
            self._orders_by_id[order.order_id] = order
        return order, trades

    def cancel(self, order_id: int) -> bool:
        """Cancela una orden. Retorna True si la canceló."""
        if order_id not in self._orders_by_id:
            return False
        order = self._orders_by_id.pop(order_id)
        book = self._bids if order.side == Side.BUY else self._asks
        if order.price in book:
            try:
                book[order.price].remove(order)
                if not book[order.price]:
                    del book[order.price]
                return True
            except ValueError:
                return False
        return False

    # ---------------------------------------------------------------- matching

    def _match(self, incoming: Order, timestamp: int) -> list[Trade]:
        """Matchea la orden entrante contra el lado opuesto."""
        trades: list[Trade] = []
        opposite_book = self._asks if incoming.side == Side.BUY else self._bids

        while incoming.quantity > 0 and opposite_book:
            best_price = (
                min(opposite_book.keys()) if incoming.side == Side.BUY else max(opposite_book.keys())
            )

            # Verificar compatibilidad de precio
            if incoming.order_type == OrderType.LIMIT:
                assert incoming.price is not None
                if incoming.side == Side.BUY and best_price > incoming.price:
                    break
                if incoming.side == Side.SELL and best_price < incoming.price:
                    break

            level_queue = opposite_book[best_price]
            while level_queue and incoming.quantity > 0:
                resting = level_queue[0]
                qty = min(incoming.quantity, resting.quantity)

                buy_order = incoming if incoming.side == Side.BUY else resting
                sell_order = resting if incoming.side == Side.BUY else incoming

                trade = Trade(
                    trade_id=self._next_trade_id,
                    buy_order_id=buy_order.order_id,
                    sell_order_id=sell_order.order_id,
                    buy_agent_id=buy_order.agent_id,
                    sell_agent_id=sell_order.agent_id,
                    price=best_price,
                    quantity=qty,
                    timestamp=timestamp,
                )
                self._next_trade_id += 1
                trades.append(trade)

                incoming.quantity -= qty
                resting.quantity -= qty

                if resting.quantity == 0:
                    level_queue.popleft()
                    self._orders_by_id.pop(resting.order_id, None)

            if not level_queue:
                del opposite_book[best_price]

        return trades

    def _add_to_book(self, order: Order) -> None:
        book = self._bids if order.side == Side.BUY else self._asks
        assert order.price is not None
        book[order.price].append(order)

    # -------------------------------------------------------------- utilities

    def active_order_ids(self) -> Iterable[int]:
        return self._orders_by_id.keys()

    def __repr__(self) -> str:
        return (
            f"OrderBook(bid={self.best_bid}, ask={self.best_ask}, "
            f"spread={self.spread}, "
            f"n_orders={len(self._orders_by_id)})"
        )

"""Visualización de resultados.

PARCIALMENTE IMPLEMENTADO. Persona C extiende.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np


def plot_price_path(
    mid_prices: list[float],
    trade_prices: list[float] | None = None,
    title: str = "Price evolution",
    ax: plt.Axes | None = None,
) -> plt.Axes:
    """Evolución del precio mid y trades a lo largo del episodio."""
    if ax is None:
        _, ax = plt.subplots(figsize=(12, 5))
    ax.plot(mid_prices, label="Mid price", color="navy", linewidth=1.5)
    if trade_prices:
        ax.scatter(
            range(len(trade_prices)), trade_prices,
            color="crimson", s=8, alpha=0.4, label="Trades",
        )
    ax.set_xlabel("Time step")
    ax.set_ylabel("Price")
    ax.set_title(title)
    ax.legend()
    ax.grid(alpha=0.3)
    return ax


def plot_pnl_distribution(
    pnls_by_agent: dict[str, list[float]],
    title: str = "PnL distribution across seeds",
    ax: plt.Axes | None = None,
) -> plt.Axes:
    """Boxplot de PnL por agente. Muestra varianza entre seeds."""
    if ax is None:
        _, ax = plt.subplots(figsize=(10, 6))
    data = list(pnls_by_agent.values())
    labels = list(pnls_by_agent.keys())
    ax.boxplot(data, labels=labels, showmeans=True)
    ax.axhline(0, color="gray", linestyle="--", linewidth=1)
    ax.set_ylabel("PnL (USD)")
    ax.set_title(title)
    ax.grid(alpha=0.3, axis="y")
    plt.xticks(rotation=30, ha="right")
    return ax


def plot_learning_curve(
    rewards: list[float],
    window: int = 100,
    title: str = "Training reward",
    ax: plt.Axes | None = None,
) -> plt.Axes:
    """Curva de aprendizaje con media móvil."""
    if ax is None:
        _, ax = plt.subplots(figsize=(12, 5))
    rewards_arr = np.asarray(rewards)
    if len(rewards_arr) >= window:
        rolling = np.convolve(rewards_arr, np.ones(window) / window, mode="valid")
        ax.plot(rolling, color="navy", linewidth=2, label=f"Rolling mean (w={window})")
    ax.plot(rewards_arr, color="navy", alpha=0.2, label="Reward per episode")
    ax.set_xlabel("Episode")
    ax.set_ylabel("Reward")
    ax.set_title(title)
    ax.legend()
    ax.grid(alpha=0.3)
    return ax


def plot_action_distribution_by_state(
    actions: np.ndarray,
    states: np.ndarray,
    feature_idx: int,
    feature_name: str = "feature",
    title: str = "Action distribution by state",
    ax: plt.Axes | None = None,
) -> plt.Axes:
    """Cómo cambian las acciones del agente con el valor de una feature.

    PERSONA C — útil para interpretabilidad (Iteración 5).
    """
    if ax is None:
        _, ax = plt.subplots(figsize=(10, 6))
    feature_values = states[:, feature_idx]
    bins = np.quantile(feature_values, np.linspace(0, 1, 11))
    for action_id in np.unique(actions):
        mask = actions == action_id
        if mask.sum() == 0:
            continue
        ax.hist(
            feature_values[mask],
            bins=bins, alpha=0.5,
            label=f"Action {action_id}",
        )
    ax.set_xlabel(feature_name)
    ax.set_ylabel("Count")
    ax.set_title(title)
    ax.legend()
    ax.grid(alpha=0.3)
    return ax

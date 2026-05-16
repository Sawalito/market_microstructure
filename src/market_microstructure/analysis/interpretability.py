"""Interpretabilidad de políticas aprendidas.

PERSONA C — Implementar. Esto es CRÍTICO para la Iteración 5:
    "¿Qué aprendió realmente el agente?"

Técnicas a considerar:

1. Action distribution por bucket de feature:
   "Cuando inventario > 50, el agente vende el 80% del tiempo".

2. Ablations: entrenar con feature X removido y comparar performance.

3. Strategy fingerprint: matching de la política aprendida contra heurísticas
   conocidas (correlación de acciones por estado).

4. Trade analysis: tiempo entre trades, tamaño promedio, ratio buy/sell.

5. Saliency: gradiente del Q-value respecto a cada feature.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class StrategyFingerprint:
    """Caracterización cuantitativa de una política."""
    avg_trade_size: float
    buy_sell_ratio: float
    fraction_market_orders: float
    fraction_noop: float
    avg_inventory_held: float
    correlation_with_heuristics: dict[str, float]


def compute_strategy_fingerprint(
    actions: list[int],
    states: list,
    positions: list,
) -> StrategyFingerprint:
    """Caracteriza una política a partir de trazas observadas.

    Persona C — implementar.
    """
    raise NotImplementedError("Persona C — implementar strategy fingerprint")


def feature_ablation_study(
    base_agent,  # RLAgent entrenado
    env,         # TradingEnv
    feature_indices_to_ablate: list[int],
    n_episodes: int = 20,
) -> dict[str, float]:
    """Mide el efecto de "ablacionar" cada feature en performance.

    Idea: poner el valor de la feature a su mediana del training set y observar
    qué tanto baja la performance. Una feature importante → caída grande.
    """
    raise NotImplementedError("Persona C — implementar ablation study")


def policy_vs_heuristic_correlation(
    rl_actions: list[int],
    heuristic_actions: list[int],
) -> float:
    """Correlación entre las acciones del RL agent y un heurístico de referencia.

    Útil para responder: "¿el agente RL terminó comportándose como market maker?"
    """
    raise NotImplementedError("Persona C — implementar correlación de acciones")

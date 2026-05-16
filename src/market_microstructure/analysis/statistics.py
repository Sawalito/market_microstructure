"""Análisis estadístico con rigor.

PARTE IMPLEMENTADA. Persona C extiende según necesidades.

Esto resuelve la Iteración 4: medias no son suficientes; necesitamos
intervalos de confianza, comparaciones pareadas, p-values honestos.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class BootstrapResult:
    point_estimate: float
    ci_low: float
    ci_high: float
    n_bootstrap: int
    confidence_level: float

    def __repr__(self) -> str:
        return (
            f"{self.point_estimate:.4f} "
            f"({self.confidence_level*100:.0f}% CI: [{self.ci_low:.4f}, {self.ci_high:.4f}])"
        )


def bootstrap_mean(
    samples: np.ndarray | list[float],
    n_bootstrap: int = 1000,
    confidence: float = 0.95,
    seed: int = 42,
) -> BootstrapResult:
    """Bootstrap del estimador de la media con intervalo de confianza percentil."""
    samples_arr = np.asarray(samples, dtype=float)
    rng = np.random.default_rng(seed)
    n = len(samples_arr)
    means = np.empty(n_bootstrap)
    for i in range(n_bootstrap):
        resample = rng.choice(samples_arr, size=n, replace=True)
        means[i] = resample.mean()
    alpha = (1 - confidence) / 2
    return BootstrapResult(
        point_estimate=float(samples_arr.mean()),
        ci_low=float(np.quantile(means, alpha)),
        ci_high=float(np.quantile(means, 1 - alpha)),
        n_bootstrap=n_bootstrap,
        confidence_level=confidence,
    )


def paired_bootstrap(
    samples_a: np.ndarray | list[float],
    samples_b: np.ndarray | list[float],
    n_bootstrap: int = 1000,
    confidence: float = 0.95,
    seed: int = 42,
) -> BootstrapResult:
    """Bootstrap de la diferencia pareada.

    Asume samples_a[i] y samples_b[i] son matches por seed.
    Útil para comparar dos agentes en el mismo conjunto de seeds.
    """
    a = np.asarray(samples_a, dtype=float)
    b = np.asarray(samples_b, dtype=float)
    assert len(a) == len(b), "Paired bootstrap requiere mismo número de muestras"
    diffs = a - b
    return bootstrap_mean(diffs, n_bootstrap=n_bootstrap, confidence=confidence, seed=seed)


def cohens_d(a: np.ndarray | list[float], b: np.ndarray | list[float]) -> float:
    """Effect size de Cohen — magnitud de la diferencia normalizada por varianza pooled."""
    a, b = np.asarray(a), np.asarray(b)
    pooled_std = np.sqrt((np.var(a, ddof=1) + np.var(b, ddof=1)) / 2)
    if pooled_std == 0:
        return 0.0
    return float((a.mean() - b.mean()) / pooled_std)


def summary_table(
    results_by_agent: dict[str, list[float]],
    metric_name: str = "pnl",
    n_bootstrap: int = 1000,
    seed: int = 42,
) -> dict:
    """Tabla resumen con bootstrap CIs por agente.

    Returns
    -------
    dict: {agent: {mean, ci_low, ci_high, std, n_seeds}}
    """
    out = {}
    for agent_name, samples in results_by_agent.items():
        boot = bootstrap_mean(samples, n_bootstrap=n_bootstrap, seed=seed)
        out[agent_name] = {
            "metric": metric_name,
            "n_seeds": len(samples),
            "mean": boot.point_estimate,
            "std": float(np.std(samples, ddof=1)) if len(samples) > 1 else 0.0,
            "ci_low": boot.ci_low,
            "ci_high": boot.ci_high,
        }
    return out

# Market Microstructure — Multi-Agent Trading Simulator

Simulador de mercado financiero con order book limit donde agentes heurísticos y agentes RL compiten. Estudio de dinámicas emergentes: formación de precios, liquidez, especialización de estrategias.

**Entrega:** 21 de mayo de 2026
**Equipo:** 3 personas

---

## El proyecto NO es código, es iteración

Este scaffold te da el código inicial **funcional pero degenerado**. El proyecto consiste en descubrir empíricamente cómo falla y fixearlo. Esperan al menos 5 iteraciones:

1. Simulador permite arbitrajes triviales → ajustar microestructura
2. Agente RL aprende a no operar → reward shaping y curriculum
3. Multi-agente no converge → self-play, league play
4. Resultados no significativos → más seeds, bootstrap riguroso
5. Comportamiento ininterpretable → ablations y análisis de políticas

---

## Quick Start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
make test                          # debe mostrar: sanity PASSED, otros SKIPPED
make demo                          # corre una simulación con noise traders
```

---

## División

| Persona | Módulo | Trabajo |
|---------|--------|---------|
| A | `engine/`, `agents/heuristic/` | Order book performante, market maker, momentum, mean-reversion |
| B | `environments/`, `agents/learning/`, `training/` | Gym wrapper, agentes RL (PPO/DQN), self-play, league |
| C | `tournament/`, `analysis/` | Tournament infra, estadística rigurosa, interpretabilidad, reporte |

Interfaces en `src/market_microstructure/interfaces.py`. **No modificar sin acordar.**

---

## Estructura

```
market_microstructure/
├── src/market_microstructure/
│   ├── interfaces.py              # Contrato compartido (Order, Trade, AgentAction)
│   ├── engine/                    # Persona A
│   │   ├── order_book.py          # LOB (versión mínima funcional incluida)
│   │   └── market.py              # Loop de simulación
│   ├── agents/
│   │   ├── base.py                # Clase base de agente
│   │   ├── heuristic/             # Persona A (noise trader implementado)
│   │   └── learning/              # Persona B (stubs RL)
│   ├── environments/              # Persona B (gym wrapper mínimo incluido)
│   ├── training/                  # Persona B (stubs de entrenamiento)
│   ├── tournament/                # Persona C
│   ├── analysis/                  # Persona C (bootstrap + viz incluidos)
│   └── utils/                     # Compartido
├── tests/
├── experiments/                   # configs YAML
├── notebooks/
└── reports/
```

---

## Comandos

```bash
make install     # editable install + dev deps
make test        # pytest
make demo        # corre simulación corta con noise traders (sanity de la integración)
make train       # entrena un agente RL contra heurísticos
make tournament  # corre torneo entre agentes guardados
make lint        # ruff + black check
make format      # aplica formato
make clean       # limpia caches
```

---

## Checkpoints empíricos (no solo código)

| Día | Iteración | Criterio de "listo" |
|-----|-----------|---------------------|
| Sáb 16 | 1 | Noise traders generan precios estables; agente random tiene PnL ≈ 0 |
| Dom 17 | 2 | Agente RL entrena y supera a agente aleatorio (CI 95% no solapado) |
| Lun 18 | 3 | Dos agentes RL entrenan juntos sin diverger |
| Mar 19 | 4 | Bootstrap con n ≥ 10 seeds; resultados con p-value reportados |
| Mié 20 | 5 | Identificar al menos una estrategia emergente nombrable |
| Jue 21 | — | Reporte y entrega |

---

## Recursos

- **Sutton & Barto**, Reinforcement Learning, Ch.6 (TD), Ch.13 (Policy gradient)
- **Schulman et al. (2017)**, "Proximal Policy Optimization Algorithms"
- **Lanctot et al. (2017)**, "A Unified Game-Theoretic Approach to Multiagent RL"
- **Vinyals et al. (2019)**, "Grandmaster level in StarCraft II using multi-agent RL" — para league play
- **stable-baselines3** docs: https://stable-baselines3.readthedocs.io
- **Cont & Bouchaud (2000)**, "Herd behavior and aggregate fluctuations in financial markets" — microstructura
# market_microstructure

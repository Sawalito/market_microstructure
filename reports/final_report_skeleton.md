# Reporte Final — Market Microstructure Multi-Agent Simulator

**Equipo:** A, B, C
**Curso:** Foundations of AI
**Entrega:** 21 de mayo de 2026

---

## Resumen ejecutivo

(Tres oraciones — escribir al final)

---

## 1. Motivación y contexto

(Persona C)

- Por qué multi-agente: emergent dynamics, no estacionariedad, co-adaptación.
- Por qué microestructura financiera: testbed con métricas naturales y conexión con teoría.

---

## 2. Diseño del sistema

### 2.1 Microestructura del mercado (Persona A)

- Matching: prioridad precio-tiempo, FIFO.
- Comisiones, latencia, restricciones de inventario.
- Agentes heurísticos: MM, momentum, mean-reversion, noise.

### 2.2 Agentes RL (Persona B)

- Espacios de observación y acción.
- Reward function: PnL incremental + penalizaciones.
- Algoritmo: PPO.
- Curriculum y esquema multi-agente final.

### 2.3 Evaluación (Persona C)

- Round-robin con n=10 seeds.
- Bootstrap percentile CIs.
- Métricas: PnL, Sharpe, trade ratio, time-to-fill.

---

## 3. Las cinco iteraciones

### Iteración 1: Arbitrajes triviales

- Síntoma observado: ...
- Diagnóstico: ...
- Fix aplicado: ...

### Iteración 2: Agente aprende a no operar

- Síntoma observado: ...
- Hipótesis testeadas: ...
- Solución final: ...

### Iteración 3: Inestabilidad multi-agente

- Esquema final: ... (frozen self-play / league / otro)
- Justificación: ...

### Iteración 4: Significancia estadística

- n_seeds finales: ...
- CIs reportados: ...

### Iteración 5: Interpretabilidad

- Estrategia emergente identificada: ...
- Evidencia (ablations, correlaciones, fingerprint): ...

---

## 4. Resultados finales

### 4.1 Tabla de PnL con bootstrap CIs

| Agente | n_seeds | mean PnL | CI 95% |
|--------|:------:|:-------:|:--------:|
| RL (final) | 10 | ? | [?, ?] |
| Random | 10 | ? | [?, ?] |
| Market Maker | 10 | ? | [?, ?] |
| Momentum | 10 | ? | [?, ?] |
| Mean Reversion | 10 | ? | [?, ?] |

### 4.2 Curva de aprendizaje

(Figura)

### 4.3 Estrategia emergente

(Análisis cualitativo + figura de distribución de acciones por estado)

---

## 5. Discusión

- ¿Qué aprendió el agente RL? ¿Es lo que esperábamos?
- ¿Cuál de las 5 iteraciones fue la más reveladora?
- Limitaciones del setup actual.

---

## 6. Conclusiones

(Persona C — escribir tres puntos clave)

---

## Referencias

1. Sutton & Barto (2018), *Reinforcement Learning*
2. Schulman et al. (2017), "Proximal Policy Optimization"
3. Lanctot et al. (2017), "A Unified Game-Theoretic Approach to Multiagent RL"
4. Vinyals et al. (2019), "Grandmaster level in StarCraft II using multi-agent RL"
5. Avellaneda & Stoikov (2008), "High-frequency trading in a limit order book"

---

## Apéndice A: Reproducibilidad

```bash
git clone <repo>
cd market_microstructure
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
make test
make demo
make train   # ~30 min sin GPU
make tournament
```

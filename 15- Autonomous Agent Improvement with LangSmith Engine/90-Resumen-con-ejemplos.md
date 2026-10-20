# Resumen con ejemplos · Autonomous Agent Improvement with LangSmith Engine

> **Fuentes:** los documentos de estudio de esta carpeta (`00-…` en adelante) y el código recopilado en `91-Codigo-del-curso.md`. Repositorio del laboratorio: `lca-engine` (según el curso, un fork propio del alumno).
> **Nota de fidelidad:** este resumen condensa tus documentos de estudio; los fragmentos de código están copiados **literalmente** de ellos (nada reescrito ni probado de nuevo). Las explicaciones en español son resúmenes de lo que dicen las lecciones. 

## De qué va

LangSmith **Engine** automatiza el ADLC: agrupa fallos en incidencias, propone un PR, sugiere datasets/evaluadores y vigila regresiones. Se practica con un agente de reclutamiento (Northpoint).

| Documento | Tema |
|---|---|
| 01 | ADLC y el agente de reclutamiento (deep agent con 7 herramientas) |
| 02 | Engine: Build (PR), Test (dataset + aserciones + experimentos A/B), Deploy (merge) |
| 03 | Monitor, regresión simulada y tarea |

## Ejemplos

### El agente

```python
recruiting_agent = create_deep_agent(
    model=agent_model,
    tools=[lookup_job_posting, build_candidate_profile, get_candidate,
           get_current_recruiter, send_candidate_email, score_candidate,
           add_candidate_skill],
    system_prompt=SYSTEM_PROMPT,
)
```

### `langgraph.json` del laboratorio

```json
{
    "dependencies": ["."],
    "graphs": {
        "recruiting_agent": "./recruiting_agent/recruiting_agent.py:recruiting_agent"
    },
    "env": ".env"
}
```

### Experimento A (línea base)

```bash
cd lca-engine
uv run python eval.py
```

### Simular una regresión

```bash
cd lca-engine
git log --oneline --merges
git revert -m 1 <merge-sha>
```

## Ideas para recordar

- Engine requiere plan Plus o superior; un escaneo tarda 15–30 min.
- Build: lee el PR pero no hagas merge todavía; Test: compara el Experimento B con la línea base.
- Cerrar una incidencia no la oculta: si reaparece, Engine la reabre.

## Cómo ejecutarlo

```bash
cd lca-engine
cp .env.example .env
uv sync
uv run python env_utils.py
```

## Checklist
- [ ] Entiendo el ADLC y qué automatiza Engine
- [ ] Sé leer una incidencia y su PR
- [ ] Sé comparar línea base vs corrección
- [ ] Sé cerrar y vigilar la incidencia

## Dónde profundizar

- Teoría y transcripciones: documentos `00-…` a `0X-…` de esta carpeta.
- Todo el código (sin repetir): `91-Codigo-del-curso.md`.

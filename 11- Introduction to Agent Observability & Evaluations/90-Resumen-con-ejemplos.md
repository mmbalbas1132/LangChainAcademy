# Resumen con ejemplos · Introduction to Agent Observability & Evaluations

> **Fuentes:** los documentos de estudio de esta carpeta (`00-…` en adelante) y el código recopilado en `91-Codigo-del-curso.md`. Repositorio: `langchain-ai/intro-to-langsmith`.
> **Nota de fidelidad:** este resumen condensa tus documentos de estudio; los fragmentos de código están copiados **literalmente** de ellos (nada reescrito ni probado de nuevo). Las explicaciones en español son resúmenes de lo que dicen las lecciones. 

## De qué va

| Módulo | Tema |
|---|---|
| 1 · Tracing | runs, tipos de run, `@traceable`/`trace`/`wrap_openai`, hilos |
| 2 · Evaluación | datasets, evaluadores, experimentos, por pares, resumen |
| 3 · Prompt engineering | Playground, Prompt Hub, ciclo de vida, Polly |
| 4 · Feedback y anotación | feedback de usuario, colas de anotación |
| 5 · Monitorización | filtros, evaluación online, automatizaciones, paneles |

## Ejemplos

### Trazar un paso de tu pipeline

```python
@traceable(run_type="chain")
def retrieve_documents(question: str):
    return retriever.invoke(question)
```

### Evaluador de código y experimento

```python
def is_concise_enough(reference_outputs: dict, outputs: dict) -> dict:
    score = len(outputs["output"]) < 1.5 * len(reference_outputs["output"])
    return {"key": "is_concise", "score": int(score)}
```

```python
evaluate(
    target_function,
    data=dataset_name,
    evaluators=[is_concise_enough],
    experiment_prefix="gpt-4o"
)
```

### Feedback desde tu interfaz

```python
client = Client()

def handle_feedback(trace_id: str, reaction: str | None):
    """Call this from your UI when a user clicks thumbs up or down."""
    if not reaction:
        return

    client.create_feedback(
        key="user_sentiment",
        score=1 if reaction == "liked" else 0,
        trace_id=trace_id,
    )
```

*(Ejemplo del curso 14, mismo patrón de `create_feedback`.)*

## Ideas para recordar

- Un evaluador de código devuelve `{key, score}`.
- Los evaluadores online solo ven entradas y salidas del run y publican feedback sobre la traza.
- Una automatización = filtro + tasa de muestreo + acción.

## Cómo ejecutarlo

```bash
git clone --depth 1 https://github.com/langchain-ai/intro-to-langsmith.git
cd intro-to-langsmith
cp example.env .env      # añade tus claves
uv sync
uv run python env_utils.py
```

## Checklist
- [ ] Trazo con `@traceable` y entiendo los tipos de run
- [ ] Creo datasets y ejecuto experimentos
- [ ] Versiono prompts en Prompt Hub
- [ ] Configuro filtros, evaluadores online y paneles

## Dónde profundizar

- Teoría y transcripciones: documentos `00-…` a `0X-…` de esta carpeta.
- Todo el código (sin repetir): `91-Codigo-del-curso.md`.

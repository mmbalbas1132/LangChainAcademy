# Resumen con ejemplos · Monitoring Production Agents

> **Fuentes:** los documentos de estudio de esta carpeta (`00-…` en adelante) y el código recopilado en `91-Codigo-del-curso.md`. Repositorio: `langchain-ai/lca-production-monitoring`.
> **Nota de fidelidad:** este resumen condensa tus documentos de estudio; los fragmentos de código están copiados **literalmente** de ellos (nada reescrito ni probado de nuevo). Las explicaciones en español son resúmenes de lo que dicen las lecciones. 

## De qué va

| Módulo | Tema |
|---|---|
| 1 | costes: desglose de tokens, tabla de precios, `usage_metadata`, paneles |
| 2 | analítica con Insights: categorías, informes, programación |
| 3 | calidad: sentimiento, alertas de errores/latencia, pruebas A/B |
| 4 | seguridad: inyección de prompts y fuga de PII |
| 5 | capstone con un agente de soporte (proyecto `ACME-capstone`) |

## Ejemplos

### Reportar uso manualmente

```python
@traceable(
    run_type="llm",
    metadata={"ls_provider": "my_provider", "ls_model_name": "my_model"}
)
def chat_model(messages: list):
    # Your model call here
    result = call_my_model(messages)

    # Attach token usage to the LangSmith run
    run = get_current_run_tree()
    run.set(usage_metadata={
        "input_tokens": 27,
        "output_tokens": 13,
        "total_tokens": 40,
        "input_token_details": {"cache_read": 10}
    })

    return result
```

### Cómo se calcula el coste

```python
usage = {
    "input_tokens": 20,
    "input_token_details": {"cache_read": 5},
    "output_tokens": 10,
}

# LangSmith computes:
# cache_read cost first, then remaining input tokens at the default rate
input_cost = 5 * 1e-6 + (20 - 5) * 2e-6   # $0.000035
output_cost = 10 * 3e-6                     # $0.000030
total_cost = input_cost + output_cost        # $0.000065
```

### Feedback del usuario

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

## Ideas para recordar

- Los cambios de precios **no son retroactivos**.
- Alerta de errores: Errored Runs, umbral 1, ventana 5 min; guarda las claves como Workspace Secrets.
- Insights requiere plan Plus; la parte práctica es opcional.
- Alerta de PII: Run Count con filtro `pii_leakage = true`, umbral 1, 5 min.

## Cómo ejecutarlo

```bash
git clone --depth 1 https://github.com/langchain-ai/lca-production-monitoring.git
cd lca-production-monitoring/python
cp example.env .env
uv sync
uv run python env_utils.py
```

## Checklist
- [ ] Entiendo cómo LangSmith calcula el coste
- [ ] Sé reportar uso y costes que no son de LLM
- [ ] Configuro evaluadores online y alertas
- [ ] Comparo versiones con Group by

## Dónde profundizar

- Teoría y transcripciones: documentos `00-…` a `0X-…` de esta carpeta.
- Todo el código (sin repetir): `91-Codigo-del-curso.md`.

# Resumen con ejemplos · Building Reliable Agents with LangSmith

> **Fuentes:** los documentos de estudio de esta carpeta (`00-…` en adelante) y el código recopilado en `91-Codigo-del-curso.md`. Repositorio: `langchain-ai/lca-reliable-agents`.
> **Nota de fidelidad:** este resumen condensa tus documentos de estudio; los fragmentos de código están copiados **literalmente** de ellos (nada reescrito ni probado de nuevo). Las explicaciones en español son resúmenes de lo que dicen las lecciones. 

## De qué va

| Módulo | Tema |
|---|---|
| 1 | observabilidad y depuración: trazar, escenarios de un PRD, tres flujos de depuración |
| 2 | evaluación offline: datasets, experimentos, evaluadores (código, LLM juez, por pares) |
| 3 | monitorización: Insights Agent, evaluaciones online, automatizaciones |

## Ejemplos

### Envolver el cliente del proveedor

```python
from langsmith.wrappers import wrap_openai

client = OpenAI()
wrapped_client = wrap_openai(client)
```

### Evaluación asíncrona para trabajos grandes

```python
async def main():
    print("Office Supplies Support Chat")
    print("=" * 50)
    print(f"Thread ID: {thread_id}")
    print()

    # Load knowledge base on startup
    await load_knowledge_base()
    print()
    print("Type 'quit' or 'exit' to end the conversation\n")
```

### Comparación por pares sin sesgo de posición

```python
evaluate(
    ("agent-v4-experiment", "agent-v5-experiment"),
    evaluators=[conciseness_evaluator],
    randomize_order=True,
)
```

## Ideas para recordar

- Código si puedes escribir una función que decida de forma fiable; LLM juez con alcance estrecho, salida binaria/categórica y alineado con humanos.
- Por pares cuando es difícil puntuar sola una respuesta pero fácil comparar dos.
- Insights Agent: resumir trazas (hasta 1.000), agrupar, generar informe.

## Cómo ejecutarlo

```bash
git clone https://github.com/langchain-ai/lca-reliable-agents
cd lca-reliable-agents/python
cp example.env .env      # añade tus claves
uv sync
uv run python env_utils.py
```

## Checklist
- [ ] Trazo y depuro con interfaz, Playground o CLI
- [ ] Elijo el tipo de evaluador adecuado
- [ ] Uso evaluaciones online y automatizaciones

## Dónde profundizar

- Teoría y transcripciones: documentos `00-…` a `0X-…` de esta carpeta.
- Todo el código (sin repetir): `91-Codigo-del-curso.md`.

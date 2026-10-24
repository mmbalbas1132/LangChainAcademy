# Resumen con ejemplos · Quickstart · LangChain Essentials (Python)

> **Fuentes:** los documentos de estudio de esta carpeta (`00-…` en adelante) y el código recopilado en `91-Codigo-del-curso.md`. Repositorio: `langchain-ai/lca-langchainV1-essentials`.
> **Nota de fidelidad:** este resumen condensa tus documentos de estudio; los fragmentos de código están copiados **literalmente** de ellos (nada reescrito ni probado de nuevo). Las explicaciones en español son resúmenes de lo que dicen las lecciones. 

## De qué va

Un único módulo de 9 laboratorios (L1–L9) para ver los bloques básicos de LangChain v1 en poco tiempo.

| Lección | Tema | Idea central |
|---|---|---|
| L1 | Fast Agent | `create_agent` + una herramienta SQL = agente funcional |
| L2 | Mensajes | Sistema / Humano / IA / Herramienta, estandarizados entre proveedores |
| L3 | Streaming | modos `values`, `messages`, `custom` |
| L4 | Herramientas | la descripción decide si el modelo usa la herramienta |
| L5 | MCP | herramientas que se ejecutan en un servidor MCP |
| L6 | Memoria | `InMemorySaver` + `thread_id` |
| L7 | Salida estructurada | `response_format` |
| L8 | Prompt dinámico | `@dynamic_prompt` |
| L9 | HITL | `HumanInTheLoopMiddleware` + `Command(resume=...)` |

## Ejemplos

### Herramienta (L1/L4): el docstring es la descripción

```python
@tool
def execute_sql(query: str) -> str:
    """Execute a SQLite command and return results."""
    runtime = get_runtime(RuntimeContext)
    db = runtime.context.db

    try:
        return db.run(query)
    except Exception as e:
        return f"Error: {e}"
```

### Salida estructurada (L7)

```python
class ContactInfo(TypedDict):
    name: str
    email: str
    phone: str


agent = create_agent(model="openai:gpt-5-mini", response_format=ContactInfo)

recorded_conversation = """We talked with John Doe. He works over at Example. His number is, let's see, 
five, five, five, one two three, four, five, six seven. Did you get that?
And, his email was john at example.com. He wanted to order 50 boxes of Captain Crunch."""

result = agent.invoke(
    {"messages": [{"role": "user", "content": recorded_conversation}]}
)

result["structured_response"]
```

## Cómo ejecutarlo

```bash
git clone https://github.com/langchain-ai/lca-langchainV1-essentials.git
cd ./lca-langchainV1-essentials/python
cp example.env .env      # edita .env con tus claves
uv sync
```

## Checklist
- [ ] Entiendo los tipos de mensaje y el streaming
- [ ] Sé escribir una herramienta con buen docstring
- [ ] Sé obtener salida estructurada

## Dónde profundizar

- Teoría y transcripciones: documentos `00-…` a `0X-…` de esta carpeta.
- Todo el código (sin repetir): `91-Codigo-del-curso.md`.

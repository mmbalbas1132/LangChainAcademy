# Resumen con ejemplos · Introduction to LangChain (Python)

> **Fuentes:** los documentos de estudio de esta carpeta (`00-…` en adelante) y el código recopilado en `91-Codigo-del-curso.md`. Repositorio del curso: `langchain-ai/lca-lc-foundations`.
> **Nota de fidelidad:** este resumen condensa tus documentos de estudio; los fragmentos de código están copiados **literalmente** de ellos (nada reescrito ni probado de nuevo). Las explicaciones en español son resúmenes de lo que dicen las lecciones. 

## De qué va

Curso «foundation» de LangChain v1: construyes agentes con `create_agent` y los haces más capaces en tres módulos (agente básico → agente avanzado → agente listo para producción).

| Módulo | Qué aprendes | Proyecto |
|---|---|---|
| 1 · Create Agent | modelos, herramientas, memoria a corto plazo, mensajes multimodales | Personal Chef |
| 2 · Agente avanzado | MCP, contexto vs. estado, multiagente | Wedding Planner |
| 3 · Producción | middleware, conversaciones largas, Human-in-the-Loop, agentes dinámicos | Email Assistant (+ bonus Agent Chat UI) |

## Ideas clave con ejemplos

### 1. Un agente es modelo + herramientas + prompt (+ memoria)

```python
from langchain.agents import create_agent

agent = create_agent(model=model)
```

Con memoria a corto plazo basta añadir un *checkpointer* y usar el mismo `thread_id` en cada llamada:

```python
from langgraph.checkpoint.memory import InMemorySaver

agent = create_agent(
    "gpt-5-nano",
    checkpointer=InMemorySaver(),
)
```

### 2. Human-in-the-Loop con middleware

Una herramienta sensible (`send_email`) se interrumpe para pedir aprobación; la de solo lectura no:

```python
from langchain.agents.middleware import HumanInTheLoopMiddleware

class EmailState(AgentState):
    email: str

agent = create_agent(
    model="gpt-5-nano",
    tools=[read_email, send_email],
    state_schema=EmailState,
    checkpointer=InMemorySaver(),
    middleware=[
        HumanInTheLoopMiddleware(
            interrupt_on={
                "read_email": False,
                "send_email": True,
            },
            description_prefix="Tool execution requires approval",
        ),
    ],
)
```

Decisiones posibles al reanudar: `approve`, `reject` (con mensaje) o `edit`, con `Command(resume=...)`.

### 3. Prompt dinámico según el contexto

```python
@dynamic_prompt
def user_language_prompt(request: ModelRequest) -> str:
    """Generate system prompt based on user role."""
    user_language = request.runtime.context.user_language
    base_prompt = "You are a helpful assistant."

    if user_language != "English":
        return f"{base_prompt} only respond in {user_language}."
    elif user_language == "English":
        return base_prompt
```

### 4. Contexto vs. estado (Módulo 2)

- **Contexto:** datos de solo lectura por ejecución (`context_schema=` + `runtime.context`).
- **Estado:** datos mutables que actualiza el agente con `Command(update=...)`.
- **Multiagente:** un supervisor que llama a subagentes *como si fueran herramientas*.

### Resumen de patrones de middleware (Módulo 3)

| Hook | Cuándo se ejecuta |
|---|---|
| `before_agent` / `after_agent` | una vez por ejecución |
| `before_model` / `after_model` | en cada llamada al modelo |
| `@wrap_model_call` | envuelve la petición al modelo (`request.override(...)`) |

## Cómo ejecutarlo

```bash
git clone --depth 1 https://github.com/langchain-ai/lca-lc-foundations.git
cd lca-lc-foundations
cp example.env .env
uv sync
uv run python env_utils.py
```
(Detalle de claves y variables en `00-Bienvenida-y-preparacion.md` y en el documento de entornos de la carpeta raíz.)

## Checklist
- [ ] Sé crear un agente con `create_agent` y darle herramientas
- [ ] Sé añadir memoria con checkpointer + `thread_id`
- [ ] Sé distinguir contexto y estado
- [ ] Sé poner HITL con `HumanInTheLoopMiddleware`
- [ ] Sé usar `@dynamic_prompt`

## Dónde profundizar

- Teoría y transcripciones: documentos `00-…` a `0X-…` de esta carpeta.
- Todo el código (sin repetir): `91-Codigo-del-curso.md`.

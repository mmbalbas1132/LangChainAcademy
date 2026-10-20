# Resumen con ejemplos · Introduction to LangSmith Deployment

> **Fuentes:** los documentos de estudio de esta carpeta (`00-…` en adelante) y el código recopilado en `91-Codigo-del-curso.md`. Repositorio: `langchain-ai/lca-deployment` (agente «Tutor»).
> **Nota de fidelidad:** este resumen condensa tus documentos de estudio; los fragmentos de código están copiados **literalmente** de ellos (nada reescrito ni probado de nuevo). Las explicaciones en español son resúmenes de lo que dicen las lecciones. 

## De qué va

| Módulo | Tema |
|---|---|
| 1 | desplegar el agente Tutor: `langgraph.json`, `langgraph deploy` |
| 2 | conectarse: SDK, hilos, runs, assistants, rutas personalizadas |
| 3 | recorrido por la UI |
| 4 | memoria y almacenamiento: checkpointer, Store, sistema de archivos |
| 5 | autenticación y autorización |
| 6 | desplegar sin código con `deepagents-cli` |

## Ejemplos

### `langgraph.json`: qué se despliega

```json
{
  "dependencies": ["."],
  "graphs": {
    "tutor": "./agent/agent.py:graph"
  },
  "http": {
    "app": "./ui/app.py:app"
  },
  "env": "../.env"
}
```

### Hablar con el despliegue por el SDK

```python
async def stream_response(
    client: LangGraphClient,
    thread_id: str,
    assistant_id: str,
    message: str,
) -> AsyncGenerator[str, None]:
    """Send a message and stream the agent's response."""
    async for event in client.runs.stream(
        thread_id,
        assistant_id,
        input={"messages": [{"role": "user", "content": message}]},
        stream_mode="messages-tuple",
    ):
        if event.event != "messages":
            continue
        message_chunk, _metadata = event.data
```

### Autenticación: quién eres

```python
@auth.authenticate
async def get_current_user(headers: dict) -> Auth.types.MinimalUserDict:
    # Validate credentials (e.g., API key, JWT token)
    api_key = headers.get(b"x-api-key")
    if not api_key or not is_valid_key(api_key):
        raise Auth.exceptions.HTTPException(
            status_code=401,
            detail="Invalid API key"
        )

    # Return user info — only identity is required.
    # Add any fields you want available downstream for authorization.
    return {
        "identity": "user-123",        # required — unique user identifier
        "email": "alice@example.com",  # optional — used in authorization
    }
```

### Autorización: qué puedes ver

```python
# auth.py
@auth.on
async def add_owner(ctx: Auth.types.AuthContext, value: dict) -> dict:
    filters = {"owner": ctx.user.identity}
    metadata = value.setdefault("metadata", {})
    metadata.update(filters)  # updates value["metadata"]
    return filters
```

## Ideas para recordar

- Despliegue = código (`graphs`) + dependencias + entorno, descritos en `langgraph.json`.
- Checkpointer y Store sobreviven a redespliegues; el sistema de archivos local, no.
- Asistente = configuración sobre un grafo desplegado; `update` reemplaza todo el contexto.
- Acceso ajeno → 404, no 403. Elimina el despliegue al terminar para evitar cargos.

## Cómo ejecutarlo

```bash
git clone https://github.com/langchain-ai/lca-deployment.git
cd lca-deployment/python
cp .env.example .env
uv sync
```

## Checklist
- [ ] Sé qué contiene un despliegue y cómo se crea
- [ ] Sé usar el SDK: hilos, runs, assistants
- [ ] Distingo los tres tipos de almacenamiento
- [ ] Sé separar autenticación y autorización

## Dónde profundizar

- Teoría y transcripciones: documentos `00-…` a `0X-…` de esta carpeta.
- Todo el código (sin repetir): `91-Codigo-del-curso.md`.

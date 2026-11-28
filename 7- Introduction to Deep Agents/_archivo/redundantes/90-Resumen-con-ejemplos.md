# Resumen con ejemplos · Introduction to Deep Agents

> **Fuentes:** los documentos de estudio de esta carpeta (`00-…` en adelante) y el código recopilado en `91-Codigo-del-curso.md`. Repositorio: `langchain-ai/lca-deepagents`. Los documentos `06` y `07` incluyen contenido propio: el `07` son ejemplos **escritos por el asistente** con tu configuración DeepSeek, sin probar.
> **Nota de fidelidad:** este resumen condensa tus documentos de estudio; los fragmentos de código están copiados **literalmente** de ellos (nada reescrito ni probado de nuevo). Las explicaciones en español son resúmenes de lo que dicen las lecciones. 

## De qué va

Cómo construir **deep agents** con `create_deep_agent`: un *harness* que ya trae planificación, sistema de archivos, subagentes y gestión de contexto.

| Módulo | Tema |
|---|---|
| 1 | construir un deep agent: modelo, system prompt, tools, MCP, hilos, HITL |
| 2 | entorno de ejecución: archivos, *backends*, shell, sandbox, intérprete |
| 3 | gestión de contexto: resumen/offload, skills, memoria |
| 4 | subagentes: delegación, cuarentena de contexto, dinámicos |
| 5 | proyecto final: asistente de ventas (Chinook), `langgraph dev` |
| 6 | Managed Deep Agents (beta) |

## Ejemplos

### Agente mínimo

```python
from deepagents import create_deep_agent

from models import model

agent = create_deep_agent(model=model)

result = agent.invoke({"messages": [{"role": "user", "content": "What is an LLM?"}]})

print(result["messages"][-1].text)
```

### Aprobación humana por herramienta

```python
interrupt_on={
    "ask_user": {"allowed_decisions": ["respond"]},
    "send_email": {"allowed_decisions": ["approve", "edit", "reject"]},
}
```

### Skills

```python
backend = FilesystemBackend(root_dir="/ruta/a/agent-files", virtual_mode=True)

agent = create_deep_agent(
    model=model,
    backend=backend,
    skills=["/skills"],   # ruta dentro del backend
)
```

### Tabla de decisiones

| Concepto | Idea clave |
|---|---|
| Backend | implementa archivos y shell; las tools no cambian |
| `StateBackend` | por defecto: archivos temporales del hilo |
| `FilesystemBackend` | disco real bajo `root_dir` (`virtual_mode=True`) |
| `LocalShellBackend` | sin aislamiento: `root_dir` **no** limita `execute` |
| Skills | `SKILL.md`; la `description` dice **cuándo** usarla |
| Memoria | archivos (`/memories/AGENTS.md`); persiste entre hilos |
| Subagente | contexto aislado; recibe 1 mensaje y devuelve 1 |

## Cómo ejecutarlo

```bash
git clone --depth 1 https://github.com/langchain-ai/lca-deepagents.git
cd lca-deepagents/python
cp .env.example .env
uv sync
uv run python env_utils.py
```
En tu caso el curso se ejecuta desde WSL, con DeepSeek: ver el documento de entornos de la carpeta raíz y el `07-Ejemplos-propios…` (sin probar).

## Checklist
- [ ] Creo un deep agent y le pongo prompt y tools
- [ ] Sé elegir backend (estado / disco / composite) y permisos
- [ ] Uso skills y memoria con `AGENTS.md`
- [ ] Delego en subagentes con contexto aislado

## Dónde profundizar

- Teoría y transcripciones: documentos `00-…` a `0X-…` de esta carpeta.
- Todo el código (sin repetir): `91-Codigo-del-curso.md`.

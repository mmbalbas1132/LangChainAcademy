# Bienvenida y preparación · Project: Ambient Agents with LangGraph

> **Curso:** Project: Ambient Agents with LangGraph (LangChain Academy)
> **Fuentes:** vídeo del módulo, transcripciones oficiales (`Course-Transcripts.txt`), texto "Getting Set Up" y repositorio `langchain-ai/agents-from-scratch`. Página: https://academy.langchain.com/courses/take/ambient-agents
> **Nota de fidelidad:** el código es el del repositorio, **sin modificar**. Los resúmenes salen del vídeo y del código; las transcripciones están traducidas. Los vídeos de introducción de cada módulo y el «Course Overview» no tienen transcripción en el archivo oficial y no se resumen aquí.

## Qué es este curso

Curso gratuito (28 elementos, ~2,5 h de vídeo) para construir un **agente ambiental** que gestiona el correo: triaje, respuesta con herramientas, evaluación con LangSmith, human-in-the-loop con Agent Inbox, memoria y despliegue. El texto oficial dice «cinco módulos» pero la página tiene seis (el sexto, de despliegue).

| Módulo | Tema | Vídeo |
|---|---|---|
| 1 | LangGraph 101 | LangGraph 101 |
| 2 | Building Agents | Building Agents |
| 3 | Agent Evaluations | Agent Evaluations |
| 4 | Human-in-the-Loop | Human-in-the-Loop |
| 5 | Memory | Memory |
| 6 | Deployment | Deployment |

> Sin transcripción en el archivo oficial: «Course Overview» (3 min) y los vídeos «Module N Introduction».

## Preparación (texto oficial "Getting Set Up")

- Navegador recomendado: Chrome. Python 3.11 o superior (`python3 --version`).

```bash
git clone https://github.com/langchain-ai/agents-from-scratch.git
cd agents-from-scratch
cp .env.example .env
```

`.env` (ejemplo del repo):

```env
OPENAI_API_KEY=your_openai_api_key
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_PROJECT="interrupt-workshop"
```

(Si usas la instancia EU de LangSmith: `LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com`.)

Instalación (¡no te saltes este paso: el paquete editable `interrupt_workshop` expone `email_assistant`!):

```bash
pip install uv
uv sync --extra dev
source .venv/bin/activate
# alternativa con pip:
# python3 -m venv .venv && source .venv/bin/activate
# python3 -m pip install --upgrade pip && pip install -e .
jupyter notebook
```

Notas del texto oficial: el texto menciona `LANGCHAIN_API_KEY`, pero el `.env` de ejemplo usa `LANGSMITH_API_KEY`. La comunidad de Slack no es soporte oficial (clientes: support@langchain.dev).

## Mapa del repositorio

| Notebook | Módulo |
|---|---|
| `notebooks/langgraph_101.ipynb` | 1 |
| `notebooks/agent.ipynb` | 2 |
| `notebooks/evaluation.ipynb` | 3 |
| `notebooks/hitl.ipynb` | 4 |
| `notebooks/memory.ipynb` | 5 |

**`langgraph.json`**

```json
{
    "dockerfile_lines": [],
    "graphs": {
      "langgraph101": "./src/email_assistant/langgraph_101.py:app",
      "email_assistant": "./src/email_assistant/email_assistant.py:email_assistant",
      "email_assistant_hitl": "./src/email_assistant/email_assistant_hitl.py:email_assistant",
      "email_assistant_hitl_memory": "./src/email_assistant/email_assistant_hitl_memory.py:email_assistant",
      "email_assistant_hitl_memory_gmail": "./src/email_assistant/email_assistant_hitl_memory_gmail.py:email_assistant",
      "cron": "./src/email_assistant/cron.py:graph"
    },
    "python_version": "3.11",
    "env": ".env",
    "dependencies": [
      "."
    ]
  }
```

## Adaptación a tu configuración (DeepSeek)

El curso usa OpenAI. Si quieres tu modelo habitual (`DEEPSEEK_API_KEY` en `.env`), el curso usa `init_chat_model`, así que basta cambiar la cadena del modelo por `"deepseek:deepseek-chat"` (con `timeout=60, max_retries=2`).

> Es una sugerencia mía, **no** del curso. Los notebooks usan salida estructurada y llamadas a herramientas forzadas (`tool_choice`); no lo he ejecutado con DeepSeek, así que podría haber diferencias. Pruébalo y dime.

## Siguiente

`01-Modulo-1-LangGraph-101.md`

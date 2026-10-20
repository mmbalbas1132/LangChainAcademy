# Configuración inicial de los entornos · LangChain Academy

> **Fuentes:** las guías de preparación (`00-Bienvenida-…`) de cada curso, que a su vez traducen las lecciones «Getting Set Up» y los README de los repositorios oficiales; y tu configuración (WSL, DeepSeek, `.env`) tal como la tienes guardada en tus preferencias.
> **Aviso de fidelidad:** la explicación que te di en su día en el chat **no se ha podido recuperar** (no está en el historial al que tengo acceso). Este documento es una **reconstrucción** hecha solo con lo verificable en tus documentos. Si recuerdas algún punto concreto de aquella explicación que no esté aquí, dímelo y lo añado.
> Lo que es **sugerencia del asistente, no del curso y sin probar** va marcado como tal.

## 1. Patrón común a todos los cursos

Casi todos los cursos siguen los mismos cinco pasos:

```bash
# 1. Clonar el repositorio del curso
git clone --depth 1 <URL-del-repo>.git
cd <carpeta-del-repo>[/python]

# 2. Crear el .env desde la plantilla (example.env o .env.example)
cp example.env .env          # y rellenar las claves

# 3. Crear el entorno virtual e instalar dependencias (uv)
uv sync

# 4. Verificar el entorno (cuando el repo lo incluye)
uv run python env_utils.py   # o check_setup.py en el curso 10

# 5. Ejecutar siempre con uv (o con el entorno activado)
uv run jupyter lab
uv run python script.py
uv run langgraph dev         # LangSmith Studio local
```

Puntos comunes:

- **`uv`** gestiona el entorno virtual y, según los cursos, instala por ti la versión correcta de Python.
- **Windows:** los cursos que lo indican (7 Deep Agents, 17 dcode) se ejecutan desde **WSL**. Tu entorno de trabajo es un entorno virtual de Python en WSL (funciona con el curso de Deep Agents).
- Las claves van en `.env`, **nunca en git** (los repos ya lo ignoran).
- Muchos scripts usan `load_dotenv(override=True)`: los valores de `.env` **prevalecen** sobre las variables del sistema. Con `load_dotenv()` a secas, las variables ya definidas no se sobrescriben y pueden entrar en conflicto con las del `.env`.
- `ModuleNotFoundError: No module named 'dotenv'` casi siempre significa que ejecutaste `python` fuera del entorno virtual: usa `uv run python …` o activa el entorno (`source .venv/bin/activate`; en Windows nativo `.venv\Scripts\activate`).

## 2. Variables de entorno habituales

| Variable | Para qué | Notas |
|---|---|---|
| `LANGSMITH_API_KEY` | trazas y evaluación | se crea en smith.langchain.com → Settings → API Keys |
| `LANGSMITH_TRACING=true` | activar el trazado | necesita una clave válida; ponla en `false` si no usas LangSmith |
| `LANGSMITH_PROJECT` | proyecto de trazas | cada curso propone su nombre |
| `LANGSMITH_ENDPOINT` | región no estadounidense | UE: `https://eu.api.smith.langchain.com` (APAC: `https://apac.api.smith.langchain.com`). Sin esto, tu clave no autentica en otra región |
| `OPENAI_API_KEY` | modelo por defecto en la mayoría de cursos | |
| `ANTHROPIC_API_KEY` | modelo por defecto en Deep Agents y Despliegue | |
| `TAVILY_API_KEY` | búsqueda web | cursos 1, 4 (módulo 4), 9, 7 (opcional) |
| `DEEPSEEK_API_KEY` | tu modelo preferido | ver sección 4 |

Si estás en España (cuenta de LangSmith en la UE), descomenta el endpoint de la UE donde la plantilla lo ofrezca.

## 3. Datos por curso

| Curso | Repositorio | Python | Claves necesarias | Notas |
|---|---|---|---|---|
| 1 · Intro LangChain | `langchain-ai/lca-lc-foundations` | ≥3.12, <3.14 | OpenAI, Tavily (LangSmith opcional) | plantilla `example.env`; verificación con `env_utils.py` |
| 2 · LangChain Essentials | `langchain-ai/lca-langchainV1-essentials` (`python/`) | ≥3.11, <3.14 | OpenAI (LangSmith opcional) | Studio: `cp .env ./studio/.` y `langgraph dev`; carpeta `python_local` usa Ollama (`gpt-oss`) |
| 4 · Intro LangGraph | `langchain-ai/langchain-academy` | >3.11, <3.14 | OpenAI, LangSmith, Tavily (módulo 4) | `python3 -m venv` + `pip install -r requirements.txt`; un `.env` por carpeta `studio` |
| 5 · LangGraph Essentials | `langchain-ai/lca-langgraph-essentials` (`python/`) | 3.11–3.13 | OpenAI (LangSmith opcional) | `uv run jupyter lab`; Studio con `cp .env ./studio/.` |
| 7 · Deep Agents | `langchain-ai/lca-deepagents` (`python/`) | 3.11–3.14 | Anthropic por defecto, LangSmith; Tavily opcional | **WSL**; `.env.example`; `env_utils.py` |
| 8 · Ambient Agents | `langchain-ai/agents-from-scratch` | ≥3.11 | OpenAI, LangSmith | `uv sync --extra dev` |
| 9 · Deep Research | `langchain-ai/deep_research_from_scratch` | ≥3.11 | Tavily, OpenAI, LangSmith | requiere **Node.js y `npx`** (módulo MCP); el `.env` se crea a mano |
| 10 · LangSmith Essentials | `langchain-ai/lca-langsmith-essentials` (`langgraph-agent/`) | ≥3.11 (la instala `uv`) | LangSmith, OpenAI | cuenta gratuita de LangSmith suficiente; verificación con `check_setup.py` |
| 11 · Observabilidad y Evals | `langchain-ai/intro-to-langsmith` | ≥3.12, <3.14 | OpenAI, LangSmith | `example.env`; notebooks con `uv run jupyter lab` |
| 12 · Reliable Agents | `langchain-ai/lca-reliable-agents` (`python/`) | ≥3.12, ≤3.13 | OpenAI (Anthropic opcional), LangSmith | scripts, no notebooks |
| 13 · LangSmith Deployment | `langchain-ai/lca-deployment` (`python/`) | 3.11–3.13 | LangSmith y Anthropic | desplegar en la nube requiere plan **Plus**; Docker opcional; ojo con `DEEP_TUTOR_API_KEY` (alias de la clave de LangSmith, que es variable reservada) |
| 14 · Monitoring | `langchain-ai/lca-production-monitoring` (`python/`) | ≥3.12, ≤3.13 | OpenAI/proveedor, LangSmith | Insights requiere plan Plus (parte opcional) |
| 15 · LangSmith Engine | `lca-engine` (en el curso es un repositorio propio del alumno) | ≥3.11 | LangSmith y OpenAI | Engine requiere plan **Plus** o superior |
| 16 · Fleet | — | — | — | curso en vídeo y en la plataforma web; sin entorno local |
| 17 · dcode | instalador: `curl -LsSf https://langch.in/dcode \| bash` | ≥3.11 (aplicación Ledger) | las de tu proveedor, vía `/auth` | Windows: **WSL**; Ledger con `make install`, `make seed`, `make test`, `make dev`; Node solo para skills de terceros |
| 18 · Practice exam | `langchain-samples/lcae-practice-exam` | ≥3.10 | `LANGSMITH_API_KEY` | `cp .env.example .env`, `uv sync`, `uv run python upload_traces.py` (crea el proyecto `customer-support`) |

(Los cursos 3 y 6 son TypeScript y no se han hecho.)

## 4. Tu configuración con DeepSeek

Lo que tienes guardado como tu configuración:

```python
# models.py
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()

# DeepSeek requiere DEEPSEEK_API_KEY en .env
model = init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)

# Modelo para pasos que necesitan más razonamiento
strong_model = init_chat_model("deepseek:deepseek-chat", timeout=120, max_retries=2)
```

```dotenv
DEEPSEEK_API_KEY=sk-...
```

Ese `models.py` es el de `07-Ejemplos-propios-en-espanol-con-DeepSeek.md` (curso 7), que además indica `uv add langchain-deepseek` como dependencia.

> **Sugerencia del asistente, no del curso y sin probar:** los cursos que usan `init_chat_model` pueden cambiar de modelo cambiando la cadena a `"deepseek:deepseek-chat"`. Los notebooks que usan salida estructurada o llamadas a herramientas forzadas (`tool_choice`) podrían comportarse distinto con DeepSeek. Además, los evaluadores/jueces que corren dentro de LangSmith (por ejemplo, en el curso 10) usan los modelos que configures allí, no tu `.env` local. Pruébalo y comprueba el resultado.

## 5. Checklist de un entorno nuevo

- [ ] Python y `uv` disponibles (en WSL si el curso lo pide)
- [ ] Repositorio clonado y `cd` a la carpeta indicada (`python/` en muchos)
- [ ] `.env` creado desde la plantilla, con las claves del curso y el endpoint de LangSmith de tu región
- [ ] `uv sync` sin errores
- [ ] `uv run python env_utils.py` (o el script de verificación) con las claves enmascaradas y sin `<not set>`
- [ ] Ejecutar siempre con `uv run …` o con el entorno activado
- [ ] Si usas DeepSeek: `uv add langchain-deepseek` y `DEEPSEEK_API_KEY` en `.env`

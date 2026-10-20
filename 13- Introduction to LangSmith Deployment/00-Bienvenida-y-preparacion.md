# Bienvenida y preparación · Introduction to LangSmith Deployment

> **Curso:** Introduction to LangSmith Deployment (LangChain Academy)
> **Fuentes:** lecciones oficiales en texto (páginas de `langchain-ai.github.io/lca-lessons/deployment/`, incrustadas en la plataforma) y repositorio público `langchain-ai/lca-deployment` (commit `d155358`, carpeta `python/`). Página: https://academy.langchain.com/courses/take/langsmith-deployment
> **Nota de fidelidad:** este curso se imparte con **lecciones en texto**; casi todas llevan un vídeo de Descript, cuyo enlace se indica pero **sin transcripción accesible** (no hay archivo de transcripciones), por lo que no se resumen. Tampoco hay texto en los vídeos «Welcome», introducciones de módulo, «UI Walkthrough» y «Conclusion». Aquí se traduce la **versión en texto**. Los bloques de código, comandos y prompts van **sin modificar** (solo la versión **Python**: se omite el código y las notas específicas de TypeScript, y la lección «Getting Set Up (TypeScript)»); los comentarios del código y las salidas de ejemplo se dejan en inglés. Las imágenes no se incluyen; de los diagramas interactivos se traduce el texto de cada paso. Los tests de «Check your understanding» sí se traducen. Las encuestas de feedback no se incluyen.

## Qué es este curso

Curso de LangChain Academy sobre **LangSmith Deployment**: un entorno de ejecución de orquestación de flujos de trabajo para agentes que cubre desde el desarrollo local hasta producción. Se despliega y se usa un agente de ejemplo, **el Tutor** (un coach de LangChain Academy construido con deepagents que enseña el propio curso).

| Módulo | Tema | Lecciones |
|---|---|---|
| 1 | Desplegar un agente | What is LangSmith Deployment?, The Tutor Agent, Deploying the Agent, Using the Tutor |
| 2 | Conectarse al despliegue | Connecting, Assistants, Connecting the UI, Custom Routes |
| 3 | Recorrido por la UI | UI Walkthrough (solo vídeo) |
| 4 | Memoria y almacenamiento | Memory in LangGraph, Accessing Storage, Memory in Deep Agents |
| 5 | Autenticación y autorización | Introduction to Auth, Authentication, Authorization, Auth Provider, Auth on Tutor |
| 6 | Desplegar sin programar | deepagents-cli, Exercise: Deploy the Tutor Agent, Bring Your Own UI |

La lección «Welcome» (vídeo, 3 min), las introducciones de módulo y «Conclusion» son vídeos sin texto accesible. «Language Translation» es un vídeo breve; no se incluye.

## Preparación (lección oficial «Getting Set Up · Python»)


> Esta lección incluye un vídeo en la plataforma (sin transcripción accesible). La lección en texto dice: si tienes problemas para ver el vídeo, consulta la [guía de solución de problemas de vídeo de Thinkific](https://support.thinkific.com/hc/en-us/articles/360030376334-Video-Troubleshooting-Guide).

### Preparación

#### Requisitos previos

* [Cuenta de LangSmith](#getting-started-with-langsmith)
* Para desplegar en la nube necesitas un plan Plus o superior
  * Puedes desplegar en local con una [cuenta Developer (gratuita)](https://www.langchain.com/pricing)
* Python 3.11–3.13
* Gestor de paquetes [uv](https://docs.astral.sh/uv/) — ver [Instalar uv](#installing-uv)
* Docker (opcional, recomendado) — `langgraph deploy` usa Docker para construir el contenedor en local. Sin él, la CLI recurre a una compilación remota en la nube de LangSmith, que funciona bien pero es más lenta. [Instala Docker Desktop](https://www.docker.com/products/docker-desktop/).

#### Instalación

Clona el repositorio y entra en el directorio `python`:

```bash
git clone https://github.com/langchain-ai/lca-deployment.git
cd lca-deployment/python
```

Haz una copia de `.env.example`:

```bash
cp .env.example .env
```

Introduce las claves de API directamente en `.env` — [LangSmith](#getting-started-with-langsmith) (obligatoria) y Anthropic (obligatoria):

```bash
# LangSmith — tracing and deployment
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_PROJECT=lca-deployment

# Model provider API keys — set the one you're using
ANTHROPIC_API_KEY=your-anthropic-api-key
# OPENAI_API_KEY=your-openai-api-key
# GOOGLE_API_KEY=your-google-api-key
```

Los scripts del curso llaman a `load_dotenv(override=True)`, así que los valores de `.env` tienen prioridad sobre cualquier variable de entorno en conflicto ya definida en tu shell.

Instala las dependencias:

```bash
uv sync
```

---

### Configura tu agente de código

Se recomienda usar un agente de código para construir tus agentes a lo largo del curso. Dos añadidos lo hacen mucho más eficaz: el servidor MCP de documentación de LangChain y el plugin de trazado de LangSmith.

#### Servidor MCP de documentación de LangChain

Añadir el servidor MCP de documentación de LangChain da a tu agente de código acceso directo a la documentación de LangChain, LangGraph y LangSmith — incluida la búsqueda y una skill cargada que cubre los conceptos básicos. Se añade una sola vez y está disponible en todos tus proyectos.

[Instrucciones completas de configuración](https://docs.langchain.com/use-these-docs#use-our-mcp-servers)

#### Skills de LangSmith

Las skills de LangSmith dan a tu agente de código capacidades bajo demanda para consultar trazas, generar datasets y definir evaluadores — directamente desde tu sesión con el agente.

[Instrucciones completas de configuración](https://docs.langchain.com/langsmith/skills)

---

### Primeros pasos con LangSmith

* Crea una cuenta de [LangSmith](https://smith.langchain.com/)
* Crea una clave de API de LangSmith

*(Imágenes: dos capturas con los pasos para crear la clave de API de LangSmith.)*

#### Instalar uv

Consulta la [documentación de instalación de uv](https://docs.astral.sh/uv/getting-started/installation/) para las instrucciones completas. Opciones habituales:

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# macOS with Homebrew
brew install uv

# Windows
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

`.env.example` de `python/` (en el repositorio):

```bash
# LangSmith — tracing and deployment
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_PROJECT=lca-deployment

# Alias used by the deep_tutor deployment to call its own API.
# LangSmith reserves LANGSMITH_API_KEY (the CLI strips it on deploy), so we
# forward the same value under a non-reserved name. Leave the line as-is.
DEEP_TUTOR_API_KEY=${LANGSMITH_API_KEY}

# Model provider API keys — set the one you're using
ANTHROPIC_API_KEY=your-anthropic-api-key
# OPENAI_API_KEY=your-openai-api-key
# GOOGLE_API_KEY=your-google-api-key
```

`pyproject.toml` de `python/`:

```toml
# Only needed so uv recognizes this as a project — not a publishable package
[project]
name = "lang-chat"
version = "0.1.0"
requires-python = ">=3.11,<3.14"

dependencies = [
    # Agent framework
    "deepagents==0.5.9",
    "langgraph>=1.0.0,<2.0",
    "langchain>=1.3.12,<2.0",
    "langchain-core>=1.3.3,<2.0",
    "langsmith>=0.10.2",
    "langchain-mcp-adapters",
    "langgraph-sdk",

    # Model providers — all installed, uncomment the one you want in agent/agent.py
    "langchain-google-genai",   # Gemini (default — generous free tier)
    "langchain-openai",         # OpenAI
    "langchain-anthropic",      # Anthropic
    "langchain-ollama",         # Ollama (local models)

    # UI server
    "fastapi",
    "uvicorn[standard]",
    "python-dotenv",

    # LangGraph local dev
    "langgraph-cli[inmem]>=0.4.0",

    # deepagents CLI (m6 / dacli_tutor)
    "deepagents-cli==0.0.57",
]

[tool.ruff]
lint.select = ["E", "F", "I", "UP"]
lint.ignore = ["T201", "E501", "UP006", "UP007"]
```

**Notas sacadas del repositorio (no de la lección):** el modelo del Tutor es `anthropic:claude-sonnet-4-6` (`deep_tutor/agent/agent.py` y `m6/dacli_tutor/deepagents.toml`); en `agent.py` hay dos líneas comentadas con alternativas (OpenAI, Google). `pyproject.toml` fija `deepagents==0.5.9` y `deepagents-cli==0.0.57`.

## Adaptación a tu configuración (DeepSeek) — sugerencia mía, NO probada

El curso usa Anthropic. Si prefieres DeepSeek, una posible adaptación sería (**no es del curso y no la he probado**):

- Añadir `DEEPSEEK_API_KEY` al `.env`.
- Instalar el integrador de LangChain para DeepSeek (`langchain-deepseek`; **no está** en el `pyproject.toml` del curso).
- Sustituir en `deep_tutor/agent/agent.py` la línea del modelo por `model = init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)`.
- En el Módulo 6, cambiar `model` en `deepagents.toml` por `"deepseek:deepseek-chat"` (**no sé si la CLI de deepagents acepta ese proveedor**; habría que comprobarlo).

No he verificado que `deepseek-chat` soporte bien el uso de herramientas/skills del Tutor. Los despliegues en la nube enviarían `DEEPSEEK_API_KEY` a través del campo `env` de `langgraph.json` (no es una variable reservada).

## Siguiente

`01-Modulo-1-Desplegar-un-agente.md`

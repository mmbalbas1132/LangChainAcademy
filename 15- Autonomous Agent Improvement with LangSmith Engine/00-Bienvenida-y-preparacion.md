# Bienvenida y preparación · Autonomous Agent Improvement with LangSmith Engine

> **Curso:** Autonomous Agent Improvement with LangSmith Engine (LangChain Academy)
> **Fuentes:** lecciones oficiales en texto (páginas de `langchain-ai.github.io/lca-lessons/engine/`, incrustadas en la plataforma) y repositorio público `langchain-ai/lca-engine` (commit `e5587dd`). Página: https://academy.langchain.com/courses/take/langsmith-engine
> **Nota de fidelidad:** este curso se imparte con **lecciones en texto**, cada una con un vídeo de Descript cuyo enlace se indica pero **sin transcripción accesible** (no se resume); tampoco hay texto en «Course Introduction» ni «Course Conclusion» (vídeos). Se traduce la **versión en texto**. Los bloques de código, comandos y rutas van **sin modificar** (el curso es solo Python). Las imágenes no se incluyen. El curso no tiene cuestionarios; la encuesta final no se incluye. Todo lo relativo a la interfaz de Engine procede únicamente del texto de las lecciones: **no se ha probado en una cuenta real**.

## Qué es este curso

Curso de LangChain Academy sobre **LangSmith Engine**: un asistente que escanea tus trazas de producción, las agrupa en incidencias y redacta correcciones como pull requests, dentro del ciclo ADLC (Build → Test → Deploy → Monitor). Se sigue a un agente de reclutamiento de la empresa ficticia Northpoint.

| Parte | Tema | Lecciones |
|---|---|---|
| Preparación | Entorno | Getting Set Up (Python) |
| Módulo 1 | ADLC y agente | What is the ADLC?, Creating a Recruiting Agent |
| Módulo 1 | Engine | Setting Up Engine, Build, Test, Deploy |
| Módulo 1 | Monitor y tarea | Monitor, Homework |

«Course Introduction» (vídeo, 2 min) y «Course Conclusion» son vídeos sin texto accesible.

## Preparación (lección oficial «Getting Set Up · Python»)

## Preparación (Python)

**Accede al repositorio del curso aquí:** [github.com/langchain-ai/lca-engine](https://github.com/langchain-ai/lca-engine)

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/Pxl90eyqp1h

### Lo que necesitas

¡Te damos la bienvenida al curso de LangSmith Engine de LangChain Academy! En esta lección haremos un fork y clonaremos el repositorio, instalaremos tus herramientas y pondremos tus claves en su sitio.

* **Un navegador** — se recomienda Chrome
* **Python 3.11+** — `uv` instala la versión correcta por ti
* **[uv](https://docs.astral.sh/uv/)** — el gestor de paquetes que usamos a lo largo del curso
* **Una cuenta de GitHub** — para hacer un fork del repositorio del curso
* **Una cuenta de LangSmith** — donde llegarán tus trazas
* **Dos claves de API** — LangSmith y OpenAI

También querrás un **editor de código** para leer y ejecutar el código. Usamos VS Code, que es gratuito y multiplataforma, pero Cursor o el que ya uses funciona igual de bien.

> **Aviso sobre tu plan de LangSmith.** Configuraremos Engine en una lección posterior, pero ve planificándolo: **Engine requiere un plan LangSmith Plus o superior.** Una cuenta gratuita sirve para ejecutar el agente y ver trazas, pero te conviene actualizar el plan antes de empezar a usar Engine. Consulta el [desglose de precios de LangSmith](https://www.langchain.com/pricing-langsmith).

### Las claves de API

Necesitas dos claves:

* **`LANGSMITH_API_KEY`** — envía las trazas del agente a tu cuenta para que podamos inspeccionarlas después. Crea una cuenta de [LangSmith](https://smith.langchain.com/) si no tienes una y luego crea una clave de API. Empieza por `lsv2_`.
* **`OPENAI_API_KEY`** — permite a tu agente llamar a un modelo. [Regístrate aquí para obtener una clave de API de OpenAI](https://platform.openai.com/api-keys).

*(Imágenes: página de inicio de LangSmith con Settings marcado en la barra lateral izquierda, y página de claves de API con «API Keys» y el botón «+ API Key» marcados.)*

Otros proveedores como Anthropic y Google también funcionan, pero las salidas no coincidirán línea por línea con las demos. Para seguir el curso lo más fielmente posible, quédate con OpenAI, que además es bastante barato para un proyecto de este tamaño.

> **Nunca subas tus claves a git.** Viven en tu archivo `.env` local, que el repositorio ya mantiene fuera de git. Guárdalas a mano, de todos modos, porque reutilizamos algunas más adelante.

Para más información sobre LangSmith, consulta nuestra [documentación](https://docs.langchain.com/langsmith/observability).

### Por qué uv

`uv` es un gestor de paquetes de Python rápido que instala el Python correcto, crea el entorno virtual y descarga todas las dependencias desde un único archivo de bloqueo, de modo que todo el mundo termina con la misma configuración.

Instálalo con la línea que corresponda a tu sistema:

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# macOS with Homebrew
brew install uv

# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Consulta la [documentación de instalación de uv](https://docs.astral.sh/uv/getting-started/installation/) para instrucciones completas.

### Fork, clonar y configurar

**No clones directamente nuestro repositorio. Haz primero un fork**, para que más adelante los pull requests de Engine puedan aterrizar en un repositorio tuyo.

Ve a [github.com/langchain-ai/lca-engine](https://github.com/langchain-ai/lca-engine) y haz clic en **Fork**. Luego clona tu fork y entra en el repositorio:

```bash
git clone https://github.com/your-username/lca-engine.git
cd lca-engine
```

Copia la plantilla a tu propio archivo de entorno:

```bash
cp .env.example .env
```

Después rellena tus claves. Pon `LANGSMITH_TRACING` a `true` para que se envíen las trazas:

```bash
# LangSmith: tracing and observability
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=lca-engine
# Non-US region? Uncomment your endpoint (else your API key won't authenticate):
# LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com    # GCP EU
# LANGSMITH_ENDPOINT=https://apac.api.smith.langchain.com  # GCP APAC

# Model provider API keys: set the one you're using
OPENAI_API_KEY=your-openai-api-key
# ANTHROPIC_API_KEY=your-anthropic-api-key
# GOOGLE_API_KEY=your-google-api-key

# App-level config: default dataset for eval.py
DATASET_NAME=lca-engine-dataset
```

Este curso usa `load_dotenv(override=True)`; los valores de `.env` siempre prevalecen sobre las variables de entorno del sistema operativo.

### Instalar y verificar

Ahora instala todo y verifica:

```bash
uv sync
uv run python env_utils.py
```

Si tus claves se imprimen enmascaradas y nada dice `<not set>`, todo está bien. Si te sale un `ModuleNotFoundError`, ejecutaste `python` a secas en lugar de `uv run python`. Consulta más abajo [Problemas de verificación de la preparación](#setup-verification-issues).

---

### Detalles de la preparación

#### Problemas de verificación de la preparación

ImportError al ejecutar env\_utils.py

Si ves `ModuleNotFoundError: No module named 'dotenv'`, probablemente estás ejecutando Python fuera del entorno virtual.

**Solución:** Usa `uv run python env_utils.py` (recomendado), o activa antes el entorno virtual:
- macOS/Linux: `source .venv/bin/activate`
- Windows: `.venv\Scripts\activate`

Una clave aparece como <not set>

La clave existe en `.env.example` pero no tiene valor en tu archivo `.env`.

**Solución:** Abre `.env` y rellena el valor que falta.

Errores de trazado de LangSmith

Si ves errores de trazado en tiempo de ejecución, comprueba que tanto `LANGSMITH_TRACING=true` como una `LANGSMITH_API_KEY` válida están definidos en tu archivo `.env`. Si aún no tienes cuenta de LangSmith, pon `LANGSMITH_TRACING=false` para desactivar el trazado hasta que la tengas.

Versión de Python incorrecta

El curso requiere Python 3.11–3.14.

**Solución:** Ejecuta `uv sync`; instalará automáticamente la versión correcta de Python.

---

### Resumen

* Necesitas Chrome, Python 3.11+, uv, una cuenta de GitHub, una cuenta de LangSmith y dos claves de API (LangSmith + OpenAI).
* **Engine requiere un plan LangSmith Plus o superior.** Una cuenta gratuita sirve para todo lo anterior a ese punto.
* Haz un **fork** del repositorio del curso antes de clonar, para que los pull requests de Engine aterricen en un repositorio tuyo.
* Copia `.env.example` a `.env`, rellena tus claves y luego ejecuta `uv sync` y `uv run python env_utils.py` para verificar.

### Siguiente

El siguiente módulo introduce el Ciclo de Vida del Desarrollo de Agentes (ADLC) y empezamos a construir el agente de reclutamiento.

---

### Referencias

**Documentación:**
- [Instalación de uv](https://docs.astral.sh/uv/getting-started/installation/)
- [LangSmith](https://smith.langchain.com/)
- [Precios de LangSmith](https://www.langchain.com/pricing-langsmith)
- [Repositorio del curso: langchain-ai/lca-engine](https://github.com/langchain-ai/lca-engine)

`.env.example` del repositorio:

```bash
# Copy to .env and fill in your own values. Do NOT commit the real .env.

# LangSmith: Tracing and Observability
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=lca-engine
# Non-US region? Uncomment your endpoint (else your API key won't authenticate):
# LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com    # GCP EU
# LANGSMITH_ENDPOINT=https://apac.api.smith.langchain.com  # GCP APAC

# Model provider API keys: set the one you're using
OPENAI_API_KEY=your-openai-api-key
# ANTHROPIC_API_KEY=your-anthropic-api-key
# GOOGLE_API_KEY=your-google-api-key

# App-level config: default dataset for eval.py
DATASET_NAME=lca-engine-dataset
```

`pyproject.toml`:

```toml
[project]
name = "lca-engine"
version = "0.1.0"
description = "Recruiting assistant agent"
requires-python = ">=3.11"
dependencies = [
    "langsmith>=0.1.100",
    "python-dotenv>=1.0.0",
    "langchain>=1.0",
    "langgraph>=1.0",
    "langgraph-cli>=0.4.9",
    "langgraph-api>=0.5.37",
    "langchain-openai>=0.2.0",
    "langchain-core>=0.3.0",
    "pydantic>=2.0",
    "deepagents>=0.6,<0.7",
]

[dependency-groups]
dev = [
    "ipykernel>=6.29",
]
```

**Notas sacadas del repositorio (no de la lección):** el agente usa `ChatOpenAI(model=MODEL_NAME, temperature=0)` con `MODEL_NAME = "gpt-4o-mini"` (`recruiting_agent/recruiting_agent.py`), con `langchain-openai` y `deepagents>=0.6,<0.7`. `.env.example` deja comentadas las claves de Anthropic y Google.

## Adaptación a tu configuración (DeepSeek) — sugerencia mía, NO probada

El curso usa OpenAI y la lección avisa de que con otros proveedores las salidas no coincidirán con las demos. Una posible adaptación a DeepSeek (**no es del curso y no la he probado**):

- Añadir `DEEPSEEK_API_KEY` al `.env` e instalar `langchain-deepseek` (no está en el `pyproject.toml`).
- En `recruiting_agent/recruiting_agent.py` sustituir las dos instancias de `ChatOpenAI(model=MODEL_NAME, temperature=0)` (el modelo del agente y el del puntuador `_scoring_llm`) por `init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)`. **El puntuador usa `with_structured_output`; no he comprobado que funcione igual con DeepSeek.**
- Más importante: Engine y los evaluadores de LangSmith usan sus propios modelos; **no sé si LangSmith admite DeepSeek como proveedor para ellos** ni qué clave necesita Engine. Compruébalo en la propia interfaz antes de apoyarte en ello.
- Las trazas de los laboratorios se suben ya hechas, así que el modelo del agente solo importa si ejecutas `run.py`/`run_homework.py` u `eval.py` (el experimento sí ejecuta el agente).

## Siguiente

`01-ADLC-y-el-agente-de-reclutamiento.md`

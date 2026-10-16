# Introduction to LangChain - Python · Bienvenida y preparación

> Curso: **Introduction to LangChain - Python** (LangChain Academy, curso «foundation»)
> Fuentes: página «Getting Set Up (Text)» de la plataforma, repositorio público `langchain-ai/lca-lc-foundations` y transcripciones oficiales de los vídeos («Course-Transcripts.txt»).
> Las transcripciones traducidas al español de los vídeos de lecciones están en los documentos de los módulos 1, 2 y 3.
> Los vídeos «Course Overview», «Getting Set Up (Video)», las introducciones de módulo y la «Conclusion» **no aparecen en el archivo de transcripciones**: míralos en la plataforma (no hay texto que documentar).

## Mapa del curso

| Módulo | Tema | Documento |
|---|---|---|
| 0 | Bienvenida y preparación del entorno | este documento |
| 1 | Create Agent: modelos, herramientas, memoria a corto plazo, mensajes multimodales, proyecto Personal Chef | `01-Modulo-1-Create-Agent.md` |
| 2 | Agente avanzado: MCP, contexto y estado, sistemas multiagente, proyecto Wedding Planner | `02-Modulo-2-Agente-Avanzado.md` |
| 3 | Agente listo para producción: middleware, conversaciones largas, Human-in-the-Loop, agentes dinámicos, proyecto Email Assistant, bonus Agent Chat UI | `03-Modulo-3-Agente-para-Produccion.md` |

Estructura de lecciones en la plataforma (orden real):

- Course Overview (vídeo, 3 min) · Getting Set Up (Text) · Getting Set Up (Video, 4 min) · Module 0 Resources · Course Transcripts (descarga)
- **Módulo 1:** Introduction (vídeo) · Resources · L1 Foundational Models · L2 Tools · L3 Short-Term Memory · L4 Multimodal Messages · L5 Personal Chef (Project) · Feedback Survey
- **Módulo 2:** Introduction · Resources · L1 Model Context Protocol (MCP) · L2 Context and State · L3 Multi-Agent Systems · L4 Wedding Planner (Project) · Feedback Survey
- **Módulo 3:** Introduction · Resources · L1 What is Middleware? · L2 Managing Long Conversations · L3 Human In The Loop · L4 Dynamic Agents · L5 Email Assistant (Project) · L6 Agent Chat UI (Bonus) · Feedback Survey
- Conclusion (vídeo)

## Requisitos (según la página de setup)

- Navegador **Chrome** recomendado y **git** recomendado.
- Gestor de paquetes/proyectos: **uv** (recomendado) o **pip**. Nota del curso: `uv` también es necesario en el Módulo 2, Lección 1, para ejecutar un servidor MCP con `uvx`.
- **Python >=3.12, <3.14** (si usas `uv`, él se ocupa de la versión).
- Cuenta de **OpenAI** (de pago, aunque el coste del curso es pequeño). Opcionales: Anthropic y Google (solo se usan una vez en el Módulo 1, Lección 1).
- Cuenta de **Tavily** (búsqueda web; tiene nivel gratuito) → `TAVILY_API_KEY`.
- Opcional: cuenta de **LangSmith** para trazas y evaluación.

## Instalación

```bash
# 1. Clonar el repositorio del curso
git clone --depth 1 https://github.com/langchain-ai/lca-lc-foundations.git
cd lca-lc-foundations

# 2. Crear el .env a partir del ejemplo
cp example.env .env

# 3. Entorno virtual + dependencias (uv, recomendado)
uv sync
# (la página de setup también ofrece una variante con pip; el repo incluye requirements.txt)
```

### Contenido de `example.env`

```dotenv
# Manual installs for checking: uv

# Required
OPENAI_API_KEY='your_openai_api_key_here'
TAVILY_API_KEY='your_tavily_api_key_here'

# optional, only used in Module 1, Lesson 1 once
ANTHROPIC_API_KEY='your_anthropic_api_key_here'
GOOGLE_API_KEY='your_google_api_key_here'

# Optional for evaluation and tracing
LANGSMITH_API_KEY='your_langsmith_api_key_here'
# uncomment to set tracing to true when you set up your LangSmith account
# LANGSMITH_TRACING=true
LANGSMITH_PROJECT=lca-lc-foundation
# Uncomment the following if you are on the EU instance:
#LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com
```

Notas de la página de setup:
- El curso usa `python-dotenv` (`load_dotenv()`) dentro de los notebooks: las claves **no** tienen que estar en el entorno global del sistema.
- Si ya tienes claves en el entorno del sistema, pueden **entrar en conflicto** con las del `.env`: por defecto `load_dotenv()` no sobrescribe variables ya existentes. El script de verificación detecta y avisa de estos conflictos.
- Si activas `LANGSMITH_TRACING=true`, necesitas un `LANGSMITH_API_KEY` válido (el script de verificación avisa si falta).
- Modelos: el curso usa principalmente **`gpt-5-nano`** (muy barato). Puedes usar otros proveedores, pero tendrás que cambiar las claves del `.env` y **hacer algunos cambios de código**.

### Dependencias principales (`pyproject.toml`)

`requires-python = ">=3.12,<3.14"` y, entre otras: `langchain>=1.3.10`, `langchain-openai>=1.1.14`, `langchain-anthropic>=1.4.6`, `langchain-google-genai>=3.1.0`, `langchain-google-vertexai>=3.0.3`, `langchain-community>=0.4.1`, `langchain-mcp-adapters>=0.1.13`, `langgraph>=1.0.3`, `langgraph-cli>=0.4.9`, `langgraph-api>=0.5.37`, `langsmith>=0.8.18`, `tavily-python>=0.7.13`, `pypdf>=6.13.3`, `langchain-text-splitters>=1.1.2`, `mcp>=1.21.1,<2`, `mcp_server_time<=2026.7.10`, `python-dotenv>=1.2.0`, `jupyterlab>=4.5.9`, `ipywidgets>=8.1.8`, `sounddevice>=0.5.3`, `scipy>=1.16.3`.

## Verificación del entorno

```bash
uv run python env_utils.py
```

El script comprueba:
- ✅ Ubicación y versión del ejecutable de Python (>=3.12, <3.14)
- ✅ Que el entorno virtual está activado
- ✅ Que los paquetes requeridos están instalados con las versiones correctas
- ✅ Que los paquetes están en el `site-packages` de la versión de Python correcta
- ✅ Que las variables de entorno (claves API) están bien configuradas

Problemas que la página prevé: `ImportError` al ejecutar `env_utils.py`, conflictos de variables de entorno, errores de trazado de LangSmith y versión de Python incorrecta.

## Ejecutar los notebooks y Studio

```bash
# Notebooks (Jupyter)
uv run jupyter lab

# LangSmith Studio (opcional): desde notebooks/module-1 o notebooks/module-3
uv run langgraph dev
```

Los notebooks también se pueden abrir en VS Code o derivados (Windsurf, Cursor).

## LangSmith (opcional)

1. Crea una cuenta y una API key de LangSmith.
2. Añade la clave al `.env`.
3. Comprueba que `LANGSMITH_TRACING` está descomentado y en `true`.

Según el vídeo del Módulo 1 (L2), el nivel gratuito permite hasta 5.000 trazas al mes y **no es obligatorio** para el curso; hay enlaces a trazas públicas en algunos notebooks.

## Lista de comprobación

- [ ] Repositorio clonado y `.env` creado
- [ ] `OPENAI_API_KEY` y `TAVILY_API_KEY` rellenadas
- [ ] `uv sync` ejecutado sin errores
- [ ] `uv run python env_utils.py` sin avisos
- [ ] Vídeos de bienvenida y de setup vistos
- [ ] (Opcional) LangSmith configurado

**Siguiente:** Módulo 1 · Create Agent.

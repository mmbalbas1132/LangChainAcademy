# Bienvenida y preparación · Project: Deep Research with LangGraph

> **Curso:** Project: Deep Research with LangGraph (LangChain Academy)
> **Fuentes:** vídeo del módulo, transcripciones oficiales (`Course-Transcripts.txt`), texto "Getting Set Up" y repositorio `langchain-ai/deep_research_from_scratch`. Página: https://academy.langchain.com/courses/take/deep-research-with-langgraph
> **Nota de fidelidad:** el código es el del repositorio, **sin modificar**. Los resúmenes salen del vídeo y del código; las transcripciones están traducidas. Los vídeos de introducción de cada módulo no tienen transcripción en el archivo oficial y no se resumen aquí.

## Qué es este curso

Curso para construir un agente de **deep research** en tres fases (scope → research → write), basado en el repositorio abierto Open Deep Research. El texto oficial habla de «seis módulos»; hay 5 notebooks porque el módulo 1 es solo el vídeo de visión general.

| Módulo | Tema | Notebook |
|---|---|---|
| 1 | Visión general | (vídeo) |
| 2 | Scoping | `1_scoping.ipynb` |
| 3 | Research Agent | `2_research_agent.ipynb` |
| 4 | Research Agent with MCP | `3_research_agent_mcp.ipynb` |
| 5 | Research Supervisor | `4_research_supervisor.ipynb` |
| 6 | Multi-Agent Research System | `5_full_agent.ipynb` |

> Sin transcripción en el archivo oficial: los vídeos «Module N Introduction». Hay además un vídeo «Course Overview» (3 min) en la bienvenida; no he podido confirmar si es el mismo que el del módulo 1 (que sí tiene transcripción, abajo).

## Preparación (texto oficial "Getting Set Up")

- Python 3.11 o superior (opción: `uv venv --python 3.11`), gestor `uv`, y **Node.js con `npx`** (el servidor MCP del notebook 3).
- Cuentas/claves: LangSmith, OpenAI y Tavily (capa gratuita).

```bash
git clone https://github.com/langchain-ai/deep_research_from_scratch
cd deep_research_from_scratch
uv sync
```

Crea un `.env` en la raíz (contenido según el texto oficial):

```env
TAVILY_API_KEY=your_tavily_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
LANGSMITH_API_KEY=your_langsmith_api_key_here
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=deep_research_from_scratch
# opcional, instancia EU:
# LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com
```

```bash
uv run jupyter notebook     # o: source .venv/bin/activate
```

## Mapa del repositorio

**`langgraph.json`**

```json
{
    "dockerfile_lines": [],
    "graphs": {
      "scope_research": "./src/deep_research_from_scratch/research_agent_scope.py:scope_research",
      "research_agent": "./src/deep_research_from_scratch/research_agent.py:researcher_agent",
      "research_agent_mcp": "./src/deep_research_from_scratch/research_agent_mcp.py:agent_mcp",
      "research_agent_supervisor": "./src/deep_research_from_scratch/multi_agent_supervisor.py:supervisor_agent",
      "research_agent_full": "./src/deep_research_from_scratch/research_agent_full.py:agent"
    },
    "python_version": "3.11",
    "env": ".env",
    "dependencies": [
      "."
    ]
  }
```

Grafos: `scope_research`, `research_agent`, `research_agent_mcp`, `research_agent_supervisor`, `research_agent_full`. El código fuente de `src/deep_research_from_scratch/` lo generan los propios notebooks con `%%writefile`.

## Adaptación a tu configuración (DeepSeek)

El vídeo usa Claude 4 Sonnet (agente) y modelos de OpenAI según el notebook. Si prefieres DeepSeek, cambiar a `init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)` con `DEEPSEEK_API_KEY` en `.env` sería lo natural, **pero es una sugerencia mía, no del curso, y no la he probado**; los notebooks usan salida estructurada y varias herramientas enlazadas, y el comportamiento podría variar. Tavily sigue haciendo falta.

## Módulo 1 · Visión general (transcripción)

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático.

**Lance:** Hola, me llamo Lance y te damos la bienvenida a Deep Research con LangGraph. Hemos visto surgir la investigación profunda (*deep research*) como uno de los casos de uso de agentes más populares. OpenAI, Gemini y Anthropic tienen agentes de deep research, y hay muchas implementaciones de código abierto. Estos agentes suelen automatizar la búsqueda y la generación de informes a partir de una gran variedad de posibles fuentes de contexto: pueden ser documentos internos o la web abierta, y se pueden dirigir de muchas formas para producir distintos tipos de informes.

El reto es que la investigación requiere estrategias de búsqueda variables o distintos niveles de profundidad según la petición. Por eso se han utilizado agentes para esta tarea: un agente simplemente usa llamadas a herramientas en un bucle; puede dirigir su propio proceso, puede retroceder y puede condicionar su siguiente paso al resultado de, por ejemplo, la búsqueda anterior. Los agentes son muy flexibles y muy adecuados para la tarea de investigar.

Tenemos un repositorio llamado **Open Deep Research**, bastante popular, uno de los repositorios de código abierto más populares de LangChain; puedes ver el historial de estrellas a lo largo del tiempo. Llevamos trabajando en él más de nueve meses, probando distintas iteraciones. Este curso te guiará por parte de nuestro razonamiento y de lo que hemos aprendido sobre cómo construir agentes en general y, en particular, para este caso de uso de investigación. Algo muy interesante: evaluamos nuestro investigador profundo en **DeepResearch Bench**, un benchmark público para agentes de deep research. Es la implementación de deep research de código abierto con mejor rendimiento en este benchmark, y su puntuación global está a la par de la de algunos de los laboratorios más grandes. Lo bueno es que en este curso aprenderás los fundamentos de cómo lo construimos y las decisiones de diseño detrás de cada paso: aprenderás la filosofía de construir agentes en general y para este caso de uso en particular.

El flujo de Open Deep Research sigue tres grandes pasos: una fase de **alcance** (*scoping*), una fase de **investigación** y una fase de **redacción**, y el curso se divide para explicar cada una por separado. En la primera lección hablaremos del *scoping*: la interacción con el usuario para clarificar la petición de investigación y la generación de un **brief** que captura el alcance. Hablaremos del propio agente de investigación: cómo construirlo, cómo hacerle *prompting* y cómo equiparlo con distintas herramientas, incluido MCP. Luego construiremos un **supervisor de investigación**, lo que da un sistema multiagente, y hablaremos mucho de la filosofía detrás de los sistemas multiagente. Y por último juntaremos todo en un sistema completo, conectando scoping, investigación y redacción, para obtener Open Deep Research. Quiero destacar que aprenderás las decisiones de diseño en lugar de un recorrido de código a fuerza bruta. Hablaremos mucho de construir agentes de investigación, de la filosofía de los sistemas multiagente y también de **evaluación**: cómo evaluar cada subcomponente de forma aislada mientras construyes un agente complejo.

Es beneficioso tener familiaridad con LangGraph y LangSmith. Dejo enlaces al Quickstart de LangGraph, que da una base rápida de cómo funciona, y a otros cursos más profundos de LangGraph y LangSmith; pero conocimientos previos básicos de LangGraph y de LangSmith bastan para entender todo lo que hacemos en este curso. Y con esto, empecemos.

</details>

## Siguiente

`02-Modulo-2-Scoping.md`

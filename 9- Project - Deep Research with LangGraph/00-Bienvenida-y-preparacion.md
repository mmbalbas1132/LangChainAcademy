# 🎓 Project: Deep Research with LangGraph · Bienvenida y preparación

> Curso: **Project: Deep Research with LangGraph** (LangChain Academy).
> Esta carpeta es tu **material de estudio y consulta en español de España**: una guía práctica por módulo, un ejemplo final por módulo y un ejemplo global que reúne todo el código.
> Fuentes: vídeos y transcripciones oficiales, el texto «Getting Set Up» de la plataforma y el repositorio público `langchain-ai/deep_research_from_scratch`. Página del curso: <https://academy.langchain.com/courses/take/deep-research-with-langgraph>. Los vídeos «Module N Introduction» **no tienen transcripción** en el archivo oficial: míralos en la plataforma.

**Leyenda:** 🎓 concepto · 💻 código · ⚠️ trampa · 📌 resumen · 📁 carpeta/archivo · 📘 ampliación oficial

---

## 1. Mapa de la carpeta

```
9- Project - Deep Research with LangGraph/
│
├── 00-Bienvenida-y-preparacion.md      ← estás aquí (índice + puesta en marcha)
├── requirements.txt                    ← dependencias (pip install -r requirements.txt)
├── .env.example                        ← plantilla de claves (cópiala como .env)
├── verificar_entorno.py                ← comprueba Python, paquetes, claves, Node y recursos
│
├── 02-Modulo-2-Scoping/
│   ├── 02-Modulo-2-Scoping-ESTUDIO.md                         ← guía práctica del módulo 2
│   └── 02-Modulo-2-Ejemplo-Final.py                           ← aclaración + brief + jueces LLM
├── 03-Modulo-3-Agente-de-Investigacion/
│   ├── 03-Modulo-3-Agente-de-Investigacion-ESTUDIO.md
│   └── 03-Modulo-3-Ejemplo-Final.py                           ← agente con Tavily + think_tool + compresión
├── 04-Modulo-4-Agente-con-MCP/
│   ├── 04-Modulo-4-Agente-con-MCP-ESTUDIO.md
│   └── 04-Modulo-4-Ejemplo-Final.py                           ← el mismo agente con un servidor MCP de archivos
├── 05-Modulo-5-Supervisor-de-Investigacion/
│   ├── 05-Modulo-5-Supervisor-de-Investigacion-ESTUDIO.md
│   └── 05-Modulo-5-Ejemplo-Final.py                           ← supervisor que delega en paralelo
├── 06-Modulo-6-Sistema-Multiagente-Completo/
│   ├── 06-Modulo-6-Sistema-Multiagente-Completo-ESTUDIO.md
│   └── 06-Modulo-6-Ejemplo-Final.py                           ← scope → research → write y langgraph.json
├── 07-Ejemplo-Global/
│   ├── Ejemplo-Global-Modulos-2-a-6.md                        ← explicación del ejemplo global
│   └── Ejemplo-Global-Modulos-2-a-6.py                        ← «las cafeterías de San Francisco» con TODO el curso
├── resources/
│   └── files/coffee_shops_sf.md        ← documento que investiga el agente del Módulo 4
│
└── _archivo/    ← material conservado, fuera del camino
    ├── transcripciones-originales/   ← las transcripciones completas de los módulos 2 a 6, sin tocar
    └── redundantes/                  ← bienvenida anterior, resumen y recopilación de código (ya cubiertos por las guías)
```

📌 **Regla de oro:** los ejemplos finales calculan sus rutas desde su propia ubicación (también `resources/files/`), así que puedes lanzarlos **desde cualquier carpeta**. Los fragmentos sueltos de las guías asumen que ejecutas desde **esta carpeta raíz**.

⚠️ `resources/files/coffee_shops_sf.md` procede del repositorio oficial del curso (carpeta `src/deep_research_from_scratch/files/`) y se ha copiado aquí sin cambios.

---

## 2. Cómo estudiar (orden recomendado)

| Paso | Qué hacer | Archivo |
|---|---|---|
| 1 | Prepara el entorno (sección 4) | este documento |
| 2 | Estudia el módulo: teoría → código → tabla de conceptos | `0X-…-ESTUDIO.md` |
| 3 | Ejecuta y modifica el ejemplo final del módulo | `0X-…-Ejemplo-Final.py` |
| 4 | Repite con los módulos siguientes (cada uno asume el anterior) | |
| 5 | Cierra con el ejemplo global: es la prueba de que lo has integrado | `07-Ejemplo-Global/` |
| Consulta | Dudas puntuales mientras programas | tabla de conceptos, trampas y lista de comprobación al final de cada guía |
| Fuente | Texto íntegro de las transcripciones | `_archivo/transcripciones-originales/` |

### Mapa del curso

El flujo de **Open Deep Research** tiene tres fases —**scope → research → write**— y el curso las construye por separado antes de juntarlas. El texto oficial habla de «seis módulos»; hay cinco con código porque el **Módulo 1 es solo un vídeo de visión general** (su resumen está al final de este documento).

| Módulo | Tema | Qué construyes | Notebook original | Guía |
|---|---|---|---|---|
| 1 | Visión general | (solo vídeo) | – | resumen al final |
| 2 | Scoping | Aclaración con el usuario + brief de investigación + jueces LLM | `1_scoping.ipynb` | `02-Modulo-2-Scoping/` |
| 3 | Research Agent | Agente que busca en la web (`tavily_search`, `think_tool`) y comprime | `2_research_agent.ipynb` | `03-Modulo-3-Agente-de-Investigacion/` |
| 4 | Research Agent with MCP | El mismo agente con herramientas de un servidor MCP | `3_research_agent_mcp.ipynb` | `04-Modulo-4-Agente-con-MCP/` |
| 5 | Research Supervisor | Supervisor que reparte el trabajo en paralelo | `4_research_supervisor.ipynb` | `05-Modulo-5-Supervisor-de-Investigacion/` |
| 6 | Multi-Agent Research System | Scope + research + informe final, y `langgraph dev` | `5_full_agent.ipynb` | `06-Modulo-6-Sistema-Multiagente-Completo/` |

<details>
<summary>Orden real de lecciones en la plataforma</summary>

- Course Overview (vídeo, 3 min) · Getting Set Up (texto)
- **Módulos 1 a 6:** cada uno con un vídeo de introducción («Module N Introduction», sin transcripción) y su contenido: **Overview · Scoping · Research Agent · Research Agent with MCP · Research Supervisor · Multi-Agent Research System**.
- No he podido confirmar si el vídeo «Course Overview» de la bienvenida es el mismo que el del Módulo 1.
</details>

---

## 3. Qué necesitas

| Requisito | Detalle |
|---|---|
| **Python** | `>=3.11, <3.14` según el curso (tu entorno compartido usa 3.14; ver 4.1) |
| **Cuenta de OpenAI** | De pago. Modelos del curso: `gpt-4.1` (scoping, compresión, informe, jueces) y `gpt-4.1-mini` (resumen de páginas) → `OPENAI_API_KEY` |
| **Cuenta de Anthropic** | De pago. Modelo del curso: `claude-sonnet-4-6` (supervisor e investigadores) → `ANTHROPIC_API_KEY` |
| **Cuenta de Tavily** | Capa gratuita disponible → `TAVILY_API_KEY` |
| **Node.js con `npx`** | Solo para el Módulo 4 (servidor MCP `@modelcontextprotocol/server-filesystem`); la primera vez descarga el paquete de npm |
| Opcional · LangSmith | Evaluaciones (Módulos 2, 3 y 5), trazas y Studio. Nivel gratuito → `LANGSMITH_API_KEY` |
| Opcional · `langgraph-cli[inmem]` | Servidor local `langgraph dev` (Módulo 6; ya en `requirements.txt`) |
| Navegador y `git` | `git` solo si quieres clonar el repositorio del curso |

⚠️ Las demos de los ejemplos finales y del global **hacen llamadas reales a modelos y a Tavily** (cuestan dinero); un sistema multiagente consume muchos más *tokens* que un chat. La sección 4.5 indica cuáles son gratuitas y cuáles caras.

---

## 4. Puesta en marcha (5 pasos)

### 4.1 Entorno virtual (compartido en la raíz de `LangChainAcademy`)

📁 Esta carpeta cuelga de `LangChainAcademy/`, que ya tiene un **entorno virtual compartido** (`LangChainAcademy/.venv`, Python 3.14 en Windows) y un **`.env` compartido** para todos los cursos. **No hace falta crear otros**: actívalo y completa lo que falte.

```powershell
# Desde la carpeta de este curso, en PowerShell (Windows)
..\.venv\Scripts\Activate.ps1          # en CMD: ..\.venv\Scripts\activate.bat

# Instala/actualiza lo que necesita este curso (langchain-anthropic, tavily-python, langchain-mcp-adapters…)
pip install -r requirements.txt
```
```bash
# Linux / macOS / WSL
source ../.venv/bin/activate
pip install -r requirements.txt
```

⚠️ **Versión de Python.** El curso declara `>=3.11, <3.14` y tu entorno usa **3.14**. Los ejemplos se probaron en **Python 3.13** (LangGraph 1.2.18, LangChain 1.4.7, `langgraph-cli` 0.4.40); **no se han probado en 3.14**. Además, `langgraph.json` del curso fija `python_version: 3.11`, y la CLI admite de 3.11 a 3.13. Si algún paquete diera problemas (sobre todo `langgraph dev` del Módulo 6), crea un entorno con Python 3.13 (`py -3.13 -m venv .venv313`) y repite el `pip install -r requirements.txt` (esto es una sugerencia: no se ha creado ningún entorno nuevo).

💻 Si quisieras un entorno **solo para este curso**: `python -m venv .venv` dentro de esta carpeta y el mismo `pip install -r requirements.txt`. Alternativa con `uv`: `uv venv` y `uv pip install -r requirements.txt`.

### 4.2 Claves (`.env`)

Las claves viven en **un único `.env`** en la raíz de `LangChainAcademy/` (ya lo tienes; está ignorado por git). Todos los ejemplos llaman a `load_dotenv()`, que busca el `.env` **hacia arriba** desde la ubicación del propio script, así que lo encuentran desde cualquier subcarpeta.

Para este curso necesitas, como mínimo:

```dotenv
OPENAI_API_KEY=...        # scoping, resumen, compresión, informe y jueces
ANTHROPIC_API_KEY=...     # supervisor e investigadores
TAVILY_API_KEY=...        # búsqueda web

# Opcionales
LANGSMITH_API_KEY=...     # evaluaciones y trazas
LANGSMITH_TRACING=true    # actívalo solo si hay clave válida
DEEPSEEK_API_KEY=...      # solo si cambias el modelo a DeepSeek (sección 5)
```

📁 `.env.example` (en esta carpeta) es solo una **plantilla de referencia** con las variables del curso; úsala únicamente si montas el entorno desde cero (cópiala como `.env`). La configuración general de todos los cursos (claves, regiones de LangSmith, DeepSeek…) está en [`../Configuracion-inicial-de-entornos.md`](../Configuracion-inicial-de-entornos.md).

### 4.3 Comprobar los recursos

El único recurso es `resources/files/coffee_shops_sf.md` (ya incluido), que investiga el agente del Módulo 4. Si quieres seguir los notebooks originales, clona el repositorio oficial:

```bash
git clone https://github.com/langchain-ai/deep_research_from_scratch
cd deep_research_from_scratch
uv sync                      # o: pip install -e .
```

⚠️ Los ejemplos de esta carpeta son **autocontenidos** (llevan sus prompts, herramientas y utilidades en español): **no necesitan** clonar nada.

### 4.4 Verificar el entorno

```bash
python verificar_entorno.py
```

El script (sin gastar tokens) comprueba:

- ✅ Versión de Python (3.11 a 3.13) y entorno virtual activo
- ✅ Paquetes obligatorios instalados (y avisa de los de cada módulo y los opcionales que falten)
- ✅ `.env` encontrado y `OPENAI_API_KEY`, `ANTHROPIC_API_KEY` y `TAVILY_API_KEY` rellenas (nunca imprime su valor)
- ✅ Conflictos entre variables del sistema y las del `.env`
- ✅ `node`/`npx` (Módulo 4) y `langgraph` (Módulo 6) en el `PATH`
- ✅ El recurso `resources/files/coffee_shops_sf.md`

Termina con código 0 si no hay errores. Los ⚠️ son avisos y no impiden trabajar.

### 4.5 Ejecutar los ejemplos

```bash
python 02-Modulo-2-Scoping/02-Modulo-2-Ejemplo-Final.py grafo esquemas       # sin claves
python 03-Modulo-3-Agente-de-Investigacion/03-Modulo-3-Ejemplo-Final.py herramientas grafo
python 04-Modulo-4-Agente-con-MCP/04-Modulo-4-Ejemplo-Final.py grafo servidor # servidor: necesita Node
python 05-Modulo-5-Supervisor-de-Investigacion/05-Modulo-5-Ejemplo-Final.py estructura
python 06-Modulo-6-Sistema-Multiagente-Completo/06-Modulo-6-Ejemplo-Final.py estructura
python 07-Ejemplo-Global/Ejemplo-Global-Modulos-2-a-6.py                      # herramientas + estructura
```

Sin argumentos, cada ejemplo ejecuta solo sus demos **baratas**; `todo` lanza todas. Una demo cuyo requisito falta (una clave, Node…) se **omite con un mensaje**.

| Ejemplo | Demos | Coste / requisitos |
|---|---|---|
| Módulo 2 | `grafo` · `esquemas` · `scoping` · `juez` · `evaluacion` | `scoping` y `juez`: OpenAI (bajo); `evaluacion`: LangSmith y **crea un dataset en tu cuenta** |
| Módulo 3 | `herramientas` · `grafo` · `siguiente_paso` · `investigar` · `evaluacion` | `siguiente_paso`: Anthropic (bajo); `investigar`: Anthropic + OpenAI + Tavily (medio) |
| Módulo 4 | `grafo` · `servidor` · `investigar` | `servidor`: Node, sin modelo; `investigar`: Node + modelos (medio) |
| Módulo 5 | `estructura` · `paralelismo` · `supervisar` · `evaluacion` | `paralelismo`: Anthropic (bajo); `supervisar`: las tres claves (**alto**) |
| Módulo 6 | `estructura` · `informe` | `informe`: las tres claves (**alto**) |
| Global | `herramientas` · `estructura` · `alcance` · `juez` · `siguiente_paso` · `investigar` · `archivos` · `investigar-archivos` · `paralelismo` · `supervisar` · `informe` · `evaluacion` | Ver [`07-Ejemplo-Global/`](07-Ejemplo-Global/Ejemplo-Global-Modulos-2-a-6.md); `todo` **no es barato** |

Todas las demos se ejecutaron con un **modelo simulado**; ninguna con OpenAI, Anthropic, Tavily o LangSmith reales (y no se ha medido el coste real).

---

## 5. Notas que conviene recordar

- **Idioma:** prompts, descripciones de tools y salidas de los ejemplos están en **español de España** (en el curso original están en inglés). Los *nombres* de funciones, tools, campos de estado, nodos y claves de `langgraph.json` se mantienen en inglés (son identificadores técnicos).
- **Código corregido respecto al curso:** el prompt del investigador usa `{date}` y `{research_topic}` pero el código del curso no los rellena; en los ejemplos sí se rellenan. En `criteria_1` del Módulo 2 faltaba una coma. Cada guía lo señala donde ocurre.
- **Nombres del curso → nombres en los ejemplos** (útil si consultas el repositorio o la recopilación archivada): `summarization_model` → `modelo_resumen()` (`MODELO_RESUMEN`); `supervisor_model` → `modelo_supervisor()`; `writer_model` → `modelo_redactor()` (`MODELO_REDACTOR`); `get_mcp_client()` → `obtener_cliente_mcp()`; `get_current_dir()` → `DIRECTORIO_ARCHIVOS`; la función interna `execute_tools()` del `tool_node` del Módulo 4 → el cuerpo `async` de `tool_node`. Los modelos se crean de forma perezosa (al primer uso), no al importar.
- **Claves del sistema vs. `.env`:** `load_dotenv()` **no sobrescribe** variables que ya existan en el sistema. Si una clave del sistema es distinta, gana la del sistema (el verificador te avisa).
- **LangSmith:** si activas `LANGSMITH_TRACING=true`, necesitas un `LANGSMITH_API_KEY` válido. Si tu cuenta está en la UE, descomenta `LANGSMITH_ENDPOINT` en la plantilla.
- **MCP:** el servidor de archivos se lanza con `npx`; `langchain-mcp-adapters` está **archivado** en GitHub (su sucesor es `langchain[mcp]`); los ejemplos usan `langchain-mcp-adapters` como el curso. No se ha probado `npx` en Windows.
- **Otros proveedores (DeepSeek):** el curso usa Claude 4 Sonnet (agente) y modelos de OpenAI. Cambiar una línea `MODELO_*` a `init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)` (con `pip install langchain-deepseek` y `DEEPSEEK_API_KEY`) sería lo natural, pero es una **sugerencia mía, no del curso, y no la he probado**: el flujo usa salida estructurada y varias herramientas enlazadas, y puede comportarse distinto. Tavily sigue haciendo falta.
- **`langgraph dev`:** crea una carpeta `.langgraph_api` junto al `langgraph.json`; no la subas a git. Escucha en el puerto **2024**; si está ocupado elige otro (mira la línea «🚀 API» de su salida).

### `langgraph.json` del repositorio (para leerlo; el Módulo 6 lo explica)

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

### Dependencias principales (versiones mínimas del `pyproject.toml` del curso)

`langgraph>=1.0.0`, `langchain>=1.0.0`, `langchain-openai>=1.0.0`, `langchain-anthropic>=1.0.0`, `langchain_community>=0.4`, `langchain_tavily>=0.2.12`, `langchain_mcp_adapters>=0.1.11`, `pydantic>=2.0.0`, `tavily-python>=0.5.0`; solo para notebooks: `jupyter`, `ipykernel`, `rich`. ⚠️ Los ejemplos usan `tavily` y `langchain_mcp_adapters`, no `langchain_tavily`.

---

## 6. Problemas frecuentes

| Síntoma | Causa probable | Solución |
|---|---|---|
| `ModuleNotFoundError` | Entorno no activado o dependencias sin instalar | Activa `.venv` y `pip install -r requirements.txt` |
| `AuthenticationError` / 401 | Clave vacía, con el texto de la plantilla o conflicto con una variable del sistema | `python verificar_entorno.py` |
| Una demo «se omite» | Falta una clave (p. ej. `ANTHROPIC_API_KEY`) o Node | Es intencionado: el mensaje dice qué falta |
| La demo de MCP no responde en 120 s | `npx` descargando el paquete, o un proxy: el subproceso del servidor solo hereda unas pocas variables de entorno | Revisa red/proxy; ver el Módulo 4 |
| `NotImplementedError` al llamar a una herramienta MCP | Se usó `invoke` síncrono | Usa `ainvoke` (el bucle del Módulo 4 es `async`) |
| `langgraph dev` no arranca o falla al importar | Python 3.14 (no probado) | Crea un entorno con Python 3.13 (ver 4.1) |
| Informe pobre y sin error visible | El supervisor captura los errores de los investigadores | Revisa las notas y las trazas (Módulo 5) |
| `recursion_limit` no hace efecto | Va dentro de `configurable` | Debe ser clave de primer nivel del *config* (Módulo 6) |
| Emojis rotos en la consola de Windows | Codificación de la consola | Los ejemplos fuerzan UTF-8 en la salida |
| La demo `evaluacion` se omite | Falta `LANGSMITH_API_KEY` | Es opcional; `juez` y `siguiente_paso` hacen lo mismo en local |

---

## 7. Lista de comprobación

- [ ] Entorno virtual compartido activado (`..\.venv`)
- [ ] `pip install -r requirements.txt` sin errores
- [ ] `.env` de la raíz con `OPENAI_API_KEY`, `ANTHROPIC_API_KEY` y `TAVILY_API_KEY`
- [ ] `python verificar_entorno.py` sin errores (❌)
- [ ] Node.js con `npx` (para el Módulo 4)
- [ ] Python 3.11–3.13 (o entorno alternativo con 3.13 si hay problemas)
- [ ] Vídeos de bienvenida y de introducción vistos en la plataforma
- [ ] (Opcional) LangSmith configurado

**Siguiente:** [Módulo 2 · Scoping](02-Modulo-2-Scoping/02-Modulo-2-Scoping-ESTUDIO.md).

---

## Anexo · Módulo 1: visión general (solo vídeo)

El Módulo 1 no tiene código: es el vídeo de visión general. Resumen: el flujo de Open Deep Research tiene tres pasos (**scoping**, **investigación**, **redacción**); el curso enseña las **decisiones de diseño** (no un recorrido de código a fuerza bruta), la filosofía de los sistemas multiagente y cómo **evaluar** cada subcomponente por separado; se recomienda conocer LangGraph y LangSmith a nivel básico. Abajo, la transcripción completa.

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático.

**Lance:** Hola, me llamo Lance y te damos la bienvenida a Deep Research con LangGraph. Hemos visto surgir la investigación profunda (*deep research*) como uno de los casos de uso de agentes más populares. OpenAI, Gemini y Anthropic tienen agentes de deep research, y hay muchas implementaciones de código abierto. Estos agentes suelen automatizar la búsqueda y la generación de informes a partir de una gran variedad de posibles fuentes de contexto: pueden ser documentos internos o la web abierta, y se pueden dirigir de muchas formas para producir distintos tipos de informes.

El reto es que la investigación requiere estrategias de búsqueda variables o distintos niveles de profundidad según la petición. Por eso se han utilizado agentes para esta tarea: un agente simplemente usa llamadas a herramientas en un bucle; puede dirigir su propio proceso, puede retroceder y puede condicionar su siguiente paso al resultado de, por ejemplo, la búsqueda anterior. Los agentes son muy flexibles y muy adecuados para la tarea de investigar.

Tenemos un repositorio llamado **Open Deep Research**, bastante popular, uno de los repositorios de código abierto más populares de LangChain; puedes ver el historial de estrellas a lo largo del tiempo. Llevamos trabajando en él más de nueve meses, probando distintas iteraciones. Este curso te guiará por parte de nuestro razonamiento y de lo que hemos aprendido sobre cómo construir agentes en general y, en particular, para este caso de uso de investigación. Algo muy interesante: evaluamos nuestro investigador profundo en **DeepResearch Bench**, un benchmark público para agentes de deep research. Es la implementación de deep research de código abierto con mejor rendimiento en este benchmark, y su puntuación global está a la par de la de algunos de los laboratorios más grandes. Lo bueno es que en este curso aprenderás los fundamentos de cómo lo construimos y las decisiones de diseño detrás de cada paso: aprenderás la filosofía de construir agentes en general y para este caso de uso en particular.

El flujo de Open Deep Research sigue tres grandes pasos: una fase de **alcance** (*scoping*), una fase de **investigación** y una fase de **redacción**, y el curso se divide para explicar cada una por separado. En la primera lección hablaremos del *scoping*: la interacción con el usuario para clarificar la petición de investigación y la generación de un **brief** que captura el alcance. Hablaremos del propio agente de investigación: cómo construirlo, cómo hacerle *prompting* y cómo equiparlo con distintas herramientas, incluido MCP. Luego construiremos un **supervisor de investigación**, lo que da un sistema multiagente, y hablaremos mucho de la filosofía detrás de los sistemas multiagente. Y por último juntaremos todo en un sistema completo, conectando scoping, investigación y redacción, para obtener Open Deep Research. Quiero destacar que aprenderás las decisiones de diseño en lugar de un recorrido de código a fuerza bruta. Hablaremos mucho de construir agentes de investigación, de la filosofía de los sistemas multiagente y también de **evaluación**: cómo evaluar cada subcomponente de forma aislada mientras construyes un agente complejo.

Es beneficioso tener familiaridad con LangGraph y LangSmith. Dejo enlaces al Quickstart de LangGraph, que da una base rápida de cómo funciona, y a otros cursos más profundos de LangGraph y LangSmith; pero conocimientos previos básicos de LangGraph y de LangSmith bastan para entender todo lo que hacemos en este curso. Y con esto, empecemos.

</details>

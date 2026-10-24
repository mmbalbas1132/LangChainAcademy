# Módulo 1 · LangChain Essentials — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** todos los *system prompts*, descripciones de *tools*, preguntas de ejemplo y mensajes de salida de este documento y de su ejemplo final están en **español de España**, y los prompts piden al modelo que responda en ese idioma. Los **nombres** de funciones, tools y campos (`execute_sql`, `calculator`, `is_employee`, `thread_id`…) se mantienen en inglés porque son identificadores técnicos. Excepciones inevitables: los datos de `Chinook.db` (géneros como *Rock* o *Sci-Fi & Fantasy*, nombres de canciones y artistas) están en inglés, y el servidor MCP de hora (`mcp-server-time`) devuelve JSON en inglés; el agente lo traduce al responder.

> 📁 **Dónde ejecutar:** los fragmentos de las lecciones usan rutas como `resources/Chinook.db` y `from sql_db import SQLDatabase`: ejecútalos desde la **carpeta raíz del curso** (la que contiene `sql_db.py` y `requirements.txt`). El ejemplo final (`01-Modulo-1-Ejemplo-Final.py`) calcula esas rutas desde su propia ubicación y **funciona lanzado desde cualquier carpeta**. Guía de preparación: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> **Curso:** *Quickstart - LangChain Essentials - Python* (LangChain Academy) · **Módulo 1** (el curso tiene un único módulo, con 9 laboratorios L1–L9)
> **Qué es este documento:** una reorganización *práctica* del documento `01-Modulo-1-LangChain-Essentials.md` (que se conserva intacto en `_archivo/transcripciones-originales/` con las transcripciones completas de los vídeos).
> **Fuentes:** transcripciones oficiales del curso, notebooks del repositorio `langchain-ai/lca-langchainV1-essentials` (carpeta `python/`) y, donde se indica con 📘, la documentación oficial de LangChain (`docs.langchain.com`).
> **Idioma del código:** comentarios, docstrings, *prompts* y mensajes al modelo están en español de España (en el curso original los *prompts* y las preguntas están en inglés; se han traducido para que todo se ejecute en español).
> **Requisito previo:** haber seguido [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md) (entorno, claves y recursos). No hay módulo anterior.

---

## Cómo usar esta guía

Cada lección sigue siempre el mismo ritmo:

```
🎓 Teoría (lo que explica el vídeo)  →  💻 Código comentado inmediatamente  →  🔍 Qué ha pasado
                                  ↓ (al terminar la lección)
                         📌 Tabla de conceptos explicados
```

| Icono | Significado |
|---|---|
| 🎓 | Explicación teórica, basada en la transcripción del vídeo |
| 💻 | Código listo para copiar y ejecutar (comentado y con docstrings) |
| 🔍 | Lectura del resultado: qué devuelve el código y por qué |
| ⚠️ | Trampa frecuente o precaución |
| 📘 | **Ampliación oficial**: dato verificado en la documentación de LangChain que **no** aparece en el vídeo |
| 📌 | Lista de conceptos de la lección |

> **Regla de fidelidad:** todo lo que no lleva 📘 procede del curso (vídeos, notebooks y repositorio). Lo marcado con 📘 procede de la documentación oficial y se indica expresamente. Lo que es una sugerencia mía se marca como **«Sugerencia (no del curso, sin probar)»**.
> **Cambios respecto a los notebooks:** además de traducir prompts, preguntas y comentarios, los fragmentos se han convertido en **scripts** (los notebooks usan `await` en la raíz y `display(...)`) y se han añadido las importaciones que faltaban entre celdas. La lógica es la misma.

### Índice

| # | Lección | Qué aprenderás |
|---|---|---|
| 0 | [Preparación específica del módulo](#0--preparación-específica-del-módulo) | Qué necesita este curso y qué lo distingue |
| – | [Introducción del curso](#introducción-del-curso-vídeo) | Por qué LangChain y qué vas a construir |
| 1 | [Fast Agent](#lección-1--fast-agent) | Bucle ReAct, `create_agent`, herramienta SQL, contexto de ejecución, Studio |
| 2 | [Modelos y mensajes](#lección-2--modelos-y-mensajes) | Tipos y formatos de mensaje, `ToolMessage`, metadatos |
| 3 | [Streaming](#lección-3--streaming) | Modos `values`, `messages` y `custom` |
| 4 | [Herramientas](#lección-4--herramientas) | `@tool`, `parse_docstring`, descripciones que funcionan |
| 5 | [Herramientas con MCP](#lección-5--herramientas-con-mcp) | `MultiServerMCPClient`, `ainvoke` |
| 6 | [Memoria](#lección-6--memoria) | *Runtime*, `InMemorySaver`, `thread_id` |
| 7 | [Salida estructurada](#lección-7--salida-estructurada) | `response_format` (`TypedDict`, Pydantic…) |
| 8 | [Prompt dinámico (middleware)](#lección-8--prompt-dinámico-middleware) | `@dynamic_prompt` según el contexto |
| 9 | [Human-in-the-loop (middleware)](#lección-9--human-in-the-loop-middleware) | Interrupciones, `approve` / `reject` / `edit` |
| – | [Resumen y chuleta](#resumen-del-módulo-1) | Referencia rápida |
| – | [Ejemplo final integrador](#ejemplo-final-integrador-del-módulo-1) | Un programa con todo lo visto (hace también de «ejemplo global») |

---

## 0 · Preparación específica del módulo

🎓 **Teoría.** El curso es corto y muy práctico: nueve notebooks sobre **una misma base de datos de ejemplo** (Chinook, una tienda de música) y casi siempre sobre el mismo agente SQL. Se divide en tres partes: **(1)** una demostración rápida (L1), **(2)** los bloques básicos de un agente: mensajes, *streaming*, herramientas, MCP, memoria y salida estructurada (L2–L7), y **(3)** la personalización con *middleware* (L8–L9).

| Necesidad | Para qué |
|---|---|
| `OPENAI_API_KEY` en el `.env` de la raíz de `LangChainAcademy` | Todos los laboratorios usan modelos de OpenAI (`gpt-5-nano`, `gpt-5-mini`, `gpt-5`). El curso avisa: con otro modelo puedes obtener resultados inesperados |
| `resources/Chinook.db` | La base de datos de L1, L6, L8 y L9 (copia de la del curso 1) |
| `sql_db.py` (raíz del curso) | Módulo auxiliar oficial del curso: `from sql_db import SQLDatabase` |
| `uv` / `uvx` | Solo la Lección 5: lanza el servidor MCP de hora con `uvx mcp-server-time` |
| Python `>=3.11, <3.14` | Requisito del `pyproject.toml` oficial (tu `.venv` compartido usa 3.14: ver la Bienvenida) |
| `LANGSMITH_API_KEY` (opcional) | Trazas (L4 las usa para ver los metadatos de la herramienta) y Studio (L1) |

💻 **Primera celda de cada notebook** — todos los notebooks empiezan cargando las claves del `.env` y comprobando el entorno:

```python
"""Arranque de cualquier script de este curso: carga las claves del archivo .env."""
from dotenv import load_dotenv

# Lee el .env (lo busca en esta carpeta y hacia arriba) y deja sus variables
# disponibles para LangChain. Por defecto NO sobrescribe variables que ya existan
# en el sistema.
load_dotenv()

# En los notebooks, esta celda llama además a doublecheck_env() y doublecheck_pkgs()
# del módulo env_utils.py del repositorio, que muestran las claves enmascaradas y
# comprueban los paquetes. Aquí lo hace `python verificar_entorno.py`.
```

⚠️ **Los fragmentos de las lecciones no repiten esta celda.** Si los ejecutas como scripts sueltos, **empieza el script con `load_dotenv()`** (o exporta `OPENAI_API_KEY` en tu terminal); si no, `create_agent("openai:…")` fallará por falta de clave.

⚠️ **`sql_db.py` y `langchain-community`.** Los vídeos dicen «importamos la abstracción de base de datos SQL de LangChain Community», pero los notebooks actuales importan `from sql_db import SQLDatabase`: un módulo auxiliar del repositorio que **evita depender de `langchain-community`**, que está en proceso de retirada (importarlo ya lanza un `DeprecationWarning`; ver [langchain-community#674](https://github.com/langchain-ai/langchain-community/issues/674)). En esta carpeta tienes ese módulo (misma lógica, comentarios en español). No necesitas instalar `langchain-community`.

📌 **Conceptos de la preparación**

| Concepto | Explicación |
|---|---|
| Chinook | Base de datos SQLite de ejemplo (tienda de música: artistas, álbumes, pistas, clientes, facturas, empleados…) |
| `sql_db.SQLDatabase` | Envoltorio mínimo sobre SQLAlchemy con `from_uri`, `run`, `get_usable_table_names` y `get_table_info` |
| `.env` | Claves de API (un único archivo, en la raíz de `LangChainAcademy`) |

---

## Mapa mental del módulo

```
                       ┌─────────────────────── AGENTE: create_agent(...) ──────────────────────┐
                       │                                                                         │
 Usuario ──mensaje────►│   ┌──────────┐  ¿necesito una tool?  ┌────────────────┐                 │
 (L.2: formatos)       │   │  MODELO  │──────────────────────►│  HERRAMIENTAS  │ L.4             │
                       │   │ (L.1/L.2)│◄───── observación ────│  @tool         │                 │
                       │   └────┬─────┘                       │  MCP (L.5)     │                 │
                       │        │                             └────────────────┘                 │
                       │        │  system_prompt (L.1) · response_format (L.7)                   │
                       │        ▼                                                                │
                       │   ┌──────────────────────────────────┐                                  │
                       │   │ ESTADO: lista de mensajes        │◄── checkpointer + thread_id (L.6)│
                       │   └──────────────────────────────────┘                                  │
                       │   MIDDLEWARE: @dynamic_prompt (L.8) · HumanInTheLoopMiddleware (L.9)    │
                       │   RUNTIME: context (BD) · store · stream writer (L.1, L.3, L.6)         │
                       └──────────────────────────────────────────────┬──────────────────────────┘
                                                                       ▼
                                        invoke · stream: values / messages / custom (L.3)
```

---

## Introducción del curso (vídeo)

🎓 **Teoría.** ¿Por qué usar LangChain? Es una forma muy popular de construir aplicaciones con LLM: el instructor menciona **más de 80 millones de descargas el mes anterior**. Un gran motivo es la **independencia del modelo**: cada proveedor tiene su propia API y la actualiza con frecuencia, pero con LangChain puedes cambiar de proveedor y de modelo sin reescribir el código.

El eje del curso es el **agente fácil de usar** que LangChain ha añadido recientemente:

- Está construido sobre **LangGraph**, lo que le da *ejecución duradera*, *persistencia* y más.
- Está diseñado para ser **muy flexible**; en particular admite **middleware**, que permite personalizar el agente (se ve en L8 y L9).
- Se empieza con una aplicación agéntica sencilla y se va construyendo sobre ella: modelos, mensajes, memoria y herramientas; luego *prompts* y modelos dinámicos, código propio antes y después de las llamadas al modelo y a las herramientas, y se usa **LangSmith** y **Studio**, una herramienta de visibilidad diseñada para agentes con estado.

> El vídeo «Getting Started» del curso no tiene transcripción; míralo en la plataforma.

---

## Lección 1 · Fast Agent

**Objetivo:** construir con `create_agent`, en pocas líneas, un agente que explora una base de datos SQL; entender el bucle ReAct y probarlo en Studio.

### 1.1 El agente ReAct

🎓 **Teoría.** LangChain pone ahora el énfasis en los **agentes**, con un nuevo agente **ReAct** (*Reasoning and Acting*, razonar y actuar). Los agentes ReAct funcionan **en bucle**:

1. El modelo recibe una petición.
2. **Razona** sobre ella.
3. **Actúa**: usa herramientas.
4. Las herramientas devuelven **observaciones**.
5. El LLM razona de nuevo y decide: responder con un resultado final, o **tomar más acciones** y seguir el bucle.

```
          ┌──────────────── bucle ReAct ────────────────┐
 petición │                                             │
 ───────► │  MODELO ──(llamada a tool)──► HERRAMIENTAS  │
          │    ▲                              │         │
          │    └──────── observación ─────────┘         │
          └───────────┬─────────────────────────────────┘
                      ▼ (sin más tools)
               RESPUESTA FINAL
```

Por debajo, el agente es un **grafo de LangGraph**, que aporta persistencia y durabilidad, *streaming*, interrupciones, trazabilidad y despliegue. Lo mejor del nuevo agente es que **se construye muy rápido**.

El laboratorio que se usa casi todo el curso: un agente que explora la base de datos SQLite **Chinook**. Se le da **una única herramienta** que ejecuta comandos SQL; el agente debe descubrir el esquema, programar los comandos y comprobar los resultados. «Algo divertido es observar qué ocurre cuando el modelo genera comandos incorrectos».

### 1.2 La base de datos y el contexto de ejecución

🎓 **Teoría.** Se carga la base de datos Chinook y se define un **contexto de ejecución** (*runtime context*): una estructura que da al agente **y a sus herramientas** acceso a la instancia de la base de datos (*inyección de dependencias*).

💻 **Código** — `L1_fast_agent.ipynb` (celdas 1–2)

```python
"""Lección 1.2 · Base de datos Chinook y contexto de ejecución."""
from dataclasses import dataclass

from sql_db import SQLDatabase

# La ruta es relativa a la raíz del curso: ejecuta los fragmentos desde esa carpeta.
db = SQLDatabase.from_uri("sqlite:///resources/Chinook.db")


# Define la estructura del contexto para permitir la inyección de dependencias:
# aquí, la base de datos que usarán el agente y sus herramientas.
@dataclass
class RuntimeContext:
    db: SQLDatabase


# Comprobación opcional (no está en el notebook): ¿se ha abierto bien la BD?
print(db.run("SELECT COUNT(*) FROM Album"))   # -> [(347,)]
```

🔍 **Qué ha pasado:** `SQLDatabase.from_uri` abre el archivo SQLite; `RuntimeContext` es solo un *dataclass* que **transporta** `db`. Más adelante se pasa una instancia en cada invocación (`context=RuntimeContext(db=db)`).

### 1.3 La herramienta `execute_sql`

🎓 **Teoría.** La herramienta usa `get_runtime` para obtener la información del *runtime*, que lleva adjunta la base de datos; ejecuta la consulta y **devuelve un error como texto si lo hay** (así el modelo puede leerlo y corregir).

💻 **Código** — `L1_fast_agent.ipynb` (celda 3). *Depende de 1.2.*

```python
"""Lección 1.3 · Herramienta que ejecuta SQL usando el contexto de ejecución."""
from langchain_core.tools import tool
from langgraph.runtime import get_runtime


@tool
def execute_sql(query: str) -> str:
    """Ejecuta un comando SQLite y devuelve el resultado."""
    # get_runtime devuelve el «runtime» de la ejecución actual; su atributo
    # ``context`` es el RuntimeContext que pasamos al invocar el agente.
    runtime = get_runtime(RuntimeContext)
    db = runtime.context.db

    try:
        return db.run(query)
    except Exception as e:
        # El error NO rompe el programa: vuelve al modelo como texto y este
        # puede revisar el SQL y probar de nuevo.
        return f"Error: {e}"
```

⚠️ **No se garantiza «solo lectura».** El *prompt* le pide al modelo que solo haga `SELECT`, pero **nada impide técnicamente** que genere un `DELETE`: es una instrucción, no una barrera. 📘 La documentación oficial de las herramientas SQL advierte de que el agente puede generar consultas que modifiquen datos y recomienda dar a la conexión los permisos más acotados posibles. *Sugerencia (no del curso, sin probar):* para algo real, usa un usuario de base de datos de solo lectura.

### 1.4 El *system prompt*

🎓 **Teoría.** El *system prompt* establece el comportamiento del agente: primero unas indicaciones generales y luego unas reglas. Una especialmente útil: **si la herramienta devuelve un error, el modelo debe revisar el SQL generado e intentarlo de nuevo**.

💻 **Código** — `L1_fast_agent.ipynb` (celda 4)

```python
"""Lección 1.4 · System prompt del agente SQL (traducido; en el curso está en inglés)."""

SYSTEM_PROMPT = """Eres un analista de SQLite cuidadoso. Responde siempre en español de España.

Reglas:
- Piensa paso a paso.
- Cuando necesites datos, llama a la herramienta `execute_sql` con UNA sola consulta SELECT.
- Solo lectura; nada de INSERT/UPDATE/DELETE/ALTER/DROP/CREATE/REPLACE/TRUNCATE.
- Limita la salida a 5 filas salvo que el usuario pida expresamente otra cosa.
- Si la herramienta devuelve 'Error:', revisa el SQL e inténtalo de nuevo.
- Prefiere listas de columnas explícitas; evita SELECT *.
"""
```

### 1.5 Crear el agente con `create_agent`

🎓 **Teoría.** Se crea con la primitiva `create_agent` de `langchain.agents`. Argumentos: el **modelo** (en el vídeo, un modelo de OpenAI; en el notebook, `"openai:gpt-5-mini"`), las **herramientas** (solo `execute_sql`), el **system prompt** y el **esquema de contexto** (`context_schema`) usado para acceder a la base de datos. En el diagrama del agente se ve el modelo y las herramientas en un bucle, con una salida hacia el final cuando el modelo termina de llamar a herramientas.

💻 **Código** — `L1_fast_agent.ipynb` (celdas 5–6). *Depende de 1.2–1.4.*

```python
"""Lección 1.5 · Crear el agente SQL."""
from langchain.agents import create_agent

agent = create_agent(
    model="openai:gpt-5-mini",   # formato «proveedor:modelo» (requiere OPENAI_API_KEY)
    tools=[execute_sql],
    system_prompt=SYSTEM_PROMPT,
    context_schema=RuntimeContext,
)

# Vista del grafo del agente en formato Mermaid (texto): pega la salida en
# https://mermaid.live para ver el bucle modelo <-> herramientas.
print(agent.get_graph(xray=True).draw_mermaid())
```

💻 **Solo en notebook** — el notebook dibuja el grafo como imagen (necesita `ipython`; por defecto `draw_mermaid_png` usa la API web de Mermaid, así que también necesita internet):

```python
# [solo notebook de Jupyter]
from IPython.display import Image, display

display(Image(agent.get_graph(xray=True).draw_mermaid_png()))
```

🔍 **Qué ha pasado:** el texto Mermaid describe un grafo con los nodos `model` y `tools`: `__start__ → model`, `model → tools` (si hay llamadas a herramientas), `tools → model` (la observación vuelve al modelo) y `model → __end__` (respuesta final). Es el bucle ReAct de 1.1. (`draw_ascii()` existe, pero exige instalar `grandalf`.)

📘 **Ampliación oficial:** en la documentación actual, la forma recomendada de acceder al *runtime* dentro de una herramienta es añadir un parámetro `runtime: ToolRuntime`, que LangChain inyecta y **oculta al modelo**; desde él se leen `runtime.context`, `runtime.state`, `runtime.store` o `runtime.stream_writer`. La documentación menciona `get_runtime()` solo entre los patrones antiguos. En este curso se usa `get_runtime` (funciona, y es lo que usan los notebooks), pero en código nuevo conviene `ToolRuntime`:

```python
from langchain.tools import ToolRuntime, tool


@tool
def execute_sql_v2(query: str, runtime: ToolRuntime) -> str:
    """Ejecuta un comando SQLite y devuelve el resultado."""
    # ``runtime`` no aparece en el esquema de la herramienta que ve el modelo.
    db = runtime.context.db
    try:
        return db.run(query)
    except Exception as e:
        return f"Error: {e}"
```

### 1.6 Ejecutar consultas y leer el resultado

🎓 **Teoría.** Detalles que explica el instructor:

- El agente **no tiene acceso al esquema** de la base de datos: debe descubrirlo con consultas SQL, así que **puede cometer errores**; al devolverle el mensaje de error, **se autocorrige**.
- Se invoca con `agent.stream` y `pretty_print` para ver el historial de forma legible.
- El agente **no recuerda** el esquema entre invocaciones (la memoria llega en la Lección 6).

💻 **Código** — `L1_fast_agent.ipynb` (celdas 7–10). *Depende de 1.5.*

```python
"""Lección 1.6 · Consultas al agente SQL (preguntas traducidas del curso)."""

# --- Pregunta 1 --------------------------------------------------------------
question = "¿Qué tabla tiene el mayor número de registros?"

for step in agent.stream(
    {"messages": question},                 # una cadena se convierte en HumanMessage
    context=RuntimeContext(db=db),          # la herramienta lo recibe con get_runtime
    stream_mode="values",                   # emite el estado completo tras cada paso
):
    step["messages"][-1].pretty_print()     # imprime solo el último mensaje del paso

# --- Pregunta 2 (el modelo suele equivocarse con el nombre de la tabla) -------
question = "¿Qué género tiene de media las pistas más largas?"

for step in agent.stream(
    {"messages": question},
    context=RuntimeContext(db=db),
    stream_mode="values",
):
    step["messages"][-1].pretty_print()

# --- Pregunta 3 (aquí el contexto se pasa como diccionario) -------------------
question = "Por favor, lista todas las tablas"

for step in agent.stream(
    {"messages": question},
    context={"db": db},
    stream_mode="values",
):
    step["messages"][-1].pretty_print()

# --- Tu turno: cambia la pregunta -----------------------------------------------
question = "¿Cuántos clientes hay por país? Dame los 5 países con más clientes."

for step in agent.stream(
    {"messages": question},
    context={"db": db},
    stream_mode="values",
):
    step["messages"][-1].pretty_print()
```

🔍 **Qué ha pasado (según el vídeo)**

```
Pregunta 1: ¿Qué tabla tiene más registros?
  HumanMessage ──► AIMessage(tool_call execute_sql: lista de tablas)
               ──► ToolMessage(tablas)
               ──► AIMessage(tool_call execute_sql: COUNT por tabla, la mayor)
               ──► ToolMessage → PlaylistTrack con 8.715 filas
               ──► AIMessage final: la respuesta en una frase

Pregunta 2: ¿Qué género tiene las pistas más largas de media?
  AIMessage(tool_call con SQL sobre la tabla «genres») ──► ToolMessage("Error: no existe la tabla genres")
  → el agente NO recuerda las tablas de la pregunta anterior; pide los nombres de tabla,
    corrige el SQL y obtiene «Sci-Fi & Fantasy».
```

Las cifras son las del vídeo (8.715 filas en `PlaylistTrack`, género «Sci-Fi & Fantasy»); con tu modelo y tus ejecuciones el recorrido exacto puede variar. Puedes comprobar el dato de `PlaylistTrack` tú mismo: `print(db.run("SELECT COUNT(*) FROM PlaylistTrack"))` → `[(8715,)]`.

⚠️ El modelo **debe equivocarse** a veces: la gracia del laboratorio es ver el error volver como `ToolMessage` y el agente corregir. Si no ves ningún error, repite la pregunta 2.

### 1.7 Probarlo en Studio (el depurador de agentes)

🎓 **Teoría.** En el vídeo se prueba el agente en **Studio**: se ve la representación gráfica clásica del agente (el bucle de modelo y herramientas); se pregunta «¿Conoces a un cliente llamado Frank Harris?» y se ve cómo el modelo llama a `execute_sql` varias veces y responde; con una pregunta de seguimiento sobre sus compras recientes se ven varias ejecuciones de herramientas y un resumen de sus facturas. Una de las mejores cosas del depurador es el **modo traza** (*trace*): el modelo ejecutándose, las llamadas a herramientas y sus respuestas durante varias iteraciones, y el historial completo a la derecha.

💻 **Código** — repositorio `python/studio/` (`langgraph.json` y `sql_agent2.py`)

El repositorio incluye una carpeta `studio/` con este `langgraph.json`:

```json
{"dependencies": ["."], "graphs": {"agent2": "./sql_agent2.py:agent"}, "env": ".env"}
```

y este `sql_agent2.py` (en el repositorio, el *prompt* está en inglés; aquí se traduce y se limpian importaciones que el original no usa):

```python
"""Agente SQL para Studio."""
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from sql_db import SQLDatabase

llm = init_chat_model("openai:gpt-5")

# En el repositorio la base de datos se abre como «sqlite:///Chinook.db»
# (ruta relativa a la carpeta studio/).
db = SQLDatabase.from_uri("sqlite:///Chinook.db")


@tool
def execute_sql(query: str) -> str:
    """Ejecuta una consulta y devuelve el resultado."""
    # Aquí NO se usa get_runtime: se usa la variable global ``db``.
    try:
        return db.run(query)
    except Exception as e:
        return f"Error: {e}"


SYSTEM_PROMPT = """Eres un analista de SQLite cuidadoso. Responde siempre en español de España.

Reglas:
- Piensa paso a paso.
- Cuando necesites datos, llama a la herramienta `execute_sql` con UNA sola consulta SELECT.
- Solo lectura; nada de INSERT/UPDATE/DELETE/ALTER/DROP/CREATE/REPLACE/TRUNCATE.
- Limita la salida a 5 filas salvo que el usuario pida expresamente otra cosa.
- Si la herramienta devuelve 'Error:', revisa el SQL e inténtalo de nuevo.
- Prefiere listas de columnas explícitas; evita SELECT *.
"""

# Nota del repositorio: actualmente Studio no admite pasar el contexto de
# ejecución, por eso este agente se crea SIN context_schema.
agent = create_agent(
    model=llm,
    tools=[execute_sql],
    system_prompt=SYSTEM_PROMPT,
)
```

Para lanzarlo (según el README del repositorio):

```bash
# copia el .env a la carpeta studio y arranca el servidor de desarrollo
cp .env ./studio/.
cd studio
uv run langgraph dev        # con entorno virtual activado: langgraph dev
```

⚠️ **En esta carpeta** no existe `studio/` (la guía de este módulo no la crea): es la del repositorio original, que tiene `Chinook.db` y `sql_db.py` al lado. Tampoco he probado Studio. *Sugerencia (no del curso, sin probar):* si quieres usarlo aquí, crea `studio/` con esos dos archivos, apunta el `env` a `"../../.env"` o copia tu `.env`, y abre la base de datos con una ruta absoluta o relativa a `resources/`. Requiere `langgraph-cli[inmem]` (ya está en `requirements.txt`).

📘 **Ampliación oficial:** según la [guía de Studio](https://docs.langchain.com/oss/python/langchain/studio), para conectar tu agente local hace falta una **cuenta y una clave de LangSmith** en el `.env` (la documentación indica que «Studio requiere una clave de API de LangSmith para conectar tu agente local»), Python 3.11 o superior, `langgraph-cli[inmem]` y un `langgraph.json` que apunte al grafo que devuelve `create_agent`. El servidor queda en `http://127.0.0.1:2024`. Si usas Safari, que bloquea las conexiones a `localhost`, arráncalo con `langgraph dev --tunnel`. Poner `LANGSMITH_TRACING=false` evita enviar trazas a la nube.

📌 **Conceptos de la Lección 1**

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Agente ReAct | Bucle razonar → actuar (herramientas) → observar, hasta responder | `create_agent(...)` |
| `create_agent` | Construye el agente (sobre LangGraph) con modelo, tools, prompt y contexto | `create_agent(model, tools, system_prompt, context_schema)` |
| Contexto de ejecución | Datos estáticos inyectados en cada invocación (BD, ID de usuario…) | `@dataclass class RuntimeContext` + `context=` |
| `get_runtime` | Obtiene el *runtime* dentro de una tool | `get_runtime(RuntimeContext).context.db` |
| Error como mensaje | La tool devuelve `"Error: …"` y el modelo corrige | `except Exception as e: return f"Error: {e}"` |
| `stream_mode="values"` | Estado completo tras cada paso del bucle | `agent.stream(..., stream_mode="values")` |
| Studio | Depurador visual de agentes (grafo, trazas, historial) | `langgraph dev` |

---

## Lección 2 · Modelos y mensajes

**Objetivo:** saber cómo se especifica el modelo, distinguir los tipos de mensaje (sistema, humano, IA y herramienta), usar los formatos alternativos y leer los metadatos de una respuesta.

### 2.1 Los modelos: el componente de razonamiento

🎓 **Teoría.** Los modelos aportan el componente de **razonamiento** en ReAct; se usan **modelos de chat**. LangChain dedica mucho esfuerzo a admitir muchos modelos y proveedores: actualmente **más de 100**. Hay varias formas de especificar el modelo, y la documentación destaca las integraciones más comunes con una tabla de funciones por proveedor.

💻 **Código** — `L2_messages.ipynb` (celda 1). La forma que usa el curso: el nombre del modelo, con o sin proveedor, como argumento de `create_agent`.

```python
"""Lección 2.1 · Un agente mínimo con el modelo indicado por nombre."""
from langchain.agents import create_agent

agent = create_agent(
    model="openai:gpt-5-nano",   # «proveedor:modelo»
    system_prompt="Eres un comediante full stack",
)
```

📘 **Ampliación oficial:** `init_chat_model` acepta el nombre del modelo (deduce el proveedor), el formato `"proveedor:modelo"` (por ejemplo `"openai:gpt-5-nano"`) o el argumento `model_provider`. Para configurar reintentos, `timeout`, `temperature` o `max_tokens`, inicializa el modelo y pasa **la instancia** a `create_agent`:

```python
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model

model = init_chat_model("openai:gpt-5-nano", timeout=30, max_retries=6)
agent = create_agent(model=model, system_prompt="Eres un comediante full stack")
```

La documentación indica que `max_retries` vale **6 por defecto** (con *backoff* exponencial ante errores de red, 429 y 5xx).

### 2.2 Los tipos de mensaje

🎓 **Teoría.** Los mensajes son «el sistema circulatorio de las aplicaciones agénticas»: así comparten información los elementos del sistema. LangChain define varios tipos que siguen de cerca los roles que usan la mayoría de proveedores:

| Tipo | Rol | Qué es |
|---|---|---|
| `SystemMessage` | `system` | Describe el rol básico del agente (en L1: «eres un analista SQL…», con lo que hará y a qué comandos debe limitarse) |
| `HumanMessage` | `user` | Normalmente la petición inicial, pero también retroalimentación o intervención humana |
| `AIMessage` | `assistant` | Cualquier mensaje producido por el modelo (incluidas las **llamadas a herramientas**) |
| `ToolMessage` | `tool` | El resultado de una llamada a herramienta |

```
HumanMessage ─► AIMessage(tool_call) ─► ToolMessage(resultado) ─► AIMessage (respuesta final)
```

Los mensajes **no se pasan de nodo en nodo**: se guardan en un «bloc de notas» persistente compartido por todos los nodos. El modelo ve así no solo los resultados de las herramientas, sino **todo el historial** de transacciones (pregunta original, llamada y observaciones). El resultado final incluye el último mensaje de IA y todo el historial anterior. Los mensajes están **estandarizados entre proveedores**: puedes cambiar de modelo sin cambiar el código.

### 2.3 El *system prompt*, el mensaje más importante

🎓 **Teoría.** Define cómo se comporta tu agente. Se da al crear el agente y debe ser **claro, específico y completo**. A medida que los agentes se han vuelto más capaces, los *system prompts* han crecido en tamaño y complejidad, por lo que diseñarlos con cuidado importa cada vez más. Al desarrollarlo conviene usar **evaluaciones** (medir el rendimiento) y **monitorización** (seguir los cambios en el tiempo); LangSmith ayuda con ambas.

### 2.4 Mensajes humano y de IA

🎓 **Teoría.** Se importa el constructor de agentes y `HumanMessage` de `langchain_core.messages`. En el vídeo, un agente con el prompt «eres un comediante full stack» responde con humor («voy a base de café y código limpio…»): el agente asume el comportamiento pedido. El último mensaje es un `AIMessage`, y el historial completo está en la clave `messages` del resultado.

💻 **Código** — `L2_messages.ipynb` (celdas 1–5)

```python
"""Lección 2.4 · Mensajes humano y de IA."""
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage

agent = create_agent(
    model="openai:gpt-5-nano",
    system_prompt="Eres un comediante full stack",
)

# Un mensaje humano como OBJETO; la entrada del agente es un dict con la clave «messages».
human_msg = HumanMessage("Hola, ¿qué tal estás?")
result = agent.invoke({"messages": [human_msg]})

print(result["messages"][-1].content)      # el texto de la respuesta (último mensaje)
print(type(result["messages"][-1]))        # -> AIMessage

# Todo el historial: primero el mensaje humano y luego el de IA.
for msg in result["messages"]:
    print(f"{msg.type}: {msg.content}\n")
```

### 2.5 Formatos alternativos: cadenas y diccionarios

🎓 **Teoría.** LangChain ofrece varios formatos. A veces puede **inferir el rol** por el contexto y basta una cadena: la cadena de `system_prompt` se convierte en un mensaje de sistema por debajo, y la cadena con la que invocas al agente se convierte en un mensaje humano. Otra forma son los **diccionarios**: `{"role": "user", "content": "…"}`. Hay varios roles: `system`, `user` y `assistant` (equivalente a un mensaje de IA).

💻 **Código** — `L2_messages.ipynb` (celdas 6–8)

```python
"""Lección 2.5 · Formatos alternativos de mensaje."""
from langchain.agents import create_agent

agent = create_agent(
    model="openai:gpt-5-nano",
    system_prompt="Eres un poeta deportivo muy escueto.",  # un SystemMessage «por debajo»
)

# Una cadena en «messages» es un HumanMessage «por debajo».
result = agent.invoke({"messages": "Háblame del béisbol"})
print(result["messages"][-1].content)

# Un diccionario con rol explícito.
result = agent.invoke(
    {"messages": {"role": "user", "content": "Escribe un haiku sobre los velocistas"}}
)
print(result["messages"][-1].content)
```

📘 **Ampliación oficial:** la documentación de mensajes lista los tres formatos de entrada admitidos —una **cadena**, una **lista de objetos de mensaje** y el **formato de diccionario** (`role` + `content`, como en la API de OpenAI)— y añade que `AIMessage` tiene la propiedad `.text` (solo el texto) además de `.content` (que puede ser una cadena o una lista de bloques).

### 2.6 Mensajes de herramienta (`ToolMessage`)

🎓 **Teoría.** Cuando un agente llama a una herramienta, tras ejecutarla recibe un **mensaje de herramienta** con la respuesta. En el vídeo, la herramienta `check_haiku_lines` cuenta las líneas del texto: si no son **tres**, como exigen los haikus, devuelve un mensaje de «incorrecto»; si lo son, uno de «correcto». Se crea un agente «poeta deportivo», se le pide un poema y el historial tiene **cuatro mensajes**: el humano, la llamada a `check_haiku_lines` con el haiku como argumento `text`, la respuesta de la herramienta y el mensaje final de IA con el haiku.

💻 **Código** — `L2_messages.ipynb` (celdas 9–13)

```python
"""Lección 2.6 · Una herramienta genera mensajes de tipo ToolMessage."""
from langchain.agents import create_agent
from langchain_core.tools import tool


@tool
def check_haiku_lines(text: str):
    """Comprueba si el texto del haiku tiene exactamente 3 líneas.

    Args:
        text: El haiku completo, con un salto de línea entre versos.

    Returns:
        Un mensaje que indica si el haiku es correcto o cuántas líneas tiene.
    """
    # Divide el texto en líneas, ignorando espacios y líneas vacías.
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    print(f"Comprobando el haiku, tiene {len(lines)} líneas:\n {text}")

    if len(lines) != 3:
        return f"¡Incorrecto! Este haiku tiene {len(lines)} líneas. Un haiku debe tener exactamente 3."
    return "Correcto, este haiku tiene 3 líneas."


agent = create_agent(
    model="openai:gpt-5",
    tools=[check_haiku_lines],
    system_prompt="Eres un poeta deportivo que solo escribe haikus. Siempre revisas tu trabajo.",
)

result = agent.invoke({"messages": "Escríbeme un poema, por favor"})

print(result["messages"][-1].content)   # las tres líneas del haiku
print(len(result["messages"]))          # -> 4 mensajes (humano, IA+tool_call, tool, IA)

# Con pretty_print se ve cada mensaje con su tipo (Human, Ai, Tool, Ai).
for i, msg in enumerate(result["messages"]):
    msg.pretty_print()
```

⚠️ **Detalle del notebook original:** el *docstring* de `check_haiku_lines` dice «devuelve `None` si es correcto», pero el código **devuelve siempre un texto** (`"Correct, this haiku has 3 lines."` o el error). Aquí el *docstring* describe lo que hace de verdad. El modelo lee el *docstring*, así que conviene que sea exacto.

### 2.7 Qué contiene un mensaje: `usage_metadata` y `response_metadata`

🎓 **Teoría.** Hasta ahora se ha usado `pretty_print` por comodidad. Los mensajes llevan mucha más información. En el último mensaje de IA:

| Campo | Contenido (según el vídeo) |
|---|---|
| `content` | El texto (aquí, el haiku) |
| `usage_metadata` | Tokens de entrada y salida, detalles de tokens, información de caché y diferenciación entre razonamiento y audio |
| `response_metadata` | Uso de tokens, proveedor del modelo, nombre del modelo, etc. |

💻 **Código** — `L2_messages.ipynb` (celdas 14–19). *Continúa con `result` de 2.6.*

```python
"""Lección 2.7 · Metadatos de un mensaje de IA (usa `result` del fragmento anterior)."""
print(result)                                   # el resultado completo (dict con «messages»)
print(result["messages"][-1])                   # el último AIMessage entero
print(result["messages"][-1].usage_metadata)    # tokens de entrada/salida
print(result["messages"][-1].response_metadata) # proveedor, modelo, uso…

# Tu turno: cambia el system prompt y vuelve a mirar el historial.
agent = create_agent(
    model="openai:gpt-5",
    tools=[check_haiku_lines],
    system_prompt="Aquí va tu prompt de SISTEMA",
)
```

🔍 `usage_metadata` es lo que necesitas para **calcular costes** (tokens de entrada y salida). `response_metadata` es lo que cambia más de un proveedor a otro.

📌 **Conceptos de la Lección 2**

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Modelo de chat | El componente de razonamiento del agente; +100 proveedores | `create_agent(model="openai:gpt-5-nano")` |
| `SystemMessage` / `HumanMessage` / `AIMessage` / `ToolMessage` | Los cuatro tipos de mensaje (roles `system`/`user`/`assistant`/`tool`) | `HumanMessage("…")` |
| «Bloc de notas» compartido | Los mensajes se guardan en el estado; el modelo ve todo el historial | `result["messages"]` |
| *System prompt* | Define el comportamiento; debe ser claro, específico y completo | `system_prompt="…"` |
| Formatos de mensaje | Objeto, cadena o diccionario `{"role", "content"}` | `{"messages": "Hola"}` |
| `usage_metadata` / `response_metadata` | Tokens, modelo, proveedor… | `result["messages"][-1].usage_metadata` |

---

## Lección 3 · Streaming

**Objetivo:** reducir la latencia percibida entregando los datos según se producen; diferenciar los modos `values`, `messages` y `custom`, y emitir datos propios desde una herramienta.

### 3.1 Por qué hacer *streaming*

🎓 **Teoría.** Las aplicaciones interactivas (chatbots, atención al cliente) pueden sufrir mucha latencia. Con *streaming* se entregan los datos al usuario **en cuanto están disponibles**. Los modos más frecuentes con agentes de LangChain:

| Modo | Qué emite |
|---|---|
| `values` | El estado completo **después de cada paso** del bucle (tras el razonamiento, tras la llamada a una herramienta…) |
| `messages` | Los datos **token a token**, según los produce el LLM (el modo de ChatGPT o Claude) |
| `custom` | Datos arbitrarios que emites **tú desde tus herramientas**; se pueden combinar varios modos |

### 3.2 Sin *streaming* y con `values`

🎓 **Teoría.** Con `.invoke` el resultado final aparece **de golpe**. Con `stream_mode="values"` (el que se ha usado en los ejemplos hasta ahora) se emiten los datos tras cada paso del bucle: primero el mensaje humano y luego el de IA.

💻 **Código** — `L3_streaming.ipynb` (celdas 1–4)

```python
"""Lección 3.2 · invoke frente a stream_mode='values'."""
from langchain.agents import create_agent

agent = create_agent(
    model="openai:gpt-5",
    system_prompt="Eres un comediante full stack",
)

# invoke: el resultado final llega de golpe (el mensaje [1] es el de la IA).
result = agent.invoke({"messages": [{"role": "user", "content": "Cuéntame un chiste"}]})
print(result["messages"][1].content)

# values: un trozo por cada paso del bucle (humano -> IA).
for step in agent.stream(
    {"messages": [{"role": "user", "content": "Cuéntame un chiste de padres"}]},
    stream_mode="values",
):
    step["messages"][-1].pretty_print()
```

### 3.3 Token a token con `messages`

🎓 **Teoría.** `messages` emite los datos token a token, con la **menor latencia posible**. Es perfecto para chatbots, donde quieres ver al agente avanzar.

💻 **Código** — `L3_streaming.ipynb` (celda 5). *Usa `agent` de 3.2.*

```python
"""Lección 3.3 · Streaming token a token."""
for token, metadata in agent.stream(
    {"messages": [{"role": "user", "content": "Escribe un poema apto para toda la familia."}]},
    stream_mode="messages",
):
    # end="" evita el salto de línea: los tokens se pegan como en un chat.
    print(f"{token.content}", end="")
print()
```

🔍 En este modo cada trozo es una **tupla** `(token, metadata)`: `token` es un fragmento del mensaje de IA y `metadata` dice de qué nodo viene (`langgraph_node`…).

📘 **Ampliación oficial:** según la documentación de *streaming*, el modo `messages` emite tuplas `(token, metadata)` «desde cualquier nodo donde se invoque un LLM». Si `token.content` te devuelve una lista de bloques (según el proveedor), `token.text` da solo el texto.

### 3.4 Datos propios desde una herramienta: `custom`

🎓 **Teoría.** Una de las cosas más potentes: puedes hacer *streaming* **desde las herramientas**. En el vídeo, la herramienta `get_weather` obtiene el *stream writer* con `get_stream_writer()` y emite datos arbitrarios mientras trabaja (aquí simula buscar y obtener el tiempo de una ciudad). Se hace *stream* con **dos modos a la vez**, `values` y `custom`; entonces cada trozo es una **tupla `(modo, contenido)`**: `values` con los datos de los mensajes y `custom` con los datos del *stream writer*. También se puede usar solo `custom`.

💻 **Código** — `L3_streaming.ipynb` (celdas 6–8)

```python
"""Lección 3.4 · Emitir datos propios desde una herramienta (modo custom)."""
from langchain.agents import create_agent
from langgraph.config import get_stream_writer


def get_weather(city: str) -> str:
    """Obtiene el tiempo de una ciudad."""
    writer = get_stream_writer()
    # Emite cualquier dato que quieras (aquí, cadenas de progreso).
    writer(f"Buscando datos de la ciudad: {city}")
    writer(f"Datos obtenidos de la ciudad: {city}")
    return f"¡En {city} siempre hace sol!"


# Una función normal vale como herramienta: se usan su nombre y su docstring.
agent = create_agent(
    model="openai:gpt-5-mini",
    tools=[get_weather],
)

# 1) Dos modos a la vez: cada trozo es una tupla (modo, contenido).
for chunk in agent.stream(
    {"messages": [{"role": "user", "content": "¿Qué tiempo hace en SF?"}]},
    stream_mode=["values", "custom"],
):
    print(chunk)

# 2) Solo el modo custom.
for chunk in agent.stream(
    {"messages": [{"role": "user", "content": "¿Qué tiempo hace en SF?"}]},
    stream_mode=["custom"],
):
    print(chunk)

# 3) Quedarse solo con lo que emite la herramienta.
for chunk in agent.stream(
    {"messages": [{"role": "user", "content": "¿Qué tiempo hace en SF?"}]},
    stream_mode=["values", "custom"],
):
    if chunk[0] == "custom":
        print(chunk[1])
```

🔍 **Qué ves:** primero el mensaje humano (`values`), luego las dos cadenas del *stream writer* (`custom`) en cuanto la herramienta las emite, y después más actualizaciones de `values` con la llamada a la herramienta, su resultado y la respuesta final.

⚠️ `get_stream_writer()` solo funciona **dentro de una ejecución de LangGraph**: no puedes llamar a `get_weather("SF")` directamente fuera del agente (la documentación lo advierte).

📘 **Ampliación oficial:** además de `values`, `messages` y `custom`, existe el modo **`updates`** (solo la *novedad* de cada paso, no el estado completo). Y con `version="v2"` cada trozo ya no es una tupla sino un diccionario `{"type", "ns", "data"}` (en lugar de desempaquetar `(modo, contenido)` compruebas `chunk["type"]`). *Probado con un modelo simulado en langchain 1.4.7:*

```python
for chunk in agent.stream(
    {"messages": [{"role": "user", "content": "¿Qué tiempo hace en SF?"}]},
    stream_mode=["updates", "custom"],
    version="v2",
):
    print(chunk["type"], chunk["data"])
```

📌 **Conceptos de la Lección 3**

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| *Streaming* | Entregar datos según se producen para reducir la latencia percibida | `agent.stream(...)` |
| `values` | Estado completo tras cada paso | `stream_mode="values"` |
| `messages` | Token a token; trozos `(token, metadata)` | `stream_mode="messages"` |
| `custom` | Datos propios emitidos desde herramientas | `stream_mode="custom"` |
| Varios modos | Lista de modos → tuplas `(modo, contenido)` | `stream_mode=["values", "custom"]` |
| *Stream writer* | Función para emitir datos desde una tool | `get_stream_writer()` |

---

## Lección 4 · Herramientas

**Objetivo:** definir herramientas con `@tool`, entender cómo las usa el LLM y mejorar su descripción para que las use cuando debe.

### 4.1 Qué es una herramienta

🎓 **Teoría.** Las herramientas son la **parte de acción** de un agente ReAct; sus resultados son **observaciones**. Puedes definir las tuyas o usar bibliotecas existentes. El LLM usa la **descripción de la herramienta** para decidir *cuándo* usarla y la **descripción de sus argumentos** para decidir *qué* poner en la llamada; la función en sí la ejecuta el nodo de herramientas. Descripciones cuidadas ayudan al agente a descubrir cómo usarlas.

### 4.2 Una calculadora básica

🎓 **Teoría.** Una calculadora de números reales con suma, resta, multiplicación y división. El *docstring* y los tipos de los argumentos (inferidos de la firma) los usa el LLM para decidir cuándo y cómo llamarla. En la traza de LangSmith se ve la herramienta `real_number_calculator`: la descripción se infirió del *docstring*, el nombre del nombre de la función y los parámetros y sus tipos de la firma (`a` y `b` son números y `operation` es uno de los valores permitidos).

💻 **Código** — `L4_tools.ipynb` (celdas 1–5)

```python
"""Lección 4.2 · Herramienta básica: descripción tomada del docstring."""
from typing import Literal

from langchain.agents import create_agent
from langchain.tools import tool


@tool
def real_number_calculator(
    a: float, b: float, operation: Literal["add", "subtract", "multiply", "divide"]
) -> float:
    """Realiza operaciones aritméticas básicas con dos números reales."""
    print("🧮 Invocando la calculadora")
    # Realiza la operación indicada.
    if operation == "add":
        return a + b
    elif operation == "subtract":
        return a - b
    elif operation == "multiply":
        return a * b
    elif operation == "divide":
        if b == 0:
            raise ValueError("No se permite dividir entre cero.")
        return a / b
    else:
        raise ValueError(f"Operación no válida: {operation}")


agent = create_agent(
    model="openai:gpt-5",
    tools=[real_number_calculator],
    system_prompt="Eres un asistente útil. Responde en español de España.",
)

# Con números «feos» el modelo suele llamar a la calculadora…
result = agent.invoke({"messages": [{"role": "user", "content": "¿Cuánto es 3.1125 * 4.1234?"}]})
print(result["messages"][-1].content)

# …pero con enteros (o con 3.0 y 4.0) a veces hace la cuenta él solo, sin la tool.
result = agent.invoke({"messages": [{"role": "user", "content": "¿Cuánto es 3 * 4?"}]})
print(result["messages"][-1].content)

result = agent.invoke({"messages": [{"role": "user", "content": "¿Cuánto es 3.0 * 4.0?"}]})
print(result["messages"][-1].content)
```

🔍 **Qué ha pasado:** el vídeo demuestra que **la descripción decide**. Con una descripción básica, la calculadora puede **no invocarse** si las entradas son enteros (el LLM hace la cuenta por sí mismo), y con dos números reales sencillos tampoco siempre. Los resultados varían entre ejecuciones.

### 4.3 Mejorar la descripción: `@tool(nombre, parse_docstring, description)`

🎓 **Teoría.** Aunque una descripción básica suele bastar, LangChain admite descripciones mejoradas. El ejemplo del vídeo usa tres cosas en el decorador:

| Argumento de `@tool` | Qué hace |
|---|---|
| `"calculator"` (primer argumento) | **Sobrescribe el nombre** de la herramienta (en lugar de `real_number_calculator`) |
| `parse_docstring=True` | Analiza las descripciones de argumentos en **estilo Google** del *docstring* (`Args:`, `Returns:`, `Raises:`) y las adjunta a los metadatos que se pasan al LLM |
| `description="…"` | **Sobrescribe** la descripción tomada del *docstring*; aquí pide usar la herramienta siempre que haya operaciones con cualquier número, **incluso enteros** |

Con esto la calculadora **sí se invoca** con la misma pregunta («¿cuánto es 3 por 4?»). En la traza, la descripción es la del decorador, el nombre es `calculator` y las descripciones de los parámetros salen del *docstring*.

💻 **Código** — `L4_tools.ipynb` (celdas 6–10)

```python
"""Lección 4.3 · Herramienta con nombre, descripción y parámetros documentados."""
from typing import Literal

from langchain.agents import create_agent
from langchain.tools import tool


@tool(
    "calculator",            # nombre que verá el modelo
    parse_docstring=True,    # extrae las descripciones de los argumentos del docstring
    description=(
        "Realiza operaciones aritméticas básicas con dos números reales. "
        # (En el cuaderno original falta el espacio entre las dos frases.)
        "Úsala siempre que haya operaciones con cualquier número, aunque sean enteros."
    ),
)
def real_number_calculator(
    a: float, b: float, operation: Literal["add", "subtract", "multiply", "divide"]
) -> float:
    """Realiza operaciones aritméticas básicas con dos números reales.

    Args:
        a (float): El primer número.
        b (float): El segundo número.
        operation (Literal["add", "subtract", "multiply", "divide"]):
            La operación aritmética que se realizará.

            - `"add"`: devuelve la suma de `a` y `b`.
            - `"subtract"`: devuelve el resultado de `a - b`.
            - `"multiply"`: devuelve el producto de `a` y `b`.
            - `"divide"`: devuelve el resultado de `a / b`. Falla si `b` es cero.

    Returns:
        float: El resultado numérico de la operación indicada.

    Raises:
        ValueError: Si la operación no es válida o se intenta dividir entre cero.
    """
    print("🧮  Invocando la calculadora")
    if operation == "add":
        return a + b
    elif operation == "subtract":
        return a - b
    elif operation == "multiply":
        return a * b
    elif operation == "divide":
        if b == 0:
            raise ValueError("No se permite dividir entre cero.")
        return a / b
    else:
        raise ValueError(f"Operación no válida: {operation}")


# Lo que ve el LLM: nombre, descripción y argumentos (con sus descripciones).
print(real_number_calculator.name)          # -> calculator
print(real_number_calculator.description)
print(real_number_calculator.args)

agent = create_agent(
    model="openai:gpt-5-mini",
    tools=[real_number_calculator],
    system_prompt="Eres un asistente útil. Responde en español de España.",
)

result = agent.invoke({"messages": [{"role": "user", "content": "¿Cuánto es 3.0 * 4.0?"}]})
print(result["messages"][-1].content)

result = agent.invoke({"messages": [{"role": "user", "content": "¿Cuánto es 3 * 4?"}]})
print(result["messages"][-1].content)
```

🔍 **Qué ha pasado:** `real_number_calculator.args` muestra el esquema que recibe el modelo, con la descripción de cada argumento sacada del *docstring* gracias a `parse_docstring=True`. El nombre es `calculator` aunque la función se llame de otra forma. *(Comprobado: con un modelo simulado, `.name` devuelve `calculator` y `.args` incluye la descripción de `a`, `b` y `operation`.)*

⚠️ `parse_docstring=True` **exige** un *docstring* en estilo Google (con su sección `Args:`). *Probado (langchain 1.4.7):* sin docstring, sin `Args:` o con estilo `:param x:` el decorador lanza `ValueError: Found invalid Google-Style docstring` **al definir la herramienta**; si `Args:` omite algún parámetro, no falla, pero ese parámetro llega al modelo sin descripción.

### 4.4 Tu propia herramienta

💻 **Código** — `L4_tools.ipynb` (celdas 11–12): la plantilla para que pruebes la tuya. *Rellena el cuerpo antes de ejecutarla con un agente.*

```python
"""Lección 4.4 · Plantilla para tu propia herramienta."""
from langchain.agents import create_agent
from langchain.tools import tool


@tool
def your_tool(
    a: float, b: float,
) -> float:
    """Realiza tu operación favorita.

    Args:
        a (float): descripción del operando a
        b (float): descripción del operando b

    Returns:
        float: descripción del resultado
    """
    pass   # <- escribe aquí tu lógica


agent = create_agent(
    model="openai:gpt-5-mini",
    tools=[your_tool],
    system_prompt="Eres un asistente útil. Responde en español de España.",
)
```

📘 **Ampliación oficial:** la documentación de herramientas añade otras dos formas de personalizar una `@tool`: `@tool("web_search")` (solo el nombre) y `@tool(args_schema=…)` con un modelo de Pydantic o un esquema JSON para el esquema de entrada. Dos nombres de parámetro están **reservados** y no puedes usarlos como argumentos propios: `config` y `runtime`.

📌 **Conceptos de la Lección 4**

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Herramienta | La parte de acción del agente; su resultado es una observación | `@tool` |
| Descripción | Lo que el LLM lee para decidir cuándo usar la tool | *docstring* o `description=` |
| Tipos de los argumentos | Se infieren de la firma y guían la llamada | `operation: Literal["add", …]` |
| Nombre de la tool | Por defecto, el de la función; se puede sobrescribir | `@tool("calculator")` |
| `parse_docstring` | Pasa al LLM las descripciones de los argumentos (estilo Google) | `parse_docstring=True` |
| Variabilidad | Con descripciones pobres el modelo puede ignorar la tool | probar con enteros y con reales |

---

## Lección 5 · Herramientas con MCP

**Objetivo:** entender qué es MCP y en qué se diferencia del flujo normal de herramientas; conectar un servidor MCP de hora y usar sus herramientas en un agente (asíncrono).

### 5.1 Qué es MCP

🎓 **Teoría.** **MCP** (*Model Context Protocol*) crea una **interfaz estándar abierta** entre herramientas y otras aplicaciones: una forma estandarizada de conectar agentes de IA con herramientas y fuentes de datos externas. El funcionamiento es similar al flujo estándar de herramientas: al modelo se le da la descripción de la herramienta, pero ahora **se obtiene del servidor MCP** (mediante señalización), y la **ejecución ocurre en el servidor MCP** cuando el agente lo solicita, no en el nodo de herramientas.

```
 FLUJO NORMAL                                  FLUJO MCP
 modelo ─► nodo de tools ─► tu función         modelo ─► nodo de tools ─► cliente MCP ══► SERVIDOR MCP
           (ejecuta aquí)                                                  (descripciones y ejecución allí)
```

### 5.2 Conectar con el servidor de hora

🎓 **Teoría.** Se usa el cliente multiservidor `MultiServerMCPClient` de `langchain_mcp_adapters`. Se configura con un servidor de hora que usa **entrada/salida estándar (*stdio*)** como transporte y se lanza como un subproceso. Se **cargan las herramientas** del servidor y luego se crea un agente con ellas. Como nos comunicamos con un servidor, se llama al agente con **`ainvoke`** (asíncrono).

💻 **Código** — `L5_tools_with_mcp.ipynb` (celdas 1–3), convertido en script

```python
"""Lección 5 · Herramientas de un servidor MCP (script ejecutable con asyncio)."""
import asyncio
import shutil
import tempfile
from pathlib import Path

from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient


async def main() -> None:
    # Resolver uvx a una ruta absoluta evita diferencias de búsqueda del ejecutable
    # en Windows (uvx.exe).
    uvx = shutil.which("uvx")
    if uvx is None:
        raise RuntimeError("No se encontró uvx. Instala uv: https://docs.astral.sh/uv/")

    mcp_client = MultiServerMCPClient(
        {
            "time": {
                "transport": "stdio",     # el servidor se lanza como subproceso
                "command": uvx,
                "args": [
                    "--cache-dir",
                    str(Path(tempfile.gettempdir()) / "mcp-uv-cache"),
                    # mcp-server-time (mcp>=1.23.0, sin límite superior) falla con
                    # mcp 2.0.0+, que renombró McpError a MCPError:
                    # https://github.com/modelcontextprotocol/servers/issues/4570
                    "--with",
                    "mcp<2",
                    "mcp-server-time",
                ],
            }
        },
    )

    # Carga las herramientas del servidor MCP.
    mcp_tools = await mcp_client.get_tools()
    print(f"Cargadas {len(mcp_tools)} herramientas MCP: {[t.name for t in mcp_tools]}")

    agent_with_mcp = create_agent(
        model="openai:gpt-5",
        tools=mcp_tools,
        system_prompt="Eres un asistente útil. Responde en español de España.",
    )

    # ainvoke: llamada asíncrona (la ejecución ocurre en el servidor MCP).
    result = await agent_with_mcp.ainvoke(
        {"messages": [{"role": "user", "content": "¿Qué hora es ahora mismo en San Francisco?"}]}
    )
    for msg in result["messages"]:
        msg.pretty_print()


asyncio.run(main())
```

🔍 **Qué ha pasado (según el vídeo):** el mensaje humano, una llamada a la herramienta de hora actual con la zona horaria `America/Los_Angeles` (el modelo la infiere de «San Francisco» y de su formato) y un resultado que el modelo formatea («las 12:25, hora del Pacífico»).

⚠️ **Tres diferencias entre el vídeo y el notebook actual:**

1. **Número de herramientas.** El vídeo carga **cinco** (añadir tiempo, comparar tiempo, convertir zona horaria, hora actual y tiempo relativo): era un servidor de npm. El notebook actual usa el servidor oficial **de Python**, `mcp-server-time`, que (probado con la versión actual) ofrece **dos**: `get_current_time` y `convert_time`. El propio notebook explica el cambio: el servidor de npm usado antes no se instala en Windows.
2. **Qué necesitas.** La antigua guía de preparación decía «Node.js + `npx`»; el notebook actual lanza el servidor con **`uvx`**, que viene con `uv` (el README del repositorio dice: «uv (incluye `uvx`, requerido por el notebook 5)»). No necesitas Node para este curso.
3. **Jupyter en Windows.** El notebook añade `if sys.platform == "win32": sys.stderr = sys.__stderr__` porque Jupyter sustituye `sys.stderr` por un objeto sin descriptor de archivo real y el subproceso lo necesita. En un script normal **no hace falta**.

⚠️ Las herramientas MCP son **asíncronas**: úsalas con `await agent.ainvoke(...)` (o `astream`), no con `invoke`. Los notebooks usan `await` directamente en una celda; en un script lo envuelves en `asyncio.run`. Además, el resultado de una herramienta MCP llega como una **lista de bloques de texto** (con el JSON del servidor dentro), no como una cadena simple.

📘 **Ampliación oficial:** la documentación actual de MCP (desde `langchain>=1.4.0`) describe una forma nueva, `langchain.mcp.MCPAdapter` (extra `langchain[mcp]`), con `await adapter.list_tools()` y ejemplos siempre asíncronos. **No la he probado**; este curso y su ejemplo final usan `langchain-mcp-adapters` (`MultiServerMCPClient`), que sí he probado (versión 0.3.2) con el servidor `mcp-server-time` real.

📌 **Conceptos de la Lección 5**

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| MCP | Estándar abierto para conectar agentes con herramientas y datos externos | – |
| Servidor MCP | Proceso que publica herramientas y las ejecuta | `uvx mcp-server-time` |
| Transporte *stdio* | El servidor se lanza como subproceso y habla por entrada/salida estándar | `"transport": "stdio"` |
| `MultiServerMCPClient` | Cliente de `langchain_mcp_adapters` para uno o varios servidores | `MultiServerMCPClient({...})` |
| Cargar herramientas | Obtiene las herramientas (y sus descripciones) del servidor | `await mcp_client.get_tools()` |
| Invocación asíncrona | Necesaria porque se habla con un servidor | `await agent.ainvoke(...)` |

---

## Lección 6 · Memoria

**Objetivo:** entender el *runtime* de LangGraph (contexto, almacén, *stream writer*), ver el problema de un agente sin memoria y añadir **memoria a corto plazo** con un *checkpointer* y un `thread_id`.

### 6.1 El *runtime* del agente

🎓 **Teoría.** «Quizá hayas notado que el agente no recordaba las peticiones pasadas.» La memoria viene integrada en los agentes de LangChain a través de **LangGraph**: persiste los mensajes y el estado **entre llamadas** al agente. Antes, un repaso del **contexto de ejecución**. `create_agent` se ejecuta sobre el *runtime* de LangGraph, que expone un objeto con esta información:

| Elemento del *runtime* | Qué es |
|---|---|
| `context` | Información **estática**: ID de usuario, conexiones a bases de datos u otras dependencias que quieras inyectar al invocar el agente |
| `store` | Una instancia de `BaseStore` para **memoria a largo plazo** (no se cubre hoy, pero «es otra gran herramienta para conversaciones largas») |
| *stream writer* | El que se vio en la Lección 3 (modo `custom`) |

Se puede acceder al *runtime* **dentro de las herramientas** y también en el **middleware** personalizado.

### 6.2 Repaso: cómo acceder al contexto

🎓 **Teoría.** Cuatro pasos:

```
1. Definir el ESQUEMA del contexto            @dataclass class RuntimeContext: db: SQLDatabase
2. Dárselo al agente                          create_agent(..., context_schema=RuntimeContext)
3. Leerlo dentro de una tool                  get_runtime(RuntimeContext).context.db
4. Pasar el contexto REAL al invocar          agent.stream(..., context=RuntimeContext(db=db))
```

Es un mecanismo general para pasar información estática de ejecución a herramientas, *prompts* y más.

### 6.3 Preparación y agente SIN memoria

🎓 **Teoría.** La memoria es muy importante, sobre todo en conversaciones largas que pueden interrumpirse o pausarse: quieres que el agente recuerde el estado para que las interacciones sean productivas. En LangChain puede ser **a corto plazo** (persistir mensajes o estado entre invocaciones, lo de hoy) o a largo plazo. Se usa la configuración conocida: la base de datos Chinook, el contexto con la instancia, la herramienta `execute_sql` y el *system prompt* (recuerda que el agente no conoce el esquema: lo descubre sobre la marcha).

💻 **Código** — `L6_memory.ipynb` (celdas 1–5)

```python
"""Lección 6.3 · Agente SQL sin memoria (la configuración conocida de la Lección 1)."""
from dataclasses import dataclass

from langchain.agents import create_agent
from langchain_core.tools import tool
from langgraph.runtime import get_runtime

from sql_db import SQLDatabase

db = SQLDatabase.from_uri("sqlite:///resources/Chinook.db")


@dataclass
class RuntimeContext:
    db: SQLDatabase


@tool
def execute_sql(query: str) -> str:
    """Ejecuta un comando SQLite y devuelve el resultado."""
    runtime = get_runtime(RuntimeContext)
    db = runtime.context.db

    try:
        return db.run(query)
    except Exception as e:
        return f"Error: {e}"


SYSTEM_PROMPT = """Eres un analista de SQLite cuidadoso. Responde siempre en español de España.

Reglas:
- Piensa paso a paso.
- Cuando necesites datos, llama a la herramienta `execute_sql` con UNA sola consulta SELECT.
- Solo lectura; nada de INSERT/UPDATE/DELETE/ALTER/DROP/CREATE/REPLACE/TRUNCATE.
- Limita la salida a 5 filas salvo que el usuario pida expresamente otra cosa.
- Si la herramienta devuelve 'Error:', revisa el SQL e inténtalo de nuevo.
- Prefiere listas de columnas explícitas; evita SELECT *.
"""

agent = create_agent(
    model="openai:gpt-5",
    tools=[execute_sql],
    system_prompt=SYSTEM_PROMPT,
    context_schema=RuntimeContext,
)

# Primera pregunta: el agente descubre las tablas y encuentra la última factura.
question = "Soy Frank Harris. ¿Cuál fue el total de mi última factura?"
steps = []

for step in agent.stream(
    {"messages": [{"role": "user", "content": question}]},
    stream_mode="values",
    context=RuntimeContext(db=db),
):
    step["messages"][-1].pretty_print()
    steps.append(step)

# Pregunta de seguimiento: SIN memoria, el agente no sabe de qué factura hablas.
question = "¿Cuáles fueron los títulos?"

for step in agent.stream(
    {"messages": [{"role": "user", "content": question}]},
    context=RuntimeContext(db=db),
    stream_mode="values",
):
    step["messages"][-1].pretty_print()
```

🔍 **Qué ha pasado (según el vídeo):** la primera pregunta funciona: el agente consulta las tablas de facturas y responde que la factura más reciente de Frank Harris sumó **5,94**. Si repites la misma pregunta, vuelve a hacer el mismo trabajo (dos llamadas a `execute_sql`). Pero la pregunta de seguimiento «¿cuáles fueron los títulos?» **desconcierta al agente**: no sabe de qué se le habla, porque cada invocación empieza de cero.

*(Comprobado contra `Chinook.db`: la última factura de Frank Harris, `InvoiceId` 374 con fecha 2013-07-04, suma 5,94.)*

### 6.4 La solución: `InMemorySaver` + `thread_id`

🎓 **Teoría.** Se importa `InMemorySaver` de `langgraph.checkpoint.memory`, que añade ***checkpointing***, una forma de memoria a corto plazo. Hay un detalle importante: al invocar se pasa un parámetro de configuración **`thread_id`**, que permite seguir el estado de un **hilo** (*thread*); un hilo es como una conversación. Con la primera pregunta se obtiene lo esperado (factura 374, 5,94) y, en el **mismo hilo**, el seguimiento «¿cuáles fueron los títulos?» ahora se entiende: el agente recuerda la conversación anterior, hace una llamada a `execute_sql` y devuelve los títulos de esa factura con un buen resumen.

💻 **Código** — `L6_memory.ipynb` (celdas 6–10). *Depende de 6.3.*

```python
"""Lección 6.4 · Memoria a corto plazo con un checkpointer (continúa el fragmento 6.3)."""
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

agent = create_agent(
    model="openai:gpt-5",
    tools=[execute_sql],
    system_prompt=SYSTEM_PROMPT,
    context_schema=RuntimeContext,
    checkpointer=InMemorySaver(),      # <- aquí se activa la memoria a corto plazo
)

# Misma configuración de hilo en las dos preguntas = misma conversación.
config = {"configurable": {"thread_id": "1"}}

question = "Soy Frank Harris. ¿Cuál fue el total de mi última factura?"
for step in agent.stream(
    {"messages": [{"role": "user", "content": question}]},
    config,                             # <- el thread_id viaja en la configuración
    context=RuntimeContext(db=db),
    stream_mode="values",
):
    step["messages"][-1].pretty_print()

# Seguimiento en el MISMO hilo: ahora sí sabe de qué factura hablas.
question = "¿Cuáles fueron los títulos?"
for step in agent.stream(
    {"messages": [{"role": "user", "content": question}]},
    config,
    context=RuntimeContext(db=db),
    stream_mode="values",
):
    step["messages"][-1].pretty_print()

# Tu turno: haz otra pregunta en el mismo hilo (o cambia el thread_id para empezar de cero).
question = "¿Y cuál fue la factura más cara que he tenido?"
for step in agent.stream(
    {"messages": [{"role": "user", "content": question}]},
    config,
    context=RuntimeContext(db=db),
    stream_mode="values",
):
    step["messages"][-1].pretty_print()
```

🔍 **Qué ha pasado:** el *checkpointer* guarda el estado (la lista de mensajes) tras cada paso, indexado por `thread_id`. Al invocar con el mismo `thread_id`, el agente **recupera** el historial antes de añadir el mensaje nuevo; con otro `thread_id` empezaría una conversación distinta, sin memoria de esta. *(Comprobado con un modelo simulado: con el mismo hilo el modelo recibe los dos mensajes humanos; sin `checkpointer`, solo el actual.)*

*(Comprobado contra `Chinook.db`: los títulos de la factura 374 son «Holier Than Thou», «Through The Never», «My Friend Of Misery», «The Wait», «Blitzkrieg» y «So What».)*

⚠️ `InMemorySaver` guarda el historial **en la memoria del proceso**: al cerrar el programa se pierde. Es para pruebas.

📘 **Ampliación oficial:** para producción, la documentación recomienda un *checkpointer* respaldado por base de datos; el ejemplo que da es `PostgresSaver` (`pip install -U langgraph-checkpoint-postgres "psycopg[binary]"`; `PostgresSaver.from_conn_string(DB_URI)` y `checkpointer.setup()` para crear las tablas). También menciona SQLite y Azure Cosmos DB. Y avisa de que, si borras mensajes del historial, lo que quede debe seguir siendo válido: algunos proveedores esperan que empiece con un mensaje de usuario, y un mensaje de IA con llamadas a herramientas debe ir seguido de sus resultados.

📌 **Conceptos de la Lección 6**

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| *Runtime* de LangGraph | Objeto con `context`, `store` y *stream writer*, accesible desde tools y middleware | `get_runtime(RuntimeContext)` |
| Contexto de ejecución | Datos estáticos inyectados por invocación | `context_schema=` + `context=` |
| Memoria a corto plazo | Persistir mensajes/estado entre invocaciones de una conversación | `checkpointer=InMemorySaver()` |
| *Checkpointing* | Guardar el estado tras cada paso, por hilo | `from langgraph.checkpoint.memory import InMemorySaver` |
| `thread_id` | Identifica el hilo (la conversación) | `{"configurable": {"thread_id": "1"}}` |
| `store` | Memoria a largo plazo (no se cubre en el curso) | `runtime.store` |

---

## Lección 7 · Salida estructurada

**Objetivo:** obtener respuestas en un formato definido con `response_format` y conocer los tipos admitidos.

### 7.1 Para qué sirve

🎓 **Teoría.** Una función potente del agente integrado es su capacidad de producir **salida estructurada**. Si los agentes van a trabajar con **sistemas informáticos existentes**, es esencial que puedan producir datos en **formatos definidos**. El ejemplo: extraer información de contacto estructurada de una **conversación grabada**.

### 7.2 Con un `TypedDict`

🎓 **Teoría.** Se crea un agente sencillo cuyo `response_format` es el `TypedDict` `ContactInfo`. Hay una conversación grabada simulada con los datos de contacto de John Doe incrustados en el texto. Al invocar, la **respuesta estructurada** se adjunta al resultado y coincide con la estructura del `TypedDict`.

💻 **Código** — `L7_structuredOutput.ipynb` (celda 1)

```python
"""Lección 7.2 · Salida estructurada con un TypedDict."""
from typing_extensions import TypedDict

from langchain.agents import create_agent


class ContactInfo(TypedDict):
    name: str
    email: str
    phone: str


agent = create_agent(model="openai:gpt-5-mini", response_format=ContactInfo)

# La conversación está «grabada» con los números dictados en palabras
# (en el curso está en inglés; aquí, en español).
recorded_conversation = """Hemos hablado con John Doe. Trabaja en Example. Su número es, a ver,
cinco, cinco, cinco, uno dos tres, cuatro, cinco, seis siete. ¿Lo has pillado?
Y su correo era john arroba example.com. Quería pedir 50 cajas de cereales Captain Crunch."""

result = agent.invoke(
    {"messages": [{"role": "user", "content": recorded_conversation}]}
)

# La respuesta estructurada va APARTE de los mensajes.
print(result["structured_response"])
# -> un diccionario con name, email y phone, p. ej. {'name': 'John Doe', 'email': 'john@example.com', ...}
```

### 7.3 Con un modelo de Pydantic

🎓 **Teoría.** En Python los agentes admiten varios tipos de datos para la salida estructurada: modelos **Pydantic** (`BaseModel`), **`TypedDict`**, ***dataclasses*** y **diccionarios de esquema JSON** sin procesar. Con `ContactInfo` como `BaseModel`, la respuesta estructurada es ahora una **instancia** de `ContactInfo` con nombre, correo y teléfono **validados**.

💻 **Código** — `L7_structuredOutput.ipynb` (celda 2)

```python
"""Lección 7.3 · Salida estructurada con un modelo de Pydantic."""
from pydantic import BaseModel

from langchain.agents import create_agent


class ContactInfo(BaseModel):
    name: str
    email: str
    phone: str


agent = create_agent(model="openai:gpt-5-mini", response_format=ContactInfo)

recorded_conversation = """Hemos hablado con John Doe. Trabaja en Example. Su número es, a ver,
cinco, cinco, cinco, uno dos tres, cuatro, cinco, seis siete. ¿Lo has pillado?
Y su correo era john arroba example.com. Quería pedir 50 cajas de cereales Captain Crunch."""

result = agent.invoke(
    {"messages": [{"role": "user", "content": recorded_conversation}]}
)

respuesta = result["structured_response"]
print(type(respuesta).__name__)   # -> ContactInfo (una instancia, no un diccionario)
print(respuesta)                  # name='John Doe' email='…' phone='…'
print(respuesta.email)            # acceso por atributo
```

🔍 **Cuándo usar cada uno:** `TypedDict` si quieres un diccionario ligero; **Pydantic** si quieres **validación** (tipos, restricciones) y acceso por atributos.

⚠️ El modelo tiene que **inferir** el correo (`john arroba example.com` → `john@example.com`) y el teléfono dictado en palabras. Depende del modelo; con modelos pequeños el resultado puede variar. La salida estructurada también puede comportarse distinto según el proveedor.

📘 **Ampliación oficial:** la documentación de salida estructurada precisa lo siguiente.

- `response_format` acepta cuatro tipos: Pydantic (devuelve una instancia validada), *dataclass*, `TypedDict` y esquema JSON (los tres últimos, según la documentación, devuelven un diccionario).
- Cuando pasas el tipo directamente, LangChain **elige la estrategia**: `ProviderStrategy` (la salida estructurada nativa del proveedor; la documentación nombra OpenAI, Anthropic y xAI) si el modelo la soporta, y `ToolStrategy` (la consigue mediante una llamada a herramienta, válida para casi cualquier modelo con *tool calling*) en caso contrario. Puedes forzar una explícitamente: `response_format=ToolStrategy(ContactInfo)`.
- Un esquema JSON debe incluir `title` y `description` de nivel superior, y la documentación indica envolverlo en una estrategia explícita, p. ej. `ProviderStrategy(schema)`.

*Probado con un modelo simulado (`ToolStrategy`, langchain 1.4.7):* un `TypedDict` devuelve un `dict`; un modelo Pydantic, una instancia; **una `dataclass` devolvió una instancia de la propia dataclass** (la documentación dice que devuelve un diccionario: compruébalo con tu modelo real); y un esquema JSON pasado directamente funcionó sin envolverlo, aunque la documentación recomienda envolverlo.

📌 **Conceptos de la Lección 7**

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Salida estructurada | Respuesta en un formato definido, para integrarla con otros sistemas | `response_format=ContactInfo` |
| Tipos admitidos | `TypedDict`, Pydantic `BaseModel`, `dataclass`, esquema JSON | `class ContactInfo(TypedDict)` |
| `structured_response` | Clave del resultado con la respuesta estructurada | `result["structured_response"]` |
| Validación (Pydantic) | Comprueba tipos y devuelve una instancia | `class ContactInfo(BaseModel)` |

---

## Lección 8 · Prompt dinámico (middleware)

**Objetivo:** entender los *hooks* de middleware y construir un *system prompt* que cambie según el contexto de ejecución.

### 8.1 Qué es el middleware

🎓 **Teoría.** Con un `create_agent` básico se resuelven muchos problemas; si no cubre tus necesidades, es muy fácil personalizarlo con **middleware**: te permite **insertar código específico de tu agente en puntos clave del bucle ReAct**. LangChain ofrece dos tipos principales de *hooks*:

| Tipo de *hook* | Qué es (en el diagrama del vídeo) |
|---|---|
| ***Node hooks*** | Puntos **en** el bucle (nodos, en morado) |
| ***Interceptor hooks*** | Envuelven los nodos (en blanco): interceptan la llamada |

Casos de uso comunes: **resumen** (*summarization*), **barreras de seguridad** (*guardrails*), **prompts dinámicos** y **reintentos de herramientas**. En esta lección se usan envoltorios de llamada al modelo para elegir *prompts* dinámicamente; en la siguiente, el *hook* posterior al modelo para añadir *human-in-the-loop*.

📘 **Ampliación oficial:** los *hooks* que documenta LangChain, y cuándo se ejecutan:

| *Hook* | Cuándo se ejecuta |
|---|---|
| `before_agent` | Una vez por invocación, antes de empezar el agente |
| `before_model` | Antes de cada llamada al modelo |
| `wrap_model_call` | Envuelve cada llamada al modelo (puede llamar al *handler* cero, una o varias veces) |
| `wrap_tool_call` | Envuelve cada llamada a una herramienta |
| `after_model` | Después de cada respuesta del modelo |
| `after_agent` | Una vez por invocación, cuando el agente termina |

Los `before_*` se ejecutan de primero a último, los `after_*` de último a primero y los `wrap_*` se anidan como llamadas a funciones. `@dynamic_prompt` es un decorador de conveniencia que «genera *system prompts* dinámicos».

### 8.2 El *prompt* dinámico

🎓 **Teoría.** A medida que aumentan el alcance y la duración de las tareas, el *prompt* debe crecer para cubrir todas las fases, pasos y contingencias. Una forma de abordarlo son los **prompts dinámicos**, que se seleccionan **sobre la marcha** usando el contexto de ejecución o el estado actual del agente.

En el vídeo: se conecta con Chinook y se define un contexto con un indicador extra, **`is_employee`**; se define la herramienta `execute_sql`; y una **plantilla** de *system prompt* igual que las anteriores salvo por una adición, `table_limits`, que se rellena según `is_employee`. La función del *prompt* dinámico: si el usuario **no es empleado**, añade límites de tablas; si lo es, no especifica ninguno. El decorador convierte la función en **middleware**, así que al construir el agente se pasa directamente en el argumento `middleware`. Todo lo demás es igual: modelo, herramientas y esquema de contexto (nótese que ya **no** se pasa `system_prompt`).

💻 **Código** — `L8_dynamic.ipynb` (celdas 1–6)

```python
"""Lección 8.2 · System prompt dinámico según el contexto de ejecución."""
from dataclasses import dataclass

from langchain.agents import create_agent
# En el notebook: from langchain.agents.middleware.types import ModelRequest, dynamic_prompt
# (también se pueden importar directamente de langchain.agents.middleware).
from langchain.agents.middleware import ModelRequest, dynamic_prompt
from langchain_core.tools import tool
from langgraph.runtime import get_runtime

from sql_db import SQLDatabase

db = SQLDatabase.from_uri("sqlite:///resources/Chinook.db")


@dataclass
class RuntimeContext:
    is_employee: bool       # <- el dato extra que decidirá el prompt
    db: SQLDatabase


@tool
def execute_sql(query: str) -> str:
    """Ejecuta un comando SQLite y devuelve el resultado."""
    runtime = get_runtime(RuntimeContext)
    db = runtime.context.db

    try:
        return db.run(query)
    except Exception as e:
        return f"Error: {e}"


# Plantilla: igual que el prompt de siempre, con un hueco {table_limits}.
SYSTEM_PROMPT_TEMPLATE = """Eres un analista de SQLite cuidadoso. Responde siempre en español de España.

Reglas:
- Piensa paso a paso.
- Cuando necesites datos, llama a la herramienta `execute_sql` con UNA sola consulta SELECT.
- Solo lectura; nada de INSERT/UPDATE/DELETE/ALTER/DROP/CREATE/REPLACE/TRUNCATE.
- Limita la salida a 5 filas salvo que el usuario pida expresamente otra cosa.
{table_limits}
- Si la herramienta devuelve 'Error:', revisa el SQL e inténtalo de nuevo.
- Prefiere listas de columnas explícitas; evita SELECT *.
"""


@dynamic_prompt   # convierte la función en middleware de prompt dinámico
def dynamic_system_prompt(request: ModelRequest) -> str:
    """Devuelve el prompt de sistema adecuado al usuario de la aplicación."""
    # request.runtime.context es el RuntimeContext que se pasa al invocar.
    if not request.runtime.context.is_employee:
        table_limits = "- Limita el acceso a estas tablas: Album, Artist, Genre, Playlist, PlaylistTrack, Track."
    else:
        table_limits = ""

    return SYSTEM_PROMPT_TEMPLATE.format(table_limits=table_limits)


agent = create_agent(
    model="openai:gpt-5",
    tools=[execute_sql],
    middleware=[dynamic_system_prompt],   # la función decorada va directamente aquí
    context_schema=RuntimeContext,
)
```

### 8.3 Probar los dos perfiles

💻 **Código** — `L8_dynamic.ipynb` (celdas 7–8). *Depende de 8.2.*

```python
"""Lección 8.3 · La misma pregunta con dos perfiles de usuario."""
question = "¿Cuál es la compra más cara de Frank Harris?"

# 1) Usuario NO empleado: el prompt limita las tablas accesibles.
for step in agent.stream(
    {"messages": [{"role": "user", "content": question}]},
    context=RuntimeContext(is_employee=False, db=db),
    stream_mode="values",
):
    step["messages"][-1].pretty_print()

# 2) Usuario empleado: sin límites de tablas.
for step in agent.stream(
    {"messages": [{"role": "user", "content": question}]},
    context=RuntimeContext(is_employee=True, db=db),
    stream_mode="values",
):
    step["messages"][-1].pretty_print()
```

🔍 **Qué ha pasado (según el vídeo):** con `is_employee=False`, tras el mensaje humano el modelo responde que **no puede acceder a las tablas** que necesita para responder. Con `is_employee=True`, hace dos llamadas a `execute_sql` y responde con la compra más cara de Frank Harris (el vídeo da «1386», en 2010).

*(Comprobado contra `Chinook.db`: la factura más cara de Frank Harris es la 145, del 2010-09-23, con un total de **13,86**; la transcripción automática del vídeo «1386» es ese importe sin la coma decimal.)*

⚠️ **Esto no es seguridad.** Los límites de tablas son una **instrucción en el prompt**, no una restricción de la base de datos: un modelo suficientemente «persuadido» podría consultar otras tablas, y la herramienta `execute_sql` sigue ejecutando cualquier SQL válido. Para controlar el acceso de verdad, limita los permisos de la conexión (*Sugerencia, no del curso, sin probar*: usuarios o vistas distintos por rol).

📌 **Conceptos de la Lección 8**

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Middleware | Código tuyo en puntos clave del bucle del agente | `create_agent(..., middleware=[...])` |
| *Node hooks* / *interceptor hooks* | Puntos en el bucle / envoltorios que interceptan las llamadas | – |
| *Prompt* dinámico | *System prompt* calculado en cada llamada con el contexto o el estado | `@dynamic_prompt` |
| `ModelRequest` | La petición al modelo: incluye `runtime` y `state` | `request.runtime.context` |
| Plantilla de prompt | Texto con huecos que rellena la función | `SYSTEM_PROMPT_TEMPLATE.format(...)` |
| Contexto con perfil | Un campo del contexto (`is_employee`) decide el comportamiento | `RuntimeContext(is_employee=…, db=db)` |

---

## Lección 9 · Human-in-the-loop (middleware)

**Objetivo:** interrumpir la ejecución en llamadas a herramientas concretas y reanudarla con decisiones humanas (aprobar, rechazar; también editar).

### 9.1 Qué es y cómo funciona

🎓 **Teoría.** A menudo los agentes necesitan **intervención humana** para resolver situaciones: *human-in-the-loop*. Al definir el agente especificas **sobre qué llamadas a herramientas** quieres retroalimentación humana. Cuando se llama a una de ellas se lanza una **interrupción** que pide una respuesta humana. Puedes configurar varias respuestas permitidas: **aprobaciones**, **rechazos** e incluso **ediciones**.

```
modelo ──► llamada a execute_sql ──► [INTERRUPCIÓN: ¿aprobar?] ──► humano decide
                                                                     │
        approve ──► se ejecuta la tool        reject ──► no se ejecuta; el mensaje vuelve al modelo
```

### 9.2 Crear el agente con `HumanInTheLoopMiddleware`

🎓 **Teoría.** Se crea un agente con el middleware `HumanInTheLoopMiddleware`, donde se indican las herramientas en las que se quiere interrumpir (aquí `execute_sql`) y un conjunto de **decisiones permitidas** (aquí aprobar o rechazar). El agente necesita un ***checkpointer*** para poder pausar y reanudar. El *prompt* incluye una regla nueva para el caso del rechazo: si la base de datos está fuera de línea, pedir al usuario que lo intente más tarde.

💻 **Código** — `L9_HITL.ipynb` (celdas 1–5)

```python
"""Lección 9.2 · Agente SQL con aprobación humana antes de cada consulta."""
from dataclasses import dataclass

from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain_core.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.runtime import get_runtime

from sql_db import SQLDatabase

db = SQLDatabase.from_uri("sqlite:///resources/Chinook.db")


@dataclass
class RuntimeContext:
    db: SQLDatabase


@tool
def execute_sql(query: str) -> str:
    """Ejecuta un comando SQLite y devuelve el resultado."""
    runtime = get_runtime(RuntimeContext)
    db = runtime.context.db

    try:
        return db.run(query)
    except Exception as e:
        return f"Error: {e}"


SYSTEM_PROMPT = """Eres un analista de SQLite cuidadoso. Responde siempre en español de España.

Reglas:
- Piensa paso a paso.
- Cuando necesites datos, llama a la herramienta `execute_sql` con UNA sola consulta SELECT.
- Solo lectura; nada de INSERT/UPDATE/DELETE/ALTER/DROP/CREATE/REPLACE/TRUNCATE.
- Limita la salida a 5 filas salvo que el usuario pida expresamente otra cosa.
- Si la herramienta devuelve 'Error:', revisa el SQL e inténtalo de nuevo.
- Prefiere listas de columnas explícitas; evita SELECT *.
- Si la base de datos está fuera de línea, pide al usuario que lo intente más tarde, sin más comentarios.
"""

agent = create_agent(
    model="openai:gpt-5",
    tools=[execute_sql],
    system_prompt=SYSTEM_PROMPT,
    checkpointer=InMemorySaver(),     # imprescindible: sin él no se puede reanudar
    context_schema=RuntimeContext,
    middleware=[
        HumanInTheLoopMiddleware(
            # Interrumpe ANTES de ejecutar execute_sql y permite solo estas decisiones:
            interrupt_on={"execute_sql": {"allowed_decisions": ["approve", "reject"]}},
        ),
    ],
)
```

### 9.3 Rechazar la llamada

🎓 **Teoría.** Se hace la pregunta «¿cuáles son los nombres de todos los empleados?» **sobre un hilo** (para poder seguir los *checkpoints* cuando se interrumpe el bucle). Se invoca al agente y se comprueba si el resultado tiene la clave **`__interrupt__`**: siempre que exista, se puede **reanudar con ciertas decisiones**. Aquí se **rechaza** la llamada con el mensaje de que la base de datos está fuera de línea: el modelo responde algo como «parece que la base de datos está fuera de línea, inténtalo más tarde».

💻 **Código** — `L9_HITL.ipynb` (celda 6). *Depende de 9.2.*

```python
"""Lección 9.3 · Interrupción y rechazo de la llamada a la herramienta."""
from langgraph.types import Command

question = "¿Cuáles son los nombres de todos los empleados?"

config = {"configurable": {"thread_id": "1"}}   # el hilo permite reanudar después

result = agent.invoke(
    {"messages": [{"role": "user", "content": question}]},
    config=config,
    context=RuntimeContext(db=db),
)

if "__interrupt__" in result:
    # Qué acción está esperando aprobación (la última de la interrupción).
    description = result["__interrupt__"][-1].value["action_requests"][-1]["description"]
    print(f"\033[1;3;31m{80 * '-'}\033[0m")
    print(f"\033[1;3;31m Interrupción: {description}\033[0m")

    # Reanudar con una decisión: RECHAZAR, con un mensaje que lee el modelo.
    result = agent.invoke(
        Command(
            resume={
                "decisions": [{"type": "reject", "message": "La base de datos está fuera de línea."}]
            }
        ),
        config=config,                      # el MISMO thread_id para reanudar
        context=RuntimeContext(db=db),      # y el contexto, otra vez
    )
    print(f"\033[1;3;31m{80 * '-'}\033[0m")

print(result["messages"][-1].content)       # la respuesta del modelo tras el rechazo
```

### 9.4 Aprobar todas las llamadas

🎓 **Teoría.** Se repite con la misma configuración (otro hilo), esta vez **aprobando** todas las llamadas entrantes. Se ve una interrupción y luego **otra más**: el historial de mensajes muestra el mensaje humano, **dos llamadas** a `execute_sql` (lo que cuadra con las dos interrupciones) y el resultado final, que el modelo resume e incluso pregunta si queremos más información. Por eso se usa un `while`: puede haber **varias interrupciones seguidas**.

💻 **Código** — `L9_HITL.ipynb` (celda 7). *Depende de 9.3.*

```python
"""Lección 9.4 · Aprobar todas las llamadas (puede haber varias interrupciones)."""
config = {"configurable": {"thread_id": "2"}}   # otro hilo: conversación nueva

result = agent.invoke(
    {"messages": [{"role": "user", "content": question}]},
    config=config,
    context=RuntimeContext(db=db),
)

while "__interrupt__" in result:
    description = result["__interrupt__"][-1].value["action_requests"][-1]["description"]
    print(f"\033[1;3;31m{80 * '-'}\033[0m")
    print(f"\033[1;3;31m Interrupción: {description}\033[0m")

    result = agent.invoke(
        Command(resume={"decisions": [{"type": "approve"}]}),   # aprobar tal cual
        config=config,                      # mismo thread_id
        context=RuntimeContext(db=db),      # mismo contexto
    )

for msg in result["messages"]:
    msg.pretty_print()
```

🔍 **Qué ha pasado:** cada interrupción corresponde a **una llamada a `execute_sql`**. `result["__interrupt__"][-1].value` contiene `action_requests` (las llamadas propuestas: nombre, argumentos y descripción) y `review_configs` (las decisiones permitidas para cada una). Al reanudar con `Command(resume={"decisions": [...]})`, el agente continúa **desde donde se pausó**: el *checkpointer* guardó el estado.

⚠️ **Trampas de este laboratorio**

- **Falta `checkpointer`:** sin él no hay forma de reanudar. La documentación lo exige («debes configurar un *checkpointer* para persistir el estado entre interrupciones»).
- **Cambiar de `thread_id` al reanudar:** abrirías otra conversación. Usa el mismo.
- **No pasar `context=` al reanudar:** el contexto es una entrada de **cada** invocación, no se guarda con el *checkpoint*. *Probado con un modelo simulado:* si reanudas sin `context`, `get_runtime(...).context` es `None`, la herramienta falla con `Error: 'NoneType' object has no attribute 'db'` **sin romper el programa** (el error vuelve al modelo como texto) y obtienes una respuesta absurda sin ningún aviso.
- **Una decisión por cada acción:** la lista `decisions` debe tener una entrada por llamada pendiente, en el mismo orden.

📘 **Ampliación oficial:** `interrupt_on` admite por herramienta `True` (interrumpe con la configuración por defecto: todas las decisiones), `False` (se aprueba sola, sin interrumpir) o un objeto con `allowed_decisions` (`"approve"`, `"edit"`, `"reject"` y `"respond"`), `description` y `when` (un predicado que decide si interrumpir; desde `langchain>=1.3.3`). El middleware acepta además `description_prefix` (el texto con que empieza la descripción de la interrupción) e `interrupt_mode`. La forma de cada decisión:

| Decisión | Forma | Efecto |
|---|---|---|
| `approve` | `{"type": "approve"}` | Ejecuta la llamada tal cual |
| `edit` | `{"type": "edit", "edited_action": {"name": "execute_sql", "args": {"query": "…"}}}` | Ejecuta la llamada con **argumentos nuevos** |
| `reject` | `{"type": "reject", "message": "…"}` | No la ejecuta; el mensaje (opcional) le explica el rechazo al agente |
| `respond` | `{"type": "respond", "message": "…"}` | Devuelve tu respuesta como resultado de la tool **sin ejecutarla** (la documentación avisa de no usarlo para denegar acciones con efectos: el modelo lo trata como un éxito) |

Para poder **editar**, hay que permitirlo: `{"allowed_decisions": ["approve", "edit", "reject"]}`. *Probado con un modelo simulado (langchain 1.4.7):* al reanudar con una decisión `edit`, la herramienta se ejecuta con la consulta editada y el middleware añade para el modelo una nota que dice que un revisor humano sustituyó la llamada original por la editada.

```python
# Fragmento ilustrativo: requiere una interrupción pendiente en un agente cuyo
# middleware permita "edit" en allowed_decisions (el de 9.2 solo permite approve y reject).
# Reanudar EDITANDO la consulta propuesta:
result = agent.invoke(
    Command(resume={"decisions": [{
        "type": "edit",
        "edited_action": {"name": "execute_sql", "args": {"query": "SELECT FirstName, LastName FROM Employee LIMIT 5"}},
    }]}),
    config=config,
    context=RuntimeContext(db=db),
)
```

*(Comprobado contra `Chinook.db`: la tabla `Employee` tiene 8 filas; el vídeo muestra el resumen que da el modelo, con la lista de nombres.)*

📌 **Conceptos de la Lección 9**

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| *Human-in-the-loop* | Pausar para que una persona valide acciones sensibles | `HumanInTheLoopMiddleware` |
| `interrupt_on` | Qué herramientas interrumpen y qué decisiones se permiten | `{"execute_sql": {"allowed_decisions": [...]}}` |
| Interrupción | Pausa del bucle, devuelta en `result["__interrupt__"]` | `"__interrupt__" in result` |
| Reanudar | Continuar con las decisiones humanas, mismo hilo | `Command(resume={"decisions": [...]})` |
| Decisiones | `approve`, `reject` (con mensaje), `edit` (nuevos argumentos) | `{"type": "approve"}` |
| *Checkpointer* + `thread_id` | Condición para poder reanudar | `checkpointer=InMemorySaver()` |

---

## Conclusión del curso (vídeo)

🎓 **Teoría.** Resumen de lo aprendido: a **construir e invocar un agente** con `create_agent` y usarlo para hablar con una base de datos SQL; los **mensajes** y cómo comunican los elementos del sistema; el ***streaming*** para baja latencia; a **construir herramientas** y a comunicarte con **servidores MCP**; el **middleware** y cómo ampliar el agente con él. «Quizá lo más importante: construir un agente potente es más fácil que nunca con `create_agent`.» Hay una copia del agente SQL con algunas de las funciones que añadiste disponible en Studio, y una página de recursos con documentación y referencias.

---

## Resumen del Módulo 1

| Lección | Tema | Idea central |
|---|---|---|
| 1 | Fast Agent | `create_agent` + una herramienta SQL = agente ReAct funcional; los errores vuelven al modelo, que se corrige |
| 2 | Mensajes | Sistema / Humano / IA / Herramienta, estandarizados entre proveedores; el historial está en `result["messages"]` |
| 3 | Streaming | `values` (estado por paso), `messages` (token a token), `custom` (datos de tus tools) |
| 4 | Herramientas | La descripción (y el nombre y los tipos) decide si el modelo usa la herramienta |
| 5 | MCP | Herramientas descritas y ejecutadas en un servidor MCP; se usan con `ainvoke` |
| 6 | Memoria | `InMemorySaver` + `thread_id` = memoria a corto plazo por conversación |
| 7 | Salida estructurada | `response_format` (Pydantic, `TypedDict`…) → `result["structured_response"]` |
| 8 | Prompt dinámico | `@dynamic_prompt` calcula el prompt con el contexto de ejecución |
| 9 | HITL | `HumanInTheLoopMiddleware` + `Command(resume={"decisions": [...]})` |

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Crear un agente | `create_agent(model="openai:gpt-5-mini", tools=[…], system_prompt="…", context_schema=…, checkpointer=…, response_format=…, middleware=[…])` |
| Invocar | `agent.invoke({"messages": "Hola"})` (también `[HumanMessage("…")]` o `{"role": "user", "content": "…"}`) |
| Leer la respuesta | `result["messages"][-1].content` |
| Ver los tokens consumidos | `result["messages"][-1].usage_metadata` |
| Ver el estado tras cada paso | `agent.stream(input, stream_mode="values")` |
| Ver los tokens según llegan | `for token, meta in agent.stream(input, stream_mode="messages"): print(token.content, end="")` |
| Emitir datos desde una tool | `get_stream_writer()` + `stream_mode=["values", "custom"]` (trozos `(modo, contenido)`) |
| Definir una tool | `@tool` + tipos + *docstring* (`@tool("nombre", parse_docstring=True, description="…")`) |
| Pasar datos a las tools | `context_schema=RuntimeContext` + `context=RuntimeContext(…)` + `get_runtime(RuntimeContext).context` |
| Usar tools de un servidor MCP | `await MultiServerMCPClient({...}).get_tools()` + `await agent.ainvoke(…)` |
| Dar memoria | `checkpointer=InMemorySaver()` + `{"configurable": {"thread_id": "1"}}` |
| Salida estructurada | `response_format=ContactInfo` → `result["structured_response"]` |
| Prompt dinámico | `@dynamic_prompt def f(request: ModelRequest) -> str` + `middleware=[f]` |
| Pedir aprobación humana | `HumanInTheLoopMiddleware(interrupt_on={"tool": {"allowed_decisions": ["approve", "reject"]}})` + `checkpointer` |
| ¿Hay interrupción? | `"__interrupt__" in result` → `result["__interrupt__"][-1].value["action_requests"]` |
| Reanudar | `agent.invoke(Command(resume={"decisions": [{"type": "approve"}]}), config=config, context=ctx)` |
| Depurar | LangSmith (`LANGSMITH_TRACING=true`) o Studio (`langgraph dev`) |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| `ModuleNotFoundError: sql_db` | Ejecutas un fragmento desde otra carpeta: hazlo desde la raíz del curso (donde está `sql_db.py`) |
| `DeprecationWarning` de `langchain_community` | Estás importando `langchain_community.utilities.SQLDatabase`; usa `sql_db.SQLDatabase` (esta carpeta) |
| El agente «olvida» lo anterior | Falta `checkpointer` o cambia el `thread_id` entre llamadas |
| La tool nunca se usa | Descripción pobre: usa `description=` clara (p. ej. «úsala siempre…, aunque sean enteros») |
| `ValueError: Found invalid Google-Style docstring` | Usas `parse_docstring=True` con un *docstring* sin `Args:` (o en otro estilo) |
| `NotImplementedError` con una tool MCP | Usaste `invoke` (síncrono): las tools MCP son asíncronas, usa `ainvoke` |
| `uvx` no encontrado en L5 | Instala `uv` (incluye `uvx`) o usa el servidor MCP propio del ejemplo final (`mcp-local`) |
| Solo carga 2 herramientas MCP (el vídeo dice 5) | Es normal: el notebook actual usa el servidor de Python, el vídeo el de npm |
| `result["structured_response"]` da `KeyError` | No pasaste `response_format` a `create_agent` |
| El «solo lectura» no se cumple | El prompt es una instrucción, no una barrera: restringe los permisos de la conexión |
| El modelo se salta los límites de tablas (L8) | Los límites son del prompt, no de la BD |
| No se puede reanudar tras la interrupción | Falta `checkpointer`, o cambias el `thread_id` al reanudar |
| Tras reanudar, la tool falla con `'NoneType' object…` | Olvidaste `context=` en la invocación de reanudar |
| `UnicodeEncodeError` en la consola de Windows | El ejemplo final fuerza UTF-8; en tus propios scripts usa `sys.stdout.reconfigure(encoding="utf-8")` |
| `LANGSMITH_TRACING=true` da error | Falta un `LANGSMITH_API_KEY` válido |

### ✅ Lista de comprobación

- [ ] Vídeos «Getting Started» e «Introducción» vistos en la plataforma
- [ ] L1 · Agente SQL ejecutado, y visto un error de SQL que el agente corrige
- [ ] L2 · Los cuatro tipos de mensaje identificados; `usage_metadata` mirado
- [ ] L3 · Probados los tres modos de *streaming* (`values`, `messages`, `custom`)
- [ ] L4 · Comprobado cómo cambia el uso de la calculadora con `description=`
- [ ] L5 · Servidor MCP de hora cargado y consultado con `ainvoke`
- [ ] L6 · Seguimiento con y sin `thread_id`
- [ ] L7 · Salida estructurada con `TypedDict` y con Pydantic
- [ ] L8 · Probados los dos perfiles (`is_employee` falso y verdadero)
- [ ] L9 · Rechazada y aprobada una llamada a `execute_sql`
- [ ] Ejemplo final ejecutado (`lista` y, al menos, una demo)
- [ ] (Opcional) Studio con `langgraph dev`; trazas de LangSmith

---

## Ejemplo final integrador del Módulo 1

Un único programa, **Analista SQL de la discográfica Chinook**, que reúne todo lo explicado en este documento. Está guardado también como archivo ejecutable: `01-Modulo-1-Ejemplo-Final.py` (misma carpeta). **Como el curso tiene un único módulo, este ejemplo hace también de «ejemplo global»:** no hay carpeta `Ejemplo-Global`.

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| `MODELO = "openai:gpt-5-mini"` (una sola línea) | 2.1 | Modelo configurable (alternativa DeepSeek documentada) |
| `@dataclass RuntimeContext` | 1.2, 6.2, 8.2 | Contexto de ejecución (`db`, `is_employee`) |
| `@tool execute_sql` + `get_runtime` | 1.3 | Herramienta SQL que lee el contexto y devuelve el error como texto |
| `PLANTILLA_PROMPT` / `PROMPT_SISTEMA` / `PROMPT_HITL` | 1.4, 8.2, 9.2 | *System prompt* y su plantilla con hueco |
| `crear_agente_sql()` | 1.5, 6.4, 9.2 | `create_agent` + `tools` + `context_schema` (+ `checkpointer`, `middleware`) |
| `demo_sql()` | 1.6 | Bucle ReAct, autocorrección |
| `demo_mensajes()` + `check_haiku_lines` | 2.4 – 2.7 | Formatos de mensaje, `ToolMessage`, metadatos |
| `demo_streaming()` + `contar_filas` | 3.2 – 3.4 | `values`, `messages`, `custom` con `get_stream_writer` |
| `real_number_calculator` + `demo_herramientas()` | 4.2, 4.3 | `@tool` con nombre, `parse_docstring` y `description` |
| `servidor_mcp()` / `conexion_mcp()` / `_demo_mcp()` | 5.2 | `MultiServerMCPClient` por *stdio* y `ainvoke` |
| `demo_memoria()` | 6.3, 6.4 | Sin memoria frente a `InMemorySaver` + `thread_id` |
| `ContactInfoDict` / `ContactInfoModel` + `demo_estructurada()` | 7.2, 7.3 | `response_format` |
| `dynamic_system_prompt` + `demo_dinamico()` | 8.2, 8.3 | `@dynamic_prompt` según `is_employee` |
| `imprimir_interrupcion()` + `demo_hitl()` | 9.3, 9.4 | `HumanInTheLoopMiddleware`, rechazo y aprobación |
| `main()` con `argparse` | – | Una demo por función, ejecutables por separado |

### Código completo

```python
"""
EJEMPLO FINAL DEL MÓDULO 1 · Analista SQL de la discográfica Chinook
======================================================================

Un único programa que reúne TODO lo explicado en el curso «Quickstart -
LangChain Essentials - Python» (un solo módulo con nueve laboratorios). Como el
curso tiene un único módulo, este ejemplo hace también de «ejemplo global».

El hilo conductor es el del propio curso: un agente que consulta la base de
datos de ejemplo Chinook (una tienda de música) con SQL.

    Lección 1 · ``create_agent`` + herramienta ``execute_sql`` + contexto de
                ejecución (``context_schema`` y ``get_runtime``)   -> demo_sql
    Lección 2 · Mensajes: formatos (objeto, cadena, diccionario), ToolMessage,
                ``usage_metadata`` y ``response_metadata``          -> demo_mensajes
    Lección 3 · Streaming: ``values``, ``messages`` y ``custom``
                (``get_stream_writer``)                              -> demo_streaming
    Lección 4 · Herramientas: ``@tool`` con ``parse_docstring`` y
                ``description``                                      -> demo_herramientas
    Lección 5 · MCP: ``MultiServerMCPClient`` por stdio, asíncrono   -> demo_mcp
    Lección 6 · Memoria a corto plazo: ``InMemorySaver`` + ``thread_id``
                                                                     -> demo_memoria
    Lección 7 · Salida estructurada: ``response_format`` (TypedDict y
                Pydantic)                                            -> demo_estructurada
    Lección 8 · Prompt dinámico: ``@dynamic_prompt`` según el contexto
                                                                     -> demo_dinamico
    Lección 9 · Human-in-the-loop: ``HumanInTheLoopMiddleware`` y
                ``Command(resume=...)``                              -> demo_hitl

Requisitos
----------
* ``.env`` con ``OPENAI_API_KEY`` (opcional: ``LANGSMITH_*`` para ver las trazas).
* Paquetes: ``langchain``, ``langchain-openai``, ``langgraph``,
  ``langchain-mcp-adapters``, ``mcp``, ``sqlalchemy``, ``python-dotenv``
  (todos en ``requirements.txt``).
* ``resources/Chinook.db`` y ``sql_db.py`` en la raíz del curso. Si falta la base
  de datos, las demos que la necesitan se omiten con un mensaje.
* Demo ``mcp``: ``uvx`` (viene con ``uv``) para usar el servidor de hora del
  curso. Si no está, se usa el servidor MCP propio de este mismo archivo.

Uso (desde cualquier carpeta)
-----------------------------
    python 01-Modulo-1-Ejemplo-Final.py                 # todas las demos
    python 01-Modulo-1-Ejemplo-Final.py lista           # muestra las demos
    python 01-Modulo-1-Ejemplo-Final.py sql memoria     # solo esas demos
    python 01-Modulo-1-Ejemplo-Final.py sql --pregunta "¿Cuántos clientes hay?"
    python 01-Modulo-1-Ejemplo-Final.py mcp-local       # MCP con el servidor propio
    python 01-Modulo-1-Ejemplo-Final.py --servidor-mcp  # (interno) arranca ese servidor
"""

import argparse
import asyncio
import shutil
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Literal, Optional

# Carpeta raíz del curso (contiene resources/ y sql_db.py). Los ejemplos viven en
# una subcarpeta, así que se calcula desde la ubicación de ESTE archivo: funciona
# igual lo ejecutes desde donde lo ejecutes.
RAIZ_CURSO = Path(__file__).resolve().parent.parent
RUTA_CHINOOK = RAIZ_CURSO / "resources" / "Chinook.db"

# ``sql_db.py`` (módulo auxiliar oficial del curso) está en la raíz del curso.
if str(RAIZ_CURSO) not in sys.path:
    sys.path.insert(0, str(RAIZ_CURSO))

from dotenv import load_dotenv  # noqa: E402
from langchain.agents import create_agent  # noqa: E402
from langchain.agents.middleware import (  # noqa: E402
    HumanInTheLoopMiddleware,
    ModelRequest,
    dynamic_prompt,
)
from langchain.tools import tool  # noqa: E402
from langchain_core.messages import HumanMessage  # noqa: E402
from langgraph.checkpoint.memory import InMemorySaver  # noqa: E402
from langgraph.config import get_stream_writer  # noqa: E402
from langgraph.runtime import get_runtime  # noqa: E402
from langgraph.types import Command  # noqa: E402
from pydantic import BaseModel  # noqa: E402
from typing_extensions import TypedDict  # noqa: E402

from sql_db import SQLDatabase  # noqa: E402

load_dotenv()  # OPENAI_API_KEY, LANGSMITH_*… (busca el .env hacia arriba)

# En Windows la consola puede no admitir los emojis o símbolos que a veces
# devuelve el modelo: forzamos UTF-8 (y sustituimos lo imposible) para no fallar.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Los servidores MCP por stdio lanzan subprocesos; en Windows hace falta el
# ProactorEventLoop (Lección 5).
if sys.platform == "win32":
    if not isinstance(asyncio.get_event_loop_policy(), asyncio.WindowsProactorEventLoopPolicy):
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

# =============================================================================
# MODELO (se cambia en UNA sola línea)
# =============================================================================
# El curso usa modelos de OpenAI y, según el laboratorio, gpt-5-nano, gpt-5-mini
# o gpt-5 (el curso avisa de que otro modelo puede dar resultados distintos).
# Aquí se usa uno solo para todo el programa.
#
# Alternativa DeepSeek (requiere ``pip install langchain-deepseek`` y
# DEEPSEEK_API_KEY en el .env):
#
#     from langchain.chat_models import init_chat_model
#     MODELO = init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)
#
# Límites con otro proveedor: la salida estructurada (demo_estructurada) y las
# llamadas a herramientas pueden comportarse distinto, y los modelos del curso
# para trazas/evaluación de LangSmith no cambian con esta constante.
MODELO = "openai:gpt-5-mini"


# =============================================================================
# 1. CONTEXTO Y HERRAMIENTA SQL (Lecciones 1, 6, 8 y 9)
# =============================================================================
@dataclass
class RuntimeContext:
    """Contexto de ejecución inyectado en cada invocación (Lecciones 1, 6 y 8).

    Attributes:
        db: Base de datos a la que accede la herramienta ``execute_sql``.
        is_employee: ``True`` si quien pregunta es empleado (Lección 8); decide
            si el prompt dinámico limita las tablas accesibles.
    """

    db: SQLDatabase
    is_employee: bool = True


@tool
def execute_sql(query: str) -> str:
    """Ejecuta un comando SQLite y devuelve el resultado."""
    # get_runtime devuelve el «runtime» del agente; su contexto lleva la base de datos.
    runtime = get_runtime(RuntimeContext)
    db = runtime.context.db

    try:
        return db.run(query)
    except Exception as e:  # el error vuelve al modelo para que corrija el SQL
        return f"Error: {e}"


@tool
def contar_filas(tabla: str) -> str:
    """Cuenta las filas de una tabla de la base de datos (emite progreso por streaming).

    Args:
        tabla: Nombre exacto de la tabla.
    """
    # Lección 3: el «stream writer» emite datos propios al modo ``custom``.
    escribir = get_stream_writer()
    db = get_runtime(RuntimeContext).context.db

    escribir(f"Buscando datos de la tabla: {tabla}")
    if tabla not in db.get_usable_table_names():  # evita inyectar SQL con el nombre
        return f"Error: la tabla «{tabla}» no existe."
    resultado = db.run(f'SELECT COUNT(*) FROM "{tabla}"')   # p. ej. "[(347,)]"
    escribir(f"Datos obtenidos de la tabla: {tabla}")
    return f"Resultado de COUNT(*) en la tabla {tabla}: {resultado}"


PLANTILLA_PROMPT = """Eres un analista de SQLite cuidadoso. Responde siempre en español de España.

Reglas:
- Piensa paso a paso.
- Cuando necesites datos, llama a la herramienta `execute_sql` con UNA sola consulta SELECT.
- Solo lectura; nada de INSERT/UPDATE/DELETE/ALTER/DROP/CREATE/REPLACE/TRUNCATE.
- Limita la salida a 5 filas salvo que el usuario pida expresamente otra cosa.
{limites_tablas}
- Si la herramienta devuelve 'Error:', revisa el SQL e inténtalo de nuevo.
- Prefiere listas de columnas explícitas; evita SELECT *.
"""

# Prompt fijo (sin límites de tablas) para las demos que no son dinámicas.
PROMPT_SISTEMA = PLANTILLA_PROMPT.format(limites_tablas="")

# Lección 9: el prompt añade qué hacer si el rechazo dice que la BD está fuera de línea.
PROMPT_HITL = PROMPT_SISTEMA + (
    "- Si la base de datos está fuera de línea, pide al usuario que lo intente "
    "más tarde, sin más comentarios.\n"
)


# =============================================================================
# 2. UTILIDADES
# =============================================================================
def titulo(texto: str) -> None:
    """Imprime un título de sección legible."""
    print(f"\n===== {texto} =====")


def abrir_bd() -> Optional[SQLDatabase]:
    """Abre Chinook.db desde ``resources/``; devuelve ``None`` si no existe."""
    if not RUTA_CHINOOK.exists():
        print(f"⚠️  Falta {RUTA_CHINOOK}: se omite esta demo (ver 00-Bienvenida).")
        return None
    # as_posix(): la URI de SQLAlchemy usa barras normales también en Windows.
    return SQLDatabase.from_uri(f"sqlite:///{RUTA_CHINOOK.as_posix()}")


def mostrar_pasos(agent, pregunta: str, contexto: Optional[RuntimeContext] = None,
                  config: Optional[dict] = None) -> None:
    """Lanza una pregunta con ``stream_mode="values"`` e imprime cada paso.

    Args:
        agent: Agente creado con ``create_agent``.
        pregunta: Texto de la pregunta del usuario.
        contexto: Contexto de ejecución (``RuntimeContext``) o ``None``.
        config: Configuración de la invocación (por ejemplo, ``thread_id``).
    """
    for step in agent.stream(
        {"messages": [{"role": "user", "content": pregunta}]},
        config,
        context=contexto,
        stream_mode="values",
    ):
        step["messages"][-1].pretty_print()


def crear_agente_sql(**kwargs):
    """Crea el agente SQL base de las Lecciones 1, 6 y 9.

    Args:
        **kwargs: Argumentos extra de ``create_agent`` (``checkpointer``,
            ``middleware``, ``system_prompt``…). Si no se da ``system_prompt``
            se usa el prompt estándar.

    Returns:
        El agente compilado.
    """
    kwargs.setdefault("system_prompt", PROMPT_SISTEMA)
    return create_agent(
        model=MODELO,
        tools=[execute_sql],
        context_schema=RuntimeContext,
        **kwargs,
    )


# =============================================================================
# 3. DEMOS
# =============================================================================
def demo_sql(pregunta: Optional[str] = None) -> None:
    """Lección 1: agente SQL rápido (bucle ReAct con una sola herramienta).

    Args:
        pregunta: Pregunta propia; si es ``None`` se usan las del curso.
    """
    titulo("Lección 1 · Agente SQL rápido (create_agent + execute_sql)")
    db = abrir_bd()
    if db is None:
        return
    agent = crear_agente_sql()
    # El agente NO conoce el esquema: lo descubre con consultas y se autocorrige.
    preguntas = [pregunta] if pregunta else [
        "¿Qué tabla tiene el mayor número de registros?",
        "¿Qué género tiene de media las pistas más largas?",
    ]
    for p in preguntas:
        print(f"\n--- Pregunta: {p}")
        mostrar_pasos(agent, p, RuntimeContext(db=db))


def demo_mensajes() -> None:
    """Lección 2: tipos y formatos de mensaje, ToolMessage y metadatos."""
    titulo("Lección 2 · Modelos y mensajes")

    # 1) Mensaje humano como objeto. El último mensaje del resultado es un AIMessage.
    agent = create_agent(model=MODELO, system_prompt="Eres un comediante full stack")
    result = agent.invoke({"messages": [HumanMessage("Hola, ¿qué tal estás?")]})
    print("Respuesta:", result["messages"][-1].content)
    print("Tipo del último mensaje:", type(result["messages"][-1]).__name__)
    for msg in result["messages"]:
        print(f"  {msg.type}: {msg.content}")

    # 2) Formatos alternativos: la cadena de system_prompt es un SystemMessage;
    #    una cadena en «messages» es un HumanMessage; también valen diccionarios.
    agent = create_agent(model=MODELO, system_prompt="Eres un poeta deportivo muy escueto.")
    result = agent.invoke({"messages": "Háblame del béisbol"})
    print("\nCon cadena:", result["messages"][-1].content)
    result = agent.invoke(
        {"messages": {"role": "user", "content": "Escribe un haiku sobre los velocistas"}}
    )
    print("Con diccionario:", result["messages"][-1].content)

    # 3) Una herramienta genera mensajes de tipo ToolMessage.
    agent = create_agent(
        model=MODELO,
        tools=[check_haiku_lines],
        system_prompt="Eres un poeta deportivo que solo escribe haikus. Siempre revisas tu trabajo.",
    )
    result = agent.invoke({"messages": "Escríbeme un poema, por favor"})
    print("\nTotal de mensajes:", len(result["messages"]))
    for msg in result["messages"]:
        msg.pretty_print()

    # 4) Metadatos del último mensaje de IA.
    print("\nusage_metadata:", result["messages"][-1].usage_metadata)
    print("response_metadata:", result["messages"][-1].response_metadata)


@tool
def check_haiku_lines(text: str):
    """Comprueba si el texto del haiku tiene exactamente 3 líneas.

    Args:
        text: El haiku completo, con un salto de línea entre versos.

    Returns:
        Un mensaje que indica si el haiku es correcto o cuántas líneas tiene.
    """
    # Divide el texto en líneas, ignorando espacios y líneas vacías.
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    print(f"Comprobando el haiku, tiene {len(lines)} líneas:\n {text}")

    if len(lines) != 3:
        return f"¡Incorrecto! Este haiku tiene {len(lines)} líneas. Un haiku debe tener exactamente 3."
    return "Correcto, este haiku tiene 3 líneas."


def demo_streaming() -> None:
    """Lección 3: modos de streaming ``values``, ``messages`` y ``custom``."""
    titulo("Lección 3 · Streaming")
    db = abrir_bd()
    if db is None:
        return

    # invoke: el resultado llega de golpe, sin streaming.
    comediante = create_agent(model=MODELO, system_prompt="Eres un comediante full stack")
    resultado = comediante.invoke({"messages": [{"role": "user", "content": "Cuéntame un chiste"}]})
    print("invoke (de golpe):", resultado["messages"][-1].content)

    # values: el estado completo tras cada paso del bucle del agente.
    print("\n--- stream_mode='values'")
    for step in comediante.stream(
        {"messages": [{"role": "user", "content": "Cuéntame un chiste de padres"}]},
        stream_mode="values",
    ):
        step["messages"][-1].pretty_print()

    # messages: token a token, con la mínima latencia (ideal para chatbots).
    print("\n--- stream_mode='messages'")
    for token, metadata in comediante.stream(
        {"messages": [{"role": "user", "content": "Escribe un poema apto para toda la familia."}]},
        stream_mode="messages",
    ):
        print(f"{token.content}", end="")
    print()

    # custom: datos propios emitidos desde una herramienta con get_stream_writer.
    # Con varios modos a la vez, cada trozo es una tupla (modo, contenido).
    print("\n--- stream_mode=['values', 'custom']")
    agent = create_agent(model=MODELO, tools=[contar_filas], context_schema=RuntimeContext)
    for modo, contenido in agent.stream(
        {"messages": [{"role": "user", "content": "¿Cuántas filas tiene la tabla Album?"}]},
        context=RuntimeContext(db=db),
        stream_mode=["values", "custom"],
    ):
        if modo == "custom":
            print("[custom]", contenido)       # progreso de la herramienta
        else:
            contenido["messages"][-1].pretty_print()


@tool(
    "calculator",
    parse_docstring=True,
    description=(
        "Realiza operaciones aritméticas básicas con dos números reales. "
        # (En el cuaderno original falta el espacio entre las dos frases.)
        "Úsala siempre que haya operaciones con cualquier número, aunque sean enteros."
    ),
)
def real_number_calculator(
    a: float, b: float, operation: Literal["add", "subtract", "multiply", "divide"]
) -> float:
    """Realiza operaciones aritméticas básicas con dos números reales.

    Args:
        a (float): El primer número.
        b (float): El segundo número.
        operation (Literal["add", "subtract", "multiply", "divide"]):
            La operación aritmética que se realizará.

            - `"add"`: devuelve la suma de `a` y `b`.
            - `"subtract"`: devuelve el resultado de `a - b`.
            - `"multiply"`: devuelve el producto de `a` y `b`.
            - `"divide"`: devuelve el resultado de `a / b`. Falla si `b` es cero.

    Returns:
        float: El resultado numérico de la operación indicada.

    Raises:
        ValueError: Si la operación no es válida o se intenta dividir entre cero.
    """
    print("🧮  Invocando la calculadora")
    if operation == "add":
        return a + b
    elif operation == "subtract":
        return a - b
    elif operation == "multiply":
        return a * b
    elif operation == "divide":
        if b == 0:
            raise ValueError("No se permite dividir entre cero.")
        return a / b
    else:
        raise ValueError(f"Operación no válida: {operation}")


def demo_herramientas() -> None:
    """Lección 4: la descripción de la herramienta decide si el modelo la usa."""
    titulo("Lección 4 · Herramientas")

    # El LLM ve el nombre, la descripción y los argumentos (con sus tipos y
    # descripciones, extraídos del docstring por parse_docstring=True).
    print("Nombre:", real_number_calculator.name)
    print("Descripción:", real_number_calculator.description)
    print("Argumentos:", real_number_calculator.args)

    agent = create_agent(
        model=MODELO,
        tools=[real_number_calculator],
        system_prompt="Eres un asistente útil. Responde en español de España.",
    )
    for operacion in ("3.1125 * 4.1234", "3 * 4", "3.0 * 4.0"):
        result = agent.invoke(
            {"messages": [{"role": "user", "content": f"¿Cuánto es {operacion}?"}]}
        )
        print(f"{operacion} ->", result["messages"][-1].content)


def servidor_mcp() -> None:
    """Arranca un servidor MCP propio por stdio (modo ``--servidor-mcp``).

    Sustituye al servidor de hora del curso (``mcp-server-time``) cuando no hay
    ``uvx`` o se pide ``mcp-local``. Solo ofrece la herramienta ``get_current_time``.
    """
    from datetime import datetime
    from zoneinfo import ZoneInfo

    from mcp.server.fastmcp import FastMCP

    servidor = FastMCP("hora-local")

    @servidor.tool()
    def get_current_time(timezone: str = "Europe/Madrid") -> str:
        """Devuelve la fecha y la hora actuales en la zona horaria IANA indicada.

        Args:
            timezone: Zona horaria IANA, por ejemplo ``America/Los_Angeles``.
        """
        try:
            ahora = datetime.now(ZoneInfo(timezone))
        except Exception as e:
            return f"Error: zona horaria no válida «{timezone}» ({e})"
        return f"{ahora:%Y-%m-%d %H:%M:%S} ({timezone})"

    servidor.run(transport="stdio")  # stdout queda reservado al protocolo MCP


def conexion_mcp(local: bool) -> Dict[str, dict]:
    """Construye la configuración de conexiones de ``MultiServerMCPClient``.

    Args:
        local: ``True`` fuerza el servidor MCP propio de este archivo.

    Returns:
        Diccionario de conexiones (nombre del servidor -> configuración stdio).
    """
    uvx = None if local else shutil.which("uvx")
    if uvx is None:
        print("(Usando el servidor MCP propio de este archivo: solo get_current_time.)")
        return {
            "time": {
                "transport": "stdio",
                "command": sys.executable,
                "args": [str(Path(__file__).resolve()), "--servidor-mcp"],
            }
        }
    # Servidor oficial de hora del curso. Se pasa la ruta absoluta de uvx (evita
    # diferencias de búsqueda del ejecutable en Windows).
    return {
        "time": {
            "transport": "stdio",
            "command": uvx,
            "args": [
                "--cache-dir",
                str(Path(tempfile.gettempdir()) / "mcp-uv-cache"),
                # mcp-server-time (mcp>=1.23.0, sin límite superior) falla con
                # mcp 2.0.0+, que renombró McpError a MCPError:
                # https://github.com/modelcontextprotocol/servers/issues/4570
                "--with",
                "mcp<2",
                "mcp-server-time",
            ],
        }
    }


async def _demo_mcp(local: bool) -> None:
    """Cuerpo asíncrono de la Lección 5 (las herramientas MCP son asíncronas)."""
    from langchain_mcp_adapters.client import MultiServerMCPClient

    mcp_client = MultiServerMCPClient(conexion_mcp(local))
    # Las descripciones de las herramientas se piden al servidor MCP.
    mcp_tools = await mcp_client.get_tools()
    print(f"Cargadas {len(mcp_tools)} herramientas MCP: {[t.name for t in mcp_tools]}")

    agent_with_mcp = create_agent(
        model=MODELO,
        tools=mcp_tools,
        system_prompt="Eres un asistente útil. Responde en español de España.",
    )
    # ainvoke (no invoke): la ejecución ocurre en el servidor MCP, vía E/S asíncrona.
    result = await agent_with_mcp.ainvoke(
        {"messages": [{"role": "user", "content": "¿Qué hora es ahora mismo en San Francisco?"}]}
    )
    for msg in result["messages"]:
        msg.pretty_print()


def demo_mcp(local: bool = False) -> None:
    """Lección 5: herramientas de un servidor MCP.

    Args:
        local: ``True`` usa el servidor MCP propio en vez del ``mcp-server-time``.
    """
    titulo("Lección 5 · Herramientas con MCP" + (" (servidor propio)" if local else ""))
    asyncio.run(_demo_mcp(local))


def demo_memoria() -> None:
    """Lección 6: sin memoria el agente olvida; con ``InMemorySaver`` recuerda."""
    titulo("Lección 6 · Memoria a corto plazo")
    db = abrir_bd()
    if db is None:
        return
    contexto = RuntimeContext(db=db)
    primera = "Soy Frank Harris. ¿Cuál fue el total de mi última factura?"
    seguimiento = "¿Cuáles fueron los títulos?"

    print("\n--- SIN memoria: el seguimiento no tiene de qué hablar")
    sin_memoria = crear_agente_sql()
    mostrar_pasos(sin_memoria, primera, contexto)
    mostrar_pasos(sin_memoria, seguimiento, contexto)

    print("\n--- CON memoria (checkpointer + thread_id): el seguimiento sí se entiende")
    con_memoria = crear_agente_sql(checkpointer=InMemorySaver())
    config = {"configurable": {"thread_id": "1"}}   # un hilo = una conversación
    mostrar_pasos(con_memoria, primera, contexto, config)
    mostrar_pasos(con_memoria, seguimiento, contexto, config)


class ContactInfoDict(TypedDict):
    """Salida estructurada como ``TypedDict``: el resultado es un diccionario."""

    name: str
    email: str
    phone: str


class ContactInfoModel(BaseModel):
    """Salida estructurada como modelo de Pydantic: el resultado es una instancia validada."""

    name: str
    email: str
    phone: str


def demo_estructurada() -> None:
    """Lección 7: respuesta en un formato definido con ``response_format``."""
    titulo("Lección 7 · Salida estructurada")
    conversacion = (
        "Hemos hablado con John Doe. Trabaja en Example. Su número es, a ver, "
        "cinco, cinco, cinco, uno dos tres, cuatro, cinco, seis siete. ¿Lo has "
        "pillado? Y su correo era john arroba example.com. Quería pedir 50 cajas "
        "de cereales Captain Crunch."
    )
    for esquema in (ContactInfoDict, ContactInfoModel):
        agent = create_agent(model=MODELO, response_format=esquema)
        result = agent.invoke({"messages": [{"role": "user", "content": conversacion}]})
        # La respuesta estructurada va aparte de los mensajes.
        respuesta = result["structured_response"]
        print(f"{esquema.__name__} -> {type(respuesta).__name__}: {respuesta}")


@dynamic_prompt
def dynamic_system_prompt(request: ModelRequest) -> str:
    """Genera el prompt de sistema según el contexto de ejecución (Lección 8).

    Args:
        request: Petición al modelo; ``request.runtime.context`` es el contexto.

    Returns:
        El prompt, con límites de tablas si el usuario no es empleado.
    """
    if not request.runtime.context.is_employee:
        limites_tablas = "- Limita el acceso a estas tablas: Album, Artist, Genre, Playlist, PlaylistTrack, Track."
    else:
        limites_tablas = ""
    return PLANTILLA_PROMPT.format(limites_tablas=limites_tablas)


def demo_dinamico() -> None:
    """Lección 8: el mismo agente, dos prompts distintos según ``is_employee``."""
    titulo("Lección 8 · Prompt dinámico (middleware)")
    db = abrir_bd()
    if db is None:
        return
    agent = create_agent(
        model=MODELO,
        tools=[execute_sql],
        middleware=[dynamic_system_prompt],   # sin system_prompt: lo genera el middleware
        context_schema=RuntimeContext,
    )
    pregunta = "¿Cuál es la compra más cara de Frank Harris?"
    for es_empleado in (False, True):
        print(f"\n--- is_employee={es_empleado}")
        mostrar_pasos(agent, pregunta, RuntimeContext(db=db, is_employee=es_empleado))


def imprimir_interrupcion(result: dict) -> None:
    """Imprime en rojo la descripción de la acción que espera aprobación.

    Args:
        result: Resultado de ``agent.invoke`` que contiene ``__interrupt__``.
    """
    descripcion = result["__interrupt__"][-1].value["action_requests"][-1]["description"]
    print(f"\033[1;3;31m{80 * '-'}\033[0m")
    print(f"\033[1;3;31m Interrupción: {descripcion}\033[0m")


def demo_hitl() -> None:
    """Lección 9: pausar antes de ``execute_sql`` y reanudar con una decisión humana."""
    titulo("Lección 9 · Human-in-the-loop (middleware)")
    db = abrir_bd()
    if db is None:
        return
    contexto = RuntimeContext(db=db)
    agent = crear_agente_sql(
        system_prompt=PROMPT_HITL,
        checkpointer=InMemorySaver(),   # imprescindible para poder reanudar
        middleware=[
            HumanInTheLoopMiddleware(
                interrupt_on={"execute_sql": {"allowed_decisions": ["approve", "reject"]}},
                description_prefix="La ejecución de la herramienta requiere aprobación",
            ),
        ],
    )
    pregunta = "¿Cuáles son los nombres de todos los empleados?"

    print("\n--- Caso 1: el humano RECHAZA la llamada")
    config = {"configurable": {"thread_id": "1"}}
    result = agent.invoke({"messages": [{"role": "user", "content": pregunta}]},
                          config=config, context=contexto)
    if "__interrupt__" in result:
        imprimir_interrupcion(result)
        result = agent.invoke(
            Command(resume={"decisions": [{"type": "reject", "message": "La base de datos está fuera de línea."}]}),
            config=config,   # mismo thread_id para reanudar la conversación pausada
            context=contexto,
        )
    print(result["messages"][-1].content)

    print("\n--- Caso 2: el humano APRUEBA todas las llamadas")
    config = {"configurable": {"thread_id": "2"}}
    result = agent.invoke({"messages": [{"role": "user", "content": pregunta}]},
                          config=config, context=contexto)
    while "__interrupt__" in result:     # puede haber varias interrupciones seguidas
        imprimir_interrupcion(result)
        result = agent.invoke(
            Command(resume={"decisions": [{"type": "approve"}]}),
            config=config,
            context=contexto,   # al reanudar se vuelve a pasar el contexto
        )
    for msg in result["messages"]:
        msg.pretty_print()


# =============================================================================
# 4. PUNTO DE ENTRADA
# =============================================================================
DEMOS: Dict[str, Callable[..., None]] = {
    "sql": demo_sql,
    "mensajes": demo_mensajes,
    "streaming": demo_streaming,
    "herramientas": demo_herramientas,
    "mcp": demo_mcp,
    "memoria": demo_memoria,
    "estructurada": demo_estructurada,
    "dinamico": demo_dinamico,
    "hitl": demo_hitl,
}


def listar_demos() -> None:
    """Muestra las demos disponibles."""
    print("Demos disponibles (sin argumentos se ejecutan todas):")
    for nombre, funcion in DEMOS.items():
        print(f"  {nombre:<13} {(funcion.__doc__ or '').strip().splitlines()[0]}")
    print("  mcp-local     Lección 5 con el servidor MCP propio (sin uvx)")


def main(argv: Optional[List[str]] = None) -> int:
    """Interpreta los argumentos y ejecuta las demos pedidas.

    Args:
        argv: Argumentos (por defecto, ``sys.argv[1:]``).

    Returns:
        Código de salida: 0 si todas las demos terminan bien, 1 si alguna falla.
    """
    parser = argparse.ArgumentParser(description="Ejemplo final · Quickstart LangChain Essentials")
    parser.add_argument("demos", nargs="*", help="Demos a ejecutar (o 'lista'); vacío = todas")
    parser.add_argument("--pregunta", help="Pregunta propia para la demo 'sql'")
    parser.add_argument("--servidor-mcp", action="store_true", help="(interno) arranca el servidor MCP propio")
    args = parser.parse_args(argv)

    if args.servidor_mcp:
        servidor_mcp()
        return 0
    if args.demos == ["lista"]:
        listar_demos()
        return 0

    pedidas = args.demos or list(DEMOS)
    desconocidas = [d for d in pedidas if d not in DEMOS and d != "mcp-local"]
    if desconocidas:
        print(f"Demo desconocida: {desconocidas}. Usa 'lista' para ver las disponibles.")
        return 2

    fallos = 0
    for nombre in pedidas:
        try:
            if nombre == "sql":
                demo_sql(args.pregunta)
            elif nombre == "mcp-local":
                demo_mcp(local=True)
            else:
                DEMOS[nombre]()
        except Exception as e:  # una demo que falla no impide ejecutar las demás
            fallos += 1
            print(f"❌ La demo «{nombre}» ha fallado: {type(e).__name__}: {e}")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
```

### Cómo ejecutarlo

Desde la raíz del curso (o desde cualquier carpeta, cambiando la ruta) y con el entorno activado:

```bash
python 01-Modulo-1-LangChain-Essentials/01-Modulo-1-Ejemplo-Final.py lista            # muestra las demos
python 01-Modulo-1-LangChain-Essentials/01-Modulo-1-Ejemplo-Final.py                  # todas las demos
python 01-Modulo-1-LangChain-Essentials/01-Modulo-1-Ejemplo-Final.py sql memoria      # solo esas
python 01-Modulo-1-LangChain-Essentials/01-Modulo-1-Ejemplo-Final.py sql --pregunta "¿Cuántos clientes hay?"
python 01-Modulo-1-LangChain-Essentials/01-Modulo-1-Ejemplo-Final.py mcp-local        # MCP con el servidor propio
```

| Demo | Lección | Qué necesita | Coste (estimación cualitativa, no medida) |
|---|---|---|---|
| `sql` | 1 | `OPENAI_API_KEY`, `Chinook.db` | Bajo: 2 preguntas (o la tuya) |
| `mensajes` | 2 | `OPENAI_API_KEY` | Bajo: 4 invocaciones |
| `streaming` | 3 | `OPENAI_API_KEY`, `Chinook.db` | Bajo |
| `herramientas` | 4 | `OPENAI_API_KEY` | Bajo: 3 preguntas |
| `mcp` | 5 | `OPENAI_API_KEY`, `uvx` (y red la primera vez, para descargar `mcp-server-time`) | Bajo; si no hay `uvx`, usa el servidor propio |
| `mcp-local` | 5 | `OPENAI_API_KEY` | Bajo; sin red de terceros |
| `memoria` | 6 | `OPENAI_API_KEY`, `Chinook.db` | Medio: 4 preguntas con consultas SQL |
| `estructurada` | 7 | `OPENAI_API_KEY` | Bajo: 2 invocaciones |
| `dinamico` | 8 | `OPENAI_API_KEY`, `Chinook.db` | Bajo-medio |
| `hitl` | 9 | `OPENAI_API_KEY`, `Chinook.db` | Bajo-medio; pausa y reanuda solo (aprobación simulada) |

🔍 **Qué verás:** cada demo imprime una cabecera `===== Lección N · … =====` y la conversación con `pretty_print`. En `streaming` aparecen líneas `[custom] …` con el progreso de la herramienta; en `hitl`, las interrupciones en rojo; en `mcp`, la lista de herramientas MCP cargadas.

⚠️ **Avisos**

- **Modelo:** el curso usa `gpt-5-nano`, `gpt-5-mini` o `gpt-5` según el laboratorio; el ejemplo usa uno solo (`gpt-5-mini`). Cámbialo en la constante `MODELO`.
- **DeepSeek:** `init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)` (requiere `langchain-deepseek` y `DEEPSEEK_API_KEY`) sirve para la mayoría de demos; la **salida estructurada** y las llamadas a herramientas pueden comportarse distinto.
- **Recursos que faltan:** sin `resources/Chinook.db`, las demos que la necesitan se **omiten** con un mensaje (no fallan).
- **Líneas «Processing request of type…»:** con el servidor MCP propio aparecen en la consola; son los registros (stderr) del servidor, no un error.
- **Una demo que falla** (clave ausente, red…) no impide ejecutar las demás: el programa termina con código 1 y lo indica.
- **Probado con un modelo simulado**, no con OpenAI real: la lógica de cada demo, el MCP real (`mcp-server-time` y el servidor propio) y los flujos de memoria, prompt dinámico e interrupciones. **No** se ha probado con claves reales ni en Windows.

---

## Fuentes

**Del curso**

- Transcripciones oficiales de los vídeos (conservadas en `_archivo/transcripciones-originales/01-Modulo-1-LangChain-Essentials.md`) y lecciones de la plataforma: <https://academy.langchain.com/courses/langchain-essentials-python>
- Repositorio del curso (README, `pyproject.toml`, `example.env`, `sql_db.py`, `studio/`): <https://github.com/langchain-ai/lca-langchainV1-essentials> (carpeta `python/`)

**Documentación oficial consultada para los apartados 📘**

- Mensajes: <https://docs.langchain.com/oss/python/langchain/messages>
- Modelos: <https://docs.langchain.com/oss/python/langchain/models>
- *Streaming*: <https://docs.langchain.com/oss/python/langchain/streaming>
- Herramientas: <https://docs.langchain.com/oss/python/langchain/tools>
- MCP: <https://docs.langchain.com/oss/python/langchain/mcp>
- Memoria a corto plazo: <https://docs.langchain.com/oss/python/langchain/short-term-memory>
- Salida estructurada: <https://docs.langchain.com/oss/python/langchain/structured-output>
- Middleware personalizado: <https://docs.langchain.com/oss/python/langchain/middleware/custom>
- *Human-in-the-loop*: <https://docs.langchain.com/oss/python/langchain/human-in-the-loop>
- Studio: <https://docs.langchain.com/oss/python/langchain/studio>
- Herramienta SQL (aviso de permisos): <https://docs.langchain.com/oss/python/integrations/tools/sql_database>
- Retirada de `langchain-community`: <https://github.com/langchain-ai/langchain-community/issues/674>

**Siguiente:** el curso «5- Quickstart - LangGraph Essentials - Python» ([carpeta](../../5-%20Quickstart%20-%20LangGraph%20Essentials%20-%20Python/), aún sin estandarizar) o, si quieres seguir con LangChain, el [curso 1 · Introduction to LangChain](../../1-%20Introduction%20to%20LangChain%20-%20Python/00-Bienvenida-y-preparacion.md).

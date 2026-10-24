# Módulo 2 · Agente avanzado — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** todos los *system prompts*, descripciones de *tools*, preguntas de ejemplo y mensajes de salida de este documento y de su ejemplo final están en **español de España**, y los prompts piden al modelo que responda en ese idioma. Los **nombres** de funciones, tools y campos del estado (`update_state`, `origin`…) se mantienen en inglés porque son identificadores técnicos. Excepciones inevitables: el PDF del manual (`acmecorp-employee-handbook.pdf`) y los géneros de `Chinook.db` (Jazz, Rock…) están en inglés, y los datos que devuelve Kiwi/Tavily dependen de cada servicio; el agente los traduce al responder.

> 📁 **Dónde ejecutar:** los fragmentos de las lecciones usan rutas como `resources/…` o `img/…`: ejecútalos desde la **carpeta raíz del curso**. Los ejemplos finales (`*-Ejemplo-Final.py`, `Ejemplo-Global-…py`) calculan esas rutas desde su propia ubicación y **funcionan lanzados desde cualquier carpeta**. Guía de preparación: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> **Curso:** *Introduction to LangChain - Python* (LangChain Academy) · **Módulo 2**
> **Qué es este documento:** reorganización *práctica* de `02-Modulo-2-Agente-Avanzado.md` (que se conserva intacto en `_archivo/transcripciones-originales/` con las transcripciones completas).
> **Fuentes:** transcripciones oficiales, notebooks de `langchain-ai/lca-lc-foundations` (`notebooks/module-2/`) y, donde se indica con 📘, la documentación oficial de LangChain.
> **Idioma del código:** comentarios, docstrings, *prompts* y mensajes al modelo están en español de España (en el curso original los *prompts* están en inglés; se han traducido para que todo se ejecute en español).
> **Requisito previo:** haber estudiado el [Módulo 1](../01-Modulo-1-Create-Agent/01-Modulo-1-Create-Agent-ESTUDIO.md).

---

## Cómo usar esta guía

Igual que en el Módulo 1: 🎓 teoría → 💻 código inmediato → 🔍 lectura del resultado → 📌 tabla de conceptos al terminar cada lección.

| Icono | Significado |
|---|---|
| 🎓 | Teoría basada en la transcripción del vídeo |
| 💻 | Código listo para copiar, comentado y con docstrings |
| 🔍 | Qué ha pasado / cómo leer el resultado |
| ⚠️ | Trampa frecuente o precaución |
| 📘 | **Ampliación oficial**: dato verificado en la documentación de LangChain que **no** aparece en el vídeo |
| 📌 | Tabla de conceptos de la lección |

### Índice

| # | Lección | Qué aprenderás |
|---|---|---|
| 1 | [Model Context Protocol (MCP)](#lección-1--model-context-protocol-mcp) | Servidor MCP propio, cliente, servidores de terceros |
| 2 | [Context and State](#lección-2--context-and-state) | `context_schema`, `ToolRuntime`, estado personalizado, `Command` |
| 3 | [Multi-Agent Systems](#lección-3--multi-agent-systems) | Supervisor y subagentes como tools |
| 4 | [Wedding Planner (proyecto)](#lección-4--wedding-planner-proyecto) | Sistema multiagente completo |
| – | [Bonus: RAG y SQL](#bonus--rag-y-consultas-sql) | Búsqueda semántica y agente SQL |
| – | [Resumen](#resumen-del-módulo-2) | Chuleta y trampas |
| – | [Ejemplo final integrador](#ejemplo-final-integrador-del-módulo-2) | Un programa con todo lo visto |

---

## 0 · Preparación específica del Módulo 2

🎓 **Qué hace falta además del Módulo 1.** Según la página de setup del curso y su `pyproject.toml`:

| Necesidad | Para qué |
|---|---|
| `langchain-mcp-adapters`, `mcp` | Cliente y servidor MCP (Lección 1) |
| **`uv`** | Lanza el servidor MCP de hora con `uv run python -m mcp_server_time` |
| `mcp_server_time` | Servidor MCP de terceros (hora) |
| `langchain-community` | `SQLDatabase` (proyecto y bonus SQL) |
| `pypdf`, `langchain-text-splitters`, `langchain-openai` | Bonus RAG (PDF, troceado, embeddings) |
| Archivos del repositorio del curso | `resources/Chinook.db` (base de datos musical) y `resources/acmecorp-employee-handbook.pdf` (bonus RAG) |

📁 **`Chinook.db` y `acmecorp-employee-handbook.pdf` forman parte del repositorio oficial del curso** y deben estar en `resources/` (raíz del curso). Si falta alguno, cópialo desde `langchain-ai/lca-lc-foundations`; sin ellos se omiten el proyecto de música y el bonus RAG.

⚠️ **async/await en scripts.** Los notebooks permiten `await` suelto. En un archivo `.py` todo `await` debe ir dentro de una función `async def` que se lance con `asyncio.run(...)`. Todos los ejemplos de esta guía están escritos así para que funcionen como script; en un notebook basta con quitar el `main()` y usar `await` directamente.

---

## Mapa mental del módulo

```
                         ┌──────────────── COORDINADOR (agente principal) ────────────────┐
  Usuario ──mensaje────► │  state_schema: origin, destination, guest_count, genre   (L.2) │
  context=ContextoX ───► │  context_schema: datos de solo lectura por ejecución     (L.2) │
                         │                                                                │
                         │  tools:  update_state ──► Command(update=…)                    │
                         │          search_flights ─► SUBAGENTE vuelos  ◄── MCP Kiwi (L.1)│
                         │          search_venues ──► SUBAGENTE recintos ◄── web_search   │
                         │          suggest_playlist► SUBAGENTE música  ◄── SQL           │
                         └────────────────────────────────────────────────────────────────┘
                                                (L.3: subagentes = tools)
```

---

## Lección 1 · Model Context Protocol (MCP)

**Objetivo:** entender qué es MCP, construir un servidor propio, conectarlo a un agente y reutilizar servidores de terceros.

### 1.1 Qué es MCP y por qué importa

🎓 **Teoría.** **MCP** (*Model Context Protocol*) lo define Anthropic, su creador, como *un protocolo abierto que estandariza cómo tus aplicaciones LLM se conectan y trabajan con tus herramientas y fuentes de datos*.

La analogía del instructor es **USB**: sin un estándar así habría que buscar adaptadores y software a medida para cada conexión. Antes de MCP, dar herramientas y contexto a distintos proveedores de modelos era una «red interminable» de llamadas a API y bases de datos por cada aplicación.

Arquitectura: el **MCP host** (la aplicación de IA o el agente) aloja un **MCP client**, que habla con un **MCP server**. Un servidor puede exponer:

| Pieza | Qué es |
|---|---|
| **Tools** | Acciones que el agente puede ejecutar |
| **Resources** | Datos de **solo lectura** |
| **Prompts** | Plantillas de *prompt* reutilizables |

```
 ┌──────────── MCP HOST (tu agente / app de IA) ────────────┐        ┌──────── MCP SERVER ────────┐
 │                                                          │        │  @mcp.tool()      → tools   │
 │   Agente LangChain ◄──► MCP CLIENT ◄─── transport ───────┼───────►│  @mcp.resource()  → datos   │
 │                       (MultiServerMCPClient)             │ stdio  │  @mcp.prompt()    → prompts │
 └──────────────────────────────────────────────────────────┘ / HTTP └────────────────────────────┘
```

**¿Y si ya tengo LangChain?** No necesitamos MCP para cambiar de modelo, pero MCP sigue aportando: (1) un servidor se **comparte fácilmente** entre proyectos y desarrolladores; (2) hay una **gran comunidad open source** de servidores listos para enchufar; (3) otras aplicaciones (chatbots, IDEs) también entienden MCP.

### 1.2 Construir un servidor MCP propio

🎓 **Teoría.** Con la librería `mcp` (clase `FastMCP`) se definen **tools, resources y prompts con decoradores**, de forma parecida a como se definen las tools de un agente. El servidor se ejecuta con un transporte; aquí `stdio`.

💻 **Código** — `resources/2.1_mcp_server.py`

```python
"""Servidor MCP de ejemplo del curso: expone una tool, un resource y un prompt.

Se lanza como subproceso desde el cliente (transporte "stdio"), por lo que no se
ejecuta a mano. Expone:
    * tool     ``search_web``   -> búsqueda en la web con Tavily.
    * resource ``github_file``  -> README del repositorio langchain-mcp-adapters.
    * prompt   ``prompt``       -> instrucciones de sistema para el agente.
"""
from typing import Any, Dict

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from requests import get
from tavily import TavilyClient

load_dotenv()  # carga TAVILY_API_KEY del .env

# Crea el servidor MCP; "mcp_server" es el nombre con el que se identifica.
mcp = FastMCP("mcp_server")

tavily_client = TavilyClient()


# --- TOOL: una acción que el agente puede ejecutar ---------------------------
@mcp.tool()
def search_web(query: str) -> Dict[str, Any]:
    """Busca información en la web."""
    results = tavily_client.search(query)
    return results


# --- RESOURCE: datos de solo lectura, identificados por una URI --------------
@mcp.resource("github://langchain-ai/langchain-mcp-adapters/main/README.md")
def github_file():
    """
    Recurso para acceder al archivo langchain-ai/langchain-mcp-adapters/README.md

    """
    url = "https://raw.githubusercontent.com/langchain-ai/langchain-mcp-adapters/main/README.md"
    try:
        resp = get(url)
        return resp.text
    except Exception as e:
        # En lugar de fallar, devolvemos el error como texto.
        return f"Error: {str(e)}"


# --- PROMPT: plantilla de instrucciones reutilizable --------------------------
@mcp.prompt()
def prompt():
    """Analiza los datos de un archivo del repositorio langchain-ai con conclusiones detalladas"""
    return """
    Eres un asistente útil que responde preguntas de usuarios sobre LangChain, LangGraph y LangSmith.

    Puedes usar las siguientes herramientas/recursos para responder:
    - search_web: Busca información en la web
    - github_file: Accede a los archivos del repositorio langchain-ai

    Si el usuario hace una pregunta que no está relacionada con LangChain, LangGraph o LangSmith, debes decir "Lo siento, solo puedo responder preguntas sobre LangChain, LangGraph y LangSmith."

    Puedes hacer varias llamadas a herramientas y recursos para responder a la pregunta del usuario.

    También puedes hacer preguntas aclaratorias al usuario para entender mejor su pregunta.

    Responde siempre en español de España.
    """


if __name__ == "__main__":
    # Arranca el servidor escuchando por la entrada/salida estándar (stdio).
    mcp.run(transport="stdio")
```

🔍 **Qué ha pasado**

```
@mcp.tool()      →  el agente la verá como una tool más (nombre = nombre de la función)
@mcp.resource()  →  dato legible, direccionado por una URI
@mcp.prompt()    →  texto que el cliente puede pedir y usar como system prompt
```

### 1.3 Conectar el agente: `MultiServerMCPClient`

🎓 **Teoría.** En el agente se usa la librería **LangChain MCP adapters** para crear un **cliente MCP** apuntando al servidor. Los parámetros cambian según el servidor, pero el clave es **`transport`**: puede ser **`stdio`** (se lanza un subproceso local) o **`streamable_http`** (servidor accesible por URL). Después se toman del cliente las **tools**, los **resources** y el **prompt** y se le dan al agente.

💻 **Código** — `2.1_mcp.ipynb` (versión script)

```python
"""Lección 1.3 · Agente conectado a un servidor MCP propio (transporte stdio)."""
import asyncio
import sys
from pprint import pprint

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.messages import HumanMessage
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()

# --- Arreglo del curso para Windows (útil sobre todo en notebooks de Jupyter) ---
if sys.platform == "win32":
    # 1. ProactorEventLoop soporta subprocesos (necesario para lanzar servidores MCP).
    if not isinstance(asyncio.get_event_loop_policy(), asyncio.WindowsProactorEventLoopPolicy):
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    # 2. Evita el error fileno() al lanzar servidores MCP desde un kernel de Jupyter.
    if "ipykernel" in sys.modules:
        sys.stderr = sys.__stderr__


async def main() -> None:
    """Conecta con el servidor MCP local y le hace una pregunta al agente."""
    # Cada clave del diccionario es un servidor; aquí uno solo, lanzado por stdio.
    client = MultiServerMCPClient(
        {
            "local_server": {
                "transport": "stdio",                    # comunicación por entrada/salida estándar
                "command": "python",                     # comando que arranca el servidor
                "args": ["resources/2.1_mcp_server.py"], # argumentos del comando
            }
        }
    )

    # Las tres llamadas son ASÍNCRONAS (hay comunicación con el servidor): await.
    tools = await client.get_tools()                           # tools del servidor
    resources = await client.get_resources("local_server")     # resources (datos de solo lectura)
    prompt = await client.get_prompt("local_server", "prompt") # prompt (devuelve lista de mensajes)
    prompt = prompt[0].content                                 # nos quedamos con el texto

    # El prompt del servidor se usa como system prompt del agente.
    agent = create_agent(model="gpt-5-nano", tools=tools, system_prompt=prompt)

    config = {"configurable": {"thread_id": "1"}}

    # ainvoke es la versión asíncrona de invoke (necesaria con tools MCP).
    response = await agent.ainvoke(
        {"messages": [HumanMessage(content="Háblame de la librería langchain-mcp-adapters")]},
        config=config,
    )
    pprint(response)


if __name__ == "__main__":
    asyncio.run(main())
```

🔍 En el vídeo el agente obtiene las tools, los resources y el prompt del servidor y responde en consecuencia. Lo realmente útil: **ese mismo servidor puede conectarse a cualquier aplicación compatible con MCP**, no solo a tu agente.

⚠️ `get_tools()`, `get_resources()` y `get_prompt()` son asíncronos → `await`; y el agente se invoca con `ainvoke`.

📘 **Ampliación oficial.** La documentación actual de LangChain sobre MCP describe una vía nueva (módulo en beta, requiere `langchain[mcp]>=1.4.0`) basada en `MCPAdapter`, y trata `langchain-mcp-adapters` como la versión anterior con guía de migración. Este curso usa `langchain-mcp-adapters`, y así está escrito todo el código de esta guía. Según esa página, el transporte se deduce del destino: una URL `http/https` usa Streamable HTTP, y una ruta de script se lanza por stdio como subproceso.

### 1.4 Servidores MCP de terceros (hora)

🎓 **Teoría.** Para el instructor, el mayor beneficio de MCP es **conectar los servidores que han construido otros** («los mejores ingenieros son un poco vagos»). Hay cientos, la mayoría open source. En el sitio de cada servidor aparece su **configuración**, que se copia al notebook al configurar el cliente. Ejemplo: un servidor de **hora** → un agente con herramienta de hora «sin más».

💻 **Código**

```python
"""Lección 1.4 · Agente con un servidor MCP de terceros (hora), lanzado con uv."""
import asyncio
from pprint import pprint

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.messages import HumanMessage
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()


async def main() -> None:
    """Pregunta la hora usando el servidor MCP ``mcp_server_time``."""
    client = MultiServerMCPClient(
        {
            "time": {
                "transport": "stdio",
                "command": "uv",   # requiere tener uv instalado
                "args": [
                    "run", "python", "-m", "mcp_server_time",
                    "--local-timezone=America/New_York",   # zona horaria del servidor
                ],
            }
        }
    )

    tools = await client.get_tools()                      # el agente recibe la tool de hora
    agent = create_agent(model="gpt-5-nano", tools=tools)

    response = await agent.ainvoke({"messages": [HumanMessage(content="¿Qué hora es?")]})
    pprint(response)


if __name__ == "__main__":
    asyncio.run(main())
```

### 1.5 Servidor MCP online sin clave: Kiwi (vuelos)

🎓 **Teoría.** El **servidor MCP de viajes de Kiwi** tiene una herramienta que consulta **vuelos en tiempo real**, y **no requiere clave de API**. Se configura con el transporte **`streamable_http`** y su URL. Devuelve incluso **enlaces de reserva**. El agente puede tardar un buen rato en responder.

💻 **Código** — `2.1_travel_agent.ipynb` (coincide con tu script `02-Servidor_viajes_Kiwi.py`)

```python
"""Lección 1.5 · Agente de viajes con el servidor MCP de Kiwi (streamable HTTP)."""
import asyncio
from pprint import pprint

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.messages import HumanMessage
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.checkpoint.memory import InMemorySaver

load_dotenv()


async def main() -> None:
    """Busca un vuelo directo San Francisco → Tokio con memoria de conversación."""
    client = MultiServerMCPClient(
        {
            "travel_server": {
                "transport": "streamable_http",   # servidor accesible por URL
                "url": "https://mcp.kiwi.com",    # servidor público de Kiwi
            }
        }
    )
    tools = await client.get_tools()

    agent = create_agent(
        "gpt-5-nano",
        tools=tools,
        checkpointer=InMemorySaver(),                                  # memoria (Módulo 1)
        system_prompt="Eres un agente de viajes. Sin preguntas de seguimiento. Responde en español de España.",
    )

    config = {"configurable": {"thread_id": "1"}}
    response = await agent.ainvoke(
        {"messages": [HumanMessage(content="Búscame un vuelo directo de San Francisco a Tokio el 31 de marzo")]},
        config,
    )

    pprint(response)                          # depuración: toda la conversación
    print(response["messages"][-1].content)   # respuesta final (con enlaces de reserva)


if __name__ == "__main__":
    asyncio.run(main())
```

### 📌 Conceptos de la Lección 1

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **MCP** | Protocolo abierto (de Anthropic) que estandariza cómo las apps LLM se conectan a tools y datos | — |
| **Analogía USB** | Un estándar evita adaptadores y software a medida por cada conexión | — |
| **MCP host / client / server** | App de IA (host) aloja un cliente que habla con un servidor | `MultiServerMCPClient` |
| **Tools / Resources / Prompts** | Lo que un servidor puede exponer: acciones, datos de solo lectura, plantillas | `@mcp.tool()`, `@mcp.resource()`, `@mcp.prompt()` |
| **`FastMCP`** | Clase para crear un servidor MCP en Python | `FastMCP("mcp_server")` |
| **`transport`** | Mecanismo de comunicación: `stdio` o `streamable_http` | `"transport": "stdio"` |
| **`MultiServerMCPClient`** | Cliente que se conecta a uno o varios servidores | `MultiServerMCPClient({...})` |
| **`get_tools` / `get_resources` / `get_prompt`** | Obtienen del servidor tools, datos y prompt (asíncronos) | `await client.get_tools()` |
| **`ainvoke`** | Invocación asíncrona del agente | `await agent.ainvoke(...)` |
| **Servidores de terceros** | Reutilizar servidores open source (hora, Kiwi…) copiando su configuración | `mcp_server_time`, `https://mcp.kiwi.com` |
| **Kiwi MCP** | Vuelos en tiempo real, sin API key, con enlaces de reserva | `"transport": "streamable_http"` |
| **Windows + Jupyter** | Política `ProactorEventLoop` y `sys.stderr` para lanzar servidores | bloque `if sys.platform == "win32"` |

---

## Lección 2 · Context and State

**Objetivo:** dar al agente información extra en tiempo de ejecución (**contexto**, inmutable) y datos que pueda aprender y actualizar (**estado**, mutable).

### 2.1 Contexto en tiempo de ejecución: `context_schema`

🎓 **Teoría.** Además de prompts, memoria, búsquedas web y resources MCP, a veces hay información útil que el agente debería conocer *cuando se ejecuta*: que el usuario es un **empleado interno**, o que su **idioma preferido es el español**. Para ello se crea un **esquema de contexto** (*context schema*): una *data class* con valores (pueden tener valores por defecto) que se pasa al agente al **crearlo** (`context_schema=`) y se rellena al **invocarlo** (`context=`).

En el vídeo: `ColourContext` con los colores favorito (`blue`) y menos favorito (`yellow`).

💻 **Código** — `2.2_runtime_context.ipynb`

```python
"""Lección 2.1 · Definir un esquema de contexto y pasarlo al agente."""
from dataclasses import dataclass
from pprint import pprint

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.messages import HumanMessage

load_dotenv()


@dataclass
class ColourContext:
    """Contexto de solo lectura que acompaña a cada ejecución del agente.

    Attributes:
        favourite_colour: Color favorito del usuario (por defecto, "azul").
        least_favourite_colour: Color que menos le gusta (por defecto, "amarillo").
    """

    favourite_colour: str = "azul"
    least_favourite_colour: str = "amarillo"


# context_schema declara QUÉ forma tiene el contexto de este agente.
agent = create_agent(
    model="gpt-5-nano",
    context_schema=ColourContext,
)

# context= entrega los valores concretos de ESTA ejecución.
response = agent.invoke(
    {"messages": [HumanMessage(content="¿Cuál es mi color favorito?")]},
    context=ColourContext(),
)
pprint(response)
```

🔍 **Sorpresa del vídeo:** el agente **no sabe** cuál es el color favorito. El contexto **no se pasa directamente al modelo**.

### 2.2 Leer el contexto desde una tool: `ToolRuntime`

🎓 **Teoría.** El contexto llega a las **tools** dentro de un objeto **`ToolRuntime`**, que contiene la información a la que accede el modelo *más algo extra*. Tiene sentido: idealmente damos al modelo **solo la información necesaria** para no saturar su ventana de contexto; por eso hace falta **una llamada a una tool** para acceder a ese dato. El contexto se puede **cambiar en cada invocación**.

💻 **Código**

```python
"""Lección 2.2 · Tools que leen el contexto a través de ToolRuntime."""
from dataclasses import dataclass
from pprint import pprint

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.messages import HumanMessage
from langchain.tools import ToolRuntime, tool

load_dotenv()


@dataclass
class ColourContext:
    """Contexto con los colores del usuario (valores por defecto incluidos)."""

    favourite_colour: str = "azul"
    least_favourite_colour: str = "amarillo"


@tool
def get_favourite_colour(runtime: ToolRuntime[ColourContext]) -> str:
    """Obtiene el color favorito del usuario."""
    # runtime es inyectado por LangChain: el modelo no lo ve en el esquema de la tool.
    return runtime.context.favourite_colour


@tool
def get_least_favourite_colour(runtime: ToolRuntime[ColourContext]) -> str:
    """Obtiene el color menos favorito del usuario."""
    return runtime.context.least_favourite_colour


agent = create_agent(
    model="gpt-5-nano",
    tools=[get_favourite_colour, get_least_favourite_colour],
    context_schema=ColourContext,
)

pregunta = {"messages": [HumanMessage(content="¿Cuál es mi color favorito?")]}

# 1) Con el contexto por defecto -> "azul".
pprint(agent.invoke(pregunta, context=ColourContext()))

# 2) Sobrescribiendo el contexto al invocar -> "verde".
pprint(agent.invoke(pregunta, context=ColourContext(favourite_colour="verde")))
```

🔍 **Qué ha pasado**

```
invoke(context=ColourContext(...)) ─► [Runtime] ─► ToolRuntime ─► tool: runtime.context.favourite_colour
                                         ╳ (no llega al modelo directamente)
```

⚠️ El contexto es **inmutable**: el agente **no puede actualizarlo**. Para datos que el agente aprenda durante la conversación hay que usar el **estado**.

📘 **Ampliación oficial.** El `ToolRuntime` también expone `runtime.store` (memoria a **largo plazo** que persiste entre conversaciones, con `store.get` / `store.put`), además de `stream writer`, `config` y `tool_call_id`. Los nombres `config` y `runtime` están reservados como argumentos de tools.

### 2.3 Estado personalizado: `state_schema` y `AgentState`

🎓 **Teoría.** El **estado** ya lo conoces del Módulo 1: registra los mensajes históricos con ayuda del checkpointer. Si queremos que registre *otras cosas*, se añaden **campos a un estado personalizado**, que extiende `AgentState`. **A diferencia del contexto, aquí no se pueden poner valores por defecto.**

💻 **Código** — `2.2_state.ipynb`

```python
"""Lección 2.3 · Estado personalizado que además de mensajes guarda un color."""
from langchain.agents import AgentState


class CustomState(AgentState):
    """Estado del agente: hereda ``messages`` y añade campos propios.

    Attributes:
        favourite_colour: Color favorito aprendido durante la conversación.
            (En el estado NO se admiten valores por defecto.)
    """

    favourite_colour: str
```

### 2.4 Escribir en el estado: tool con `Command(update=...)`

🎓 **Teoría.** Igual que con el contexto, el agente accede al estado a través del `ToolRuntime`. Para **actualizarlo**, una tool devuelve un objeto **`Command`** con `update={...}`. Dentro del `update` se incluye también un **`ToolMessage`** que enlaza con la llamada mediante `tool_call_id=runtime.tool_call_id`. Hay que declarar el `state_schema` y un checkpointer al crear el agente.

💻 **Código**

```python
"""Lección 2.4 · El agente actualiza su propio estado con una tool."""
from pprint import pprint

from dotenv import load_dotenv
from langchain.agents import AgentState, create_agent
from langchain.messages import HumanMessage, ToolMessage
from langchain.tools import ToolRuntime, tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

load_dotenv()


class CustomState(AgentState):
    """Estado con un campo extra: el color favorito."""

    favourite_colour: str


@tool
def update_favourite_colour(favourite_colour: str, runtime: ToolRuntime) -> Command:
    """Actualiza el color favorito del usuario en el estado cuando lo revele."""
    # Command(update=...) modifica campos del estado. Además hay que devolver un
    # ToolMessage ligado a la llamada, para que el modelo vea que terminó bien.
    return Command(
        update={
            "favourite_colour": favourite_colour,
            "messages": [
                ToolMessage(
                    "Color favorito actualizado correctamente",
                    tool_call_id=runtime.tool_call_id,  # id de ESTA llamada a la tool
                )
            ],
        }
    )


agent = create_agent(
    "gpt-5-nano",
    tools=[update_favourite_colour],
    checkpointer=InMemorySaver(),   # el estado se guarda por thread_id
    state_schema=CustomState,       # declara los campos extra del estado
)

response = agent.invoke(
    {"messages": [HumanMessage(content="Mi color favorito es el verde")]},
    {"configurable": {"thread_id": "1"}},
)
pprint(response)   # ahora incluye "favourite_colour": "verde" además de "messages"
```

🔍 **Qué ha pasado:** el resultado ya **no contiene solo una lista de mensajes**: aparece `favourite_colour` con el valor aprendido.

📘 **Ampliación oficial.** Al actualizar el estado con `Command`, el `ToolMessage` con `tool_call_id=runtime.tool_call_id` es **obligatorio** (si falta, `ToolNode` lanza un `ValueError`). Si varias tools pueden actualizar el mismo campo en paralelo, la documentación recomienda definir un *reducer*.

### 2.5 Pasar valores al estado al invocar

🎓 **Teoría.** También se pueden pasar valores del estado **al invocar** al agente, «no muy distinto de cómo actualicé el contexto».

💻 **Código**

```python
# Reutiliza `agent` y `HumanMessage` de los ejemplos anteriores.
response = agent.invoke(
    {
        "messages": [HumanMessage(content="Hola, ¿cómo estás?")],
        "favourite_colour": "verde",   # valor inicial del campo del estado
    },
    {"configurable": {"thread_id": "10"}},  # otro hilo: estado independiente
)
pprint(response)
```

### 2.6 Leer el estado desde una tool

🎓 **Teoría.** Para que el agente **lea** el estado, el patrón es el mismo que con el contexto: una tool que accede al `ToolRuntime`. Aunque se pasan los mensajes del estado al modelo, **los campos personalizados no se pasan por defecto**, por si desbordan su ventana de contexto.

💻 **Código**

```python
"""Lección 2.6 · Leer y escribir el estado: el agente 'recuerda' el color."""
from pprint import pprint

from dotenv import load_dotenv
from langchain.agents import AgentState, create_agent
from langchain.messages import HumanMessage, ToolMessage
from langchain.tools import ToolRuntime, tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

load_dotenv()


class CustomState(AgentState):
    """Estado con el color favorito."""

    favourite_colour: str


@tool
def update_favourite_colour(favourite_colour: str, runtime: ToolRuntime) -> Command:
    """Actualiza el color favorito del usuario en el estado cuando lo revele."""
    return Command(update={
        "favourite_colour": favourite_colour,
        "messages": [ToolMessage("Color favorito actualizado correctamente",
                                 tool_call_id=runtime.tool_call_id)],
    })


@tool
def read_favourite_colour(runtime: ToolRuntime) -> str:
    """Lee el color favorito del usuario desde el estado."""
    try:
        return runtime.state["favourite_colour"]          # lectura del estado
    except KeyError:
        return "No se ha encontrado ningún color favorito en el estado"       # aún no se ha guardado


agent = create_agent(
    "gpt-5-nano",
    tools=[update_favourite_colour, read_favourite_colour],
    checkpointer=InMemorySaver(),
    state_schema=CustomState,
)

config = {"configurable": {"thread_id": "1"}}

# Turno 1: el usuario revela su color -> el agente lo guarda en el estado.
pprint(agent.invoke({"messages": [HumanMessage(content="Mi color favorito es el verde")]}, config))

# Turno 2: lo pregunta -> el agente lo lee del estado y responde "verde".
pprint(agent.invoke({"messages": [HumanMessage(content="¿Cuál es mi color favorito?")]}, config))
```

### 2.7 Contexto vs. estado

| | **Contexto** (`context_schema`) | **Estado** (`state_schema`) |
|---|---|---|
| Se define con | `@dataclass` | Clase que extiende `AgentState` |
| Valores por defecto | Sí | **No** |
| ¿Puede cambiarlo el agente? | **No** (inmutable) | **Sí** (tool con `Command(update=...)`) |
| Se entrega al invocar con | `context=...` | Clave en el diccionario de entrada |
| Se lee en una tool con | `runtime.context` | `runtime.state` |
| ¿Llega al modelo directamente? | No (hace falta una tool) | Los mensajes sí; los campos personalizados **no** |
| Necesita checkpointer | No | Sí, para conservarlo entre ejecuciones |
| Ejemplo típico | rol del usuario, idioma por defecto | dato que el agente aprende en la conversación |

### 📌 Conceptos de la Lección 2

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Contexto en tiempo de ejecución** | Información extra, de solo lectura, para una ejecución | `context_schema=` + `context=` |
| **Context schema** | Data class que define la forma del contexto (con valores por defecto) | `@dataclass class ColourContext` |
| **`ToolRuntime`** | Objeto inyectado en las tools con contexto, estado y más | `runtime: ToolRuntime` |
| **`runtime.context`** | Lee el contexto desde una tool | `runtime.context.favourite_colour` |
| **Inmutabilidad del contexto** | El agente no puede modificarlo | — |
| **Estado personalizado** | Estado con campos propios además de `messages` | `class CustomState(AgentState)` |
| **`state_schema`** | Declara el estado personalizado al crear el agente | `create_agent(..., state_schema=CustomState)` |
| **Sin valores por defecto en el estado** | A diferencia del contexto | — |
| **`Command(update=...)`** | Devuelto por una tool para modificar el estado | `from langgraph.types import Command` |
| **`runtime.tool_call_id`** | Id de la llamada actual; se usa en el `ToolMessage` del `Command` | `ToolMessage(..., tool_call_id=runtime.tool_call_id)` |
| **`runtime.state`** | Lee el estado desde una tool | `runtime.state["favourite_colour"]` |
| **Estado no llega al modelo** | Los campos personalizados se leen con una tool | `read_favourite_colour` |
| **Estado en el `invoke`** | Se pueden pasar valores iniciales del estado | `{"messages": [...], "favourite_colour": "verde"}` |
| **`runtime.store`** 📘 | Memoria a largo plazo entre conversaciones | `runtime.store.get(...)` |

---

## Lección 3 · Multi-Agent Systems

**Objetivo:** repartir una tarea compleja entre agentes especializados coordinados por un supervisor.

### 3.1 Por qué varios agentes

🎓 **Teoría.** Cuanto más larga y grande es la tarea, **más puede resentirse el rendimiento** de un solo agente. Ejemplo: un informe de investigación de mercado exige proponer un esquema, investigar en la web, validar fuentes, redactar y editar. Delegarlo todo en un agente significaría **demasiadas tools entre las que elegir**, una **ventana de contexto desbordada** y peor calidad. Un **sistema multiagente** lo descompone en **agentes especializados** que trabajan juntos.

El patrón del vídeo es **supervisor / subagentes**: un agente **orquestador** delega en subagentes. En LangChain es tan fácil como **añadir agentes como tools** del agente principal.

```
                      ┌────────────────────┐
  usuario ──────────► │ AGENTE PRINCIPAL   │
                      │ (supervisor)       │
                      └───┬────────────┬───┘
            tool          │            │         tool
     call_subagent_1 ─────┘            └───── call_subagent_2
                ▼                                   ▼
        ┌──────────────┐                    ┌──────────────┐
        │ SUBAGENTE 1  │                    │ SUBAGENTE 2  │
        │ square_root  │                    │ square       │
        └──────────────┘                    └──────────────┘
```

### 3.2 Construir el sistema

🎓 **Teoría.** Dos subagentes básicos (raíz cuadrada y cuadrado, cada uno con su tool). Después, **dos tools para el supervisor**, cada una llama a un subagente y devuelve su **último mensaje**. Los subagentes llaman a sus propias tools.

💻 **Código** — `2.3_multi_agent.ipynb`

```python
"""Lección 3.2 · Sistema multiagente supervisor/subagentes."""
from pprint import pprint

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.messages import HumanMessage
from langchain.tools import tool

load_dotenv()


# --- Tools de los subagentes ---------------------------------------------------
@tool
def square_root(x: float) -> float:
    """Calcula la raíz cuadrada de un número"""
    return x ** 0.5


@tool
def square(x: float) -> float:
    """Calcula el cuadrado de a number"""
    return x ** 2


# --- Subagentes: agentes normales, cada uno con su tool -------------------------
subagent_1 = create_agent(model="gpt-5-nano", tools=[square_root])
subagent_2 = create_agent(model="gpt-5-nano", tools=[square])


# --- Tools del supervisor: cada una invoca a un subagente -----------------------
@tool
def call_subagent_1(x: float) -> float:
    """Llama al subagente 1 para calcular la raíz cuadrada de un número."""
    response = subagent_1.invoke(
        {"messages": [HumanMessage(content=f"Calcula la raíz cuadrada de {x}")]}
    )
    return response["messages"][-1].content   # solo devolvemos la respuesta final


@tool
def call_subagent_2(x: float) -> float:
    """Llama al subagente 2 para calcular el cuadrado de un número."""
    response = subagent_2.invoke(
        {"messages": [HumanMessage(content=f"Calcula el cuadrado de {x}")]}
    )
    return response["messages"][-1].content


# --- Agente principal (supervisor) -----------------------------------------------
main_agent = create_agent(
    model="gpt-5-nano",
    tools=[call_subagent_1, call_subagent_2],
    system_prompt=(
        "Eres un asistente útil que puede llamar a subagentes para calcular "
        "la raíz cuadrada o el cuadrado de un número. Responde en español de España."
    ),
)

response = main_agent.invoke(
    {"messages": [HumanMessage(content="¿Cuál es la raíz cuadrada de 456?")]}
)
pprint(response)
```

🔍 **Qué ha pasado**

```
main_agent ──tool_call──► call_subagent_1(456)
                              └─► subagent_1 ──tool_call──► square_root(456) ──► 21.35…
                          ◄── devuelve el último mensaje del subagente
main_agent redacta la respuesta final
```

⚠️ **Trazabilidad.** Si solo imprimes los mensajes del agente principal **no ves lo que ocurre dentro del subagente**: solo la salida final de la tool. La traza de **LangSmith** sí muestra al subagente haciendo su propia llamada a tool. (Traza del vídeo disponible en el notebook original.)

🎓 **Idea final del vídeo:** «la arquitectura multiagente suena aterradora, pero en realidad es simplemente llamar a tools de principio a fin». La **descripción (docstring)** de cada tool-subagente es lo que usa el supervisor para decidir a quién delegar.

📘 **Ampliación oficial (patrón *Subagents*).** La documentación indica que (1) el agente principal centraliza el enrutamiento; (2) los subagentes son *stateless by design* (empiezan de cero en cada invocación); (3) pueden ejecutarse en paralelo; (4) cuesta una llamada extra al modelo porque los resultados vuelven al agente principal; y (5) **no toda tarea compleja necesita multiagente**: «un solo agente con las tools y el prompt adecuados a menudo consigue resultados similares». Se justifica sobre todo para gestionar contexto, distribuir el desarrollo o paralelizar.

### 📌 Conceptos de la Lección 3

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Sistema multiagente** | Varios agentes especializados trabajando juntos | — |
| **Problema de un solo agente** | Demasiadas tools y ventana de contexto saturada | — |
| **Supervisor / subagentes** | Un orquestador delega en subagentes | `main_agent` + `subagent_1/2` |
| **Subagente = tool** | El supervisor llama al subagente como a una tool | `@tool def call_subagent_1(...)` |
| **Valor devuelto** | Se devuelve el último mensaje del subagente | `response["messages"][-1].content` |
| **Docstring de la tool-subagente** | Guía la decisión de delegación | `"""Call subagent 1 in order to…"""` |
| **Trazabilidad** | Los mensajes no muestran el interior del subagente; LangSmith sí | — |
| **Stateless** 📘 | Cada llamada a un subagente empieza de cero | — |

---

## Lección 4 · Wedding Planner (proyecto)

**Objetivo:** aplicar MCP, estado, herramientas y multiagente en un organizador de bodas de destino.

### 4.1 El enunciado

🎓 **Teoría.** Las bodas exigen mucha planificación (recinto, catering, transporte, música): el caso perfecto para la arquitectura multiagente. El instructor pide un *dream team* («los Chicago Bulls de los 90») compuesto, como mínimo, por:

1. Un **agente de viajes** que encuentre vuelos al destino ideal.
2. Un **agente de recintos** (*venue*) que busque en la web un lugar para la boda.
3. Un **agente DJ** que busque en una base de datos de música una playlist del género adecuado.
4. Un **coordinador principal** que ponga la visión en común.

Se recomienda **pausar el vídeo e intentarlo antes**.

### 4.2 Arquitectura de la solución

```
                         ┌────────────────────── COORDINADOR ──────────────────────┐
 "Londres → París,       │ 1) Averigua datos clave  ──► update_state (Command)      │
  100 invitados, jazz"   │ 2) Delega (los subagentes LEEN del estado compartido)    │
 ──────────────────────► │ 3) Compila resultados y responde                         │
                         └───────┬───────────────────┬────────────────────┬─────────┘
                                 ▼                   ▼                    ▼
                         search_flights       search_venues        suggest_playlist
                                 ▼                   ▼                    ▼
                        SUBAGENTE VUELOS     SUBAGENTE RECINTOS    SUBAGENTE MÚSICA
                         MCP Kiwi (L.1)      web_search Tavily      SQL (Chinook.db)
```

| Pieza | Herramienta | Origen |
|---|---|---|
| Subagente vuelos | Servidor MCP de Kiwi | Lección 1.5 |
| Subagente recintos | `web_search` (Tavily) | Módulo 1, Lección 2.5 |
| Subagente música | Consultas SQL a `Chinook.db` | Proyecto / Bonus SQL |
| Coordinador | `update_state` + 3 tools de delegación | Lecciones 2 y 3 |

> 📝 **Nota del notebook (actualizado tras el rodaje).** El lab se actualizó para ser más robusto y limitar el tiempo de ejecución: (1) **manejo de errores de MCP**, (2) **límite de búsquedas**. Cuando sea posible, **los errores de las tools deben devolverse al agente en vez de fallar**, para que ajuste su invocación y reintente.

### 4.3 Paso 1 · Herramientas

🎓 **Teoría.** Se preparan primero las herramientas de los subagentes: buscar vuelos, buscar en la web y consultar la base de datos de música.

💻 **1a · Vuelos: MCP de Kiwi con reintentos (interceptor)**

```python
"""Paso 1a · Cliente MCP de Kiwi con un interceptor que reintenta y no revienta."""
import asyncio

from langchain_mcp_adapters.client import MultiServerMCPClient
from mcp.shared.exceptions import McpError
from mcp.types import CallToolResult, TextContent

# Códigos de error MCP que merece la pena reintentar (-32603 = error interno).
RETRYABLE_MCP_CODES = {-32603}


class RetryMCPInterceptor:
    """Intercepta las llamadas a tools MCP: reintenta fallos transitorios y
    devuelve SIEMPRE un mensaje de error legible en lugar de lanzar excepción.

    - Errores ``McpError`` reintentables (p. ej. -32603): se reintenta con
      espera exponencial.
    - Errores ``McpError`` no reintentables (p. ej. -32602): se devuelve el
      mensaje de error de inmediato.
    - Cualquier otra excepción (red, fetch fallido…): se reintenta y, si se
      agotan los intentos, se devuelve el mensaje de error.

    Así el agente recibe el error como resultado de la tool y puede corregir su
    llamada o volver a intentarlo.
    """

    def __init__(self, max_retries: int = 3):
        """Args:
            max_retries: Número máximo de intentos por llamada.
        """
        self.max_retries = max_retries

    async def __call__(self, request, handler):
        """Ejecuta ``handler(request)`` con reintentos.

        Args:
            request: Petición de la tool MCP (tiene ``.name``).
            handler: Función asíncrona que realiza la llamada real.

        Returns:
            El resultado de la tool o un ``CallToolResult`` con el error en texto.
        """
        last_error = None
        for attempt in range(self.max_retries):
            try:
                return await handler(request)
            except McpError as exc:
                last_error = exc
                print(f"[MCP interceptor] {type(exc).__name__} on {request.name} "
                      f"(code {exc.error.code}, attempt {attempt+1}/{self.max_retries}): {exc}")
                if exc.error.code not in RETRYABLE_MCP_CODES:
                    # No tiene sentido reintentar: devolvemos el error al agente.
                    return CallToolResult(
                        content=[TextContent(type="text", text=f"La llamada a la herramienta falló (no reintentable): {exc}")],
                        isError=False,
                    )
            except Exception as exc:
                last_error = exc
                print(f"[MCP interceptor] {type(exc).__name__} on {request.name} "
                      f"(attempt {attempt+1}/{self.max_retries}): {exc}")

            if attempt < self.max_retries - 1:
                await asyncio.sleep(2 ** attempt)   # espera exponencial: 1 s, 2 s, 4 s…

        print(f"[MCP interceptor] all {self.max_retries} reintentos agotados para {request.name}")
        return CallToolResult(
            content=[TextContent(type="text",
                                 text=f"La llamada a la herramienta falló tras {self.max_retries} intentos: {last_error}")],
            isError=False,
        )


client = MultiServerMCPClient(
    {"travel_server": {"transport": "streamable_http", "url": "https://mcp.kiwi.com"}},
    tool_interceptors=[RetryMCPInterceptor()],   # se aplica a TODAS las tools del cliente
)

# En un script: tools = asyncio.run(client.get_tools())  ·  en notebook: await client.get_tools()
```

💻 **1b · Recintos: búsqueda web con límite de búsquedas**

```python
"""Paso 1b · web_search con contador de búsquedas y errores devueltos como texto."""
from typing import Any, Dict

from langchain.tools import tool
from tavily import TavilyClient

tavily_client = TavilyClient()


@tool
def web_search(query: str, search_number: int, max_search_number: int) -> Dict[str, Any]:
    """Busca información en la web. Debes llevar la cuenta de tus búsquedas indicando
    search_number (empezando en 1) y max_search_number en cada llamada.
    Las consultas deben usar solo texto plano: sin emojis ni símbolos especiales.
    """
    # Si el agente supera su límite, le indicamos que cierre con lo que tiene.
    if search_number > max_search_number:
        return {"message": "Límite de búsquedas alcanzado. Resume lo que has encontrado y da tu respuesta final."}
    try:
        return tavily_client.search(query)
    except Exception as e:
        # El error se devuelve al agente para que pueda reaccionar.
        return {"error": str(e)}
```

💻 **1c · Música: consultas SQL (base de datos Chinook)**

```python
"""Paso 1c · Tool que ejecuta SQL contra la base de datos Chinook (SQLite)."""
from langchain.tools import tool
from langchain_community.utilities import SQLDatabase

# Chinook.db viene en la carpeta resources/ del repositorio del curso.
db = SQLDatabase.from_uri("sqlite:///resources/Chinook.db")


@tool
def query_playlist_db(query: str) -> str:
    """Consulta la base de datos para obtener información de playlists."""
    try:
        return db.run(query)
    except Exception as e:
        # Un SQL incorrecto no rompe al agente: recibe el error y corrige la consulta.
        return f"Error al consultar la base de datos: {e}"
```

### 4.4 Paso 2 · Estado compartido

🎓 **Teoría.** Se crea un **estado** que el coordinador actualiza y del que los subagentes extraen la información. Se declara con los cuatro datos clave de la boda.

💻 **Código**

```python
"""Paso 2 · Estado del coordinador con los datos clave de la boda."""
from langchain.agents import AgentState


class WeddingState(AgentState):
    """Estado compartido que rellena el coordinador y leen sus tools.

    Attributes:
        origin: Ciudad de origen del viaje.
        destination: Ciudad de destino de la boda.
        guest_count: Número de invitados (texto).
        genre: Género musical de la playlist.
    """

    origin: str
    destination: str
    guest_count: str
    genre: str
```

### 4.5 Paso 3 · Los tres subagentes

🎓 **Teoría.** Los *prompts* son **más largos** que en ejemplos anteriores («la mayoría de system prompts reales son aún más largos»). Además de estructura y ejemplos, se va iterando: cuando el agente hace algo mal (p. ej. preguntas de seguimiento absurdas) se añaden **reglas extra** para evitarlo.

💻 **Código**

```python
"""Paso 3 · Subagentes especializados: viajes, recintos y playlist."""
from langchain.agents import create_agent

# `tools` son las tools de Kiwi obtenidas del cliente MCP (paso 1a).
travel_agent = create_agent(
    model="gpt-5-nano",
    tools=tools,
    system_prompt="""
    Eres un agente de viajes. Busca vuelos al destino de la boda indicado.
    No puedes hacer más preguntas de seguimiento: debes encontrar las mejores opciones de vuelo según estos criterios:
    - Precio (el más bajo, clase turista)
    - Duración (la más corta)
    - Fecha (la época del año que consideres mejor para una boda en ese lugar)
    Para simplificar, busca solo un billete, solo de ida.
    Puede que necesites hacer varias búsquedas para encontrar iterativamente las mejores opciones.
    No se te dará información adicional, solo el origen y el destino. Tu trabajo es pensar con espíritu crítico cuáles son las mejores opciones.
    Si la herramienta MCP falla, devuelve una salida mal formada o no te da resultados de vuelo utilizables, vuelve a intentarlo.
    Cuando hayas encontrado las mejores opciones, comunica al usuario tu lista corta de opciones.
    Responde en español de España.
    """,
)

venue_agent = create_agent(
    model="gpt-5-nano",
    tools=[web_search],
    system_prompt="""
    Eres un especialista en recintos. Busca recintos en el lugar deseado y con la capacidad deseada.
    No puedes hacer más preguntas de seguimiento: debes encontrar las mejores opciones de recinto según estos criterios:
    - Precio (el más bajo)
    - Capacidad (coincidencia exacta)
    - Reseñas (las más altas)
    Puede que necesites hacer varias búsquedas para encontrar iterativamente las mejores opciones.
    Tienes un límite sugerido de 12 búsquedas web. Cuenta cada llamada a web_search que hagas.
    Tras 12 búsquedas, deja de buscar y resume las mejores opciones que hayas
    encontrado hasta ese momento.
    Responde en español de España.
    """,
)

playlist_agent = create_agent(
    model="gpt-5-nano",
    tools=[query_playlist_db],
    system_prompt="""
    Eres un especialista en playlists. Consulta la base de datos SQL y crea la playlist perfecta para una boda según un género.
    Cuando tengas tu playlist, calcula la duración total y el coste de la lista; cada canción tiene un precio asociado.
    Si te encuentras con errores al consultar la base de datos, intenta corregirlos modificando la consulta.
    No vuelvas con las manos vacías: sigue consultando la base de datos hasta encontrar una lista de canciones.

    Es una base de datos SQLite. Antes de escribir consultas de datos, descubre primero el esquema.
    Los nombres de género de la base de datos están en inglés (Jazz, Rock, Latin…).
    Responde en español de España.
    """,
)
```

### 4.6 Paso 4 · Las tools del coordinador

🎓 **Teoría.** El coordinador necesita **llamar a cada subagente por separado** y **actualizar el estado** cuando ha reunido el contexto. Las tools de delegación **leen del estado** (`runtime.state[...]`).

💻 **Código**

```python
"""Paso 4 · Tools del coordinador: delegar en subagentes y actualizar el estado."""
from langchain.messages import HumanMessage, ToolMessage
from langchain.tools import ToolRuntime, tool
from langgraph.types import Command


@tool
async def search_flights(runtime: ToolRuntime) -> str:
    """El agente de viajes busca vuelos hasta el destino de la boda."""
    # Datos que el coordinador guardó antes con update_state.
    origin = runtime.state["origin"]
    destination = runtime.state["destination"]
    # Async porque las tools MCP son asíncronas -> ainvoke.
    response = await travel_agent.ainvoke(
        {"messages": [HumanMessage(content=f"Busca vuelos de {origin} a {destination}")]}
    )
    return response["messages"][-1].content


@tool
def search_venues(runtime: ToolRuntime) -> str:
    """El agente de recintos elige el mejor recinto para el lugar y la capacidad dados."""
    destination = runtime.state["destination"]
    capacity = runtime.state["guest_count"]
    query = f"Busca recintos para bodas en {destination} para {capacity} invitados"
    response = venue_agent.invoke({"messages": [HumanMessage(content=query)]})
    return response["messages"][-1].content


@tool
def suggest_playlist(runtime: ToolRuntime) -> str:
    """El agente de playlists crea la lista perfecta para el género indicado."""
    genre = runtime.state["genre"]
    query = f"Busca canciones de {genre} para la playlist de la boda"
    response = playlist_agent.invoke({"messages": [HumanMessage(content=query)]})
    return response["messages"][-1].content


@tool
def update_state(origin: str, destination: str, guest_count: str, genre: str,
                 runtime: ToolRuntime) -> Command:
    """Actualiza el estado cuando conozcas todos los valores: origin (origen), destination (destino),
    guest_count (nº de invitados) y genre (género musical).
    Esta herramienta debe llamarse sola, sin otras llamadas a herramientas: tiene que terminar y
    devolver el resultado para que la información esté disponible para las demás herramientas."""
    return Command(update={
        "origin": origin,
        "destination": destination,
        "guest_count": guest_count,
        "genre": genre,
        "messages": [ToolMessage("Estado actualizado correctamente", tool_call_id=runtime.tool_call_id)],
    })
```

### 4.7 Paso 5 · El coordinador y la prueba

💻 **Código**

```python
"""Paso 5 · Agente coordinador y ejecución de prueba."""
import asyncio

from langchain.agents import create_agent
from langchain.messages import HumanMessage

coordinator = create_agent(
    model="gpt-5-nano",
    tools=[search_flights, search_venues, suggest_playlist, update_state],
    state_schema=WeddingState,   # el estado compartido con los datos de la boda
    system_prompt="""
    Eres un coordinador de bodas.
    Primero reúne toda la información que necesites para actualizar el estado. Cuando la tengas, actualiza el estado.
    Una vez que haya terminado y haya devuelto el resultado, puedes delegar las tareas
    en tus especialistas de vuelos, recintos y playlists.
    Cuando hayas recibido sus respuestas, coordina la boda perfecta para mí.
    Responde siempre en español de España.
    """,
)


async def main() -> None:
    """Pide al coordinador organizar una boda en París desde Londres."""
    response = await coordinator.ainvoke(
        {"messages": [HumanMessage(content="Vivo en Londres y quiero una boda en París para 100 invitados, con música de jazz")]},
        # tags: etiqueta las trazas para encontrarlas en LangSmith.
        # recursion_limit: sube a 40 el nº de pasos que puede dar el agente.
        config={"tags": ["WP"], "recursion_limit": 40},
    )
    print(response["messages"][-1].content)


# asyncio.run(main())   # puede tardar varios minutos
```

🔍 **Cómo funciona (ideas del notebook)**

- Los subagentes leen del **estado compartido** del coordinador, que se rellena primero con `update_state`.
- `update_state` debe llamarse **sola** y completarse **antes** de delegar (lo dice su docstring).
- `recursion_limit` (aquí 40) limita los pasos del agente; con `tags` localizas las trazas.
- El agente tarda **minutos**: ten LangSmith listo. Traza pública: <https://smith.langchain.com/public/7b5fe668-d3e3-4af4-b513-a8cacc0c9e84/r>

### 📌 Conceptos de la Lección 4

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Coordinador** | Agente principal: rellena el estado, delega y compila | `coordinator` |
| **Estado compartido** | Datos clave que leen los subagentes vía las tools del coordinador | `WeddingState`, `runtime.state` |
| **`update_state`** | Tool que escribe el estado con `Command`; debe llamarse sola | `Command(update={...})` |
| **Tools de delegación** | Cada una invoca a un subagente | `search_flights`, `search_venues`, `suggest_playlist` |
| **Tool asíncrona** | Si el subagente usa tools MCP, la tool usa `ainvoke` | `async def` + `await …ainvoke` |
| **Interceptor MCP** | Reintenta errores transitorios y devuelve errores como texto | `tool_interceptors=[RetryMCPInterceptor()]` |
| **Devolver errores al agente** | Mejor que fallar: el agente puede reintentar | `return {"error": str(e)}` |
| **Límite de búsquedas** | Contador `search_number` para acotar el tiempo | `max_search_number` |
| **Prompts largos e iterativos** | Se añaden reglas según los fallos del agente | `system_prompt="""…"""` |
| **`recursion_limit`** | Máximo de pasos del agente | `config={"recursion_limit": 40}` |
| **`tags`** | Etiquetas para localizar trazas | `config={"tags": ["WP"]}` |
| **`SQLDatabase`** | Utilidad para consultar SQL desde LangChain | `SQLDatabase.from_uri("sqlite:///…")` |

---

## Bonus · RAG y consultas SQL

> Estos dos notebooks aparecen en «Module 2 Resources» pero **no tienen vídeo en el archivo de transcripciones**. Solo se documenta el código del repositorio; las explicaciones son descripciones de lo que hace cada paso.

### B.1 RAG: búsqueda semántica sobre un PDF (`bonus_rag.ipynb`)

```
PDF ─► cargar (PyPDFLoader) ─► trocear (RecursiveCharacterTextSplitter) ─► embeddings ─► almacén vectorial
                                                                                              │
 pregunta ─► similarity_search ─────────────────────────────────────────────────────────────┘ ─► fragmentos
                                          └─► envuelto en una @tool para que un agente lo use
```

💻 **Código**

```python
"""Bonus RAG · Indexar un PDF y exponerlo como tool de búsqueda."""
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.messages import HumanMessage
from langchain.tools import tool
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

# 1) Cargar el PDF: devuelve una lista de documentos (uno por página).
loader = PyPDFLoader("resources/acmecorp-employee-handbook.pdf")
data = loader.load()

# 2) Trocear en fragmentos de 1000 caracteres con 200 de solapamiento.
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000, chunk_overlap=200, add_start_index=True
)
all_splits = text_splitter.split_documents(data)
print(len(all_splits))

# 3) Modelo de embeddings (otros modelos: docs.langchain.com/oss/python/integrations/text_embedding).
embeddings = OpenAIEmbeddings(model="text-embedding-3-large")

# 4) Almacén vectorial en memoria + indexar los fragmentos.
vector_store = InMemoryVectorStore(embeddings)
ids = vector_store.add_documents(documents=all_splits)

# 5) Búsqueda por similitud semántica.
results = vector_store.similarity_search(
    "¿Cuántos días de vacaciones tiene un empleado en su primer año?"
)
print(results[0])


# 6) Convertir la búsqueda en una tool para un agente (agente RAG).
@tool
def search_handbook(query: str) -> str:
    """Busca información en el manual del empleado."""
    results = vector_store.similarity_search(query)
    return results[0].page_content   # devolvemos el fragmento más parecido


agent = create_agent(
    model="gpt-5-nano",
    tools=[search_handbook],
    system_prompt="Eres un agente útil que puede buscar información en el manual del empleado. Responde siempre en español de España (el manual está en inglés: traduce lo relevante).",
)

response = agent.invoke(
    {"messages": [HumanMessage(content="¿Cuántos días de vacaciones tiene un empleado en su primer año?")]}
)
print(response["messages"][-1].content)
```

### B.2 Agente SQL (`bonus_sql.ipynb`)

💻 **Código**

```python
"""Bonus SQL · Agente que responde preguntas consultando una base de datos."""
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.messages import HumanMessage
from langchain.tools import tool
from langchain_community.utilities import SQLDatabase

load_dotenv()

db = SQLDatabase.from_uri("sqlite:///resources/Chinook.db")


@tool
def sql_query(query: str) -> str:
    """Obtiene información de la base de datos mediante consultas SQL."""
    try:
        return db.run(query)
    except Exception as e:
        return f"Error: {e}"


# Prueba directa de la tool, antes de dársela al agente.
print(sql_query.invoke("SELECT * FROM Artist LIMIT 10"))

agent = create_agent(model="gpt-5-nano", tools=[sql_query])

question = HumanMessage(content="¿Quién es el artista más popular cuyo nombre empieza por 'S' en esta base de datos?")
response = agent.invoke({"messages": [question]})

# Ver qué consulta SQL decidió ejecutar el agente (mensaje AI con tool_calls).
print(response["messages"][-3].tool_calls[0]["args"]["query"])
```

### 📌 Conceptos del Bonus

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **RAG** | Recuperar fragmentos relevantes de documentos y dárselos al agente | `search_handbook` |
| **`PyPDFLoader`** | Carga un PDF como documentos | `PyPDFLoader(ruta).load()` |
| **Text splitter** | Trocea en fragmentos con solapamiento | `RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)` |
| **Embeddings** | Vectores que representan el significado del texto | `OpenAIEmbeddings(model="text-embedding-3-large")` |
| **Vector store** | Almacén para búsqueda por similitud | `InMemoryVectorStore` |
| **`similarity_search`** | Devuelve los fragmentos más parecidos a la consulta | `vector_store.similarity_search(q)` |
| **Agente SQL** | Tool que ejecuta SQL; los errores se devuelven como texto | `db.run(query)` |

---

## Resumen del Módulo 2

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Conectar servidores MCP | `MultiServerMCPClient({"nombre": {"transport": "stdio"\|"streamable_http", ...}})` |
| Obtener tools / resources / prompt MCP | `await client.get_tools()` · `get_resources(servidor)` · `get_prompt(servidor, nombre)` |
| Invocar con tools MCP | `await agent.ainvoke(...)` dentro de `async def` + `asyncio.run` |
| Crear un servidor MCP | `FastMCP("nombre")` + `@mcp.tool()` / `@mcp.resource(uri)` / `@mcp.prompt()` |
| Pasar contexto de solo lectura | `create_agent(context_schema=X)` + `agent.invoke(..., context=X(...))` |
| Leer contexto en una tool | `def t(runtime: ToolRuntime[X]): runtime.context.campo` |
| Añadir campos al estado | `class S(AgentState): campo: str` + `state_schema=S` |
| Escribir el estado desde una tool | `return Command(update={"campo": v, "messages": [ToolMessage(..., tool_call_id=runtime.tool_call_id)]})` |
| Leer el estado en una tool | `runtime.state["campo"]` |
| Crear un subagente | `create_agent(...)` y envolverlo en una `@tool` que devuelva `[-1].content` |
| Subir el límite de pasos | `config={"recursion_limit": 40}` |
| Etiquetar trazas | `config={"tags": ["WP"]}` |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| `await` fuera de función | En `.py` usa `async def main()` + `asyncio.run(main())` |
| El agente no «ve» el contexto | El contexto llega a las **tools**, no al modelo: crea una tool que lo lea |
| Error al actualizar el estado | Falta el `ToolMessage` con `tool_call_id=runtime.tool_call_id` |
| Valor por defecto en el estado | El estado **no** admite valores por defecto (el contexto sí) |
| El estado no se conserva | Falta checkpointer o cambia el `thread_id` |
| Subagente «caja negra» | Usa LangSmith para ver su interior |
| `update_state` no llega a los subagentes | Debe llamarse **sola** y completarse antes de delegar |
| Falla el servidor MCP de hora en Windows/Jupyter | Aplica el bloque `win32` de la Lección 1.3; necesitas `uv` |
| Faltan `Chinook.db` o el PDF | Colócalos en `resources/` (cópialos del repositorio del curso) |
| Ejecución interminable | Limita búsquedas y sube/ajusta `recursion_limit` |

### ✅ Lista de comprobación

- [ ] Vídeo «Module 2 Introduction» visto
- [ ] `uv` disponible (servidor MCP de hora)
- [ ] Ejemplos de las lecciones 1 a 3 ejecutados
- [ ] Proyecto Wedding Planner intentado por tu cuenta y comparado con la solución
- [ ] (Opcional) Bonus RAG y SQL
- [ ] Encuesta «Module 2 Feedback Survey»

---

## Ejemplo final integrador del Módulo 2

Un único programa, **Organizador de viaje de boda multiagente**, que reúne todo lo explicado en este documento. Está guardado también como archivo ejecutable: `02-Modulo-2-Ejemplo-Final.py` (misma carpeta). Incluye el **servidor MCP propio dentro del mismo archivo** (se activa con `--servidor-mcp`).

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| `ejecutar_servidor_mcp()` | 1.2 | `FastMCP` con `@mcp.tool`, `@mcp.resource`, `@mcp.prompt` |
| `demo_mcp_local()` | 1.3 | `MultiServerMCPClient` (stdio), `get_tools/get_resources/get_prompt`, `ainvoke` |
| Cliente Kiwi en `demo_coordinador()` | 1.5 | Servidor MCP de terceros con `streamable_http` |
| `PerfilUsuario` + `obtener_perfil_usuario` | 2.1 – 2.2 | `context_schema`, `context=`, `ToolRuntime`, `runtime.context` |
| `BodaState` + `update_state` + `leer_plan` | 2.3 – 2.6 | `state_schema`, `Command(update=…)`, `runtime.state` |
| `travel_agent`, `venue_agent`, `playlist_agent` | 3 y 4 | Subagentes |
| `search_flights`, `search_venues`, `suggest_playlist` | 3 y 4 | Subagentes como tools del coordinador |
| `crear_interceptor_reintentos()` | 4.3 | Errores MCP devueltos al agente + reintentos |
| `web_search` con `max_search_number` | 4.3 | Límite de búsquedas |
| `query_playlist_db` | 4.3 / B.2 | SQL con errores devueltos como texto |
| `recursion_limit` y `tags` | 4.7 | Control de pasos y trazas |
| `InMemorySaver` + `thread_id` | Módulo 1 | Memoria; el estado persiste en el seguimiento |
| `demo_rag()` | B.1 | RAG sobre un PDF |

### Código completo

```python
"""
EJEMPLO FINAL DEL MÓDULO 2 · Organizador de viaje de boda multiagente
======================================================================

Un único programa que reúne TODO lo explicado en el Módulo 2:

    Lección 1 · MCP: servidor MCP propio (FastMCP: tool + resource + prompt)
                lanzado por stdio desde este mismo archivo, y servidor MCP de
                terceros (Kiwi, streamable_http) con un interceptor de reintentos.
    Lección 2 · Contexto (context_schema + ToolRuntime) y estado personalizado
                (state_schema + Command(update=...) + runtime.state).
    Lección 3 · Sistema multiagente: subagentes envueltos como tools.
    Lección 4 · Proyecto Wedding Planner: coordinador + subagentes de vuelos
                (MCP), recintos (búsqueda web) y música (SQL), con límite de
                búsquedas y errores devueltos al agente.
    Bonus     · RAG (PDF -> trozos -> embeddings -> tool) y SQL.

Además reutiliza lo del Módulo 1: @tool, create_agent, checkpointer y thread_id.

Requisitos
----------
* .env con OPENAI_API_KEY y TAVILY_API_KEY (opcional: LANGSMITH_*).
* Paquetes: langchain, langchain-openai, langgraph, langchain-mcp-adapters, mcp,
  langchain-community, langchain-text-splitters, pypdf, tavily-python,
  python-dotenv.
* Opcionales (se omiten si no existen): resources/Chinook.db (música SQL) y
  resources/acmecorp-employee-handbook.pdf (bonus RAG).

Uso
---
    python 02-Modulo-2-Ejemplo-Final.py                  # demos completas
    python 02-Modulo-2-Ejemplo-Final.py --solo-local     # solo MCP local + contexto/estado
    python 02-Modulo-2-Ejemplo-Final.py --servidor-mcp   # (interno) arranca el servidor MCP
"""

import asyncio
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from pprint import pprint
from typing import Any, Dict, List

from dotenv import load_dotenv

load_dotenv()  # OPENAI_API_KEY, TAVILY_API_KEY, LANGSMITH_* ...

# En Windows la consola puede no admitir los emojis o símbolos que a veces
# devuelve el modelo: forzamos UTF-8 (y sustituimos lo imposible) para no fallar.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# =============================================================================
# 0. ARREGLO PARA WINDOWS (Lección 1.3)
# =============================================================================
# Los servidores MCP por stdio lanzan subprocesos; en Windows hace falta el
# ProactorEventLoop. (En notebooks de Jupyter además se redirige stderr.)
if sys.platform == "win32":
    if not isinstance(asyncio.get_event_loop_policy(), asyncio.WindowsProactorEventLoopPolicy):
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    if "ipykernel" in sys.modules:
        sys.stderr = sys.__stderr__

# Carpeta raíz del curso (contiene resources/). Los ejemplos viven en subcarpetas,
# así que se calcula desde la ubicación de ESTE archivo: funciona igual lo
# ejecutes desde donde lo ejecutes.
RAIZ_CURSO = Path(__file__).resolve().parent.parent
RUTA_CHINOOK = RAIZ_CURSO / "resources" / "Chinook.db"
RUTA_MANUAL_PDF = RAIZ_CURSO / "resources" / "acmecorp-employee-handbook.pdf"
MODELO = "gpt-5-nano"


# =============================================================================
# 1. SERVIDOR MCP PROPIO (Lección 1.2)
# =============================================================================
def ejecutar_servidor_mcp() -> None:
    """Arranca un servidor MCP con una tool, un resource y un prompt.

    Se invoca con ``python este_archivo.py --servidor-mcp``. El cliente MCP lo
    lanza como subproceso usando el transporte ``stdio`` (Lección 1.3).
    """
    from mcp.server.fastmcp import FastMCP

    mcp = FastMCP("boda_mcp")  # nombre del servidor

    @mcp.tool()
    def calcular_mesas(invitados: int, personas_por_mesa: int = 10) -> int:
        """Calcula cuántas mesas hacen falta para un número de invitados de boda."""
        return math.ceil(invitados / personas_por_mesa)

    @mcp.resource("boda://consejos")
    def consejos_boda() -> str:
        """Consejos de organización (resource: dato de SOLO lectura)."""
        return (
            "1) Reserva el recinto con 12 meses de antelación. "
            "2) Cierra vuelos de los invitados con 6 meses. "
            "3) Prueba la playlist con el DJ una semana antes."
        )

    @mcp.prompt()
    def prompt_organizador() -> str:
        """System prompt reutilizable para un organizador de bodas."""
        return (
            "Eres un asistente de bodas muy útil. Usa la herramienta calcular_mesas "
            "cuando te pregunten por mesas y el recurso consejos para dar recomendaciones. "
            "Responde siempre en español de España."
        )

    mcp.run(transport="stdio")  # escucha por entrada/salida estándar


# =============================================================================
# 2. CONTEXTO Y ESTADO (Lección 2)
# =============================================================================
@dataclass
class PerfilUsuario:
    """Contexto de SOLO LECTURA entregado en cada ``invoke(context=...)``.

    Attributes:
        nombre: Nombre del usuario.
        idioma: Idioma en el que debe responder el agente.
    """

    nombre: str = "Alex"
    idioma: str = "español de España"


def _definir_estado():
    """Crea la clase de estado (importación diferida para el modo servidor)."""
    from langchain.agents import AgentState

    class BodaState(AgentState):
        """Estado compartido: lo escribe el coordinador y lo leen sus tools.

        Nota: el estado NO admite valores por defecto (el contexto sí).
        """

        origin: str
        destination: str
        guest_count: str
        genre: str

    return BodaState


# =============================================================================
# 3. HERRAMIENTAS (Módulo 1 + Lección 4)
# =============================================================================
def crear_interceptor_reintentos(max_retries: int = 3):
    """Devuelve un interceptor MCP que reintenta fallos y no lanza excepciones.

    Los errores se devuelven al agente como texto (``CallToolResult``) para que
    pueda corregir su llamada o volver a intentarlo (Lección 4, nota del lab).

    Args:
        max_retries: Número máximo de intentos por llamada a una tool MCP.
    """
    from mcp.shared.exceptions import McpError
    from mcp.types import CallToolResult, TextContent

    reintentables = {-32603}  # error interno del servidor: merece reintento

    class RetryMCPInterceptor:
        """Reintenta con espera exponencial y devuelve errores como resultado."""

        async def __call__(self, request, handler):
            """Ejecuta ``handler(request)`` con reintentos.

            Args:
                request: Petición de la tool MCP (``request.name``).
                handler: Función asíncrona que hace la llamada real.
            """
            ultimo_error = None
            for intento in range(max_retries):
                try:
                    return await handler(request)
                except McpError as exc:
                    ultimo_error = exc
                    if exc.error.code not in reintentables:
                        return CallToolResult(
                            content=[TextContent(type="text", text=f"La llamada a la herramienta falló (no reintentable): {exc}")],
                            isError=False,
                        )
                except Exception as exc:  # red, timeouts, etc.
                    ultimo_error = exc
                if intento < max_retries - 1:
                    await asyncio.sleep(2 ** intento)  # 1 s, 2 s, 4 s...
            return CallToolResult(
                content=[TextContent(type="text",
                                     text=f"La llamada a la herramienta falló tras {max_retries} intentos: {ultimo_error}")],
                isError=False,
            )

    return RetryMCPInterceptor()


def crear_tools_base():
    """Crea las tools de búsqueda web y (si existe la BD) de consulta SQL.

    Returns:
        Tupla ``(web_search, query_playlist_db)``; la segunda es ``None`` si
        no se encuentra ``resources/Chinook.db``.
    """
    from langchain.tools import tool
    from tavily import TavilyClient

    tavily_client = TavilyClient()

    @tool
    def web_search(query: str, search_number: int, max_search_number: int) -> Dict[str, Any]:
        """Busca información en la web. Debes llevar la cuenta de tus búsquedas indicando
        search_number (empezando en 1) y max_search_number en cada llamada.
        Las consultas deben ser texto plano: sin emojis ni símbolos especiales.
        """
        if search_number > max_search_number:  # límite de búsquedas (Lección 4)
            return {"message": "Límite de búsquedas alcanzado. Resume lo que has encontrado y da tu respuesta final."}
        try:
            return tavily_client.search(query)
        except Exception as e:  # el error vuelve al agente en lugar de romper
            return {"error": str(e)}

    query_playlist_db = None
    if RUTA_CHINOOK.exists():
        from langchain_community.utilities import SQLDatabase

        db = SQLDatabase.from_uri(f"sqlite:///{RUTA_CHINOOK.as_posix()}")

        @tool
        def query_playlist_db(query: str) -> str:
            """Consulta la base de datos para obtener información de playlists."""
            try:
                return db.run(query)
            except Exception as e:  # un SQL erróneo no rompe al agente
                return f"Error al consultar la base de datos: {e}"

    return web_search, query_playlist_db


# =============================================================================
# 4. EQUIPO MULTIAGENTE (Lecciones 3 y 4)
# =============================================================================
def crear_equipo(tools_vuelos: List[Any]):
    """Construye el coordinador y sus subagentes.

    Subagentes (agentes normales, convertidos en tools del coordinador):
        * vuelos   -> tools MCP de Kiwi.
        * recintos -> ``web_search`` limitada.
        * música   -> consulta SQL (solo si existe Chinook.db).

    Args:
        tools_vuelos: Tools obtenidas del cliente MCP de Kiwi.

    Returns:
        El agente coordinador, con memoria (checkpointer) y estado personalizado.
    """
    from langchain.agents import create_agent
    from langchain.messages import HumanMessage, ToolMessage
    from langchain.tools import ToolRuntime, tool
    from langgraph.checkpoint.memory import InMemorySaver
    from langgraph.types import Command

    BodaState = _definir_estado()
    web_search, query_playlist_db = crear_tools_base()

    # --- Subagentes ---------------------------------------------------------
    travel_agent = create_agent(
        model=MODELO,
        tools=tools_vuelos,
        system_prompt=(
            "Eres un agente de viajes. Busca el mejor vuelo de ida en clase turista (precio más bajo, "
            "menor duración y mejor época para una boda). No hagas preguntas de seguimiento. "
            "Si la herramienta falla o devuelve algo inutilizable, inténtalo de nuevo. "
            "Responde en español de España con una lista corta de opciones."
        ),
    )
    venue_agent = create_agent(
        model=MODELO,
        tools=[web_search],
        system_prompt=(
            "Eres un especialista en recintos para bodas. Busca recintos para el lugar y la capacidad "
            "indicados (precio más bajo, capacidad lo más ajustada posible, mejores reseñas). "
            "No hagas preguntas de seguimiento. Tienes un límite sugerido de 6 búsquedas web: "
            "cuenta cada llamada y detente después. Responde en español de España."
        ),
    )
    playlist_agent = None
    if query_playlist_db is not None:
        playlist_agent = create_agent(
            model=MODELO,
            tools=[query_playlist_db],
            system_prompt=(
                "Eres un especialista en listas de reproducción. Consulta la base de datos SQLite para "
                "crear una playlist de boda del género indicado; primero descubre el esquema, corrige tú "
                "mismo los errores de las consultas e indica la duración total y el precio. "
                "Los nombres de género de la base de datos están en inglés (Jazz, Rock, Latin…). "
                "Responde en español de España."
            ),
        )

    # --- Tools del coordinador: subagentes como tools + estado + contexto -----
    @tool
    def obtener_perfil_usuario(runtime: ToolRuntime[PerfilUsuario]) -> str:
        """Obtiene el nombre y el idioma preferido del usuario (contexto de solo lectura)."""
        # El CONTEXTO no llega al modelo: se lee desde una tool (Lección 2.2).
        return f"nombre={runtime.context.nombre}; idioma_preferido={runtime.context.idioma}"

    @tool
    def update_state(origin: str, destination: str, guest_count: str, genre: str,
                     runtime: ToolRuntime) -> Command:
        """Actualiza el estado cuando conozcas todos los valores: origin (origen), destination
        (destino), guest_count (nº de invitados) y genre (género musical).
        Llámala sola, sin otras llamadas a herramientas, y espera a que termine."""
        return Command(update={  # el ESTADO sí puede cambiarlo el agente (Lección 2.4)
            "origin": origin,
            "destination": destination,
            "guest_count": guest_count,
            "genre": genre,
            "messages": [ToolMessage("Estado actualizado correctamente", tool_call_id=runtime.tool_call_id)],
        })

    @tool
    def leer_plan(runtime: ToolRuntime) -> str:
        """Lee los datos de la boda guardados en el estado (origen, destino, invitados, género)."""
        campos = ("origin", "destination", "guest_count", "genre")
        return "; ".join(f"{c}={runtime.state.get(c, 'desconocido')}" for c in campos)

    @tool
    async def search_flights(runtime: ToolRuntime) -> str:
        """El agente de viajes busca vuelos hasta el destino de la boda."""
        origen, destino = runtime.state["origin"], runtime.state["destination"]
        r = await travel_agent.ainvoke(  # async: las tools MCP son asíncronas
            {"messages": [HumanMessage(content=f"Busca vuelos de {origen} a {destino}")]}
        )
        return r["messages"][-1].content

    @tool
    def search_venues(runtime: ToolRuntime) -> str:
        """El agente de recintos elige el mejor recinto para el lugar y la capacidad dados."""
        consulta = (f"Busca recintos para bodas en {runtime.state['destination']} "
                    f"para {runtime.state['guest_count']} invitados")
        r = venue_agent.invoke({"messages": [HumanMessage(content=consulta)]})
        return r["messages"][-1].content

    tools_coordinador = [obtener_perfil_usuario, update_state, leer_plan, search_flights, search_venues]

    if playlist_agent is not None:
        @tool
        def suggest_playlist(runtime: ToolRuntime) -> str:
            """El agente de playlists crea la lista perfecta para el género indicado."""
            consulta = f"Busca canciones de {runtime.state['genre']} para la playlist de la boda"
            r = playlist_agent.invoke({"messages": [HumanMessage(content=consulta)]})
            return r["messages"][-1].content

        tools_coordinador.append(suggest_playlist)

    return create_agent(
        model=MODELO,
        tools=tools_coordinador,
        state_schema=BodaState,            # estado personalizado (Lección 2)
        context_schema=PerfilUsuario,      # contexto de solo lectura (Lección 2)
        checkpointer=InMemorySaver(),      # memoria por thread_id (Módulo 1)
        system_prompt="""
        Eres un coordinador de bodas.
        Primero llama a obtener_perfil_usuario y responde en el idioma preferido del usuario
        (por defecto, español de España).
        Reúne toda la información necesaria y actualiza el estado (update_state, ella sola).
        Cuando termine, delega en tus especialistas (vuelos, recintos y playlist si está disponible).
        Después coordina la boda perfecta. Para preguntas de seguimiento usa leer_plan.
        """,
    )


# =============================================================================
# 5. DEMOSTRACIONES
# =============================================================================
async def demo_mcp_local() -> None:
    """Lección 1: conecta con el servidor MCP propio y pregunta por las mesas."""
    from langchain.agents import create_agent
    from langchain.messages import HumanMessage
    from langchain_mcp_adapters.client import MultiServerMCPClient

    print("\n===== 1) MCP propio (stdio) =====")
    client = MultiServerMCPClient({
        "boda_local": {
            "transport": "stdio",
            "command": sys.executable,                          # el mismo Python
            "args": [str(Path(__file__).resolve()), "--servidor-mcp"],
        }
    })
    tools = await client.get_tools()                                  # tools
    recursos = await client.get_resources("boda_local")               # resources
    prompt = (await client.get_prompt("boda_local", "prompt_organizador"))[0].content  # prompt

    print("Tools:", [t.name for t in tools])
    print("Resources:", [r.as_string() for r in recursos])

    agent = create_agent(model=MODELO, tools=tools, system_prompt=prompt)
    r = await agent.ainvoke({"messages": [HumanMessage(content="¿Cuántas mesas necesito para 87 invitados, con 8 personas por mesa?")]})
    print(r["messages"][-1].content)


async def demo_coordinador() -> None:
    """Lecciones 2-4: coordinador con contexto, estado y subagentes."""
    from langchain.messages import HumanMessage
    from langchain_mcp_adapters.client import MultiServerMCPClient

    print("\n===== 2) Coordinador multiagente (Kiwi + web + SQL) =====")
    client = MultiServerMCPClient(
        {"travel_server": {"transport": "streamable_http", "url": "https://mcp.kiwi.com"}},
        tool_interceptors=[crear_interceptor_reintentos()],  # reintentos para Kiwi
    )
    coordinador = crear_equipo(await client.get_tools())

    config = {"configurable": {"thread_id": "boda-1"}, "tags": ["WP"], "recursion_limit": 40}
    contexto = PerfilUsuario(nombre="Alex", idioma="español de España")

    r = await coordinador.ainvoke(
        {"messages": [HumanMessage(content="Vivo en Londres y quiero una boda en París para 100 invitados, con música de jazz")]},
        config=config,
        context=contexto,
    )
    print(r["messages"][-1].content)

    # Seguimiento en el mismo hilo: el estado persiste gracias al checkpointer.
    r = await coordinador.ainvoke(
        {"messages": [HumanMessage(content="Recuérdame qué datos has guardado para esta boda")]},
        config=config,
        context=contexto,
    )
    print(r["messages"][-1].content)


def demo_rag() -> None:
    """Bonus: RAG sobre un PDF (se omite si no existe el archivo)."""
    if not RUTA_MANUAL_PDF.exists():
        print(f"\n(Demo RAG omitida: no existe {RUTA_MANUAL_PDF})")
        return

    from langchain.agents import create_agent
    from langchain.messages import HumanMessage
    from langchain.tools import tool
    from langchain_community.document_loaders import PyPDFLoader
    from langchain_core.vectorstores import InMemoryVectorStore
    from langchain_openai import OpenAIEmbeddings
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    print("\n===== 3) Bonus RAG =====")
    paginas = PyPDFLoader(str(RUTA_MANUAL_PDF)).load()                       # cargar
    trozos = RecursiveCharacterTextSplitter(                                  # trocear
        chunk_size=1000, chunk_overlap=200, add_start_index=True
    ).split_documents(paginas)
    almacen = InMemoryVectorStore(OpenAIEmbeddings(model="text-embedding-3-large"))
    almacen.add_documents(documents=trozos)                                   # indexar

    @tool
    def search_handbook(query: str) -> str:
        """Busca información en el manual del empleado."""
        return almacen.similarity_search(query)[0].page_content

    agent = create_agent(
        model=MODELO,
        tools=[search_handbook],
        system_prompt="Eres un agente útil que puede buscar información en el manual del empleado. Responde siempre en español de España (el manual está en inglés: traduce lo relevante).",
    )
    r = agent.invoke({"messages": [HumanMessage(content="¿Cuántos días de vacaciones tiene un empleado en su primer año?")]})
    pprint(r["messages"][-1].content)


async def main() -> None:
    """Punto de entrada: ejecuta las demos según los argumentos."""
    await demo_mcp_local()
    if "--solo-local" in sys.argv:
        return
    await demo_coordinador()
    demo_rag()


if __name__ == "__main__":
    if "--servidor-mcp" in sys.argv:
        ejecutar_servidor_mcp()      # modo servidor: lo lanza el cliente por stdio
    else:
        asyncio.run(main())
```

### Cómo ejecutarlo

```bash
python 02-Modulo-2-Agente-Avanzado/02-Modulo-2-Ejemplo-Final.py --solo-local   # solo MCP local (rápido y barato)
python 02-Modulo-2-Agente-Avanzado/02-Modulo-2-Ejemplo-Final.py                # todo: MCP + coordinador + RAG
```

🔍 **Qué verás:** (1) las tools/resources/prompt de tu servidor MCP y la respuesta sobre las mesas; (2) el coordinador pide el perfil (contexto), guarda los datos en el estado, delega en vuelos/recintos/música y responde en el idioma del contexto; un seguimiento recupera el estado del mismo hilo; (3) opcionalmente, RAG sobre el PDF.

⚠️ El coordinador puede tardar **varios minutos** y hace llamadas reales a OpenAI, Tavily y Kiwi. Las partes que dependen de `resources/Chinook.db` y del PDF se omiten solas si esos archivos no existen.

---

## Fuentes

**Del curso**
- Transcripciones oficiales y notebooks de `langchain-ai/lca-lc-foundations` (`notebooks/module-2/`), recogidos en `_archivo/transcripciones-originales/02-Modulo-2-Agente-Avanzado.md`.

**Documentación oficial consultada para los apartados 📘**
- MCP: <https://docs.langchain.com/oss/python/langchain/mcp>
- Runtime y contexto: <https://docs.langchain.com/oss/python/langchain/runtime>
- Herramientas (`ToolRuntime`, `Command`, errores): <https://docs.langchain.com/oss/python/langchain/tools>
- Multiagente (patrón Subagents): <https://docs.langchain.com/oss/python/langchain/multi-agent>

**Siguiente:** Módulo 3 · Agente para producción (middleware).

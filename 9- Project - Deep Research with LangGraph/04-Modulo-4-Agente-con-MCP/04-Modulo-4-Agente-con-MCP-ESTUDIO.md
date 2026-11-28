# Módulo 4 · Agente de investigación con MCP — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** el *prompt* del agente, las descripciones de las herramientas propias, los mensajes de salida y los escenarios de este documento y de su ejemplo final están en **español de España**, y el *prompt* pide al agente que razone y responda en español aunque los archivos estén en inglés. Se mantienen en inglés los **identificadores técnicos**: nombres de herramientas MCP (`list_directory`, `read_file`…), de nodos (`llm_call`, `tool_node`, `compress_research`), campos del estado y etiquetas XML de los *prompts*. Excepciones inevitables: las **descripciones de las herramientas del servidor MCP** vienen en inglés (las escribe el servidor) y el documento de ejemplo `coffee_shops_sf.md` está en inglés.

> 📁 **Dónde ejecutar:** los fragmentos de las lecciones se ejecutan **en orden, en un mismo archivo** que debe estar dentro de la carpeta del módulo (usa `Path(__file__)` para localizar `resources/files`). El ejemplo final (`04-Modulo-4-Ejemplo-Final.py`) **funciona lanzado desde cualquier carpeta**. Necesita **Node.js con `npx`**. Guía de preparación: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> **Curso:** *Project: Deep Research with LangGraph* (LangChain Academy) · **Módulo 4**
> **Qué es este documento:** reorganización *práctica* de `04-Modulo-4-Agente-con-MCP.md` (que se conserva intacto en `_archivo/transcripciones-originales/`, con el resumen del vídeo y el código fuente del repositorio).
> **Fuentes:** resumen del vídeo «Research Agent with MCP», cuaderno `notebooks/3_research_agent_mcp.ipynb`, código `src/deep_research_from_scratch/research_agent_mcp.py` y `prompts.py` de `langchain-ai/deep_research_from_scratch` y, donde se indica con 📘, la documentación oficial. De este módulo el archivo del curso solo conserva un **resumen** del vídeo (ideas clave), no la transcripción completa: lo que aquí se cuenta como «teoría» se limita a esas ideas.
> **Idioma del código:** comentarios, docstrings y *prompts* en español de España.
> **Requisito previo:** [Módulo 3](../03-Modulo-3-Agente-de-Investigacion/03-Modulo-3-Agente-de-Investigacion-ESTUDIO.md): el agente de este módulo es el mismo, con otras herramientas.

> ⚠️ **Qué está probado y qué no.** El **servidor MCP real** (`npx -y @modelcontextprotocol/server-filesystem`, paquete en la versión 2.1.0 en el momento de la prueba) **sí se ha ejecutado**: se arrancó desde el cliente de `langchain-mcp-adapters 0.3.2` (con `mcp 1.30.0`), se listaron sus 14 herramientas y se leyó `coffee_shops_sf.md`. El **modelo de chat se simuló** (respuestas fijas que llaman a las herramientas reales), así que **no se ha probado** con `anthropic:claude-sonnet-4-6` ni `openai:gpt-4.1` reales, y **tampoco en Windows** (donde `npx` es `npx.cmd`). La prueba se hizo en Linux con `langgraph 1.2.18`.

---

## Cómo usar esta guía

```
🎓 teoría (vídeo)  →  💻 código inmediato  →  🔍 lectura del resultado  →  📌 tabla de conceptos al terminar cada lección
```

| Icono | Significado |
|---|---|
| 🎓 | Teoría basada en el resumen del vídeo |
| 💻 | Código (del cuaderno/repositorio del curso, traducido y comentado) |
| 🔍 | Qué ha pasado: lectura del código o del resultado |
| ⚠️ | Trampa, diferencia con el curso o limitación |
| 📘 | Ampliación de la documentación oficial (con URL en «Fuentes») |
| 📌 | Tabla de conceptos |

### Índice

| # | Lección | Qué aprenderás |
|---|---|---|
| 1 | [MCP y el cliente de herramientas](#lección-1--mcp-y-el-cliente-de-herramientas) | Qué es MCP, cómo se configura el servidor de archivos y cómo se obtienen sus herramientas |
| 2 | [El agente asíncrono](#lección-2--el-agente-asíncrono) | Por qué los nodos son `async`, qué cambia en el *prompt* y cómo se ejecuta el grafo |
| — | [Resumen del módulo](#resumen-del-módulo-4) | Chuleta, trampas y lista de comprobación |
| — | [Ejemplo final integrador](#ejemplo-final-integrador-del-módulo-4) | Un programa que reúne todo el módulo |

---

## 0 · Preparación específica del módulo

| Necesidad | Para qué |
|---|---|
| **Node.js** (con `npx`) | El cliente MCP arranca el servidor con `npx -y @modelcontextprotocol/server-filesystem` (la primera vez descarga el paquete: hace falta conexión a npm) |
| `ANTHROPIC_API_KEY` y `OPENAI_API_KEY` en el `.env` | Investigador (`anthropic:claude-sonnet-4-6`) y compresión (`openai:gpt-4.1`) |
| `resources/files/coffee_shops_sf.md` | Documento de ejemplo que el agente investiga (viene en `resources/files/`, junto a `requirements.txt`) |
| **No** hace falta `TAVILY_API_KEY` | En este módulo no hay búsqueda web |
| Python 3.11–3.13 | El repositorio declara `requires-python = ">=3.11,<3.14"` (ver la Bienvenida) |

### Mapa mental del módulo

```
   agente (Python)                                  servidor MCP (subproceso de Node)
 ┌──────────────────────────┐   stdin / stdout    ┌──────────────────────────────────┐
 │ MultiServerMCPClient     │ ◄── JSON-RPC ─────► │ npx @modelcontextprotocol/       │
 │  · get_tools()           │                     │        server-filesystem <carpeta>│
 └─────────┬────────────────┘                     └──────────────┬───────────────────┘
           │ herramientas de LangChain                           │ solo ve <carpeta>
           ▼                                                     ▼
  llm_call (async) ──► tool_node (async, ainvoke) ──► … ──► compress_research ──► compressed_research
        ▲  (bind_tools: MCP + think_tool)   │
        └───────────────────────────────────┘      resources/files/coffee_shops_sf.md
```

---

## Lección 1 · MCP y el cliente de herramientas

### 1.1 Qué cambia respecto al Módulo 3

🎓 **Teoría (ideas clave del vídeo).** Se adapta el agente para usar **herramientas de un servidor MCP** (sistema de archivos) en lugar de Tavily. El resto del agente es idéntico: **cambian las herramientas y las instrucciones del *prompt***. MCP es un **protocolo cliente-servidor**: JSON-RPC sobre *stdio* para servidores locales y HTTP para los remotos. `MultiServerMCPClient` **arranca el servidor local** con el comando de la configuración y `get_tools()` devuelve **herramientas de LangChain**. El protocolo es **asíncrono**: por eso el nodo de herramientas usa `ainvoke`.

📘 **Ampliación oficial.** La especificación de MCP define dos transportes estándar, **stdio** y **Streamable HTTP**. En *stdio* «el cliente lanza el servidor MCP como subproceso», el servidor lee mensajes JSON-RPC de su entrada estándar y escribe en su salida estándar, los mensajes se delimitan con saltos de línea y el servidor **puede** escribir registros en `stderr` (por eso, al ejecutar, verás líneas del servidor mezcladas con tu salida). Ver «Fuentes».

### 1.2 Importaciones, modelos y utilidades

💻 **Código** — cabecera del programa (traducida de `research_agent_mcp.py`; los modelos pasan a funciones perezosas):

```python
import asyncio
import operator
import os
import shutil
import sys
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from typing import Any, Callable, Dict, List, Sequence

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
    filter_messages,
)
from langchain_core.tools import tool
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from typing_extensions import Annotated, Literal, TypedDict

load_dotenv()  # ANTHROPIC_API_KEY, OPENAI_API_KEY, LANGSMITH_*… (busca el .env hacia arriba)

# Carpeta que verá el servidor MCP: LangChainAcademy/<curso>/resources/files (junto a este módulo)
DIRECTORIO_ARCHIVOS = Path(__file__).resolve().parent.parent / "resources" / "files"

MODELO_INVESTIGADOR = "anthropic:claude-sonnet-4-6"   # el agente que lee archivos y razona (el del curso)
MODELO_COMPRESION = "openai:gpt-4.1"                   # comprime la investigación (el curso: max_tokens=32000)


def crear_modelo(nombre: str, **opciones: Any):
    """Crea un modelo de chat de LangChain a partir de su identificador ``proveedor:modelo``.

    Se aísla en una función para poder sustituirla al probar el programa sin claves reales.

    Args:
        nombre: Identificador del modelo, por ejemplo ``"openai:gpt-4.1"``.
        **opciones: Parámetros del modelo (``temperature``, ``max_tokens``…).

    Returns:
        Un modelo de chat de LangChain.
    """
    return init_chat_model(nombre, **opciones)


@lru_cache(maxsize=1)
def modelo_investigador():
    """Modelo del investigador (creado la primera vez que se usa)."""
    return crear_modelo(MODELO_INVESTIGADOR)


@lru_cache(maxsize=1)
def modelo_compresion():
    """Modelo que comprime la investigación; ``max_tokens=32000`` para no truncar notas largas."""
    return crear_modelo(MODELO_COMPRESION, max_tokens=32000)


_DIAS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
_MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def get_today_str() -> str:
    """Devuelve la fecha de hoy en español, p. ej. ``"sáb 31 oct 2026"``.

    El curso usa ``strftime("%a %b %-d, %Y")``; el modificador ``%-d`` no existe en Windows
    (lanza ``ValueError``) y los nombres saldrían en inglés. Esta versión es portable.
    """
    ahora = datetime.now()
    return f"{_DIAS[ahora.weekday()]} {ahora.day} {_MESES[ahora.month - 1]} {ahora.year}"


def texto_de_contenido(contenido: Any) -> str:
    """Convierte el contenido de un mensaje a texto plano.

    Las herramientas MCP devuelven una **lista de bloques** (``[{"type": "text", "text": "…"}]``) en lugar de
    una cadena; los modelos también pueden devolver bloques. Esta función junta el texto de todos ellos.

    Args:
        contenido: ``str`` o lista de bloques (diccionarios o cadenas).

    Returns:
        El texto concatenado.
    """
    if isinstance(contenido, str):
        return contenido
    if isinstance(contenido, list):
        return "\n".join(
            bloque.get("text", "") if isinstance(bloque, dict) else str(bloque) for bloque in contenido
        )
    return str(contenido)


def mostrar_mensajes(mensajes: Sequence[BaseMessage]) -> None:
    """Imprime una lista de mensajes de forma legible (sustituye a ``format_messages`` del curso)."""
    for m in mensajes:
        texto = texto_de_contenido(m.content)
        if isinstance(m, HumanMessage):
            print(f"\n👤 Usuario:\n{texto}")
        elif isinstance(m, ToolMessage):
            print(f"\n🛠️  Resultado de {m.name}:\n{texto[:600]}{'…' if len(texto) > 600 else ''}")
        elif isinstance(m, AIMessage):
            print(f"\n🤖 Agente:\n{texto}")
            for llamada in m.tool_calls:
                print(f"   🔧 Llama a {llamada['name']}({llamada['args']})")
```

🔍 **Qué ha pasado.**
- Los modelos se crean la **primera vez que se usan** (`lru_cache`), de modo que puedes importar el archivo sin claves.
- `DIRECTORIO_ARCHIVOS` se calcula desde `__file__`, no desde la carpeta de trabajo: el programa funciona se lance desde donde se lance. (El cuaderno del curso usa `os.path.abspath("./files/")`, que depende de la carpeta actual.)
- `texto_de_contenido` existe por una razón concreta que se ve en 1.4: **las herramientas MCP devuelven una lista de bloques**, no una cadena.

### 1.3 Lo que se reutiliza del Módulo 3

🎓 **Teoría.** El estado, `think_tool` y los *prompts* de compresión son los **mismos** del módulo anterior. Se incluyen aquí para que el programa sea autocontenido.

💻 **Código** (sin cambios respecto al Módulo 3):

```python
class ResearcherState(TypedDict):
    """Estado del agente de investigación: historial de mensajes y metadatos de la investigación.

    Registra la conversación del investigador, un contador de iteraciones (reservado para limitar las
    llamadas a herramientas), el tema investigado, los hallazgos comprimidos y las notas en bruto.
    """

    researcher_messages: Annotated[Sequence[BaseMessage], add_messages]
    tool_call_iterations: int
    research_topic: str
    compressed_research: str
    raw_notes: Annotated[List[str], operator.add]


class ResearcherOutputState(TypedDict):
    """Estado de SALIDA del agente: los resultados finales de la investigación.

    Es lo que devuelve el agente: los hallazgos comprimidos más todas las notas en bruto y los mensajes.
    """

    compressed_research: str
    raw_notes: Annotated[List[str], operator.add]
    researcher_messages: Annotated[Sequence[BaseMessage], add_messages]


@tool(parse_docstring=True)
def think_tool(reflection: str) -> str:
    """Herramienta para reflexionar de forma estratégica sobre el avance de la investigación y la toma de decisiones.

    Úsala después de cada búsqueda para analizar los resultados y planificar los siguientes pasos de forma sistemática.
    Crea una pausa deliberada en el flujo de investigación para tomar decisiones de calidad.

    Cuándo usarla:
    - Después de recibir resultados de búsqueda: ¿qué información clave he encontrado?
    - Antes de decidir los siguientes pasos: ¿tengo suficiente para responder de forma completa?
    - Al evaluar huecos de la investigación: ¿qué información concreta me sigue faltando?
    - Antes de concluir la investigación: ¿puedo dar ya una respuesta completa?

    La reflexión debe abordar:
    1. Análisis de los hallazgos actuales: ¿qué información concreta he reunido?
    2. Evaluación de huecos: ¿qué información crucial sigue faltando?
    3. Evaluación de calidad: ¿tengo pruebas/ejemplos suficientes para una buena respuesta?
    4. Decisión estratégica: ¿debo seguir buscando o dar mi respuesta?

    Args:
        reflection: Tu reflexión detallada sobre el avance de la investigación, los hallazgos, los huecos y los siguientes pasos

    Returns:
        Confirmación de que la reflexión quedó registrada para la toma de decisiones
    """
    return f"Reflexión registrada: {reflection}"


compress_research_system_prompt = """Eres un asistente de investigación que ha investigado un tema llamando a varias herramientas y búsquedas web. Tu trabajo ahora es limpiar los hallazgos, pero conservando todas las afirmaciones e información relevantes que ha reunido el investigador. Como contexto, la fecha de hoy es {date}.

<Task>
Debes limpiar la información reunida con las llamadas a herramientas y las búsquedas web en los mensajes existentes.
Toda la información relevante debe repetirse y reescribirse literalmente, pero con un formato más limpio.
El propósito de este paso es solo eliminar la información claramente irrelevante o duplicada.
Por ejemplo, si tres fuentes dicen «X», puedes decir «Estas tres fuentes afirmaron X».
Solo estos hallazgos limpios y totalmente completos se devolverán al usuario, así que es fundamental que no pierdas ninguna información de los mensajes en bruto.
</Task>

<Tool Call Filtering>
**IMPORTANTE**: Al procesar los mensajes de investigación, céntrate solo en el contenido sustantivo de la investigación:
- **Incluye**: Todos los resultados de tavily_search y los hallazgos de las búsquedas web
- **Excluye**: Las llamadas y respuestas de think_tool: son reflexiones internas del agente para tomar decisiones y no deben incluirse en el informe final
- **Céntrate en**: La información real reunida de fuentes externas, no en el proceso de razonamiento interno del agente

Las llamadas a think_tool contienen reflexiones estratégicas y notas de decisión internas al proceso de investigación, pero no contienen información factual que deba conservarse en el informe final.
</Tool Call Filtering>

<Guidelines>
1. Tus hallazgos de salida deben ser totalmente completos e incluir TODA la información y las fuentes que el investigador ha reunido con las llamadas a herramientas y las búsquedas web. Se espera que repitas la información clave literalmente.
2. Este informe puede ser tan largo como haga falta para devolver TODA la información que ha reunido el investigador.
3. En tu informe, debes devolver citas en línea para cada fuente que encontró el investigador.
4. Debes incluir una sección «Sources» al final del informe que enumere todas las fuentes que encontró el investigador con las citas correspondientes, citadas en las afirmaciones del informe.
5. ¡Asegúrate de incluir TODAS las fuentes que reunió el investigador en el informe, y cómo se usaron para responder a la pregunta!
6. Es muy importante no perder ninguna fuente. Un LLM posterior se usará para fusionar este informe con otros, así que tener todas las fuentes es fundamental.
</Guidelines>

<Output Format>
El informe debe estructurarse así:
**Lista de consultas y llamadas a herramientas realizadas**
**Hallazgos totalmente completos**
**Lista de todas las fuentes relevantes (con citas en el informe)**
</Output Format>

<Citation Rules>
- Asigna a cada URL única un único número de cita en tu texto
- Termina con ### Sources que enumere cada fuente con su número correspondiente
- IMPORTANTE: Numera las fuentes de forma secuencial sin huecos (1,2,3,4...) en la lista final, independientemente de qué fuentes elijas
- Formato de ejemplo:
  [1] Título de la fuente: URL
  [2] Título de la fuente: URL
</Citation Rules>

Recordatorio crítico: Es extremadamente importante que toda información que sea siquiera remotamente relevante para el tema de investigación del usuario se conserve literalmente (es decir, no la reescribas, no la resumas, no la parafrasees).
Redacta tu texto en español; conserva literalmente las citas en su idioma original.
"""


compress_research_human_message = """Todos los mensajes anteriores tratan de la investigación realizada por un investigador de IA sobre el siguiente tema de investigación:

TEMA DE INVESTIGACIÓN: {research_topic}

Tu tarea es limpiar estos hallazgos de investigación conservando TODA la información relevante para responder a esta pregunta de investigación concreta.

REQUISITOS CRÍTICOS:
- NO resumas ni parafrasees la información: consérvala literalmente
- NO pierdas ningún detalle, hecho, nombre, cifra ni hallazgo concreto
- NO descartes información que parezca relevante para el tema de investigación
- Organiza la información con un formato más limpio pero conserva toda la sustancia
- Incluye TODAS las fuentes y citas encontradas durante la investigación
- Recuerda que esta investigación se realizó para responder a la pregunta concreta de arriba

Los hallazgos limpios se usarán para generar el informe final, así que que sean completos es fundamental."""
```

### 1.4 La configuración del servidor y el cliente

🎓 **Teoría.** La configuración dice **cómo arrancar** cada servidor: `command` y `args` (aquí `npx -y @modelcontextprotocol/server-filesystem <carpeta>`) y `transport` (`stdio`). El `-y` instala el paquete automáticamente si falta. La carpeta del último argumento es el **único** sitio al que podrá acceder el servidor. El cliente se crea de forma **perezosa**, para evitar problemas con LangGraph Platform (el repositorio lo comenta así).

💻 **Código** — `research_agent_mcp.py` (traducido y adaptado):

```python
def construir_config_mcp(directorio: Path) -> Dict[str, Dict[str, Any]]:
    """Construye la configuración del servidor MCP de sistema de archivos.

    El cliente arrancará el servidor como subproceso con ``npx`` y hablará con él por stdin/stdout
    (``transport="stdio"``). El servidor solo podrá acceder a ``directorio`` (y sus subcarpetas).

    Args:
        directorio: Carpeta con los documentos que podrá leer el agente.

    Returns:
        Diccionario ``{nombre_del_servidor: configuración}`` para ``MultiServerMCPClient``.
    """
    # ``shutil.which`` devuelve la ruta completa (en Windows, ``npx.cmd``). El curso escribe "npx" a secas;
    # esta resolución es una precaución mía para Windows, SIN probar allí.
    comando = shutil.which("npx") or "npx"
    return {
        "filesystem": {
            "command": comando,
            "args": [
                "-y",  # instalar automáticamente el paquete si falta
                "@modelcontextprotocol/server-filesystem",
                str(directorio),  # única carpeta permitida
            ],
            "transport": "stdio",  # comunicación por stdin/stdout
        }
    }


@lru_cache(maxsize=1)
def obtener_cliente_mcp():
    """Crea (una vez) el cliente MCP de forma perezosa.

    El curso lo inicializa de forma perezosa «para evitar problemas con LangGraph Platform»: crear el
    cliente al importar el módulo no es buena idea. Aquí además importar este archivo no exige Node.

    Returns:
        Un ``MultiServerMCPClient`` configurado con ``construir_config_mcp``.
    """
    from langchain_mcp_adapters.client import MultiServerMCPClient

    return MultiServerMCPClient(construir_config_mcp(DIRECTORIO_ARCHIVOS))


async def obtener_herramientas() -> list:
    """Obtiene las herramientas del servidor MCP y les añade ``think_tool``.

    Returns:
        Lista de herramientas de LangChain: las del servidor de archivos + ``think_tool``.
    """
    herramientas_mcp = await obtener_cliente_mcp().get_tools()
    return list(herramientas_mcp) + [think_tool]
```

Prueba: arrancar el servidor y ver qué herramientas ofrece (sin modelos ni claves):

```python
async def listar_herramientas() -> list:
    herramientas = await obtener_herramientas()
    for h in herramientas:
        descripcion = " ".join(h.description.split())
        print(f"{h.name:28s} {descripcion[:60]}")
    return herramientas


herramientas = asyncio.run(listar_herramientas())
```

🔍 **Qué ha pasado.**
- `obtener_cliente_mcp()` solo **crea** el cliente; el servidor se arranca al pedir las herramientas (`await get_tools()`).
- En la prueba salieron **15 herramientas**: las 14 del servidor (`read_file`, `read_text_file`, `read_media_file`, `read_multiple_files`, `write_file`, `edit_file`, `create_directory`, `list_directory`, `list_directory_with_sizes`, `directory_tree`, `move_file`, `search_files`, `get_file_info`, `list_allowed_directories`) más `think_tool`. El *prompt* del curso nombra solo seis; el modelo ve **todas**.
- Las descripciones de las herramientas vienen **en inglés**, escritas por el servidor.
- `shutil.which("npx")` devuelve la ruta completa (en Windows, `npx.cmd`). El curso escribe `"npx"` a secas; esta resolución es una **precaución mía para Windows, sin probar allí**.

⚠️ **El agente puede escribir archivos.** Entre esas herramientas hay `write_file`, `edit_file`, `create_directory` y `move_file`. El servidor solo deja actuar dentro de la carpeta indicada, pero **dentro de ella el modelo podría modificar o sobrescribir tus documentos**. Usa una carpeta de copia, no tus originales. *Sugerencia (no del curso, sin probar):* filtrar la lista y dejar solo las de lectura antes de enlazarlas, por ejemplo `[h for h in herramientas if h.name in {"read_file", "read_multiple_files", "list_directory", "search_files", "list_allowed_directories", "think_tool"}]`.

⚠️ **El subproceso no hereda todo tu entorno.** En `mcp 1.30.0` (Linux/macOS) el servidor arranca solo con `HOME`, `LOGNAME`, `PATH`, `SHELL`, `TERM` y `USER`, salvo que la configuración incluya una clave `env`. En una red con proxy, `npx` no veía las variables del proxy, no podía contactar con npm y `get_tools()` se **quedaba colgado sin error** (así se descubrió en la prueba). Si te pasa, añade a la configuración `"env": {**os.environ}` (sin imprimir esa configuración, porque contendría tus variables, claves incluidas). El README de `langchain-mcp-adapters` consultado no documenta la clave `env`; se comprobó que la acepta la versión instalada. El ejemplo final avisa tras 120 s.

⚠️ **Cada llamada arranca el servidor de nuevo.** El curso pide las herramientas en `llm_call` **y** en `tool_node` en cada vuelta del bucle, y las ejecuta con el cliente sin sesión abierta: en la ejecución se vio la línea del servidor («Secure MCP Filesystem Server running on stdio») **una vez por cada obtención de herramientas y por cada herramienta ejecutada**. 📘 El README de `langchain-mcp-adapters` dice que, sin abrir una sesión, el cliente «inicia una nueva `ClientSession` por cada invocación de herramienta»; se puede mantener una con `async with client.session("filesystem") as session` y `load_mcp_tools(session)`. Es lento pero funciona; el ejemplo conserva el diseño del curso.

📘 **Nota sobre el paquete.** El README consultado indica que el repositorio `langchain-mcp-adapters` está archivado y recomienda migrar a `langchain[mcp]`. Aquí se usa el paquete del curso (`langchain-mcp-adapters`), que funciona en la versión instalada.

### 1.5 Una herramienta MCP es una herramienta de LangChain

💻 **Código** — llamar a mano a dos herramientas del servidor, sin modelo:

```python
async def probar_herramientas() -> None:
    por_nombre = {h.name: h for h in await obtener_herramientas()}

    salida = await por_nombre["list_allowed_directories"].ainvoke({})
    print(texto_de_contenido(salida))

    ruta = str(DIRECTORIO_ARCHIVOS / "coffee_shops_sf.md")
    contenido = await por_nombre["read_file"].ainvoke({"path": ruta})
    print("tipo devuelto:", type(contenido).__name__)
    print(texto_de_contenido(contenido)[:200])


asyncio.run(probar_herramientas())
```

🔍 **Qué verás.** `Allowed directories:` y la ruta de tu carpeta; después el tipo `list` (una lista de bloques `{"type": "text", "text": …}`) y los primeros caracteres del documento. Se ejecuta con `ainvoke`: **las herramientas MCP son asíncronas**.

### 📌 Conceptos de la Lección 1

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| MCP | Protocolo cliente-servidor (JSON-RPC) para ofrecer herramientas a un modelo | `MultiServerMCPClient` |
| Transporte *stdio* | El cliente lanza el servidor como subproceso y habla por stdin/stdout | `"transport": "stdio"` |
| Servidor de archivos | Herramientas de lectura (y escritura) sobre una carpeta permitida | `@modelcontextprotocol/server-filesystem` |
| `npx -y` | Descarga y ejecuta el paquete de npm sin instalarlo a mano | `"command": "npx", "args": ["-y", …]` |
| `get_tools()` | Devuelve las herramientas del servidor como herramientas de LangChain | `await client.get_tools()` |
| Cliente perezoso | Se crea al primer uso, no al importar | `@lru_cache` en `obtener_cliente_mcp` |
| Contenido en bloques | Las herramientas MCP devuelven una lista de bloques de texto | `texto_de_contenido` |
| Carpeta permitida | Único sitio al que accede el servidor | último elemento de `args` |
| `env` del servidor | Variables que recibe el subproceso (por defecto, solo unas pocas) | `"env": {**os.environ}` |

---

## Lección 2 · El agente asíncrono

### 2.1 El *prompt*

🎓 **Teoría.** Cambian las instrucciones: ahora el agente es «un investigador humano con acceso a una biblioteca de documentos». Los presupuestos hablan de **operaciones con archivos** (3–4 en consultas simples, hasta 6 en complejas, parar siempre tras 6) en lugar de búsquedas, y se le pide citar qué archivos ha usado.

💻 **Código** — `prompts.py` (traducido):

```python
research_agent_prompt_with_mcp = """Eres un asistente de investigación que investiga sobre el tema indicado por el usuario usando archivos locales. Como contexto, la fecha de hoy es {date}.

<Task>
Tu trabajo es usar herramientas del sistema de archivos para reunir información de archivos de investigación locales.
Puedes usar cualquiera de las herramientas que se te proporcionan para encontrar y leer archivos que ayuden a responder la pregunta de investigación. Puedes llamar a estas herramientas en serie o en paralelo; tu investigación se realiza en un bucle de llamadas a herramientas.
</Task>

<Available Tools>
Tienes acceso a herramientas del sistema de archivos y de reflexión:
- **list_allowed_directories**: Ver a qué directorios puedes acceder
- **list_directory**: Listar los archivos de los directorios
- **read_file**: Leer archivos individuales
- **read_multiple_files**: Leer varios archivos a la vez
- **search_files**: Encontrar archivos que contengan un contenido concreto
- **think_tool**: Para reflexionar y planificar estratégicamente durante la investigación

**CRÍTICO: Usa think_tool después de leer archivos para reflexionar sobre lo encontrado y planificar los siguientes pasos**
</Available Tools>

<Instructions>
Piensa como un investigador humano con acceso a una biblioteca de documentos. Sigue estos pasos:

1. **Lee la pregunta con atención** - ¿Qué información concreta necesita el usuario?
2. **Explora los archivos disponibles** - Usa list_allowed_directories y list_directory para entender qué hay
3. **Identifica los archivos relevantes** - Usa search_files si hace falta para encontrar documentos que encajen con el tema
4. **Lee con estrategia** - Empieza por los archivos más relevantes y usa read_multiple_files para ser eficiente
5. **Tras leer, haz una pausa y valora** - ¿Tengo suficiente para responder? ¿Qué falta todavía?
6. **Detente cuando puedas responder con confianza** - No sigas leyendo buscando la perfección
7. **Idioma** - Los archivos pueden estar en inglés; escribe tus reflexiones y tu respuesta en español
</Instructions>

<Hard Limits>
**Presupuestos de operaciones con archivos** (evitan leer archivos en exceso):
- **Consultas simples**: Usa como máximo 3-4 operaciones con archivos
- **Consultas complejas**: Usa hasta 6 operaciones con archivos como máximo
- **Detente siempre**: Tras 6 operaciones con archivos si no puedes encontrar la información adecuada

**Detente inmediatamente cuando**:
- Puedas responder la pregunta del usuario de forma completa a partir de los archivos
- Tengas información completa de 3 o más archivos relevantes
- Tus dos últimas lecturas de archivos contengan información parecida
</Hard Limits>

<Show Your Thinking>
Tras leer archivos, usa think_tool para analizar lo que encontraste:
- ¿Qué información clave he encontrado?
- ¿Qué falta?
- ¿Tengo suficiente para responder la pregunta de forma completa?
- ¿Debo leer más archivos o dar mi respuesta?
- Cita siempre qué archivos has usado para tu información
</Show Your Thinking>"""
```

🔍 **Qué ha pasado.** Es la misma estructura que el *prompt* del Módulo 3 (Task, Available Tools, Instructions, Hard Limits, Show Your Thinking). Las tres condiciones de parada: puede responder de forma completa; tiene información completa de 3 o más archivos; sus dos últimas lecturas contienen información parecida.

⚠️ **Línea añadida respecto al curso.** El punto 7 («Idioma»: razona y responde en español aunque los archivos estén en inglés). El resto es traducción fiel.

### 2.2 Los nodos asíncronos

🎓 **Teoría.** MCP se comunica con el servidor (un subproceso) mediante comunicación entre procesos, y eso «es inevitable» asíncrono. Por eso `llm_call` y `tool_node` son `async def`, las herramientas se obtienen con `await client.get_tools()` y se ejecutan con `await tool.ainvoke(...)`. Las llamadas se hacen **en secuencia, por fiabilidad**.

💻 **Código** — `research_agent_mcp.py` (traducido):

```python
async def llm_call(state: ResearcherState) -> dict:
    """Analiza el estado actual y decide si usar herramientas de archivos (nodo asíncrono).

    Pasos: obtiene las herramientas del servidor MCP, las enlaza al modelo y procesa los mensajes con el
    prompt de sistema.

    Args:
        state: Estado del investigador.

    Returns:
        Actualización con la respuesta del modelo añadida a ``researcher_messages``.
    """
    herramientas = await obtener_herramientas()
    modelo_con_herramientas = modelo_investigador().bind_tools(herramientas)
    prompt_sistema = research_agent_prompt_with_mcp.format(date=get_today_str())
    # ``ainvoke`` en vez del ``invoke`` síncrono que usa el curso dentro de este nodo ``async``
    respuesta = await modelo_con_herramientas.ainvoke(
        [SystemMessage(content=prompt_sistema)] + list(state["researcher_messages"])
    )
    return {"researcher_messages": [respuesta]}


async def tool_node(state: ResearcherState) -> dict:
    """Ejecuta las llamadas a herramientas del último mensaje (asíncrono: MCP lo exige).

    MCP se comunica con el servidor (un subproceso) mediante entrada/salida entre procesos, por eso las
    herramientas MCP solo se pueden ejecutar con ``ainvoke``. Se ejecutan en secuencia, por fiabilidad.

    Args:
        state: Estado del investigador.

    Returns:
        Actualización con un ``ToolMessage`` por cada llamada ejecutada.
    """
    tool_calls = state["researcher_messages"][-1].tool_calls
    herramientas = await obtener_herramientas()
    tools_by_name = {t.name: t for t in herramientas}

    observations = []
    for tool_call in tool_calls:
        # El curso usa ``invoke`` para ``think_tool`` (síncrona) y ``ainvoke`` para las MCP; ``ainvoke`` vale
        # para ambas (una herramienta síncrona se ejecuta en un hilo), así que el flujo queda 100 % asíncrono.
        observations.append(await tools_by_name[tool_call["name"]].ainvoke(tool_call["args"]))

    tool_outputs = [
        ToolMessage(content=observation, name=tool_call["name"], tool_call_id=tool_call["id"])
        for observation, tool_call in zip(observations, tool_calls)
    ]
    return {"researcher_messages": tool_outputs}


async def compress_research(state: ResearcherState) -> dict:
    """Comprime los hallazgos de la investigación en un resumen conciso.

    Filtra las llamadas a ``think_tool`` y se centra en el contenido sustancial de los archivos leídos.

    Args:
        state: Estado del investigador.

    Returns:
        Actualización con ``compressed_research`` y ``raw_notes``.
    """
    system_message = compress_research_system_prompt.format(date=get_today_str())
    # ⚠️ El curso envía ``compress_research_human_message`` SIN ``.format(research_topic=...)`` (también en
    # la versión MCP): el modelo vería «{research_topic}» literal. Aquí se rellena con el tema o, si no
    # hay, con el primer mensaje humano.
    mensajes_humanos = [m for m in state["researcher_messages"] if isinstance(m, HumanMessage)]
    tema = state.get("research_topic") or (str(mensajes_humanos[0].content) if mensajes_humanos else "")
    messages = (
        [SystemMessage(content=system_message)]
        + list(state.get("researcher_messages", []))
        + [HumanMessage(content=compress_research_human_message.format(research_topic=tema))]
    )
    response = await modelo_compresion().ainvoke(messages)

    raw_notes = [
        str(m.content) for m in filter_messages(state["researcher_messages"], include_types=["tool", "ai"])
    ]
    return {"compressed_research": str(response.content), "raw_notes": ["\n".join(raw_notes)]}
```

🔍 **Qué ha pasado.**
- `llm_call` pide las herramientas, las enlaza al modelo con `bind_tools` y llama al modelo con el *prompt* de sistema (con la fecha) más el historial.
- `tool_node` vuelve a pedir las herramientas (por nombre), ejecuta cada llamada del último mensaje y devuelve un `ToolMessage` por llamada.
- `compress_research` hace lo mismo que en el Módulo 3 y filtra `think_tool` por instrucción del *prompt* de compresión.

⚠️ **Diferencias con el código del curso (todas probadas con el servidor real y el modelo simulado):**
1. **Todo asíncrono.** El curso llama a `model_with_tools.invoke(...)` y a `compress_model.invoke(...)` —síncronos— dentro de funciones `async`, y usa `invoke` para `think_tool` y `ainvoke` para las MCP. Aquí todo va con `ainvoke` (una herramienta síncrona como `think_tool` también admite `ainvoke`), sin mezclar estilos.
2. **`research_topic` sin rellenar.** Como en el Módulo 3, el curso no formatea `compress_research_human_message`: el modelo vería `{research_topic}` literal. Aquí se rellena con el tema (o, si el estado no lo trae, con el primer mensaje humano).
3. **`raw_notes`.** Para una herramienta MCP, `str(m.content)` es el *repr* de una lista de bloques, no el texto. El curso lo hace igual; se ha conservado, pero es feo si quieres leer las notas en bruto (`texto_de_contenido` las dejaría limpias).

### 2.3 El grafo y su ejecución

💻 **Código** — el grafo (idéntico al del Módulo 3) y el *brief* de ejemplo:

```python
def should_continue(state: ResearcherState) -> Literal["tool_node", "compress_research"]:
    """Decide si ejecutar herramientas o comprimir la investigación (arista condicional).

    Args:
        state: Estado del investigador.

    Returns:
        ``"tool_node"`` si el modelo pidió herramientas; ``"compress_research"`` si ya respondió.
    """
    last_message = state["researcher_messages"][-1]
    if last_message.tool_calls:
        return "tool_node"
    return "compress_research"


def construir_agente():
    """Construye y compila el agente de investigación con MCP (mismo grafo que el del Módulo 3)."""
    agent_builder_mcp = StateGraph(ResearcherState, output_schema=ResearcherOutputState)
    agent_builder_mcp.add_node("llm_call", llm_call)
    agent_builder_mcp.add_node("tool_node", tool_node)
    agent_builder_mcp.add_node("compress_research", compress_research)

    agent_builder_mcp.add_edge(START, "llm_call")
    agent_builder_mcp.add_conditional_edges(
        "llm_call",
        should_continue,
        {
            "tool_node": "tool_node",                  # ejecutar herramientas
            "compress_research": "compress_research",  # comprimir los hallazgos
        },
    )
    agent_builder_mcp.add_edge("tool_node", "llm_call")  # volver a razonar tras ejecutar la herramienta
    agent_builder_mcp.add_edge("compress_research", END)
    return agent_builder_mcp.compile()


# Es el grafo que expondría ``langgraph.json`` (sin checkpointer: lo pone la plataforma)
agent_mcp = construir_agente()


BRIEF_EJEMPLO = (
    "Quiero identificar y evaluar las cafeterías de San Francisco que se consideran las mejores "
    "basándose específicamente en la calidad del café. Mi investigación debe centrarse en analizar y "
    "comparar cafeterías de la zona de San Francisco usando la calidad del café como criterio principal. "
    "Estoy abierto en cuanto a los métodos para valorar la calidad del café (p. ej., reseñas de expertos, "
    "valoraciones de clientes, certificaciones de café de especialidad), y no hay restricciones de "
    "ambiente, ubicación, wifi u oferta de comida salvo que influyan directamente en la calidad percibida "
    "del café. Prioriza fuentes primarias como los sitios web oficiales de las cafeterías, organizaciones "
    "de reseñas de café de terceros reconocidas (como Coffee Review o la Specialty Coffee Association) y "
    "agregadores de reseñas destacados como Google o Yelp donde pueda encontrarse opinión directa de "
    "clientes sobre la calidad del café. El estudio debe dar como resultado una lista o clasificación "
    "bien fundamentada de las mejores cafeterías de San Francisco, destacando su calidad del café según "
    "los datos más recientes disponibles."
)
```

🔍 **Qué ha pasado.** `START → llm_call → (tool_node | compress_research)`, con `tool_node → llm_call` cerrando el bucle y `compress_research → END`. Salida del grafo: `compressed_research`, `raw_notes` y `researcher_messages`.

💻 **Código** — ejecución (como el grafo es asíncrono, se lanza con `ainvoke`; necesita las claves de Anthropic y OpenAI):

```python
async def investigar() -> None:
    resultado = await agent_mcp.ainvoke({"researcher_messages": [HumanMessage(content=BRIEF_EJEMPLO)]})
    mostrar_mensajes(resultado["researcher_messages"])
    print("\n===== compressed_research =====\n" + resultado["compressed_research"])


asyncio.run(investigar())
```

🔍 **Qué verás.** Una secuencia típica: `list_allowed_directories` → `list_directory` → `read_file` (o `read_multiple_files`) → `think_tool` → respuesta final, y después el texto comprimido citando el archivo. *Con el servidor real y el modelo simulado se verificó la secuencia de herramientas, el paso de resultados al modelo y el estado de salida; el comportamiento de los modelos reales no se ha probado.* El cuaderno del curso usa el mismo *brief* de las cafeterías de San Francisco, pero aquí el agente solo dispone del archivo local, así que el resultado es mucho más pobre que con la web del Módulo 3: el documento es corto.

⚠️ **No hay tope de iteraciones en el código** (igual que en el Módulo 3): solo el *prompt* y el límite de recursión de LangGraph (10.007 en la versión probada). Para ponerlo tú: `agent_mcp.ainvoke(entrada, config={"recursion_limit": 25})`.

### 📌 Conceptos de la Lección 2

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Nodo `async` | Función corrutina usada como nodo de LangGraph | `async def llm_call(...)` |
| `ainvoke` en herramientas | Las herramientas MCP solo se ejecutan de forma asíncrona | `await herramienta.ainvoke(args)` |
| `ainvoke` en el grafo | Un grafo con nodos `async` se invoca con `await` | `await agent_mcp.ainvoke(...)` |
| Presupuesto de operaciones | Tope de lecturas de archivos escrito en el *prompt* | `Hard Limits` |
| Herramientas MCP + `think_tool` | Lo que se enlaza al modelo | `modelo.bind_tools(mcp + [think_tool])` |
| Mismo grafo | Cambian herramientas y *prompt*, no la estructura | `construir_agente()` |
| `asyncio.run` | Lanza una corrutina desde un script | `asyncio.run(investigar())` |

---

## Resumen del Módulo 4

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Configurar un servidor MCP local | `{"filesystem": {"command": "npx", "args": ["-y", "@modelcontextprotocol/server-filesystem", carpeta], "transport": "stdio"}}` |
| Crear el cliente | `MultiServerMCPClient(config)` |
| Obtener las herramientas | `herramientas = await client.get_tools()` |
| Ejecutar una herramienta MCP | `await herramienta.ainvoke({"path": ruta})` |
| Convertir el resultado a texto | `texto_de_contenido(resultado)` |
| Un nodo con herramientas MCP | `async def tool_node(state): …` |
| Lanzar el grafo asíncrono | `asyncio.run(agent_mcp.ainvoke(entrada))` |
| Dar variables de entorno al servidor | `"env": {**os.environ}` en la configuración |
| Limitar las vueltas del agente | `config={"recursion_limit": 25}` |
| Ver el módulo sin gastar tokens | `python 04-Modulo-4-Ejemplo-Final.py grafo servidor` |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| `get_tools()` se queda colgado sin error | `npx` no llega a npm: sin conexión, o en una red con proxy (el subproceso no hereda tu entorno). Añade `env` a la configuración |
| `npx` no se encuentra | Instala Node.js y reabre la terminal; en Windows el ejecutable es `npx.cmd` (el ejemplo usa `shutil.which`; sin probar en Windows) |
| `RuntimeError: asyncio.run() cannot be called from a running event loop` | Estás en un entorno con bucle activo (Jupyter): usa `await` en vez de `asyncio.run` |
| `NotImplementedError: StructuredTool does not support sync invocation` | Llamaste a `invoke` en una herramienta MCP (comprobado): solo tienen versión asíncrona, usa `ainvoke` |
| El agente modifica tus documentos | El servidor ofrece `write_file`, `edit_file`, `move_file`…: apúntalo a una copia o filtra las herramientas |
| El resultado de una herramienta se ve como `[{'type': 'text', …}]` | Es una lista de bloques: usa `texto_de_contenido` |
| El modelo ve `{research_topic}` literal | El curso no formatea ese mensaje (aquí corregido) |
| Rutas con espacios (`9- Project - Deep Research…`) | La ruta va como un argumento de la lista `args` (sin pasar por un intérprete de comandos), pero no se ha probado en Windows |
| El servidor tarda en responder la primera vez | `npx -y` descarga el paquete; las siguientes veces usa la caché |
| La investigación es pobre | El documento de ejemplo es corto: es una demostración de la técnica, no de calidad de resultados |

### ✅ Lista de comprobación

- [ ] Resumen del vídeo «Research Agent with MCP» leído y Lecciones 1–2 repasadas
- [ ] Sé explicar qué es MCP y qué transporte usa el servidor local
- [ ] Sé qué hace `MultiServerMCPClient` y qué devuelve `get_tools()`
- [ ] Sé por qué los nodos son `async` y por qué se usa `ainvoke`
- [ ] Tengo Node.js y he ejecutado `python 04-Modulo-4-Ejemplo-Final.py servidor` (lista las herramientas)
- [ ] He ejecutado `python 04-Modulo-4-Ejemplo-Final.py investigar` con mis claves
- [ ] Sé que el agente puede escribir en la carpeta y qué hacer al respecto
- [ ] Sé qué cambia respecto al Módulo 3 (herramientas, *prompt* y nodos asíncronos) y qué no (estado, grafo y compresión)

---

## Ejemplo final integrador del Módulo 4

Un programa autocontenido (`04-Modulo-4-Ejemplo-Final.py`) con el agente MCP completo: configuración del servidor, cliente perezoso, *prompt* traducido, nodos asíncronos, compresión y demos.

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| `DIRECTORIO_ARCHIVOS`, `MODELO_*`, `crear_modelo`, `modelo_*` | 1.2 | Rutas desde `__file__`; modelos en una línea y perezosos |
| `texto_de_contenido`, `mostrar_mensajes` | 1.2 / 1.5 | Contenido en bloques de las herramientas MCP |
| `ResearcherState`, `ResearcherOutputState`, `think_tool`, prompts de compresión | 1.3 | Lo reutilizado del Módulo 3 |
| `construir_config_mcp`, `obtener_cliente_mcp`, `obtener_herramientas` | 1.4 | Servidor MCP y cliente |
| `research_agent_prompt_with_mcp` | 2.1 | *Prompt* con presupuestos de operaciones de archivo |
| `llm_call`, `tool_node`, `compress_research` | 2.2 | Nodos asíncronos |
| `should_continue`, `construir_agente`, `agent_mcp` | 2.3 | El grafo |
| `demo_servidor` / `demo_grafo` / `demo_investigar` | 1.4 / 2.3 | Ejecución |

### Código completo

````python
"""
EJEMPLO FINAL DEL MÓDULO 4 · Agente de investigación con MCP (herramientas de un servidor de archivos)
====================================================================================================

Un único programa autocontenido que reúne TODO lo explicado en el Módulo 4 de «Project: Deep Research
with LangGraph»: el MISMO agente del Módulo 3 (bucle LLM ↔ herramientas + compresión), pero en vez de
buscar en la web con Tavily usa las herramientas de un servidor MCP (Model Context Protocol) de sistema
de archivos para investigar en documentos locales. El paquete ``deep_research_from_scratch`` no hace
falta: el estado, las herramientas y los prompts están aquí, traducidos.

    Lección 1 · MCP y el cliente
        ``construir_config_mcp``        Configuración del servidor (``npx @modelcontextprotocol/server-filesystem``).
        ``obtener_cliente_mcp``         ``MultiServerMCPClient`` creado de forma perezosa.
        ``obtener_herramientas``        ``await client.get_tools()`` → herramientas de LangChain.
    Lección 2 · El agente asíncrono
        ``research_agent_prompt_with_mcp``  Prompt con los presupuestos de operaciones de archivo.
        ``llm_call`` / ``tool_node``    Nodos ``async``: las herramientas MCP se ejecutan con ``ainvoke``.
        ``compress_research`` / ``should_continue`` / ``construir_agente``   Igual que en el Módulo 3.

Requisitos
----------
* **Node.js con ``npx``** (lo arranca el cliente MCP: ``npx -y @modelcontextprotocol/server-filesystem``;
  la primera vez descarga el paquete de npm, así que hace falta conexión).
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``ANTHROPIC_API_KEY`` (investigador del curso:
  ``anthropic:claude-sonnet-4-6``) y ``OPENAI_API_KEY`` (compresión). No hace falta Tavily.
* Paquetes: langchain, langchain-anthropic, langchain-openai, langgraph, langchain-mcp-adapters, mcp,
  python-dotenv (ver ``requirements.txt``). Las demos ``grafo`` no necesitan claves ni Node; ``servidor``
  necesita Node pero no claves.
* Documentos de ejemplo en ``resources/files/`` (en la carpeta del curso, junto a ``requirements.txt``).

Cambiar de modelo
-----------------
Cada modelo se define en UNA línea (constantes ``MODELO_*``). Alternativa DeepSeek (requiere
``pip install langchain-deepseek`` y ``DEEPSEEK_API_KEY``), SIN probar::

    init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)

Uso
---
    python 04-Modulo-4-Ejemplo-Final.py                  # demos baratas: grafo, servidor
    python 04-Modulo-4-Ejemplo-Final.py investigar       # una investigación completa (usa los modelos)
    python 04-Modulo-4-Ejemplo-Final.py todo
    # demos: grafo | servidor | investigar
"""

import asyncio
import operator
import os
import shutil
import sys
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from typing import Any, Callable, Dict, List, Sequence

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
    filter_messages,
)
from langchain_core.tools import tool
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from typing_extensions import Annotated, Literal, TypedDict

load_dotenv()  # ANTHROPIC_API_KEY, OPENAI_API_KEY, LANGSMITH_*… (busca el .env hacia arriba)

# En Windows la consola puede no admitir tildes/emojis: forzamos UTF-8 en la salida.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Carpeta que verá el servidor MCP: LangChainAcademy/<curso>/resources/files (junto a este módulo)
DIRECTORIO_ARCHIVOS = Path(__file__).resolve().parent.parent / "resources" / "files"


# =============================================================================
# 0. CONFIGURACIÓN DE LOS MODELOS (una sola línea que cambiar por modelo)
# =============================================================================
MODELO_INVESTIGADOR = "anthropic:claude-sonnet-4-6"   # el agente que lee archivos y razona (el del curso)
MODELO_COMPRESION = "openai:gpt-4.1"                   # comprime la investigación (el curso: max_tokens=32000)


def crear_modelo(nombre: str, **opciones: Any):
    """Crea un modelo de chat de LangChain a partir de su identificador ``proveedor:modelo``.

    Se aísla en una función para poder sustituirla al probar el programa sin claves reales.

    Args:
        nombre: Identificador del modelo, por ejemplo ``"openai:gpt-4.1"``.
        **opciones: Parámetros del modelo (``temperature``, ``max_tokens``…).

    Returns:
        Un modelo de chat de LangChain.
    """
    return init_chat_model(nombre, **opciones)

@lru_cache(maxsize=1)
def modelo_investigador():
    """Modelo del investigador (creado la primera vez que se usa)."""
    return crear_modelo(MODELO_INVESTIGADOR)

@lru_cache(maxsize=1)
def modelo_compresion():
    """Modelo que comprime la investigación; ``max_tokens=32000`` para no truncar notas largas."""
    return crear_modelo(MODELO_COMPRESION, max_tokens=32000)


# =============================================================================
# 1. UTILIDADES
# =============================================================================
_DIAS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]

_MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def get_today_str() -> str:
    """Devuelve la fecha de hoy en español, p. ej. ``"sáb 31 oct 2026"``.

    El curso usa ``strftime("%a %b %-d, %Y")``; el modificador ``%-d`` no existe en Windows
    (lanza ``ValueError``) y los nombres saldrían en inglés. Esta versión es portable.
    """
    ahora = datetime.now()
    return f"{_DIAS[ahora.weekday()]} {ahora.day} {_MESES[ahora.month - 1]} {ahora.year}"


def texto_de_contenido(contenido: Any) -> str:
    """Convierte el contenido de un mensaje a texto plano.

    Las herramientas MCP devuelven una **lista de bloques** (``[{"type": "text", "text": "…"}]``) en lugar de
    una cadena; los modelos también pueden devolver bloques. Esta función junta el texto de todos ellos.

    Args:
        contenido: ``str`` o lista de bloques (diccionarios o cadenas).

    Returns:
        El texto concatenado.
    """
    if isinstance(contenido, str):
        return contenido
    if isinstance(contenido, list):
        return "\n".join(
            bloque.get("text", "") if isinstance(bloque, dict) else str(bloque) for bloque in contenido
        )
    return str(contenido)


def mostrar_mensajes(mensajes: Sequence[BaseMessage]) -> None:
    """Imprime una lista de mensajes de forma legible (sustituye a ``format_messages`` del curso)."""
    for m in mensajes:
        texto = texto_de_contenido(m.content)
        if isinstance(m, HumanMessage):
            print(f"\n👤 Usuario:\n{texto}")
        elif isinstance(m, ToolMessage):
            print(f"\n🛠️  Resultado de {m.name}:\n{texto[:600]}{'…' if len(texto) > 600 else ''}")
        elif isinstance(m, AIMessage):
            print(f"\n🤖 Agente:\n{texto}")
            for llamada in m.tool_calls:
                print(f"   🔧 Llama a {llamada['name']}({llamada['args']})")


# =============================================================================
# 2. MCP: CONFIGURACIÓN DEL SERVIDOR, CLIENTE Y HERRAMIENTAS (Lección 1)
# =============================================================================
def construir_config_mcp(directorio: Path) -> Dict[str, Dict[str, Any]]:
    """Construye la configuración del servidor MCP de sistema de archivos.

    El cliente arrancará el servidor como subproceso con ``npx`` y hablará con él por stdin/stdout
    (``transport="stdio"``). El servidor solo podrá acceder a ``directorio`` (y sus subcarpetas).

    Args:
        directorio: Carpeta con los documentos que podrá leer el agente.

    Returns:
        Diccionario ``{nombre_del_servidor: configuración}`` para ``MultiServerMCPClient``.
    """
    # ``shutil.which`` devuelve la ruta completa (en Windows, ``npx.cmd``). El curso escribe "npx" a secas;
    # esta resolución es una precaución mía para Windows, SIN probar allí.
    comando = shutil.which("npx") or "npx"
    return {
        "filesystem": {
            "command": comando,
            "args": [
                "-y",  # instalar automáticamente el paquete si falta
                "@modelcontextprotocol/server-filesystem",
                str(directorio),  # única carpeta permitida
            ],
            "transport": "stdio",  # comunicación por stdin/stdout
        }
    }


@lru_cache(maxsize=1)
def obtener_cliente_mcp():
    """Crea (una vez) el cliente MCP de forma perezosa.

    El curso lo inicializa de forma perezosa «para evitar problemas con LangGraph Platform»: crear el
    cliente al importar el módulo no es buena idea. Aquí además importar este archivo no exige Node.

    Returns:
        Un ``MultiServerMCPClient`` configurado con ``construir_config_mcp``.
    """
    from langchain_mcp_adapters.client import MultiServerMCPClient

    return MultiServerMCPClient(construir_config_mcp(DIRECTORIO_ARCHIVOS))


async def obtener_herramientas() -> list:
    """Obtiene las herramientas del servidor MCP y les añade ``think_tool``.

    Returns:
        Lista de herramientas de LangChain: las del servidor de archivos + ``think_tool``.
    """
    herramientas_mcp = await obtener_cliente_mcp().get_tools()
    return list(herramientas_mcp) + [think_tool]


# =============================================================================
# 3. PROMPTS (traducidos del repositorio; las llaves {…} se rellenan con .format)
# =============================================================================
research_agent_prompt_with_mcp = """Eres un asistente de investigación que investiga sobre el tema indicado por el usuario usando archivos locales. Como contexto, la fecha de hoy es {date}.

<Task>
Tu trabajo es usar herramientas del sistema de archivos para reunir información de archivos de investigación locales.
Puedes usar cualquiera de las herramientas que se te proporcionan para encontrar y leer archivos que ayuden a responder la pregunta de investigación. Puedes llamar a estas herramientas en serie o en paralelo; tu investigación se realiza en un bucle de llamadas a herramientas.
</Task>

<Available Tools>
Tienes acceso a herramientas del sistema de archivos y de reflexión:
- **list_allowed_directories**: Ver a qué directorios puedes acceder
- **list_directory**: Listar los archivos de los directorios
- **read_file**: Leer archivos individuales
- **read_multiple_files**: Leer varios archivos a la vez
- **search_files**: Encontrar archivos que contengan un contenido concreto
- **think_tool**: Para reflexionar y planificar estratégicamente durante la investigación

**CRÍTICO: Usa think_tool después de leer archivos para reflexionar sobre lo encontrado y planificar los siguientes pasos**
</Available Tools>

<Instructions>
Piensa como un investigador humano con acceso a una biblioteca de documentos. Sigue estos pasos:

1. **Lee la pregunta con atención** - ¿Qué información concreta necesita el usuario?
2. **Explora los archivos disponibles** - Usa list_allowed_directories y list_directory para entender qué hay
3. **Identifica los archivos relevantes** - Usa search_files si hace falta para encontrar documentos que encajen con el tema
4. **Lee con estrategia** - Empieza por los archivos más relevantes y usa read_multiple_files para ser eficiente
5. **Tras leer, haz una pausa y valora** - ¿Tengo suficiente para responder? ¿Qué falta todavía?
6. **Detente cuando puedas responder con confianza** - No sigas leyendo buscando la perfección
7. **Idioma** - Los archivos pueden estar en inglés; escribe tus reflexiones y tu respuesta en español
</Instructions>

<Hard Limits>
**Presupuestos de operaciones con archivos** (evitan leer archivos en exceso):
- **Consultas simples**: Usa como máximo 3-4 operaciones con archivos
- **Consultas complejas**: Usa hasta 6 operaciones con archivos como máximo
- **Detente siempre**: Tras 6 operaciones con archivos si no puedes encontrar la información adecuada

**Detente inmediatamente cuando**:
- Puedas responder la pregunta del usuario de forma completa a partir de los archivos
- Tengas información completa de 3 o más archivos relevantes
- Tus dos últimas lecturas de archivos contengan información parecida
</Hard Limits>

<Show Your Thinking>
Tras leer archivos, usa think_tool para analizar lo que encontraste:
- ¿Qué información clave he encontrado?
- ¿Qué falta?
- ¿Tengo suficiente para responder la pregunta de forma completa?
- ¿Debo leer más archivos o dar mi respuesta?
- Cita siempre qué archivos has usado para tu información
</Show Your Thinking>"""
# ⚠️ Línea añadida respecto al curso: el punto 7 («Idioma»). El resto es traducción fiel.

compress_research_system_prompt = """Eres un asistente de investigación que ha investigado un tema llamando a varias herramientas y búsquedas web. Tu trabajo ahora es limpiar los hallazgos, pero conservando todas las afirmaciones e información relevantes que ha reunido el investigador. Como contexto, la fecha de hoy es {date}.

<Task>
Debes limpiar la información reunida con las llamadas a herramientas y las búsquedas web en los mensajes existentes.
Toda la información relevante debe repetirse y reescribirse literalmente, pero con un formato más limpio.
El propósito de este paso es solo eliminar la información claramente irrelevante o duplicada.
Por ejemplo, si tres fuentes dicen «X», puedes decir «Estas tres fuentes afirmaron X».
Solo estos hallazgos limpios y totalmente completos se devolverán al usuario, así que es fundamental que no pierdas ninguna información de los mensajes en bruto.
</Task>

<Tool Call Filtering>
**IMPORTANTE**: Al procesar los mensajes de investigación, céntrate solo en el contenido sustantivo de la investigación:
- **Incluye**: Todos los resultados de tavily_search y los hallazgos de las búsquedas web
- **Excluye**: Las llamadas y respuestas de think_tool: son reflexiones internas del agente para tomar decisiones y no deben incluirse en el informe final
- **Céntrate en**: La información real reunida de fuentes externas, no en el proceso de razonamiento interno del agente

Las llamadas a think_tool contienen reflexiones estratégicas y notas de decisión internas al proceso de investigación, pero no contienen información factual que deba conservarse en el informe final.
</Tool Call Filtering>

<Guidelines>
1. Tus hallazgos de salida deben ser totalmente completos e incluir TODA la información y las fuentes que el investigador ha reunido con las llamadas a herramientas y las búsquedas web. Se espera que repitas la información clave literalmente.
2. Este informe puede ser tan largo como haga falta para devolver TODA la información que ha reunido el investigador.
3. En tu informe, debes devolver citas en línea para cada fuente que encontró el investigador.
4. Debes incluir una sección «Sources» al final del informe que enumere todas las fuentes que encontró el investigador con las citas correspondientes, citadas en las afirmaciones del informe.
5. ¡Asegúrate de incluir TODAS las fuentes que reunió el investigador en el informe, y cómo se usaron para responder a la pregunta!
6. Es muy importante no perder ninguna fuente. Un LLM posterior se usará para fusionar este informe con otros, así que tener todas las fuentes es fundamental.
</Guidelines>

<Output Format>
El informe debe estructurarse así:
**Lista de consultas y llamadas a herramientas realizadas**
**Hallazgos totalmente completos**
**Lista de todas las fuentes relevantes (con citas en el informe)**
</Output Format>

<Citation Rules>
- Asigna a cada URL única un único número de cita en tu texto
- Termina con ### Sources que enumere cada fuente con su número correspondiente
- IMPORTANTE: Numera las fuentes de forma secuencial sin huecos (1,2,3,4...) en la lista final, independientemente de qué fuentes elijas
- Formato de ejemplo:
  [1] Título de la fuente: URL
  [2] Título de la fuente: URL
</Citation Rules>

Recordatorio crítico: Es extremadamente importante que toda información que sea siquiera remotamente relevante para el tema de investigación del usuario se conserve literalmente (es decir, no la reescribas, no la resumas, no la parafrasees).
Redacta tu texto en español; conserva literalmente las citas en su idioma original.
"""

compress_research_human_message = """Todos los mensajes anteriores tratan de la investigación realizada por un investigador de IA sobre el siguiente tema de investigación:

TEMA DE INVESTIGACIÓN: {research_topic}

Tu tarea es limpiar estos hallazgos de investigación conservando TODA la información relevante para responder a esta pregunta de investigación concreta.

REQUISITOS CRÍTICOS:
- NO resumas ni parafrasees la información: consérvala literalmente
- NO pierdas ningún detalle, hecho, nombre, cifra ni hallazgo concreto
- NO descartes información que parezca relevante para el tema de investigación
- Organiza la información con un formato más limpio pero conserva toda la sustancia
- Incluye TODAS las fuentes y citas encontradas durante la investigación
- Recuerda que esta investigación se realizó para responder a la pregunta concreta de arriba

Los hallazgos limpios se usarán para generar el informe final, así que que sean completos es fundamental."""


# =============================================================================
# 4. ESTADO (el mismo del Módulo 3)
# =============================================================================


class ResearcherState(TypedDict):
    """Estado del agente de investigación: historial de mensajes y metadatos de la investigación.

    Registra la conversación del investigador, un contador de iteraciones (reservado para limitar las
    llamadas a herramientas), el tema investigado, los hallazgos comprimidos y las notas en bruto.
    """

    researcher_messages: Annotated[Sequence[BaseMessage], add_messages]
    tool_call_iterations: int
    research_topic: str
    compressed_research: str
    raw_notes: Annotated[List[str], operator.add]


class ResearcherOutputState(TypedDict):
    """Estado de SALIDA del agente: los resultados finales de la investigación.

    Es lo que devuelve el agente: los hallazgos comprimidos más todas las notas en bruto y los mensajes.
    """

    compressed_research: str
    raw_notes: Annotated[List[str], operator.add]
    researcher_messages: Annotated[Sequence[BaseMessage], add_messages]


# =============================================================================
# 5. HERRAMIENTA DE REFLEXIÓN (la misma del Módulo 3)
# =============================================================================


@tool(parse_docstring=True)
def think_tool(reflection: str) -> str:
    """Herramienta para reflexionar de forma estratégica sobre el avance de la investigación y la toma de decisiones.

    Úsala después de cada búsqueda para analizar los resultados y planificar los siguientes pasos de forma sistemática.
    Crea una pausa deliberada en el flujo de investigación para tomar decisiones de calidad.

    Cuándo usarla:
    - Después de recibir resultados de búsqueda: ¿qué información clave he encontrado?
    - Antes de decidir los siguientes pasos: ¿tengo suficiente para responder de forma completa?
    - Al evaluar huecos de la investigación: ¿qué información concreta me sigue faltando?
    - Antes de concluir la investigación: ¿puedo dar ya una respuesta completa?

    La reflexión debe abordar:
    1. Análisis de los hallazgos actuales: ¿qué información concreta he reunido?
    2. Evaluación de huecos: ¿qué información crucial sigue faltando?
    3. Evaluación de calidad: ¿tengo pruebas/ejemplos suficientes para una buena respuesta?
    4. Decisión estratégica: ¿debo seguir buscando o dar mi respuesta?

    Args:
        reflection: Tu reflexión detallada sobre el avance de la investigación, los hallazgos, los huecos y los siguientes pasos

    Returns:
        Confirmación de que la reflexión quedó registrada para la toma de decisiones
    """
    return f"Reflexión registrada: {reflection}"


# =============================================================================
# 6. EL AGENTE COMO GRAFO ASÍNCRONO (Lección 2)
# =============================================================================
async def llm_call(state: ResearcherState) -> dict:
    """Analiza el estado actual y decide si usar herramientas de archivos (nodo asíncrono).

    Pasos: obtiene las herramientas del servidor MCP, las enlaza al modelo y procesa los mensajes con el
    prompt de sistema.

    Args:
        state: Estado del investigador.

    Returns:
        Actualización con la respuesta del modelo añadida a ``researcher_messages``.
    """
    herramientas = await obtener_herramientas()
    modelo_con_herramientas = modelo_investigador().bind_tools(herramientas)
    prompt_sistema = research_agent_prompt_with_mcp.format(date=get_today_str())
    # ``ainvoke`` en vez del ``invoke`` síncrono que usa el curso dentro de este nodo ``async``
    respuesta = await modelo_con_herramientas.ainvoke(
        [SystemMessage(content=prompt_sistema)] + list(state["researcher_messages"])
    )
    return {"researcher_messages": [respuesta]}


async def tool_node(state: ResearcherState) -> dict:
    """Ejecuta las llamadas a herramientas del último mensaje (asíncrono: MCP lo exige).

    MCP se comunica con el servidor (un subproceso) mediante entrada/salida entre procesos, por eso las
    herramientas MCP solo se pueden ejecutar con ``ainvoke``. Se ejecutan en secuencia, por fiabilidad.

    Args:
        state: Estado del investigador.

    Returns:
        Actualización con un ``ToolMessage`` por cada llamada ejecutada.
    """
    tool_calls = state["researcher_messages"][-1].tool_calls
    herramientas = await obtener_herramientas()
    tools_by_name = {t.name: t for t in herramientas}

    observations = []
    for tool_call in tool_calls:
        # El curso usa ``invoke`` para ``think_tool`` (síncrona) y ``ainvoke`` para las MCP; ``ainvoke`` vale
        # para ambas (una herramienta síncrona se ejecuta en un hilo), así que el flujo queda 100 % asíncrono.
        observations.append(await tools_by_name[tool_call["name"]].ainvoke(tool_call["args"]))

    tool_outputs = [
        ToolMessage(content=observation, name=tool_call["name"], tool_call_id=tool_call["id"])
        for observation, tool_call in zip(observations, tool_calls)
    ]
    return {"researcher_messages": tool_outputs}


async def compress_research(state: ResearcherState) -> dict:
    """Comprime los hallazgos de la investigación en un resumen conciso.

    Filtra las llamadas a ``think_tool`` y se centra en el contenido sustancial de los archivos leídos.

    Args:
        state: Estado del investigador.

    Returns:
        Actualización con ``compressed_research`` y ``raw_notes``.
    """
    system_message = compress_research_system_prompt.format(date=get_today_str())
    # ⚠️ El curso envía ``compress_research_human_message`` SIN ``.format(research_topic=...)`` (también en
    # la versión MCP): el modelo vería «{research_topic}» literal. Aquí se rellena con el tema o, si no
    # hay, con el primer mensaje humano.
    mensajes_humanos = [m for m in state["researcher_messages"] if isinstance(m, HumanMessage)]
    tema = state.get("research_topic") or (str(mensajes_humanos[0].content) if mensajes_humanos else "")
    messages = (
        [SystemMessage(content=system_message)]
        + list(state.get("researcher_messages", []))
        + [HumanMessage(content=compress_research_human_message.format(research_topic=tema))]
    )
    response = await modelo_compresion().ainvoke(messages)

    raw_notes = [
        str(m.content) for m in filter_messages(state["researcher_messages"], include_types=["tool", "ai"])
    ]
    return {"compressed_research": str(response.content), "raw_notes": ["\n".join(raw_notes)]}


def should_continue(state: ResearcherState) -> Literal["tool_node", "compress_research"]:
    """Decide si ejecutar herramientas o comprimir la investigación (arista condicional).

    Args:
        state: Estado del investigador.

    Returns:
        ``"tool_node"`` si el modelo pidió herramientas; ``"compress_research"`` si ya respondió.
    """
    last_message = state["researcher_messages"][-1]
    if last_message.tool_calls:
        return "tool_node"
    return "compress_research"


def construir_agente():
    """Construye y compila el agente de investigación con MCP (mismo grafo que el del Módulo 3)."""
    agent_builder_mcp = StateGraph(ResearcherState, output_schema=ResearcherOutputState)
    agent_builder_mcp.add_node("llm_call", llm_call)
    agent_builder_mcp.add_node("tool_node", tool_node)
    agent_builder_mcp.add_node("compress_research", compress_research)

    agent_builder_mcp.add_edge(START, "llm_call")
    agent_builder_mcp.add_conditional_edges(
        "llm_call",
        should_continue,
        {
            "tool_node": "tool_node",                  # ejecutar herramientas
            "compress_research": "compress_research",  # comprimir los hallazgos
        },
    )
    agent_builder_mcp.add_edge("tool_node", "llm_call")  # volver a razonar tras ejecutar la herramienta
    agent_builder_mcp.add_edge("compress_research", END)
    return agent_builder_mcp.compile()


# Es el grafo que expondría ``langgraph.json`` (sin checkpointer: lo pone la plataforma)
agent_mcp = construir_agente()

BRIEF_EJEMPLO = (
    "Quiero identificar y evaluar las cafeterías de San Francisco que se consideran las mejores "
    "basándose específicamente en la calidad del café. Mi investigación debe centrarse en analizar y "
    "comparar cafeterías de la zona de San Francisco usando la calidad del café como criterio principal. "
    "Estoy abierto en cuanto a los métodos para valorar la calidad del café (p. ej., reseñas de expertos, "
    "valoraciones de clientes, certificaciones de café de especialidad), y no hay restricciones de "
    "ambiente, ubicación, wifi u oferta de comida salvo que influyan directamente en la calidad percibida "
    "del café. Prioriza fuentes primarias como los sitios web oficiales de las cafeterías, organizaciones "
    "de reseñas de café de terceros reconocidas (como Coffee Review o la Specialty Coffee Association) y "
    "agregadores de reseñas destacados como Google o Yelp donde pueda encontrarse opinión directa de "
    "clientes sobre la calidad del café. El estudio debe dar como resultado una lista o clasificación "
    "bien fundamentada de las mejores cafeterías de San Francisco, destacando su calidad del café según "
    "los datos más recientes disponibles."
)


# =============================================================================
# 7. DEMOS
# =============================================================================
def _faltan_requisitos(claves: Sequence[str]) -> List[str]:
    """Lista lo que falta para una demo: ``npx`` y/o claves del entorno (sin mostrar nunca sus valores)."""
    faltan = [c for c in claves if not os.getenv(c)]
    if shutil.which("npx") is None:
        faltan.append("npx (instala Node.js)")
    if not DIRECTORIO_ARCHIVOS.is_dir():
        faltan.append(f"carpeta {DIRECTORIO_ARCHIVOS}")
    return faltan


def demo_grafo() -> None:
    """Lección 2: estructura del agente (sin claves ni Node)."""
    print("\n===== Lección 2 · Estructura del agente MCP =====")
    grafo = agent_mcp.get_graph()
    print("Nodos :", [n for n in grafo.nodes])
    print("Aristas:", [(e.source, e.target, "condicional" if e.conditional else "fija") for e in grafo.edges])
    print("\nClaves de la SALIDA del agente:", list(ResearcherOutputState.__annotations__))
    print(grafo.draw_mermaid())


async def _servidor() -> None:
    """Arranca el servidor MCP, lista sus herramientas y llama a dos de ellas sin usar ningún modelo."""
    print("Configuración MCP:", construir_config_mcp(DIRECTORIO_ARCHIVOS))
    print(f"Carpeta de documentos: {DIRECTORIO_ARCHIVOS}")
    print("Archivos:", sorted(p.name for p in DIRECTORIO_ARCHIVOS.iterdir()))

    herramientas = await obtener_herramientas()
    print(f"\n✓ {len(herramientas)} herramientas (incluida think_tool):")
    for h in herramientas:
        descripcion = " ".join(h.description.split())
        print(f"  - {h.name:28s} {descripcion[:77]}{'…' if len(descripcion) > 77 else ''}")

    por_nombre = {h.name: h for h in herramientas}
    print("\n--- list_allowed_directories ---")
    print(texto_de_contenido(await por_nombre["list_allowed_directories"].ainvoke({})))
    ruta = str(DIRECTORIO_ARCHIVOS / "coffee_shops_sf.md")
    print("\n--- read_file (primeros 300 caracteres) ---")
    contenido = await por_nombre["read_file"].ainvoke({"path": ruta})
    print(texto_de_contenido(contenido)[:300])


def demo_servidor() -> None:
    """Lección 1: el servidor MCP y sus herramientas (necesita Node/npx y conexión la primera vez; sin claves)."""
    print("\n===== Lección 1 · Servidor MCP de archivos =====")
    faltan = _faltan_requisitos([])
    if faltan:
        print(f"⏭  Omitida: falta {', '.join(faltan)}")
        return
    try:
        asyncio.run(asyncio.wait_for(_servidor(), timeout=120))
    except asyncio.TimeoutError:
        print(
            "⏱  El servidor MCP no respondió en 120 s. Causas habituales: npx sin conexión a npm (la primera vez "
            "descarga el paquete) o una red con proxy (el cliente MCP no pasa al subproceso todas tus variables "
            "de entorno; ver «Trampas» en la guía)."
        )


async def _investigar() -> None:
    """Ejecuta el agente completo con ``ainvoke`` y muestra la secuencia y la investigación comprimida."""
    resultado = await agent_mcp.ainvoke({"researcher_messages": [HumanMessage(content=BRIEF_EJEMPLO)]})
    mostrar_mensajes(resultado["researcher_messages"])
    print("\n===== compressed_research =====\n" + resultado["compressed_research"])


def demo_investigar() -> None:
    """Lecciones 1-2: investigación completa sobre los documentos locales (Anthropic + OpenAI + Node)."""
    print("\n===== Lecciones 1-2 · Investigación con MCP =====")
    faltan = _faltan_requisitos(["ANTHROPIC_API_KEY", "OPENAI_API_KEY"])
    if faltan:
        print(f"⏭  Omitida: falta {', '.join(faltan)}")
        return
    asyncio.run(_investigar())


# =============================================================================
# 8. PUNTO DE ENTRADA
# =============================================================================
DEMOS: Dict[str, Callable[[], None]] = {
    "grafo": demo_grafo,
    "servidor": demo_servidor,
    "investigar": demo_investigar,
}
POR_DEFECTO = ["grafo", "servidor"]


def main() -> None:
    """Ejecuta las demos pedidas por argumento (las baratas si no se pasa ninguna; ``todo`` = todas)."""
    pedidas = sys.argv[1:] or POR_DEFECTO
    if pedidas == ["todo"]:
        pedidas = list(DEMOS)
    for nombre in pedidas:
        if nombre not in DEMOS:
            print(f"Demo desconocida: {nombre!r}. Disponibles: {', '.join(DEMOS)} (o «todo»)")
            sys.exit(2)
        DEMOS[nombre]()


if __name__ == "__main__":
    main()
````

### Cómo ejecutarlo

Desde cualquier carpeta, con el entorno activado:

```
python 04-Modulo-4-Ejemplo-Final.py                  # demos baratas: grafo, servidor
python 04-Modulo-4-Ejemplo-Final.py servidor         # arranca el servidor MCP y lista sus herramientas (Node, sin claves)
python 04-Modulo-4-Ejemplo-Final.py investigar       # investigación completa (Node + Anthropic + OpenAI)
python 04-Modulo-4-Ejemplo-Final.py todo
```

| Demo | Qué hace | Requisitos | Coste aproximado |
|---|---|---|---|
| `grafo` | Nodos, aristas, claves de salida y diagrama Mermaid | ninguno | 0 |
| `servidor` | Arranca el servidor MCP, lista sus herramientas y llama a `list_allowed_directories` y `read_file` | Node/npx y conexión la primera vez | 0 |
| `investigar` | Investigación completa sobre `resources/files/` | Node + `ANTHROPIC_API_KEY` + `OPENAI_API_KEY` | varias llamadas al investigador y una a la compresión |

🔍 **Qué verás.** `servidor` imprime la configuración (sin variables de entorno), la carpeta, los archivos y la lista de herramientas con su descripción abreviada, y el resultado de las dos llamadas directas. `investigar` muestra la secuencia de herramientas, las reflexiones y el texto comprimido. *(El contenido real depende de los modelos.)* Si falta alguna clave o `npx`, la demo se **omite con un mensaje**.

⚠️ **Avisos.**
- Mientras corre verás líneas del propio servidor («Secure MCP Filesystem Server running on stdio»…): es su salida de registro por `stderr`.
- Alternativa DeepSeek o solo-OpenAI (cambiar las constantes `MODELO_*`): **sugerencia mía, no del curso y sin probar**.
- El archivo funciona igual si lo lanzas desde otra carpeta, pero **`resources/files/` debe existir** junto a la carpeta del módulo.

---

## Fuentes

**Del curso**
- Resumen del vídeo «Research Agent with MCP», cuaderno `notebooks/3_research_agent_mcp.ipynb` y código `research_agent_mcp.py` / `prompts.py` de `deep_research_from_scratch` — conservados en `_archivo/transcripciones-originales/04-Modulo-4-Agente-con-MCP.md`.
- Repositorio: <https://github.com/langchain-ai/deep_research_from_scratch> (licencia MIT). `resources/files/coffee_shops_sf.md` es una copia de `notebooks/files/coffee_shops_sf.md` de ese repositorio.

**Documentación oficial consultada (📘)**
- Model Context Protocol · Especificación, *Transports* (stdio y Streamable HTTP): <https://modelcontextprotocol.io/specification/2025-06-18/basic/transports>
- `langchain-mcp-adapters` · README (`MultiServerMCPClient`, `get_tools`, sesiones; aviso de repositorio archivado): <https://github.com/langchain-ai/langchain-mcp-adapters>
- Servidor de archivos de MCP: <https://github.com/modelcontextprotocol/servers/tree/main/src/filesystem> (el README **no se pudo leer** desde aquí; la lista de herramientas de esta guía sale de una ejecución real del paquete, no de su documentación).

**Siguiente:** [Módulo 5 · Supervisor de investigación](../05-Modulo-5-Supervisor-de-Investigacion/05-Modulo-5-Supervisor-de-Investigacion-ESTUDIO.md)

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

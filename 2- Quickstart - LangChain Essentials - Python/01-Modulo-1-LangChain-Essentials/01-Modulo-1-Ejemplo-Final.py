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

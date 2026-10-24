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

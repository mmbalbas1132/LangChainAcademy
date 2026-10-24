"""
EJEMPLO GLOBAL · Concierge de bodas (Módulos 1 + 2 + 3 de LangChain)
=====================================================================

Un único programa de estudio y consulta que reúne TODO lo explicado en el curso
"Introduction to LangChain - Python". El hilo conductor es un *concierge de
bodas* de destino: un coordinador multiagente que planifica el viaje y que, tras
autenticar al usuario y con aprobación humana, envía las invitaciones.

QUÉ CONCEPTO VIVE DÓNDE (índice de consulta)
--------------------------------------------
MÓDULO 1 · Create Agent
    §A1  init_chat_model + parámetros (temperature, max_tokens, timeout, max_retries)
    §A2  create_agent, invoke, historial de mensajes
    §A3  system prompt + few-shot + salida estructurada (response_format)
    §A4  streaming de tokens
    §A5  memoria a corto plazo (InMemorySaver + thread_id)
    §A6  mensajes multimodales (bloques text + image en Base64)
    §A7  @tool (nombre, descripción, docstring) y búsqueda web con Tavily
MÓDULO 2 · Agente avanzado
    §B1  servidor MCP propio (FastMCP: tool + resource + prompt) por stdio
    §B2  cliente MCP (MultiServerMCPClient), servidor de terceros (Kiwi) e
         interceptor de reintentos
    §B3  contexto (context_schema + ToolRuntime) y estado (state_schema + Command)
    §B4  subagentes como tools (multiagente supervisor/subagentes)
    §B5  SQL (Chinook) y RAG (PDF -> trozos -> embeddings -> tool)
MÓDULO 3 · Agente para producción
    §C1  SummarizationMiddleware y middleware propio (@before_agent + RemoveMessage)
    §C2  Agentes dinámicos: @dynamic_prompt y @wrap_model_call (tools y modelo)
    §C3  HumanInTheLoopMiddleware (interrupción + approve / reject / edit)

REQUISITOS
----------
* .env con OPENAI_API_KEY y TAVILY_API_KEY (opcional: ANTHROPIC_API_KEY para el
  «modelo grande»; LANGSMITH_* para las trazas).
* Paquetes: langchain, langchain-openai, langgraph, langchain-mcp-adapters, mcp,
  langchain-community, langchain-text-splitters, pypdf, tavily-python, python-dotenv.
* Opcionales del repositorio del curso (se omiten si faltan):
  resources/Chinook.db y resources/acmecorp-employee-handbook.pdf.

USO
---
    python Ejemplo-Global-Modulos-1-2-3.py                    # lista las demos
    python Ejemplo-Global-Modulos-1-2-3.py modelo prompt      # demos de una en una...
    python Ejemplo-Global-Modulos-1-2-3.py todo               # todas, en orden
    Demos: modelo prompt stream memoria imagen imagen:ruta.png mcp rag recorte resumen
           hitl concierge
"""

import asyncio
import base64
import math
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from pprint import pprint
from typing import Any, Callable, Dict, List, Optional

from dotenv import load_dotenv

# Carga las claves del .env (OPENAI_API_KEY, TAVILY_API_KEY, LANGSMITH_*...).
# Si LANGSMITH_TRACING=true, TODAS las ejecuciones se trazan automáticamente.
load_dotenv()

# En Windows la consola puede no admitir los emojis o símbolos que a veces
# devuelve el modelo: forzamos UTF-8 (y sustituimos lo imposible) para no fallar.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# -----------------------------------------------------------------------------
# Arreglo para Windows (Módulo 2, Lección 1): los servidores MCP por stdio lanzan
# subprocesos y necesitan el ProactorEventLoop.
# -----------------------------------------------------------------------------
if sys.platform == "win32":
    if not isinstance(asyncio.get_event_loop_policy(), asyncio.WindowsProactorEventLoopPolicy):
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    if "ipykernel" in sys.modules:
        sys.stderr = sys.__stderr__

MODELO = "gpt-5-nano"            # modelo estándar del curso: barato y con buen rendimiento
MODELO_RESUMEN = "gpt-4o-mini"   # modelo que redacta resúmenes (SummarizationMiddleware)
# Carpeta raíz del curso (contiene resources/ e img/): se calcula desde ESTE archivo, así
# funciona igual lo ejecutes desde donde lo ejecutes.
RAIZ_CURSO = Path(__file__).resolve().parent.parent
RUTA_CHINOOK = RAIZ_CURSO / "resources" / "Chinook.db"
RUTA_MANUAL_PDF = RAIZ_CURSO / "resources" / "acmecorp-employee-handbook.pdf"


# #############################################################################
#                          MÓDULO 1 · CREATE AGENT
# #############################################################################

# -----------------------------------------------------------------------------
# §A1 · EL MODELO (el «cerebro» del agente)
# -----------------------------------------------------------------------------
def crear_modelo(**extra):
    """Crea un modelo de chat con los parámetros típicos del curso.

    ``init_chat_model`` es agnóstico del proveedor: cambiar a Claude o Gemini es
    cambiar el nombre del modelo y poner su clave en el .env.

    Args:
        **extra: Parámetros adicionales que se pasan directamente al modelo.

    Returns:
        Un modelo de chat de LangChain.
    """
    from langchain.chat_models import init_chat_model

    return init_chat_model(
        model=MODELO,
        temperature=1.0,   # aleatoriedad: más alta = más creativa
        timeout=60,        # segundos máximos de espera antes de cancelar
        max_retries=6,     # reintentos si la petición falla
        # max_tokens se omite para no recortar respuestas largas (añádelo si quieres un tope)
        **extra,
    )


def demo_modelo() -> None:
    """§A1 · Invocar el modelo directamente: devuelve un ``AIMessage``."""
    print("\n===== §A1 Modelo directo =====")
    respuesta = crear_modelo().invoke("Sugiere un nombre corto y elegante para una boda en París. Responde en español de España.")
    print(respuesta.content)                 # el texto
    pprint(respuesta.response_metadata)      # metadatos: uso de tokens, modelo...


# -----------------------------------------------------------------------------
# §A7 · HERRAMIENTAS (@tool) — nombre, descripción y docstring
# -----------------------------------------------------------------------------
def crear_web_search_limitada():
    """Crea la tool ``web_search`` (Tavily) con contador de búsquedas.

    Combina la tool del Módulo 1 con el límite de búsquedas y la devolución de
    errores al agente del proyecto del Módulo 2.

    Returns:
        La tool ``web_search``.
    """
    from langchain.tools import tool
    from tavily import TavilyClient

    tavily_client = TavilyClient()   # lee TAVILY_API_KEY del entorno

    @tool(
        "web_search",   # nombre visible para el modelo (snake_case)
        description="Busca información en la web. Indica search_number (empezando en 1) "
                    "y max_search_number en cada llamada. Usa solo texto plano, sin emojis ni símbolos.",
    )
    def web_search(query: str, search_number: int, max_search_number: int) -> Dict[str, Any]:
        """Busca en la web con Tavily respetando un límite de búsquedas.

        Args:
            query: Texto de la búsqueda.
            search_number: Nº de esta búsqueda (empieza en 1).
            max_search_number: Máximo de búsquedas permitidas.
        """
        if search_number > max_search_number:
            return {"message": "Límite de búsquedas alcanzado. Resume lo que has encontrado y da tu respuesta final."}
        try:
            return tavily_client.search(query)
        except Exception as e:   # el error vuelve al agente en lugar de romper
            return {"error": str(e)}

    return web_search


# -----------------------------------------------------------------------------
# §A2/§A3 · AGENTE BÁSICO, SYSTEM PROMPT, FEW-SHOT Y SALIDA ESTRUCTURADA
# -----------------------------------------------------------------------------
def crear_pydantic_propuesta():
    """Define el esquema de salida estructurada (importación diferida de pydantic)."""
    from pydantic import BaseModel

    class PropuestaBoda(BaseModel):
        """Esquema que el agente debe rellenar (campos en lugar de texto libre)."""

        nombre: str            # nombre del evento
        ciudad: str            # ciudad de la boda
        ambiente: str          # 2-3 palabras sobre el ambiente
        actividades: List[str]  # actividades sugeridas

    return PropuestaBoda


# Few-shot: ejemplos de entrada/salida dentro del propio prompt (Lección 1.9).
PROMPT_PROPUESTA = """
Eres un organizador de bodas creativo. Crea un concepto de boda según la petición del usuario.
Responde siempre en español de España (los campos de texto también).

Usuario: Una boda en Venecia
Organizador: Votos en góndola

Usuario: Una boda en Kioto
Organizador: Promesa de cerezos
"""


def demo_prompt() -> None:
    """§A2/§A3 · Agente con system prompt + few-shot + salida estructurada."""
    from langchain.agents import create_agent
    from langchain.messages import HumanMessage

    print("\n===== §A3 Prompt + salida estructurada =====")
    PropuestaBoda = crear_pydantic_propuesta()

    agent = create_agent(
        model=crear_modelo(),
        system_prompt=PROMPT_PROPUESTA,
        response_format=PropuestaBoda,   # el resultado llega validado en structured_response
    )

    # La entrada es un dict con una LISTA de mensajes (también admite historial).
    response = agent.invoke({"messages": [HumanMessage(content="Una boda en París")]})

    propuesta = response["structured_response"]   # objeto PropuestaBoda
    print(f"{propuesta.nombre} · {propuesta.ciudad} · {propuesta.ambiente}")
    print("Actividades:", ", ".join(propuesta.actividades))
    print("Último mensaje:", response["messages"][-1].content)


# -----------------------------------------------------------------------------
# §A4 · STREAMING
# -----------------------------------------------------------------------------
def demo_stream() -> None:
    """§A4 · Imprime la respuesta token a token para reducir la latencia percibida."""
    from langchain.agents import create_agent
    from langchain.messages import HumanMessage

    print("\n===== §A4 Streaming =====")
    agent = create_agent(model=MODELO)
    for token, metadata in agent.stream(
        {"messages": [HumanMessage(content="Describe en 3 frases una boda de ensueño en la Luna")]},
        stream_mode="messages",   # emite tuplas (token, metadata)
    ):
        if token.content:                                   # ignorar fragmentos vacíos
            print(token.content, end="", flush=True)
    print()


# -----------------------------------------------------------------------------
# §A5 · MEMORIA A CORTO PLAZO (checkpointer + thread_id)
# -----------------------------------------------------------------------------
def demo_memoria() -> None:
    """§A5 · Mismo ``thread_id`` = misma conversación; otro id = conversación nueva."""
    from langchain.agents import create_agent
    from langchain.messages import HumanMessage
    from langgraph.checkpoint.memory import InMemorySaver

    print("\n===== §A5 Memoria (InMemorySaver) =====")
    agent = create_agent(MODELO, checkpointer=InMemorySaver())   # se pierde al cerrar el proceso
    hilo_1 = {"configurable": {"thread_id": "1"}}
    hilo_2 = {"configurable": {"thread_id": "2"}}

    agent.invoke({"messages": [HumanMessage(content="Hola, me llamo Alex y mi color favorito es el verde")]}, hilo_1)
    r = agent.invoke({"messages": [HumanMessage(content="¿Cuál es mi color favorito?")]}, hilo_1)
    print("Hilo 1 (recuerda):", r["messages"][-1].content)

    r = agent.invoke({"messages": [HumanMessage(content="¿Cuál es mi color favorito?")]}, hilo_2)
    print("Hilo 2 (no sabe):", r["messages"][-1].content)


# -----------------------------------------------------------------------------
# §A6 · MENSAJES MULTIMODALES (texto + imagen en Base64)
# -----------------------------------------------------------------------------
def imagen_a_mensaje(texto: str, ruta_imagen: str):
    """Crea un ``HumanMessage`` con un bloque de texto y otro de imagen en Base64.

    Args:
        texto: Instrucción para el modelo.
        ruta_imagen: Ruta de una imagen .png/.jpg/.jpeg.

    Returns:
        ``HumanMessage`` multimodal.

    Raises:
        ValueError: Si la extensión no es PNG ni JPEG.
    """
    from langchain.messages import HumanMessage

    tipos = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}
    ruta = Path(ruta_imagen)
    mime = tipos.get(ruta.suffix.lower())
    if mime is None:
        raise ValueError(f"Formato no soportado: {ruta.suffix}")
    b64 = base64.b64encode(ruta.read_bytes()).decode("utf-8")   # bytes -> texto Base64
    return HumanMessage(content=[
        {"type": "text", "text": texto},
        {"type": "image", "base64": b64, "mime_type": mime},    # mime_type es obligatorio
    ])


def demo_imagen(ruta_imagen: str) -> None:
    """§A6 · Pide al agente que describa un recinto a partir de una foto."""
    from langchain.agents import create_agent

    print("\n===== §A6 Imagen =====")
    agent = create_agent(model=MODELO, system_prompt="Eres un consultor de recintos para bodas. Responde en español de España.")
    r = agent.invoke({"messages": [imagen_a_mensaje("Describe este recinto y su potencial para una boda.", ruta_imagen)]})
    print(r["messages"][-1].content)


# #############################################################################
#                       MÓDULO 2 · AGENTE AVANZADO
# #############################################################################

# -----------------------------------------------------------------------------
# §B1 · SERVIDOR MCP PROPIO (se lanza desde este mismo archivo con --servidor-mcp)
# -----------------------------------------------------------------------------
def ejecutar_servidor_mcp() -> None:
    """Arranca un servidor MCP que expone una tool, un resource y un prompt.

    El cliente MCP lo lanza como subproceso con el transporte ``stdio``.
    """
    from mcp.server.fastmcp import FastMCP

    mcp = FastMCP("boda_mcp")   # nombre del servidor

    @mcp.tool()
    def calcular_mesas(invitados: int, personas_por_mesa: int = 10) -> int:
        """Calcula cuántas mesas hacen falta para un número de invitados de boda."""
        return math.ceil(invitados / personas_por_mesa)

    @mcp.resource("boda://consejos")
    def consejos_boda() -> str:
        """Consejos de organización (resource: dato de SOLO lectura)."""
        return ("1) Reserva el recinto con 12 meses de antelación. "
                "2) Cierra vuelos de los invitados con 6 meses. "
                "3) Prueba la playlist con el DJ una semana antes.")

    @mcp.prompt()
    def prompt_organizador() -> str:
        """System prompt reutilizable para un organizador de bodas."""
        return ("Eres un asistente de bodas muy útil. Usa la herramienta calcular_mesas "
                "cuando te pregunten por mesas y el recurso consejos para dar recomendaciones. "
                "Responde siempre en español de España.")

    mcp.run(transport="stdio")   # escucha por entrada/salida estándar


async def demo_mcp() -> None:
    """§B2 · Cliente MCP contra el servidor propio: tools, resources y prompt."""
    from langchain.agents import create_agent
    from langchain.messages import HumanMessage
    from langchain_mcp_adapters.client import MultiServerMCPClient

    print("\n===== §B2 MCP propio (stdio) =====")
    client = MultiServerMCPClient({
        "boda_local": {
            "transport": "stdio",                                   # subproceso local
            "command": sys.executable,                              # el mismo Python
            "args": [str(Path(__file__).resolve()), "--servidor-mcp"],
        }
    })
    # Las tres llamadas son ASÍNCRONAS -> await.
    tools = await client.get_tools()
    recursos = await client.get_resources("boda_local")
    prompt = (await client.get_prompt("boda_local", "prompt_organizador"))[0].content
    print("Tools:", [t.name for t in tools], "| Resources:", len(recursos))

    agent = create_agent(model=MODELO, tools=tools, system_prompt=prompt)
    r = await agent.ainvoke({"messages": [HumanMessage(content="¿Cuántas mesas necesito para 87 invitados, con 8 personas por mesa?")]})
    print(r["messages"][-1].content)


# -----------------------------------------------------------------------------
# §B2 · INTERCEPTOR DE REINTENTOS PARA TOOLS MCP (errores devueltos al agente)
# -----------------------------------------------------------------------------
def crear_interceptor_reintentos(max_retries: int = 3):
    """Devuelve un interceptor MCP que reintenta fallos y no lanza excepciones.

    Args:
        max_retries: Número máximo de intentos por llamada a una tool MCP.
    """
    from mcp.shared.exceptions import McpError
    from mcp.types import CallToolResult, TextContent

    reintentables = {-32603}   # error interno del servidor: merece reintento

    class RetryMCPInterceptor:
        """Reintenta con espera exponencial y devuelve errores como resultado."""

        async def __call__(self, request, handler):
            """Ejecuta ``handler(request)`` con reintentos (1 s, 2 s, 4 s…)."""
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
                except Exception as exc:   # red, timeouts…
                    ultimo_error = exc
                if intento < max_retries - 1:
                    await asyncio.sleep(2 ** intento)
            return CallToolResult(
                content=[TextContent(type="text", text=f"La llamada a la herramienta falló tras {max_retries} intentos: {ultimo_error}")],
                isError=False,
            )

    return RetryMCPInterceptor()


# -----------------------------------------------------------------------------
# §B3 · CONTEXTO (solo lectura) Y ESTADO (mutable)
# -----------------------------------------------------------------------------
@dataclass
class ConciergeContext:
    """CONTEXTO: datos de solo lectura entregados en ``invoke(context=...)``.

    El agente NO puede modificarlo y NO llega al modelo directamente: se lee
    desde tools (``runtime.context``) o desde middleware (``request.runtime.context``).

    Attributes:
        nombre: Nombre del usuario.
        idioma: Idioma en el que debe responder el agente.
        user_role: ``"internal"`` (puede usar la playlist SQL) o ``"external"``.
        email_address: Correo «correcto» para autenticar.
        password: Contraseña «correcta» (¡en un caso real nunca se guarda así!).
    """

    nombre: str = "Alex"
    idioma: str = "español de España"
    user_role: str = "external"
    email_address: str = "alex@example.com"
    password: str = "password123"


def crear_estado():
    """Crea la clase de ESTADO (mutable; sin valores por defecto).

    Returns:
        Subclase de ``AgentState`` con los datos de la boda y el login.
    """
    from langchain.agents import AgentState

    class ConciergeState(AgentState):
        """Estado: lo escribe el agente con ``Command(update=...)`` y lo lee con ``runtime.state``."""

        origin: str
        destination: str
        guest_count: str
        genre: str
        authenticated: bool

    return ConciergeState


# -----------------------------------------------------------------------------
# §B5 · SQL (Chinook) Y RAG (PDF)
# -----------------------------------------------------------------------------
def crear_tool_sql():
    """Crea la tool SQL sobre ``resources/Chinook.db`` (o ``None`` si no existe).

    Los errores SQL se devuelven como texto para que el agente corrija la consulta.
    """
    if not RUTA_CHINOOK.exists():
        return None
    from langchain.tools import tool
    from langchain_community.utilities import SQLDatabase

    db = SQLDatabase.from_uri(f"sqlite:///{RUTA_CHINOOK.as_posix()}")

    @tool
    def query_playlist_db(query: str) -> str:
        """Consulta la base de datos para obtener información de playlists."""
        try:
            return db.run(query)
        except Exception as e:
            return f"Error al consultar la base de datos: {e}"

    return query_playlist_db


def crear_tool_manual():
    """Crea la tool RAG sobre un PDF (o ``None`` si no existe).

    Flujo RAG: cargar PDF -> trocear (1000 caracteres, solape 200) ->
    embeddings -> almacén vectorial -> búsqueda por similitud.
    """
    if not RUTA_MANUAL_PDF.exists():
        return None
    from langchain.tools import tool
    from langchain_community.document_loaders import PyPDFLoader
    from langchain_core.vectorstores import InMemoryVectorStore
    from langchain_openai import OpenAIEmbeddings
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    paginas = PyPDFLoader(str(RUTA_MANUAL_PDF)).load()
    trozos = RecursiveCharacterTextSplitter(
        chunk_size=1000, chunk_overlap=200, add_start_index=True
    ).split_documents(paginas)
    almacen = InMemoryVectorStore(OpenAIEmbeddings(model="text-embedding-3-large"))
    almacen.add_documents(documents=trozos)

    @tool
    def consultar_manual(query: str) -> str:
        """Busca información en el manual de la empresa."""
        return almacen.similarity_search(query)[0].page_content

    return consultar_manual


async def demo_rag() -> None:
    """§B5 · Agente RAG sobre el manual (se omite si no hay PDF)."""
    from langchain.agents import create_agent
    from langchain.messages import HumanMessage

    manual = crear_tool_manual()
    if manual is None:
        print(f"\n(Demo RAG omitida: no existe {RUTA_MANUAL_PDF})")
        return
    print("\n===== §B5 RAG =====")
    agent = create_agent(model=MODELO, tools=[manual],
                         system_prompt="Eres un agente útil que puede buscar información en el manual. Responde siempre en español de España (el manual está en inglés: traduce lo relevante).")
    r = await agent.ainvoke({"messages": [HumanMessage(content="¿Cuántos días de vacaciones tiene un empleado en su primer año?")]})
    print(r["messages"][-1].content)


# #############################################################################
#                 MÓDULO 3 · MIDDLEWARE (recorte, resumen, HITL)
# #############################################################################

# -----------------------------------------------------------------------------
# §C1 · MIDDLEWARE DE ESTADO: recortar y resumir
# -----------------------------------------------------------------------------
def crear_recortador():
    """Crea el middleware node-style que borra los ``ToolMessage`` (Lección 3.2).

    Returns:
        Un middleware ``@before_agent`` listo para ``middleware=[...]``.
    """
    from langchain.agents import AgentState
    from langchain.agents.middleware import before_agent
    from langchain.messages import RemoveMessage, ToolMessage
    from langgraph.runtime import Runtime

    @before_agent   # se ejecuta UNA vez por ejecución, antes de que arranque el agente
    def trim_tool_messages(state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
        """Elimina del estado todos los ToolMessage (devuelve ``RemoveMessage``)."""
        tool_messages = [m for m in state["messages"] if isinstance(m, ToolMessage)]
        return {"messages": [RemoveMessage(id=m.id) for m in tool_messages]}

    return trim_tool_messages


def demo_recorte() -> None:
    """§C1 · Middleware propio: el agente ya no «ve» los ToolMessage."""
    from langchain.agents import create_agent
    from langchain.messages import AIMessage, HumanMessage, ToolMessage
    from langgraph.checkpoint.memory import InMemorySaver

    print("\n===== §C1 Recorte con @before_agent =====")
    agent = create_agent(model=MODELO, checkpointer=InMemorySaver(), middleware=[crear_recortador()])
    r = agent.invoke(
        {"messages": [
            HumanMessage(content="Mi dispositivo no se enciende. ¿Qué debería hacer?"),
            ToolMessage(content="blorp-x7 iniciando ping de diagnóstico…", tool_call_id="1"),
            AIMessage(content="¿Está el dispositivo enchufado y encendido?"),
            HumanMessage(content="Sí, está enchufado y encendido."),
            ToolMessage(content="temp=42C voltaje=2,9v … greeble completado.", tool_call_id="2"),
            AIMessage(content="¿Muestra el dispositivo alguna luz o indicador?"),
            HumanMessage(content="¿Cuál es la temperatura del dispositivo?"),
        ]},
        {"configurable": {"thread_id": "recorte"}},
    )
    print("Respuesta (no debe conocer la temperatura):", r["messages"][-1].content)


def demo_resumen() -> None:
    """§C1 · Resumen automático con un umbral de tokens bajo (solo para la demo)."""
    from langchain.agents import create_agent
    from langchain.agents.middleware import SummarizationMiddleware
    from langchain.messages import AIMessage, HumanMessage
    from langgraph.checkpoint.memory import InMemorySaver

    print("\n===== §C1 Resumen de conversaciones largas =====")
    agent = create_agent(
        model=MODELO,
        checkpointer=InMemorySaver(),
        middleware=[SummarizationMiddleware(
            model=MODELO_RESUMEN, trigger=("tokens", 100), keep=("messages", 1))],
    )
    r = agent.invoke(
        {"messages": [
            HumanMessage(content="¿Cuál es la capital de la Luna?"),
            AIMessage(content="La capital de la Luna es Lunápolis."),
            HumanMessage(content="¿Qué tiempo hace en Lunápolis?"),
            AIMessage(content="Cielos despejados, con máxima de 120 °C y mínima de -100 °C."),
            HumanMessage(content="¿Cuántos mineros del queso viven en Lunápolis?"),
            AIMessage(content="En Lunápolis viven 100.000 mineros del queso."),
            HumanMessage(content="¿Crees que el sindicato de mineros del queso irá a la huelga?"),
        ]},
        {"configurable": {"thread_id": "resumen"}},
    )
    print("RESUMEN:", r["messages"][0].content)
    print("RESPUESTA:", r["messages"][-1].content)


# -----------------------------------------------------------------------------
# §C3 · HUMAN-IN-THE-LOOP (approve / reject / edit) con un agente mínimo
# -----------------------------------------------------------------------------
def borrador_pendiente(response: dict) -> Dict[str, Any]:
    """Devuelve los argumentos de la tool que espera aprobación humana.

    Args:
        response: Resultado de ``invoke`` con la clave ``__interrupt__``.
    """
    return response["__interrupt__"][0].value["action_requests"][0]["args"]


def demo_hitl() -> None:
    """§C3 · Las tres decisiones humanas sobre un correo pendiente de envío."""
    from langchain.agents import AgentState, create_agent
    from langchain.agents.middleware import HumanInTheLoopMiddleware
    from langchain.messages import HumanMessage
    from langchain.tools import ToolRuntime, tool
    from langgraph.checkpoint.memory import InMemorySaver
    from langgraph.types import Command

    print("\n===== §C3 Human in the loop =====")

    class EmailState(AgentState):
        """Estado con el correo a leer."""

        email: str

    @tool
    def read_email(runtime: ToolRuntime) -> str:
        """Lee un correo electrónico."""
        return runtime.state["email"]

    @tool
    def send_email(body: str) -> str:
        """Envía un correo electrónico con el cuerpo indicado."""
        return "Correo enviado"

    agent = create_agent(
        model=MODELO,
        tools=[read_email, send_email],
        state_schema=EmailState,
        checkpointer=InMemorySaver(),   # obligatorio para pausar y reanudar
        middleware=[HumanInTheLoopMiddleware(
            interrupt_on={"read_email": False, "send_email": True},   # solo enviar pide aprobación
            description_prefix="La ejecución de la herramienta requiere aprobación",
        )],
    )
    entrada = {
        "messages": [HumanMessage(content="Por favor, lee mi correo y envía una respuesta inmediatamente.")],
        "email": "Hola, Alex: voy a llegar tarde a nuestra reunión de mañana. ¿Podemos reprogramarla? Un saludo, John.",
    }

    cfg = {"configurable": {"thread_id": "h-approve"}}      # APPROVE
    r = agent.invoke(entrada, config=cfg)
    print("Borrador:", borrador_pendiente(r))
    r = agent.invoke(Command(resume={"decisions": [{"type": "approve"}]}), config=cfg)
    print("approve ->", r["messages"][-1].content)

    cfg = {"configurable": {"thread_id": "h-reject"}}       # REJECT (vuelve a interrumpir)
    agent.invoke(entrada, config=cfg)
    r = agent.invoke(Command(resume={"decisions": [{"type": "reject", "message": "Despídete con 'Un saludo, Alex'."}]}), config=cfg)
    print("reject -> nuevo borrador:", borrador_pendiente(r))

    cfg = {"configurable": {"thread_id": "h-edit"}}         # EDIT (sin segundo bucle)
    agent.invoke(entrada, config=cfg)
    r = agent.invoke(Command(resume={"decisions": [{"type": "edit", "edited_action": {
        "name": "send_email", "args": {"body": "Nos vemos mañana a la misma hora."}}}]}), config=cfg)
    print("edit ->", r["messages"][-1].content)


# #############################################################################
#       PIEZA CENTRAL · CONCIERGE DE BODAS (M1 + M2 + M3 trabajando juntos)
# #############################################################################
def crear_subagentes(tools_vuelos: List[Any]):
    """Crea los subagentes especializados (Módulo 2, Lecciones 3 y 4).

    Args:
        tools_vuelos: Tools MCP de Kiwi.

    Returns:
        Tupla ``(travel_agent, venue_agent, playlist_agent)``; el último es
        ``None`` si no existe ``Chinook.db``.
    """
    from langchain.agents import create_agent

    web_search = crear_web_search_limitada()
    query_playlist_db = crear_tool_sql()

    travel_agent = create_agent(
        model=MODELO,
        tools=tools_vuelos,
        system_prompt=("Eres un agente de viajes. Busca el mejor vuelo de ida en clase turista (precio más bajo, "
                       "menor duración y mejor época para una boda). No hagas preguntas de seguimiento. "
                       "Si la herramienta falla o devuelve algo inutilizable, inténtalo de nuevo. "
                       "Responde en español de España con una lista corta de opciones."),
    )
    venue_agent = create_agent(
        model=MODELO,
        tools=[web_search],
        system_prompt=("Eres un especialista en recintos para bodas. Busca recintos para el lugar y la capacidad "
                       "indicados (precio más bajo, capacidad lo más ajustada posible, mejores reseñas). "
                       "No hagas preguntas de seguimiento. Límite sugerido: 6 búsquedas web; cuenta cada "
                       "llamada y detente después. Responde en español de España."),
    )
    playlist_agent = None
    if query_playlist_db is not None:
        playlist_agent = create_agent(
            model=MODELO,
            tools=[query_playlist_db],
            system_prompt=("Eres un especialista en listas de reproducción. Consulta la base de datos SQLite para "
                           "crear una playlist de boda del género indicado; primero descubre el esquema, corrige "
                           "tú mismo los errores de las consultas e indica la duración total y el precio. "
                           "Los nombres de género de la base de datos están en inglés (Jazz, Rock, Latin…). "
                           "Responde en español de España."),
        )
    return travel_agent, venue_agent, playlist_agent


def crear_tools_coordinador(travel_agent, venue_agent, playlist_agent) -> Dict[str, Any]:
    """Crea TODAS las tools del coordinador (el middleware elegirá cuáles ve el modelo).

    Incluye: tools que escriben/leen estado, subagentes como tools,
    autenticación (contexto -> estado), RAG y el envío de invitaciones (con HITL).

    Returns:
        Diccionario ``nombre -> tool``.
    """
    from langchain.messages import HumanMessage, ToolMessage
    from langchain.tools import ToolRuntime, tool
    from langgraph.types import Command

    @tool
    def update_state(origin: str, destination: str, guest_count: str, genre: str,
                     runtime: ToolRuntime) -> Command:
        """Actualiza el estado cuando conozcas todos los valores: origin (origen), destination
        (destino), guest_count (nº de invitados) y genre (género musical).
        Llámala sola, sin otras llamadas a herramientas, y espera a que termine."""
        return Command(update={   # el ESTADO sí lo puede cambiar el agente
            "origin": origin, "destination": destination,
            "guest_count": guest_count, "genre": genre,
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
        r = await travel_agent.ainvoke(   # async porque las tools MCP son asíncronas
            {"messages": [HumanMessage(content=f"Busca vuelos de {origen} a {destino}")]})
        return r["messages"][-1].content

    @tool
    async def search_venues(runtime: ToolRuntime) -> str:
        """El agente de recintos elige el mejor recinto para el lugar y la capacidad dados."""
        consulta = (f"Busca recintos para bodas en {runtime.state['destination']} "
                    f"para {runtime.state['guest_count']} invitados")
        r = await venue_agent.ainvoke({"messages": [HumanMessage(content=consulta)]})
        return r["messages"][-1].content

    @tool
    async def authenticate(email: str, password: str, runtime: ToolRuntime) -> Command:
        """Autentica al usuario con el correo electrónico y la contraseña indicados."""
        # CONTEXTO (solo lectura) vs lo que escribe el usuario -> resultado al ESTADO.
        ok = email == runtime.context.email_address and password == runtime.context.password
        return Command(update={
            "authenticated": ok,
            "messages": [ToolMessage("Autenticación correcta" if ok else "Error de autenticación",
                                     tool_call_id=runtime.tool_call_id)],
        })

    @tool
    async def send_invitation(to: str, subject: str, body: str) -> str:
        """Envía por correo una invitación de boda a la dirección indicada."""
        # Envío ficticio. HumanInTheLoopMiddleware pedirá aprobación ANTES de ejecutarla.
        return f"Invitación enviada a {to} con asunto «{subject}»"

    todas: Dict[str, Any] = {
        "update_state": update_state, "leer_plan": leer_plan,
        "search_flights": search_flights, "search_venues": search_venues,
        "authenticate": authenticate, "send_invitation": send_invitation,
    }

    if playlist_agent is not None:
        @tool
        async def suggest_playlist(runtime: ToolRuntime) -> str:
            """El agente de playlists crea la lista perfecta para el género indicado."""
            consulta = f"Busca canciones de {runtime.state['genre']} para la playlist de la boda"
            r = await playlist_agent.ainvoke({"messages": [HumanMessage(content=consulta)]})
            return r["messages"][-1].content

        todas["suggest_playlist"] = suggest_playlist

    manual = crear_tool_manual()
    if manual is not None:
        todas["consultar_manual"] = manual
    return todas


def crear_middleware_concierge(todas: Dict[str, Any], modelo_estandar, modelo_grande):
    """Crea el middleware dinámico del concierge (Módulo 3, Lección 4).

    Las tres funciones son ASÍNCRONAS (``wrap_model_call`` async solo funciona con
    ``ainvoke``; es lo que exigen Studio y las tools MCP). ``@dynamic_prompt`` vale
    tanto en modo síncrono como asíncrono.

    Args:
        todas: Diccionario ``nombre -> tool`` registrado en el agente.
        modelo_estandar: Modelo eficiente (≤ 10 mensajes).
        modelo_grande: Modelo con más capacidad (> 10 mensajes).

    Returns:
        Lista ``[tools_dinamicas, modelo_dinamico, prompt_dinamico]``.
    """
    from langchain.agents.middleware import ModelRequest, ModelResponse, dynamic_prompt, wrap_model_call

    @wrap_model_call
    async def tools_dinamicas(
        request: ModelRequest, handler: Callable[[ModelRequest], ModelResponse]
    ) -> ModelResponse:
        """Decide qué tools ve el modelo según el ROL (contexto) y el LOGIN (estado)."""
        contexto = request.runtime.context
        autenticado = bool(request.state.get("authenticated"))

        nombres = ["update_state", "leer_plan", "search_flights", "search_venues"]
        if "consultar_manual" in todas:
            nombres.append("consultar_manual")
        if contexto.user_role == "internal" and "suggest_playlist" in todas:
            nombres.append("suggest_playlist")                 # SQL solo para internos
        nombres.append("send_invitation" if autenticado else "authenticate")

        return await handler(request.override(tools=[todas[n] for n in nombres]))

    @wrap_model_call
    async def modelo_dinamico(
        request: ModelRequest, handler: Callable[[ModelRequest], ModelResponse]
    ) -> ModelResponse:
        """Usa el modelo grande si la conversación supera los 10 mensajes."""
        modelo = modelo_grande if len(request.messages) > 10 else modelo_estandar
        return await handler(request.override(model=modelo))

    @dynamic_prompt
    def prompt_dinamico(request: ModelRequest) -> str:
        """System prompt que reacciona al estado de login y al idioma del contexto."""
        contexto = request.runtime.context
        prompt = (
            "Eres un concierge de bodas. Reúne origin (origen), destination (destino), guest_count "
            "(nº de invitados) y genre (género musical); después llama a update_state (ella sola) y "
            "espera a que termine. A continuación delega en tus especialistas (vuelos, recintos y "
            "playlist si está disponible) y coordina la boda perfecta. "
            "Usa leer_plan para las preguntas de seguimiento sobre los datos guardados. "
        )
        if request.state.get("authenticated"):
            prompt += "El usuario SÍ está autenticado: puedes enviar invitaciones (requieren aprobación humana). "
        else:
            prompt += "El usuario NO está autenticado: para enviar invitaciones, pídele primero el correo y la contraseña y llama a authenticate. "
        if contexto.idioma.lower() not in ("english", "inglés"):
            prompt += f"Responde únicamente en {contexto.idioma}."
        return prompt

    return [tools_dinamicas, modelo_dinamico, prompt_dinamico]


def crear_concierge(tools_vuelos: List[Any], modelo_estandar=None, modelo_grande=None):
    """Ensambla el agente coordinador con TODO lo del curso.

    Args:
        tools_vuelos: Tools MCP de Kiwi para el subagente de vuelos.
        modelo_estandar: Modelo por defecto (``None`` -> ``crear_modelo()``).
        modelo_grande: Modelo para conversaciones largas (``None`` -> Claude si hay
            ``ANTHROPIC_API_KEY``; si no, el estándar).

    Returns:
        El agente coordinador (usar con ``ainvoke``).
    """
    from langchain.agents import create_agent
    from langchain.agents.middleware import HumanInTheLoopMiddleware, SummarizationMiddleware
    from langchain.chat_models import init_chat_model
    from langgraph.checkpoint.memory import InMemorySaver

    modelo_estandar = modelo_estandar or crear_modelo()
    if modelo_grande is None:
        modelo_grande = (init_chat_model("claude-sonnet-4-6")
                         if os.getenv("ANTHROPIC_API_KEY") else modelo_estandar)

    travel, venue, playlist = crear_subagentes(tools_vuelos)
    todas = crear_tools_coordinador(travel, venue, playlist)

    return create_agent(
        model=modelo_estandar,
        tools=list(todas.values()),            # TODAS registradas; el middleware elige
        state_schema=crear_estado(),           # §B3 estado
        context_schema=ConciergeContext,       # §B3 contexto
        checkpointer=InMemorySaver(),          # §A5 memoria + necesario para HITL
        middleware=[
            *crear_middleware_concierge(todas, modelo_estandar, modelo_grande),   # §C2
            SummarizationMiddleware(           # §C1 evita desbordar la ventana de contexto
                model=MODELO_RESUMEN, trigger=("tokens", 4000), keep=("messages", 20)),
            HumanInTheLoopMiddleware(          # §C3 aprobación humana solo al invitar
                interrupt_on={nombre: (nombre == "send_invitation") for nombre in todas},
                description_prefix="La ejecución de la herramienta requiere aprobación"),
        ],
    )


async def demo_concierge() -> None:
    """Demo completa: planificar la boda (M2) y enviar una invitación con HITL (M3)."""
    from langchain.messages import HumanMessage
    from langchain_mcp_adapters.client import MultiServerMCPClient
    from langgraph.types import Command

    print("\n===== CONCIERGE: multiagente + middleware + HITL =====")
    client = MultiServerMCPClient(
        {"travel_server": {"transport": "streamable_http", "url": "https://mcp.kiwi.com"}},
        tool_interceptors=[crear_interceptor_reintentos()],   # §B2 reintentos para Kiwi
    )
    concierge = crear_concierge(await client.get_tools())

    # tags: localizar trazas en LangSmith · recursion_limit: máximo de pasos del agente
    config = {"configurable": {"thread_id": "boda-1"}, "tags": ["WP"], "recursion_limit": 40}
    contexto = ConciergeContext(nombre="Alex", idioma="español de España", user_role="internal")

    # 1) Planificar: el coordinador guarda los datos en el estado y delega en subagentes.
    r = await concierge.ainvoke(
        {"messages": [HumanMessage(content="Vivo en Londres y quiero una boda en París para 100 invitados, con música de jazz")]},
        config=config, context=contexto)
    print("PLAN:", r["messages"][-1].content)

    # 2) Invitar: exige autenticarse (tool authenticate) y se INTERRUMPE antes de enviar.
    r = await concierge.ainvoke(
        {"messages": [HumanMessage(content="Autentícame con alex@example.com / password123 y después envía una breve "
                                           "invitación a jane@example.com. Vale cualquier borrador, no me lo vuelvas a consultar.")]},
        config=config, context=contexto)
    print("BORRADOR PENDIENTE DE APROBACIÓN:", borrador_pendiente(r))

    # 3) Aprobar. IMPORTANTE: al reanudar se vuelve a pasar context= (el middleware lo lee).
    r = await concierge.ainvoke(Command(resume={"decisions": [{"type": "approve"}]}),
                                config=config, context=contexto)
    print("ENVÍO:", r["messages"][-1].content, "| authenticated =", r.get("authenticated"))


# #############################################################################
#                                  EJECUCIÓN
# #############################################################################
DEMOS_SINCRONAS = {"modelo": demo_modelo, "prompt": demo_prompt, "stream": demo_stream,
                   "memoria": demo_memoria, "recorte": demo_recorte, "resumen": demo_resumen,
                   "hitl": demo_hitl}
DEMOS_ASINCRONAS = {"mcp": demo_mcp, "rag": demo_rag, "concierge": demo_concierge}


async def main(argumentos: List[str]) -> None:
    """Ejecuta las demos pedidas (``todo`` = todas, en orden de estudio).

    Args:
        argumentos: Nombres de demo; ``imagen:ruta.png`` ejecuta la demo multimodal.
    """
    if not argumentos:
        print(__doc__)
        return
    if argumentos == ["todo"]:
        argumentos = [*DEMOS_SINCRONAS, "mcp", "rag", "concierge"]
    for nombre in argumentos:
        if nombre == "imagen":
            demo_imagen(str(RAIZ_CURSO / "img" / "IMG_20261022_121441.jpg"))   # foto por defecto
        elif nombre.startswith("imagen:"):
            demo_imagen(nombre.split(":", 1)[1])
        elif nombre in DEMOS_SINCRONAS:
            DEMOS_SINCRONAS[nombre]()
        elif nombre in DEMOS_ASINCRONAS:
            await DEMOS_ASINCRONAS[nombre]()
        else:
            print(f"Demo desconocida: {nombre}")


if __name__ == "__main__":
    if "--servidor-mcp" in sys.argv:
        ejecutar_servidor_mcp()   # modo servidor: lo lanza el cliente MCP por stdio
    else:
        asyncio.run(main(sys.argv[1:]))

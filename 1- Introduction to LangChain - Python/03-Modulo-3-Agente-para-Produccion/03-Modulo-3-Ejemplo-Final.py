"""
EJEMPLO FINAL DEL MÓDULO 3 · Asistente de correo listo para producción
========================================================================

Un único programa que reúne TODO lo explicado en el Módulo 3:

    Lección 1 · Middleware: lista ``middleware=[...]`` de ``create_agent``.
    Lección 2 · ``SummarizationMiddleware`` (resumir) y middleware propio con
                ``@before_agent`` + ``RemoveMessage`` (recortar).
    Lección 3 · ``HumanInTheLoopMiddleware``: interrupción y decisiones
                approve / reject / edit con ``Command(resume=...)``.
    Lección 4 · Agentes dinámicos: ``@dynamic_prompt`` y ``@wrap_model_call``
                (tools por rol/autenticación y modelo por longitud).
    Lección 5 · Proyecto Email Assistant: autenticación dinámica + aprobación
                humana al enviar.
    Lección 6 · El ``agent`` queda a nivel de módulo (listo para ``langgraph dev``
                si cambias ``wrap_model_call`` a ``async``; ver la guía).

También usa lo de los módulos 1 y 2: @tool, create_agent, checkpointer,
thread_id, contexto (context_schema) y estado (state_schema + Command).

Requisitos
----------
* .env con OPENAI_API_KEY (y TAVILY_API_KEY para la tool web_search).
* Opcional: ANTHROPIC_API_KEY (modelo "grande" del ejemplo dinámico). Si no
  existe, el modelo grande se sustituye por el estándar.
* Paquetes: langchain, langchain-openai, langgraph, tavily-python, python-dotenv.

Uso
---
    python 03-Modulo-3-Ejemplo-Final.py                # todas las demos
    python 03-Modulo-3-Ejemplo-Final.py asistente      # solo el asistente de correo
    # otras demos: resumen | recorte | hitl
"""

import os
import sys
from dataclasses import dataclass
from pprint import pprint
from typing import Any, Callable, Dict

from dotenv import load_dotenv
from langchain.agents import AgentState, create_agent
from langchain.agents.middleware import (
    HumanInTheLoopMiddleware,
    ModelRequest,
    ModelResponse,
    SummarizationMiddleware,
    before_agent,
    dynamic_prompt,
    wrap_model_call,
)
from langchain.chat_models import init_chat_model
from langchain.messages import AIMessage, HumanMessage, RemoveMessage, ToolMessage
from langchain.tools import ToolRuntime, tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.runtime import Runtime
from langgraph.types import Command

load_dotenv()  # OPENAI_API_KEY, TAVILY_API_KEY, ANTHROPIC_API_KEY, LANGSMITH_*

# En Windows la consola puede no admitir los emojis o símbolos que a veces
# devuelve el modelo: forzamos UTF-8 (y sustituimos lo imposible) para no fallar.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

MODELO = "gpt-5-nano"           # modelo estándar: barato y eficiente
MODELO_RESUMEN = "gpt-4o-mini"  # modelo que redacta los resúmenes (como en el curso)


# =============================================================================
# 1. CONTEXTO Y ESTADO (Módulo 2, usados por el middleware del Módulo 3)
# =============================================================================
@dataclass
class AsistenteContext:
    """Contexto de SOLO LECTURA entregado en cada ``invoke(context=...)``.

    Attributes:
        email_address: Correo «correcto» con el que se compara el login.
        password: Contraseña «correcta» (¡en un caso real nunca se guarda así!).
        user_role: ``"internal"`` o ``"external"``; decide las tools (Lección 4).
        user_language: Idioma en el que debe responder el agente (Lección 4).
    """

    email_address: str = "julie@example.com"
    password: str = "password123"
    user_role: str = "external"
    user_language: str = "español de España"


class AuthenticatedState(AgentState):
    """Estado mutable: indica si el usuario ya se ha autenticado."""

    authenticated: bool


# =============================================================================
# 2. HERRAMIENTAS (Lecciones 3 y 5)
# =============================================================================
@tool
def check_inbox() -> str:
    """Revisa la bandeja de entrada en busca de correos recientes."""
    # Bandeja ficticia: siempre el mismo correo.
    return """
    Hola, Julie:
    La semana que viene voy a estar en la ciudad. ¿Te apetece que tomemos un café?
    Un abrazo, Jane (jane@example.com)
    """


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Envía un correo de respuesta."""
    # Envío ficticio: solo devuelve una confirmación.
    return f"Correo enviado a {to} con asunto «{subject}» y cuerpo «{body}»"


@tool
def authenticate(email: str, password: str, runtime: ToolRuntime) -> Command:
    """Autentica al usuario con el correo electrónico y la contraseña indicados."""
    # Compara con el CONTEXTO (solo lectura) y escribe el ESTADO (mutable).
    if email == runtime.context.email_address and password == runtime.context.password:
        return Command(update={
            "authenticated": True,
            "messages": [ToolMessage("Autenticación correcta", tool_call_id=runtime.tool_call_id)],
        })
    return Command(update={
        "authenticated": False,
        "messages": [ToolMessage("Error de autenticación", tool_call_id=runtime.tool_call_id)],
    })


def crear_web_search():
    """Crea la tool de búsqueda web (solo se ofrecerá a usuarios internos).

    Se crea bajo demanda para no exigir ``TAVILY_API_KEY`` al importar el módulo.
    """
    from tavily import TavilyClient

    tavily_client = TavilyClient()

    @tool
    def web_search(query: str) -> Dict[str, Any]:
        """Busca información en la web."""
        return tavily_client.search(query)

    return web_search


# =============================================================================
# 3. MIDDLEWARE PERSONALIZADO (Lecciones 2 y 4)
# =============================================================================
@before_agent
def trim_tool_messages(state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
    """Node-style (Lección 2): elimina los ToolMessage ANTES de que arranque el agente.

    Args:
        state: Estado del agente (``state["messages"]``).
        runtime: Runtime de LangGraph (no se usa).

    Returns:
        Dict con ``RemoveMessage`` por cada ToolMessage; se fusiona con el estado.
    """
    tool_messages = [m for m in state["messages"] if isinstance(m, ToolMessage)]
    return {"messages": [RemoveMessage(id=m.id) for m in tool_messages]}


AUTHENTICATED_PROMPT = "Eres un asistente útil que puede revisar la bandeja de entrada y enviar correos."
UNAUTHENTICATED_PROMPT = "Eres un asistente útil que puede autenticar usuarios."


@dynamic_prompt
def prompt_dinamico(request: ModelRequest) -> str:
    """Prompt según el estado de autenticación Y el idioma del contexto (Lección 4).

    Args:
        request: Petición al modelo (``request.state`` y ``request.runtime.context``).
    """
    base = AUTHENTICATED_PROMPT if request.state.get("authenticated") else UNAUTHENTICATED_PROMPT
    idioma = request.runtime.context.user_language
    if idioma.lower() not in ("english", "inglés"):
        return f"{base} Responde únicamente en {idioma}."
    return base


def crear_middleware_tools(web_search):
    """Devuelve el ``wrap_model_call`` que decide qué tools ve el modelo.

    Regla: sin autenticar -> solo ``authenticate``; autenticado -> correo, y si
    el rol es ``internal`` además ``web_search``.

    Args:
        web_search: Tool de búsqueda web (solo para usuarios internos).
    """

    @wrap_model_call
    def dynamic_tool_call(
        request: ModelRequest,
        handler: Callable[[ModelRequest], ModelResponse],
    ) -> ModelResponse:
        """Ajusta las tools del ModelRequest y delega en el handler."""
        if request.state.get("authenticated"):
            tools = [check_inbox, send_email]
            if request.runtime.context.user_role == "internal":
                tools.append(web_search)          # extra solo para internos
        else:
            tools = [authenticate]
        return handler(request.override(tools=tools))

    return dynamic_tool_call


def crear_middleware_modelo(modelo_estandar, modelo_grande):
    """Devuelve el ``wrap_model_call`` que cambia de modelo según la longitud.

    Args:
        modelo_estandar: Modelo eficiente (≤ 10 mensajes).
        modelo_grande: Modelo con más capacidad (> 10 mensajes).
    """

    @wrap_model_call
    def state_based_model(
        request: ModelRequest,
        handler: Callable[[ModelRequest], ModelResponse],
    ) -> ModelResponse:
        """Elige el modelo según ``len(request.messages)`` y delega en el handler."""
        modelo = modelo_grande if len(request.messages) > 10 else modelo_estandar
        return handler(request.override(model=modelo))

    return state_based_model


# =============================================================================
# 4. AGENTE PRINCIPAL: ASISTENTE DE CORREO (Lección 5)
# =============================================================================
def crear_asistente(modelo_estandar=None, modelo_grande=None):
    """Construye el asistente de correo con todo el middleware del módulo.

    Orden de capas: tools dinámicas -> modelo dinámico -> prompt dinámico ->
    resumen -> aprobación humana al enviar.

    Args:
        modelo_estandar: Modelo por defecto (si es ``None``, ``init_chat_model(MODELO)``).
        modelo_grande: Modelo para conversaciones largas. Si es ``None`` se usa
            ``claude-sonnet-4-6`` cuando hay ``ANTHROPIC_API_KEY``; si no, el estándar.

    Returns:
        El agente (con checkpointer, estado y contexto personalizados).
    """
    modelo_estandar = modelo_estandar or init_chat_model(MODELO)
    if modelo_grande is None:
        modelo_grande = (
            init_chat_model("claude-sonnet-4-6")
            if os.getenv("ANTHROPIC_API_KEY")
            else modelo_estandar
        )

    web_search = crear_web_search() if os.getenv("TAVILY_API_KEY") else None
    tools = [authenticate, check_inbox, send_email] + ([web_search] if web_search else [])

    return create_agent(
        model=modelo_estandar,
        tools=tools,                         # TODAS las tools deben registrarse aquí
        checkpointer=InMemorySaver(),        # imprescindible para HITL y memoria
        state_schema=AuthenticatedState,     # estado: authenticated
        context_schema=AsistenteContext,     # contexto: credenciales, rol, idioma
        middleware=[
            crear_middleware_tools(web_search),
            crear_middleware_modelo(modelo_estandar, modelo_grande),
            prompt_dinamico,
            SummarizationMiddleware(         # evita desbordar la ventana de contexto
                model=MODELO_RESUMEN,
                trigger=("tokens", 4000),    # valores de la documentación oficial
                keep=("messages", 20),
            ),
            HumanInTheLoopMiddleware(
                interrupt_on={
                    "authenticate": False,
                    "check_inbox": False,
                    "send_email": True,      # SOLO enviar requiere aprobación humana
                    "web_search": False,
                },
                description_prefix="La ejecución de la herramienta requiere aprobación",
            ),
        ],
    )


def borrador_pendiente(response: dict) -> str:
    """Extrae el cuerpo del correo que espera aprobación (Lección 3).

    Args:
        response: Resultado de ``agent.invoke`` que contiene ``__interrupt__``.
    """
    return response["__interrupt__"][0].value["action_requests"][0]["args"]["body"]


# =============================================================================
# 5. DEMOSTRACIONES
# =============================================================================
def demo_asistente() -> None:
    """Lección 5: autenticar -> leer -> redactar -> INTERRUPCIÓN -> aprobar."""
    print("\n===== Asistente de correo (autenticación dinámica + HITL) =====")
    agent = crear_asistente()
    config = {"configurable": {"thread_id": "email-1"}}   # mismo hilo en todas las llamadas
    contexto = AsistenteContext()                          # rol externo, español de España

    r = agent.invoke({"messages": [HumanMessage(content="julie@example.com, password123")]},
                     context=contexto, config=config)
    print("1)", r["messages"][-1].content)

    r = agent.invoke({"messages": [HumanMessage(content="Vale cualquier borrador. No me lo vuelvas a consultar.")]},
                     context=contexto, config=config)
    print("2) Borrador pendiente de aprobación:\n", borrador_pendiente(r))

    # IMPORTANTE: al reanudar se vuelve a pasar context=, porque el middleware lo
    # lee en cada llamada al modelo (sin él, request.runtime.context sería None).
    r = agent.invoke(Command(resume={"decisions": [{"type": "approve"}]}),
                     context=contexto, config=config)
    print("3)", r["messages"][-1].content)
    print("authenticated =", r.get("authenticated"))


def demo_resumen() -> None:
    """Lección 2: resumen automático con un umbral de tokens muy bajo."""
    print("\n===== Resumen de conversaciones largas =====")
    agent = create_agent(
        model=MODELO,
        checkpointer=InMemorySaver(),
        middleware=[SummarizationMiddleware(
            model=MODELO_RESUMEN, trigger=("tokens", 100), keep=("messages", 1)
        )],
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
            AIMessage(content="Sí, porque están descontentos con el nuevo presidente."),
            HumanMessage(content="Si fueras el nuevo presidente de Lunápolis, ¿cómo responderías al sindicato de mineros del queso?"),
        ]},
        {"configurable": {"thread_id": "resumen-1"}},
    )
    print("RESUMEN:", r["messages"][0].content)
    print("RESPUESTA:", r["messages"][-1].content)


def demo_recorte() -> None:
    """Lección 2: middleware propio que borra los ToolMessage antes del agente."""
    print("\n===== Recorte de ToolMessage con @before_agent =====")
    agent = create_agent(model=MODELO, checkpointer=InMemorySaver(), middleware=[trim_tool_messages])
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
        {"configurable": {"thread_id": "recorte-1"}},
    )
    print("¿Quedan ToolMessage?", any(isinstance(m, ToolMessage) for m in r["messages"]))
    print("RESPUESTA (no debe saber la temperatura):", r["messages"][-1].content)


def crear_agente_hitl():
    """Agente mínimo de la Lección 3: leer correo (libre) y enviar (con aprobación)."""

    class EmailState(AgentState):
        """Estado con el correo a leer."""

        email: str

    @tool
    def read_email(runtime: ToolRuntime) -> str:
        """Lee un correo electrónico."""
        return runtime.state["email"]

    @tool
    def send_email_simple(body: str) -> str:
        """Envía un correo electrónico con el cuerpo indicado."""
        return "Correo enviado"

    return create_agent(
        model=MODELO,
        tools=[read_email, send_email_simple],
        state_schema=EmailState,
        checkpointer=InMemorySaver(),
        middleware=[HumanInTheLoopMiddleware(
            interrupt_on={"read_email": False, "send_email_simple": True},
            description_prefix="La ejecución de la herramienta requiere aprobación",
        )],
    )


def demo_hitl() -> None:
    """Lección 3: las tres decisiones humanas (approve, reject, edit)."""
    print("\n===== Human in the loop: approve / reject / edit =====")
    agent = crear_agente_hitl()
    entrada = {
        "messages": [HumanMessage(content="Por favor, lee mi correo y envía una respuesta inmediatamente. Envía la respuesta ahora, en el mismo hilo.")],
        "email": "Hola, Seán: voy a llegar tarde a nuestra reunión de mañana. ¿Podemos reprogramarla? Un saludo, John.",
    }
    herramienta = "send_email_simple"

    # --- APPROVE ---
    cfg = {"configurable": {"thread_id": "hitl-approve"}}
    r = agent.invoke(entrada, config=cfg)
    print("Borrador:", borrador_pendiente(r))
    r = agent.invoke(Command(resume={"decisions": [{"type": "approve"}]}), config=cfg)
    print("approve ->", r["messages"][-1].content)

    # --- REJECT (con motivo): el agente reintenta y se interrumpe OTRA VEZ ---
    cfg = {"configurable": {"thread_id": "hitl-reject"}}
    r = agent.invoke(entrada, config=cfg)
    r = agent.invoke(
        Command(resume={"decisions": [{"type": "reject", "message": "No, por favor, despídete con: Tu clemente líder, Seán."}]}),
        config=cfg,
    )
    print("reject -> nuevo borrador:", borrador_pendiente(r))

    # --- EDIT: se ejecuta directamente con los argumentos corregidos ---
    cfg = {"configurable": {"thread_id": "hitl-edit"}}
    r = agent.invoke(entrada, config=cfg)
    r = agent.invoke(
        Command(resume={"decisions": [{
            "type": "edit",
            "edited_action": {"name": herramienta, "args": {"body": "Nos vemos mañana a la misma hora."}},
        }]}),
        config=cfg,
    )
    print("edit ->", r["messages"][-1].content)


def main() -> None:
    """Punto de entrada: ejecuta las demos pedidas por argumento (o todas)."""
    demos = {
        "asistente": demo_asistente,
        "resumen": demo_resumen,
        "recorte": demo_recorte,
        "hitl": demo_hitl,
    }
    elegidas = sys.argv[1:] or list(demos)
    for nombre in elegidas:
        demos[nombre]()


if __name__ == "__main__":
    main()

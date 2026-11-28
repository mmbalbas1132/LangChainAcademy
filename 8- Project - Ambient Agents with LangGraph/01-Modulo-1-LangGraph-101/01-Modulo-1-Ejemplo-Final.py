"""
EJEMPLO FINAL DEL MÓDULO 1 · LangGraph 101 con un asistente que redacta correos
================================================================================

Un único programa que reúne TODO lo explicado en el Módulo 1 de «Project: Ambient
Agents with LangGraph»:

    Lección 1 · Agentes ambientales y *tool calling*
        ``demo_modelo``         ``init_chat_model`` e ``invoke`` (mensaje de salida y metadatos).
        ``demo_herramientas``   ``@tool``, ``bind_tools(tool_choice, parallel_tool_calls)`` y
                                ejecución independiente de la herramienta con los argumentos.
    Lección 2 · Workflows frente a agentes con LangGraph
        ``demo_workflow``       ``StateGraph`` con un solo nodo (``TypedDict``, nodos y aristas).
        ``demo_bucle``          Agente «a mano»: ``MessagesState``, arista condicional y bucle.
        ``demo_agente``         Agente prediseñado (``create_agent``; en el vídeo, ``create_react_agent``).
    Lección 3 · Persistencia e interrupciones
        ``demo_persistencia``   *Checkpointer* + ``thread_id`` + ``get_state``.
        ``demo_interrupcion``   ``interrupt`` + ``Command(resume=...)`` con ``stream_mode="updates"``.
    Lección 4 · Despliegue local y Studio
        ``app``                 Grafo de nivel de módulo, listo para ``langgraph dev`` (ver la guía).

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY``. Opcional: ``LANGSMITH_*``.
* Paquetes: langchain, langchain-openai, langgraph, python-dotenv (ver ``requirements.txt``).
* Todas las demos llaman al modelo salvo ``interrupcion``, que no lo necesita.

Cambiar de modelo
-----------------
El modelo se define en UNA línea (``MODELO``). El curso usa ``openai:gpt-4.1``. Alternativa DeepSeek
(requiere ``pip install langchain-deepseek`` y ``DEEPSEEK_API_KEY``)::

    init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)

Límites: ``tool_choice="any"`` (llamada forzada a herramientas) y la salida estructurada pueden
comportarse distinto con DeepSeek; no se ha probado. Las trazas de LangSmith no cambian de proveedor.

Uso
---
    python 01-Modulo-1-Ejemplo-Final.py                      # todas las demos
    python 01-Modulo-1-Ejemplo-Final.py modelo herramientas  # solo esas demos
    # demos: modelo | herramientas | workflow | bucle | agente | persistencia | interrupcion
"""

import sys
import uuid
from functools import lru_cache
from typing import Any, Dict, List, Literal, TypedDict

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.types import Command, interrupt

load_dotenv()  # OPENAI_API_KEY, LANGSMITH_*… (busca el .env hacia arriba desde este archivo)

# En Windows la consola puede no admitir los emojis o símbolos que a veces
# devuelve el modelo: forzamos UTF-8 (y sustituimos lo imposible) para no fallar.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# =============================================================================
# 0. CONFIGURACIÓN DEL MODELO (una sola línea que cambiar)
# =============================================================================
MODELO = "openai:gpt-4.1"   # el del curso; alternativa: "deepseek:deepseek-chat" (ver cabecera)

# Petición de ejemplo que se reutiliza en varias demos.
PETICION_JEFE = "Redacta una respuesta a mi jefe (jefe@empresa.com) sobre la reunión de mañana."
PETICION_INTERRUPT = "Redacta una respuesta a mi jefe (jefe@empresa.com) confirmando que quiero asistir a Interrupt."


@lru_cache(maxsize=1)
def obtener_modelo():
    """Crea (una sola vez) el modelo de chat del curso.

    Se crea de forma perezosa para poder importar este archivo (por ejemplo desde
    ``langgraph dev``) sin que haga falta una clave de API hasta la primera llamada.

    Returns:
        Un modelo de chat de LangChain con temperatura 0.
    """
    return init_chat_model(MODELO, temperature=0)


# =============================================================================
# 1. HERRAMIENTA (Lección 1)
# =============================================================================
@tool
def write_email(to: str, subject: str, content: str) -> str:
    """Redacta y envía un correo electrónico.

    Args:
        to: Dirección del destinatario.
        subject: Asunto del correo.
        content: Cuerpo del correo.

    Returns:
        Un texto de confirmación (en una aplicación real se llamaría a la API de correo).
    """
    # Respuesta simulada: aquí iría la llamada a Gmail u otra API de correo.
    return f"Correo enviado a {to} con asunto «{subject}» y contenido: {content}"


def modelo_con_herramientas():
    """Devuelve el modelo con ``write_email`` enlazada y llamada forzada a herramientas.

    ``tool_choice="any"`` obliga a llamar a alguna herramienta; ``parallel_tool_calls=False``
    limita a una llamada por turno (Lección 1).
    """
    return obtener_modelo().bind_tools([write_email], tool_choice="any", parallel_tool_calls=False)


# =============================================================================
# 2. DEMOS DE LA LECCIÓN 1
# =============================================================================
def demo_modelo() -> None:
    """Lección 1: ``init_chat_model`` + ``invoke`` y qué contiene el mensaje de salida."""
    print("\n===== Lección 1 · Modelo de chat =====")
    resultado = obtener_modelo().invoke("¿Qué es un agente? Responde en español de España, en una frase.")
    print("Tipo de salida :", type(resultado).__name__)
    print("Contenido      :", resultado.content)
    print("Metadatos      :", list(resultado.response_metadata))


def demo_herramientas() -> None:
    """Lección 1: la herramienta se describe sola, el modelo propone argumentos y la herramienta se ejecuta aparte."""
    print("\n===== Lección 1 · Tool calling =====")
    print("Argumentos inferidos de la firma:", list(write_email.args))
    print("Descripción (docstring)         :", write_email.description.splitlines()[0])

    salida = modelo_con_herramientas().invoke(PETICION_JEFE)
    llamada = salida.tool_calls[0]
    print("El modelo propone la llamada     :", llamada["name"], llamada["args"])

    # El modelo SOLO produce una salida estructurada; la herramienta se ejecuta de forma independiente.
    print("Resultado de ejecutar la herramienta:", write_email.invoke(llamada["args"]))


# =============================================================================
# 3. LECCIÓN 2 · WORKFLOW Y AGENTES CON LANGGRAPH
# =============================================================================
class EstadoWorkflow(TypedDict):
    """Estado del workflow más simple: una petición de entrada y un correo de salida."""

    request: str
    email: str


def nodo_escribir_correo(state: EstadoWorkflow) -> Dict[str, str]:
    """Nodo único: el modelo propone los argumentos y se ejecuta ``write_email``.

    Args:
        state: Estado actual (se lee ``request``).

    Returns:
        Actualización del estado: ``email`` se SOBRESCRIBE (comportamiento por defecto).
    """
    salida = modelo_con_herramientas().invoke(state["request"])
    return {"email": write_email.invoke(salida.tool_calls[0]["args"])}


def construir_workflow():
    """Construye y compila el workflow START -> nodo -> END (control explícito, sin bucle)."""
    flujo = StateGraph(EstadoWorkflow)
    flujo.add_node("write_email_node", nodo_escribir_correo)
    flujo.add_edge(START, "write_email_node")
    flujo.add_edge("write_email_node", END)
    return flujo.compile()


def llamar_llm(state: MessagesState) -> Dict[str, List[Any]]:
    """Nodo ``call_llm``: ejecuta el modelo con herramientas sobre los mensajes acumulados."""
    salida = modelo_con_herramientas().invoke(state["messages"])
    return {"messages": [salida]}  # MessagesState AÑADE el mensaje (no sobrescribe)


def ejecutar_herramienta(state: MessagesState) -> Dict[str, List[Dict[str, Any]]]:
    """Nodo ``run_tool``: ejecuta cada llamada a herramienta del último mensaje."""
    resultado = []
    for llamada in state["messages"][-1].tool_calls:
        observacion = write_email.invoke(llamada["args"])
        resultado.append({"role": "tool", "content": observacion, "tool_call_id": llamada["id"]})
    return {"messages": resultado}


def debe_continuar(state: MessagesState) -> Literal["run_tool", "__end__"]:
    """Arista condicional: devuelve el NOMBRE del siguiente nodo (los nodos devuelven actualizaciones).

    Returns:
        ``"run_tool"`` si el último mensaje pide una herramienta; ``END`` si no.
    """
    if state["messages"][-1].tool_calls:
        return "run_tool"
    return END


def construir_agente_manual():
    """Construye el grafo con nodo LLM, nodo de herramientas y arista condicional (Lección 2)."""
    flujo = StateGraph(MessagesState)
    flujo.add_node("call_llm", llamar_llm)
    flujo.add_node("run_tool", ejecutar_herramienta)
    flujo.add_edge(START, "call_llm")
    flujo.add_conditional_edges("call_llm", debe_continuar, {"run_tool": "run_tool", END: END})
    flujo.add_edge("run_tool", END)  # aquí terminamos tras ejecutar la herramienta (como en el vídeo)
    return flujo.compile()


# Grafo de nivel de módulo: es el que expondría ``langgraph dev`` (Lección 4).
# Se compila SIN checkpointer: la plataforma lo suministra (Módulo 6).
app = construir_agente_manual()


def demo_workflow() -> None:
    """Lección 2: un workflow de un solo nodo (la ruta es fija y se puede dibujar de antemano)."""
    print("\n===== Lección 2 · Workflow con StateGraph =====")
    resultado = construir_workflow().invoke({"request": PETICION_JEFE})
    print("Estado final:", resultado)


def demo_bucle() -> None:
    """Lección 2: agente construido nodo a nodo, con arista condicional y ``MessagesState``."""
    print("\n===== Lección 2 · Agente a mano (call_llm / run_tool) =====")
    resultado = app.invoke({"messages": [{"role": "user", "content": PETICION_INTERRUPT}]})
    for mensaje in resultado["messages"]:
        mensaje.pretty_print()
    print("\nGrafo en formato Mermaid (pégalo en mermaid.live si quieres verlo):")
    print(app.get_graph().draw_mermaid())


PROMPT_AGENTE = "Responde a la petición del usuario usando las herramientas disponibles. Escribe en español de España."


def demo_agente() -> None:
    """Lección 2: el agente prediseñado repite el bucle modelo -> herramienta -> modelo hasta terminar.

    En el vídeo se usa ``langgraph.prebuilt.create_react_agent`` (hoy obsoleto); ``create_agent``
    de ``langchain.agents`` es su sustituto y recibe el prompt en ``system_prompt``.
    """
    print("\n===== Lección 2 · Agente prediseñado =====")
    agente = create_agent(model=obtener_modelo(), tools=[write_email], system_prompt=PROMPT_AGENTE)
    resultado = agente.invoke({"messages": [{"role": "user", "content": PETICION_INTERRUPT}]})
    for mensaje in resultado["messages"]:
        mensaje.pretty_print()  # tras la herramienta, el modelo ve el resultado y cierra con un texto


# =============================================================================
# 4. LECCIÓN 3 · PERSISTENCIA E INTERRUPCIONES
# =============================================================================
def demo_persistencia() -> None:
    """Lección 3: con un checkpointer y un ``thread_id`` el agente recuerda la conversación."""
    print("\n===== Lección 3 · Persistencia (checkpointer + thread_id) =====")
    agente = create_agent(
        model=obtener_modelo(), tools=[write_email], system_prompt=PROMPT_AGENTE, checkpointer=InMemorySaver()
    )
    config = {"configurable": {"thread_id": "1"}}  # agrupa los checkpoints de una conversación

    agente.invoke({"messages": [{"role": "user", "content": "¿Qué buenas prácticas hay para escribir correos?"}]}, config)
    estado = agente.get_state(config)  # última instantánea del hilo
    print("Mensajes tras el primer turno:", len(estado.values["messages"]))

    agente.invoke({"messages": [{"role": "user", "content": "Vale, redáctalo para mi jefe (jefe@empresa.com) y envíalo."}]}, config)
    estado = agente.get_state(config)
    print("Mensajes tras el segundo turno:", len(estado.values["messages"]), "(el primero sigue en el hilo)")


class EstadoInterrupcion(TypedDict):
    """Estado del grafo de ejemplo con intervención humana."""

    input: str
    user_feedback: str


def paso_1(state: EstadoInterrupcion) -> None:
    """Primer paso: solo deja constancia en pantalla."""
    print("---Paso 1---")


def feedback_humano(state: EstadoInterrupcion) -> Dict[str, str]:
    """Pausa el grafo con ``interrupt`` y devuelve lo que el humano envíe al reanudar.

    El valor que pasas a ``interrupt`` es la carga útil que verá el usuario (en el Módulo 4,
    Agent Inbox). Lo que se pase a ``Command(resume=...)`` es lo que devuelve ``interrupt``.
    """
    print("---Feedback humano---")
    feedback = interrupt("Por favor, escribe tu feedback:")
    return {"user_feedback": feedback}


def paso_3(state: EstadoInterrupcion) -> None:
    """Tercer paso: se ejecuta cuando el humano ya ha respondido."""
    print("---Paso 3---")


def construir_grafo_interrupcion():
    """Compila el grafo paso_1 -> feedback_humano -> paso_3 con un checkpointer (obligatorio para interrumpir)."""
    constructor = StateGraph(EstadoInterrupcion)
    constructor.add_node("step_1", paso_1)
    constructor.add_node("human_feedback", feedback_humano)
    constructor.add_node("step_3", paso_3)
    constructor.add_edge(START, "step_1")
    constructor.add_edge("step_1", "human_feedback")
    constructor.add_edge("human_feedback", "step_3")
    constructor.add_edge("step_3", END)
    return constructor.compile(checkpointer=InMemorySaver())


def demo_interrupcion() -> None:
    """Lección 3: ejecutar hasta la interrupción y reanudar con ``Command(resume=...)``."""
    print("\n===== Lección 3 · Interrupción y reanudación =====")
    grafo = construir_grafo_interrupcion()
    hilo = {"configurable": {"thread_id": str(uuid.uuid4())}}

    for evento in grafo.stream({"input": "hola mundo"}, hilo, stream_mode="updates"):
        print(evento, "\n")  # la última emisión trae la clave ``__interrupt__``

    for evento in grafo.stream(Command(resume="¡ve al paso 3!"), hilo, stream_mode="updates"):
        print(evento, "\n")
    print("Estado final:", grafo.get_state(hilo).values)


# =============================================================================
# 5. PUNTO DE ENTRADA
# =============================================================================
DEMOS = {
    "modelo": demo_modelo,
    "herramientas": demo_herramientas,
    "workflow": demo_workflow,
    "bucle": demo_bucle,
    "agente": demo_agente,
    "persistencia": demo_persistencia,
    "interrupcion": demo_interrupcion,
}


def main() -> None:
    """Ejecuta las demos pedidas por argumento (o todas si no se pasa ninguna)."""
    elegidas = sys.argv[1:] or list(DEMOS)
    for nombre in elegidas:
        if nombre not in DEMOS:
            print(f"Demo desconocida: {nombre!r}. Disponibles: {', '.join(DEMOS)}")
            sys.exit(2)
        DEMOS[nombre]()


if __name__ == "__main__":
    main()

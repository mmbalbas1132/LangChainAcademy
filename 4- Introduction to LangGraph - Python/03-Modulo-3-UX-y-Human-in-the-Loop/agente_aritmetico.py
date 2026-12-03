"""
Agente aritmético compartido del Módulo 3
=========================================

Módulo auxiliar (NO se ejecuta por sí solo). Es el agente ReAct del Módulo 1
(suma, multiplica, divide), preparado para las interrupciones de este módulo.
Lo importan ``L1b``, ``L2``, ``L3a``, ``L3b``, ``L5a`` y ``L5b`` con
``from agente_aritmetico import construir_agente``. Studio sirve su variable
``graph`` (ver ``langgraph.json``).

Grafo normal (``con_feedback=False``)::

    START → assistant ──(¿tool_calls?)──► tools → assistant …
                      └────── no ──────► END

Grafo con feedback (``con_feedback=True``, Lección 3)::

    START → human_feedback → assistant ──► tools → human_feedback …
                                       └─► END

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
"""

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import SystemMessage
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

load_dotenv()  # busca el .env subiendo carpetas desde este archivo


# --- Herramientas: funciones normales; el modelo lee nombre, tipos y docstring ---
def multiply(a: int, b: int) -> int:
    """Multiplica a por b.

    Args:
        a: primer entero
        b: segundo entero
    """
    return a * b


def add(a: int, b: int) -> int:
    """Suma a y b.

    Args:
        a: primer entero
        b: segundo entero
    """
    return a + b


def divide(a: int, b: int) -> float:
    """Divide a entre b.

    Args:
        a: primer entero
        b: segundo entero
    """
    return a / b


HERRAMIENTAS = [add, multiply, divide]

# "deepseek-chat" basta: LangChain deduce el proveedor (DeepSeek) por el nombre.
llm = init_chat_model(model="deepseek-chat", temperature=0)
llm_con_herramientas = llm.bind_tools(HERRAMIENTAS)

sys_msg = SystemMessage(
    content="Eres un asistente útil encargado de realizar operaciones aritméticas "
    "con un conjunto de entradas. Responde en español de España."
)


def assistant(state: MessagesState) -> dict:
    """Nodo asistente: el modelo decide si llamar a una herramienta o responder."""
    return {"messages": [llm_con_herramientas.invoke([sys_msg] + state["messages"])]}


def human_feedback(state: MessagesState) -> None:
    """Nodo VACÍO (no hace nada). Solo existe para poder detenerse ANTES de él
    e inyectar el feedback del usuario «como si» lo hubiera escrito este nodo."""


def construir_agente(checkpointer=None, interrupt_before=None, con_feedback: bool = False):
    """Construye y compila el agente.

    Args:
        checkpointer: p. ej. ``MemorySaver()``. IMPRESCINDIBLE para interrumpir y
            reanudar, porque el estado debe guardarse mientras el grafo espera.
            ``None`` para Studio, que pone su propia persistencia.
        interrupt_before: lista de nodos ANTES de los cuales se detiene el grafo
            (breakpoints estáticos, Lección 2).
        con_feedback: añade el nodo ``human_feedback`` (Lección 3).
    """
    builder = StateGraph(MessagesState)
    builder.add_node("assistant", assistant)
    builder.add_node("tools", ToolNode(HERRAMIENTAS))
    if con_feedback:
        builder.add_node("human_feedback", human_feedback)
        builder.add_edge(START, "human_feedback")
        builder.add_edge("human_feedback", "assistant")
        builder.add_edge("tools", "human_feedback")
    else:
        builder.add_edge(START, "assistant")
        builder.add_edge("tools", "assistant")
    # Si el asistente pidió una herramienta → "tools"; si no → END.
    builder.add_conditional_edges("assistant", tools_condition)
    return builder.compile(checkpointer=checkpointer, interrupt_before=interrupt_before)


def ejecutar(grafo, entrada, config: dict) -> None:
    """Hace streaming en modo ``values`` e imprime el último mensaje de cada paso.

    Args:
        grafo: grafo compilado con checkpointer.
        entrada: diccionario de entrada, o ``None`` para REANUDAR desde el checkpoint actual.
        config: configuración con el ``thread_id`` (o con un ``checkpoint_id``, Lección 5).
    """
    for evento in grafo.stream(entrada, config, stream_mode="values"):
        evento["messages"][-1].pretty_print()


# Variable para Studio (langgraph.json): sin checkpointer, lo aporta el servidor.
graph = construir_agente()

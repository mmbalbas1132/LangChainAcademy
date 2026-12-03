"""
LECCIÓN 7 · Agente con memoria (``MemorySaver`` + ``thread_id``)
================================================================

Qué enseña este script
----------------------
* Un **checkpointer** guarda una instantánea del estado al terminar cada paso del
  grafo. ``MemorySaver`` la guarda en memoria (se pierde al cerrar el programa).
* Se activa al compilar: ``builder.compile(checkpointer=MemorySaver())``.
* Cada conversación es un **hilo** (``thread_id``), que se pasa en la configuración:
  ``{"configurable": {"thread_id": "1"}}``.
  - Mismo ``thread_id`` → el grafo recupera los mensajes anteriores y los amplía.
  - Distinto ``thread_id`` → conversación nueva, sin nada en común.
* ``graph.get_state(config)`` devuelve la última instantánea del hilo.

Es el mismo agente de la Lección 6; solo cambia la línea de ``compile``.

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
Uso:  python L7-Agente-con-Memoria.py
"""

import sys

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from herramientas_presupuesto import TOOLS

load_dotenv()

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

llm = init_chat_model(model="deepseek-chat", temperature=0)
llm_con_herramientas = llm.bind_tools(TOOLS)

INSTRUCCIONES = SystemMessage(
    content=(
        "Eres un asistente útil encargado de hacer cálculos aritméticos para presupuestos. "
        "Usa siempre las herramientas disponibles, de una en una, y responde en español de España."
    )
)


def assistant(state: MessagesState) -> dict:
    return {"messages": [llm_con_herramientas.invoke([INSTRUCCIONES] + state["messages"])]}


builder = StateGraph(MessagesState)
builder.add_node("assistant", assistant)
builder.add_node("tools", ToolNode(TOOLS))
builder.add_edge(START, "assistant")
builder.add_conditional_edges("assistant", tools_condition)
builder.add_edge("tools", "assistant")

# ← La novedad: el checkpointer. (En Studio NO hace falta: el servidor pone el suyo.)
graph = builder.compile(checkpointer=MemorySaver())


def preguntar(texto: str, config: dict) -> None:
    """Envía un mensaje al agente en el hilo indicado e imprime la respuesta final."""
    resultado = graph.invoke({"messages": [HumanMessage(content=texto)]}, config)
    print(f"[hilo {config['configurable']['thread_id']}] > {texto}")
    resultado["messages"][-1].pretty_print()


def main() -> None:
    hilo_1 = {"configurable": {"thread_id": "1"}}
    hilo_2 = {"configurable": {"thread_id": "2"}}

    # 1) Primera pregunta en el hilo 1.
    preguntar("Suma 3 y 4.", hilo_1)

    # 2) Mismo hilo: «eso» se refiere al 7 anterior, porque el historial se recupera.
    preguntar("Multiplica eso por 2.", hilo_1)

    # 3) Hilo distinto: conversación independiente, no sabe nada del 7.
    preguntar("Multiplica eso por 2.", hilo_2)

    # 4) Inspeccionar lo que guardó el checkpointer para el hilo 1.
    instantanea = graph.get_state(hilo_1)
    print(f"\nHilo 1 → mensajes guardados: {len(instantanea.values['messages'])}; "
          f"siguiente nodo: {instantanea.next or 'ninguno (terminó)'}")


if __name__ == "__main__":
    main()

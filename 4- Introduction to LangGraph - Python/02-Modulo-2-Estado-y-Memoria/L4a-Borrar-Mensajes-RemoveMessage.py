"""
LECCIÓN 4 (a) · Trim and Filter: borrar mensajes del estado con ``RemoveMessage``
================================================================================

Qué enseña este script
----------------------
* Las conversaciones largas cuestan más tokens, más latencia y pueden superar el
  límite de contexto del modelo. Hay que reducir lo que se le envía.
* Primera opción: **borrar de verdad** los mensajes antiguos del estado.
  Un nodo ``filter`` devuelve ``RemoveMessage(id=...)`` para todos salvo los dos
  últimos, y el reductor ``add_messages`` los elimina.
* Grafo: ``START → filter → chat_model → END``.

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
Uso:  python L4a-Borrar-Mensajes-RemoveMessage.py
"""

import sys

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import AIMessage, HumanMessage, RemoveMessage
from langgraph.graph import END, START, MessagesState, StateGraph

load_dotenv()  # busca el .env subiendo carpetas desde este script

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# "deepseek-chat" basta: LangChain deduce el proveedor (DeepSeek) por el nombre.
llm = init_chat_model(model="deepseek-chat", temperature=0)


# Nodo 1: marca para borrar todos los mensajes menos los dos últimos.
def filter_messages(state: MessagesState) -> dict:
    return {"messages": [RemoveMessage(id=m.id) for m in state["messages"][:-2]]}


# Nodo 2: llama al modelo con lo que queda en el estado.
def chat_model(state: MessagesState) -> dict:
    return {"messages": [llm.invoke(state["messages"])]}


builder = StateGraph(MessagesState)
builder.add_node("filter", filter_messages)
builder.add_node("chat_model", chat_model)
builder.add_edge(START, "filter")
builder.add_edge("filter", "chat_model")
builder.add_edge("chat_model", END)
graph = builder.compile()


def main() -> None:
    # Conversación con un preámbulo inútil al principio. Los id permiten borrarlos.
    mensajes = [
        AIMessage("Hola.", name="Tutor", id="1"),
        HumanMessage("Hola.", name="Manuel", id="2"),
        AIMessage("¿Dices que estabas investigando mamíferos marinos?", name="Tutor", id="3"),
        HumanMessage("Sí, conozco las ballenas. ¿Qué otros debería estudiar?", name="Manuel", id="4"),
    ]
    salida = graph.invoke({"messages": mensajes})

    # Quedan 3: los dos últimos originales + la respuesta del modelo.
    print(f"Mensajes en el estado final: {len(salida['messages'])}")
    for m in salida["messages"]:
        m.pretty_print()


if __name__ == "__main__":
    main()

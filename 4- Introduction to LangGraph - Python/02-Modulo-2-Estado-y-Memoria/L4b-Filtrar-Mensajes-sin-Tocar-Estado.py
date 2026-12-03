"""
LECCIÓN 4 (b) · Trim and Filter: filtrar lo que ve el modelo SIN tocar el estado
===============================================================================

Qué enseña este script
----------------------
* Segunda opción: no borrar nada del estado, solo pasarle al modelo un
  SUBCONJUNTO de los mensajes. Aquí, únicamente el último: ``state["messages"][-1:]``.
* Ventaja: el historial completo se conserva (para mostrarlo, auditarlo…).
* Inconveniente: el modelo pierde el contexto que no ve.

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
Uso:  python L4b-Filtrar-Mensajes-sin-Tocar-Estado.py
"""

import sys

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import AIMessage, HumanMessage
from langgraph.graph import END, START, MessagesState, StateGraph

load_dotenv()

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

llm = init_chat_model(model="deepseek-chat", temperature=0)


# El nodo filtra AL LLAMAR al modelo; el estado no se modifica.
def chat_model(state: MessagesState) -> dict:
    return {"messages": [llm.invoke(state["messages"][-1:])]}


builder = StateGraph(MessagesState)
builder.add_node("chat_model", chat_model)
builder.add_edge(START, "chat_model")
builder.add_edge("chat_model", END)
graph = builder.compile()


def main() -> None:
    mensajes = [
        AIMessage("Hola.", name="Tutor", id="1"),
        HumanMessage("Hola.", name="Manuel", id="2"),
        AIMessage("¿Dices que estabas investigando mamíferos marinos?", name="Tutor", id="3"),
        HumanMessage("Sí, conozco las ballenas. ¿Qué otros debería estudiar?", name="Manuel", id="4"),
        AIMessage("Te recomiendo los narvales.", name="Tutor", id="5"),
        HumanMessage("Cuéntame más sobre ellos.", name="Manuel", id="6"),
    ]
    salida = graph.invoke({"messages": mensajes})

    # El estado conserva los 6 originales + la respuesta, aunque el modelo solo vio 1.
    # Fíjate en que «ellos» queda ambiguo: el modelo no sabe que hablamos de narvales.
    print(f"Mensajes en el estado: {len(salida['messages'])}; el modelo solo vio 1.")
    salida["messages"][-1].pretty_print()


if __name__ == "__main__":
    main()

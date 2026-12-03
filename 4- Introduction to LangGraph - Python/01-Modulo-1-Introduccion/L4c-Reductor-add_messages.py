"""
LECCIÓN 4 (c) · Mensajes como estado: el reductor ``add_messages``
==================================================================

Qué enseña este script
----------------------
* Por defecto, cuando un nodo devuelve una clave, su valor SOBRESCRIBE al anterior.
  Para una conversación eso es un problema: perderíamos el historial.
* Un **reductor** indica cómo combinar el valor antiguo con el nuevo. Se declara con
  ``Annotated[tipo, reductor]``.
* ``add_messages`` es el reductor para mensajes: AÑADE los nuevos a la lista (y si
  llega un mensaje con un ``id`` ya existente, lo sustituye).
* ``MessagesState`` es el estado prediseñado con ``messages`` + ``add_messages``.

No usa ningún modelo: NO necesita clave de API.
Uso:  python L4c-Reductor-add_messages.py
"""

import sys
from typing import Annotated

from langchain_core.messages import AIMessage, AnyMessage, HumanMessage
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


# (a) Sin reductor: cada actualización SOBRESCRIBE la lista.
class EstadoSinReductor(TypedDict):
    messages: list[AnyMessage]


# (b) Con el reductor add_messages: cada actualización AÑADE a la lista.
class EstadoConReductor(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]


# (c) MessagesState equivale a (b). Se puede heredar para añadir más claves:
#     class MiEstado(MessagesState):
#         usuario: str


def nodo_responder(state) -> dict:
    """Nodo de prueba: devuelve UN mensaje nuevo (como haría un modelo)."""
    return {"messages": [AIMessage(content="Claro. ¿Qué te interesa en concreto?", name="Modelo")]}


def ejecutar_con(esquema, titulo: str) -> None:
    """Construye un grafo de un nodo con el esquema dado y muestra el resultado."""
    builder = StateGraph(esquema)
    builder.add_node("responder", nodo_responder)
    builder.add_edge(START, "responder")
    builder.add_edge("responder", END)
    grafo = builder.compile()

    entrada = {"messages": [HumanMessage(content="Busco información sobre biología marina.", name="Manuel")]}
    salida = grafo.invoke(entrada)
    print(f"\n{titulo}: {len(salida['messages'])} mensaje(s)")
    for m in salida["messages"]:
        print(f"  {type(m).__name__}: {m.content}")


def main() -> None:
    # 1) El reductor por separado: add_messages(lista_actual, nuevo) → lista combinada.
    inicial = [
        AIMessage(content="¡Hola! ¿En qué puedo ayudarte?", name="Modelo"),
        HumanMessage(content="Busco información sobre biología marina.", name="Manuel"),
    ]
    nuevo = AIMessage(content="Claro. ¿Qué te interesa en concreto?", name="Modelo")
    print("add_messages →", [m.content for m in add_messages(inicial, nuevo)])

    # 2) El mismo nodo dentro de un grafo, con y sin reductor.
    ejecutar_con(EstadoSinReductor, "Sin reductor (se pierde la pregunta)")
    ejecutar_con(EstadoConReductor, "Con add_messages (se conserva el historial)")
    ejecutar_con(MessagesState, "Con MessagesState (igual que el anterior)")


if __name__ == "__main__":
    main()

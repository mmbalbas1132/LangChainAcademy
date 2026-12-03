"""
LECCIÓN 3 (a) · Multiple Schemas: estado privado entre nodos
============================================================

Qué enseña este script
----------------------
* Un grafo tiene un estado **global** (el que se pasa al ``StateGraph``), pero los
  nodos pueden intercambiar claves de OTRO esquema: un **estado privado**.
* Basta con anotar el tipo de la entrada/salida del nodo con ese otro esquema.
* Las claves privadas no forman parte del estado global, así que NO aparecen en la
  salida de ``invoke``.

Grafo: ``START → node_1 → node_2 → END``
* ``node_1`` lee ``foo`` (global) y escribe ``baz`` (privado).
* ``node_2`` lee ``baz`` (privado) y escribe ``foo`` (global).

No usa ningún modelo: NO necesita clave de API.
Uso:  python L3a-Estado-Privado.py
"""

import sys

from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


class EstadoGeneral(TypedDict):
    """Estado global: lo que entra y sale del grafo."""

    foo: int


class EstadoPrivado(TypedDict):
    """Estado privado: solo lo intercambian los nodos."""

    baz: int


# La anotación de retorno (-> EstadoPrivado) le dice a LangGraph que «baz» existe.
def node_1(state: EstadoGeneral) -> EstadoPrivado:
    print("---Nodo 1--- foo =", state["foo"])
    return {"baz": state["foo"] + 1}


# La anotación de entrada (state: EstadoPrivado) hace que node_2 reciba «baz».
def node_2(state: EstadoPrivado) -> EstadoGeneral:
    print("---Nodo 2--- baz =", state["baz"])
    return {"foo": state["baz"] + 1}


builder = StateGraph(EstadoGeneral)
builder.add_node("node_1", node_1)
builder.add_node("node_2", node_2)
builder.add_edge(START, "node_1")
builder.add_edge("node_1", "node_2")
builder.add_edge("node_2", END)
graph = builder.compile()


def main() -> None:
    # foo=1 → baz=2 (privado) → foo=3. La salida solo trae «foo».
    print("Salida:", graph.invoke({"foo": 1}))


if __name__ == "__main__":
    main()

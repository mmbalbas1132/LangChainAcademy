"""
LECCIÓN 2 (a) · State Reducers: sobrescritura, ramas paralelas y ``operator.add``
================================================================================

Qué enseña este script
----------------------
* Por defecto, cuando un nodo devuelve una clave, su valor **sobrescribe** al anterior.
* Si DOS nodos que se ejecutan en el mismo paso (ramas paralelas) escriben la misma
  clave, LangGraph no sabe cuál elegir y lanza ``InvalidUpdateError``.
* Un **reductor** resuelve la ambigüedad: dice cómo combinar el valor actual con
  cada actualización. Se declara con ``Annotated[tipo, reductor]``.
  Con ``operator.add`` las listas se **concatenan**.

No usa ningún modelo: NO necesita clave de API.
Uso:  python L2a-Reductores-Sobrescritura-y-Ramas-Paralelas.py
"""

import operator
import sys
from typing import Annotated

from langgraph.errors import InvalidUpdateError
from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


# Sin reductor: cada actualización SOBRESCRIBE el valor.
class EstadoSobrescribe(TypedDict):
    foo: int


# Con operator.add: las listas que devuelve cada nodo se CONCATENAN.
class EstadoAcumula(TypedDict):
    foo: Annotated[list[int], operator.add]


def construir_ramas_paralelas(esquema, lista: bool):
    """Grafo node_1 → (node_2 ‖ node_3): los dos últimos escriben la MISMA clave.

    Args:
        esquema: esquema de estado con la clave ``foo``.
        lista: True si ``foo`` es una lista (cada nodo añade ``[último + 1]``).
    """

    def incrementar(state) -> dict:
        return {"foo": [state["foo"][-1] + 1]} if lista else {"foo": state["foo"] + 1}

    builder = StateGraph(esquema)
    for nombre in ("node_1", "node_2", "node_3"):
        builder.add_node(nombre, incrementar)
    builder.add_edge(START, "node_1")
    builder.add_edge("node_1", "node_2")  # node_2 y node_3 se ejecutan en el MISMO
    builder.add_edge("node_1", "node_3")  # superpaso, es decir, en paralelo
    builder.add_edge("node_2", END)
    builder.add_edge("node_3", END)
    return builder.compile()


def main() -> None:
    # 1) Un solo nodo sin reductor: foo pasa de 1 a 2 (sobrescritura).
    builder = StateGraph(EstadoSobrescribe)
    builder.add_node("node_1", lambda state: {"foo": state["foo"] + 1})
    builder.add_edge(START, "node_1")
    builder.add_edge("node_1", END)
    print("Sobrescritura:", builder.compile().invoke({"foo": 1}))

    # 2) Ramas paralelas SIN reductor: dos escrituras a la vez → error.
    try:
        construir_ramas_paralelas(EstadoSobrescribe, lista=False).invoke({"foo": 1})
    except InvalidUpdateError as error:
        print("InvalidUpdateError:", str(error).splitlines()[0])

    # 3) Ramas paralelas CON operator.add: se concatenan ambas escrituras.
    #    [1] → node_1 añade 2 → node_2 y node_3 añaden 3 cada uno → [1, 2, 3, 3]
    print("operator.add:", construir_ramas_paralelas(EstadoAcumula, lista=True).invoke({"foo": [1]}))


if __name__ == "__main__":
    main()

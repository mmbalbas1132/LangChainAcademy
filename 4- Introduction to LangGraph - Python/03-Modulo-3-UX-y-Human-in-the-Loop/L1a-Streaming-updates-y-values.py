"""
LECCIÓN 1 (a) · Streaming del estado: ``updates`` frente a ``values``
====================================================================

Qué enseña este script
----------------------
``graph.stream(entrada, stream_mode=...)`` emite algo después de cada paso del grafo:

* ``stream_mode="updates"``: solo LO QUE CAMBIA cada nodo, con forma
  ``{nombre_del_nodo: actualización}``.
* ``stream_mode="values"``: el ESTADO COMPLETO tras cada paso (incluido el inicial).

Se usa un grafo mínimo ``A → B → C`` en el que cada nodo añade su letra a una lista
(con el reductor ``operator.add``), para ver la diferencia sin gastar tokens.

No usa ningún modelo: NO necesita clave de API.
Uso:  python L1a-Streaming-updates-y-values.py
"""

import operator
import sys
from typing import Annotated

from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict

# En Windows la consola puede no ser UTF-8; así los acentos no dan error al imprimir.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


class EstadoLetras(TypedDict):
    letras: Annotated[list[str], operator.add]  # cada nodo AÑADE, no sobrescribe


def crear_nodo(letra: str):
    """Devuelve un nodo que añade ``letra`` a la lista."""

    def nodo(state: EstadoLetras) -> dict:
        return {"letras": [letra]}

    return nodo


builder = StateGraph(EstadoLetras)
for letra in "ABC":
    builder.add_node(letra, crear_nodo(letra))
builder.add_edge(START, "A")
builder.add_edge("A", "B")
builder.add_edge("B", "C")
builder.add_edge("C", END)
graph = builder.compile()


def main() -> None:
    print("stream_mode='updates' (solo la actualización de cada nodo):")
    for trozo in graph.stream({"letras": []}, stream_mode="updates"):
        print("  ", trozo)  # {'A': {'letras': ['A']}} …

    print("\nstream_mode='values' (estado completo tras cada paso):")
    for trozo in graph.stream({"letras": []}, stream_mode="values"):
        print("  ", trozo)  # {'letras': []}, {'letras': ['A']}, {'letras': ['A', 'B']} …


if __name__ == "__main__":
    main()

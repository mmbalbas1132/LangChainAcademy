"""
LECCIÓN 2 (b) · Reductores propios: el caso de ``None``
=======================================================

Qué enseña este script
----------------------
* Un reductor es una función normal ``(valor_actual, actualización) → valor_nuevo``.
* ``operator.add`` falla si el estado empieza con ``None`` (``None + [2]`` → ``TypeError``).
* Escribiendo NUESTRO reductor podemos tratar ese caso como queramos: aquí ``None``
  cuenta como lista vacía.

No usa ningún modelo: NO necesita clave de API.
Uso:  python L2b-Reductor-Propio-con-None.py
"""

import operator
import sys
from typing import Annotated

from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def reduce_list(left: list | None, right: list | None) -> list:
    """Combina dos listas tolerando ``None`` en cualquiera de ellas.

    Args:
        left: lista que ya hay en el estado (o None).
        right: lista que trae la actualización (o None).
    """
    return (left or []) + (right or [])


class EstadoConOperatorAdd(TypedDict):
    foo: Annotated[list[int], operator.add]


class EstadoConReductorPropio(TypedDict):
    foo: Annotated[list[int], reduce_list]


def node_1(state) -> dict:
    return {"foo": [2]}


def main() -> None:
    for esquema in (EstadoConOperatorAdd, EstadoConReductorPropio):
        builder = StateGraph(esquema)
        builder.add_node("node_1", node_1)
        builder.add_edge(START, "node_1")
        builder.add_edge("node_1", END)
        try:
            # Empezamos con foo=None a propósito.
            print(f"{esquema.__name__} con None →", builder.compile().invoke({"foo": None}))
        except TypeError as error:
            print(f"{esquema.__name__} con None → TypeError: {error}")


if __name__ == "__main__":
    main()

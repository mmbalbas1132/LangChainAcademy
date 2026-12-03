"""
LECCIÓN 3 (b) · Multiple Schemas: filtros ``input_schema`` y ``output_schema``
=============================================================================

Qué enseña este script
----------------------
* Sin filtros, ``invoke`` devuelve el estado COMPLETO, incluidas claves internas
  (aquí, unas ``notes`` que el usuario no debería ver).
* ``StateGraph(EstadoCompleto, input_schema=..., output_schema=...)`` limita:
  - ``input_schema``: qué claves acepta el grafo como entrada (aquí, ``question``);
  - ``output_schema``: qué claves devuelve (aquí, ``answer``).
* Por dentro, los nodos siguen trabajando con el estado completo.

No usa ningún modelo: NO necesita clave de API.
Uso:  python L3b-Esquemas-de-Entrada-y-Salida.py
"""

import sys

from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


class EntradaPregunta(TypedDict):
    """Lo único que aporta el usuario."""

    question: str


class SalidaRespuesta(TypedDict):
    """Lo único que recibe el usuario."""

    answer: str


class EstadoCompleto(TypedDict):
    """Estado interno: pregunta, respuesta y notas privadas."""

    question: str
    answer: str
    notes: str


def thinking_node(state: EstadoCompleto) -> dict:
    return {"answer": "adiós", "notes": "... el usuario se llama Manuel"}


def answer_node(state: EstadoCompleto) -> dict:
    return {"answer": "adiós, Manuel"}


def construir(con_filtros: bool):
    """Construye el grafo thinking_node → answer_node, con o sin filtros."""
    if con_filtros:
        builder = StateGraph(EstadoCompleto, input_schema=EntradaPregunta, output_schema=SalidaRespuesta)
    else:
        builder = StateGraph(EstadoCompleto)
    builder.add_node("thinking_node", thinking_node)
    builder.add_node("answer_node", answer_node)
    builder.add_edge(START, "thinking_node")
    builder.add_edge("thinking_node", "answer_node")
    builder.add_edge("answer_node", END)
    return builder.compile()


def main() -> None:
    # 1) Sin filtros: aparecen question, answer y las notas internas.
    print("Sin filtros →", construir(False).invoke({"question": "hola"}))

    # 2) Con filtros: el usuario solo ve la respuesta.
    print("Con filtros →", construir(True).invoke({"question": "hola"}))


if __name__ == "__main__":
    main()

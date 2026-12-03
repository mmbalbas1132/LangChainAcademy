"""
LECCIÓN 2 · Simple Graph: estado, nodos y aristas
=================================================

Qué enseña este script
----------------------
* **Estado** (``State``): un ``TypedDict`` con los datos que comparten todos los nodos.
* **Nodos**: funciones normales que reciben el estado y devuelven un diccionario con
  las claves que quieren actualizar. Sin reductor, el nuevo valor SOBRESCRIBE al anterior.
* **Aristas normales** (``add_edge``): el paso siguiente es siempre el mismo.
* **Arista condicional** (``add_conditional_edges``): una función que devuelve el
  NOMBRE del siguiente nodo.
* ``compile()`` comprueba la estructura y devuelve un *runnable* (``invoke``, ``stream``…).
* ``get_graph().draw_mermaid()``: el diagrama del grafo en texto.

No usa ningún modelo: NO necesita clave de API.

La variable ``graph`` queda a nivel de módulo para que Studio la pueda servir
(Lección 3, ver ``langgraph.json``).

Uso:  python L2-Grafo-Simple.py
"""

import random
import sys
from typing import Literal

from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict

# En Windows la consola puede no ser UTF-8; así los acentos no dan error al imprimir.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


# 1) ESTADO: el esquema de datos del grafo. Aquí, una única cadena de texto.
class State(TypedDict):
    graph_state: str


# 2) NODOS: cada uno lee el estado y devuelve SOLO lo que cambia.
def node_1(state: State) -> dict:
    print("---Nodo 1---")
    return {"graph_state": state["graph_state"] + " estoy"}


def node_2(state: State) -> dict:
    print("---Nodo 2---")
    return {"graph_state": state["graph_state"] + " feliz."}


def node_3(state: State) -> dict:
    print("---Nodo 3---")
    return {"graph_state": state["graph_state"] + " triste."}


# 3) ARISTA CONDICIONAL: decide a qué nodo ir después de node_1.
#    El tipo de retorno Literal[...] le dice a LangGraph (y al diagrama) cuáles son
#    los destinos posibles. En un caso real se leería el estado para decidir;
#    aquí se elige al azar al 50 % solo para ilustrar la idea.
def decide_mood(state: State) -> Literal["node_2", "node_3"]:
    return "node_2" if random.random() < 0.5 else "node_3"


# 4) CONSTRUCCIÓN: se añaden nodos y aristas a un StateGraph y se compila.
builder = StateGraph(State)
builder.add_node("node_1", node_1)
builder.add_node("node_2", node_2)
builder.add_node("node_3", node_3)

builder.add_edge(START, "node_1")                     # arista normal: siempre empieza aquí
builder.add_conditional_edges("node_1", decide_mood)  # arista condicional
builder.add_edge("node_2", END)
builder.add_edge("node_3", END)

graph = builder.compile()  # ← variable que usa Studio (langgraph.json)


def main() -> None:
    # 5) DIAGRAMA: en el notebook se usa display(Image(graph.get_graph().draw_mermaid_png())).
    #    Ese método descarga la imagen de un servicio web; aquí imprimimos el texto
    #    Mermaid, que puedes pegar en https://mermaid.live para verlo dibujado.
    print(graph.get_graph().draw_mermaid())

    # 6) INVOCAR: se pasa el valor inicial del estado y se recibe el estado final.
    #    Ejecutamos tres veces: la rama (feliz/triste) cambia al azar.
    for _ in range(3):
        print(graph.invoke({"graph_state": "Hola, soy Manuel;"}))


if __name__ == "__main__":
    main()

"""
LECCIÓN 4 (b) · 📘 Ampliación: ``interrupt()`` y ``Command(resume=...)``
=======================================================================

Qué enseña este script (no está en los vídeos del curso)
--------------------------------------------------------
La forma moderna y recomendada de hacer un breakpoint dinámico:

* Dentro del nodo se llama a ``interrupt(valor)``. El grafo se pausa y
  ``invoke`` devuelve el estado con la clave ``"__interrupt__"``, que contiene
  ``valor`` (p. ej. una pregunta para el usuario).
* Para reanudar se invoca con ``Command(resume=respuesta)`` y el mismo hilo.
  El nodo se REEJECUTA desde el principio y, esta vez, ``interrupt(...)``
  DEVUELVE ``respuesta`` en lugar de pausar.
* Ventaja frente a ``NodeInterrupt``: no hace falta tocar el estado con
  ``update_state``; el valor llega directamente al nodo que lo pidió.

Es el mismo grafo de tres pasos que L4a.

No usa ningún modelo: NO necesita clave de API.
Uso:  python L4b-Interrupt-y-Command-resume.py
"""

import sys

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
from typing_extensions import TypedDict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


class State(TypedDict):
    input: str


def step_1(state: State) -> dict:
    print("---Paso 1---")
    return {}


def step_2(state: State) -> dict:
    if len(state["input"]) > 5:
        # 1ª vez: pausa el grafo. Al reanudar: devuelve el valor de Command(resume=...).
        corregida = interrupt(f"Entrada de más de 5 caracteres: {state['input']}. Escribe otra:")
        print("---Paso 2 (reanudado)---")
        return {"input": corregida}
    print("---Paso 2---")
    return {}


def step_3(state: State) -> dict:
    print("---Paso 3---")
    return {}


builder = StateGraph(State)
builder.add_node("step_1", step_1)
builder.add_node("step_2", step_2)
builder.add_node("step_3", step_3)
builder.add_edge(START, "step_1")
builder.add_edge("step_1", "step_2")
builder.add_edge("step_2", "step_3")
builder.add_edge("step_3", END)
graph = builder.compile(checkpointer=MemorySaver())  # interrupt() necesita checkpointer


def main() -> None:
    config = {"configurable": {"thread_id": "dyn-2"}}

    resultado = graph.invoke({"input": "hello world"}, config)
    print("Resultado al interrumpirse:", resultado.get("__interrupt__"))

    print("\nReanudando con Command(resume='hi'):")
    print("Resultado final:", graph.invoke(Command(resume="hi"), config))


if __name__ == "__main__":
    main()

"""
LECCIÓN 4 (a) · Dynamic Breakpoints con ``NodeInterrupt``
=========================================================

Qué enseña este script
----------------------
* Los breakpoints de la Lección 2 son **estáticos**: se fijan al compilar.
* Un breakpoint **dinámico** lo decide el PROPIO NODO en ejecución, según el
  estado. Aquí, ``step_2`` lanza ``NodeInterrupt`` si la entrada tiene más de
  5 caracteres. Grafo: ``START → step_1 → step_2 → step_3 → END``.
* ``get_state(config).tasks`` guarda el motivo de la interrupción.
* Reanudar SIN cambiar nada vuelve a ejecutar ``step_2``… y se detiene otra vez.
* Para desbloquearlo se corrige el estado con ``update_state`` y se reanuda.

Nota: ``NodeInterrupt`` está marcado como obsoleto desde LangGraph 1.0. Se usa
porque es el del curso y sigue funcionando; la alternativa moderna está en L4b.

La variable ``graph`` queda a nivel de módulo para Studio (``langgraph.json``).

No usa ningún modelo: NO necesita clave de API.
Uso:  python L4a-Breakpoint-Dinamico-NodeInterrupt.py
"""

import sys
import warnings

from langgraph.checkpoint.memory import MemorySaver
from langgraph.errors import NodeInterrupt
from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Ocultamos solo el aviso de obsolescencia de NodeInterrupt para no ensuciar la salida.
warnings.filterwarnings("ignore", message=".*NodeInterrupt is deprecated.*")


class State(TypedDict):
    input: str


def step_1(state: State) -> State:
    print("---Paso 1---")
    return state


def step_2(state: State) -> State:
    # El nodo decide en ejecución si debe pararse.
    if len(state["input"]) > 5:
        raise NodeInterrupt(f"Entrada de más de 5 caracteres: {state['input']}")
    print("---Paso 2---")
    return state


def step_3(state: State) -> State:
    print("---Paso 3---")
    return state


builder = StateGraph(State)
builder.add_node("step_1", step_1)
builder.add_node("step_2", step_2)
builder.add_node("step_3", step_3)
builder.add_edge(START, "step_1")
builder.add_edge("step_1", "step_2")
builder.add_edge("step_2", "step_3")
builder.add_edge("step_3", END)

graph = builder.compile()  # ← para Studio (sin checkpointer, lo pone el servidor)


def main() -> None:
    # En local SÍ necesitamos checkpointer para poder reanudar.
    grafo = builder.compile(checkpointer=MemorySaver())
    config = {"configurable": {"thread_id": "dyn-1"}}

    # 1) "hello world" tiene 11 caracteres → step_2 se interrumpe.
    for evento in grafo.stream({"input": "hello world"}, config, stream_mode="values"):
        print(evento)
    estado = grafo.get_state(config)
    print("Siguiente nodo:", estado.next)
    print("Motivo de la interrupción:", [i.value for t in estado.tasks for i in t.interrupts])

    # 2) Reanudar sin cambiar el estado: step_2 vuelve a ejecutarse y a pararse.
    print("\nReanudar sin cambios:")
    for evento in grafo.stream(None, config, stream_mode="values"):
        print(evento)
    print("Siguiente nodo:", grafo.get_state(config).next)

    # 3) Corregir el dato que provoca la interrupción y reanudar.
    print("\nTras update_state(input='hi'):")
    grafo.update_state(config, {"input": "hi"})
    for evento in grafo.stream(None, config, stream_mode="values"):
        print(evento)
    print("Siguiente nodo:", grafo.get_state(config).next, "(vacío = el grafo terminó)")


if __name__ == "__main__":
    main()

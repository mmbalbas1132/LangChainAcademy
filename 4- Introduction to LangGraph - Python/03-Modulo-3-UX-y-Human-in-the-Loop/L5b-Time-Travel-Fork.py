"""
LECCIÓN 5 (b) · Time Travel: *fork* (bifurcar desde un checkpoint)
==================================================================

Qué enseña este script
----------------------
* **Fork**: volver a un checkpoint antiguo, CAMBIAR su estado y continuar desde ahí
  por un camino distinto.
* ``graph.update_state(config_del_checkpoint_antiguo, {...})`` NO modifica ese
  checkpoint: crea uno NUEVO que cuelga de él y devuelve su config.
* Para cambiar la pregunta original en vez de añadir otra, se reutiliza su ``id``
  (el reductor ``add_messages`` la sobrescribe).
* Reanudar con ``stream(None, config_fork)`` ejecuta el grafo desde la bifurcación.
* La ejecución original sigue en el historial: nada se pierde.

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
Uso:  python L5b-Time-Travel-Fork.py
"""

import sys

from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import MemorySaver

from agente_aritmetico import construir_agente, ejecutar  # también hace load_dotenv()

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main() -> None:
    grafo = construir_agente(checkpointer=MemorySaver())
    config = {"configurable": {"thread_id": "fork-1"}}

    # 1) Ejecución original: 2 × 3.
    ejecutar(grafo, {"messages": [HumanMessage(content="Multiplica 2 por 3")]}, config)
    historial = list(grafo.get_state_history(config))
    print(f"\nCheckpoints tras la ejecución original: {len(historial)}")

    # 2) Elegimos el checkpoint con solo la entrada humana y cambiamos la pregunta.
    a_bifurcar = historial[-2]
    primer_mensaje = a_bifurcar.values["messages"][0]
    config_fork = grafo.update_state(
        a_bifurcar.config,
        {"messages": [HumanMessage(content="Multiplica 5 por 3", id=primer_mensaje.id)]},
    )
    print("Nuevo checkpoint (fork):", config_fork["configurable"]["checkpoint_id"])
    print("Mensajes en la bifurcación:", [m.content for m in grafo.get_state(config_fork).values["messages"]])

    # 3) Continuar desde la bifurcación: ahora el agente calcula 5 × 3.
    print("\n--- Ejecutando desde la bifurcación ---")
    ejecutar(grafo, None, config_fork)

    print(f"\nCheckpoints del hilo tras bifurcar: {len(list(grafo.get_state_history(config)))}")


if __name__ == "__main__":
    main()

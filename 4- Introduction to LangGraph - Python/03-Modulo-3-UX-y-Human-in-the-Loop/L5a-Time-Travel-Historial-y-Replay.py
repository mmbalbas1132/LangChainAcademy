"""
LECCIÓN 5 (a) · Time Travel: historial de estados y *replay*
============================================================

Qué enseña este script
----------------------
* El checkpointer guarda un **checkpoint** (instantánea del estado) en cada paso.
* ``graph.get_state_history(config)`` los devuelve todos, del MÁS RECIENTE al
  más antiguo. Cada uno tiene ``values`` (el estado), ``next`` (el nodo que tocaba)
  y ``config`` (con su ``checkpoint_id``).
* **Replay**: pasar como config la de un checkpoint antiguo y entrada ``None``
  reanuda la ejecución DESDE ese punto.

Ojo: el vídeo del curso dice que el replay solo «reproduce» lo ya ejecutado. En
las versiones actuales de LangGraph los nodos POSTERIORES al checkpoint se
REEJECUTAN (el modelo se vuelve a llamar y la respuesta puede cambiar).

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
Uso:  python L5a-Time-Travel-Historial-y-Replay.py
"""

import sys

from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import MemorySaver

from agente_aritmetico import construir_agente, ejecutar  # también hace load_dotenv()

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main() -> None:
    grafo = construir_agente(checkpointer=MemorySaver())
    config = {"configurable": {"thread_id": "tt-1"}}

    # 1) Una ejecución normal completa.
    ejecutar(grafo, {"messages": [HumanMessage(content="Multiplica 2 por 3")]}, config)

    # 2) El historial: [0] es el estado actual; el último es el más antiguo (vacío).
    historial = list(grafo.get_state_history(config))
    print(f"\nCheckpoints del hilo: {len(historial)}")
    for i, snap in enumerate(historial):
        print(f"  [{i}] mensajes={len(snap.values.get('messages', []))}  next={snap.next}")

    # 3) REPLAY desde el checkpoint que solo tiene la entrada humana (next = assistant).
    a_reproducir = historial[-2]
    print("\n--- Replay desde el checkpoint", a_reproducir.config["configurable"]["checkpoint_id"])
    ejecutar(grafo, None, a_reproducir.config)

    print(f"\nCheckpoints del hilo tras el replay: {len(list(grafo.get_state_history(config)))}")


if __name__ == "__main__":
    main()

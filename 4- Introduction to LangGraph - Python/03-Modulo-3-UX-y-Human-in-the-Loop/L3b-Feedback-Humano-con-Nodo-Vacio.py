"""
LECCIÓN 3 (b) · Feedback humano con un nodo vacío (``human_feedback``)
=====================================================================

Qué enseña este script
----------------------
* Se añade al grafo un nodo que NO HACE NADA, ``human_feedback``, y se pone un
  breakpoint antes de él: ``interrupt_before=["human_feedback"]``.
  Flujo: ``START → human_feedback → assistant → tools → human_feedback → …``
* Cuando el grafo se detiene, el usuario escribe su feedback y se aplica con
  ``update_state(config, {...}, as_node="human_feedback")``.
  ``as_node`` hace que la actualización cuente como si la hubiera producido ese
  nodo, así que el grafo continúa por SUS aristas (hacia ``assistant``).
* Si no hay nada que corregir, se reanuda sin más con ``stream(None, config)``.

Si no hay una terminal interactiva, se usa un feedback por defecto.

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
Uso:  python L3b-Feedback-Humano-con-Nodo-Vacio.py
"""

import sys

from langgraph.checkpoint.memory import MemorySaver

from agente_aritmetico import construir_agente, ejecutar  # también hace load_dotenv()

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def pedir_texto(pregunta: str, por_defecto: str) -> str:
    """Pregunta al usuario; sin terminal interactiva, devuelve ``por_defecto``."""
    if sys.stdin is not None and sys.stdin.isatty():
        return input(f"{pregunta} ")
    print(f"{pregunta} (modo no interactivo: se responde «{por_defecto}»)")
    return por_defecto


def main() -> None:
    grafo = construir_agente(
        checkpointer=MemorySaver(),
        interrupt_before=["human_feedback"],
        con_feedback=True,
    )
    config = {"configurable": {"thread_id": "fb-1"}}

    # 1) Se detiene antes de human_feedback (aún sin respuesta del modelo).
    #    Un str como mensaje se convierte automáticamente en HumanMessage.
    ejecutar(grafo, {"messages": "Multiplica 2 por 3"}, config)

    # 2) Feedback del usuario, aplicado «como si» lo hubiera escrito human_feedback.
    texto = pedir_texto("Dime cómo quieres actualizar el estado:", "No, multiplica 3 por 3")
    grafo.update_state(config, {"messages": texto}, as_node="human_feedback")

    # 3) assistant → tools → vuelve a detenerse antes de human_feedback.
    ejecutar(grafo, None, config)

    # 4) Sin más feedback: human_feedback (vacío) → assistant → respuesta final.
    print("\nSin más feedback: se continúa sin actualizar el estado.")
    ejecutar(grafo, None, config)


if __name__ == "__main__":
    main()

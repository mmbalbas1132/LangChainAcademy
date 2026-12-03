"""
LECCIÓN 2 · Breakpoints: aprobar antes de ejecutar una herramienta
==================================================================

Qué enseña este script
----------------------
Tres motivos para meter a una persona en el bucle (*human-in-the-loop*):
**aprobar** acciones, **depurar** y **editar** el estado. Aquí, aprobar.

* ``compile(checkpointer=..., interrupt_before=["tools"])``: el grafo se detiene
  justo ANTES de ejecutar el nodo ``tools``. Hace falta un checkpointer para
  guardar el estado mientras espera.
* ``graph.get_state(config).next``: qué nodo está pendiente (``('tools',)``).
* ``graph.stream(None, config)``: pasar ``None`` como entrada significa
  «continúa desde el último checkpoint de este hilo».
* Si el usuario dice que no, simplemente no se reanuda.

Si no hay una terminal interactiva, se responde «sí» automáticamente.

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
Uso:  python L2-Breakpoint-Aprobar-Herramienta.py
"""

import sys

from langchain_core.messages import HumanMessage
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
    grafo = construir_agente(checkpointer=MemorySaver(), interrupt_before=["tools"])
    config = {"configurable": {"thread_id": "bp-1"}}

    # 1) Ejecutar hasta el breakpoint: el modelo pide la herramienta y el grafo se para.
    ejecutar(grafo, {"messages": [HumanMessage(content="Multiplica 2 por 3")]}, config)
    print("\nSiguiente nodo pendiente:", grafo.get_state(config).next)

    # 2) Pedir aprobación y reanudar (o no).
    respuesta = pedir_texto("¿Quieres ejecutar la herramienta? (sí/no):", "sí")
    if respuesta.strip().lower() in ("sí", "si", "s", "yes", "y"):
        ejecutar(grafo, None, config)  # None = continúa desde el checkpoint
    else:
        print("Operación cancelada por el usuario.")


if __name__ == "__main__":
    main()

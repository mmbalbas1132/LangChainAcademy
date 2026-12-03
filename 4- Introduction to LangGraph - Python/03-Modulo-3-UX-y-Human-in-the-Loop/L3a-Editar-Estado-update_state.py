"""
LECCIÓN 3 (a) · Editar el estado de un grafo detenido (``update_state``)
=======================================================================

Qué enseña este script
----------------------
* Con ``interrupt_before=["assistant"]`` el grafo se detiene ANTES de que el modelo
  responda: es el momento de corregir lo que va a ver.
* ``graph.update_state(config, {"messages": [...]})`` aplica una actualización
  como si la hubiera hecho un nodo, así que pasa por el reductor ``add_messages``:
  - **Sin ``id``** (o con uno nuevo) → el mensaje se AÑADE.
  - **Con el ``id`` de un mensaje existente** → lo SOBRESCRIBE.
* Después se reanuda con ``stream(None, config)``.

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
Uso:  python L3a-Editar-Estado-update_state.py
"""

import sys

from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import MemorySaver

from agente_aritmetico import construir_agente, ejecutar  # también hace load_dotenv()

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def mostrar(mensajes) -> None:
    for m in mensajes:
        m.pretty_print()


def main() -> None:
    grafo = construir_agente(checkpointer=MemorySaver(), interrupt_before=["assistant"])

    # A) AÑADIR: un mensaje nuevo sin id se suma al historial.
    print("===== A) Añadir un mensaje =====")
    config = {"configurable": {"thread_id": "edit-1"}}
    ejecutar(grafo, {"messages": [HumanMessage(content="Multiplica 2 por 3")]}, config)  # para antes del asistente
    grafo.update_state(config, {"messages": [HumanMessage(content="No, en realidad multiplica 3 por 3")]})
    print("\nMensajes tras actualizar (añadido):")
    mostrar(grafo.get_state(config).values["messages"])

    print("\n--- Reanudando ---")
    ejecutar(grafo, None, config)  # el modelo ve ambos mensajes y llama a la herramienta; vuelve a parar
    ejecutar(grafo, None, config)  # respuesta final

    # B) SOBRESCRIBIR: mismo id que el mensaje original → lo sustituye.
    print("\n===== B) Sobrescribir un mensaje por id =====")
    config = {"configurable": {"thread_id": "edit-2"}}
    ejecutar(grafo, {"messages": [HumanMessage(content="Multiplica 2 por 3")]}, config)
    original = grafo.get_state(config).values["messages"][-1]
    grafo.update_state(config, {"messages": [HumanMessage(content="Multiplica 3 por 3", id=original.id)]})
    mensajes = grafo.get_state(config).values["messages"]
    print(f"\nMensajes tras sobrescribir por id: {len(mensajes)} (sigue habiendo uno solo)")
    mostrar(mensajes)


if __name__ == "__main__":
    main()

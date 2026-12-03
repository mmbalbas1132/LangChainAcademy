"""
LECCIÓN 5 · Chatbot con resumen de mensajes y memoria (``MemorySaver``)
======================================================================

Qué enseña este script
----------------------
* El chatbot de ``chatbot_con_resumen.py`` (léelo primero: ahí está el grafo).
* Compilado con ``MemorySaver``: el estado (mensajes + resumen) se guarda tras cada
  paso y se recupera en la siguiente invocación con el mismo ``thread_id``.
* Tras cada turno se muestra cuántos mensajes hay y el resumen actual. Cuando se
  superan los 6 mensajes, el nodo de resumen entra en acción: aparece ``summary``
  y el número de mensajes baja a 2.
* Límite: ``MemorySaver`` vive en la RAM; al terminar el programa, se pierde todo.
  La Lección 6 lo resuelve con una base de datos.

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
Uso:  python L5-Chatbot-Resumen-con-MemorySaver.py
"""

import sys

from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import MemorySaver

from chatbot_con_resumen import construir_chatbot  # también hace load_dotenv()

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main() -> None:
    chatbot = construir_chatbot(checkpointer=MemorySaver())
    config = {"configurable": {"thread_id": "1"}}

    # Cuatro turnos = 8 mensajes (humano + IA): en el último se supera el umbral.
    for texto in (
        "¡Hola! Soy Manuel.",
        "¿Cómo me llamo?",
        "Me gusta el Racing de Ferrol.",
        "Me gusta mucho el Racing de Ferrol, ¿sabes quién es su entrenador?",
    ):
        print(f"\n> Tú: {texto}")
        salida = chatbot.invoke({"messages": [HumanMessage(content=texto)]}, config)
        salida["messages"][-1].pretty_print()

        estado = chatbot.get_state(config).values
        print(f"  (mensajes en el estado: {len(estado['messages'])}; "
              f"resumen: {estado.get('summary', '') or '—'})")


if __name__ == "__main__":
    main()

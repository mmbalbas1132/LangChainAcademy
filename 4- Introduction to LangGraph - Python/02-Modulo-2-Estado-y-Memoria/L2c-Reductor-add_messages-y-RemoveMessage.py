"""
LECCIÓN 2 (c) · Reductores y mensajes: ``add_messages`` y ``RemoveMessage``
==========================================================================

Qué enseña este script
----------------------
``add_messages`` (el reductor de ``MessagesState``) hace tres cosas según el ``id``
de cada mensaje que llega:

* **Añadir**: si el ``id`` es nuevo, el mensaje se añade al final.
* **Reescribir**: si ya existe un mensaje con ese ``id``, lo sustituye.
* **Borrar**: un ``RemoveMessage(id=...)`` elimina el mensaje con ese ``id``.

Por eso conviene que los mensajes tengan ``id`` (LangGraph lo asigna si falta).

No usa ningún modelo: NO necesita clave de API.
Uso:  python L2c-Reductor-add_messages-y-RemoveMessage.py
"""

import sys

from langchain_core.messages import AIMessage, HumanMessage, RemoveMessage
from langgraph.graph.message import add_messages

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def contenidos(mensajes) -> list[str]:
    return [f"{m.id}: {m.content}" for m in mensajes]


def main() -> None:
    inicial = [
        AIMessage("¡Hola! ¿En qué puedo ayudarte?", name="Modelo", id="1"),
        HumanMessage("Busco información sobre biología marina.", name="Manuel", id="2"),
    ]

    # 1) AÑADIR: id nuevo ("3") → se añade al final.
    print("añadir     →", contenidos(add_messages(inicial, AIMessage("¿Qué te interesa?", id="3"))))

    # 2) REESCRIBIR: mismo id ("2") → sustituye al mensaje original.
    print("reescribir →", contenidos(add_messages(inicial, HumanMessage("Busco información sobre ballenas.", id="2"))))

    # 3) BORRAR: RemoveMessage con los ids de todos menos los dos últimos.
    mensajes = [
        AIMessage("Hola.", id="1"),
        HumanMessage("Hola.", id="2"),
        AIMessage("¿Dices que investigabas mamíferos marinos?", id="3"),
        HumanMessage("Sí, conozco las ballenas. ¿Qué otros debería estudiar?", id="4"),
    ]
    borrar = [RemoveMessage(id=m.id) for m in mensajes[:-2]]
    print("borrar     →", contenidos(add_messages(mensajes, borrar)))


if __name__ == "__main__":
    main()

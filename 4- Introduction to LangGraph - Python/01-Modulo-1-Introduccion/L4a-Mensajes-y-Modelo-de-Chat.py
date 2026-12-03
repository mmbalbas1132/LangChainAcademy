"""
LECCIÓN 4 (a) · Mensajes y modelos de chat
==========================================

Qué enseña este script
----------------------
* Una conversación es una **lista de mensajes**: ``HumanMessage`` (usuario),
  ``AIMessage`` (modelo), ``SystemMessage`` (instrucciones) y ``ToolMessage``
  (resultado de una herramienta).
* Cada mensaje puede llevar un ``name`` opcional para identificar a quien habla.
* ``init_chat_model`` crea el modelo de chat. Al pasarle la lista completa con
  ``invoke``, devuelve un ``AIMessage`` con el texto y metadatos (tokens usados…).

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
Uso:  python L4a-Mensajes-y-Modelo-de-Chat.py
"""

import sys

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import AIMessage, HumanMessage

load_dotenv()  # busca el .env subiendo carpetas desde este script

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main() -> None:
    # 1) Una conversación previa entre el modelo y Manuel (con nombres opcionales).
    mensajes = [
        AIMessage(content="¿Así que estabas investigando mamíferos marinos?", name="Modelo"),
        HumanMessage(content="Sí, exacto.", name="Manuel"),
        AIMessage(content="Genial, ¿sobre qué quieres aprender?", name="Modelo"),
        HumanMessage(content="Quiero saber cuál es el mejor sitio de España para ver orcas.", name="Manuel"),
    ]
    for m in mensajes:
        m.pretty_print()

    # 2) El modelo. "deepseek-chat" basta: LangChain deduce el proveedor (DeepSeek)
    #    a partir del nombre. temperature=0 → respuestas lo más estables posible.
    llm = init_chat_model(model="deepseek-chat", temperature=0)

    # 3) Se le pasa TODA la lista: el modelo no recuerda nada por sí mismo.
    resultado = llm.invoke(mensajes)
    print("\nTipo devuelto:", type(resultado).__name__)
    resultado.pretty_print()

    # 4) Metadatos de la respuesta: uso de tokens, nombre del modelo, motivo de parada…
    print("\nUso de tokens:", resultado.usage_metadata)
    print("Metadatos:", resultado.response_metadata)


if __name__ == "__main__":
    main()

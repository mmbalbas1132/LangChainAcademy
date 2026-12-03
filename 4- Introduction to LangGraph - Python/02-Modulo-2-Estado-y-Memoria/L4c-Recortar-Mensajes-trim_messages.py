"""
LECCIÓN 4 (c) · Trim and Filter: recortar por tokens con ``trim_messages``
=========================================================================

Qué enseña este script
----------------------
* Tercera opción: en vez de contar MENSAJES, limitar por número de TOKENS.
* ``trim_messages(mensajes, max_tokens=..., strategy="last", ...)`` conserva los
  mensajes más recientes que quepan en el presupuesto.
  - ``strategy="last"``: se quedan los últimos (los más recientes).
  - ``allow_partial=False``: no corta un mensaje por la mitad.
  - ``token_counter``: cómo contar. El curso pasa el propio modelo
    (``ChatOpenAI``); aquí se usa ``"approximate"``, que no necesita red.
* Como en L4b, el recorte se aplica al LLAMAR al modelo: el estado sigue completo.

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
Uso:  python L4c-Recortar-Mensajes-trim_messages.py
"""

import sys

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import AIMessage, AnyMessage, HumanMessage, trim_messages
from langgraph.graph import END, START, MessagesState, StateGraph

load_dotenv()

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

MAX_TOKENS = 40  # presupuesto de tokens que se deja ver al modelo

llm = init_chat_model(model="deepseek-chat", temperature=0)


def recortar(mensajes: list[AnyMessage]) -> list[AnyMessage]:
    return trim_messages(
        mensajes,
        max_tokens=MAX_TOKENS,
        strategy="last",
        token_counter="approximate",
        allow_partial=False,
    )


def chat_model(state: MessagesState) -> dict:
    return {"messages": [llm.invoke(recortar(state["messages"]))]}


builder = StateGraph(MessagesState)
builder.add_node("chat_model", chat_model)
builder.add_edge(START, "chat_model")
builder.add_edge("chat_model", END)
graph = builder.compile()


def main() -> None:
    mensajes = [
        AIMessage("Hola.", name="Tutor", id="1"),
        HumanMessage("Hola.", name="Manuel", id="2"),
        AIMessage("¿Dices que estabas investigando mamíferos marinos?", name="Tutor", id="3"),
        HumanMessage("Sí, conozco las ballenas. ¿Qué otros debería estudiar?", name="Manuel", id="4"),
        AIMessage("Te recomiendo los narvales.", name="Tutor", id="5"),
        HumanMessage("Cuéntame dónde viven las orcas.", name="Manuel", id="6"),
    ]

    # 1) Qué mensajes sobreviven al recorte.
    recortados = recortar(mensajes)
    print(f"trim_messages (max_tokens={MAX_TOKENS}): de {len(mensajes)} mensajes se conservan {len(recortados)}:")
    for m in recortados:
        print(f"  {type(m).__name__}: {m.content}")

    # 2) El grafo: el modelo ve la lista recortada; el estado sigue completo.
    salida = graph.invoke({"messages": mensajes})
    print(f"\nMensajes en el estado: {len(salida['messages'])}")
    salida["messages"][-1].pretty_print()


if __name__ == "__main__":
    main()

"""
LECCIÓN 4 (d) · La cadena como grafo
====================================

Qué enseña este script
----------------------
* Junta todo lo anterior en un grafo de un solo nodo:
  ``START → tool_calling_llm → END``.
* El estado es ``MessagesState``: el nodo devuelve la respuesta del modelo y el
  reductor ``add_messages`` la AÑADE al historial.
* Es una **cadena**: el flujo es fijo. Si el modelo pide una herramienta, el grafo
  termina con un ``AIMessage`` con ``tool_calls`` SIN ejecutarla. El router de la
  Lección 5 resuelve eso.

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
Uso:  python L4d-Cadena-como-Grafo.py
"""

import sys

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
from langgraph.graph import END, START, MessagesState, StateGraph

from herramientas_presupuesto import multiply

load_dotenv()

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

llm = init_chat_model(model="deepseek-chat", temperature=0)
llm_con_herramientas = llm.bind_tools([multiply])


# Nodo: llama al modelo con TODO el historial y devuelve su respuesta.
def tool_calling_llm(state: MessagesState) -> dict:
    return {"messages": [llm_con_herramientas.invoke(state["messages"])]}


builder = StateGraph(MessagesState)
builder.add_node("tool_calling_llm", tool_calling_llm)
builder.add_edge(START, "tool_calling_llm")
builder.add_edge("tool_calling_llm", END)
graph = builder.compile()


def main() -> None:
    # Entrada 1: un saludo → respuesta en lenguaje natural.
    # Entrada 2: debe provocar una llamada a herramienta (que NO se ejecuta).
    for texto in ("¡Hola!", "Multiplica 2 y 3"):
        print(f"\n> Entrada: {texto}")
        resultado = graph.invoke({"messages": [HumanMessage(content=texto)]})
        for m in resultado["messages"]:
            m.pretty_print()


if __name__ == "__main__":
    main()

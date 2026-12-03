"""
LECCIÓN 5 · Router: el modelo decide el camino
==============================================

Qué enseña este script
----------------------
* El modelo actúa como **router**: o responde directamente, o pide una herramienta.
* ``ToolNode([multiply])``: nodo prediseñado que EJECUTA las ``tool_calls`` del
  último ``AIMessage`` y añade un ``ToolMessage`` con cada resultado.
* ``tools_condition``: arista condicional prediseñada.
  - Si el último mensaje tiene ``tool_calls`` → va al nodo ``"tools"``.
  - Si no → va a ``END``.
* Tras ejecutar la herramienta, el grafo TERMINA (``tools → END``): el modelo no
  llega a ver el resultado. El agente de la Lección 6 cierra ese bucle.

La variable ``graph`` queda a nivel de módulo para Studio (``langgraph.json``).

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
Uso:  python L5-Router.py
"""

import sys

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from herramientas_presupuesto import multiply

load_dotenv()

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

llm = init_chat_model(model="deepseek-chat", temperature=0)
llm_con_herramientas = llm.bind_tools([multiply])


def tool_calling_llm(state: MessagesState) -> dict:
    return {"messages": [llm_con_herramientas.invoke(state["messages"])]}


builder = StateGraph(MessagesState)
builder.add_node("tool_calling_llm", tool_calling_llm)
builder.add_node("tools", ToolNode([multiply]))    # ejecuta la herramienta pedida
builder.add_edge(START, "tool_calling_llm")
builder.add_conditional_edges("tool_calling_llm", tools_condition)  # ¿tools o END?
builder.add_edge("tools", END)                     # sin bucle: termina aquí
graph = builder.compile()  # ← variable que usa Studio (langgraph.json)


def main() -> None:
    print(graph.get_graph().draw_mermaid())

    # Entrada irrelevante: respuesta directa, sin pasar por "tools".
    # Entrada relevante: el modelo pide la herramienta y el ToolNode la ejecuta.
    for texto in ("Hola, ¿qué tal?", "Hola, ¿cuánto es 2 multiplicado por 2?"):
        print(f"\n> Entrada: {texto}")
        resultado = graph.invoke({"messages": [HumanMessage(content=texto)]})
        for m in resultado["messages"]:
            m.pretty_print()


if __name__ == "__main__":
    main()

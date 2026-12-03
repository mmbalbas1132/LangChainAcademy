"""
LECCIÓN 6 · Agente ReAct: actuar → observar → razonar
=====================================================

Qué enseña este script
----------------------
* La ÚNICA diferencia con el router es la arista ``tools → assistant``: el resultado
  de la herramienta VUELVE al modelo, que decide si llama a otra o si ya responde.
  Ese bucle es el patrón **ReAct**:
  - *act*: el modelo pide una herramienta;
  - *observe*: recibe su resultado (``ToolMessage``);
  - *reason*: decide el siguiente paso.
* Un ``SystemMessage`` con las instrucciones generales del agente.
* Sin memoria, cada ``invoke`` empieza de cero: la segunda pregunta («eso») no sabe
  a qué se refiere. Lo resuelve la Lección 7.

Nota sobre DeepSeek: el notebook del curso (con OpenAI) usa
``bind_tools(..., parallel_tool_calls=False)`` para que las operaciones se hagan de
una en una. Ese parámetro es propio de OpenAI; aquí se pide lo mismo en el mensaje
de sistema.

La variable ``graph`` queda a nivel de módulo para Studio (``langgraph.json``).

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
Uso:  python L6-Agente-ReAct.py
"""

import sys

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from herramientas_presupuesto import TOOLS

load_dotenv()

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

llm = init_chat_model(model="deepseek-chat", temperature=0)
llm_con_herramientas = llm.bind_tools(TOOLS)

# Mensaje de sistema: las instrucciones generales del agente.
INSTRUCCIONES = SystemMessage(
    content=(
        "Eres un asistente útil encargado de hacer cálculos aritméticos para presupuestos. "
        "Usa siempre las herramientas disponibles, de una en una, y responde en español de España."
    )
)


# Nodo del modelo: antepone las instrucciones al historial (no se guardan en el estado).
def assistant(state: MessagesState) -> dict:
    return {"messages": [llm_con_herramientas.invoke([INSTRUCCIONES] + state["messages"])]}


builder = StateGraph(MessagesState)
builder.add_node("assistant", assistant)
builder.add_node("tools", ToolNode(TOOLS))
builder.add_edge(START, "assistant")
builder.add_conditional_edges("assistant", tools_condition)  # ¿herramienta o fin?
builder.add_edge("tools", "assistant")                        # ← el bucle ReAct
graph = builder.compile()  # ← variable que usa Studio (langgraph.json)


def main() -> None:
    # xray=True muestra también los subgrafos internos, si los hubiera.
    print(graph.get_graph(xray=True).draw_mermaid())

    # 1) Tres operaciones encadenadas: el agente da varias vueltas al bucle.
    pregunta = "Suma 3 y 4. Multiplica el resultado por 2. Divide el resultado entre 5."
    print(f"> Entrada: {pregunta}")
    for m in graph.invoke({"messages": [HumanMessage(content=pregunta)]})["messages"]:
        m.pretty_print()

    # 2) Sin memoria, una segunda invocación NO recuerda la primera.
    print("\n> Segunda invocación, sin memoria: «Multiplica eso por 2.»")
    for m in graph.invoke({"messages": [HumanMessage(content="Multiplica eso por 2.")]})["messages"]:
        m.pretty_print()


if __name__ == "__main__":
    main()

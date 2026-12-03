"""
Chatbot con resumen continuo (construcción del grafo de las Lecciones 5 y 6)
============================================================================

Módulo compartido: ``L5`` y ``L6`` lo importan (``from chatbot_con_resumen import ...``)
y Studio sirve su variable ``graph`` (ver ``langgraph.json``).

La idea
-------
En lugar de borrar sin más los mensajes antiguos (Lección 4), el chatbot los
**resume**: guarda un texto con lo esencial en la clave ``summary`` del estado y
luego borra los mensajes viejos. Así ahorra tokens SIN perder el contexto.

Grafo::

    START → conversation ──(¿más de 6 mensajes?)──► summarize_conversation → END
                         └────────── no ──────────► END

* ``conversation``: llama al modelo; si hay resumen, se lo pasa como SystemMessage.
* ``should_continue``: arista condicional que decide si toca resumir.
* ``summarize_conversation``: crea o amplía el resumen y borra los mensajes
  antiguos con ``RemoveMessage`` (se conservan los 2 más recientes).

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
"""

from typing import Literal

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, RemoveMessage, SystemMessage
from langgraph.graph import END, START, MessagesState, StateGraph

load_dotenv()

UMBRAL_RESUMEN = 6        # se resume cuando hay MÁS de estos mensajes (como en el curso)
MENSAJES_A_CONSERVAR = 2  # tras resumir, se conservan solo los N más recientes
INSTRUCCIONES = "Eres un tutor paciente. Responde siempre en español de España y de forma breve."

model = init_chat_model(model="deepseek-chat", temperature=0)


# Estado: los mensajes de MessagesState (con add_messages) + una clave nueva, summary.
class State(MessagesState):
    summary: str


def call_model(state: State) -> dict:
    """Nodo de conversación: antepone las instrucciones y, si existe, el resumen."""
    mensajes = [SystemMessage(content=INSTRUCCIONES)]
    resumen = state.get("summary", "")  # .get: la primera vez la clave aún no existe
    if resumen:
        mensajes.append(SystemMessage(content=f"Resumen de la conversación anterior: {resumen}"))
    return {"messages": [model.invoke(mensajes + state["messages"])]}


def summarize_conversation(state: State) -> dict:
    """Nodo de resumen: crea o amplía el resumen y borra los mensajes antiguos."""
    resumen = state.get("summary", "")
    if resumen:
        peticion = (
            f"Este es el resumen de la conversación hasta ahora: {resumen}\n\n"
            "Amplíalo teniendo en cuenta los mensajes nuevos de arriba:"
        )
    else:
        peticion = "Crea un resumen de la conversación de arriba:"

    # El modelo ve toda la conversación + la petición de resumen.
    respuesta = model.invoke(state["messages"] + [HumanMessage(content=peticion)])

    # Se borran todos los mensajes menos los más recientes (cada uno por su id).
    borrar = [RemoveMessage(id=m.id) for m in state["messages"][:-MENSAJES_A_CONSERVAR]]
    return {"summary": respuesta.content, "messages": borrar}


def should_continue(state: State) -> Literal["summarize_conversation", "__end__"]:
    """Arista condicional: resume si hay más de UMBRAL_RESUMEN mensajes; si no, termina."""
    return "summarize_conversation" if len(state["messages"]) > UMBRAL_RESUMEN else END


def construir_chatbot(checkpointer=None):
    """Construye y compila el chatbot.

    Args:
        checkpointer: dónde guardar el estado entre invocaciones:
            ``MemorySaver()`` (RAM, Lección 5) o ``SqliteSaver`` (disco, Lección 6).
            ``None`` para Studio, que pone su propia persistencia.
    """
    workflow = StateGraph(State)
    workflow.add_node("conversation", call_model)
    workflow.add_node(summarize_conversation)  # sin nombre: se usa el de la función
    workflow.add_edge(START, "conversation")
    workflow.add_conditional_edges("conversation", should_continue)
    workflow.add_edge("summarize_conversation", END)
    return workflow.compile(checkpointer=checkpointer)


# Variable para Studio (langgraph.json): SIN checkpointer, lo aporta el servidor.
graph = construir_chatbot()

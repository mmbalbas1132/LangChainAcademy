"""
EJEMPLO FINAL DEL MÓDULO 1 · Asistente de presupuestos con LangGraph
=====================================================================

Un único programa que reúne TODO lo explicado en el Módulo 1 de «Introduction to
LangGraph - Python». El hilo conductor es un pequeño asistente que ayuda a calcular
presupuestos con tres herramientas aritméticas (``add``, ``multiply``, ``divide``):

    Lección 1 · Motivación ........ cadena (flujo fijo) frente a agente (flujo que decide el LLM).
    Lección 2 · Simple Graph ...... ``StateGraph``, estado ``TypedDict``, nodos, aristas
                                    normales y condicionales, ``compile()`` e ``invoke()``.
    Lección 3 · Studio ............ las variables ``graph_*`` quedan a nivel de módulo para
                                    poder servirlas con ``langgraph dev`` (ver la guía).
    Lección 4 · Chain ............. mensajes, ``bind_tools``, ``MessagesState`` y el reductor
                                    ``add_messages``.
    Lección 5 · Router ............ ``ToolNode`` + ``tools_condition``: responder o llamar a
                                    una herramienta y terminar.
    Lección 6 · Agent (ReAct) ..... la arista ``tools -> assistant`` cierra el bucle
                                    actuar → observar → razonar.
    Lección 7 · Agent with Memory . ``MemorySaver`` + ``thread_id``: memoria entre invocaciones.
    Lección 8 · Despliegue ........ cliente ``langgraph_sdk`` contra un servidor local/remoto
                                    (opcional: solo si hay un ``langgraph dev`` en marcha).

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY`` para las demos con modelo.
  Las demos ``simple`` y ``mermaid`` NO necesitan clave.
* Paquetes: langgraph, langgraph-prebuilt, langchain, langchain-openai, python-dotenv y,
  solo para la demo ``sdk``, langgraph-sdk.
* Opcional: ``LANGSMITH_API_KEY`` + ``LANGSMITH_TRACING=true`` para ver las trazas.

Uso
---
    python 01-Modulo-1-Ejemplo-Final.py                 # todas las demos baratas (sin sdk)
    python 01-Modulo-1-Ejemplo-Final.py simple          # grafo simple (sin clave)
    python 01-Modulo-1-Ejemplo-Final.py mermaid         # imprime los diagramas (sin clave)
    python 01-Modulo-1-Ejemplo-Final.py cadena router   # varias demos seguidas
    python 01-Modulo-1-Ejemplo-Final.py agente memoria  # agente ReAct y memoria
    python 01-Modulo-1-Ejemplo-Final.py sdk [URL]       # cliente del SDK (opcional)
"""

import asyncio
import os
import random
import sys
from typing import Literal

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import AIMessage, AnyMessage, HumanMessage, SystemMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from typing_extensions import TypedDict

load_dotenv()  # Busca el .env hacia arriba desde esta carpeta (OPENAI_API_KEY, LANGSMITH_*…)

# En Windows la consola puede no admitir ciertos símbolos: forzamos UTF-8.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# -----------------------------------------------------------------------------
# MODELO (se cambia en UNA sola línea)
# -----------------------------------------------------------------------------
# Por defecto, el del curso: OpenAI gpt-4o.
# Alternativa con DeepSeek (requiere ``pip install langchain-deepseek`` y DEEPSEEK_API_KEY):
#     MODELO = "deepseek:deepseek-chat"
# Límites: con DeepSeek, ``parallel_tool_calls`` (propio de OpenAI) puede no aceptarse y
# la salida estructurada / ``tool_choice`` puede comportarse de otro modo. No está probado.
MODELO = "openai:gpt-4o"

# Mensaje de sistema del agente (en el curso estaba en inglés).
INSTRUCCIONES = (
    "Eres un asistente útil encargado de hacer cálculos aritméticos para presupuestos. "
    "Usa siempre las herramientas disponibles y responde en español de España."
)


def obtener_modelo():
    """Crea el modelo de chat definido en ``MODELO``.

    Returns:
        Un modelo de chat de LangChain (interfaz común: ``invoke``, ``stream``, ``bind_tools``).
    """
    return init_chat_model(MODELO, temperature=0)


def hay_clave() -> bool:
    """Indica si existe la clave del proveedor del modelo configurado.

    Returns:
        ``True`` si la variable de entorno del proveedor está definida y no está vacía.
    """
    proveedor = MODELO.split(":")[0].upper()
    return bool(os.getenv(f"{proveedor}_API_KEY"))


# =============================================================================
# 1. HERRAMIENTAS (Lecciones 4-6): funciones normales con tipos y docstring
# =============================================================================
# El modelo lee el nombre, los tipos y el docstring para decidir cuándo y cómo
# llamarlas. Los nombres se dejan en inglés porque son identificadores técnicos.
def multiply(a: int, b: int) -> int:
    """Multiplica a por b.

    Args:
        a: primer entero.
        b: segundo entero.

    Returns:
        El producto de a y b.
    """
    return a * b


def add(a: int, b: int) -> int:
    """Suma a y b.

    Args:
        a: primer entero.
        b: segundo entero.

    Returns:
        La suma de a y b.
    """
    return a + b


def divide(a: int, b: int) -> float:
    """Divide a entre b.

    Args:
        a: dividendo.
        b: divisor (no puede ser 0).

    Returns:
        El cociente de a entre b.

    Raises:
        ZeroDivisionError: si b es 0 (el ``ToolNode`` lo convierte en un mensaje de error).
    """
    return a / b


TOOLS = [add, multiply, divide]


# =============================================================================
# 2. LECCIÓN 2 · GRAFO SIMPLE: estado, nodos, arista condicional
# =============================================================================
class State(TypedDict):
    """Estado del grafo simple: una única cadena que cada nodo va ampliando."""

    graph_state: str


def node_1(state: State) -> dict:
    """Primer nodo: añade «soy» a la frase (sobrescribe el valor de la clave).

    Args:
        state: estado actual del grafo.

    Returns:
        Actualización parcial del estado.
    """
    print("---Nodo 1---")
    return {"graph_state": state["graph_state"] + " soy"}


def node_2(state: State) -> dict:
    """Segundo nodo (rama «feliz»).

    Args:
        state: estado actual del grafo.

    Returns:
        Actualización parcial del estado.
    """
    print("---Nodo 2---")
    return {"graph_state": state["graph_state"] + " feliz."}


def node_3(state: State) -> dict:
    """Tercer nodo (rama «triste»).

    Args:
        state: estado actual del grafo.

    Returns:
        Actualización parcial del estado.
    """
    print("---Nodo 3---")
    return {"graph_state": state["graph_state"] + " triste."}


def decide_mood(state: State) -> Literal["node_2", "node_3"]:
    """Arista condicional: elige el siguiente nodo (aquí, al azar al 50 %).

    En un caso real se leería el estado para decidir; aquí solo se ilustra que una
    arista condicional es una simple función que devuelve el NOMBRE del siguiente nodo.

    Args:
        state: estado actual del grafo (no se usa en este ejemplo de juguete).

    Returns:
        ``"node_2"`` o ``"node_3"``.
    """
    return "node_2" if random.random() < 0.5 else "node_3"


def construir_grafo_simple():
    """Construye y compila el grafo de tres nodos con una arista condicional.

    Returns:
        El grafo compilado (un *runnable*: ``invoke``, ``stream``…).
    """
    builder = StateGraph(State)
    builder.add_node("node_1", node_1)
    builder.add_node("node_2", node_2)
    builder.add_node("node_3", node_3)
    builder.add_edge(START, "node_1")                  # arista normal
    builder.add_conditional_edges("node_1", decide_mood)  # arista condicional
    builder.add_edge("node_2", END)
    builder.add_edge("node_3", END)
    return builder.compile()                           # comprueba la estructura


# =============================================================================
# 3. LECCIONES 4-7 · CADENA, ROUTER, AGENTE ReAct y MEMORIA
# =============================================================================
def construir_nodo_llm(llm_con_herramientas, con_sistema: bool):
    """Crea el nodo que invoca al modelo con las herramientas enlazadas.

    Args:
        llm_con_herramientas: modelo devuelto por ``llm.bind_tools(...)``.
        con_sistema: si es ``True`` antepone el mensaje de sistema (agente, Lección 6).

    Returns:
        Función-nodo que recibe el estado y devuelve ``{"messages": [respuesta]}``.
    """

    def nodo(state: MessagesState) -> dict:
        mensajes = state["messages"]
        if con_sistema:
            mensajes = [SystemMessage(content=INSTRUCCIONES)] + mensajes
        # El reductor ``add_messages`` AÑADE la respuesta a la lista (no la sobrescribe).
        return {"messages": [llm_con_herramientas.invoke(mensajes)]}

    return nodo


def construir_cadena(llm):
    """Lección 4 · Cadena: START → LLM con herramientas → END (flujo fijo).

    Args:
        llm: modelo de chat.

    Returns:
        Grafo compilado. Si el modelo decide usar una herramienta, el resultado es un
        ``AIMessage`` con ``tool_calls`` (la herramienta NO se ejecuta aquí).
    """
    llm_con_herramientas = llm.bind_tools([multiply])
    builder = StateGraph(MessagesState)
    builder.add_node("tool_calling_llm", construir_nodo_llm(llm_con_herramientas, False))
    builder.add_edge(START, "tool_calling_llm")
    builder.add_edge("tool_calling_llm", END)
    return builder.compile()


def construir_router(llm):
    """Lección 5 · Router: el LLM decide entre responder y llamar a una herramienta.

    Args:
        llm: modelo de chat.

    Returns:
        Grafo compilado: ``tools_condition`` envía a ``tools`` si hay ``tool_calls`` y a
        ``END`` si no; tras ejecutar la herramienta el grafo TERMINA (no hay bucle).
    """
    llm_con_herramientas = llm.bind_tools([multiply])
    builder = StateGraph(MessagesState)
    builder.add_node("tool_calling_llm", construir_nodo_llm(llm_con_herramientas, False))
    builder.add_node("tools", ToolNode([multiply]))
    builder.add_edge(START, "tool_calling_llm")
    builder.add_conditional_edges("tool_calling_llm", tools_condition)
    builder.add_edge("tools", END)
    return builder.compile()


def construir_agente(llm, checkpointer=None):
    """Lecciones 6 y 7 · Agente ReAct (con memoria opcional).

    La ÚNICA diferencia con el router es la arista ``tools -> assistant``, que devuelve
    la salida de la herramienta al modelo: actuar → observar → razonar, en bucle.

    Args:
        llm: modelo de chat.
        checkpointer: guardián de estado (p. ej. ``MemorySaver()``). Con él, el estado se
            guarda tras cada paso y se recupera con el mismo ``thread_id``.

    Returns:
        Grafo compilado.
    """
    # En el notebook de la Lección 6 se desactiva la llamada paralela a herramientas
    # porque los cálculos son secuenciales (parámetro propio de OpenAI).
    llm_con_herramientas = llm.bind_tools(TOOLS, parallel_tool_calls=False)
    builder = StateGraph(MessagesState)
    builder.add_node("assistant", construir_nodo_llm(llm_con_herramientas, True))
    builder.add_node("tools", ToolNode(TOOLS))
    builder.add_edge(START, "assistant")
    builder.add_conditional_edges("assistant", tools_condition)
    builder.add_edge("tools", "assistant")  # ← el bucle ReAct
    return builder.compile(checkpointer=checkpointer)


# -----------------------------------------------------------------------------
# Variables a nivel de módulo para Studio (Lección 3): ``langgraph dev`` las importa.
# Studio aporta su propia persistencia, así que NO se pasa checkpointer aquí.
# Solo se crean si hay clave: así importar este archivo nunca falla.
# -----------------------------------------------------------------------------
graph_simple = construir_grafo_simple()
if hay_clave():
    graph_router = construir_router(obtener_modelo())
    graph_agent = construir_agente(obtener_modelo())


def mostrar(mensajes: list[AnyMessage]) -> None:
    """Imprime una lista de mensajes con el formato legible de LangChain.

    Args:
        mensajes: mensajes del estado del grafo.
    """
    for m in mensajes:
        m.pretty_print()


# =============================================================================
# 4. DEMOS (una por función; se eligen por línea de comandos)
# =============================================================================
def demo_simple() -> None:
    """Lección 2: ejecuta el grafo simple varias veces (la rama cambia al azar)."""
    print("\n===== Lección 2 · Grafo simple (sin modelo) =====")
    grafo = construir_grafo_simple()
    for _ in range(3):
        print(grafo.invoke({"graph_state": "Hola, esto es Manuel;"}))


def demo_mermaid() -> None:
    """Lección 2/6: imprime los diagramas en formato Mermaid (texto, sin red).

    En Jupyter el curso usa ``display(Image(grafo.get_graph().draw_mermaid_png()))``;
    ese método descarga la imagen de un servicio web, por eso aquí se imprime el texto,
    que puedes pegar en https://mermaid.live.
    """
    print("\n===== Diagramas Mermaid =====")
    print("--- grafo simple ---")
    print(construir_grafo_simple().get_graph().draw_mermaid())
    if hay_clave():
        print("--- agente ReAct (xray) ---")
        print(construir_agente(obtener_modelo()).get_graph(xray=True).draw_mermaid())
    else:
        print("(Falta la clave del modelo: se omite el diagrama del agente.)")


def demo_cadena() -> None:
    """Lección 4: mensajes, ``bind_tools``, ``add_messages`` y la cadena con herramientas."""
    print("\n===== Lección 4 · Cadena =====")
    llm = obtener_modelo()

    # 4.1 Mensajes con nombre (la IA y el humano) → el modelo devuelve un AIMessage.
    mensajes = [
        AIMessage(content="¿Así que estabas investigando mamíferos marinos?", name="Modelo"),
        HumanMessage(content="Sí, exacto.", name="Manuel"),
        AIMessage(content="Genial, ¿sobre qué quieres aprender?", name="Modelo"),
        HumanMessage(content="Quiero saber cuál es el mejor sitio de España para ver orcas.", name="Manuel"),
    ]
    resultado = llm.invoke(mensajes)
    print(type(resultado).__name__, "→", resultado.content[:200])
    print("Metadatos:", resultado.response_metadata.get("token_usage"))

    # 4.2 Con herramientas enlazadas, el modelo devuelve una LLAMADA (tool_call), no texto.
    llamada = llm.bind_tools([multiply]).invoke([HumanMessage(content="¿Cuánto es 2 multiplicado por 3?")])
    print("tool_calls:", llamada.tool_calls)

    # 4.3 El reductor add_messages AÑADE mensajes a una lista (no la sobrescribe).
    inicial = [AIMessage(content="¡Hola! ¿En qué puedo ayudarte?", name="Modelo"),
               HumanMessage(content="Busco información sobre biología marina.", name="Manuel")]
    nuevo = AIMessage(content="Claro. ¿Qué te interesa en concreto?", name="Modelo")
    print("add_messages →", [m.content for m in add_messages(inicial, nuevo)])

    # 4.4 La cadena como grafo: dos entradas, una sin y otra con llamada a herramienta.
    cadena = construir_cadena(llm)
    for texto in ("¡Hola!", "Multiplica 2 y 3"):
        print(f"\n> Entrada: {texto}")
        mostrar(cadena.invoke({"messages": HumanMessage(content=texto)})["messages"])


def demo_router() -> None:
    """Lección 5: el router ejecuta la herramienta o responde directamente."""
    print("\n===== Lección 5 · Router =====")
    router = construir_router(obtener_modelo())
    for texto in ("Hola, ¿qué tal?", "Hola, ¿cuánto es 2 multiplicado por 2?"):
        print(f"\n> Entrada: {texto}")
        mostrar(router.invoke({"messages": [HumanMessage(content=texto)]})["messages"])


def demo_agente() -> None:
    """Lección 6: el agente ReAct encadena varias herramientas en bucle."""
    print("\n===== Lección 6 · Agente ReAct =====")
    agente = construir_agente(obtener_modelo())
    pregunta = "Suma 3 y 4. Multiplica el resultado por 2. Divide el resultado entre 5."
    print(f"> Entrada: {pregunta}")
    mostrar(agente.invoke({"messages": [HumanMessage(content=pregunta)]})["messages"])

    # Sin memoria, una segunda invocación NO recuerda la primera (el estado es transitorio).
    print("\n> Segunda invocación, sin memoria:")
    mostrar(agente.invoke({"messages": [HumanMessage(content="Multiplica eso por 2.")]})["messages"])


def demo_memoria() -> None:
    """Lección 7: con ``MemorySaver`` y el mismo ``thread_id`` el agente recuerda."""
    print("\n===== Lección 7 · Agente con memoria =====")
    agente = construir_agente(obtener_modelo(), checkpointer=MemorySaver())
    hilo_1 = {"configurable": {"thread_id": "1"}}

    mostrar(agente.invoke({"messages": [HumanMessage(content="Suma 3 y 4.")]}, hilo_1)["messages"])
    print("\n> Mismo hilo: «eso» se refiere al 7 anterior")
    mostrar(agente.invoke({"messages": [HumanMessage(content="Multiplica eso por 2.")]}, hilo_1)["messages"])

    # Otro thread_id = otra conversación independiente (no sabe nada del 7).
    print("\n> Hilo distinto: no hay memoria compartida")
    hilo_2 = {"configurable": {"thread_id": "2"}}
    mostrar(agente.invoke({"messages": [HumanMessage(content="Multiplica eso por 2.")]}, hilo_2)["messages"])

    # El checkpointer guarda una instantánea por paso: se puede inspeccionar el hilo.
    instantanea = agente.get_state(hilo_1)
    print(f"\nHilo 1 → mensajes guardados: {len(instantanea.values['messages'])}; "
          f"siguiente nodo: {instantanea.next or 'ninguno (terminó)'}")


async def demo_sdk(url: str = "http://127.0.0.1:2024") -> None:
    """Lección 8 (opcional): usa el SDK de LangGraph contra un servidor ya en marcha.

    Primero lanza ``langgraph dev`` en una carpeta con ``langgraph.json`` (ver la guía).
    Para un despliegue en la nube pasa su URL y define ``LANGSMITH_API_KEY``.

    Args:
        url: URL base de la API de LangGraph (por defecto, el servidor local de Studio).
    """
    print("\n===== Lección 8 · SDK de LangGraph =====")
    try:
        from langgraph_sdk import get_client
    except ImportError:
        print("Se omite: falta el paquete langgraph-sdk (pip install langgraph-sdk).")
        return

    client = get_client(url=url)
    try:
        asistentes = await client.assistants.search()
    except Exception as error:  # servidor apagado, URL errónea, clave inválida…
        print(f"Se omite: no hay servidor en {url} ({type(error).__name__}). "
              "Lanza antes «langgraph dev» o pasa la URL de tu despliegue.")
        return

    print("Grafos servidos:", [a["graph_id"] for a in asistentes])
    hilo = await client.threads.create()  # el servidor guarda el estado del hilo
    entrada = {"messages": [HumanMessage(content="Multiplica 3 por 2.")]}
    async for trozo in client.runs.stream(hilo["thread_id"], "agent", input=entrada, stream_mode="values"):
        if trozo.event == "error":  # p. ej. clave del modelo inválida en el servidor
            print(f"El servidor devolvió un error: {trozo.data}")
            break
        if trozo.event == "values" and trozo.data.get("messages"):
            print(trozo.data["messages"][-1])


# =============================================================================
# 5. PUNTO DE ENTRADA
# =============================================================================
DEMOS_CON_MODELO = {"cadena": demo_cadena, "router": demo_router, "agente": demo_agente, "memoria": demo_memoria}
DEMOS_SIN_MODELO = {"simple": demo_simple, "mermaid": demo_mermaid}


def main(argumentos: list[str]) -> None:
    """Ejecuta las demos pedidas (o todas las baratas si no se indica ninguna).

    Args:
        argumentos: nombres de demo: simple, mermaid, cadena, router, agente, memoria, sdk [URL].
    """
    todas = {**DEMOS_SIN_MODELO, **DEMOS_CON_MODELO}
    pedidas = [a for a in argumentos if a in todas or a == "sdk"] or list(todas)
    desconocidas = [a for a in argumentos if a not in todas and a != "sdk" and not a.startswith("http")]
    if desconocidas:
        print(f"Demos desconocidas: {desconocidas}. Disponibles: {list(todas) + ['sdk']}")

    for nombre in pedidas:
        if nombre == "sdk":
            url = next((a for a in argumentos if a.startswith("http")), "http://127.0.0.1:2024")
            asyncio.run(demo_sdk(url))
        elif nombre in DEMOS_CON_MODELO and not hay_clave():
            print(f"\nSe omite «{nombre}»: falta la clave del proveedor de {MODELO} en el .env.")
        else:
            todas[nombre]()


if __name__ == "__main__":
    main(sys.argv[1:])

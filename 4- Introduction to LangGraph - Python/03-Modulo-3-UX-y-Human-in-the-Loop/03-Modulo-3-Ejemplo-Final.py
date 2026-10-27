"""
EJEMPLO FINAL DEL MÓDULO 3 · Agente aritmético con streaming y human-in-the-loop
=================================================================================

Un único programa que reúne TODO lo explicado en el Módulo 3 de «Introduction to
LangGraph - Python». Sobre el agente aritmético del Módulo 1 (suma, multiplica, divide)
se practican las cinco lecciones; las que no necesitan modelo usan grafos mínimos.

    Lección 1 · Streaming ........... ``stream_mode`` «updates» y «values» (``demo_streaming``);
                                      tokens con ``astream_events`` filtrando por nodo (``demo_tokens``).
    Lección 2 · Breakpoints ......... ``interrupt_before=["tools"]``, ``get_state().next``, reanudar con
                                      ``stream(None, hilo)`` y paso de aprobación (``demo_breakpoint``).
    Lección 3 · Editar el estado .... ``update_state`` (añadir o sobrescribir por ``id``) y nodo vacío
                                      ``human_feedback`` con ``as_node`` (``demo_editar``, ``demo_feedback``).
    Lección 4 · Breakpoints dinámicos ``NodeInterrupt`` dentro de un nodo, ``state.tasks`` y
                                      ``update_state`` para desbloquear (``demo_dinamico``). Añade, como
                                      ampliación, la variante moderna con ``interrupt()``.
    Lección 5 · Time travel ......... ``get_state_history``, *replay* y *fork* de un checkpoint
                                      (``demo_viaje``). Ojo: hoy el *replay* reejecuta los nodos posteriores.
    SDK de LangGraph ................ todo lo anterior contra un servidor ``langgraph dev`` (``demo_sdk``).

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY`` para las demos con modelo:
  ``tokens``, ``breakpoint``, ``editar``, ``feedback`` y ``viaje``.
  Las demos ``streaming`` y ``dinamico`` NO necesitan clave.
* Paquetes: langgraph, langchain, langchain-openai, langgraph-sdk, python-dotenv.
  Para ``sdk`` además: langgraph-cli[inmem] y un ``langgraph.json`` (ver la guía).

Uso
---
    python 03-Modulo-3-Ejemplo-Final.py                    # todas las demos (sin ``sdk``)
    python 03-Modulo-3-Ejemplo-Final.py streaming dinamico # solo las que no usan modelo
    python 03-Modulo-3-Ejemplo-Final.py breakpoint         # aprobación antes de usar una herramienta
    python 03-Modulo-3-Ejemplo-Final.py sdk [URL]          # contra un servidor ya en marcha
"""

import asyncio
import operator
import os
import sys
import warnings
from collections import Counter
from typing import Annotated

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import AnyMessage, HumanMessage, SystemMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.errors import NodeInterrupt
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.types import Command, interrupt
from typing_extensions import TypedDict

load_dotenv()  # Busca el .env hacia arriba desde esta carpeta

# En Windows la consola puede no admitir ciertos símbolos: forzamos UTF-8.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# -----------------------------------------------------------------------------
# MODELO (se cambia en UNA sola línea)
# -----------------------------------------------------------------------------
# Por defecto, el del curso: OpenAI gpt-4o (con temperature=0).
# Alternativa con DeepSeek (requiere ``pip install langchain-deepseek`` y DEEPSEEK_API_KEY):
#     MODELO = "deepseek:deepseek-chat"
# Límites: no está probado con DeepSeek; el agente usa llamadas a herramientas.
MODELO = "openai:gpt-4o"

INSTRUCCIONES = "Eres un asistente útil encargado de realizar operaciones aritméticas con un conjunto de entradas."
URL_LOCAL = "http://127.0.0.1:2024"  # servidor de ``langgraph dev``


def obtener_modelo():
    """Crea el modelo de chat definido en ``MODELO``.

    Returns:
        Un modelo de chat de LangChain.
    """
    return init_chat_model(MODELO, temperature=0)


def hay_clave() -> bool:
    """Indica si existe la clave del proveedor del modelo configurado.

    Returns:
        ``True`` si la variable de entorno del proveedor está definida y no está vacía.
    """
    return bool(os.getenv(f"{MODELO.split(':')[0].upper()}_API_KEY"))


def mostrar(mensajes: list[AnyMessage]) -> None:
    """Imprime una lista de mensajes con el formato legible de LangChain.

    Args:
        mensajes: mensajes del estado del grafo.
    """
    for m in mensajes:
        m.pretty_print()


def pedir_texto(pregunta: str, por_defecto: str) -> str:
    """Pregunta algo al usuario; si no hay terminal interactiva, usa el valor por defecto.

    Args:
        pregunta: texto que se muestra al usuario.
        por_defecto: respuesta que se usa cuando el programa no se ejecuta en una terminal.

    Returns:
        La respuesta escrita por el usuario o ``por_defecto``.
    """
    if sys.stdin is not None and sys.stdin.isatty():
        return input(f"{pregunta} ")
    print(f"{pregunta} (modo no interactivo: se responde «{por_defecto}»)")
    return por_defecto


# =============================================================================
# HERRAMIENTAS Y AGENTE (el agente del Módulo 1, ahora con interrupciones)
# =============================================================================
def multiply(a: int, b: int) -> int:
    """Multiplica a por b.

    Args:
        a: primer entero
        b: segundo entero
    """
    return a * b


def add(a: int, b: int) -> int:
    """Suma a y b.

    Args:
        a: primer entero
        b: segundo entero
    """
    return a + b


def divide(a: int, b: int) -> float:
    """Divide a entre b.

    Args:
        a: primer entero
        b: segundo entero
    """
    return a / b


HERRAMIENTAS = [add, multiply, divide]


def construir_agente(llm, checkpointer=None, interrupt_before=None, con_feedback: bool = False):
    """Construye el agente ReAct aritmético, con interrupciones opcionales.

    Con ``con_feedback=True`` se añade el nodo vacío ``human_feedback`` (Lección 3): el flujo es
    ``START → human_feedback → assistant → (tools → human_feedback) | END``.

    Args:
        llm: modelo de chat de LangChain (se le enlazan las herramientas aquí).
        checkpointer: guardián de estado (p. ej. ``MemorySaver()``). Imprescindible para interrumpir.
            En Studio/``langgraph dev`` se deja en ``None``: la plataforma aporta su persistencia.
        interrupt_before: nombres de nodos antes de los cuales se detiene el grafo.
        con_feedback: si es ``True``, añade el nodo ``human_feedback``.

    Returns:
        El grafo compilado.
    """
    llm_con_herramientas = llm.bind_tools(HERRAMIENTAS)
    sys_msg = SystemMessage(content=INSTRUCCIONES)

    def assistant(state: MessagesState) -> dict:
        """Nodo asistente: el modelo decide si llamar a una herramienta."""
        return {"messages": [llm_con_herramientas.invoke([sys_msg] + state["messages"])]}

    def human_feedback(state: MessagesState) -> None:
        """Nodo vacío (*no-op*): solo existe para poder interrumpir ANTES de él e inyectar feedback."""

    builder = StateGraph(MessagesState)
    builder.add_node("assistant", assistant)
    builder.add_node("tools", ToolNode(HERRAMIENTAS))
    if con_feedback:
        builder.add_node("human_feedback", human_feedback)
        builder.add_edge(START, "human_feedback")
        builder.add_edge("human_feedback", "assistant")
        builder.add_edge("tools", "human_feedback")
    else:
        builder.add_edge(START, "assistant")
        builder.add_edge("tools", "assistant")
    # Si el último mensaje del asistente es una llamada a herramienta → «tools»; si no → END.
    builder.add_conditional_edges("assistant", tools_condition)
    return builder.compile(checkpointer=checkpointer, interrupt_before=interrupt_before)


def ejecutar(grafo, entrada, hilo: dict) -> None:
    """Hace streaming en modo ``values`` e imprime el último mensaje de cada paso.

    Args:
        grafo: grafo compilado con checkpointer.
        entrada: diccionario de entrada, o ``None`` para reanudar desde el checkpoint actual.
        hilo: configuración con el ``thread_id`` (o con ``checkpoint_id`` para *replay*/*fork*).
    """
    for evento in grafo.stream(entrada, hilo, stream_mode="values"):
        evento["messages"][-1].pretty_print()


# =============================================================================
# LECCIÓN 1 · STREAMING
# =============================================================================
class EstadoLetras(TypedDict):
    """Estado de la demo de streaming: una lista a la que cada nodo añade una letra."""

    letras: Annotated[list[str], operator.add]


def construir_grafo_letras():
    """Grafo mínimo A → B → C (sin modelo) para ver la diferencia entre ``updates`` y ``values``.

    Returns:
        El grafo compilado.
    """

    def nodo(letra: str):
        def _nodo(state: EstadoLetras) -> dict:
            return {"letras": [letra]}

        return _nodo

    builder = StateGraph(EstadoLetras)
    for letra in "ABC":
        builder.add_node(letra, nodo(letra))
    builder.add_edge(START, "A")
    builder.add_edge("A", "B")
    builder.add_edge("B", "C")
    builder.add_edge("C", END)
    return builder.compile()


def demo_streaming() -> None:
    """Lección 1 · ``updates`` emite lo que cambia cada nodo; ``values`` el estado completo."""
    print("\n===== Lección 1 · Streaming de estado (sin modelo) =====")
    grafo = construir_grafo_letras()
    print("stream_mode='updates' (solo la actualización de cada nodo):")
    for trozo in grafo.stream({"letras": []}, stream_mode="updates"):
        print("  ", trozo)
    print("stream_mode='values' (estado completo tras cada paso):")
    for trozo in grafo.stream({"letras": []}, stream_mode="values"):
        print("  ", trozo)


async def tokens_del_nodo(grafo, texto: str, hilo: dict, nodo: str = "assistant") -> None:
    """Muestra los tokens del modelo de UN nodo concreto con ``astream_events``.

    Args:
        grafo: grafo compilado.
        texto: mensaje del usuario.
        hilo: configuración con el ``thread_id``.
        nodo: nombre del nodo cuyo modelo nos interesa (``metadata["langgraph_node"]``).
    """
    tipos: Counter = Counter()
    async for evento in grafo.astream_events({"messages": [HumanMessage(content=texto)]}, hilo, version="v2"):
        tipos[(evento["metadata"].get("langgraph_node", ""), evento["event"])] += 1
        if evento["event"] == "on_chat_model_stream" and evento["metadata"].get("langgraph_node", "") == nodo:
            contenido = evento["data"]["chunk"].content
            if contenido:  # las llamadas a herramienta llegan como ``tool_call_chunks`` sin texto
                print(contenido, end="|", flush=True)
    print("\nEventos por (nodo, tipo):")
    for (n, tipo), cuantos in sorted(tipos.items()):
        print(f"   {n or '(grafo)':<12} {tipo:<24} {cuantos}")


def demo_tokens() -> None:
    """Lección 1 · Streaming de tokens con ``astream_events`` filtrado por nodo."""
    print("\n===== Lección 1 · Streaming de tokens (con modelo) =====")
    grafo = construir_agente(obtener_modelo(), MemorySaver())
    hilo = {"configurable": {"thread_id": "tokens-1"}}
    asyncio.run(tokens_del_nodo(grafo, "Multiplica 2 por 3 y cuéntame el resultado.", hilo))


# =============================================================================
# LECCIÓN 2 · BREAKPOINTS (APROBACIÓN)
# =============================================================================
def demo_breakpoint() -> None:
    """Lección 2 · Detiene el grafo antes de ``tools``, pide aprobación y reanuda con ``None``."""
    print("\n===== Lección 2 · Breakpoint con aprobación (con modelo) =====")
    grafo = construir_agente(obtener_modelo(), MemorySaver(), interrupt_before=["tools"])
    hilo = {"configurable": {"thread_id": "bp-1"}}

    ejecutar(grafo, {"messages": HumanMessage(content="Multiplica 2 por 3")}, hilo)  # se detiene antes de «tools»
    print("Siguiente nodo pendiente:", grafo.get_state(hilo).next)

    respuesta = pedir_texto("¿Quieres ejecutar la herramienta? (sí/no):", "sí")
    if respuesta.strip().lower() in ("sí", "si", "s", "yes", "y"):
        ejecutar(grafo, None, hilo)  # None = «continúa desde el checkpoint actual»
    else:
        print("Operación cancelada por el usuario.")


# =============================================================================
# LECCIÓN 3 · EDITAR EL ESTADO Y FEEDBACK HUMANO
# =============================================================================
def demo_editar() -> None:
    """Lección 3 · ``update_state`` sobre un grafo detenido: añadir un mensaje o sobrescribir uno por ``id``."""
    print("\n===== Lección 3 · Editar el estado (con modelo) =====")
    grafo = construir_agente(obtener_modelo(), MemorySaver(), interrupt_before=["assistant"])

    # A) Sin ``id``: el reductor ``add_messages`` AÑADE el mensaje.
    hilo = {"configurable": {"thread_id": "edit-1"}}
    ejecutar(grafo, {"messages": HumanMessage(content="Multiplica 2 por 3")}, hilo)  # se detiene antes del asistente
    grafo.update_state(hilo, {"messages": [HumanMessage(content="No, en realidad multiplica 3 por 3")]})
    print("\nMensajes tras actualizar (añadido):")
    mostrar(grafo.get_state(hilo).values["messages"])
    ejecutar(grafo, None, hilo)  # el modelo ve ambos mensajes y llama a la herramienta; para antes del asistente
    ejecutar(grafo, None, hilo)  # respuesta final

    # B) Con el MISMO ``id``: el reductor SOBRESCRIBE el mensaje en lugar de añadir otro.
    hilo = {"configurable": {"thread_id": "edit-2"}}
    ejecutar(grafo, {"messages": HumanMessage(content="Multiplica 2 por 3")}, hilo)
    original = grafo.get_state(hilo).values["messages"][-1]
    grafo.update_state(hilo, {"messages": [HumanMessage(content="Multiplica 3 por 3", id=original.id)]})
    mensajes = grafo.get_state(hilo).values["messages"]
    print(f"\nMensajes tras sobrescribir por id: {len(mensajes)} (sigue habiendo uno solo)")
    mostrar(mensajes)


def demo_feedback() -> None:
    """Lección 3 · Nodo vacío ``human_feedback``: la actualización se aplica «como si» lo hubiera hecho ese nodo."""
    print("\n===== Lección 3 · Nodo human_feedback (con modelo) =====")
    grafo = construir_agente(obtener_modelo(), MemorySaver(), interrupt_before=["human_feedback"], con_feedback=True)
    hilo = {"configurable": {"thread_id": "fb-1"}}

    ejecutar(grafo, {"messages": "Multiplica 2 por 3"}, hilo)  # se detiene antes de human_feedback
    texto = pedir_texto("Dime cómo quieres actualizar el estado:", "No, multiplica 3 por 3")
    grafo.update_state(hilo, {"messages": texto}, as_node="human_feedback")
    ejecutar(grafo, None, hilo)  # asistente → herramienta; vuelve a detenerse antes de human_feedback
    print("\nSin más feedback: se continúa sin actualizar el estado.")
    ejecutar(grafo, None, hilo)  # human_feedback (vacío) → asistente → respuesta final


# =============================================================================
# LECCIÓN 4 · BREAKPOINTS DINÁMICOS
# =============================================================================
class EstadoEntrada(TypedDict):
    """Estado de la demo de interrupción dinámica: una sola cadena."""

    input: str


def paso_1(state: EstadoEntrada) -> EstadoEntrada:
    """Paso 1: no hace nada, solo avisa."""
    print("---Paso 1---")
    return state


def paso_2(state: EstadoEntrada) -> EstadoEntrada:
    """Paso 2: se interrumpe a sí mismo si la entrada tiene más de 5 caracteres (como en el curso)."""
    if len(state["input"]) > 5:
        raise NodeInterrupt(f"Entrada de más de 5 caracteres: {state['input']}")
    print("---Paso 2---")
    return state


def paso_3(state: EstadoEntrada) -> EstadoEntrada:
    """Paso 3: no hace nada, solo avisa."""
    print("---Paso 3---")
    return state


def paso_2_moderno(state: EstadoEntrada) -> dict:
    """Paso 2 con ``interrupt()`` (ampliación 📘): pausa y recibe el valor con el que se reanude."""
    if len(state["input"]) > 5:
        corregida = interrupt(f"Entrada de más de 5 caracteres: {state['input']}. Escribe otra:")
        print("---Paso 2 (reanudado)---")
        return {"input": corregida}
    print("---Paso 2---")
    return {}


def construir_grafo_dinamico(paso_intermedio, checkpointer=None):
    """Grafo de tres pasos en cadena cuyo paso 2 puede interrumpirse.

    Args:
        paso_intermedio: función del paso 2 (``paso_2`` con ``NodeInterrupt`` o ``paso_2_moderno``).
        checkpointer: guardián de estado; ``None`` para Studio.

    Returns:
        El grafo compilado.
    """
    builder = StateGraph(EstadoEntrada)
    builder.add_node("step_1", paso_1)
    builder.add_node("step_2", paso_intermedio)
    builder.add_node("step_3", paso_3)
    builder.add_edge(START, "step_1")
    builder.add_edge("step_1", "step_2")
    builder.add_edge("step_2", "step_3")
    builder.add_edge("step_3", END)
    return builder.compile(checkpointer=checkpointer)


def demo_dinamico() -> None:
    """Lección 4 · ``NodeInterrupt``: el grafo se detiene solo y se desbloquea cambiando el estado."""
    print("\n===== Lección 4 · Breakpoint dinámico (sin modelo) =====")
    # ``NodeInterrupt`` está marcado como obsoleto desde LangGraph 1.0 (📘, ver la guía): lo usamos porque es
    # el del curso y sigue funcionando; ocultamos solo ese aviso para no ensuciar la salida.
    warnings.filterwarnings("ignore", message=".*NodeInterrupt is deprecated.*")

    grafo = construir_grafo_dinamico(paso_2, MemorySaver())
    hilo = {"configurable": {"thread_id": "dyn-1"}}
    for evento in grafo.stream({"input": "hello world"}, hilo, stream_mode="values"):
        print(evento)
    estado = grafo.get_state(hilo)
    print("Siguiente nodo:", estado.next)
    print("Interrupciones registradas en las tareas:", [i.value for t in estado.tasks for i in t.interrupts])

    print("Reanudar sin cambiar el estado vuelve a ejecutar el paso 2 y se detiene otra vez:")
    for evento in grafo.stream(None, hilo, stream_mode="values"):
        print(evento)
    print("Siguiente nodo:", grafo.get_state(hilo).next)

    grafo.update_state(hilo, {"input": "hi"})  # cambiamos el dato que provoca la interrupción
    for evento in grafo.stream(None, hilo, stream_mode="values"):
        print(evento)
    print("Siguiente nodo:", grafo.get_state(hilo).next, "(vacío = el grafo terminó)")

    print("\n--- 📘 Variante moderna con interrupt() y Command(resume=...) (no es del curso) ---")
    grafo = construir_grafo_dinamico(paso_2_moderno, MemorySaver())
    hilo = {"configurable": {"thread_id": "dyn-2"}}
    resultado = grafo.invoke({"input": "hello world"}, hilo)
    print("Resultado al interrumpirse:", resultado.get("__interrupt__"))
    print("Reanudado con 'hi':", grafo.invoke(Command(resume="hi"), hilo))


# =============================================================================
# LECCIÓN 5 · TIME TRAVEL
# =============================================================================
def demo_viaje() -> None:
    """Lección 5 · Historial de checkpoints, *replay* (reanuda desde uno antiguo) y *fork* (bifurca y reejecuta)."""
    print("\n===== Lección 5 · Time travel (con modelo) =====")
    grafo = construir_agente(obtener_modelo(), MemorySaver())
    hilo = {"configurable": {"thread_id": "tt-1"}}
    ejecutar(grafo, {"messages": HumanMessage(content="Multiplica 2 por 3")}, hilo)

    # Historial: el primer elemento es el estado ACTUAL; hacia el final, más antiguo.
    historial = list(grafo.get_state_history(hilo))
    print(f"\nCheckpoints del hilo: {len(historial)}")
    for i, snap in enumerate(historial):
        print(f"  [{i}] mensajes={len(snap.values.get('messages', []))} next={snap.next}")

    # REPLAY: pasar un checkpoint YA ejecutado reanuda desde ahí. OJO: en las versiones actuales los nodos
    # POSTERIORES al checkpoint se REEJECUTAN (las llamadas al modelo se repiten y pueden dar otro resultado);
    # el vídeo del curso dice que solo se «reproducen». Ver la guía (📘).
    a_reproducir = historial[-2]  # el checkpoint con la entrada humana
    print("\n--- Replay desde:", a_reproducir.config["configurable"]["checkpoint_id"])
    ejecutar(grafo, None, a_reproducir.config)

    # FORK: modificamos ese checkpoint (mismo ``id`` ⇒ sobrescribe) y reejecutamos desde la bifurcación.
    a_bifurcar = historial[-2]
    primer_mensaje = a_bifurcar.values["messages"][0]
    config_fork = grafo.update_state(
        a_bifurcar.config,
        {"messages": [HumanMessage(content="Multiplica 5 por 3", id=primer_mensaje.id)]},
    )
    print("\n--- Fork: nuevo checkpoint", config_fork["configurable"]["checkpoint_id"])
    ejecutar(grafo, None, config_fork)  # este checkpoint es nuevo ⇒ se REEJECUTA el grafo
    print(f"\nCheckpoints del hilo tras bifurcar y reejecutar: {len(list(grafo.get_state_history(hilo)))}")


# =============================================================================
# GRAFOS PARA STUDIO / ``langgraph dev`` (y para la demo del SDK)
# =============================================================================
# Studio aporta su propia persistencia: NO se pasa checkpointer. Solo se crean si hay clave,
# para que importar este archivo nunca falle.
graph_dynamic = construir_grafo_dinamico(paso_2)
if hay_clave():
    graph_agent = construir_agente(obtener_modelo())


# =============================================================================
# SDK DE LANGGRAPH (contra un servidor ya en marcha)
# =============================================================================
def resumir(mensaje: dict) -> str:
    """Resume un mensaje (en formato diccionario del SDK) en una línea.

    Args:
        mensaje: mensaje serializado por la API.

    Returns:
        Texto breve con el tipo, el contenido y las llamadas a herramienta.
    """
    llamadas = [f"{c['name']}({c['args']})" for c in mensaje.get("tool_calls", [])]
    return f"{mensaje.get('type')}: {mensaje.get('content')!r} {llamadas or ''}".strip()


async def volcar(flujo, ultimo_solo: bool = True) -> bool:
    """Consume un flujo del SDK mostrando el último mensaje de cada evento ``values``.

    Args:
        flujo: iterador asíncrono devuelto por ``client.runs.stream``.
        ultimo_solo: si es ``True``, imprime solo el último mensaje de cada estado.

    Returns:
        ``False`` si el servidor devolvió un evento de error; ``True`` en caso contrario.
    """
    async for trozo in flujo:
        if trozo.event == "error":  # p. ej. clave del modelo inválida en el servidor
            print(f"  El servidor devolvió un error: {trozo.data}")
            return False
        mensajes = trozo.data.get("messages", []) if isinstance(trozo.data, dict) else []
        if mensajes:
            print("  ", resumir(mensajes[-1] if ultimo_solo else mensajes))
    return True


async def demo_sdk(url: str = URL_LOCAL) -> None:
    """Repite lo visto en el módulo mediante el SDK: streaming, interrupciones, edición y time travel.

    Necesita un servidor (``langgraph dev``) con los grafos ``agent`` y ``dynamic_breakpoints``.

    Args:
        url: URL base de la API de LangGraph (por defecto, el servidor local de Studio).
    """
    print("\n===== SDK de LangGraph =====")
    try:
        from langgraph_sdk import get_client
    except ImportError:
        print("Se omite: falta el paquete langgraph-sdk (pip install langgraph-sdk).")
        return

    client = get_client(url=url)
    try:
        asistentes = await client.assistants.search()
    except Exception as error:  # servidor apagado, URL errónea…
        print(f"Se omite: no hay servidor en {url} ({type(error).__name__}). Lanza antes «langgraph dev».")
        return
    ids = [a["graph_id"] for a in asistentes]
    print("Grafos servidos:", ids)

    if "agent" in ids:
        entrada = {"messages": [HumanMessage(content="Multiplica 2 por 3")]}

        print("\n-- Lección 1 · stream_mode='messages': tipos de evento --")
        hilo = await client.threads.create()
        tipos: Counter = Counter()
        async for trozo in client.runs.stream(hilo["thread_id"], "agent", input=entrada, stream_mode="messages"):
            tipos[trozo.event] += 1
        print("  ", dict(tipos))  # metadata, messages/partial, messages/complete

        print("\n-- Lección 2 · interrupt_before pasado por la API --")
        hilo = await client.threads.create()
        id_hilo = hilo["thread_id"]
        if await volcar(client.runs.stream(id_hilo, "agent", input=entrada, stream_mode="values",
                                           interrupt_before=["tools"])):
            print("   siguiente:", (await client.threads.get_state(id_hilo))["next"])
            print("   -- reanudando con input=None --")
            await volcar(client.runs.stream(id_hilo, "agent", input=None, stream_mode="values",
                                            interrupt_before=["tools"]))

        print("\n-- Lección 3 · editar el último mensaje conservando su id --")
        hilo = await client.threads.create()
        id_hilo = hilo["thread_id"]
        if await volcar(client.runs.stream(id_hilo, "agent", input=entrada, stream_mode="values",
                                           interrupt_before=["assistant"])):
            ultimo = (await client.threads.get_state(id_hilo))["values"]["messages"][-1]
            ultimo["content"] = "No, en realidad multiplica 3 por 3"  # mismo id ⇒ se sobrescribe
            await client.threads.update_state(id_hilo, {"messages": ultimo})
            await volcar(client.runs.stream(id_hilo, "agent", input=None, stream_mode="values",
                                            interrupt_before=["assistant"]))

        print("\n-- Lección 5 · historial, replay y fork con checkpoint_id --")
        hilo = await client.threads.create()
        id_hilo = hilo["thread_id"]
        if await volcar(client.runs.stream(id_hilo, "agent", input=entrada, stream_mode="values")):
            estados = await client.threads.get_history(id_hilo)
            print(f"   checkpoints: {len(estados)}")
            a_reproducir = estados[-2]
            print("   -- replay --")
            await volcar(client.runs.stream(id_hilo, "agent", input=None, stream_mode="values",
                                            checkpoint_id=a_reproducir["checkpoint_id"]))
            mensaje = a_reproducir["values"]["messages"][0]
            bifurcado = await client.threads.update_state(
                id_hilo,
                {"messages": {"type": "human", "content": "Multiplica 3 por 3", "id": mensaje["id"]}},
                checkpoint_id=a_reproducir["checkpoint_id"],
            )
            print("   -- fork (se reejecuta) --")
            await volcar(client.runs.stream(id_hilo, "agent", input=None, stream_mode="values",
                                            checkpoint_id=bifurcado["checkpoint_id"]))

    if "dynamic_breakpoints" in ids:
        print("\n-- Lección 4 · breakpoint dinámico --")
        hilo = await client.threads.create()
        id_hilo = hilo["thread_id"]
        async for trozo in client.runs.stream(id_hilo, "dynamic_breakpoints", input={"input": "hello world"},
                                              stream_mode="values"):
            print("  ", trozo.event, trozo.data)
        print("   siguiente:", (await client.threads.get_state(id_hilo))["next"])
        await client.threads.update_state(id_hilo, {"input": "hi!"})
        async for trozo in client.runs.stream(id_hilo, "dynamic_breakpoints", input=None, stream_mode="values"):
            print("  ", trozo.event, trozo.data)
        print("   siguiente:", (await client.threads.get_state(id_hilo))["next"], "(vacío = terminó)")


# =============================================================================
# PUNTO DE ENTRADA
# =============================================================================
DEMOS_SIN_MODELO = {"streaming": demo_streaming, "dinamico": demo_dinamico}
DEMOS_CON_MODELO = {
    "tokens": demo_tokens,
    "breakpoint": demo_breakpoint,
    "editar": demo_editar,
    "feedback": demo_feedback,
    "viaje": demo_viaje,
}


def main(argumentos: list[str]) -> None:
    """Ejecuta las demos pedidas (o todas, salvo ``sdk``, si no se indica ninguna).

    Args:
        argumentos: nombres de demo: streaming, tokens, breakpoint, editar, feedback, dinamico, viaje, sdk [URL].
    """
    todas = {**DEMOS_SIN_MODELO, **DEMOS_CON_MODELO}
    orden = ["streaming", "tokens", "breakpoint", "editar", "feedback", "dinamico", "viaje"]
    pedidas = [a for a in argumentos if a in todas or a == "sdk"] or orden
    desconocidas = [a for a in argumentos if a not in todas and a != "sdk" and not a.startswith("http")]
    if desconocidas:
        print(f"Demos desconocidas: {desconocidas}. Disponibles: {orden + ['sdk']}")

    for nombre in pedidas:
        if nombre == "sdk":
            url = next((a for a in argumentos if a.startswith("http")), URL_LOCAL)
            asyncio.run(demo_sdk(url))
        elif nombre in DEMOS_CON_MODELO and not hay_clave():
            print(f"\nSe omite «{nombre}»: falta la clave del proveedor de {MODELO} en el .env.")
        else:
            todas[nombre]()


if __name__ == "__main__":
    main(sys.argv[1:])

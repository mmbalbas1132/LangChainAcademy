"""
EJEMPLO FINAL DEL MÓDULO 2 · Tutor de estudio con estado y memoria
===================================================================

Un único programa que reúne TODO lo explicado en el Módulo 2 de «Introduction to
LangGraph - Python». Primero se practican, sin modelo, las piezas del *estado*
(esquemas, reductores, esquemas múltiples) y de la gestión de mensajes; después se
construye un **tutor** con resumen continuo y memoria persistente:

    Lección 1 · State Schema ........ ``TypedDict`` / ``dataclass`` / Pydantic (``demo_esquemas``).
    Lección 2 · State Reducers ...... sobrescritura, ``InvalidUpdateError`` en ramas paralelas,
                                      ``operator.add``, reductor propio que tolera ``None``,
                                      ``add_messages`` (añadir, reescribir por ``id``) y
                                      ``RemoveMessage`` (``demo_reductores``).
    Lección 3 · Multiple Schemas .... estado privado y filtros ``input_schema`` / ``output_schema``
                                      (``demo_esquemas_multiples``).
    Lección 4 · Trim and Filter ..... ``RemoveMessage`` en un nodo, invocar con un subconjunto de
                                      mensajes y ``trim_messages`` (``demo_recorte``).
    Lección 5 · Chatbot con resumen . clave ``summary`` en el estado, nodo que resume y borra,
                                      arista condicional y ``MemorySaver`` (``demo_resumen``).
    Lección 6 · Memoria externa ..... ``SqliteSaver``: el estado sobrevive entre ejecuciones
                                      (``demo_sqlite``).

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY`` para ``recorte``,
  ``resumen`` y ``sqlite``. Las demos ``esquemas``, ``reductores`` y ``multiples`` NO necesitan clave.
* Paquetes: langgraph, langgraph-checkpoint-sqlite, langchain, langchain-openai, pydantic,
  python-dotenv.
* La demo ``sqlite`` crea (si no existe) ``state_db/tutor.db`` en la raíz del curso.

Uso
---
    python 02-Modulo-2-Ejemplo-Final.py                       # todas las demos
    python 02-Modulo-2-Ejemplo-Final.py esquemas reductores   # solo las que no usan modelo
    python 02-Modulo-2-Ejemplo-Final.py resumen               # tutor con resumen (memoria en RAM)
    python 02-Modulo-2-Ejemplo-Final.py sqlite                # tutor con memoria en disco
"""

import operator
import os
import random
import sqlite3
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, Literal

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import (
    AIMessage,
    AnyMessage,
    HumanMessage,
    RemoveMessage,
    SystemMessage,
    trim_messages,
)
from langgraph.checkpoint.memory import MemorySaver
from langgraph.errors import InvalidUpdateError
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.graph.message import add_messages
from pydantic import BaseModel, ValidationError, field_validator
from typing_extensions import TypedDict

load_dotenv()  # Busca el .env hacia arriba desde esta carpeta

# En Windows la consola puede no admitir ciertos símbolos: forzamos UTF-8.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Carpeta raíz del curso (esta carpeta está un nivel por debajo): las rutas NUNCA dependen
# del directorio desde el que se lance el script.
RAIZ_CURSO = Path(__file__).resolve().parent.parent
RUTA_BD = RAIZ_CURSO / "state_db" / "tutor.db"

# -----------------------------------------------------------------------------
# MODELO (se cambia en UNA sola línea)
# -----------------------------------------------------------------------------
# Por defecto, el del curso: OpenAI gpt-4o (con temperature=0).
# Alternativa con DeepSeek (requiere ``pip install langchain-deepseek`` y DEEPSEEK_API_KEY):
#     MODELO = "deepseek:deepseek-chat"
# Límites: no está probado con DeepSeek; el resumen y el chat no usan salida estructurada.
MODELO = "openai:gpt-4o"

MAX_TOKENS_RECORTE = 40   # presupuesto de tokens que se deja ver al modelo en la demo de recorte
UMBRAL_RESUMEN = 6        # se resume cuando el estado supera este número de mensajes (como en el curso)
MENSAJES_A_CONSERVAR = 2  # tras resumir, se conservan solo los N mensajes más recientes
INSTRUCCIONES = "Eres un tutor paciente. Responde siempre en español de España y de forma breve."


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


# =============================================================================
# LECCIÓN 1 · ESQUEMAS DE ESTADO: TypedDict, dataclass y Pydantic
# =============================================================================
class EstadoTypedDict(TypedDict):
    """Esquema con ``TypedDict``: flexible, SIN validación en ejecución."""

    name: str
    mood: Literal["contento", "triste"]


@dataclass
class EstadoDataclass:
    """Esquema con ``dataclass``: sintaxis concisa (``state.name``), sin validación en ejecución."""

    name: str
    mood: Literal["contento", "triste"]


class EstadoPydantic(BaseModel):
    """Esquema con Pydantic: VALIDA los datos de entrada del grafo."""

    name: str
    mood: str  # «contento» o «triste»

    @field_validator("mood")
    @classmethod
    def validar_mood(cls, valor: str) -> str:
        """Comprueba que el ánimo sea uno de los permitidos.

        Args:
            valor: texto recibido.

        Returns:
            El mismo valor si es válido.

        Raises:
            ValueError: si no es «contento» ni «triste».
        """
        if valor not in ("contento", "triste"):
            raise ValueError("El ánimo debe ser «contento» o «triste»")
        return valor


def decidir_animo(state) -> Literal["node_2", "node_3"]:
    """Arista condicional de juguete: reparte al 50 % entre los nodos 2 y 3.

    Args:
        state: estado actual (no se usa).

    Returns:
        ``"node_2"`` o ``"node_3"``.
    """
    return "node_2" if random.random() < 0.5 else "node_3"


def construir_grafo_animo(esquema, acceso_por_atributo: bool):
    """Construye el grafo ``node_1 → (node_2 | node_3)`` para cualquiera de los tres esquemas.

    Args:
        esquema: ``EstadoTypedDict``, ``EstadoDataclass`` o ``EstadoPydantic``.
        acceso_por_atributo: ``True`` para dataclass y Pydantic (``state.name``);
            ``False`` para ``TypedDict`` (``state["name"]``).

    Returns:
        Grafo compilado.
    """

    def node_1(state) -> dict:
        nombre = state.name if acceso_por_atributo else state["name"]
        return {"name": nombre + " está ..."}

    builder = StateGraph(esquema)
    builder.add_node("node_1", node_1)
    builder.add_node("node_2", lambda state: {"mood": "contento"})
    builder.add_node("node_3", lambda state: {"mood": "triste"})
    builder.add_edge(START, "node_1")
    builder.add_conditional_edges("node_1", decidir_animo)
    builder.add_edge("node_2", END)
    builder.add_edge("node_3", END)
    return builder.compile()


def demo_esquemas() -> None:
    """Lección 1: los tres esquemas y qué validan (o no) en ejecución."""
    print("\n===== Lección 1 · Esquemas de estado (sin modelo) =====")
    print("TypedDict →", construir_grafo_animo(EstadoTypedDict, False).invoke({"name": "Manuel"}))
    print("dataclass →", construir_grafo_animo(EstadoDataclass, True).invoke(EstadoDataclass("Manuel", "triste")))

    # Ni TypedDict ni dataclass comprueban el tipo en ejecución: «enfadado» pasa sin error.
    print("dataclass con valor inválido (sin error):", EstadoDataclass(name="Manuel", mood="enfadado"))

    # Pydantic sí valida: el estado inválido lanza ValidationError.
    try:
        EstadoPydantic(name="Manuel", mood="enfadado")
    except ValidationError as error:
        print("Pydantic rechaza «enfadado»:", error.errors()[0]["msg"])

    grafo = construir_grafo_animo(EstadoPydantic, True)
    print("Pydantic válido →", grafo.invoke(EstadoPydantic(name="Manuel", mood="triste")))
    try:  # la validación del grafo se aplica a la ENTRADA
        grafo.invoke({"name": "Manuel", "mood": "enfadado"})
    except ValidationError:
        print("El grafo también rechaza una entrada inválida.")
    print("(La salida del grafo es un diccionario, no una instancia del modelo Pydantic.)")


# =============================================================================
# LECCIÓN 2 · REDUCTORES
# =============================================================================
def reduce_list(left: list | None, right: list | None) -> list:
    """Reductor propio: combina dos listas tolerando ``None`` en cualquiera de ellas.

    Args:
        left: lista que ya hay en el estado, o ``None``.
        right: lista de la actualización, o ``None``.

    Returns:
        Una lista nueva con los elementos de ambas (``None`` cuenta como lista vacía).
    """
    return (left or []) + (right or [])


class EstadoSobrescribe(TypedDict):
    """Sin reductor: cada actualización SOBRESCRIBE el valor."""

    foo: int


class EstadoAcumula(TypedDict):
    """Con ``operator.add``: las listas se CONCATENAN."""

    foo: Annotated[list[int], operator.add]


class EstadoReductorPropio(TypedDict):
    """Con un reductor propio que tolera ``None``."""

    foo: Annotated[list[int], reduce_list]


def construir_ramas_paralelas(esquema, lista: bool):
    """Grafo ``node_1 → (node_2 ‖ node_3)`` donde ambos nodos finales escriben la MISMA clave.

    Args:
        esquema: esquema de estado con la clave ``foo``.
        lista: ``True`` si ``foo`` es una lista (cada nodo añade ``[último + 1]``).

    Returns:
        Grafo compilado.
    """

    def incrementar(state) -> dict:
        return {"foo": [state["foo"][-1] + 1]} if lista else {"foo": state["foo"] + 1}

    builder = StateGraph(esquema)
    for nombre in ("node_1", "node_2", "node_3"):
        builder.add_node(nombre, incrementar)
    builder.add_edge(START, "node_1")
    builder.add_edge("node_1", "node_2")   # node_2 y node_3 se ejecutan en el MISMO paso (en paralelo)
    builder.add_edge("node_1", "node_3")
    builder.add_edge("node_2", END)
    builder.add_edge("node_3", END)
    return builder.compile()


def demo_reductores() -> None:
    """Lección 2: sobrescritura, ramas paralelas, reductores y manejo de mensajes por ``id``."""
    print("\n===== Lección 2 · Reductores (sin modelo) =====")

    # 2.1 Sin reductor se sobrescribe: foo pasa de 1 a 2.
    builder = StateGraph(EstadoSobrescribe)
    builder.add_node("node_1", lambda state: {"foo": state["foo"] + 1})
    builder.add_edge(START, "node_1")
    builder.add_edge("node_1", END)
    print("Sobrescritura:", builder.compile().invoke({"foo": 1}))

    # 2.2 Dos nodos paralelos escriben la misma clave sin reductor → ambigüedad → error.
    try:
        construir_ramas_paralelas(EstadoSobrescribe, lista=False).invoke({"foo": 1})
    except InvalidUpdateError as error:
        print("InvalidUpdateError (sin reductor, ramas paralelas):", str(error).splitlines()[0])

    # 2.3 Con operator.add las dos escrituras se concatenan y no hay conflicto.
    print("operator.add:", construir_ramas_paralelas(EstadoAcumula, lista=True).invoke({"foo": [1]}))

    # 2.4 Un valor None rompe operator.add, pero no el reductor propio.
    def node_1(state) -> dict:
        return {"foo": [2]}

    for esquema in (EstadoAcumula, EstadoReductorPropio):
        builder = StateGraph(esquema)
        builder.add_node("node_1", node_1)
        builder.add_edge(START, "node_1")
        builder.add_edge("node_1", END)
        try:
            print(f"{esquema.__name__} con None →", builder.compile().invoke({"foo": None}))
        except TypeError as error:
            print(f"{esquema.__name__} con None → TypeError: {error}")

    # 2.5 add_messages: añadir, reescribir por id y borrar con RemoveMessage.
    inicial = [AIMessage("¡Hola! ¿En qué puedo ayudarte?", name="Modelo", id="1"),
               HumanMessage("Busco información sobre biología marina.", name="Manuel", id="2")]
    print("añadir  →", [m.content for m in add_messages(inicial, AIMessage("¿Qué te interesa?", id="3"))])
    print("reescribir (mismo id=2) →",
          [m.content for m in add_messages(inicial, HumanMessage("Busco información sobre ballenas.", id="2"))])
    mensajes = [AIMessage("Hola.", id="1"), HumanMessage("Hola.", id="2"),
                AIMessage("¿Dices que investigabas mamíferos marinos?", id="3"),
                HumanMessage("Sí, conozco las ballenas. ¿Qué otros debería estudiar?", id="4")]
    borrar = [RemoveMessage(id=m.id) for m in mensajes[:-2]]
    print("RemoveMessage → quedan:", [m.id for m in add_messages(mensajes, borrar)])


# =============================================================================
# LECCIÓN 3 · ESQUEMAS MÚLTIPLES: estado privado y filtros de entrada/salida
# =============================================================================
class EstadoGeneral(TypedDict):
    """Estado global (el que se devuelve al usuario salvo que se filtre)."""

    foo: int


class EstadoPrivado(TypedDict):
    """Estado privado: solo lo intercambian los nodos; no forma parte del estado global."""

    baz: int


class EntradaPregunta(TypedDict):
    """Filtro de entrada: el usuario solo aporta la pregunta."""

    question: str


class SalidaRespuesta(TypedDict):
    """Filtro de salida: el usuario solo recibe la respuesta."""

    answer: str


class EstadoCompleto(TypedDict):
    """Estado interno completo con notas que el usuario no ve."""

    question: str
    answer: str
    notes: str


def demo_esquemas_multiples() -> None:
    """Lección 3: estado privado entre nodos y filtros ``input_schema`` / ``output_schema``."""
    print("\n===== Lección 3 · Esquemas múltiples (sin modelo) =====")

    # 3.1 Estado privado: node_1 escribe «baz» (privado) y node_2 lo lee y escribe «foo».
    def node_1(state: EstadoGeneral) -> EstadoPrivado:
        return {"baz": state["foo"] + 1}

    def node_2(state: EstadoPrivado) -> EstadoGeneral:
        return {"foo": state["baz"] + 1}

    builder = StateGraph(EstadoGeneral)
    builder.add_node("node_1", node_1)
    builder.add_node("node_2", node_2)
    builder.add_edge(START, "node_1")
    builder.add_edge("node_1", "node_2")
    builder.add_edge("node_2", END)
    print("Estado privado → la salida solo trae «foo»:", builder.compile().invoke({"foo": 1}))

    # 3.2 Sin filtros se devuelve el estado completo, con las notas internas.
    def pensar(state: EstadoCompleto) -> dict:
        return {"answer": "adiós", "notes": "... el usuario se llama Manuel"}

    def responder(state: EstadoCompleto) -> dict:
        return {"answer": "adiós, Manuel"}

    sin_filtros = StateGraph(EstadoCompleto)
    sin_filtros.add_node("thinking_node", pensar)
    sin_filtros.add_node("answer_node", responder)
    sin_filtros.add_edge(START, "thinking_node")
    sin_filtros.add_edge("thinking_node", "answer_node")
    sin_filtros.add_edge("answer_node", END)
    print("Sin filtros   →", sin_filtros.compile().invoke({"question": "hola"}))

    # 3.3 Con input_schema y output_schema el usuario solo ve pregunta → respuesta.
    con_filtros = StateGraph(EstadoCompleto, input_schema=EntradaPregunta, output_schema=SalidaRespuesta)
    con_filtros.add_node("thinking_node", pensar)
    con_filtros.add_node("answer_node", responder)
    con_filtros.add_edge(START, "thinking_node")
    con_filtros.add_edge("thinking_node", "answer_node")
    con_filtros.add_edge("answer_node", END)
    print("Con filtros   →", con_filtros.compile().invoke({"question": "hola"}))


# =============================================================================
# LECCIÓN 4 · RECORTAR Y FILTRAR MENSAJES
# =============================================================================
def mensajes_de_ejemplo() -> list[AnyMessage]:
    """Conversación de ejemplo con un preámbulo inútil al principio.

    Returns:
        Lista de mensajes con ``id`` (necesarios para poder borrarlos).
    """
    return [AIMessage("Hola.", name="Tutor", id="1"),
            HumanMessage("Hola.", name="Manuel", id="2"),
            AIMessage("¿Dices que estabas investigando mamíferos marinos?", name="Tutor", id="3"),
            HumanMessage("Sí, conozco las ballenas. ¿Qué otros debería estudiar?", name="Manuel", id="4")]


def demo_recorte() -> None:
    """Lección 4: tres formas de reducir lo que ve el modelo (borrar, filtrar y recortar)."""
    print("\n===== Lección 4 · Recortar y filtrar mensajes =====")
    llm = obtener_modelo()

    # 4.1 Borrar de verdad del estado con RemoveMessage (y el reductor add_messages).
    def filtrar(state: MessagesState) -> dict:
        return {"messages": [RemoveMessage(id=m.id) for m in state["messages"][:-2]]}

    def nodo_chat(state: MessagesState) -> dict:
        return {"messages": [llm.invoke(state["messages"])]}

    builder = StateGraph(MessagesState)
    builder.add_node("filter", filtrar)
    builder.add_node("chat_model", nodo_chat)
    builder.add_edge(START, "filter")
    builder.add_edge("filter", "chat_model")
    builder.add_edge("chat_model", END)
    salida = builder.compile().invoke({"messages": mensajes_de_ejemplo()})
    print("RemoveMessage → el estado queda con", len(salida["messages"]), "mensajes (2 + la respuesta):")
    for m in salida["messages"]:
        m.pretty_print()

    # 4.2 Filtrar SIN tocar el estado: el modelo solo ve el último mensaje.
    def nodo_ultimo(state: MessagesState) -> dict:
        return {"messages": [llm.invoke(state["messages"][-1:])]}

    builder = StateGraph(MessagesState)
    builder.add_node("chat_model", nodo_ultimo)
    builder.add_edge(START, "chat_model")
    builder.add_edge("chat_model", END)
    mensajes = mensajes_de_ejemplo() + [HumanMessage("Cuéntame más sobre los narvales.", name="Manuel")]
    salida = builder.compile().invoke({"messages": mensajes})
    print(f"Último mensaje → el estado conserva {len(salida['messages'])} mensajes; el modelo solo vio 1.")

    # 4.3 Recortar por tokens con trim_messages. En el curso el contador es el propio modelo
    # (token_counter=ChatOpenAI(...)); aquí se usa el contador aproximado, que funciona sin red.
    def recortar(mensajes: list[AnyMessage]) -> list[AnyMessage]:
        return trim_messages(mensajes, max_tokens=MAX_TOKENS_RECORTE, strategy="last",
                             token_counter="approximate", allow_partial=False)

    mensajes.append(HumanMessage("Cuéntame dónde viven las orcas.", name="Manuel"))
    print(f"trim_messages (max_tokens={MAX_TOKENS_RECORTE}): de {len(mensajes)} mensajes "
          f"se conservan {len(recortar(mensajes))}.")

    def nodo_recorte(state: MessagesState) -> dict:
        return {"messages": [llm.invoke(recortar(state["messages"]))]}

    builder = StateGraph(MessagesState)
    builder.add_node("chat_model", nodo_recorte)
    builder.add_edge(START, "chat_model")
    builder.add_edge("chat_model", END)
    builder.compile().invoke({"messages": mensajes})
    print("El nodo invocó al modelo con la lista recortada (el estado sigue completo).")


# =============================================================================
# LECCIONES 5 y 6 · TUTOR CON RESUMEN CONTINUO Y MEMORIA
# =============================================================================
class State(MessagesState):
    """Estado del tutor: los mensajes (``add_messages``) y un resumen continuo."""

    summary: str


def construir_tutor(modelo, checkpointer):
    """Construye el tutor: conversa y, si el historial es largo, lo resume y lo poda.

    Args:
        modelo: modelo de chat.
        checkpointer: ``MemorySaver`` (RAM) o ``SqliteSaver`` (disco).

    Returns:
        Grafo compilado con el *checkpointer* indicado.
    """

    def call_model(state: State) -> dict:
        """Nodo de conversación: inyecta el resumen (si existe) antes de los mensajes."""
        mensajes = [SystemMessage(content=INSTRUCCIONES)]
        resumen = state.get("summary", "")
        if resumen:
            mensajes.append(SystemMessage(content=f"Resumen de la conversación anterior: {resumen}"))
        return {"messages": modelo.invoke(mensajes + state["messages"])}

    def summarize_conversation(state: State) -> dict:
        """Nodo de resumen: crea o amplía el resumen y borra los mensajes antiguos."""
        resumen = state.get("summary", "")
        if resumen:
            peticion = (f"Este es el resumen de la conversación hasta ahora: {resumen}\n\n"
                        "Amplíalo teniendo en cuenta los mensajes nuevos de arriba:")
        else:
            peticion = "Crea un resumen de la conversación de arriba:"
        respuesta = modelo.invoke(state["messages"] + [HumanMessage(content=peticion)])
        # Se borran todos los mensajes menos los más recientes (el ``id`` identifica cada uno).
        borrar = [RemoveMessage(id=m.id) for m in state["messages"][:-MENSAJES_A_CONSERVAR]]
        return {"summary": respuesta.content, "messages": borrar}

    def should_continue(state: State) -> Literal["summarize_conversation", "__end__"]:
        """Arista condicional: resume si hay más de ``UMBRAL_RESUMEN`` mensajes; si no, termina."""
        return "summarize_conversation" if len(state["messages"]) > UMBRAL_RESUMEN else END

    workflow = StateGraph(State)
    workflow.add_node("conversation", call_model)
    workflow.add_node(summarize_conversation)       # el nombre del nodo es el de la función
    workflow.add_edge(START, "conversation")
    workflow.add_conditional_edges("conversation", should_continue)
    workflow.add_edge("summarize_conversation", END)
    return workflow.compile(checkpointer=checkpointer)


def conversar(grafo, config: dict, texto: str) -> None:
    """Envía un mensaje al tutor e imprime su respuesta.

    Args:
        grafo: tutor compilado.
        config: configuración con el ``thread_id``.
        texto: mensaje del usuario.
    """
    print(f"\n> Tú: {texto}")
    salida = grafo.invoke({"messages": [HumanMessage(content=texto)]}, config)
    salida["messages"][-1].pretty_print()


def demo_resumen() -> None:
    """Lección 5: resumen continuo con memoria en RAM (se pierde al terminar el programa)."""
    print("\n===== Lección 5 · Tutor con resumen y MemorySaver =====")
    tutor = construir_tutor(obtener_modelo(), MemorySaver())
    config = {"configurable": {"thread_id": "1"}}
    for texto in ("¡Hola! Soy Manuel.", "¿Cómo me llamo?", "Me gusta el Racing de Ferrol.",
                  "Me gusta mucho Racing de Ferrol, ¿sabes quién es su entrenador?"):
        conversar(tutor, config, texto)
        print("  (resumen actual:", repr(tutor.get_state(config).values.get("summary", "")), ")")


def abrir_checkpointer_sqlite(ruta: Path):
    """Abre (o crea) la base de datos SQLite y devuelve un ``SqliteSaver``.

    Args:
        ruta: archivo de la base de datos.

    Returns:
        Tupla ``(conexión, SqliteSaver)``; hay que cerrar la conexión al terminar.
    """
    from langgraph.checkpoint.sqlite import SqliteSaver

    ruta.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(ruta), check_same_thread=False)
    return conn, SqliteSaver(conn)


def demo_sqlite() -> None:
    """Lección 6: memoria en disco; cada ejecución del programa continúa el mismo hilo."""
    print("\n===== Lección 6 · Tutor con memoria externa (SQLite) =====")
    try:
        import langgraph.checkpoint.sqlite  # noqa: F401
    except ImportError:
        print("Se omite: falta el paquete langgraph-checkpoint-sqlite (pip install langgraph-checkpoint-sqlite).")
        return

    config = {"configurable": {"thread_id": "tutor-sqlite"}}

    # «Sesión» 1: abrimos la base de datos y conversamos.
    conn, memoria = abrir_checkpointer_sqlite(RUTA_BD)
    tutor = construir_tutor(obtener_modelo(), memoria)
    previos = len(tutor.get_state(config).values.get("messages", []))
    print(f"Base de datos: {RUTA_BD}\nMensajes ya guardados en el hilo de ejecuciones anteriores: {previos}")
    conversar(tutor, config, "Hola, soy Manuel. ¿Qué recuerdas de mí?")
    conn.close()

    # «Sesión» 2: conexión y grafo NUEVOS (como tras reiniciar el notebook); el estado sigue en disco.
    conn, memoria = abrir_checkpointer_sqlite(RUTA_BD)
    tutor = construir_tutor(obtener_modelo(), memoria)
    estado = tutor.get_state(config)
    print(f"\nTras «reiniciar»: el hilo conserva {len(estado.values['messages'])} mensajes "
          f"y resumen = {estado.values.get('summary', '') != ''}.")
    conn.close()
    print("Para empezar de cero, borra el archivo anterior o usa otro thread_id.")


# =============================================================================
# PUNTO DE ENTRADA
# =============================================================================
DEMOS_SIN_MODELO = {"esquemas": demo_esquemas, "reductores": demo_reductores, "multiples": demo_esquemas_multiples}
DEMOS_CON_MODELO = {"recorte": demo_recorte, "resumen": demo_resumen, "sqlite": demo_sqlite}


def main(argumentos: list[str]) -> None:
    """Ejecuta las demos pedidas (o todas si no se indica ninguna).

    Args:
        argumentos: nombres de demo: esquemas, reductores, multiples, recorte, resumen, sqlite.
    """
    todas = {**DEMOS_SIN_MODELO, **DEMOS_CON_MODELO}
    pedidas = [a for a in argumentos if a in todas] or list(todas)
    desconocidas = [a for a in argumentos if a not in todas]
    if desconocidas:
        print(f"Demos desconocidas: {desconocidas}. Disponibles: {list(todas)}")
    for nombre in pedidas:
        if nombre in DEMOS_CON_MODELO and not hay_clave():
            print(f"\nSe omite «{nombre}»: falta la clave del proveedor de {MODELO} en el .env.")
        else:
            todas[nombre]()


if __name__ == "__main__":
    main(sys.argv[1:])

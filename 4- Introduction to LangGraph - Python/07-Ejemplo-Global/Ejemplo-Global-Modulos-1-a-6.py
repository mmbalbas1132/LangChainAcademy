"""
EJEMPLO GLOBAL · Asistente de tareas con investigación, memoria y aprobación humana
===================================================================================

Un único programa que reúne las ideas clave de los SEIS módulos de «Introduction to LangGraph -
Python» en una sola aplicación: un asistente que **investiga** un tema con varios analistas en
paralelo, **calcula** presupuestos, **recuerda** tus tareas entre conversaciones y **te pide permiso**
antes de crear una tarea nueva. Se puede ejecutar en el propio proceso o servir con ``langgraph dev``.

    Módulo 1 · Introducción ............ ``StateGraph``, nodos, aristas condicionales, herramientas
                                         (``ToolNode``) y el bucle agente ↔ herramientas.
    Módulo 2 · Estado y memoria ........ ``Estado`` con reductores (``add_messages``), resumen de la
                                         conversación con ``RemoveMessage`` y *checkpointers*
                                         (``MemorySaver`` y SQLite en disco).
    Módulo 3 · UX y Human-in-the-Loop .. ``stream_mode="updates"``, *breakpoint* con ``interrupt_before``,
                                         ``update_state(as_node=…)``, historial, repetición y bifurcación.
    Módulo 4 · Construyendo tu asistente  Paralelización y *map-reduce* con ``Send`` y subgrafo con
                                         ``input_schema``/``output_schema`` (los analistas).
    Módulo 5 · Memoria a largo plazo ... ``BaseStore``: las tareas se guardan por usuario y se recuperan
                                         en conversaciones nuevas.
    Módulo 6 · Despliegue .............. ``Configuration`` (assistants), ``graph_global`` para
                                         ``langgraph.json`` y cliente del SDK (``demo_sdk``).

Lo que NO se repite aquí para que el programa siga siendo legible: Trustcall y los esquemas de perfil
(Módulo 5), los *breakpoints* dinámicos (Módulo 3) y las búsquedas web de Tavily/Wikipedia (Módulo 4).

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY`` para todas las demos salvo ``mapa``.
* Paquetes: langgraph, langchain, langchain-openai, langgraph-checkpoint-sqlite, python-dotenv y, para
  ``sdk``, langgraph-sdk (y ``langgraph-cli[inmem]`` para ``langgraph dev``).
* Todo se guarda en memoria o en un archivo temporal que se borra: no deja nada en tus carpetas.

Uso
---
    python Ejemplo-Global-Modulos-1-a-6.py                 # lista las demos
    python Ejemplo-Global-Modulos-1-a-6.py mapa            # dibuja los grafos (sin clave)
    python Ejemplo-Global-Modulos-1-a-6.py flujo           # investigar + aprobar + memoria entre hilos
    python Ejemplo-Global-Modulos-1-a-6.py sqlite          # memoria a corto plazo en disco
    python Ejemplo-Global-Modulos-1-a-6.py replay          # historial, repetición y bifurcación
    python Ejemplo-Global-Modulos-1-a-6.py sdk [URL]       # contra «langgraph dev» (URL por defecto :2024)
    python Ejemplo-Global-Modulos-1-a-6.py todas           # mapa + flujo + sqlite + replay
"""

import operator
import os
import sys
import tempfile
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, Any, Literal, Optional

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import (
    HumanMessage,
    RemoveMessage,
    SystemMessage,
    ToolMessage,
)
from langchain_core.outputs import ChatResult
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode
from langgraph.store.base import BaseStore
from langgraph.store.memory import InMemoryStore
from langgraph.types import Send
from pydantic import BaseModel, Field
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
# Límites: no está probado con DeepSeek; el grafo usa llamada a herramientas y
# ``parallel_tool_calls=False`` es un parámetro de OpenAI.
MODELO = "openai:gpt-4o"

URL_LOCAL = "http://127.0.0.1:2024"   # ``langgraph dev``
NOMBRE_GRAFO = "asistente_global"     # nombre del grafo en ``langgraph.json``
IDIOMA = "Responde siempre en español de España."
ID_USUARIO_POR_DEFECTO = "default-user"
ANGULOS = ["histórico", "práctico", "riesgos"]  # los analistas que trabajan en paralelo (Módulo 4)
UMBRAL_RESUMEN = 6                              # a partir de tantos mensajes se resume (Módulo 2)


def obtener_modelo() -> BaseChatModel:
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


class ModeloNulo(BaseChatModel):
    """Modelo de relleno para dibujar los grafos sin clave (no genera texto: lanza un error si se usa)."""

    @property
    def _llm_type(self) -> str:
        """Identificador del tipo de modelo."""
        return "nulo"

    def bind_tools(self, tools, **kwargs):
        """Devuelve el propio modelo (no necesita enlazar herramientas para dibujar el grafo).

        Args:
            tools: herramientas (se ignoran).
            **kwargs: argumentos extra (se ignoran).

        Returns:
            El mismo modelo.
        """
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs) -> ChatResult:
        """Siempre falla: este modelo solo sirve para construir y dibujar el grafo.

        Raises:
            RuntimeError: siempre.
        """
        raise RuntimeError("ModeloNulo no genera respuestas: define OPENAI_API_KEY en el .env")


# =============================================================================
# MÓDULO 6 · CONFIGURACIÓN (lo que cada assistant puede cambiar)
# =============================================================================
@dataclass(kw_only=True)
class Configuration:
    """Campos configurables del asistente (se pasan en ``config["configurable"]``).

    Attributes:
        user_id: nombre del usuario; es el espacio de nombres de sus tareas en el Store.
        rol: instrucciones sobre cómo debe comportarse el asistente (lo que distingue a un assistant).
    """

    user_id: str = ID_USUARIO_POR_DEFECTO
    rol: str = "Eres un asistente de tareas amable y eficiente."


def obtener_configuracion(config: RunnableConfig) -> Configuration:
    """Lee ``Configuration`` de la configuración de la ejecución.

    Si ``user_id`` falta o llega vacío (``langgraph dev`` lo entrega como cadena vacía), usa el
    valor por defecto: el Store rechaza espacios de nombres con etiquetas vacías.

    Args:
        config: configuración de la ejecución.

    Returns:
        La configuración con los valores resueltos.
    """
    configurable = (config or {}).get("configurable", {})
    valores = {k: configurable.get(k) for k in ("user_id", "rol") if configurable.get(k)}
    return Configuration(**valores)


# =============================================================================
# MÓDULO 2 · ESTADO CON REDUCTORES
# =============================================================================
class Estado(MessagesState):
    """Estado del grafo principal.

    ``messages`` (heredado de ``MessagesState``) usa el reductor ``add_messages``.

    Attributes:
        resumen: resumen de la conversación antigua (Módulo 2); se sobrescribe en cada actualización.
        contexto: tareas guardadas del usuario, leídas del Store al empezar cada turno (Módulo 5).
        informes: informes de investigación del turno; el reductor ``operator.add`` los acumula.
    """

    resumen: str
    contexto: str
    informes: Annotated[list[str], operator.add]


# =============================================================================
# MÓDULO 4 · SUBGRAFO DE INVESTIGACIÓN (paralelización + map-reduce con Send)
# =============================================================================
class EntradaInvestigacion(TypedDict):
    """Lo único que recibe el subgrafo."""

    tema: str


class SalidaInvestigacion(TypedDict):
    """Lo único que devuelve el subgrafo (``output_schema``)."""

    informe: str


class EstadoInvestigacion(TypedDict):
    """Estado interno del subgrafo."""

    tema: str
    borradores: Annotated[list[str], operator.add]  # cada analista añade el suyo (reductor)
    informe: str


def construir_subgrafo_investigacion(llm: BaseChatModel):
    """Construye el subgrafo que investiga un tema con varios analistas en paralelo.

    *Map*: ``Send`` lanza un analista por ángulo, todos a la vez. *Reduce*: ``unir`` los sintetiza.

    Args:
        llm: modelo de chat.

    Returns:
        El subgrafo compilado (entrada ``tema``, salida ``informe``).
    """

    def enviar_analistas(state: EstadoInvestigacion) -> list[Send]:
        """Arista condicional: crea un ``Send`` por ángulo (el reparto del *map-reduce*)."""
        return [Send("analista", {"tema": state["tema"], "angulo": angulo}) for angulo in ANGULOS]

    def analista(state: dict) -> dict:
        """Redacta un borrador breve del tema desde un ángulo concreto."""
        respuesta = llm.invoke(
            [
                SystemMessage(content=f"Eres un analista. {IDIOMA} Escribe como máximo tres frases."),
                HumanMessage(content=f"Tema: {state['tema']}. Ángulo: {state['angulo']}."),
            ]
        )
        return {"borradores": [f"[{state['angulo']}] {respuesta.content}"]}

    def unir(state: EstadoInvestigacion) -> dict:
        """Sintetiza los borradores en un único informe (el *reduce*)."""
        borradores = "\n".join(state["borradores"])
        respuesta = llm.invoke(
            [
                SystemMessage(content=f"Sintetiza los borradores en un informe de cinco frases. {IDIOMA}"),
                HumanMessage(content=borradores),
            ]
        )
        return {"informe": respuesta.content}

    builder = StateGraph(EstadoInvestigacion, input_schema=EntradaInvestigacion, output_schema=SalidaInvestigacion)
    builder.add_node("analista", analista)
    builder.add_node("unir", unir)
    builder.add_conditional_edges(START, enviar_analistas, ["analista"])
    builder.add_edge("analista", "unir")
    builder.add_edge("unir", END)
    return builder.compile()


# =============================================================================
# MÓDULO 1 · HERRAMIENTAS Y GRAFO PRINCIPAL
# =============================================================================
class CrearTarea(BaseModel):
    """Crea una tarea nueva en la lista del usuario (requiere su aprobación)."""

    titulo: str = Field(description="Qué hay que hacer")
    fecha_limite: str = Field(default="", description="Fecha límite en texto libre (puede quedar vacía)")


SISTEMA = """{rol} {idioma}

Dispones de estas herramientas:
- calcular_presupuesto: suma precios y aplica un descuento.
- investigar_tema: pide a varios analistas un informe sobre un tema.
- CrearTarea: añade una tarea a la lista del usuario (él debe aprobarla).

Tareas guardadas del usuario (memoria a largo plazo):
<tareas>
{contexto}
</tareas>

Resumen de la conversación anterior:
<resumen>
{resumen}
</resumen>

Usa las herramientas solo cuando hagan falta y responde con naturalidad."""


def construir_grafo(llm: BaseChatModel, checkpointer=None, store=None):
    """Construye el asistente completo.

    Flujo: ``cargar_memoria`` → ``asistente`` → (``herramientas`` | ``herramienta_tarea`` | ``resumir``).
    El grafo se detiene **antes** de ``herramienta_tarea`` (``interrupt_before``) para pedir permiso.

    Cuando se sirve con ``langgraph dev``/Docker no se pasan ``checkpointer`` ni ``store``: los aporta
    la plataforma.

    Args:
        llm: modelo de chat con soporte de llamada a herramientas.
        checkpointer: memoria a corto plazo (necesaria para el *breakpoint* fuera del servidor).
        store: memoria a largo plazo (fuera del servidor).

    Returns:
        El grafo compilado.
    """
    subgrafo = construir_subgrafo_investigacion(llm)

    @tool
    def calcular_presupuesto(precios: list[float], descuento_pct: float = 0.0) -> str:
        """Suma una lista de precios y aplica un descuento en porcentaje.

        Args:
            precios: importes a sumar.
            descuento_pct: descuento en porcentaje (0 a 100).

        Returns:
            El total con y sin descuento.
        """
        total = sum(precios)
        con_descuento = total * (1 - descuento_pct / 100)
        return f"Total sin descuento: {total:.2f} · con {descuento_pct:g}% de descuento: {con_descuento:.2f}"

    @tool
    def investigar_tema(tema: str) -> str:
        """Investiga un tema con varios analistas en paralelo y devuelve un informe breve.

        Args:
            tema: el tema que se quiere investigar.

        Returns:
            El informe sintetizado.
        """
        return subgrafo.invoke({"tema": tema})["informe"]

    herramientas = [calcular_presupuesto, investigar_tema]
    llm_con_herramientas = llm.bind_tools([*herramientas, CrearTarea], parallel_tool_calls=False)

    def cargar_memoria(state: Estado, config: RunnableConfig, store: BaseStore) -> dict:
        """Módulo 5: lee las tareas del usuario del Store y las deja en el estado."""
        user_id = obtener_configuracion(config).user_id
        tareas = store.search(("tareas", user_id))
        contexto = "\n".join(
            f"- {t.value['titulo']}" + (f" (límite: {t.value['fecha_limite']})" if t.value.get("fecha_limite") else "")
            for t in tareas
        )
        return {"contexto": contexto}

    def asistente(state: Estado, config: RunnableConfig) -> dict:
        """Módulo 1: el modelo decide si responder o llamar a una herramienta."""
        cfg = obtener_configuracion(config)
        sistema = SISTEMA.format(
            rol=cfg.rol,
            idioma=IDIOMA,
            contexto=state.get("contexto") or "(ninguna)",
            resumen=state.get("resumen") or "(sin resumen)",
        )
        respuesta = llm_con_herramientas.invoke([SystemMessage(content=sistema)] + state["messages"])
        return {"messages": [respuesta]}

    def herramienta_tarea(state: Estado, config: RunnableConfig, store: BaseStore) -> dict:
        """Módulos 3 y 5: crea la tarea en el Store. Solo se ejecuta si el usuario la ha aprobado."""
        user_id = obtener_configuracion(config).user_id
        llamada = state["messages"][-1].tool_calls[0]
        store.put(("tareas", user_id), str(uuid.uuid4()), dict(llamada["args"]))
        mensaje = ToolMessage(content=f"Tarea creada: {llamada['args']['titulo']}", tool_call_id=llamada["id"])
        return {"messages": [mensaje]}

    def resumir(state: Estado) -> dict:
        """Módulo 2: si la conversación es larga, resume lo antiguo y lo borra con ``RemoveMessage``.

        Se conserva desde el último mensaje humano en adelante, para no dejar un ``ToolMessage`` huérfano.
        """
        mensajes = state["messages"]
        if len(mensajes) <= UMBRAL_RESUMEN:
            return {}
        ultimo_humano = max(i for i, m in enumerate(mensajes) if isinstance(m, HumanMessage))
        antiguos = mensajes[:ultimo_humano]
        if not antiguos:
            return {}
        previo = state.get("resumen") or ""
        peticion = HumanMessage(content=f"Resumen anterior: {previo}\nAmplíalo con la conversación de arriba, en pocas frases.")
        nuevo = llm.invoke([SystemMessage(content=f"Resume la conversación. {IDIOMA}"), *antiguos, peticion])
        return {"resumen": nuevo.content, "messages": [RemoveMessage(id=m.id) for m in antiguos]}

    def enrutar(state: Estado) -> Literal["herramientas", "herramienta_tarea", "resumir"]:
        """Arista condicional: ¿hay que llamar a una herramienta? ¿a cuál?"""
        ultimo = state["messages"][-1]
        if not ultimo.tool_calls:
            return "resumir"
        if ultimo.tool_calls[0]["name"] == "CrearTarea":
            return "herramienta_tarea"
        return "herramientas"

    # ``config_schema`` publica los campos configurables (Studio y los assistants los usan). Es lo que
    # usa el curso; en LangGraph 1.x está obsoleto (avisa) a favor de ``context_schema`` (no probado aquí).
    builder = StateGraph(Estado, config_schema=Configuration)
    builder.add_node("cargar_memoria", cargar_memoria)
    builder.add_node("asistente", asistente)
    builder.add_node("herramientas", ToolNode(herramientas))
    builder.add_node("herramienta_tarea", herramienta_tarea)
    builder.add_node("resumir", resumir)
    builder.add_edge(START, "cargar_memoria")
    builder.add_edge("cargar_memoria", "asistente")
    builder.add_conditional_edges("asistente", enrutar)
    builder.add_edge("herramientas", "asistente")
    builder.add_edge("herramienta_tarea", "asistente")
    builder.add_edge("resumir", END)
    return builder.compile(checkpointer=checkpointer, store=store, interrupt_before=["herramienta_tarea"])


# Grafo para el servidor (``langgraph.json`` apunta a ``...:graph_global``). Sin checkpointer ni store:
# la plataforma los aporta. Solo se construye si hay clave, para poder importar el fichero sin ella.
graph_global = construir_grafo(obtener_modelo()) if hay_clave() else None


# =============================================================================
# UTILIDADES DE LAS DEMOS
# =============================================================================
def avanzar(grafo, entrada: Optional[dict], config: dict) -> None:
    """Ejecuta el grafo e imprime cada actualización de nodo (Módulo 3: ``stream_mode="updates"``).

    Args:
        grafo: grafo compilado.
        entrada: entrada del grafo, o ``None`` para continuar desde el último *checkpoint*.
        config: configuración con ``thread_id`` y ``user_id``.
    """
    for evento in grafo.stream(entrada, config, stream_mode="updates"):
        for nodo, cambios in evento.items():
            ultimo = (cambios or {}).get("messages", [None])[-1] if cambios else None
            texto = getattr(ultimo, "content", "") if ultimo is not None else ""
            llamadas = getattr(ultimo, "tool_calls", None)
            detalle = f"llama a {[c['name'] for c in llamadas]}" if llamadas else (texto[:110].replace("\n", " ") or "·")
            print(f"  [{nodo}] {detalle}")


def aprobar_tarea() -> bool:
    """Pregunta al usuario si aprueba la acción pendiente; sin terminal interactiva, la aprueba.

    Returns:
        ``True`` si se aprueba.
    """
    if sys.stdin is not None and sys.stdin.isatty():
        return input("  ¿Apruebas crear esta tarea? [s/N] ").strip().lower() in ("s", "si", "sí", "y")
    print("  (sin terminal interactiva: se aprueba automáticamente)")
    return True


def resolver_aprobacion(grafo, config: dict) -> None:
    """Si el grafo está parado antes de ``herramienta_tarea``, pide permiso y continúa o rechaza.

    Aprobar = continuar con ``stream(None, config)``. Rechazar = escribir un ``ToolMessage`` con
    ``update_state(as_node="herramienta_tarea")``, como si ese nodo ya hubiera respondido, y continuar.

    Args:
        grafo: grafo compilado con *checkpointer*.
        config: configuración del hilo.
    """
    estado = grafo.get_state(config)
    while estado.next == ("herramienta_tarea",):
        llamada = estado.values["messages"][-1].tool_calls[0]
        print(f"  ⏸  El grafo se ha parado antes de «herramienta_tarea». Tarea propuesta: {llamada['args']}")
        if aprobar_tarea():
            avanzar(grafo, None, config)
        else:
            rechazo = ToolMessage(content="El usuario ha rechazado crear la tarea.", tool_call_id=llamada["id"])
            grafo.update_state(config, {"messages": [rechazo]}, as_node="herramienta_tarea")
            avanzar(grafo, None, config)
        estado = grafo.get_state(config)


# =============================================================================
# DEMOS
# =============================================================================
def demo_mapa() -> None:
    """Dibuja (Mermaid) el grafo principal y el subgrafo de investigación. No usa modelo ni red."""
    print("\n===== Mapa de los grafos (Módulos 1, 3 y 4) =====")
    llm = ModeloNulo()
    print("--- Grafo principal ---")
    print(construir_grafo(llm).get_graph().draw_mermaid())
    print("--- Subgrafo de investigación ---")
    print(construir_subgrafo_investigacion(llm).get_graph().draw_mermaid())


def demo_flujo() -> None:
    """Investiga, pide permiso para crear una tarea y la recuerda en otra conversación.

    Módulos: 1 (herramientas), 3 (*breakpoint*), 4 (analistas en paralelo) y 5 (Store entre hilos).
    """
    print("\n===== Flujo completo: investigar, aprobar y recordar =====")
    grafo = construir_grafo(obtener_modelo(), checkpointer=MemorySaver(), store=InMemoryStore())

    print("\n--- Hilo 1 ---")
    config1 = {"configurable": {"thread_id": "1", "user_id": "lance"}}
    avanzar(
        grafo,
        {"messages": [HumanMessage(content="Investiga qué es un despliegue con LangGraph y crea una tarea para probarlo el viernes.")]},
        config1,
    )
    resolver_aprobacion(grafo, config1)  # puede haber que repetirlo si el modelo encadena pasos
    siguiente = grafo.get_state(config1).next
    print("  Estado final del hilo 1: siguiente =", siguiente or "(terminado)")

    print("\n--- Hilo 2 (otra conversación, mismo usuario) ---")
    config2 = {"configurable": {"thread_id": "2", "user_id": "lance"}}
    avanzar(grafo, {"messages": [HumanMessage(content="¿Qué tareas tengo pendientes?")]}, config2)
    print("  Tareas en el Store:", [t.value for t in grafo.store.search(("tareas", "lance"))])
    print("  Contexto del hilo 2:", grafo.get_state(config2).values.get("contexto"))


def demo_sqlite() -> None:
    """Memoria a corto plazo en disco (Módulo 2): un hilo que sobrevive a «cerrar el programa»."""
    print("\n===== Memoria en disco con SQLite (Módulo 2) =====")
    try:
        from langgraph.checkpoint.sqlite import SqliteSaver
    except ImportError:
        print("Se omite: falta langgraph-checkpoint-sqlite (pip install langgraph-checkpoint-sqlite).")
        return
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = str(Path(carpeta) / "memoria.sqlite")
        config = {"configurable": {"thread_id": "sesion", "user_id": "lance"}}
        for sesion, texto in ((1, "Calcula el presupuesto de 120 y 80 euros con un 10% de descuento."), (2, "¿Cuánto me salía en total?")):
            print(f"\n--- Sesión {sesion} (conexión nueva al mismo archivo) ---")
            with SqliteSaver.from_conn_string(ruta) as checkpointer:
                grafo = construir_grafo(obtener_modelo(), checkpointer=checkpointer, store=InMemoryStore())
                avanzar(grafo, {"messages": [HumanMessage(content=texto)]}, config)
                print("  Mensajes en el hilo:", len(grafo.get_state(config).values["messages"]))
    print("\n(la carpeta temporal y el archivo se han borrado)")


def demo_replay() -> None:
    """Historial, repetición y bifurcación de un hilo (Módulo 3, *time travel*; el mismo truco del Módulo 6)."""
    print("\n===== Historial, repetición y bifurcación (Módulo 3) =====")
    grafo = construir_grafo(obtener_modelo(), checkpointer=MemorySaver(), store=InMemoryStore())
    config = {"configurable": {"thread_id": "viaje", "user_id": "lance"}}
    avanzar(grafo, {"messages": [HumanMessage(content="Calcula el presupuesto de 50 y 70 euros.")]}, config)

    historial = list(grafo.get_state_history(config))  # del más reciente al más antiguo
    print(f"\nHistorial: {len(historial)} checkpoints")
    candidatos = [e for e in historial if e.next == ("asistente",) and e.values.get("messages")]
    if not candidatos:
        print("No se encontró el checkpoint buscado.")
        return
    elegido = candidatos[-1]  # el primero de la conversación (justo antes de que el modelo decida)

    print("\n--- Repetición: se vuelve a ejecutar desde ese checkpoint ---")
    avanzar(grafo, None, elegido.config)

    print("\n--- Bifurcación: se reescribe el mensaje (mismo id) y se continúa ---")
    original = elegido.values["messages"][0]
    nueva_config = grafo.update_state(
        elegido.config,
        {"messages": [HumanMessage(content="Calcula el presupuesto de 50 y 70 euros con un 50% de descuento.", id=original.id)]},
    )
    avanzar(grafo, None, nueva_config)


async def demo_sdk(url: str = URL_LOCAL) -> None:
    """Módulo 6: usa el asistente servido con ``langgraph dev`` mediante el SDK.

    Crea un *assistant* con su rol, deja que el grafo se pare en el *breakpoint*, lo reanuda y lee el
    Store del servidor. Necesita ``langgraph.json`` con el grafo ``asistente_global`` (ver la guía).

    Args:
        url: dirección del servidor.
    """
    print("\n===== Módulo 6 · Cliente del SDK =====")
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
    grafos = sorted({a["graph_id"] for a in asistentes})
    if NOMBRE_GRAFO not in grafos:
        print(f"Se omite: el servidor sirve {grafos}, no «{NOMBRE_GRAFO}» (ver la guía, ``langgraph.json``).")
        return

    user_id = "sdk-global"
    asistente = await client.assistants.create(
        NOMBRE_GRAFO,
        config={"configurable": {"user_id": user_id, "rol": "Eres un asistente de tareas breve y directo."}},
    )
    try:
        hilo = await client.threads.create()
        entrada = {"messages": [{"role": "user", "content": "Crea una tarea para llamar al banco el lunes."}]}
        async for evento in client.runs.stream(hilo["thread_id"], asistente["assistant_id"], input=entrada, stream_mode="updates"):
            if evento.event == "error":
                print("Error del servidor:", evento.data)
                return
        estado = await client.threads.get_state(hilo["thread_id"])
        print("Siguiente nodo tras el primer run:", estado["next"])
        if estado["next"] == ["herramienta_tarea"]:
            print("El servidor se paró en el breakpoint: se aprueba y se continúa.")
            async for evento in client.runs.stream(hilo["thread_id"], asistente["assistant_id"], input=None, stream_mode="updates"):
                if evento.event == "error":
                    print("Error del servidor:", evento.data)
                    return
        items = await client.store.search_items(["tareas", user_id])
        print("Tareas en el Store del servidor:", [i["value"] for i in items["items"]])
    finally:
        await client.assistants.delete(asistente["assistant_id"])
        print("Asistente de la demo borrado.")


# =============================================================================
# PROGRAMA PRINCIPAL
# =============================================================================
DEMOS_SIN_MODELO = {"mapa": demo_mapa}
DEMOS_CON_MODELO = {"flujo": demo_flujo, "sqlite": demo_sqlite, "replay": demo_replay}


def main(argumentos: list) -> None:
    """Ejecuta las demos pedidas por la línea de comandos.

    Sin argumentos, lista las demos disponibles.

    Args:
        argumentos: nombres de demos (``mapa``, ``flujo``, ``sqlite``, ``replay``, ``todas``) y,
            opcionalmente, ``sdk [URL]``.
    """
    import asyncio

    pedidas = list(argumentos)
    if not pedidas:
        print("Demos disponibles:", ", ".join([*DEMOS_SIN_MODELO, *DEMOS_CON_MODELO, "sdk [URL]", "todas"]))
        print("Ejemplo: python Ejemplo-Global-Modulos-1-a-6.py mapa")
        return
    if "sdk" in pedidas:
        indice = pedidas.index("sdk")
        resto = pedidas[indice + 1 :]
        url = resto[0] if resto and resto[0].startswith("http") else URL_LOCAL
        asyncio.run(demo_sdk(url))
        pedidas = pedidas[:indice]
    if "todas" in pedidas:
        pedidas = [*DEMOS_SIN_MODELO, *DEMOS_CON_MODELO]

    todas = {**DEMOS_SIN_MODELO, **DEMOS_CON_MODELO}
    for nombre in pedidas:
        if nombre not in todas:
            print(f"Demo desconocida: «{nombre}». Opciones: {', '.join(todas)}, todas, sdk.")
            continue
        if nombre in DEMOS_CON_MODELO and not hay_clave():
            print(f"\nSe omite «{nombre}»: falta la clave del modelo ({MODELO.split(':')[0].upper()}_API_KEY en el .env).")
            continue
        todas[nombre]()


if __name__ == "__main__":
    main(sys.argv[1:])

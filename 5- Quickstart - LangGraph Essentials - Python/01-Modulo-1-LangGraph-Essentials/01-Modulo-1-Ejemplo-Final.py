"""
EJEMPLO FINAL DEL MÓDULO 1 · Buzón de soporte por correo (LangGraph Essentials)
================================================================================

Un único programa que reúne TODO lo explicado en «Quickstart: LangGraph Essentials - Python»
(un solo módulo, por eso este ejemplo hace también de ejemplo global): estado, nodos, aristas,
ejecución paralela con reductores, aristas condicionales, ``Command``, memoria con *checkpointers*,
interrupciones (*human in the loop*) y el flujo completo de soporte por correo del laboratorio 6.

    Lección 1 · Nodes ................ ``EstadoSimple``, ``recibir``, ``demo_nodos``
    Lección 2 · Edges ................ ``EstadoParalelo``, ``construir_rombo``, ``demo_aristas``
                                       (super steps, reductor ``operator.add``, ``defer``)
    Lección 3 · Conditional Edges .... ``add_conditional_edges`` y ``Command(update, goto)``
                                       (``demo_condicionales``)
    Lección 4 · Memory ............... ``InMemorySaver`` + ``thread_id`` (``demo_memoria``)
    Lección 5 · Interrupt / HITL ..... ``interrupt`` + ``Command(resume=...)`` (``demo_interrupt``;
                                       ``demo_interactivo`` para probarlo con el teclado)
    Lección 6 · Application .......... flujo de soporte por correo (``demo_email``, ``demo_lote``,
                                       ``demo_error_busqueda``) y archivos de Studio (``demo_estudio``)

Requisitos
----------
* Paquetes: langgraph, langchain, langchain-openai, python-dotenv (opcional: langgraph-cli para Studio).
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY`` SOLO si quieres que el correo use
  un modelo real. **Sin clave, el flujo de correo funciona igualmente** con un clasificador y un redactor
  de reglas (es una adaptación nuestra para poder probar el grafo sin gastar nada; no está en el curso).
* Las demos de las lecciones 1 a 5 NO usan modelo. Todo se guarda en memoria: desaparece al terminar.

Uso
---
    python 01-Modulo-1-Ejemplo-Final.py                     # demos de las lecciones 1 a 5 (sin modelo)
    python 01-Modulo-1-Ejemplo-Final.py aristas memoria     # las que quieras, por nombre
    python 01-Modulo-1-Ejemplo-Final.py email lote          # correo (con modelo si hay clave)
    python 01-Modulo-1-Ejemplo-Final.py todas               # todas menos ``interactivo``
    python 01-Modulo-1-Ejemplo-Final.py interactivo         # tú escribes las órdenes (como en el curso)
"""

import operator
import os
import sys
import uuid
from typing import Annotated, Callable, Literal, TypedDict

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

load_dotenv()  # Busca el .env hacia arriba desde esta carpeta

# En Windows la consola puede no admitir ciertos símbolos: forzamos UTF-8.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# -----------------------------------------------------------------------------
# MODELO (se cambia en UNA sola línea; solo lo usa el flujo de correo, lección 6)
# -----------------------------------------------------------------------------
# Por defecto, el del curso: OpenAI gpt-5-mini.
# Alternativa con DeepSeek (requiere ``pip install langchain-deepseek`` y DEEPSEEK_API_KEY):
#     MODELO = "deepseek:deepseek-chat"
# Límites: no está probado con DeepSeek; el flujo usa ``with_structured_output`` (salida estructurada),
# cuyo soporte depende del proveedor.
MODELO = "openai:gpt-5-mini"

# Simula un fallo del buscador de documentación (lo activa ``demo_error_busqueda``).
SIMULAR_FALLO_BUSQUEDA = False

# Clientes «conocidos» del ejemplo (en producción saldrían de un CRM o una base de datos).
CLIENTES_DEMO = {"cliente@ejemplo.es": {"tier": "premium"}}

_modelo = None  # caché del modelo (se crea al primer uso, nunca al importar)


def hay_clave() -> bool:
    """Indica si existe la clave del proveedor del modelo configurado.

    Returns:
        ``True`` si la variable de entorno del proveedor (p. ej. ``OPENAI_API_KEY``) tiene valor.
    """
    return bool(os.getenv(f"{MODELO.split(':')[0].upper()}_API_KEY"))


def obtener_modelo():
    """Crea (una sola vez) el modelo de chat definido en ``MODELO``.

    Returns:
        Un modelo de chat de LangChain.
    """
    global _modelo
    if _modelo is None:
        _modelo = init_chat_model(MODELO, timeout=60, max_retries=2)
    return _modelo


def titulo(texto: str) -> None:
    """Imprime un título de sección legible.

    Args:
        texto: texto del título.
    """
    print(f"\n===== {texto} =====")


# =============================================================================
# LECCIÓN 1 · NODES — estado, nodos, grafo mínimo
# =============================================================================
class EstadoSimple(TypedDict):
    """Estado de la lección 1: una lista de cadenas SIN reductor (cada escritura sobrescribe)."""

    eventos: list[str]


def recibir(state: EstadoSimple) -> EstadoSimple:
    """Nodo único: recibe el estado y devuelve una actualización.

    Args:
        state: estado actual del grafo.

    Returns:
        Actualización del estado: ``eventos`` pasa a ser una lista con una sola cadena.
    """
    print(f"  el nodo «recibir» recibe {state['eventos']}")
    return EstadoSimple(eventos=["Hola desde el nodo recibir"])


def construir_grafo_simple():
    """Construye y compila el grafo mínimo ``START → recibir → END``.

    Returns:
        El grafo compilado.
    """
    builder = StateGraph(EstadoSimple)
    builder.add_node("recibir", recibir)
    builder.add_edge(START, "recibir")
    builder.add_edge("recibir", END)
    return builder.compile()


def demo_nodos() -> None:
    """Lección 1: estado, nodo, compilación, dibujo Mermaid e invocación (sin reductor)."""
    titulo("Lección 1 · Nodes: estado y nodos")
    grafo = construir_grafo_simple()
    # ``draw_mermaid()`` devuelve el texto Mermaid (no necesita Internet); ``draw_mermaid_png()`` sí.
    print(grafo.get_graph().draw_mermaid())
    resultado = grafo.invoke(EstadoSimple(eventos=["Hola nodo, ¿cómo estás?"]))
    print("  resultado:", resultado)
    print("  🔍 Sin reductor, el valor del nodo SOBRESCRIBE la clave: el valor inicial ha desaparecido.")


# =============================================================================
# LECCIÓN 2 · EDGES — ejecución paralela, super steps y reductores
# =============================================================================
class EstadoParalelo(TypedDict):
    """Estado de la lección 2: el reductor ``operator.add`` CONCATENA las escrituras de los nodos."""

    trazas: Annotated[list[str], operator.add]


def crear_nodo(nombre: str) -> Callable[[EstadoParalelo], EstadoParalelo]:
    """Fabrica un nodo que imprime lo que ve y añade su nombre a las trazas.

    Args:
        nombre: etiqueta que el nodo escribe en el estado.

    Returns:
        La función de nodo.
    """

    def nodo(state: EstadoParalelo) -> EstadoParalelo:
        # Un solo ``print`` con el salto de línea dentro: así las líneas de nodos paralelos no se entremezclan
        print(f"  [{nombre}] ve {state['trazas']}\n", end="")
        return EstadoParalelo(trazas=[nombre])

    nodo.__name__ = f"nodo_{nombre}"
    return nodo


def construir_rombo():
    """Construye el grafo del laboratorio 2: ``a → (b → bb ∥ c → cc) → d``.

    Returns:
        El grafo compilado. ``b`` y ``c`` se ejecutan en paralelo (mismo *super step*).
    """
    builder = StateGraph(EstadoParalelo)
    for nombre in ["a", "b", "c", "bb", "cc", "d"]:
        builder.add_node(nombre, crear_nodo(nombre))
    builder.add_edge(START, "a")
    builder.add_edge("a", "b")
    builder.add_edge("a", "c")
    builder.add_edge("b", "bb")
    builder.add_edge("c", "cc")
    builder.add_edge("bb", "d")
    builder.add_edge("cc", "d")
    builder.add_edge("d", END)
    return builder.compile()


def construir_ramas_desiguales(modo: str):
    """Construye un grafo con ramas de distinta longitud: ``a → b → bb → d`` y ``a → c → d``.

    Args:
        modo: ``"separadas"`` (dos ``add_edge`` hacia ``d``), ``"lista"`` (``add_edge([...], "d")``,
            espera a las dos ramas) o ``"diferido"`` (``defer=True`` en ``d``).

    Returns:
        El grafo compilado.
    """
    builder = StateGraph(EstadoParalelo)
    for nombre in ["a", "b", "bb", "c"]:
        builder.add_node(nombre, crear_nodo(nombre))
    builder.add_node("d", crear_nodo("d"), defer=(modo == "diferido"))
    builder.add_edge(START, "a")
    builder.add_edge("a", "b")
    builder.add_edge("a", "c")
    builder.add_edge("b", "bb")
    if modo == "lista":
        builder.add_edge(["bb", "c"], "d")
    else:
        builder.add_edge("bb", "d")
        builder.add_edge("c", "d")
    builder.add_edge("d", END)
    return builder.compile()


def demo_aristas() -> None:
    """Lección 2: super steps, «el control sigue a las aristas, los datos no» y ramas desiguales."""
    titulo("Lección 2 · Edges: ejecución paralela y reductores")
    resultado = construir_rombo().invoke(EstadoParalelo(trazas=["Cadena inicial:"]))
    print("  resultado:", resultado)
    print("  🔍 «b» y «c» ven el MISMO estado (mismo super step); «bb» y «cc» ven lo escrito por ambos.")

    for modo in ["separadas", "lista", "diferido"]:
        print(f"\n  — Ramas desiguales, modo «{modo}» —")
        resultado = construir_ramas_desiguales(modo).invoke(EstadoParalelo(trazas=["ini"]))
        print("  resultado:", resultado["trazas"], "| veces que corrió «d»:", resultado["trazas"].count("d"))
    print("  🔍 Con dos aristas separadas «d» corre dos veces; con una lista de orígenes o con defer=True, una.")


# =============================================================================
# LECCIÓN 3 · CONDITIONAL EDGES — add_conditional_edges y Command
# =============================================================================
class EstadoConsola(TypedDict):
    """Estado de las lecciones 3 a 5: las órdenes del operador se acumulan con ``operator.add``."""

    ordenes: Annotated[list[str], operator.add]


def destino_para(orden: str) -> str:
    """Traduce una orden del operador al nombre del siguiente nodo.

    Args:
        orden: ``"f"`` (facturación), ``"i"`` (incidencia), ``"q"`` (salir) u otra cosa.

    Returns:
        ``"facturacion"``, ``"incidencia"`` o ``END``.
    """
    if orden == "f":
        return "facturacion"
    if orden == "i":
        return "incidencia"
    return END  # «q» y cualquier valor desconocido terminan


def entrada_pasiva(state: EstadoConsola) -> EstadoConsola:
    """Nodo de entrada que NO actualiza el estado (la decisión la toma una arista condicional).

    Args:
        state: estado actual.

    Returns:
        Un diccionario vacío (sin actualizaciones).
    """
    return {}


def arista_condicional(state: EstadoConsola) -> Literal["facturacion", "incidencia", END]:
    """Función de arista condicional: lee la última orden y devuelve el nodo destino.

    Args:
        state: estado actual.

    Returns:
        Nombre del siguiente nodo (o ``END``).
    """
    return destino_para(state["ordenes"][-1])


def entrada_con_command(state: EstadoConsola) -> Command[Literal["facturacion", "incidencia", END]]:
    """Nodo de entrada que decide el destino él mismo con ``Command(update=..., goto=...)``.

    La anotación del tipo de retorno no cambia la ejecución, pero permite DIBUJAR bien las aristas.

    Args:
        state: estado actual.

    Returns:
        Un ``Command`` que repite la última orden en el estado y salta al nodo elegido.
    """
    orden = state["ordenes"][-1]
    return Command(update=EstadoConsola(ordenes=[orden]), goto=[destino_para(orden)])


def facturacion(state: EstadoConsola) -> EstadoConsola:
    """Nodo de destino «facturación»: añade su etiqueta.

    Args:
        state: estado actual.

    Returns:
        Actualización con la etiqueta ``"FACTURACIÓN"``.
    """
    return EstadoConsola(ordenes=["FACTURACIÓN"])


def incidencia(state: EstadoConsola) -> EstadoConsola:
    """Nodo de destino «incidencia»: añade su etiqueta.

    Args:
        state: estado actual.

    Returns:
        Actualización con la etiqueta ``"INCIDENCIA"``.
    """
    return EstadoConsola(ordenes=["INCIDENCIA"])


def construir_consola(variante: str, checkpointer=None, nodo_entrada=None):
    """Construye el grafo de la consola del operador.

    Args:
        variante: ``"arista"`` (``add_conditional_edges``) o ``"command"`` (el nodo decide con ``Command``).
        checkpointer: *checkpointer* opcional (lección 4).
        nodo_entrada: función del nodo de entrada; por defecto, la de la ``variante`` (lección 5 pasa la suya).

    Returns:
        El grafo compilado.
    """
    builder = StateGraph(EstadoConsola)
    if nodo_entrada is None:
        nodo_entrada = entrada_pasiva if variante == "arista" else entrada_con_command
    builder.add_node("entrada", nodo_entrada)
    builder.add_node("facturacion", facturacion)
    builder.add_node("incidencia", incidencia)
    builder.add_edge(START, "entrada")
    builder.add_edge("facturacion", END)
    builder.add_edge("incidencia", END)
    if variante == "arista":
        builder.add_conditional_edges("entrada", arista_condicional)
    return builder.compile(checkpointer=checkpointer)


def demo_condicionales() -> None:
    """Lección 3: las dos formas de ramificar, con órdenes simuladas (f, i, q y una desconocida)."""
    titulo("Lección 3 · Conditional Edges")
    for variante in ["arista", "command"]:
        print(f"\n  — Variante «{variante}» —")
        grafo = construir_consola(variante)
        for orden in ["f", "i", "q", "x"]:
            resultado = grafo.invoke(EstadoConsola(ordenes=[orden]))
            print(f"  orden {orden!r:>4} → {resultado['ordenes']}")
    print("\n  🔍 Misma lógica, dos estilos: la función de arista se registra al construir; el Command va en el return.")
    print("  ⚠️ El destino de ``goto`` solo se comprueba al EJECUTAR: una errata en el nombre falla en ejecución.")


# =============================================================================
# LECCIÓN 4 · MEMORY — checkpointer + thread_id
# =============================================================================
def demo_memoria() -> None:
    """Lección 4: el mismo grafo con ``InMemorySaver``; el estado se acumula por ``thread_id``."""
    titulo("Lección 4 · Memory: checkpointers e hilos")
    memoria = InMemorySaver()
    grafo = construir_consola("command", checkpointer=memoria)
    hilo_1 = {"configurable": {"thread_id": "turno-1"}}
    hilo_2 = {"configurable": {"thread_id": "turno-2"}}

    for orden in ["f", "i", "f"]:
        resultado = grafo.invoke(EstadoConsola(ordenes=[orden]), hilo_1)
        print(f"  hilo turno-1, orden {orden!r}: {resultado['ordenes']}")
    resultado = grafo.invoke(EstadoConsola(ordenes=["i"]), hilo_2)
    print(f"  hilo turno-2, orden 'i' : {resultado['ordenes']}   ← otro hilo, otra memoria")
    resultado = grafo.invoke(EstadoConsola(ordenes=["q"]), hilo_1)
    print(f"  vuelta a turno-1, orden 'q': {resultado['ordenes']}")

    historial = list(grafo.get_state_history(hilo_1))
    print(f"\n  El hilo turno-1 guarda {len(historial)} checkpoints (uno por paso). Los 4 primeros:")
    for punto in list(reversed(historial))[:4]:
        print(f"    siguiente={punto.next!s:<18} ordenes={punto.values['ordenes']}")
    print("  🔍 Mientras uses el mismo thread_id, el estado persiste entre invocaciones.")


# =============================================================================
# LECCIÓN 5 · INTERRUPT — human in the loop
# =============================================================================
def entrada_con_interrupt(state: EstadoConsola) -> Command[Literal["facturacion", "incidencia", END]]:
    """Nodo de entrada que PIDE AYUDA a un humano cuando la orden no se reconoce.

    Al reanudar, el nodo se reejecuta DESDE EL PRINCIPIO (por eso el ``print`` inicial se repite) y
    ``interrupt`` devuelve el valor del ``resume``.

    Args:
        state: estado actual.

    Returns:
        Un ``Command`` con la actualización y el destino.
    """
    print("  · entra en el nodo «entrada»")
    orden = state["ordenes"][-1]
    if orden in ("f", "i", "q"):
        destino = destino_para(orden)
    else:
        admin = interrupt(f"Entrada inesperada '{orden}'")  # pausa el grafo (requiere checkpointer)
        print(f"  · el humano respondió: {admin!r}")
        if admin == "continue":
            destino = "facturacion"
        else:
            destino = END
            orden = "q"
    return Command(update=EstadoConsola(ordenes=[orden]), goto=destino)


def atender_interrupciones(grafo, resultado: dict, config: dict, humano: Callable[[str], str]) -> dict:
    """Manejador básico de interrupciones: si el resultado trae ``__interrupt__``, pregunta y reanuda.

    Args:
        grafo: grafo compilado CON *checkpointer*.
        resultado: resultado de la última ``invoke``.
        config: configuración con el mismo ``thread_id`` de la invocación anterior.
        humano: función que recibe el mensaje de la interrupción y devuelve la respuesta humana.

    Returns:
        El resultado final tras reanudar (o el mismo si no hubo interrupción).
    """
    if "__interrupt__" in resultado:
        mensaje = resultado["__interrupt__"][-1].value  # es una LISTA: puede haber varias
        print(f"  ⏸  interrupción: {mensaje}")
        resultado = grafo.invoke(Command(resume=humano(mensaje)), config)
    return resultado


def demo_interrupt() -> None:
    """Lección 5: pausa y reanudación con respuestas humanas simuladas."""
    titulo("Lección 5 · Interrupt: human in the loop")
    grafo = construir_consola("command", checkpointer=InMemorySaver(), nodo_entrada=entrada_con_interrupt)
    config = {"configurable": {"thread_id": "hitl-1"}}

    for orden, respuesta in [("p", "continue"), ("z", "no"), ("q", None)]:
        print(f"\n  orden {orden!r}")
        resultado = grafo.invoke(EstadoConsola(ordenes=[orden]), config)
        resultado = atender_interrupciones(grafo, resultado, config, humano=lambda _msg, r=respuesta: r)
        print("  estado:", resultado["ordenes"])
    print("\n  🔍 Con 'continue' el grafo sigue a «facturacion»; con otra respuesta termina en END.")
    print("  🔍 Fíjate en que «entra en el nodo» se imprime DOS veces por interrupción: el nodo se reejecuta.")


def demo_interactivo() -> None:
    """Lección 5 con el teclado, como en el curso: escribes f, i, q u otra cosa."""
    titulo("Lección 5 · Interrupt (interactivo)")
    grafo = construir_consola("command", checkpointer=InMemorySaver(), nodo_entrada=entrada_con_interrupt)
    config = {"configurable": {"thread_id": "interactivo"}}
    while True:
        orden = input("f (facturación), i (incidencia) o q para salir: ")
        resultado = grafo.invoke(EstadoConsola(ordenes=[orden]), config)
        resultado = atender_interrupciones(
            grafo, resultado, config, humano=lambda msg: input(f"\n{msg} (escribe 'continue' para seguir): ")
        )
        print(resultado)
        if resultado["ordenes"][-1] == "q":
            print("fin")
            break


# =============================================================================
# LECCIÓN 6 · APPLICATION — flujo de soporte por correo
# =============================================================================
class EmailClassification(TypedDict):
    """Resultado de clasificar un correo (esquema aparte para no complicar el estado principal)."""

    intent: Literal["question", "bug", "billing", "feature", "complex"]
    urgency: Literal["low", "medium", "high", "critical"]
    topic: str
    summary: str


class EmailAgentState(TypedDict):
    """Estado del agente de correo. Sin reductores: solo importa UN correo (se reemplaza el valor)."""

    # Datos en bruto del correo
    email_content: str
    sender_email: str
    email_id: str

    # Resultado de la clasificación
    classification: EmailClassification | None

    # Seguimiento de errores
    ticket_id: str | None

    # Resultados de búsqueda en bruto
    search_results: list[str] | None
    customer_history: dict | None

    # Contenido generado
    draft_response: str | None


class SearchAPIError(Exception):
    """Error del buscador de documentación (en el curso se nombra pero no se define)."""


def read_email(state: EmailAgentState) -> EmailAgentState:
    """Extrae y normaliza el contenido del correo y recupera el historial del cliente.

    En el curso este nodo solo hace ``pass`` (el correo llega ya separado en campos). Aquí normalizamos
    el remitente y consultamos un historial de ejemplo.

    Args:
        state: estado con ``email_content``, ``sender_email`` y ``email_id``.

    Returns:
        Actualización con el remitente normalizado y el historial del cliente.
    """
    remitente = state["sender_email"].strip().lower()
    return {
        "sender_email": remitente,
        "customer_history": CLIENTES_DEMO.get(remitente, {"tier": "standard"}),
    }


def clasificar_sin_modelo(texto: str) -> EmailClassification:
    """Clasificador de REGLAS (solo para probar el grafo sin modelo; no está en el curso).

    Args:
        texto: contenido del correo.

    Returns:
        Una clasificación aproximada por palabras clave.
    """
    t = texto.lower()
    urgente = "urgente" in t
    if any(p in t for p in ["suscripci", "tarifa", "cobr", "factur"]):
        intent, topic = "billing", "facturación"
    elif any(p in t for p in ["no se queda", "no funciona", "error", "roto", "fallo"]):
        intent, topic = "bug", "incidencia técnica"
    elif "?" in t or "¿" in t:
        intent, topic = "question", "consulta general"
    else:
        intent, topic = "complex", "sin clasificar"
    urgency = "high" if (urgente or intent == "bug") else "low"
    return EmailClassification(intent=intent, urgency=urgency, topic=topic, summary=texto[:80])


def classify_intent(state: EmailAgentState) -> EmailAgentState:
    """Clasifica la intención y la urgencia del correo con el modelo (salida estructurada).

    Args:
        state: estado con el contenido y el remitente.

    Returns:
        Actualización con ``classification``.
    """
    if not hay_clave():
        return {"classification": clasificar_sin_modelo(state["email_content"])}

    # LLM estructurado: devuelve un diccionario con las claves de EmailClassification
    structured_llm = obtener_modelo().with_structured_output(EmailClassification)
    classification_prompt = f"""
    Analiza este correo de un cliente y clasifícalo:

    Correo: {state['email_content']}
    De: {state['sender_email']}

    Devuelve la clasificación con intención (intent), urgencia (urgency), tema (topic) y resumen (summary).
    Escribe el tema y el resumen en español de España.
    """
    return {"classification": structured_llm.invoke(classification_prompt)}


def search_documentation(state: EmailAgentState) -> EmailAgentState:
    """Busca en la base de conocimiento; si falla, guarda el ERROR como cadena y sigue.

    Args:
        state: estado con la clasificación.

    Returns:
        Actualización con ``search_results`` (resultados o mensaje de error).
    """
    classification = state.get("classification") or {}
    query = f"{classification.get('intent', '')} {classification.get('topic', '')}"
    try:
        # Aquí iría la búsqueda real; devolvemos tres resultados de ejemplo.
        if SIMULAR_FALLO_BUSQUEDA:
            raise SearchAPIError("tiempo de espera agotado")
        search_results = [
            f"--Resultado_1 para «{query.strip()}»--",
            "--Resultado_2--",
            "--Resultado_3--",
        ]
    except SearchAPIError as e:
        # Error recuperable: lo guardamos como cadena para que el LLM lo vea y el agente no caiga.
        # (El curso escribe ``str[e]``, que es un error; lo correcto es ``str(e)``.)
        search_results = [f"Búsqueda no disponible temporalmente: {str(e)}"]
    return {"search_results": search_results}


def bug_tracking(state: EmailAgentState) -> EmailAgentState:
    """Crea (simula) un ticket en el sistema de seguimiento de errores.

    Args:
        state: estado actual.

    Returns:
        Actualización con ``ticket_id``.
    """
    return {"ticket_id": f"BUG_{uuid.uuid4()}"}


def redactar_sin_modelo(state: EmailAgentState, contexto: str) -> str:
    """Redactor de PLANTILLA (solo para probar sin modelo; no está en el curso).

    Args:
        state: estado actual.
        contexto: secciones de contexto ya formateadas.

    Returns:
        Un borrador sencillo en español.
    """
    classification = state.get("classification") or {}
    return (
        f"Hola, gracias por escribirnos sobre {classification.get('topic', 'su consulta')}. "
        f"Hemos registrado su caso (urgencia {classification.get('urgency', 'medium')}) "
        "y le responderemos en breve."
    )


def write_response(state: EmailAgentState) -> Command[Literal["human_review", "send_reply"]]:
    """Redacta la respuesta con el contexto y decide si hace falta revisión humana.

    Args:
        state: estado con la clasificación, la búsqueda y el historial.

    Returns:
        Un ``Command`` que guarda el borrador y salta a ``human_review`` o a ``send_reply``.
    """
    classification = state.get("classification") or {}

    # Formateamos el contexto a partir de los datos en bruto, solo cuando hace falta
    context_sections = []
    if state.get("search_results"):
        formatted_docs = "\n".join([f"- {doc}" for doc in state["search_results"]])
        context_sections.append(f"Documentación relevante:\n{formatted_docs}")
    if state.get("customer_history"):
        context_sections.append(f"Nivel del cliente: {state['customer_history'].get('tier', 'standard')}")
    contexto = "\n".join(context_sections)

    if hay_clave():
        draft_prompt = f"""
        Redacta una respuesta a este correo de un cliente:
        {state['email_content']}

        Intención del correo: {classification.get('intent', 'unknown')}
        Nivel de urgencia: {classification.get('urgency', 'medium')}

        {contexto}

        Pautas:
        - Sé profesional y servicial
        - Atiende su preocupación concreta
        - Usa la documentación proporcionada cuando sea relevante
        - Sé breve
        - Responde en español de España
        """
        borrador = obtener_modelo().invoke(draft_prompt).content
    else:
        borrador = redactar_sin_modelo(state, contexto)

    # ¿Hace falta revisión humana? Urgencia alta/crítica o intención «complex»
    needs_review = (
        classification.get("urgency") in ["high", "critical"] or classification.get("intent") == "complex"
    )
    if needs_review:
        goto = "human_review"
        print("  Necesita aprobación")
    else:
        goto = "send_reply"
    return Command(update={"draft_response": borrador}, goto=goto)


def human_review(state: EmailAgentState) -> Command[Literal["send_reply", END]]:
    """Pausa el grafo para la revisión humana con ``interrupt`` y enruta según la decisión.

    Args:
        state: estado con el borrador y la clasificación.

    Returns:
        Un ``Command``: ``send_reply`` si se aprueba (con el texto editado, si lo hay) o ``END`` si se rechaza.

    Raises:
        ValueError: si la respuesta humana no es un diccionario (en Studio hay que elegir el formato JSON).
    """
    classification = state.get("classification") or {}

    # ¡interrupt() va PRIMERO! Todo el código anterior se reejecutaría al reanudar.
    human_decision = interrupt(
        {
            "email_id": state["email_id"],
            "original_email": state["email_content"],
            "draft_response": state.get("draft_response", ""),
            "urgency": classification.get("urgency"),
            "intent": classification.get("intent"),
            "action": "Revisa y aprueba o edita esta respuesta",
        }
    )

    if not isinstance(human_decision, dict):
        # El curso falla aquí con ``AttributeError: 'str' object has no attribute 'get'``.
        raise ValueError('La respuesta humana debe ser un diccionario, p. ej. {"approved": true}')

    if human_decision.get("approved"):
        return Command(
            update={"draft_response": human_decision.get("edited_response", state["draft_response"])},
            goto="send_reply",
        )
    # Rechazo: lo gestionará una persona directamente
    return Command(update={}, goto=END)


def send_reply(state: EmailAgentState) -> EmailAgentState:
    """Envía (simula) la respuesta.

    Args:
        state: estado con ``draft_response``.

    Returns:
        Un diccionario vacío (no hay nada que actualizar).
    """
    print(f"  Enviando respuesta: {state['draft_response'][:60]}...")
    return {}


def construir_grafo_email(checkpointer=None):
    """Construye el grafo del flujo de soporte por correo (laboratorio 6).

    Args:
        checkpointer: *checkpointer* para persistir el estado (imprescindible para ``interrupt``).
            Para servirlo con ``langgraph dev``/Studio se deja en ``None``: la plataforma pone el suyo.

    Returns:
        El grafo compilado.
    """
    builder = StateGraph(EmailAgentState)

    builder.add_node("read_email", read_email)
    builder.add_node("classify_intent", classify_intent)
    builder.add_node("search_documentation", search_documentation)
    builder.add_node("bug_tracking", bug_tracking)
    builder.add_node("write_response", write_response)
    builder.add_node("human_review", human_review)
    builder.add_node("send_reply", send_reply)

    # Las aristas de write_response → human_review/send_reply NO se declaran: las crea el Command
    builder.add_edge(START, "read_email")
    builder.add_edge("read_email", "classify_intent")
    builder.add_edge("classify_intent", "search_documentation")
    builder.add_edge("classify_intent", "bug_tracking")
    builder.add_edge("search_documentation", "write_response")
    builder.add_edge("bug_tracking", "write_response")
    builder.add_edge("send_reply", END)
    return builder.compile(checkpointer=checkpointer)


# Grafo para ``langgraph dev`` / Studio (sin checkpointer: lo aporta la plataforma).
graph_email = construir_grafo_email()


def entrada_correo(contenido: str, indice: int, remitente: str = "cliente@ejemplo.es") -> dict:
    """Crea el estado de entrada de un correo.

    Args:
        contenido: texto del correo.
        indice: número usado para el identificador del correo.
        remitente: dirección del remitente.

    Returns:
        El estado inicial con los tres campos de entrada.
    """
    return {"email_content": contenido, "sender_email": remitente, "email_id": f"email_{indice}"}


def demo_email() -> None:
    """Lección 6: un correo urgente (se pausa y se aprueba) y otro normal (se envía directamente)."""
    titulo("Lección 6 · Application: flujo de soporte por correo")
    if not hay_clave():
        print("  (sin clave del modelo: se usa el clasificador y el redactor de reglas)")
    app = construir_grafo_email(InMemorySaver())

    print("\n  — Correo urgente —")
    config = {"configurable": {"thread_id": "cliente_123"}}
    resultado = app.invoke(entrada_correo("¡Me han cobrado dos veces la suscripción! ¡Es urgente!", 123), config)
    print("  clasificación:", resultado["classification"])
    print("  nodo pendiente:", app.get_state(config).next)
    print("  borrador listo para revisar:", resultado["draft_response"][:60] + "...")
    print("  petición de revisión:", resultado["__interrupt__"][-1].value["action"])
    app.invoke(Command(resume={"approved": True}), config)
    print("  ¡Correo enviado con éxito!")

    print("\n  — Correo normal —")
    config = {"configurable": {"thread_id": "cliente_456"}}
    resultado = app.invoke(entrada_correo("¿Sabéis hasta cuándo dura la oferta?", 456), config)
    print("  ¿pausado?:", "__interrupt__" in resultado, "| ticket:", resultado["ticket_id"][:12] + "...")


CORREOS_LOTE = [
    "¡Me han cobrado dos veces la suscripción! ¡Es urgente!",
    "¿Estaría disponible en color azul?",
    "¿Podéis decirme hasta cuándo dura la oferta?",
    "¡La rueda no se queda en el coche!",
    "Mi suscripción terminará en unos meses, ¿cuál será la nueva tarifa?",
]


def demo_lote() -> None:
    """Lección 6: prueba por lotes con cinco correos y un ``thread_id`` distinto para cada uno."""
    titulo("Lección 6 · Prueba por lotes")
    app = construir_grafo_email(InMemorySaver())
    needs_approval = []
    for i, contenido in enumerate(CORREOS_LOTE):
        print(f"\n  email_{i}: {contenido}")
        thread_id = str(uuid.uuid4())  # un hilo por correo (una cadena: es lo que admiten todos los checkpointers)
        config = {"configurable": {"thread_id": thread_id}}
        resultado = app.invoke(entrada_correo(contenido, i), config)
        if "__interrupt__" in resultado:
            resultado["thread_id"] = thread_id
            needs_approval.append(resultado)
    print(f"\n  {len(needs_approval)} de {len(CORREOS_LOTE)} correos esperan aprobación.")
    for posicion, pendiente in enumerate(needs_approval):
        # Rechazamos el primero y aprobamos el resto, para ver los dos caminos
        decision = {"approved": posicion > 0}
        config = {"configurable": {"thread_id": pendiente["thread_id"]}}
        app.invoke(Command(resume=decision), config)
        print(f"  {pendiente['email_id']}: decisión {decision}")


def demo_error_busqueda() -> None:
    """Lección 6: un fallo del buscador se guarda como cadena y el agente sigue funcionando."""
    global SIMULAR_FALLO_BUSQUEDA
    titulo("Lección 6 · Error recuperable en la búsqueda")
    app = construir_grafo_email(InMemorySaver())
    SIMULAR_FALLO_BUSQUEDA = True
    try:
        config = {"configurable": {"thread_id": "error-1"}}
        resultado = app.invoke(entrada_correo("¿Cómo cambio mi contraseña?", 1), config)
    finally:
        SIMULAR_FALLO_BUSQUEDA = False
    print("  search_results:", resultado["search_results"])
    print("  🔍 El agente no cayó: el error viaja en el estado y el LLM puede verlo al redactar.")


LANGGRAPH_JSON = """{
  "dependencies": ["."],
  "graphs": {
    "email-workflow": "./01-Modulo-1-Ejemplo-Final.py:graph_email"
  },
  "env": "../../.env"
}"""

EJEMPLOS_STUDIO = """Entradas de ejemplo para Studio (EmailContent, SenderEmail, EmailID):

  Mi suscripción terminará en unos meses, ¿cuál será la nueva tarifa?
  cliente@ejemplo.es
  email_456

  ¡Me han cobrado dos veces la suscripción! ¡Es urgente!
  cliente@ejemplo.es
  email_123

  Para reanudar la revisión humana, responde en formato JSON:  {"approved": true}"""


def demo_estudio() -> None:
    """Lección 6: muestra el ``langgraph.json`` propuesto y las entradas de ejemplo para Studio."""
    titulo("Archivos de Studio (propuesta)")
    print("langgraph.json (colócalo en la carpeta de este ejemplo y ejecuta ``langgraph dev`` allí):\n")
    print(LANGGRAPH_JSON)
    print("\n" + EJEMPLOS_STUDIO)


DEMOS_SIN_MODELO = {
    "nodos": demo_nodos,
    "aristas": demo_aristas,
    "condicionales": demo_condicionales,
    "memoria": demo_memoria,
    "interrupt": demo_interrupt,
}
DEMOS_CORREO = {
    "email": demo_email,
    "lote": demo_lote,
    "error": demo_error_busqueda,
    "estudio": demo_estudio,
}
DEMOS_INTERACTIVAS = {"interactivo": demo_interactivo}


def main(argumentos: list) -> None:
    """Ejecuta las demos pedidas por la línea de comandos.

    Sin argumentos, ejecuta las de las lecciones 1 a 5 (no usan modelo). ``todas`` ejecuta todas menos
    ``interactivo``.

    Args:
        argumentos: nombres de demos (``nodos``, ``aristas``, ``condicionales``, ``memoria``, ``interrupt``,
            ``email``, ``lote``, ``error``, ``estudio``, ``interactivo``, ``todas``).
    """
    todas = {**DEMOS_SIN_MODELO, **DEMOS_CORREO, **DEMOS_INTERACTIVAS}
    pedidas = list(argumentos) or list(DEMOS_SIN_MODELO)
    if "todas" in pedidas:
        pedidas = [*DEMOS_SIN_MODELO, *DEMOS_CORREO]
    for nombre in pedidas:
        if nombre not in todas:
            print(f"Demo desconocida: «{nombre}». Opciones: {', '.join(todas)}, todas.")
            continue
        todas[nombre]()


if __name__ == "__main__":
    main(sys.argv[1:])

"""
EJEMPLO FINAL DEL MÓDULO 2 · Asistente de correo: router de triaje + agente de respuesta
=========================================================================================

Un único programa autocontenido que reúne TODO lo explicado en el Módulo 2 de «Project: Ambient
Agents with LangGraph». El paquete ``email_assistant`` del repositorio del curso no está en esta
carpeta, así que aquí se incluyen (traducidos al español) sus prompts, utilidades y herramientas.

    Lección 1 · La filosofía: workflow (router) + agente (respuesta)
        ``triage_router``        Primer paso fijo: clasifica cada correo (ignore / notify / respond).
    Lección 2 · El router de triaje
        ``State`` / ``RouterSchema``   ``MessagesState`` ampliado + salida estructurada con Pydantic.
        ``triage_router``        ``with_structured_output`` y ``Command(update=..., goto=...)``.
    Lección 3 · El agente de respuesta
        herramientas simuladas   ``write_email``, ``schedule_meeting``, ``check_calendar_availability``, ``Done``.
        ``llm_call`` / ``tool_handler`` / ``should_continue``   Agente nodo a nodo; termina con ``Done``.
    Lección 4 · Composición y Studio
        ``email_assistant``      Router + agente como SUBGRAFO; grafo de nivel de módulo para ``langgraph dev``.

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY``. Opcional: ``LANGSMITH_*``.
* Paquetes: langchain, langchain-openai, langgraph, python-dotenv, pydantic (ver ``requirements.txt``).
* Todas las demos llaman al modelo, salvo ``herramientas``.

Cambiar de modelo
-----------------
El modelo se define en UNA línea (``MODELO``). El curso usa ``openai:gpt-4.1``. Alternativa DeepSeek
(requiere ``pip install langchain-deepseek`` y ``DEEPSEEK_API_KEY``)::

    init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)

Límites: este módulo depende de ``tool_choice="any"`` (llamada forzada) y de ``with_structured_output``;
con DeepSeek pueden comportarse distinto y no se ha probado. Las trazas de LangSmith no cambian.

Uso
---
    python 02-Modulo-2-Ejemplo-Final.py                    # todas las demos
    python 02-Modulo-2-Ejemplo-Final.py triaje completo    # solo esas demos
    # demos: herramientas | triaje | agente | completo
"""

import sys
from datetime import datetime
from functools import lru_cache
from typing import Any, Dict, List, Literal, Tuple

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.types import Command
from pydantic import BaseModel, Field
from typing_extensions import TypedDict

load_dotenv()  # OPENAI_API_KEY, LANGSMITH_*… (busca el .env hacia arriba desde este archivo)

# En Windows la consola puede no admitir los emojis que imprime el router: forzamos UTF-8.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# =============================================================================
# 0. CONFIGURACIÓN DEL MODELO (una sola línea que cambiar)
# =============================================================================
MODELO = "openai:gpt-4.1"   # el del curso; alternativa: "deepseek:deepseek-chat" (ver cabecera)


@lru_cache(maxsize=1)
def obtener_modelo():
    """Crea (una sola vez) el modelo de chat del curso.

    Se crea de forma perezosa para poder importar este archivo (por ejemplo desde
    ``langgraph dev``) sin que haga falta una clave de API hasta la primera llamada.

    Returns:
        Un modelo de chat de LangChain con temperatura 0.
    """
    return init_chat_model(MODELO, temperature=0.0)


# =============================================================================
# 1. PROMPTS (traducidos del repositorio; las llaves {…} se rellenan con .format)
# =============================================================================
TRIAGE_SYSTEM_PROMPT = """
< Rol >
Tu rol es hacer el triaje de los correos entrantes según las instrucciones y la información de contexto de abajo.
</ Rol >

< Contexto >
{background}
</ Contexto >

< Instrucciones >
Clasifica cada correo en una de estas tres categorías:
1. IGNORE - Correos que no merece la pena responder ni seguir
2. NOTIFY - Información importante que merece un aviso pero no requiere respuesta
3. RESPOND - Correos que necesitan una respuesta directa
Clasifica el correo de abajo en una de estas categorías.
</ Instrucciones >

< Reglas >
{triage_instructions}
</ Reglas >
"""

TRIAGE_USER_PROMPT = """
Determina cómo gestionar el siguiente hilo de correo:

De: {author}
Para: {to}
Asunto: {subject}
{email_thread}"""

AGENT_TOOLS_PROMPT = """
1. write_email(to, subject, content) - Envía correos a los destinatarios indicados
2. schedule_meeting(attendees, subject, duration_minutes, preferred_day, start_time) - Agenda reuniones en el calendario; preferred_day es un objeto datetime
3. check_calendar_availability(day) - Consulta los huecos libres de un día
4. Done - El correo ya se ha enviado
"""

AGENT_SYSTEM_PROMPT = """
< Rol >
Eres un asistente ejecutivo de primer nivel que quiere que su jefe rinda lo mejor posible.
</ Rol >

< Herramientas >
Tienes acceso a las siguientes herramientas para gestionar las comunicaciones y la agenda:
{tools_prompt}
</ Herramientas >

< Instrucciones >
Al gestionar correos, sigue estos pasos:
1. Analiza con cuidado el contenido y la finalidad del correo
2. IMPORTANTE --- llama siempre a una herramienta y a una sola cada vez hasta completar la tarea:
3. Para responder al correo, redacta la respuesta con la herramienta write_email
4. Para peticiones de reunión, usa la herramienta check_calendar_availability para encontrar huecos libres
5. Para agendar una reunión, usa la herramienta schedule_meeting con un objeto datetime en preferred_day
   - La fecha de hoy es {today}: úsala para agendar con exactitud
6. Si has agendado una reunión, redacta una respuesta breve con la herramienta write_email
7. Tras usar la herramienta write_email, la tarea está completa
8. Si ya has enviado el correo, usa la herramienta Done para indicar que la tarea ha terminado
Escribe siempre en español de España.
</ Instrucciones >

< Contexto >
{background}
</ Contexto >

< Preferencias de respuesta >
{response_preferences}
</ Preferencias de respuesta >

< Preferencias de calendario >
{cal_preferences}
</ Preferencias de calendario >
"""

DEFAULT_BACKGROUND = "Soy Lance, ingeniero de software en LangChain."

DEFAULT_RESPONSE_PREFERENCES = """
Usa un lenguaje profesional y conciso. Si el correo menciona una fecha límite, reconócela y haz referencia a ella de forma explícita en tu respuesta.

Al responder a preguntas técnicas que requieren investigación:
- Indica con claridad si vas a investigar tú o a quién vas a preguntar
- Da un plazo estimado para cuando tendrás más información o terminarás la tarea

Al responder a invitaciones a eventos o conferencias:
- Reconoce siempre las fechas límite mencionadas (sobre todo las de inscripción)
- Si se mencionan talleres o temas concretos, pide más detalles sobre ellos
- Si se mencionan descuentos (de grupo o por inscripción anticipada), pide información sobre ellos de forma explícita

Al responder a peticiones de colaboración o relacionadas con proyectos:
- Reconoce el trabajo o los materiales ya mencionados (borradores, diapositivas, documentos, etc.)
- Menciona de forma explícita que los revisarás antes o durante la reunión
- Al agendar reuniones, indica con claridad el día, la fecha y la hora propuestos

Al responder a peticiones de agendar reuniones:
- Si se proponen horas, comprueba la disponibilidad de todas las franjas mencionadas y comprométete con una de ellas agendando la reunión. O di que no puedes en la hora propuesta.
- Si no se proponen horas, consulta tu calendario y propón varias opciones en lugar de elegir solo una.
- Menciona la duración de la reunión en tu respuesta para confirmar que la has anotado bien.
- Haz referencia a la finalidad de la reunión en tu respuesta.
"""

DEFAULT_CAL_PREFERENCES = "Se prefieren reuniones de 30 minutos, aunque también valen las de 15."

DEFAULT_TRIAGE_INSTRUCTIONS = """
Correos que no merece la pena responder:
- Boletines de marketing y correos promocionales
- Spam o correos sospechosos
- Copias (CC) en hilos informativos sin preguntas directas

Hay otras cosas que conviene conocer pero que no requieren respuesta por correo. Para ellas debes avisar (con la respuesta `notify`). Ejemplos:
- Un compañero de baja por enfermedad o de vacaciones
- Notificaciones del sistema de compilación o de despliegues
- Actualizaciones de estado de proyectos sin acciones pendientes
- Anuncios importantes de la empresa
- Correos informativos con datos relevantes para los proyectos en curso
- Recordatorios de plazos del departamento de RR. HH.
- Avisos de estado o renovación de suscripciones
- Notificaciones de GitHub

Correos que merece la pena responder:
- Preguntas directas de compañeros que requieren tu experiencia
- Peticiones de reunión que requieren confirmación
- Informes de errores críticos relacionados con los proyectos del equipo
- Peticiones de la dirección que requieren acuse de recibo
- Consultas de clientes sobre el estado o las funcionalidades de un proyecto
- Preguntas técnicas sobre documentación, código o APIs (sobre todo sobre endpoints o funcionalidades que faltan)
- Recordatorios personales relacionados con la familia (esposa / hija)
- Recordatorios personales de autocuidado (citas médicas, etc.)
"""


# =============================================================================
# 2. UTILIDADES DE CORREO (equivalentes a email_assistant.utils del repositorio)
# =============================================================================
def parse_email(email_input: Dict[str, str]) -> Tuple[str, str, str, str]:
    """Extrae los cuatro campos de un correo.

    Args:
        email_input: Diccionario con ``author``, ``to``, ``subject`` y ``email_thread``.

    Returns:
        Tupla ``(author, to, subject, email_thread)``.
    """
    return email_input["author"], email_input["to"], email_input["subject"], email_input["email_thread"]


def format_email_markdown(subject: str, author: str, to: str, email_thread: str) -> str:
    """Da formato Markdown a un correo para mostrarlo o pasárselo al agente.

    Args:
        subject: Asunto.
        author: Remitente.
        to: Destinatario.
        email_thread: Contenido del hilo.

    Returns:
        El correo formateado.
    """
    return f"\n\n**Asunto**: {subject}\n**De**: {author}\n**Para**: {to}\n\n{email_thread}\n\n---\n"


# =============================================================================
# 3. HERRAMIENTAS SIMULADAS (Lección 3)
# =============================================================================
_DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
_MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
          "septiembre", "octubre", "noviembre", "diciembre"]


@tool
def write_email(to: str, subject: str, content: str) -> str:
    """Redacta y envía un correo electrónico.

    Args:
        to: Dirección del destinatario.
        subject: Asunto del correo.
        content: Cuerpo del correo.

    Returns:
        Un texto de confirmación (simulado: no se envía nada de verdad).
    """
    return f"Correo enviado a {to} con asunto «{subject}» y contenido: {content}"


@tool
def schedule_meeting(
    attendees: List[str], subject: str, duration_minutes: int, preferred_day: datetime, start_time: int
) -> str:
    """Agenda una reunión en el calendario.

    Args:
        attendees: Correos de los asistentes.
        subject: Título de la reunión.
        duration_minutes: Duración en minutos.
        preferred_day: Día preferido (fecha).
        start_time: Hora de inicio (0-23).

    Returns:
        Un texto de confirmación (simulado: no se toca ningún calendario).
    """
    fecha = f"{_DIAS[preferred_day.weekday()]}, {preferred_day.day} de {_MESES[preferred_day.month - 1]} de {preferred_day.year}"
    return (f"Reunión «{subject}» agendada el {fecha} a las {start_time}:00 durante {duration_minutes} minutos "
            f"con {len(attendees)} asistentes")


@tool
def check_calendar_availability(day: str) -> str:
    """Consulta la disponibilidad del calendario para un día.

    Args:
        day: Día a consultar (por ejemplo, ``2026-11-03``).

    Returns:
        Los huecos libres (simulados).
    """
    return f"Huecos libres el {day}: 9:00, 14:00, 16:00"


@tool
class Done(BaseModel):
    """El correo ya se ha enviado."""

    done: bool


TOOLS = [write_email, schedule_meeting, check_calendar_availability, Done]
TOOLS_BY_NAME = {t.name: t for t in TOOLS}


# =============================================================================
# 4. ESTADO Y ESQUEMA DEL ROUTER (Lección 2)
# =============================================================================
class RouterSchema(BaseModel):
    """Analiza el correo sin leer y enrútalo según su contenido."""

    reasoning: str = Field(description="Razonamiento paso a paso detrás de la clasificación.")
    classification: Literal["ignore", "respond", "notify"] = Field(
        description="La clasificación del correo: 'ignore' para correos irrelevantes, "
        "'notify' para información importante que no necesita respuesta, "
        "'respond' para correos que necesitan una respuesta."
    )


class StateInput(TypedDict):
    """Entrada del grafo: solo el correo (el resto de claves las rellena el propio grafo)."""

    email_input: dict


class State(MessagesState):
    """``MessagesState`` (clave ``messages``) ampliado con el correo y la decisión de triaje."""

    email_input: dict
    classification_decision: Literal["ignore", "respond", "notify"]


# =============================================================================
# 5. ROUTER DE TRIAJE (Lección 2): un nodo que devuelve Command
# =============================================================================
def triage_router(state: State) -> Command[Literal["response_agent", "__end__"]]:
    """Analiza el correo y decide si responder, solo notificar o ignorar.

    El triaje evita perder tiempo con marketing y spam, anuncios generales o mensajes
    dirigidos a otros equipos. ``Command`` combina la actualización del estado (``update``)
    y el control de flujo (``goto``) en un solo paso.

    Args:
        state: Estado con ``email_input``.

    Returns:
        ``Command`` con la decisión; si hay que responder, el correo viaja en ``messages``.
    """
    author, to, subject, email_thread = parse_email(state["email_input"])
    system_prompt = TRIAGE_SYSTEM_PROMPT.format(
        background=DEFAULT_BACKGROUND, triage_instructions=DEFAULT_TRIAGE_INSTRUCTIONS
    )
    user_prompt = TRIAGE_USER_PROMPT.format(author=author, to=to, subject=subject, email_thread=email_thread)

    # Salida estructurada: el modelo debe ajustarse al esquema RouterSchema.
    llm_router = obtener_modelo().with_structured_output(RouterSchema)
    resultado = llm_router.invoke(
        [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}]
    )

    if resultado.classification == "respond":
        print("📧 Clasificación: RESPOND - este correo requiere respuesta")
        goto = "response_agent"
        update = {
            "classification_decision": resultado.classification,
            # El router se comunica con el agente a través del estado: le deja el correo en messages.
            "messages": [
                {"role": "user", "content": f"Responde al correo: {format_email_markdown(subject, author, to, email_thread)}"}
            ],
        }
    elif resultado.classification == "ignore":
        print("🚫 Clasificación: IGNORE - este correo se puede ignorar sin problema")
        goto = END
        update = {"classification_decision": resultado.classification}
    elif resultado.classification == "notify":
        print("🔔 Clasificación: NOTIFY - este correo contiene información importante")
        goto = END  # de momento solo termina; en el Módulo 4 irá a la Agent Inbox
        update = {"classification_decision": resultado.classification}
    else:
        raise ValueError(f"Clasificación no válida: {resultado.classification}")
    return Command(goto=goto, update=update)


# =============================================================================
# 6. AGENTE DE RESPUESTA (Lección 3): nodo LLM + nodo de herramientas + bucle
# =============================================================================
def llm_call(state: State) -> Dict[str, List[Any]]:
    """Nodo LLM: el modelo decide qué herramienta llamar (llamada forzada con ``tool_choice="any"``)."""
    llm_with_tools = obtener_modelo().bind_tools(TOOLS, tool_choice="any")
    prompt_sistema = AGENT_SYSTEM_PROMPT.format(
        tools_prompt=AGENT_TOOLS_PROMPT,
        today=datetime.now().strftime("%Y-%m-%d"),
        background=DEFAULT_BACKGROUND,
        response_preferences=DEFAULT_RESPONSE_PREFERENCES,
        cal_preferences=DEFAULT_CAL_PREFERENCES,
    )
    return {"messages": [llm_with_tools.invoke([{"role": "system", "content": prompt_sistema}] + state["messages"])]}


def tool_handler(state: State) -> Dict[str, List[Dict[str, Any]]]:
    """Nodo de herramientas: ejecuta cada llamada del último mensaje y devuelve los ``ToolMessage``."""
    resultado = []
    for llamada in state["messages"][-1].tool_calls:
        herramienta = TOOLS_BY_NAME[llamada["name"]]
        observacion = herramienta.invoke(llamada["args"])
        resultado.append({"role": "tool", "content": observacion, "tool_call_id": llamada["id"]})
    return {"messages": resultado}


def should_continue(state: State) -> Literal["tool_handler", "__end__"]:
    """Arista condicional: termina cuando se llama a ``Done``; si no, ejecuta las herramientas.

    A diferencia del Módulo 1 (terminar cuando no hay llamadas a herramientas), aquí la condición
    de terminación es una herramienta concreta.

    Note:
        El código del curso devuelve el destino al mirar la PRIMERA llamada y devuelve ``None``
        si no hay ninguna. Aquí se comprueban todas las llamadas y se termina si no hay ninguna,
        para evitar ese caso límite (con ``tool_choice="any"`` siempre habrá una).
    """
    ultimo = state["messages"][-1]
    if not ultimo.tool_calls:
        return END
    if any(llamada["name"] == "Done" for llamada in ultimo.tool_calls):
        return END
    return "tool_handler"


def construir_agente():
    """Compila el agente de respuesta: llm_call -> (tool_handler -> llm_call)* -> END."""
    constructor = StateGraph(State)
    constructor.add_node("llm_call", llm_call)
    constructor.add_node("tool_handler", tool_handler)
    constructor.add_edge(START, "llm_call")
    constructor.add_conditional_edges("llm_call", should_continue, {"tool_handler": "tool_handler", END: END})
    constructor.add_edge("tool_handler", "llm_call")
    return constructor.compile()


# =============================================================================
# 7. COMPOSICIÓN (Lección 4): el agente es un SUBGRAFO del workflow general
# =============================================================================
def construir_asistente():
    """Compila el asistente completo: START -> triage_router -> (response_agent | END)."""
    flujo = (
        StateGraph(State, input_schema=StateInput)
        .add_node(triage_router)                      # el nombre del nodo es el de la función
        .add_node("response_agent", construir_agente())  # un grafo compilado se puede usar como nodo
        .add_edge(START, "triage_router")
    )
    return flujo.compile()


# Grafo de nivel de módulo: es el que expondría ``langgraph dev`` (ver la guía).
# Se compila SIN checkpointer: la plataforma lo suministra (Módulo 6).
email_assistant = construir_asistente()


# =============================================================================
# 8. CORREOS DE EJEMPLO Y DEMOS
# =============================================================================
CORREO_NOTIFICAR = {
    "author": "Administración de sistemas <sysadmin@empresa.com>",
    "to": "Equipo de desarrollo <dev@empresa.com>",
    "subject": "Mantenimiento programado - caída de la base de datos",
    "email_thread": (
        "Hola, equipo:\n\nOs recordamos que esta noche, de 2:00 a 4:00 (hora peninsular), haremos el mantenimiento "
        "programado de la base de datos de producción. Durante ese tiempo todos los servicios de base de datos "
        "estarán fuera de servicio.\n\nPlanificad vuestro trabajo en consecuencia y comprobad que no haya despliegues "
        "críticos en esa franja.\n\nGracias,\nEquipo de administración de sistemas"
    ),
}

CORREO_RESPONDER = {
    "author": "Alicia Sánchez <alicia.sanchez@empresa.com>",
    "to": "Juan Pérez <juan.perez@empresa.com>",
    "subject": "Una duda sobre la documentación de la API",
    "email_thread": (
        "Hola, Juan:\nEstaba revisando la documentación de la API del nuevo servicio de autenticación y veo que "
        "faltan algunos endpoints en las especificaciones. ¿Puedes aclararme si es intencionado o si deberíamos "
        "actualizar la documentación?\nEn concreto, me refiero a:\n- /auth/refresh\n- /auth/validate\n¡Gracias!\nAlicia"
    ),
}

CORREO_REUNION = {
    "author": "Beatriz Gómez <beatriz.gomez@empresa.com>",
    "to": "Juan Pérez <juan.perez@empresa.com>",
    "subject": "Reunión para revisar el diseño de la API",
    "email_thread": (
        "Hola, Juan:\nMe gustaría que quedáramos esta semana para revisar el diseño de la API de autenticación. "
        "Calculo unos 45 minutos. ¿Qué día te viene bien?\nUn saludo,\nBeatriz"
    ),
}

CORREO_IGNORAR = {
    "author": "Ofertas Cloud <marketing@ofertas-cloud.example>",
    "to": "Juan Pérez <juan.perez@empresa.com>",
    "subject": "¡Boletín de promoción: 50 % de descuento en tu primer año!",
    "email_thread": "Aprovecha nuestra promoción exclusiva. Solo este mes, hasta fin de existencias.",
}


def demo_herramientas() -> None:
    """Lección 3: las herramientas simuladas y la herramienta ``Done`` (no necesita modelo)."""
    print("\n===== Lección 3 · Herramientas simuladas =====")
    print("Herramientas:", list(TOOLS_BY_NAME))
    print("Argumentos de schedule_meeting:", list(schedule_meeting.args))
    print("Argumentos de Done            :", list(Done.args))
    print(check_calendar_availability.invoke({"day": "2026-11-03"}))
    print(schedule_meeting.invoke({
        "attendees": ["a@empresa.com", "b@empresa.com"], "subject": "Revisión de la API",
        "duration_minutes": 45, "preferred_day": "2026-11-03", "start_time": 15,
    }))
    print(write_email.invoke({"to": "a@empresa.com", "subject": "Prueba", "content": "Hola."}))


def demo_triaje() -> None:
    """Lección 2: el router clasifica tres correos; solo «respond» llega al agente."""
    print("\n===== Lección 2 · Triaje de tres correos =====")
    for nombre, correo in [("notificar", CORREO_NOTIFICAR), ("ignorar", CORREO_IGNORAR), ("responder", CORREO_RESPONDER)]:
        print(f"\n--- Correo para «{nombre}»: {correo['subject']}")
        resultado = email_assistant.invoke({"email_input": correo})
        print("Decisión:", resultado["classification_decision"], "| mensajes en el estado:", len(resultado.get("messages", [])))


def demo_agente() -> None:
    """Lección 3: el agente solo (sin router), con una petición de reunión."""
    print("\n===== Lección 3 · Agente de respuesta solo =====")
    agente = construir_agente()
    autor, para, asunto, hilo = parse_email(CORREO_REUNION)
    entrada = {"messages": [{"role": "user", "content": f"Responde al correo: {format_email_markdown(asunto, autor, para, hilo)}"}]}
    resultado = agente.invoke(entrada)
    for mensaje in resultado["messages"]:
        mensaje.pretty_print()


def demo_completo() -> None:
    """Lección 4: asistente completo (router + subgrafo) con un correo que hay que responder."""
    print("\n===== Lección 4 · Asistente completo =====")
    resultado = email_assistant.invoke({"email_input": CORREO_RESPONDER})
    for mensaje in resultado["messages"]:
        mensaje.pretty_print()
    print("\nDiagrama del grafo (Mermaid, con el subgrafo desplegado):")
    print(email_assistant.get_graph(xray=True).draw_mermaid())


# =============================================================================
# 9. PUNTO DE ENTRADA
# =============================================================================
DEMOS = {
    "herramientas": demo_herramientas,
    "triaje": demo_triaje,
    "agente": demo_agente,
    "completo": demo_completo,
}


def main() -> None:
    """Ejecuta las demos pedidas por argumento (o todas si no se pasa ninguna)."""
    elegidas = sys.argv[1:] or list(DEMOS)
    for nombre in elegidas:
        if nombre not in DEMOS:
            print(f"Demo desconocida: {nombre!r}. Disponibles: {', '.join(DEMOS)}")
            sys.exit(2)
        DEMOS[nombre]()


if __name__ == "__main__":
    main()

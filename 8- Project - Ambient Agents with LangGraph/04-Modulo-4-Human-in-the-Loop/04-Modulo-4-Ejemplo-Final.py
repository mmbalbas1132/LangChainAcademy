"""
EJEMPLO FINAL DEL MÓDULO 4 · Asistente de correo con «human in the loop» (Agent Inbox)
======================================================================================

Un único programa autocontenido que reúne TODO lo explicado en el Módulo 4 de «Project: Ambient
Agents with LangGraph». Parte del asistente del Módulo 2 (router + agente de respuesta) y le añade
interrupciones en DOS sitios: tras un aviso del router (``notify``) y antes de las llamadas a
herramientas sensibles (``write_email``, ``schedule_meeting``, ``Question``). El paquete
``email_assistant`` del repositorio tampoco hace falta: sus prompts y utilidades están traducidos.

    Lección 1 · Qué es «human in the loop» y qué ve Agent Inbox
        ``crear_peticion``           Carga útil del ``interrupt``: ``action_request``, ``config``, ``description``.
        ``format_for_display``       Formato Markdown de la llamada a herramienta para la bandeja.
    Lección 2 · Interrupción tras el triaje
        ``triage_router``            ``notify`` ahora va a ``triage_interrupt_handler``.
        ``triage_interrupt_handler`` ``interrupt`` → ``response`` (responder) o ``ignore`` (terminar).
    Lección 3 · Interrupción antes de las herramientas sensibles
        ``Question``                 Herramienta nueva: el agente pregunta al usuario en vez de adivinar.
        ``interrupt_handler``        ``accept`` / ``edit`` / ``ignore`` / ``response`` por cada llamada.
    Lección 4 · Ejecutarlo con el SDK y con Agent Inbox
        ``demo_*``                   ``stream`` hasta la interrupción y ``Command(resume=[{"type": …}])``.
        ``email_assistant``          Grafo sin checkpointer, listo para ``langgraph dev`` + Agent Inbox.

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY``. Opcional: ``LANGSMITH_*``.
* Paquetes: langchain, langchain-openai, langgraph, python-dotenv, pydantic (ver ``requirements.txt``).
* Todas las demos llaman al modelo. Las «respuestas del usuario» las simula el propio programa (no hace
  falta Agent Inbox para ejecutarlo).

Cambiar de modelo
-----------------
El modelo se define en UNA línea (``MODELO``). El curso usa ``openai:gpt-4.1``. Alternativa DeepSeek
(requiere ``pip install langchain-deepseek`` y ``DEEPSEEK_API_KEY``)::

    init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)

Límites: este módulo depende de ``tool_choice="required"`` (llamada forzada) y de ``with_structured_output``;
con DeepSeek pueden comportarse distinto y no se ha probado. Agent Inbox no depende del modelo.

Uso
---
    python 04-Modulo-4-Ejemplo-Final.py                    # todas las demos
    python 04-Modulo-4-Ejemplo-Final.py editar feedback    # solo esas demos
    # demos: aceptar | editar | feedback | pregunta | notificar
"""

import sys
import uuid
from datetime import datetime
from functools import lru_cache
from typing import Any, Callable, Dict, List, Literal, Optional, Tuple

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.types import Command, interrupt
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
# 3. PROMPTS DEL MODO «HUMAN IN THE LOOP» (traducidos del repositorio)
# =============================================================================
HITL_TOOLS_PROMPT = """
1. write_email(to, subject, content) - Envía correos a los destinatarios indicados
2. schedule_meeting(attendees, subject, duration_minutes, preferred_day, start_time) - Agenda reuniones en el calendario; preferred_day es un objeto datetime
3. check_calendar_availability(day) - Consulta los huecos libres de un día
4. Question(content) - Hace al usuario cualquier pregunta de seguimiento
5. Done - El correo ya se ha enviado
"""

AGENT_SYSTEM_PROMPT_HITL = """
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
3. Si el correo entrante hace al usuario una pregunta directa y no tienes contexto para responderla, usa la herramienta Question para preguntarle al usuario
4. Para responder al correo, redacta la respuesta con la herramienta write_email
5. Para peticiones de reunión, usa la herramienta check_calendar_availability para encontrar huecos libres
6. Para agendar una reunión, usa la herramienta schedule_meeting con un objeto datetime en preferred_day
   - La fecha de hoy es {today}: úsala para agendar con exactitud
7. Si has agendado una reunión, redacta una respuesta breve con la herramienta write_email
8. Tras usar la herramienta write_email, la tarea está completa
9. Si ya has enviado el correo, usa la herramienta Done para indicar que la tarea ha terminado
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


# =============================================================================
# 4. HERRAMIENTAS SIMULADAS (Lección 3): las de siempre + Question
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
class Question(BaseModel):
    """Pregunta para el usuario."""  # ¡Nueva! El agente pregunta en vez de adivinar.

    content: str


@tool
class Done(BaseModel):
    """El correo ya se ha enviado."""

    done: bool


TOOLS = [write_email, schedule_meeting, check_calendar_availability, Question, Done]
TOOLS_BY_NAME = {t.name: t for t in TOOLS}

# Herramientas sensibles: antes de ejecutarlas se pide la opinión del humano. Las demás se ejecutan sin interrumpir.
HITL_TOOLS = ["write_email", "schedule_meeting", "Question"]


# =============================================================================
# 5. ESTADO Y ESQUEMA DEL ROUTER (igual que en el Módulo 2)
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
    """Entrada del grafo: solo el correo."""

    email_input: dict


class State(MessagesState):
    """``MessagesState`` ampliado con el correo y la decisión de triaje."""

    email_input: dict
    classification_decision: Literal["ignore", "respond", "notify"]


# =============================================================================
# 6. PETICIÓN DE INTERRUPCIÓN Y FORMATO PARA AGENT INBOX (Lección 1)
# =============================================================================
def format_for_display(tool_call: Dict[str, Any]) -> str:
    """Da formato Markdown a una llamada a herramienta para mostrarla en Agent Inbox.

    Args:
        tool_call: La llamada a herramienta (``name`` y ``args``).

    Returns:
        Texto Markdown con la llamada.
    """
    args = tool_call["args"]
    if tool_call["name"] == "write_email":
        return f"""# Borrador de correo

**Para**: {args.get("to")}
**Asunto**: {args.get("subject")}

{args.get("content")}
"""
    if tool_call["name"] == "schedule_meeting":
        return f"""# Invitación de calendario

**Reunión**: {args.get("subject")}
**Asistentes**: {', '.join(args.get("attendees") or [])}
**Duración**: {args.get("duration_minutes")} minutos
**Día**: {args.get("preferred_day")}
"""
    if tool_call["name"] == "Question":
        return f"""# Pregunta para el usuario

{args.get("content")}
"""
    return f"# Llamada a herramienta: {tool_call['name']}\n\nArgumentos:\n{args}\n"


def crear_peticion(action: str, args: dict, description: str, ignore: bool, respond: bool, edit: bool, accept: bool) -> dict:
    """Construye la carga útil que se pasa a ``interrupt`` y que Agent Inbox sabe pintar.

    Args:
        action: Título de la tarjeta (nombre de la herramienta o texto libre).
        args: Argumentos de la acción; la bandeja los muestra y, si ``edit``, permite cambiarlos.
        description: Texto detallado (admite Markdown): aquí va el correo.
        ignore: Permite «ignorar».
        respond: Permite «responder» con feedback en lenguaje natural.
        edit: Permite «editar» los argumentos.
        accept: Permite «aceptar» tal cual.

    Returns:
        Diccionario con ``action_request``, ``config`` y ``description``.
    """
    return {
        "action_request": {"action": action, "args": args},
        "config": {"allow_ignore": ignore, "allow_respond": respond, "allow_edit": edit, "allow_accept": accept},
        "description": description,
    }


# =============================================================================
# 7. ROUTER DE TRIAJE E INTERRUPCIÓN TRAS EL AVISO (Lección 2)
# =============================================================================
def triage_router(state: State) -> Command[Literal["triage_interrupt_handler", "response_agent", "__end__"]]:
    """Analiza el correo y decide si responder, avisar al usuario o ignorar.

    Novedad respecto al Módulo 2: ``notify`` ya no termina, sino que va a ``triage_interrupt_handler``
    para que el aviso llegue a Agent Inbox (cambio de una línea).
    """
    author, to, subject, email_thread = parse_email(state["email_input"])
    user_prompt = TRIAGE_USER_PROMPT.format(author=author, to=to, subject=subject, email_thread=email_thread)
    email_markdown = format_email_markdown(subject, author, to, email_thread)
    system_prompt = TRIAGE_SYSTEM_PROMPT.format(
        background=DEFAULT_BACKGROUND, triage_instructions=DEFAULT_TRIAGE_INSTRUCTIONS
    )

    llm_router = obtener_modelo().with_structured_output(RouterSchema)
    resultado = llm_router.invoke(
        [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}]
    )
    clasificacion = resultado.classification

    if clasificacion == "respond":
        print("📧 Clasificación: RESPOND - este correo requiere respuesta")
        goto = "response_agent"
        update = {
            "classification_decision": clasificacion,
            "messages": [{"role": "user", "content": f"Responde al correo: {email_markdown}"}],
        }
    elif clasificacion == "ignore":
        print("🚫 Clasificación: IGNORE - este correo se puede ignorar sin problema")
        goto = END
        update = {"classification_decision": clasificacion}
    elif clasificacion == "notify":
        print("🔔 Clasificación: NOTIFY - este correo contiene información importante")
        goto = "triage_interrupt_handler"  # ¡Nuevo!
        update = {"classification_decision": clasificacion}
    else:
        raise ValueError(f"Clasificación no válida: {clasificacion}")
    return Command(goto=goto, update=update)


def triage_interrupt_handler(state: State) -> Command[Literal["response_agent", "__end__"]]:
    """Muestra el aviso al usuario en Agent Inbox y actúa según su respuesta.

    El usuario solo puede ``ignore`` (terminar) o ``response`` (dar feedback: entonces se responde).
    """
    author, to, subject, email_thread = parse_email(state["email_input"])
    email_markdown = format_email_markdown(subject, author, to, email_thread)
    mensajes = [{"role": "user", "content": f"Correo sobre el que avisar al usuario: {email_markdown}"}]

    peticion = crear_peticion(
        action=f"Asistente de correo: {state['classification_decision']}",
        args={},
        description=email_markdown,  # el correo, que la bandeja pinta como descripción
        ignore=True, respond=True, edit=False, accept=False,
    )

    # Agent Inbox responde con una LISTA de diccionarios {type, args}; type ∈ accept | edit | ignore | response.
    respuesta = interrupt([peticion])[0]

    if respuesta["type"] == "response":
        mensajes.append({
            "role": "user",
            "content": f"El usuario quiere responder al correo. Usa este feedback para responder: {respuesta['args']}",
        })
        goto = "response_agent"
    elif respuesta["type"] == "ignore":
        goto = END
    else:
        raise ValueError(f"Respuesta no válida: {respuesta}")
    return Command(goto=goto, update={"messages": mensajes})


# =============================================================================
# 8. AGENTE CON INTERRUPCIONES (Lección 3)
# =============================================================================
def llm_call(state: State) -> Dict[str, List[Any]]:
    """Nodo LLM: igual que en el Módulo 2 pero con el prompt HITL (que incluye ``Question``)."""
    llm_with_tools = obtener_modelo().bind_tools(TOOLS, tool_choice="required")
    prompt_sistema = AGENT_SYSTEM_PROMPT_HITL.format(
        tools_prompt=HITL_TOOLS_PROMPT,
        today=datetime.now().strftime("%Y-%m-%d"),
        background=DEFAULT_BACKGROUND,
        response_preferences=DEFAULT_RESPONSE_PREFERENCES,
        cal_preferences=DEFAULT_CAL_PREFERENCES,
    )
    return {"messages": [llm_with_tools.invoke([{"role": "system", "content": prompt_sistema}] + state["messages"])]}


# Qué acciones permite Agent Inbox para cada herramienta sensible: (ignore, respond, edit, accept)
_PERMISOS = {
    "write_email": (True, True, True, True),
    "schedule_meeting": (True, True, True, True),
    "Question": (True, True, False, False),  # solo ignorar o responder: no tiene sentido editar ni aceptar
}
_TEXTO_IGNORAR = {
    "write_email": "El usuario ha ignorado este borrador de correo. Ignora este correo y termina el flujo.",
    "schedule_meeting": "El usuario ha ignorado este borrador de reunión. Ignora este correo y termina el flujo.",
    "Question": "El usuario ha ignorado esta pregunta. Ignora este correo y termina el flujo.",
}
_TEXTO_FEEDBACK = {
    "write_email": "El usuario ha dado feedback, que podemos incorporar al correo. Feedback: {feedback}",
    "schedule_meeting": "El usuario ha dado feedback, que podemos incorporar a la petición de reunión. Feedback: {feedback}",
    "Question": "El usuario ha respondido a la pregunta; podemos usar su respuesta en las acciones siguientes. Feedback: {feedback}",
}


def interrupt_handler(state: State) -> Command[Literal["llm_call", "__end__"]]:
    """Pide revisión humana de cada llamada a herramienta sensible antes de ejecutarla.

    Respuestas posibles de Agent Inbox (``respuesta["type"]``):

    * ``accept``: se ejecuta la herramienta con los argumentos originales.
    * ``edit``: se edita la llamada del modelo con los argumentos nuevos y se ejecuta con ellos
      (así el historial de mensajes es coherente con lo que realmente se ejecutó).
    * ``ignore``: no se ejecuta y se termina el flujo.
    * ``response``: feedback en lenguaje natural; no se ejecuta y el agente REGENERA la llamada.

    Returns:
        ``Command`` con los mensajes resultantes y el siguiente nodo (``llm_call`` o ``END``).
    """
    resultado: List[Any] = []
    goto = "llm_call"

    for llamada in state["messages"][-1].tool_calls:
        nombre = llamada["name"]

        # Las herramientas no sensibles (p. ej. consultar el calendario) se ejecutan sin interrumpir.
        if nombre not in HITL_TOOLS:
            observacion = TOOLS_BY_NAME[nombre].invoke(llamada["args"])
            resultado.append({"role": "tool", "content": observacion, "tool_call_id": llamada["id"]})
            continue

        # Descripción para la bandeja: el correo original + la llamada formateada.
        autor, para, asunto, hilo = parse_email(state["email_input"])
        descripcion = format_email_markdown(asunto, autor, para, hilo) + format_for_display(llamada)
        ignore, respond, edit, accept = _PERMISOS[nombre]
        peticion = crear_peticion(nombre, llamada["args"], descripcion, ignore, respond, edit, accept)

        respuesta = interrupt([peticion])[0]  # se pausa aquí hasta que llegue la respuesta del usuario

        if respuesta["type"] == "accept":
            observacion = TOOLS_BY_NAME[nombre].invoke(llamada["args"])
            resultado.append({"role": "tool", "content": observacion, "tool_call_id": llamada["id"]})

        elif respuesta["type"] == "edit":
            argumentos_editados = respuesta["args"]["args"]
            mensaje_ia = state["messages"][-1]
            id_llamada = llamada["id"]
            # Nueva lista de llamadas: se quita la editada y se añade la versión nueva (sin mutar la original).
            llamadas_nuevas = [tc for tc in mensaje_ia.tool_calls if tc["id"] != id_llamada] + [
                {"type": "tool_call", "name": nombre, "args": argumentos_editados, "id": id_llamada}
            ]
            # El reductor add_messages SOBRESCRIBE por id: esta copia reemplaza al mensaje del modelo.
            resultado.append(mensaje_ia.model_copy(update={"tool_calls": llamadas_nuevas}))
            if nombre in ("write_email", "schedule_meeting"):
                observacion = TOOLS_BY_NAME[nombre].invoke(argumentos_editados)
                resultado.append({"role": "tool", "content": observacion, "tool_call_id": id_llamada})
            else:
                raise ValueError(f"No se puede editar la herramienta: {nombre}")

        elif respuesta["type"] == "ignore":
            resultado.append({"role": "tool", "content": _TEXTO_IGNORAR[nombre], "tool_call_id": llamada["id"]})
            goto = END

        elif respuesta["type"] == "response":
            texto = _TEXTO_FEEDBACK[nombre].format(feedback=respuesta["args"])
            resultado.append({"role": "tool", "content": texto, "tool_call_id": llamada["id"]})

        else:
            raise ValueError(f"Respuesta no válida: {respuesta}")

    return Command(goto=goto, update={"messages": resultado})


def should_continue(state: State) -> Literal["interrupt_handler", "__end__"]:
    """Arista condicional: termina al llamar a ``Done``; si no, pasa por el gestor de interrupciones."""
    ultimo = state["messages"][-1]
    if not ultimo.tool_calls or any(llamada["name"] == "Done" for llamada in ultimo.tool_calls):
        return END
    return "interrupt_handler"


def construir_agente():
    """Compila el agente: llm_call -> interrupt_handler -> (llm_call | END). Sin checkpointer."""
    constructor = StateGraph(State)
    constructor.add_node("llm_call", llm_call)
    constructor.add_node("interrupt_handler", interrupt_handler)
    constructor.add_edge(START, "llm_call")
    constructor.add_conditional_edges("llm_call", should_continue, {"interrupt_handler": "interrupt_handler", END: END})
    return constructor.compile()


# =============================================================================
# 9. COMPOSICIÓN (Lección 4)
# =============================================================================
overall_workflow = (
    StateGraph(State, input_schema=StateInput)
    .add_node(triage_router)
    .add_node(triage_interrupt_handler)
    .add_node("response_agent", construir_agente())
    .add_edge(START, "triage_router")
)

# Grafo de nivel de módulo para ``langgraph dev``: SIN checkpointer (lo suministra la plataforma).
email_assistant = overall_workflow.compile()


def nuevo_hilo() -> Tuple[Any, dict]:
    """Grafo con un ``InMemorySaver`` nuevo y la configuración de un hilo nuevo (necesario para interrumpir/reanudar)."""
    grafo = overall_workflow.compile(checkpointer=InMemorySaver())
    return grafo, {"configurable": {"thread_id": str(uuid.uuid4())}}


# =============================================================================
# 10. CORREOS DE EJEMPLO Y UTILIDADES DE LAS DEMOS
# =============================================================================
CORREO_REUNION = {
    "to": "Lance Martín <lance@empresa.com>",
    "author": "Gestor del cliente <gestor@cliente.com>",
    "subject": "Temporada de impuestos: programemos una llamada",
    "email_thread": (
        "Lance:\n\nOtra vez es temporada de impuestos y quería programar una llamada para hablar de tus estrategias de "
        "planificación fiscal de este año. Tengo algunas sugerencias que podrían ahorrarte dinero.\n\n"
        "¿Estás disponible la semana que viene? Me vendría mejor el martes o el jueves por la tarde, unos 45 minutos.\n\n"
        "Un saludo,\nGestor"
    ),
}

CORREO_PREGUNTA = {
    "to": "Lance Martín <lance@empresa.com>",
    "author": "Pareja <pareja@casa.example>",
    "subject": "¿Cena?",
    "email_thread": "Oye, ¿prefieres comida italiana o india esta noche?",
}

CORREO_AVISO = {
    "to": "Equipo de desarrollo <dev@empresa.com>",
    "author": "Administración de sistemas <sysadmin@empresa.com>",
    "subject": "Mantenimiento programado - caída de la base de datos",
    "email_thread": (
        "Hola, equipo:\n\nOs recordamos que esta noche, de 2:00 a 4:00 (hora peninsular), haremos el mantenimiento "
        "programado de la base de datos de producción. Durante ese tiempo todos los servicios de base de datos "
        "estarán fuera de servicio.\n\nGracias,\nEquipo de administración de sistemas"
    ),
}

ARGS_REUNION_EDITADOS = {
    "attendees": ["gestor@cliente.com", "lance@empresa.com"],
    "subject": "Conversación sobre planificación fiscal",
    "duration_minutes": 30,  # antes: 45
    "preferred_day": "2026-11-05",
    "start_time": 14,
}

ARGS_CORREO_EDITADOS = {
    "to": "gestor@cliente.com",
    "subject": "Re: Temporada de impuestos: programemos una llamada",
    "content": (
        "Hola, Gestor:\n\nGracias por escribirme sobre la planificación fiscal. He agendado una llamada de 30 minutos "
        "el jueves a las 14:00. ¿Te viene bien?\n\nUn saludo,\nLance Martín"
    ),
}


def avanzar(grafo: Any, entrada: Any, hilo: dict) -> Optional[dict]:
    """Ejecuta (o reanuda) el grafo hasta la siguiente interrupción o hasta el final.

    Args:
        grafo: Grafo compilado con checkpointer.
        entrada: Entrada inicial (``{"email_input": …}``) o ``Command(resume=[…])`` para reanudar.
        hilo: Configuración con el ``thread_id``.

    Returns:
        El ``action_request`` de la interrupción pendiente, o ``None`` si el grafo terminó.
    """
    pendiente = None
    for fragmento in grafo.stream(entrada, config=hilo):
        if "__interrupt__" in fragmento:
            pendiente = fragmento["__interrupt__"][0].value[0]["action_request"]
            print(f"   ⏸  INTERRUPCIÓN → acción: {pendiente['action']} | argumentos: {pendiente['args']}")
    return pendiente


def responder(grafo: Any, hilo: dict, tipo: str, args: Any = None) -> Optional[dict]:
    """Simula la respuesta del usuario en Agent Inbox: ``Command(resume=[{"type": …, "args": …}])``."""
    carga: Dict[str, Any] = {"type": tipo}
    if args is not None:
        carga["args"] = args
    print(f"   ▶  El usuario responde: {tipo}" + (f" → {args if tipo == 'response' else '(argumentos editados)'}" if args else ""))
    return avanzar(grafo, Command(resume=[carga]), hilo)


def aceptar_todo(grafo: Any, hilo: dict, pendiente: Optional[dict], maximo: int = 10) -> None:
    """Acepta cada interrupción pendiente hasta que el grafo termine (con un tope por seguridad)."""
    for _ in range(maximo):
        if not pendiente:
            return
        pendiente = responder(grafo, hilo, "accept")
    print(f"   ⚠️  Se alcanzó el tope de {maximo} aprobaciones: el agente sigue pidiendo revisiones.")


def mostrar_historial(grafo: Any, hilo: dict) -> List[Any]:
    """Imprime el historial de mensajes del hilo y lo devuelve."""
    mensajes = grafo.get_state(hilo).values["messages"]
    print("   --- Historial de mensajes ---")
    for mensaje in mensajes:
        mensaje.pretty_print()
    return mensajes


def llamadas_del_historial(mensajes: List[Any]) -> List[Tuple[str, dict]]:
    """Pares (nombre, argumentos) de todas las llamadas a herramientas del historial."""
    return [(c["name"], c["args"]) for m in mensajes if getattr(m, "tool_calls", None) for c in m.tool_calls]


# =============================================================================
# 11. DEMOS
# =============================================================================
def demo_aceptar() -> None:
    """Lección 4: ejecutar hasta cada interrupción y ACEPTAR (sin tocar nada)."""
    print("\n===== Lección 4 · Aceptar las llamadas a herramientas =====")
    grafo, hilo = nuevo_hilo()
    aceptar_todo(grafo, hilo, avanzar(grafo, {"email_input": CORREO_REUNION}, hilo))
    mensajes = mostrar_historial(grafo, hilo)
    print("   Llamadas:", [nombre for nombre, _ in llamadas_del_historial(mensajes)])


def demo_editar() -> None:
    """Lección 3: EDITAR los argumentos y comprobar que el historial queda coherente."""
    print("\n===== Lección 3 · Editar (y coherencia del historial) =====")
    grafo, hilo = nuevo_hilo()
    pendiente = avanzar(grafo, {"email_input": CORREO_REUNION}, hilo)
    assert pendiente and pendiente["action"] == "schedule_meeting"
    pendiente = responder(grafo, hilo, "edit", {"args": ARGS_REUNION_EDITADOS})
    assert pendiente and pendiente["action"] == "write_email"
    pendiente = responder(grafo, hilo, "edit", {"args": ARGS_CORREO_EDITADOS})
    mensajes = mostrar_historial(grafo, hilo)
    reuniones = [args for nombre, args in llamadas_del_historial(mensajes) if nombre == "schedule_meeting"]
    print("   Duración en la llamada del historial:", [r["duration_minutes"] for r in reuniones],
          "→ coherente con lo ejecutado:", all(r["duration_minutes"] == 30 for r in reuniones))


def demo_feedback() -> None:
    """Lección 3: FEEDBACK en lenguaje natural; el agente regenera la llamada a herramienta."""
    print("\n===== Lección 3 · Feedback (el agente regenera la llamada) =====")
    grafo, hilo = nuevo_hilo()
    avanzar(grafo, {"email_input": CORREO_REUNION}, hilo)
    pendiente = responder(
        grafo, hilo, "response", "Agéndala a 30 minutos en lugar de 45, y prefiero reuniones por la tarde, después de las 14:00."
    )
    pendiente = responder(grafo, hilo, "accept") if pendiente else None
    if pendiente:
        pendiente = responder(
            grafo, hilo, "response", "Más corto y menos formal. Termina con una frase de que tengo ganas de la reunión."
        )
    aceptar_todo(grafo, hilo, pendiente)
    mostrar_historial(grafo, hilo)


def demo_pregunta() -> None:
    """Lección 3: la herramienta ``Question`` — el agente pregunta en vez de adivinar."""
    print("\n===== Lección 3 · Herramienta Question =====")
    grafo, hilo = nuevo_hilo()
    pendiente = avanzar(grafo, {"email_input": CORREO_PREGUNTA}, hilo)
    pendiente = responder(grafo, hilo, "response", "Hagamos india.") if pendiente else None
    aceptar_todo(grafo, hilo, pendiente)
    mostrar_historial(grafo, hilo)


def demo_notificar() -> None:
    """Lección 2: interrupción tras un aviso del router; el usuario ignora o decide responder."""
    print("\n===== Lección 2 · Aviso del router (notify) =====")
    print("-- Caso A: el usuario IGNORA el aviso")
    grafo, hilo = nuevo_hilo()
    avanzar(grafo, {"email_input": CORREO_AVISO}, hilo)
    responder(grafo, hilo, "ignore")
    print("   Estado final: sin más interrupciones; mensajes:", len(grafo.get_state(hilo).values["messages"]))

    print("-- Caso B: el usuario da feedback y se RESPONDE al correo")
    grafo, hilo = nuevo_hilo()
    pendiente = avanzar(grafo, {"email_input": CORREO_AVISO}, hilo)
    pendiente = responder(grafo, hilo, "response", "Responde que ya lo sabíamos y que no hay despliegues previstos esa noche.")
    aceptar_todo(grafo, hilo, pendiente)
    mostrar_historial(grafo, hilo)


# =============================================================================
# 12. PUNTO DE ENTRADA
# =============================================================================
DEMOS: Dict[str, Callable[[], None]] = {
    "aceptar": demo_aceptar,
    "editar": demo_editar,
    "feedback": demo_feedback,
    "pregunta": demo_pregunta,
    "notificar": demo_notificar,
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

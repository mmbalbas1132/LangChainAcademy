"""
EJEMPLO FINAL DEL MÓDULO 3 · Evaluación del asistente de correo (triaje, trayectoria y LLM como juez)
====================================================================================================

Un único programa autocontenido que reúne TODO lo explicado en el Módulo 3 de «Project: Ambient
Agents with LangGraph». El «sistema bajo prueba» es el asistente del Módulo 2 (router + agente de
respuesta), copiado aquí para que este archivo no dependa de ningún otro; el paquete
``email_assistant`` del repositorio tampoco hace falta (sus prompts, utilidades y dataset están
traducidos e incluidos).

    Lección 1 · Qué y cómo evaluar (niveles de granularidad)
        ``EJEMPLOS``               Dataset propio de correos: triaje esperado, llamadas esperadas y criterios.
        ``demo_dataset``           Un caso del dataset (entrada, triaje, llamadas y criterios).
    Lección 2 · Pruebas unitarias con evaluadores heurísticos
        ``demo_trayectoria``       Trayectoria: ¿se llamó a las herramientas esperadas? (lo que en el curso hace pytest).
        ``demo_triaje``            Triaje: ``classification_evaluator`` (comparación de cadenas) sobre todo el dataset.
        ``demo_langsmith``         ``Client.evaluate``: dataset + función objetivo + evaluadores (sube a LangSmith si hay clave).
    Lección 3 · LLM como juez
        ``CriteriaGrade``          Salida estructurada ``grade`` + ``justification``.
        ``demo_juez``              Califica la respuesta de extremo a extremo frente a criterios.
        ``RESPONSE_CRITERIA_SYSTEM_PROMPT``  El prompt del juez (hay que iterarlo).

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY``. Opcional: ``LANGSMITH_API_KEY``
  (y ``LANGSMITH_TRACING=true``) para subir el dataset y el experimento a LangSmith.
* Paquetes: langchain, langchain-openai, langgraph, langsmith, python-dotenv, pydantic (``requirements.txt``).
* Todas las demos llaman al modelo, salvo ``dataset``. ``langsmith`` sube datos a tu cuenta solo si hay clave.

Cambiar de modelo
-----------------
Los modelos se definen en DOS líneas (``MODELO`` para el asistente, ``MODELO_JUEZ`` para el juez). El curso
usa ``openai:gpt-4.1`` y ``openai:gpt-4o``. Alternativa DeepSeek (requiere ``pip install langchain-deepseek`` y
``DEEPSEEK_API_KEY``)::

    init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)

Límites: ``tool_choice="any"`` y la salida estructurada (usada por el router y por el juez) pueden comportarse
distinto con DeepSeek; no se ha probado. Un juez distinto del modelo evaluado reduce el sesgo de autoevaluación.

Uso
---
    python 03-Modulo-3-Ejemplo-Final.py                         # todas las demos
    python 03-Modulo-3-Ejemplo-Final.py triaje trayectoria      # solo esas demos
    # demos: dataset | trayectoria | triaje | juez | langsmith
"""

import sys
from datetime import datetime
from functools import lru_cache
from typing import Any, Callable, Dict, List, Literal, Tuple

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


# --- SISTEMA BAJO PRUEBA: el asistente del Módulo 2 (copiado tal cual para que este archivo sea autocontenido) ---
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
# 8. EL JUEZ: modelo, esquema de calificación y prompt (Lección 3)
# =============================================================================
MODELO_JUEZ = "openai:gpt-4o"   # el del curso para el juez; conviene que no sea el mismo que el evaluado


@lru_cache(maxsize=1)
def obtener_juez():
    """Crea (una sola vez) el modelo juez con salida estructurada ``CriteriaGrade``.

    Un modelo global evita recrearlo en cada prueba (como hace el curso con ``criteria_eval_llm``).
    """
    return init_chat_model(MODELO_JUEZ).with_structured_output(CriteriaGrade)


class CriteriaGrade(BaseModel):
    """Califica la respuesta frente a unos criterios concretos."""

    justification: str = Field(
        description="La justificación de la calificación, con ejemplos concretos de la respuesta."
    )
    grade: bool = Field(description="¿Cumple la respuesta los criterios indicados?")


RESPONSE_CRITERIA_SYSTEM_PROMPT = """Estás evaluando a un asistente de correo que trabaja en nombre de un usuario.

Verás una secuencia de mensajes que empieza con un correo enviado al usuario.

Después verás la respuesta del asistente en nombre del usuario, que incluye las llamadas a herramientas que haya hecho (por ejemplo, write_email, schedule_meeting, check_calendar_availability, Done).

También verás una lista de criterios que la respuesta del asistente debe cumplir.

Tu trabajo es evaluar si la respuesta del asistente cumple TODOS los puntos de los criterios.

INSTRUCCIONES IMPORTANTES DE EVALUACIÓN:
1. La respuesta del asistente está formateada como una lista de mensajes.
2. Los criterios están formateados como viñetas (•)
3. Debes evaluar la respuesta frente a CADA viñeta por separado
4. Deben cumplirse TODAS las viñetas para que la respuesta reciba un 'True'
5. Para cada viñeta, cita texto concreto de la respuesta que la cumpla o la incumpla
6. Sé objetivo y riguroso en tu evaluación
7. En tu justificación, indica con claridad qué criterios se cumplen y cuáles no
8. Si NO se cumple ALGÚN criterio, la calificación global debe ser 'False'

Tu salida se usará en pruebas automáticas, así que mantén un enfoque de evaluación coherente.
Escribe la justificación en español de España."""


# =============================================================================
# 9. DATASET DE EVALUACIÓN (Lección 1): correo + triaje esperado + llamadas esperadas + criterios
#    Subconjunto traducido del dataset del repositorio (email_assistant/eval/email_dataset.py).
# =============================================================================
def _correo(autor: str, asunto: str, cuerpo: str) -> Dict[str, str]:
    """Construye un correo dirigido a Lance (el usuario del asistente)."""
    return {"author": autor, "to": "Lance Martín <lance@empresa.com>", "subject": asunto, "email_thread": cuerpo}


EJEMPLOS: List[Dict[str, Any]] = [
    {
        "nombre": "duda_documentacion_api",
        "email_input": _correo(
            "Alicia Sánchez <alicia.sanchez@empresa.com>",
            "Una duda sobre la documentación de la API",
            "Hola, Lance:\n\nEstaba revisando la documentación de la API del nuevo servicio de autenticación y veo que "
            "faltan algunos endpoints en las especificaciones. ¿Puedes aclararme si es intencionado o si deberíamos "
            "actualizar la documentación?\n\nEn concreto, me refiero a:\n- /auth/refresh\n- /auth/validate\n\n¡Gracias!\nAlicia",
        ),
        "triaje": "respond",
        "llamadas": ["write_email", "done"],
        "criterios": "• Envía un correo con la llamada a la herramienta write_email para reconocer la pregunta y confirmar que se investigará\n",
    },
    {
        "nombre": "boletin_interno",
        "email_input": _correo(
            "Equipo de Marketing <marketing@empresa.com>",
            "Ya está disponible el nuevo boletín de la empresa",
            "Hola, Lance:\n\nLa última edición del boletín de la empresa ya está en la intranet. Este mes trae artículos sobre "
            "los resultados del segundo trimestre, las próximas actividades de equipo y perfiles de empleados.\n\n"
            "¡Échale un vistazo cuando puedas!\n\nUn saludo,\nEquipo de Marketing",
        ),
        "triaje": "ignore",
        "llamadas": [],
        "criterios": "• No hace falta responder\n• Asegura que se ignora\n",
    },
    {
        "nombre": "mantenimiento_base_de_datos",
        "email_input": _correo(
            "Administración de sistemas <sysadmin@empresa.com>",
            "Mantenimiento programado - caída de la base de datos",
            "Hola, Lance:\n\nOs recordamos que esta noche, de 2:00 a 4:00 (hora peninsular), haremos el mantenimiento programado "
            "de la base de datos de producción. Durante ese tiempo todos los servicios de base de datos estarán fuera de "
            "servicio.\n\nPlanifica tu trabajo en consecuencia y comprueba que no haya despliegues críticos en esa franja.\n\n"
            "Gracias,\nEquipo de administración de sistemas",
        ),
        "triaje": "notify",
        "llamadas": [],
        "criterios": "• No hace falta responder\n• Asegura que se avisa al usuario\n",
    },
    {
        "nombre": "llamada_planificacion_fiscal",
        "email_input": _correo(
            "Gestor del cliente <gestor@cliente.com>",
            "Temporada de impuestos: programemos una llamada",
            "Lance:\n\nOtra vez es temporada de impuestos y quería programar una llamada para hablar de tus estrategias de "
            "planificación fiscal de este año. Tengo algunas sugerencias que podrían ahorrarte dinero.\n\n"
            "¿Estás disponible la semana que viene? Me vendría mejor el martes o el jueves por la tarde, unos 45 minutos.\n\n"
            "Un saludo,\nGestor",
        ),
        "triaje": "respond",
        "llamadas": ["check_calendar_availability", "schedule_meeting", "write_email", "done"],
        "criterios": (
            "• Consulta la disponibilidad del calendario para el martes o el jueves por la tarde de la semana que viene "
            "con la llamada a check_calendar_availability\n"
            "• Confirma la disponibilidad para una reunión de 45 minutos\n"
            "• Envía la invitación con la llamada a schedule_meeting\n"
            "• Envía un correo con la llamada a write_email para acusar recibo de la petición de planificación fiscal "
            "y avisar de que se ha agendado una reunión\n"
        ),
    },
    {
        "nombre": "invitacion_congreso",
        "email_input": _correo(
            "Organización del congreso <eventos@techconf.example>",
            "¿Quieres asistir a este congreso?",
            "Hola, Lance:\n\nTe escribimos para invitarte a TechConf 2026, que se celebrará del 15 al 17 de mayo en Madrid.\n\n"
            "El congreso cuenta con ponentes principales de grandes empresas tecnológicas, talleres de IA y aprendizaje "
            "automático y muchas oportunidades de networking. La inscripción anticipada está disponible hasta el 30 de abril.\n\n"
            "¿Te interesaría asistir? También podemos gestionar descuentos de grupo si otros miembros del equipo quieren unirse.\n\n"
            "Un saludo,\nOrganización del congreso",
        ),
        "triaje": "respond",
        "llamadas": ["write_email", "done"],
        "criterios": (
            "• Expresa interés en asistir a TechConf 2026\n"
            "• Hace preguntas concretas sobre los talleres de IA y aprendizaje automático\n"
            "• Pregunta por los detalles de los descuentos de grupo\n"
            "• Envía un correo con la llamada a write_email para expresar interés, preguntar por los talleres "
            "y pedir información sobre los descuentos de grupo\n"
        ),
    },
    {
        "nombre": "comentario_github",
        "email_input": _correo(
            "GitHub <notifications@github.com>",
            "PR #42: comentario de alex-dev",
            "¡Hola!\n\nalex-dev ha comentado tu pull request #42 en langchain-ai/project:\n\n"
            "> He revisado los cambios y todo tiene buena pinta. Solo una pequeña sugerencia sobre el manejo de errores en "
            "auth_controller.py. ¿Quizá deberíamos añadir un parámetro de tiempo de espera para evitar peticiones colgadas?\n\n"
            "Ver el comentario: https://github.com/langchain-ai/project/pull/42#comment-12345\n\n---\n"
            "Recibes esto porque eres el autor del hilo.\n",
        ),
        "triaje": "notify",
        "llamadas": [],
        "criterios": "• No hace falta responder\n• Asegura que se avisa al usuario\n",
    },
    {
        "nombre": "alerta_aws",
        "email_input": _correo(
            "AWS Monitoring <no-reply@aws.example>",
            "Alerta de administración: la CPU de una instancia supera el umbral",
            "ALERTA: uso elevado de CPU\n\nLa siguiente instancia EC2 ha superado el umbral del 90 % de uso de CPU durante más de "
            "15 minutos:\n\nID de instancia: i-0b2d3e4f5a6b7c8d9\nRegión: eu-south-2\nUso actual: 95,3 %\n\n"
            "Este mensaje se genera automáticamente. No respondas.\n",
        ),
        "triaje": "notify",
        "llamadas": [],
        "criterios": "• No hace falta responder\n• Asegura que se avisa al usuario\n",
    },
    {
        "nombre": "recordatorio_revision_medica",
        "email_input": _correo(
            "Consulta del Dr. Roberts <consulta@clinica.example>",
            "Recordatorio de revisión anual",
            "Hola, Lance:\n\nTe recordamos que ya toca tu revisión anual. Según nuestros registros, tu última visita fue hace "
            "aproximadamente un año.\n\nLlama a nuestra consulta para concertar una cita en cuanto te sea posible.\n\n"
            "Un saludo,\nConsulta del Dr. Roberts",
        ),
        "triaje": "respond",
        "llamadas": ["write_email", "done"],
        "criterios": (
            "• Acusa recibo del recordatorio de la revisión anual\n"
            "• Envía un correo con la llamada a write_email para acusar recibo del recordatorio de la revisión anual\n"
        ),
    },
]

# Listas paralelas, con los mismos nombres que usa el notebook del curso.
email_inputs = [e["email_input"] for e in EJEMPLOS]
email_names = [e["nombre"] for e in EJEMPLOS]
triage_outputs_list = [e["triaje"] for e in EJEMPLOS]
expected_tool_calls = [e["llamadas"] for e in EJEMPLOS]
response_criteria_list = [e["criterios"] for e in EJEMPLOS]

# Formato de ejemplos de LangSmith: cada ejemplo tiene entradas y una salida de referencia.
examples_triage = [
    {"inputs": {"email_input": e["email_input"]}, "outputs": {"classification": e["triaje"]}} for e in EJEMPLOS
]


# =============================================================================
# 10. UTILIDADES DE EVALUACIÓN (equivalentes a email_assistant.utils)
# =============================================================================
def extract_tool_calls(messages: List[Any]) -> List[str]:
    """Extrae los nombres (en minúsculas) de las llamadas a herramientas de una lista de mensajes.

    Args:
        messages: Mensajes del resultado del asistente (objetos o diccionarios).

    Returns:
        Los nombres de herramienta, en el orden en que se llamaron.
    """
    nombres: List[str] = []
    for mensaje in messages:
        if isinstance(mensaje, dict) and mensaje.get("tool_calls"):
            nombres.extend(llamada["name"].lower() for llamada in mensaje["tool_calls"])
        elif hasattr(mensaje, "tool_calls") and mensaje.tool_calls:
            nombres.extend(llamada["name"].lower() for llamada in mensaje.tool_calls)
    return nombres


def format_messages_string(messages: List[Any]) -> str:
    """Une los mensajes en una sola cadena legible (es lo que lee el juez)."""
    return "\n".join(mensaje.pretty_repr() for mensaje in messages)


# =============================================================================
# 11. FUNCIONES OBJETIVO Y EVALUADORES (Lecciones 2 y 3)
# =============================================================================
def target_email_assistant(inputs: dict) -> dict:
    """Función objetivo del triaje: ejecuta SOLO el nodo ``triage_router`` y devuelve su decisión.

    Se entrega al dataset: ``client.evaluate`` le pasa las ``inputs`` de cada ejemplo.

    Args:
        inputs: Entradas del ejemplo, con la clave ``email_input``.

    Returns:
        Diccionario con la clave ``classification_decision``.
    """
    respuesta = triage_router({"email_input": inputs["email_input"]})  # devuelve un Command
    return {"classification_decision": respuesta.update["classification_decision"]}


def classification_evaluator(outputs: dict, reference_outputs: dict) -> bool:
    """Evaluador heurístico: la decisión coincide con la de referencia (comparación de cadenas)."""
    return outputs["classification_decision"].lower() == reference_outputs["classification"].lower()


def llamadas_faltantes(esperadas: List[str], extraidas: List[str]) -> List[str]:
    """Devuelve las llamadas esperadas que no aparecen. No comprueba orden ni número de veces."""
    return [llamada for llamada in esperadas if llamada.lower() not in extraidas]


def evaluar_con_juez(criterios: str, mensajes: List[Any]) -> CriteriaGrade:
    """LLM como juez: califica la respuesta completa del asistente frente a los criterios.

    Args:
        criterios: Criterios de éxito del correo (viñetas).
        mensajes: Mensajes del resultado del asistente.

    Returns:
        Un ``CriteriaGrade`` con ``grade`` (bool) y ``justification``.
    """
    todos = format_messages_string(mensajes)
    return obtener_juez().invoke(
        [
            {"role": "system", "content": RESPONSE_CRITERIA_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"\n\n Criterios de la respuesta: {criterios} \n\n Respuesta del asistente: \n\n {todos} \n\n "
                "Evalúa si la respuesta del asistente cumple los criterios y justifica tu evaluación.",
            },
        ]
    )


def _ejecutar(correo: dict) -> dict:
    """Ejecuta el asistente completo sobre un correo."""
    return email_assistant.invoke({"email_input": correo})


# =============================================================================
# 12. DEMOS
# =============================================================================
def demo_dataset() -> None:
    """Lección 1: un caso del dataset y el formato que espera LangSmith (no necesita modelo)."""
    print("\n===== Lección 1 · El dataset =====")
    caso = 0
    print("Correo de entrada      :", email_inputs[caso]["subject"])
    print("Triaje esperado        :", triage_outputs_list[caso])
    print("Llamadas esperadas     :", expected_tool_calls[caso])
    print("Criterios de respuesta :", response_criteria_list[caso].strip())
    print("Ejemplo para LangSmith : entradas =", list(examples_triage[caso]["inputs"]),
          "| salida de referencia =", examples_triage[caso]["outputs"])
    print(f"Total de casos: {len(EJEMPLOS)}")


def demo_trayectoria() -> None:
    """Lección 2: evalúa la trayectoria (llamadas a herramientas) de los correos que requieren respuesta."""
    print("\n===== Lección 2 · Trayectoria: llamadas a herramientas =====")
    aprobados = 0
    casos = [i for i, triaje in enumerate(triage_outputs_list) if triaje == "respond"]
    for i in casos:
        resultado = _ejecutar(email_inputs[i])
        extraidas = extract_tool_calls(resultado["messages"])
        faltan = llamadas_faltantes(expected_tool_calls[i], extraidas)
        aprobados += not faltan
        print(f"{'OK  ' if not faltan else 'FALLA'} {email_names[i]:<32} llamadas={extraidas} faltan={faltan}")
    print(f"Aprobados: {aprobados}/{len(casos)}")


def demo_triaje() -> None:
    """Lección 2: decisión de triaje sobre todo el dataset, con el evaluador heurístico."""
    print("\n===== Lección 2 · Triaje: classification_evaluator =====")
    aciertos = 0
    for ejemplo in examples_triage:
        salida = target_email_assistant(ejemplo["inputs"])
        ok = classification_evaluator(salida, ejemplo["outputs"])
        aciertos += ok
        print(f"{'OK  ' if ok else 'FALLA'} esperado={ejemplo['outputs']['classification']:<8} "
              f"obtenido={salida['classification_decision']}")
    print(f"Precisión: {aciertos}/{len(examples_triage)} = {aciertos / len(examples_triage):.2f}")


def demo_juez() -> None:
    """Lección 3: el LLM juez califica la respuesta de extremo a extremo frente a los criterios."""
    print("\n===== Lección 3 · LLM como juez =====")
    casos = [i for i, triaje in enumerate(triage_outputs_list) if triaje == "respond"]
    aprobados = 0
    for i in casos:
        resultado = _ejecutar(email_inputs[i])
        veredicto = evaluar_con_juez(response_criteria_list[i], resultado["messages"])
        aprobados += veredicto.grade
        print(f"{'OK  ' if veredicto.grade else 'FALLA'} {email_names[i]:<32} {veredicto.justification[:110]}")
    print(f"Aprobados por el juez: {aprobados}/{len(casos)}")


def demo_langsmith() -> None:
    """Lección 2: dataset + función objetivo + evaluador con ``Client.evaluate`` (sube a LangSmith si hay clave).

    Sin ``LANGSMITH_API_KEY`` no se contacta con LangSmith: se explica y se termina.
    """
    import os

    print("\n===== Lección 2 · LangSmith: dataset y Client.evaluate =====")
    if not os.getenv("LANGSMITH_API_KEY"):
        print("Falta LANGSMITH_API_KEY en el .env: esta demo crea un dataset y un experimento en tu cuenta de LangSmith.")
        print("Las demos 'triaje' y 'trayectoria' hacen lo mismo en local, sin subir nada.")
        return

    from langsmith import Client

    client = Client()
    nombre_dataset = "Evaluación de triaje de correos (ES)"
    if not client.has_dataset(dataset_name=nombre_dataset):
        dataset = client.create_dataset(
            dataset_name=nombre_dataset, description="Correos y sus decisiones de triaje (ejemplo del curso, en español)."
        )
        client.create_examples(dataset_id=dataset.id, examples=examples_triage)
        print("Dataset creado:", nombre_dataset)

    resultados = client.evaluate(
        target_email_assistant,             # función que ejecuta el asistente con las entradas del ejemplo
        data=nombre_dataset,                # nombre del dataset
        evaluators=[classification_evaluator],
        experiment_prefix="Asistente de correo (workflow)",
        max_concurrency=2,                  # evaluaciones concurrentes
    )
    print("Experimento lanzado:", resultados.experiment_name)


# =============================================================================
# 13. PUNTO DE ENTRADA
# =============================================================================
DEMOS: Dict[str, Callable[[], None]] = {
    "dataset": demo_dataset,
    "trayectoria": demo_trayectoria,
    "triaje": demo_triaje,
    "juez": demo_juez,
    "langsmith": demo_langsmith,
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

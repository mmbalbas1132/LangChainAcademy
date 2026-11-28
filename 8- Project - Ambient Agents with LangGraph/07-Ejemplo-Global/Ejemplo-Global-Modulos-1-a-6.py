"""
EJEMPLO GLOBAL · MÓDULOS 1 A 6 · «La bandeja de entrada de Lance»
=================================================================

Un único programa autocontenido que junta TODO lo que enseña el curso «Project: Ambient Agents with
LangGraph» alrededor de una misma historia: un asistente de correo que vigila la bandeja de Lance,
decide qué importa, redacta respuestas, pide permiso antes de actuar, aprende de las correcciones y
se ejecuta como un servicio. Las demos comparten los mismos correos (el buzón simulado del Módulo 6),
así que se puede seguir un correo desde la primera herramienta hasta el cron.

IMPORTANTE · TODO ES SIMULADO MENOS EL MODELO. Gmail, el calendario y el envío de correos son simulados:
este archivo NO se conecta a Gmail, Google Calendar ni LangSmith. Las llamadas al modelo SÍ son reales
(cuestan dinero) salvo en las demos marcadas como gratuitas.

ÍNDICE DE CONSULTA (qué pieza explica qué módulo y en qué lección se ve)
------------------------------------------------------------------------
    § Módulo 1 · LangGraph 101                    (demo ``primitivas``)
        ``write_email`` + ``modelo_con_herramientas``   Lección 1 · modelo de chat y tool calling.
        ``construir_workflow``                          Lección 2 · workflow START → nodo → END.
        ``construir_agente_manual``                     Lección 2 · agente nodo a nodo con arista condicional.
        ``construir_grafo_interrupcion``                Lección 3 · ``interrupt`` y ``Command(resume=…)``.
    § Módulo 2 · Construyendo el agente           (demo ``asistente``)
        ``triage_router``                               Lección 2 · router con salida estructurada.
        ``llm_call`` / ``construir_agente``             Lección 3 · agente de respuesta con herramientas.
        ``overall_workflow``                            Lección 4 · agente como subgrafo del workflow.
    § Módulo 3 · Evaluación                       (demos ``evaluacion`` y ``juez``)
        ``DATASET`` / ``classification_evaluator``      Lecciones 1-2 · dataset y evaluador heurístico.
        ``llamadas_faltantes``                          Lección 2 · evaluación de la trayectoria.
        ``evaluar_con_juez``                            Lección 3 · LLM como juez (opcional).
    § Módulo 4 · Human in the loop                (demo ``hitl``)
        ``interrupt_handler`` / ``triage_interrupt_handler``   Lecciones 1-3 · interrupciones tipo Agent Inbox.
        ``responder``                                   Respuestas ``accept`` / ``edit`` / ``response`` / ``ignore``.
    § Módulo 5 · Memoria                          (demo ``memoria``)
        ``get_memory`` / ``update_memory``              Lecciones 1-2 · perfiles en el store.
        ``snapshot`` / ``mostrar_cambios``              Lección 4 · qué aprende el asistente de cada respuesta.
    § Módulo 6 · Despliegue                       (demos ``estructura``, ``buscador``, ``jornada``, ``ingesta``, ``cron``)
        ``LANGGRAPH_JSON_EJEMPLO``, ``email_assistant``  Lecciones 1-2 · ``langgraph.json`` y grafo sin checkpointer.
        ``buscar_correos``, ``mark_as_read_node``       Lección 3 · búsqueda tipo Gmail, filtros y marcar como leído.
        ``ingestar_correo`` / ``ingestar_buzon``        Lección 4 · un hilo de LangGraph por hilo de Gmail.
        ``graph`` / ``crear_cron``                      Lección 5 · grafo ``cron`` y tarea programada.

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY``. Opcional: ``LANGSMITH_*``.
* Paquetes: langchain, langchain-openai, langgraph, langgraph-sdk, python-dotenv, pydantic (ver ``requirements.txt``).
* ``ingesta`` necesita un servidor en marcha (``langgraph dev``, que requiere ``langgraph-cli[inmem]``).
  ``cron`` necesita un despliegue ALOJADO (LangSmith Deployment); no se ha probado contra uno real.
* ``estructura`` y ``buscador`` no llaman al modelo. El resto, sí. ``todo`` NO incluye ``juez``, ``ingesta`` ni ``cron``.

Cambiar de modelo
-----------------
El modelo se define en UNA línea (``MODELO``). El curso usa ``openai:gpt-4.1``. Alternativa DeepSeek
(requiere ``pip install langchain-deepseek`` y ``DEEPSEEK_API_KEY``)::

    init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)

Límites: el programa depende de ``tool_choice="required"`` y de ``with_structured_output``; con DeepSeek
pueden comportarse distinto y no se ha probado. El juez usa ``MODELO_JUEZ`` (``openai:gpt-4o`` en el curso).

Uso
---
    python Ejemplo-Global-Modulos-1-a-6.py                      # = todo (sin juez, ingesta ni cron)
    python Ejemplo-Global-Modulos-1-a-6.py estructura buscador  # demos gratuitas
    python Ejemplo-Global-Modulos-1-a-6.py primitivas asistente evaluacion hitl memoria jornada
    python Ejemplo-Global-Modulos-1-a-6.py juez                 # evaluación con LLM como juez (extra)
    python Ejemplo-Global-Modulos-1-a-6.py ingesta --url http://127.0.0.1:2024    # con `langgraph dev` en marcha
    python Ejemplo-Global-Modulos-1-a-6.py cron --url https://TU-DESPLIEGUE.us.langgraph.app --email tu@correo
"""

import argparse
import asyncio
import hashlib
import json
import sys
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta
from functools import lru_cache
from typing import Any, Callable, Dict, List, Literal, Optional, Tuple

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.store.base import BaseStore
from langgraph.store.memory import InMemoryStore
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
    """Extrae los cuatro campos de un correo, aceptando dos formatos de entrada.

    * Formato de los módulos 2-5: ``author``, ``to``, ``subject``, ``email_thread``.
    * Formato Gmail (el que envía la ingesta): ``from``, ``to``, ``subject``, ``body`` (y ``id``).

    En el repositorio son dos funciones distintas (``parse_email`` y ``parse_gmail``, esta última devuelve
    también el id); aquí una sola acepta ambos formatos para no duplicar los nodos del grafo.

    Args:
        email_input: Diccionario con el correo.

    Returns:
        Tupla ``(author, to, subject, email_thread)``.
    """
    autor = email_input.get("author") or email_input.get("from", "")
    hilo = email_input.get("email_thread") or email_input.get("body", "")
    return autor, email_input["to"], email_input["subject"], hilo


def obtener_id_correo(email_input: Dict[str, str]) -> Optional[str]:
    """Id del mensaje de Gmail (clave ``id``), o ``None`` si el correo no viene de Gmail."""
    return email_input.get("id")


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
# 3. PROMPTS DE ACTUALIZACIÓN DE MEMORIA (Módulo 5; traducidos del repositorio)
# =============================================================================
# Las etiquetas XML (<memory_profile>, <user_messages>, <updated_profile>) se mantienen como en el original:
# son delimitadores del prompt, no texto para el usuario.
MEMORY_UPDATE_INSTRUCTIONS = """
# Rol y objetivo
Eres el gestor de perfiles de memoria de un asistente de correo. Actualizas de forma selectiva las preferencias del usuario a partir de los mensajes de feedback de las interacciones «human in the loop» con el asistente.

# Instrucciones
- NUNCA sobrescribas el perfil de memoria entero
- Haz SOLO adiciones puntuales de información nueva
- Actualiza SOLO los datos concretos que el feedback contradiga directamente
- CONSERVA toda la demás información del perfil
- Da al perfil el mismo estilo de formato que el original
- Genera el perfil como una cadena de texto

# Pasos de razonamiento
1. Analiza la estructura y el contenido del perfil de memoria actual
2. Revisa los mensajes de feedback de las interacciones «human in the loop»
3. Extrae de ellos las preferencias relevantes del usuario (ediciones de correos o invitaciones, feedback explícito sobre el asistente, decisiones de ignorar ciertos correos)
4. Compara la información nueva con el perfil existente
5. Identifica solo los datos concretos que haya que añadir o actualizar
6. Conserva toda la demás información existente
7. Devuelve el perfil completo actualizado

# Ejemplo
<memory_profile>
RESPONDER:
- esposa
- preguntas concretas
- avisos de administración de sistemas
NOTIFICAR:
- invitaciones a reuniones
IGNORAR:
- correos de marketing
- anuncios para toda la empresa
- mensajes dirigidos a otros equipos
</memory_profile>

<user_messages>
"El asistente no debería haber respondido a ese aviso de administración de sistemas."
</user_messages>

<updated_profile>
RESPONDER:
- esposa
- preguntas concretas
NOTIFICAR:
- invitaciones a reuniones
- avisos de administración de sistemas
IGNORAR:
- correos de marketing
- anuncios para toda la empresa
- mensajes dirigidos a otros equipos
</updated_profile>

# Procesa el perfil actual de {namespace}
<memory_profile>
{current_profile}
</memory_profile>

Piensa paso a paso qué feedback concreto se da y qué información concreta hay que añadir o actualizar en el perfil, conservando todo lo demás.

Piensa con cuidado y actualiza el perfil de memoria a partir de estos mensajes del usuario:"""

MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT = """
Recuerda:
- NUNCA sobrescribas el perfil de memoria entero
- Haz SOLO adiciones puntuales de información nueva
- Actualiza SOLO los datos concretos que el feedback contradiga directamente
- CONSERVA toda la demás información del perfil
- Da al perfil el mismo estilo de formato que el original
- Genera el perfil como una cadena de texto
"""


# =============================================================================
# 4. PROMPTS DEL AGENTE CON «HUMAN IN THE LOOP» Y MEMORIA (traducidos del repositorio)
# =============================================================================
HITL_MEMORY_TOOLS_PROMPT = """
1. write_email(to, subject, content) - Envía correos a los destinatarios indicados
2. schedule_meeting(attendees, subject, duration_minutes, preferred_day, start_time) - Agenda reuniones en el calendario; preferred_day es un objeto datetime
3. check_calendar_availability(day) - Consulta los huecos libres de un día
4. Question(content) - Hace al usuario cualquier pregunta de seguimiento
5. Done - El correo ya se ha enviado
"""

AGENT_SYSTEM_PROMPT_HITL_MEMORY = """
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
# 5. HERRAMIENTAS SIMULADAS (las del Módulo 4, con Question)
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
# 6. ESTADO Y ESQUEMA DEL ROUTER (igual que en el Módulo 2)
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
# 7. PETICIÓN DE INTERRUPCIÓN Y FORMATO PARA AGENT INBOX (Módulo 4, Lección 1)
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
# 8. MEMORIA: STORE, PERFILES Y ACTUALIZACIÓN (Módulo 5, Lecciones 1 y 2)
# =============================================================================
# Espacios de nombres (tuplas) de los tres perfiles. Todos usan la misma clave dentro de su espacio.
NS_TRIAGE = ("email_assistant", "triage_preferences")
NS_RESPUESTA = ("email_assistant", "response_preferences")
NS_CALENDARIO = ("email_assistant", "cal_preferences")
CLAVE_PERFIL = "user_preferences"

# El store guarda DICCIONARIOS (el valor de ``put`` debe ser un ``dict``): cada perfil de texto se guarda
# dentro de un diccionario con esta clave. (El código del curso pasa la cadena directamente; con la
# versión actual de LangGraph ``put`` falla con una cadena.)
CAMPO_TEXTO = "preferencias"


class UserPreferences(BaseModel):
    """Preferencias del usuario actualizadas a partir de su feedback."""

    chain_of_thought: str = Field(description="Razonamiento sobre qué preferencias del usuario hay que añadir o actualizar, si procede")
    user_preferences: str = Field(description="Preferencias del usuario actualizadas")


def leer_perfil(store: BaseStore, namespace: Tuple[str, ...]) -> Optional[str]:
    """Lee un perfil del store SIN inicializarlo.

    Args:
        store: Instancia de ``BaseStore`` de LangGraph.
        namespace: Espacio de nombres del perfil, p. ej. ``("email_assistant", "triage_preferences")``.

    Returns:
        El texto del perfil, o ``None`` si todavía no existe.
    """
    elemento = store.get(namespace, CLAVE_PERFIL)
    return elemento.value[CAMPO_TEXTO] if elemento else None


def get_memory(store: BaseStore, namespace: Tuple[str, ...], default_content: str) -> str:
    """Devuelve el perfil del store o, si no existe, lo inicializa con el contenido por defecto.

    Args:
        store: Instancia de ``BaseStore`` de LangGraph donde buscar la memoria.
        namespace: Espacio de nombres del perfil, p. ej. ``("email_assistant", "triage_preferences")``.
        default_content: Texto con el que inicializar el perfil si aún no existe.

    Returns:
        El texto del perfil (el guardado o el valor por defecto).
    """
    perfil = leer_perfil(store, namespace)
    if perfil is not None:
        return perfil
    store.put(namespace, CLAVE_PERFIL, {CAMPO_TEXTO: default_content})
    return default_content


def update_memory(store: BaseStore, namespace: Tuple[str, ...], messages: List[Any]) -> str:
    """Actualiza un perfil con un LLM a partir de mensajes que contienen feedback del usuario.

    El modelo recibe el perfil actual y los mensajes, y devuelve (``with_structured_output``) el perfil
    nuevo junto con su razonamiento. Solo se guarda el perfil; el razonamiento se imprime para que el
    cambio sea transparente.

    Args:
        store: Instancia de ``BaseStore`` de LangGraph donde guardar la memoria.
        namespace: Espacio de nombres del perfil a actualizar.
        messages: Mensajes (diccionarios o mensajes de LangChain) que describen el feedback.

    Returns:
        El razonamiento del modelo sobre los cambios hechos.
    """
    perfil_actual = leer_perfil(store, namespace) or ""
    llm = obtener_modelo().with_structured_output(UserPreferences)
    resultado = llm.invoke(
        [{"role": "system", "content": MEMORY_UPDATE_INSTRUCTIONS.format(current_profile=perfil_actual, namespace=namespace)}]
        + messages
    )
    store.put(namespace, CLAVE_PERFIL, {CAMPO_TEXTO: resultado.user_preferences})
    print(f"   🧠 Memoria actualizada [{namespace[1]}] → {resultado.chain_of_thought[:150]}")
    return resultado.chain_of_thought


# Mensajes que se pasan a ``update_memory`` en cada caso: (espacio de nombres, texto).
# Editar: se comparan la llamada inicial y la editada. Los textos terminan con el refuerzo de instrucciones.
_MEM_EDICION = {
    "write_email": (
        NS_RESPUESTA,
        "El usuario ha editado el correo de respuesta. Este es el correo inicial generado por el asistente: {inicial}. "
        "Este es el correo editado: {editado}. Sigue todas las instrucciones anteriores y recuerda: {refuerzo}.",
    ),
    "schedule_meeting": (
        NS_CALENDARIO,
        "El usuario ha editado la invitación de calendario. Esta es la invitación inicial generada por el asistente: {inicial}. "
        "Esta es la invitación editada: {editado}. Sigue todas las instrucciones anteriores y recuerda: {refuerzo}.",
    ),
}
# Ignorar: siempre afecta al triaje (el usuario no quería ni siquiera tratar ese correo).
_MEM_IGNORAR = {
    "write_email": "El usuario ha ignorado el borrador de correo. Eso significa que no quería responder a este correo. "
                   "Actualiza las preferencias de triaje para que los correos de este tipo no se clasifiquen como «respond».",
    "schedule_meeting": "El usuario ha ignorado el borrador de reunión. Eso significa que no quería agendar una reunión para este correo. "
                        "Actualiza las preferencias de triaje para que los correos de este tipo no se clasifiquen como «respond».",
    "Question": "El usuario ha ignorado la pregunta. Eso significa que no quería contestarla ni ocuparse de este correo. "
                "Actualiza las preferencias de triaje para que los correos de este tipo no se clasifiquen como «respond».",
}
# Feedback en lenguaje natural: solo write_email y schedule_meeting actualizan memoria (Question no).
_MEM_FEEDBACK = {
    "write_email": (
        NS_RESPUESTA,
        "El usuario ha dado feedback, que podemos usar para actualizar las preferencias de respuesta.",
    ),
    "schedule_meeting": (
        NS_CALENDARIO,
        "El usuario ha dado feedback, que podemos usar para actualizar las preferencias de calendario.",
    ),
}


# =============================================================================
# 9. ROUTER DE TRIAJE E INTERRUPCIÓN TRAS EL AVISO, CON MEMORIA (Módulo 5, Lección 3)
# =============================================================================
def triage_router(state: State, store: BaseStore) -> Command[Literal["triage_interrupt_handler", "response_agent", "__end__"]]:
    """Analiza el correo y decide si responder, avisar al usuario o ignorar.

    Idéntico al del Módulo 4 salvo una cosa: las instrucciones de triaje se leen del store (memoria)
    en lugar de usar siempre el valor por defecto. La plataforma inyecta ``store`` si el grafo se
    compila con uno.
    """
    author, to, subject, email_thread = parse_email(state["email_input"])
    user_prompt = TRIAGE_USER_PROMPT.format(author=author, to=to, subject=subject, email_thread=email_thread)
    email_markdown = format_email_markdown(subject, author, to, email_thread)

    # ¡Nuevo! Perfil de triaje desde la memoria (se inicializa con el valor por defecto la primera vez).
    instrucciones_triaje = get_memory(store, NS_TRIAGE, DEFAULT_TRIAGE_INSTRUCTIONS)
    system_prompt = TRIAGE_SYSTEM_PROMPT.format(background=DEFAULT_BACKGROUND, triage_instructions=instrucciones_triaje)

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
        goto = "triage_interrupt_handler"
        update = {"classification_decision": clasificacion}
    else:
        raise ValueError(f"Clasificación no válida: {clasificacion}")
    return Command(goto=goto, update=update)


def triage_interrupt_handler(state: State, store: BaseStore) -> Command[Literal["response_agent", "__end__"]]:
    """Muestra el aviso en Agent Inbox y APRENDE de la decisión del usuario.

    * ``response``: el usuario quiere responder después de todo → se actualiza el perfil de triaje y se responde.
    * ``ignore``: el usuario descarta el aviso → se actualiza el perfil de triaje y se termina.
    """
    author, to, subject, email_thread = parse_email(state["email_input"])
    email_markdown = format_email_markdown(subject, author, to, email_thread)
    mensajes = [{"role": "user", "content": f"Correo sobre el que avisar al usuario: {email_markdown}"}]

    peticion = crear_peticion(
        action=f"Asistente de correo: {state['classification_decision']}",
        args={}, description=email_markdown, ignore=True, respond=True, edit=False, accept=False,
    )
    respuesta = interrupt([peticion])[0]

    if respuesta["type"] == "response":
        mensajes.append({
            "role": "user",
            "content": f"El usuario quiere responder al correo. Usa este feedback para responder: {respuesta['args']}",
        })
        # ¡Nuevo! Aprendemos que este tipo de correo merecía respuesta.
        update_memory(store, NS_TRIAGE, [{
            "role": "user",
            "content": "El usuario ha decidido responder al correo, así que actualiza las preferencias de triaje para reflejarlo.",
        }] + mensajes)
        goto = "response_agent"
    elif respuesta["type"] == "ignore":
        mensajes.append({
            "role": "user",
            "content": "El usuario ha decidido ignorar el correo aunque se clasificó como «notify». Actualiza las preferencias de triaje para reflejarlo.",
        })
        # ¡Nuevo! Aprendemos que este tipo de correo se puede ignorar.
        update_memory(store, NS_TRIAGE, mensajes)
        goto = END
    else:
        raise ValueError(f"Respuesta no válida: {respuesta}")
    return Command(goto=goto, update={"messages": mensajes})


# =============================================================================
# 10. AGENTE CON INTERRUPCIONES Y MEMORIA (Módulo 5, Lección 3)
# =============================================================================
def llm_call(state: State, store: BaseStore) -> Dict[str, List[Any]]:
    """Nodo LLM: las preferencias de calendario y de respuesta salen de la memoria, no de valores fijos."""
    cal_preferences = get_memory(store, NS_CALENDARIO, DEFAULT_CAL_PREFERENCES)
    response_preferences = get_memory(store, NS_RESPUESTA, DEFAULT_RESPONSE_PREFERENCES)

    llm_with_tools = obtener_modelo().bind_tools(TOOLS, tool_choice="required")
    prompt_sistema = AGENT_SYSTEM_PROMPT_HITL_MEMORY.format(
        tools_prompt=HITL_MEMORY_TOOLS_PROMPT,
        today=datetime.now().strftime("%Y-%m-%d"),
        background=DEFAULT_BACKGROUND,
        response_preferences=response_preferences,
        cal_preferences=cal_preferences,
    )
    return {"messages": [llm_with_tools.invoke([{"role": "system", "content": prompt_sistema}] + state["messages"])]}


# Qué acciones permite Agent Inbox para cada herramienta sensible: (ignore, respond, edit, accept)
_PERMISOS = {
    "write_email": (True, True, True, True),
    "schedule_meeting": (True, True, True, True),
    "Question": (True, True, False, False),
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


def interrupt_handler(state: State, store: BaseStore) -> Command[Literal["llm_call", "__end__"]]:
    """Revisión humana de cada llamada sensible, con memoria.

    Igual que en el Módulo 4, pero cada vez que hay FEEDBACK (editar, ignorar o responder) se llama a
    ``update_memory`` con el perfil adecuado. Aceptar NO actualiza la memoria.

    ======== ============================================== ===========================
    Respuesta  Qué hace con la llamada                       Perfil que se actualiza
    ======== ============================================== ===========================
    accept    ejecuta con los argumentos originales           (ninguno)
    edit      edita la llamada y ejecuta con la edición       respuesta o calendario
    ignore    no ejecuta y termina                            triaje
    response  no ejecuta; el agente regenera la llamada       respuesta o calendario
    ======== ============================================== ===========================
    """
    resultado: List[Any] = []
    goto = "llm_call"

    for llamada in state["messages"][-1].tool_calls:
        nombre = llamada["name"]

        if nombre not in HITL_TOOLS:
            observacion = TOOLS_BY_NAME[nombre].invoke(llamada["args"])
            resultado.append({"role": "tool", "content": observacion, "tool_call_id": llamada["id"]})
            continue

        autor, para, asunto, hilo = parse_email(state["email_input"])
        descripcion = format_email_markdown(asunto, autor, para, hilo) + format_for_display(llamada)
        ignore, respond, edit, accept = _PERMISOS[nombre]
        peticion = crear_peticion(nombre, llamada["args"], descripcion, ignore, respond, edit, accept)

        respuesta = interrupt([peticion])[0]

        if respuesta["type"] == "accept":
            observacion = TOOLS_BY_NAME[nombre].invoke(llamada["args"])
            resultado.append({"role": "tool", "content": observacion, "tool_call_id": llamada["id"]})

        elif respuesta["type"] == "edit":
            argumentos_inicial = llamada["args"]
            argumentos_editados = respuesta["args"]["args"]
            mensaje_ia = state["messages"][-1]
            id_llamada = llamada["id"]
            llamadas_nuevas = [tc for tc in mensaje_ia.tool_calls if tc["id"] != id_llamada] + [
                {"type": "tool_call", "name": nombre, "args": argumentos_editados, "id": id_llamada}
            ]
            # add_messages sobrescribe por id: la copia reemplaza al mensaje original del modelo.
            resultado.append(mensaje_ia.model_copy(update={"tool_calls": llamadas_nuevas}))
            if nombre not in _MEM_EDICION:
                raise ValueError(f"No se puede editar la herramienta: {nombre}")
            observacion = TOOLS_BY_NAME[nombre].invoke(argumentos_editados)
            resultado.append({"role": "tool", "content": observacion, "tool_call_id": id_llamada})
            # ¡Nuevo! La edición enseña una preferencia: se compara lo propuesto con lo editado.
            namespace, plantilla = _MEM_EDICION[nombre]
            update_memory(store, namespace, [{
                "role": "user",
                "content": plantilla.format(
                    inicial=argumentos_inicial, editado=argumentos_editados, refuerzo=MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT
                ),
            }])

        elif respuesta["type"] == "ignore":
            resultado.append({"role": "tool", "content": _TEXTO_IGNORAR[nombre], "tool_call_id": llamada["id"]})
            goto = END
            # ¡Nuevo! Ignorar enseña que este tipo de correo no merecía respuesta (perfil de triaje).
            update_memory(store, NS_TRIAGE, state["messages"] + resultado + [{
                "role": "user",
                "content": f"{_MEM_IGNORAR[nombre]} Sigue todas las instrucciones anteriores y recuerda: {MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT}.",
            }])

        elif respuesta["type"] == "response":
            resultado.append({
                "role": "tool", "content": _TEXTO_FEEDBACK[nombre].format(feedback=respuesta["args"]),
                "tool_call_id": llamada["id"],
            })
            # ¡Nuevo! El feedback actualiza el perfil de respuesta o el de calendario (Question no aprende).
            if nombre in _MEM_FEEDBACK:
                namespace, texto = _MEM_FEEDBACK[nombre]
                update_memory(store, namespace, state["messages"] + resultado + [{
                    "role": "user",
                    "content": f"{texto} Sigue todas las instrucciones anteriores y recuerda: {MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT}.",
                }])

        else:
            raise ValueError(f"Respuesta no válida: {respuesta}")

    return Command(goto=goto, update={"messages": resultado})


# =============================================================================
# 11. GMAIL SIMULADO (Lección 3): un buzón en memoria con el comportamiento de la búsqueda de Gmail
# =============================================================================
# El repositorio usa la API real de Gmail (``googleapiclient``) con credenciales OAuth. Aquí NO hay nada de
# eso: este buzón imita la búsqueda y los filtros de ``run_ingest.py`` para poder estudiarlos sin cuenta de Google.
MI_CORREO = "lance@empresa.com"
URL_LOCAL = "http://127.0.0.1:2024"            # `langgraph dev` escucha aquí por defecto
GRAPH_NAME = "email_assistant_hitl_memory_gmail"   # nombre del grafo en langgraph.json (el del repositorio)


@dataclass
class MensajeGmail:
    """Un mensaje del buzón simulado.

    Attributes:
        id: Identificador del mensaje.
        thread_id: Identificador del hilo de Gmail al que pertenece.
        remitente: Cabecera ``From``.
        destinatario: Cabecera ``To``.
        asunto: Cabecera ``Subject``.
        cuerpo: Contenido del mensaje.
        minutos: Antigüedad del mensaje en minutos.
        no_leido: ``True`` si está sin leer.
    """

    id: str
    thread_id: str
    remitente: str
    destinatario: str
    asunto: str
    cuerpo: str
    minutos: int
    no_leido: bool = True


def crear_buzon() -> List[MensajeGmail]:
    """Crea un buzón de ejemplo que ejercita cada filtro de la ingesta."""
    yo = f"Lance Martín <{MI_CORREO}>"
    return [
        MensajeGmail("m1", "t1", "Gestor del cliente <gestor@cliente.com>", yo, "Temporada de impuestos: programemos una llamada",
                     "Lance:\n\nOtra vez es temporada de impuestos y quería programar una llamada para hablar de tus estrategias "
                     "de planificación fiscal de este año.\n\n¿Estás disponible la semana que viene? Me vendría mejor el martes "
                     "o el jueves por la tarde, unos 45 minutos.\n\nUn saludo,\nGestor", minutos=20),
        MensajeGmail("m2", "t2", "Administración de sistemas <sysadmin@empresa.com>", yo, "Mantenimiento programado - caída de la base de datos",
                     "Hola, equipo:\n\nEsta noche, de 2:00 a 4:00, haremos el mantenimiento programado de la base de datos "
                     "de producción. Los servicios de base de datos estarán fuera de servicio.\n\nGracias,\nEquipo de sistemas", minutos=35),
        MensajeGmail("m3", "t3", "Ofertas <marketing@promos.example>", yo, "¡Boletín de promociones de otoño!",
                     "Descuentos de hasta el 50 % solo esta semana. Pulsa aquí para ver todas las ofertas.", minutos=50),
        # Hilo de dos mensajes: el último lo ha escrito el propio usuario → el filtro de remitente y el de posición lo descartan.
        MensajeGmail("m4a", "t4", "Pareja <pareja@casa.example>", yo, "¿Cena?",
                     "Oye, ¿prefieres comida italiana o india esta noche?", minutos=90),
        MensajeGmail("m4b", "t4", yo, "Pareja <pareja@casa.example>", "Re: ¿Cena?",
                     "Italiana, que hace frío.", minutos=80, no_leido=False),
        # Mensaje ya leído (solo aparece con --include-read).
        MensajeGmail("m6", "t6", "Compañera <ana@empresa.com>", yo, "Informe de la semana pasada",
                     "Adjunto el informe. Sin prisa.", minutos=100, no_leido=False),
        # Mensaje antiguo (fuera de la ventana --minutes-since por defecto).
        MensajeGmail("m5", "t5", "Revista <info@revista.example>", yo, "Tu suscripción se renovará",
                     "Tu suscripción anual se renovará el mes que viene.", minutos=3000),
    ]


BUZON: List[MensajeGmail] = crear_buzon()


def construir_consulta(email: str, minutes_since: int, include_read: bool) -> str:
    """Traduce los parámetros de la ingesta a una consulta de búsqueda de Gmail (como ``run_ingest.py``).

    Args:
        email: Dirección cuyos mensajes se buscan (remitente o destinatario).
        minutes_since: Solo mensajes más recientes que estos minutos (0 = sin límite).
        include_read: Si es ``False`` se añade ``is:unread``.

    Returns:
        La consulta, p. ej. ``to:yo@x.com OR from:yo@x.com after:1745432245 is:unread``.
    """
    consulta = f"to:{email} OR from:{email}"
    if minutes_since > 0:
        despues = int((datetime.now() - timedelta(minutes=minutes_since)).timestamp())
        consulta += f" after:{despues}"
    if not include_read:
        consulta += " is:unread"
    return consulta


def buscar_correos(
    email: str = MI_CORREO,
    minutes_since: int = 120,
    include_read: bool = False,
    skip_filters: bool = False,
    buzon: Optional[List[MensajeGmail]] = None,
) -> Tuple[str, List[MensajeGmail]]:
    """Simula la búsqueda y el filtrado de ``fetch_and_process_emails`` del repositorio.

    1. Búsqueda: mensajes donde ``email`` es remitente o destinatario, dentro de la ventana de tiempo y,
       salvo ``include_read``, sin leer.
    2. Para cada resultado se obtiene el hilo completo y se identifica el mensaje más reciente.
    3. Filtros por defecto (``should_process = skip_filters or (not is_from_user and is_latest_in_thread)``):
       se descartan los mensajes enviados por el propio usuario y los que no son el último del hilo.
       Con ``skip_filters`` no se aplican y se procesa SIEMPRE el último mensaje del hilo.

    Args:
        email: Dirección del usuario.
        minutes_since: Ventana de tiempo en minutos.
        include_read: Incluir mensajes ya leídos.
        skip_filters: Saltarse los filtros de remitente y de posición en el hilo.
        buzon: Buzón donde buscar (por defecto, el global ``BUZON``).

    Returns:
        Tupla ``(consulta, mensajes_a_procesar)``.
    """
    buzon = BUZON if buzon is None else buzon
    consulta = construir_consulta(email, minutes_since, include_read)
    encontrados = [
        m for m in buzon
        if (email in m.remitente or email in m.destinatario)
        and (minutes_since <= 0 or m.minutos <= minutes_since)
        and (include_read or m.no_leido)
    ]
    a_procesar: List[MensajeGmail] = []
    for m in encontrados:
        hilo = sorted((x for x in buzon if x.thread_id == m.thread_id), key=lambda x: x.minutos)
        ultimo = hilo[0]                                   # el de menor antigüedad = el más reciente
        es_del_usuario = email in m.remitente
        es_el_ultimo = m.id == ultimo.id
        if skip_filters or (not es_del_usuario and es_el_ultimo):
            a_procesar.append(ultimo if skip_filters else m)
    return consulta, a_procesar


def extraer_datos(m: MensajeGmail) -> Dict[str, str]:
    """Convierte un mensaje en el diccionario que usa la ingesta (como ``extract_email_data``)."""
    return {
        "from_email": m.remitente, "to_email": m.destinatario, "subject": m.asunto, "page_content": m.cuerpo,
        "id": m.id, "thread_id": m.thread_id, "send_time": f"hace {m.minutos} min",
    }


def marcar_como_leido(id_correo: str) -> bool:
    """Marca como leído un mensaje del buzón simulado (en Gmail real: quitar la etiqueta ``UNREAD``).

    Returns:
        ``True`` si el mensaje existía.
    """
    for m in BUZON:
        if m.id == id_correo:
            m.no_leido = False
            return True
    return False


def mark_as_read_node(state: State) -> None:
    """Último nodo del agente: marca el correo como leído cuando la tarea ha terminado (``Done``).

    Nota (se deduce del código del curso): solo se llega aquí por ``Done``. Si el usuario ignora un borrador
    (``END`` desde el gestor de interrupciones) o el router ignora el correo, NO se marca como leído.
    """
    id_correo = obtener_id_correo(state["email_input"])
    if id_correo:
        print(f"   📬 Marcando como leído: {id_correo}")
        marcar_como_leido(id_correo)


def should_continue(state: State) -> Literal["interrupt_handler", "mark_as_read_node"]:
    """Arista condicional: con ``Done`` (o sin llamadas) se marca como leído; si no, pasa por el gestor de interrupciones."""
    ultimo = state["messages"][-1]
    if not ultimo.tool_calls or any(llamada["name"] == "Done" for llamada in ultimo.tool_calls):
        return "mark_as_read_node"
    return "interrupt_handler"


def construir_agente():
    """Compila el agente: llm_call -> interrupt_handler -> (llm_call | END) y Done -> mark_as_read_node -> END."""
    constructor = StateGraph(State)
    constructor.add_node("llm_call", llm_call)
    constructor.add_node("interrupt_handler", interrupt_handler)
    constructor.add_node("mark_as_read_node", mark_as_read_node)
    constructor.add_edge(START, "llm_call")
    constructor.add_conditional_edges(
        "llm_call", should_continue,
        {"interrupt_handler": "interrupt_handler", "mark_as_read_node": "mark_as_read_node"},
    )
    constructor.add_edge("mark_as_read_node", END)
    return constructor.compile()


# =============================================================================
# 12. COMPOSICIÓN (Lección 2: SIN checkpointer ni store para desplegar; CON ellos para probar en un script)
# =============================================================================
overall_workflow = (
    StateGraph(State, input_schema=StateInput)
    .add_node(triage_router)
    .add_node(triage_interrupt_handler)
    .add_node("response_agent", construir_agente())
    .add_edge(START, "triage_router")
)

# Grafo de nivel de módulo para ``langgraph dev``: SIN checkpointer ni store (los suministra la plataforma).
email_assistant = overall_workflow.compile()


def nuevo_entorno() -> Tuple[Any, BaseStore]:
    """Grafo con un checkpointer (memoria de HILO) y un store (memoria ENTRE hilos) nuevos."""
    store = InMemoryStore()
    grafo = overall_workflow.compile(checkpointer=InMemorySaver(), store=store)
    return grafo, store


def nuevo_hilo() -> dict:
    """Configuración de un hilo nuevo: cada hilo es una conversación distinta con su propio historial."""
    return {"configurable": {"thread_id": str(uuid.uuid4())}}


# =============================================================================
# 13. UTILIDADES DE LAS DEMOS (stream hasta la interrupción y reanudar)
# =============================================================================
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


# =============================================================================
# 14. INGESTA: ENVIAR CORREOS AL SERVIDOR LANGGRAPH (Lección 4; adaptado de ``run_ingest.py``)
# =============================================================================
def id_hilo_langgraph(gmail_thread_id: str) -> str:
    """UUID estable para un hilo de Gmail: el mismo hilo de Gmail siempre cae en el mismo hilo de LangGraph."""
    return str(uuid.UUID(hex=hashlib.md5(gmail_thread_id.encode("UTF-8")).hexdigest()))


def entrada_del_grafo(datos: Dict[str, str]) -> Dict[str, Dict[str, str]]:
    """Entrada del grafo (``StateInput``) a partir de los datos de un mensaje, con el formato Gmail."""
    return {"email_input": {
        "from": datos["from_email"], "to": datos["to_email"], "subject": datos["subject"],
        "body": datos["page_content"], "id": datos["id"],
    }}


async def ingestar_correo(datos: Dict[str, str], graph_name: str, url: str = URL_LOCAL) -> Tuple[str, Any]:
    """Envía un correo a un servidor LangGraph (local con ``langgraph dev`` o alojado).

    Pasos (los del ``ingest_email_to_langgraph`` del repositorio):

    1. Calcula un ``thread_id`` estable a partir del hilo de Gmail.
    2. Obtiene ese hilo del servidor o lo crea.
    3. Si ya existía, borra sus ejecuciones anteriores para no acumular estado.
    4. Guarda el id del correo en los metadatos del hilo.
    5. Crea una ejecución con el correo como entrada y ``multitask_strategy="rollback"``.

    Args:
        datos: Diccionario de ``extraer_datos``.
        graph_name: Nombre del grafo en ``langgraph.json``.
        url: URL del servidor.

    Returns:
        Tupla ``(thread_id, ejecución)``.
    """
    from langgraph_sdk import get_client  # importación local: el resto del archivo funciona sin el SDK

    cliente = get_client(url=url)
    thread_id = id_hilo_langgraph(datos["thread_id"])
    print(f"   Hilo de Gmail {datos['thread_id']} → hilo de LangGraph {thread_id}")

    existia = False
    try:
        await cliente.threads.get(thread_id)
        existia = True
        print(f"   Hilo existente: {thread_id}")
    except Exception:
        print(f"   Creando hilo nuevo: {thread_id}")
        await cliente.threads.create(thread_id=thread_id)

    if existia:
        try:
            for ejecucion in await cliente.runs.list(thread_id):
                print(f"   Borrando ejecución anterior {ejecucion['run_id']}")
                try:
                    await cliente.runs.delete(thread_id, ejecucion["run_id"])
                except Exception as error:
                    print(f"   No se pudo borrar {ejecucion['run_id']}: {error}")
        except Exception as error:
            print(f"   Error al listar/borrar ejecuciones: {error}")

    await cliente.threads.update(thread_id, metadata={"email_id": datos["id"]})
    ejecucion = await cliente.runs.create(
        thread_id, graph_name, input=entrada_del_grafo(datos), multitask_strategy="rollback",
    )
    print(f"   Ejecución creada en el hilo {thread_id} (grafo {graph_name})")
    return thread_id, ejecucion


async def ingestar_buzon(
    email: str = MI_CORREO, minutes_since: int = 120, graph_name: str = GRAPH_NAME, url: str = URL_LOCAL,
    include_read: bool = False, skip_filters: bool = False, early: bool = False,
) -> int:
    """Busca en el buzón simulado y envía cada correo a LangGraph (equivalente a ``fetch_and_process_emails``).

    Returns:
        0 si todo fue bien, 1 si hubo un error (por ejemplo, no hay servidor en esa URL).
    """
    consulta, correos = buscar_correos(email, minutes_since, include_read, skip_filters)
    print(f"   Consulta de Gmail (simulada): {consulta}")
    if not correos:
        print("   No hay correos que cumplan los criterios")
        return 0
    print(f"   {len(correos)} correo(s) a procesar")
    try:
        for i, m in enumerate(correos):
            if early and i > 0:
                print(f"   Parada anticipada tras {i} correo(s)")
                break
            print(f"\n   Correo {i + 1}/{len(correos)}: «{m.asunto}» de {m.remitente}")
            await ingestar_correo(extraer_datos(m), graph_name, url)
        return 0
    except Exception as error:
        print(f"   ❌ Error al procesar los correos: {type(error).__name__}: {error}")
        return 1


# =============================================================================
# 15. CRON: REPETIR LA INGESTA CADA N MINUTOS (Lección 5; adaptado de ``cron.py`` y ``setup_cron.py``)
# =============================================================================
@dataclass(kw_only=True)
class JobKickoff:
    """Estado de entrada del grafo ``cron`` (son los parámetros de la ingesta)."""

    email: str
    minutes_since: int = 60
    graph_name: str = GRAPH_NAME
    url: str = URL_LOCAL
    include_read: bool = False
    skip_filters: bool = False
    early: bool = False
    # Campos de salida: el nodo devuelve ``status`` y ``exit_code``, así que deben existir en el estado
    # (en el ``cron.py`` del repositorio no están declarados).
    status: str = ""
    exit_code: int = 0


async def lanzar_ingesta(state: JobKickoff) -> Dict[str, Any]:
    """Nodo único del grafo ``cron``: ejecuta la ingesta con los parámetros recibidos."""
    print(f"Ingesta programada: correos de los últimos {state.minutes_since} min de {state.email} → {state.url}")
    codigo = await ingestar_buzon(
        state.email, state.minutes_since, state.graph_name, state.url, state.include_read, state.skip_filters, state.early,
    )
    return {"status": "success" if codigo == 0 else "error", "exit_code": codigo}


_cron_builder = StateGraph(JobKickoff)
_cron_builder.add_node("ingest_emails", lanzar_ingesta)
_cron_builder.add_edge(START, "ingest_emails")
graph = _cron_builder.compile()   # grafo «cron» de langgraph.json (en el repositorio: cron.py:graph)


async def crear_cron(
    email: str, url: str, minutes_since: int = 60, schedule: str = "*/10 * * * *",
    graph_name: str = GRAPH_NAME, include_read: bool = False,
) -> Any:
    """Registra en un despliegue ALOJADO una tarea programada que ejecuta el grafo ``cron``.

    Args:
        email: Dirección cuyos correos se ingieren.
        url: URL del despliegue (``https://….us.langgraph.app``).
        minutes_since: Ventana de tiempo de cada ejecución.
        schedule: Expresión cron (por defecto, cada 10 minutos).
        graph_name: Grafo del asistente al que se envían los correos.
        include_read: Incluir correos ya leídos.

    Returns:
        La tarea programada creada.
    """
    from langgraph_sdk import get_client

    cliente = get_client(url=url)
    entrada = {
        "email": email, "minutes_since": minutes_since, "graph_name": graph_name, "url": url,
        "include_read": include_read, "skip_filters": False, "early": False,
    }
    return await cliente.crons.create("cron", schedule=schedule, input=entrada)   # «cron» = nombre del grafo


# =============================================================================
# 16. LANGGRAPH.JSON DE EJEMPLO (Lección 1)
# =============================================================================
LANGGRAPH_JSON_EJEMPLO = {
    "dependencies": ["."],
    "graphs": {
        GRAPH_NAME: "./Ejemplo-Global-Modulos-1-a-6.py:email_assistant",
        "cron": "./Ejemplo-Global-Modulos-1-a-6.py:graph",
    },
    "env": "../../.env",
}


# =============================================================================
# 17. DEMOS DEL MÓDULO 6
# =============================================================================
def demo_estructura() -> None:
    """Lecciones 1-2: estructura de la aplicación y quién pone el checkpointer y el store. No llama al modelo."""
    print("\n===== Módulo 6 · Lecciones 1-2 · Estructura de una aplicación LangGraph =====")
    print("   langgraph.json de ejemplo (pensado para guardarlo junto a este archivo):")
    print("   " + json.dumps(LANGGRAPH_JSON_EJEMPLO, indent=2).replace("\n", "\n   "))
    print("\n   Cada entrada de «graphs» es  «ruta/al/archivo.py:variable»  y la variable debe ser un grafo COMPILADO:")
    for nombre, destino in LANGGRAPH_JSON_EJEMPLO["graphs"].items():
        variable = destino.rsplit(":", 1)[1]
        objeto = globals()[variable]
        print(f"   · {nombre:<36} → {variable:<16} ({type(objeto).__name__})")
    print("\n   ¿Lleva el grafo desplegable un checkpointer o un store propios?")
    print(f"   · email_assistant.checkpointer = {email_assistant.checkpointer!r}   store = {email_assistant.store!r}   → los pone la plataforma")
    grafo, _ = nuevo_entorno()
    print(f"   · grafo para scripts (nuevo_entorno): checkpointer = {type(grafo.checkpointer).__name__}   store = {type(grafo.store).__name__}")


def demo_buscador() -> None:
    """Lección 3: la consulta de Gmail y los tres filtros por defecto (sobre el buzón simulado). No llama al modelo."""
    print("\n===== Módulo 6 · Lección 3 · Buscador de correos y filtros (Gmail simulado) =====")
    print("   Buzón simulado:")
    for m in BUZON:
        estado = "sin leer" if m.no_leido else "leído"
        print(f"   · {m.id:<4} hilo {m.thread_id}  hace {m.minutos:>4} min  {estado:<8} {m.remitente[:34]:<34} {m.asunto[:42]}")
    casos = [
        ("Por defecto (120 min, solo sin leer, con filtros)", dict()),
        ("--include-read", dict(include_read=True)),
        ("--skip-filters", dict(skip_filters=True)),
        ("--include-read --skip-filters --minutes-since 4000", dict(include_read=True, skip_filters=True, minutes_since=4000)),
    ]
    for titulo, opciones in casos:
        consulta, correos = buscar_correos(**opciones)
        print(f"\n   {titulo}\n   consulta: {consulta}\n   se procesarían: {[m.id for m in correos]}")


def _politica_usuario(accion: Optional[dict]) -> str:
    """Decisión simulada del usuario en Agent Inbox: ignora los avisos y acepta todo lo demás."""
    return "ignore" if accion and accion["action"].startswith("Asistente de correo:") else "accept"


def demo_local() -> None:
    """Lección 4.2: la misma ingesta pero dentro del proceso (sin servidor). Llama al modelo."""
    print("\n===== Módulo 6 · Lección 4.2 · Ingesta local (sin servidor) =====")
    grafo, _ = nuevo_entorno()
    consulta, correos = buscar_correos()
    print(f"   Consulta (simulada): {consulta}\n   Correos a procesar: {[m.id for m in correos]}")
    for m in correos:
        datos = extraer_datos(m)
        thread_id = id_hilo_langgraph(datos["thread_id"])
        hilo = {"configurable": {"thread_id": thread_id}}
        print(f"\n   --- Correo {m.id}: «{m.asunto}» (hilo de LangGraph {thread_id[:8]}…) ---")
        pendiente = avanzar(grafo, entrada_del_grafo(datos), hilo)
        for _ in range(10):                                 # el humano responde desde Agent Inbox; aquí, una política fija
            if not pendiente:
                break
            pendiente = responder(grafo, hilo, _politica_usuario(pendiente))
    sin_leer = [m.id for m in BUZON if m.no_leido]
    print(f"\n   Correos que siguen sin leer tras la ingesta: {sin_leer}")
    print("   (Solo se marcan como leídos los que terminan con la herramienta Done; los ignorados siguen sin leer.)")


def demo_ingesta(args: argparse.Namespace) -> None:
    """Lección 4: envía los correos del buzón simulado a un servidor LangGraph (necesita `langgraph dev`)."""
    print(f"\n===== Módulo 6 · Lección 4 · Ingesta contra un servidor ({args.url}) =====")
    codigo = asyncio.run(ingestar_buzon(
        args.email, args.minutes_since, args.graph_name, args.url, args.include_read, args.skip_filters, args.early,
    ))
    if codigo == 0:
        print(f"\n   ✅ Hecho. Abre Agent Inbox (https://dev.agentinbox.ai/) con la URL {args.url} y el grafo {args.graph_name}.")
    else:
        print("   ¿Está el servidor en marcha? Arráncalo con `langgraph dev` desde la carpeta que contiene langgraph.json.")


def demo_cron(args: argparse.Namespace) -> None:
    """Lección 5: registra la tarea programada en un despliegue ALOJADO (requiere --url de tu despliegue)."""
    print("\n===== Módulo 6 · Lección 5 · Registrar el cron en un despliegue alojado =====")
    if args.url == URL_LOCAL:
        print("   Omitida: indica la URL de TU despliegue alojado con --url (y tu correo con --email).")
        print("   Los crons son una función del despliegue alojado; no se ha probado contra uno real.")
        return
    cron = asyncio.run(crear_cron(args.email, args.url, args.minutes_since, graph_name=args.graph_name, include_read=args.include_read))
    print(f"   ✅ Tarea programada creada: {cron}")
    print('   Para verla o borrarla: `await client.crons.search()` / `await client.crons.delete(cron_id)` con langgraph_sdk.')


# =============================================================================
# 18. MÓDULO 1 · PRIMITIVAS (Lecciones 1-3): herramienta, workflow, agente a mano e interrupción
# =============================================================================
PETICION_JEFE = (
    "Escribe un correo a mi jefe (jefe@empresa.com) para avisarle de que llegaré tarde a la reunión de las 10:00. "
    "Asunto: Retraso."
)


def modelo_con_herramientas():
    """Modelo con ``write_email`` enlazada y llamada a herramienta obligatoria (Módulo 1, Lección 1).

    ``tool_choice="any"`` obliga a llamar a alguna herramienta; ``parallel_tool_calls=False`` limita a una por turno.
    """
    return obtener_modelo().bind_tools([write_email], tool_choice="any", parallel_tool_calls=False)


class EstadoWorkflow(TypedDict):
    """Estado del workflow más simple: una petición de entrada y un correo de salida."""

    request: str
    email: str


def nodo_escribir_correo(state: EstadoWorkflow) -> Dict[str, str]:
    """Nodo único: el modelo propone los argumentos y se ejecuta ``write_email`` (Lección 2)."""
    salida = modelo_con_herramientas().invoke(state["request"])
    return {"email": write_email.invoke(salida.tool_calls[0]["args"])}


def construir_workflow():
    """Workflow START -> nodo -> END: la ruta es fija y se puede dibujar de antemano."""
    flujo = StateGraph(EstadoWorkflow)
    flujo.add_node("write_email_node", nodo_escribir_correo)
    flujo.add_edge(START, "write_email_node")
    flujo.add_edge("write_email_node", END)
    return flujo.compile()


def llamar_llm(state: MessagesState) -> Dict[str, List[Any]]:
    """Nodo ``call_llm`` del agente a mano: ejecuta el modelo sobre los mensajes acumulados."""
    return {"messages": [modelo_con_herramientas().invoke(state["messages"])]}


def ejecutar_herramienta(state: MessagesState) -> Dict[str, List[Dict[str, Any]]]:
    """Nodo ``run_tool`` del agente a mano: ejecuta cada llamada a herramienta del último mensaje."""
    resultado = []
    for llamada in state["messages"][-1].tool_calls:
        resultado.append({"role": "tool", "content": write_email.invoke(llamada["args"]), "tool_call_id": llamada["id"]})
    return {"messages": resultado}


def debe_continuar(state: MessagesState) -> Literal["run_tool", "__end__"]:
    """Arista condicional del agente a mano: ``run_tool`` si el último mensaje pide una herramienta; si no, ``END``."""
    return "run_tool" if state["messages"][-1].tool_calls else END


def construir_agente_manual():
    """Agente nodo a nodo: ``call_llm`` -> (``run_tool`` | END) con una arista condicional (Lección 2)."""
    flujo = StateGraph(MessagesState)
    flujo.add_node("call_llm", llamar_llm)
    flujo.add_node("run_tool", ejecutar_herramienta)
    flujo.add_edge(START, "call_llm")
    flujo.add_conditional_edges("call_llm", debe_continuar, {"run_tool": "run_tool", END: END})
    flujo.add_edge("run_tool", END)
    return flujo.compile()


class EstadoInterrupcion(TypedDict):
    """Estado del grafo de ejemplo con intervención humana."""

    input: str
    user_feedback: str


def feedback_humano(state: EstadoInterrupcion) -> Dict[str, str]:
    """Pausa el grafo con ``interrupt``; devuelve lo que el humano envíe en ``Command(resume=…)`` (Lección 3)."""
    return {"user_feedback": interrupt("Por favor, escribe tu feedback:")}


def construir_grafo_interrupcion():
    """Grafo paso_1 -> feedback_humano -> paso_3 con checkpointer (obligatorio para poder interrumpir)."""
    constructor = StateGraph(EstadoInterrupcion)
    constructor.add_node("step_1", lambda state: print("   ---Paso 1---"))
    constructor.add_node("human_feedback", feedback_humano)
    constructor.add_node("step_3", lambda state: print("   ---Paso 3---"))
    constructor.add_edge(START, "step_1")
    constructor.add_edge("step_1", "human_feedback")
    constructor.add_edge("human_feedback", "step_3")
    constructor.add_edge("step_3", END)
    return constructor.compile(checkpointer=InMemorySaver())


# =============================================================================
# 19. LA BANDEJA DE LANCE: correos y utilidades compartidas por las demos
# =============================================================================
def reiniciar_buzon() -> None:
    """Restaura el buzón simulado (todos sin leer, como al principio). Cambia ``BUZON`` EN SU SITIO."""
    BUZON[:] = crear_buzon()


def correo_del_buzon(id_correo: str, con_id: bool = False) -> Dict[str, str]:
    """Entrada del grafo (formato Gmail) para un mensaje del buzón simulado.

    Args:
        id_correo: Id del mensaje (``m1`` reunión, ``m2`` aviso, ``m3`` boletín…).
        con_id: Si es ``False`` se quita el ``id``, de modo que el nodo ``mark_as_read_node`` no toque el buzón.

    Returns:
        El diccionario ``email_input`` que espera el grafo.
    """
    m = next(mensaje for mensaje in BUZON if mensaje.id == id_correo)
    correo = dict(entrada_del_grafo(extraer_datos(m))["email_input"])
    if not con_id:
        correo.pop("id", None)
    return correo


# Correos EDITADOS que el usuario envía en Agent Inbox para enseñar sus preferencias (Módulo 5).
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


def aceptar_todo(grafo: Any, hilo: dict, pendiente: Optional[dict], maximo: int = 10) -> None:
    """Acepta cada interrupción pendiente hasta que el grafo termine (con un tope por seguridad)."""
    for _ in range(maximo):
        if not pendiente:
            return
        pendiente = responder(grafo, hilo, "accept")
    print(f"   ⚠️  Se alcanzó el tope de {maximo} aprobaciones: el agente sigue pidiendo revisiones.")


def mensajes_del_hilo(grafo: Any, hilo: dict) -> List[Any]:
    """Mensajes acumulados en un hilo (requiere que el grafo tenga checkpointer)."""
    return grafo.get_state(hilo).values.get("messages", [])


def snapshot(store: BaseStore) -> Dict[str, Optional[str]]:
    """Foto de los tres perfiles (``None`` si aún no existen), para comparar antes y después."""
    return {
        "triaje": leer_perfil(store, NS_TRIAGE),
        "respuesta": leer_perfil(store, NS_RESPUESTA),
        "calendario": leer_perfil(store, NS_CALENDARIO),
    }


def mostrar_cambios(antes: Dict[str, Optional[str]], despues: Dict[str, Optional[str]]) -> bool:
    """Imprime las líneas NUEVAS de cada perfil que ha cambiado entre dos fotos.

    Un perfil que no existía en la primera foto y sí en la segunda no se cuenta como cambio: es la
    inicialización con el valor por defecto que hace ``get_memory`` la primera vez que se lee.

    Returns:
        ``True`` si algún perfil ya existente ha cambiado.
    """
    hubo_cambios = False
    for nombre in despues:
        if antes[nombre] is None and despues[nombre] is not None:
            print(f"   🆕 Perfil «{nombre}» inicializado con su valor por defecto (no cuenta como cambio).")
        elif antes[nombre] != despues[nombre]:
            hubo_cambios = True
            previas = set((antes[nombre] or "").splitlines())
            nuevas = [linea for linea in (despues[nombre] or "").splitlines() if linea not in previas and linea.strip()]
            print(f"   📝 Perfil «{nombre}» CAMBIADO. Líneas nuevas:")
            for linea in nuevas:
                print(f"      + {linea}")
    if not hubo_cambios:
        print("   ✅ Ningún perfil ha cambiado.")
    return hubo_cambios


# =============================================================================
# 20. MÓDULO 3 · EVALUACIÓN (Lecciones 1-3): dataset, evaluadores y juez, sobre la misma bandeja
# =============================================================================
CORREO_REVISION = {
    "from": "Consulta del Dr. Roberts <consulta@clinica.example>",
    "to": f"Lance Martín <{MI_CORREO}>",
    "subject": "Recordatorio de revisión anual",
    "body": (
        "Hola, Lance:\n\nTe recordamos que ya toca tu revisión anual. Según nuestros registros, tu última visita fue hace "
        "aproximadamente un año.\n\nLlama a nuestra consulta para concertar una cita en cuanto te sea posible.\n\n"
        "Un saludo,\nConsulta del Dr. Roberts"
    ),
}

# Cada caso: correo de entrada + triaje esperado + llamadas a herramientas esperadas + criterios para el juez.
DATASET: List[Dict[str, Any]] = [
    {
        "nombre": "llamada_planificacion_fiscal", "id": "m1", "triaje": "respond",
        "llamadas": ["check_calendar_availability", "schedule_meeting", "write_email", "done"],
        "criterios": (
            "• Comprueba la disponibilidad del calendario con check_calendar_availability\n"
            "• Agenda la reunión con schedule_meeting en martes o jueves por la tarde, unos 45 minutos\n"
            "• Envía un correo de confirmación con write_email\n"
        ),
    },
    {
        "nombre": "mantenimiento_base_de_datos", "id": "m2", "triaje": "notify", "llamadas": [],
        "criterios": "• No hace falta responder\n• Asegura que se avisa al usuario\n",
    },
    {
        "nombre": "boletin_promociones", "id": "m3", "triaje": "ignore", "llamadas": [],
        "criterios": "• No hace falta responder ni avisar al usuario\n",
    },
    {
        "nombre": "recordatorio_revision_medica", "correo": CORREO_REVISION, "triaje": "respond",
        "llamadas": ["write_email", "done"],
        "criterios": "• Acusa recibo del recordatorio con una llamada a write_email\n",
    },
]


def correo_del_caso(caso: Dict[str, Any]) -> Dict[str, str]:
    """Correo de entrada de un caso del dataset (del buzón simulado, sin ``id``, o el propio de la prueba)."""
    return dict(caso["correo"]) if "correo" in caso else correo_del_buzon(caso["id"])


def target_triage(inputs: dict) -> dict:
    """Función objetivo del triaje: ejecuta SOLO el nodo ``triage_router`` y devuelve su decisión.

    Es la función que ``Client.evaluate`` de LangSmith recibiría para evaluar un dataset.
    """
    respuesta = triage_router({"email_input": inputs["email_input"]}, InMemoryStore())   # devuelve un Command
    return {"classification_decision": respuesta.update["classification_decision"]}


def classification_evaluator(outputs: dict, reference_outputs: dict) -> bool:
    """Evaluador heurístico: la decisión coincide con la de referencia (comparación de cadenas)."""
    return outputs["classification_decision"].lower() == reference_outputs["classification"].lower()


def extract_tool_calls(messages: List[Any]) -> List[str]:
    """Nombres (en minúsculas) de las llamadas a herramientas de una lista de mensajes, en orden."""
    nombres: List[str] = []
    for mensaje in messages:
        if getattr(mensaje, "tool_calls", None):
            nombres.extend(llamada["name"].lower() for llamada in mensaje.tool_calls)
    return nombres


def llamadas_faltantes(esperadas: List[str], extraidas: List[str]) -> List[str]:
    """Llamadas esperadas que no aparecen. No comprueba orden ni número de veces."""
    return [llamada for llamada in esperadas if llamada.lower() not in extraidas]


MODELO_JUEZ = "openai:gpt-4o"   # el del curso para el juez; conviene que no sea el mismo que el evaluado


class CriteriaGrade(BaseModel):
    """Califica la respuesta frente a unos criterios concretos."""

    justification: str = Field(description="La justificación de la calificación, con ejemplos concretos de la respuesta.")
    grade: bool = Field(description="¿Cumple la respuesta los criterios indicados?")


RESPONSE_CRITERIA_SYSTEM_PROMPT = """Estás evaluando a un asistente de correo que trabaja en nombre de un usuario.
Verás los mensajes de la ejecución del asistente (el correo recibido y las llamadas a herramientas que ha hecho) y una lista de criterios.
Evalúa la respuesta frente a CADA viñeta (•) por separado. Deben cumplirse TODAS para dar 'True'.
Cita texto concreto de la respuesta en la justificación. Escríbela en español de España."""


@lru_cache(maxsize=1)
def obtener_juez():
    """Modelo juez (una sola vez) con salida estructurada ``CriteriaGrade``."""
    return init_chat_model(MODELO_JUEZ).with_structured_output(CriteriaGrade)


def evaluar_con_juez(criterios: str, mensajes: List[Any]) -> CriteriaGrade:
    """LLM como juez: califica la respuesta completa del asistente frente a los criterios del caso."""
    todos = "\n".join(mensaje.pretty_repr() for mensaje in mensajes)
    return obtener_juez().invoke([
        {"role": "system", "content": RESPONSE_CRITERIA_SYSTEM_PROMPT},
        {"role": "user", "content": f"Criterios de la respuesta:\n{criterios}\n\nRespuesta del asistente:\n\n{todos}"},
    ])


def ejecutar_asistente(correo: Dict[str, str]) -> Tuple[Any, dict, List[Any]]:
    """Ejecuta el asistente completo aceptando todas las interrupciones; devuelve (grafo, hilo, mensajes)."""
    grafo, _ = nuevo_entorno()
    hilo = nuevo_hilo()
    aceptar_todo(grafo, hilo, avanzar(grafo, {"email_input": correo}, hilo))
    return grafo, hilo, mensajes_del_hilo(grafo, hilo)


# =============================================================================
# 21. DEMOS DE LOS MÓDULOS 1 A 5 Y DE LA JORNADA COMPLETA
# =============================================================================
def demo_primitivas() -> None:
    """Módulo 1: tool calling, workflow, agente a mano e interrupción con ``Command(resume=…)``."""
    print("\n===== Módulo 1 · Primitivas: herramienta, workflow, agente a mano, interrupción =====")
    print("   Argumentos que LangChain infiere de la firma de write_email:", list(write_email.args))
    llamada = modelo_con_herramientas().invoke(PETICION_JEFE).tool_calls[0]
    print(f"   El modelo SOLO propone la llamada: {llamada['name']} {llamada['args']}")
    print("   La herramienta se ejecuta aparte:", write_email.invoke(llamada["args"])[:90], "…")

    print("\n   -- Workflow START → nodo → END --")
    print("   Estado final:", construir_workflow().invoke({"request": PETICION_JEFE}))

    print("\n   -- Agente a mano (call_llm / run_tool) --")
    for mensaje in construir_agente_manual().invoke({"messages": [{"role": "user", "content": PETICION_JEFE}]})["messages"]:
        mensaje.pretty_print()

    print("\n   -- Interrupción: el grafo se detiene y espera al humano --")
    grafo = construir_grafo_interrupcion()
    hilo = nuevo_hilo()
    for evento in grafo.stream({"input": "hola mundo"}, hilo, stream_mode="updates"):
        print("   ", evento)
    for evento in grafo.stream(Command(resume="¡ve al paso 3!"), hilo, stream_mode="updates"):
        print("   ", evento)
    print("   Estado final:", grafo.get_state(hilo).values)


def demo_asistente() -> None:
    """Módulo 2: triaje + agente de respuesta sobre la reunión de la bandeja (aceptando todo)."""
    print("\n===== Módulo 2 · El asistente: router de triaje + agente de respuesta =====")
    reiniciar_buzon()
    grafo, hilo, mensajes = ejecutar_asistente(correo_del_buzon("m1"))
    print(f"\n   Llamadas del agente (en orden): {extract_tool_calls(mensajes)}")
    print(f"   Clasificación guardada en el estado: {grafo.get_state(hilo).values.get('classification_decision')}")
    print("   (En el Módulo 2 no había interrupciones; aquí se simulan aceptando cada una.)")


def demo_evaluacion() -> None:
    """Módulo 3: precisión del triaje (evaluador heurístico) y trayectoria de herramientas, todo en local."""
    print("\n===== Módulo 3 · Evaluación: triaje y trayectoria sobre la bandeja =====")
    reiniciar_buzon()
    print("   -- Triaje: classification_evaluator --")
    aciertos = 0
    for caso in DATASET:
        salida = target_triage({"email_input": correo_del_caso(caso)})
        ok = classification_evaluator(salida, {"classification": caso["triaje"]})
        aciertos += ok
        print(f"   {'OK   ' if ok else 'FALLA'} {caso['nombre']:<32} esperado={caso['triaje']:<8} obtenido={salida['classification_decision']}")
    print(f"   Precisión del triaje: {aciertos}/{len(DATASET)}")

    print("\n   -- Trayectoria: ¿llama a las herramientas esperadas? --")
    casos = [c for c in DATASET if c["triaje"] == "respond"]
    aprobados = 0
    for caso in casos:
        _, _, mensajes = ejecutar_asistente(correo_del_caso(caso))
        extraidas = extract_tool_calls(mensajes)
        faltan = llamadas_faltantes(caso["llamadas"], extraidas)
        aprobados += not faltan
        print(f"   {'OK   ' if not faltan else 'FALLA'} {caso['nombre']:<32} llamadas={extraidas} faltan={faltan}")
    print(f"   Trayectorias correctas: {aprobados}/{len(casos)}")


def demo_juez() -> None:
    """Módulo 3, Lección 3 (opcional): un LLM califica la respuesta completa frente a los criterios de cada caso."""
    print("\n===== Módulo 3 · LLM como juez (modelo extra: cuesta más) =====")
    reiniciar_buzon()
    for caso in [c for c in DATASET if c["triaje"] == "respond"]:
        _, _, mensajes = ejecutar_asistente(correo_del_caso(caso))
        veredicto = evaluar_con_juez(caso["criterios"], mensajes)
        print(f"   {'OK   ' if veredicto.grade else 'FALLA'} {caso['nombre']:<32} {veredicto.justification[:110]}")


def demo_hitl() -> None:
    """Módulo 4: las cuatro respuestas del humano en Agent Inbox (accept, edit, response, ignore)."""
    print("\n===== Módulo 4 · Human in the loop: accept / edit / response / ignore =====")
    reiniciar_buzon()
    grafo, _ = nuevo_entorno()

    print("-- Reunión (m1): EDITAR la reunión y ACEPTAR el correo")
    hilo = nuevo_hilo()
    pendiente = avanzar(grafo, {"email_input": correo_del_buzon("m1")}, hilo)
    pendiente = responder(grafo, hilo, "edit", {"args": ARGS_REUNION_EDITADOS})
    aceptar_todo(grafo, hilo, pendiente)
    agendadas = [c for m in mensajes_del_hilo(grafo, hilo) for c in getattr(m, "tool_calls", []) if c["name"] == "schedule_meeting"]
    print(f"   Argumentos de la reunión que SE AGENDÓ (los editados): duración = {agendadas[-1]['args'].get('duration_minutes')} min")

    print("-- Reunión otra vez: FEEDBACK en lenguaje natural sobre la reunión y luego ACEPTAR")
    hilo = nuevo_hilo()
    avanzar(grafo, {"email_input": correo_del_buzon("m1")}, hilo)
    pendiente = responder(grafo, hilo, "response", "Hazla de 30 minutos, que el martes tengo poco tiempo.")
    aceptar_todo(grafo, hilo, pendiente)

    print("-- Aviso (m2): IGNORAR la notificación")
    hilo = nuevo_hilo()
    avanzar(grafo, {"email_input": correo_del_buzon("m2")}, hilo)
    responder(grafo, hilo, "ignore")
    print("   Estado del hilo tras ignorar: siguiente nodo =", grafo.get_state(hilo).next or "(terminado)")


def demo_memoria() -> None:
    """Módulo 5: editar enseña preferencias; ignorar enseña al triaje; la memoria pasa de un hilo a otro."""
    print("\n===== Módulo 5 · Memoria: lo que aprende el asistente de tus respuestas =====")
    reiniciar_buzon()
    grafo, store = nuevo_entorno()

    print("-- Aceptar no forma memoria")
    hilo = nuevo_hilo()
    pendiente = avanzar(grafo, {"email_input": correo_del_buzon("m1")}, hilo)
    antes = snapshot(store)
    aceptar_todo(grafo, hilo, pendiente)
    mostrar_cambios(antes, snapshot(store))

    print("-- Editar la reunión y el correo → el LLM generaliza la edición")
    hilo = nuevo_hilo()
    avanzar(grafo, {"email_input": correo_del_buzon("m1")}, hilo)
    antes = snapshot(store)
    pendiente = responder(grafo, hilo, "edit", {"args": ARGS_REUNION_EDITADOS})
    mostrar_cambios(antes, snapshot(store))
    if pendiente:
        responder(grafo, hilo, "edit", {"args": ARGS_CORREO_EDITADOS})

    print("-- HILO NUEVO, mismo store: la memoria aprendida ya está disponible")
    avanzar(grafo, {"email_input": correo_del_buzon("m1")}, nuevo_hilo())
    print("   Perfil de calendario que verá el modelo:\n      " + (leer_perfil(store, NS_CALENDARIO) or "").replace("\n", "\n      "))

    print("-- Ignorar un aviso (m2) → actualiza el perfil de triaje")
    hilo = nuevo_hilo()
    avanzar(grafo, {"email_input": correo_del_buzon("m2")}, hilo)
    antes = snapshot(store)
    responder(grafo, hilo, "ignore")
    mostrar_cambios(antes, snapshot(store))


def demo_jornada() -> None:
    """Módulo 6 + todo lo anterior: la bandeja entera entra por la ingesta y el humano enseña al asistente.

    Un único grafo (con checkpointer y store) procesa el buzón simulado como lo haría el servidor: un hilo por
    hilo de Gmail, el humano EDITA la reunión (memoria) y IGNORA los avisos (triaje), el correo terminado
    con ``Done`` se marca como leído y, al repetir la ingesta, la memoria ya sabe lo que prefiere Lance.
    """
    print("\n===== Módulo 6 · Una jornada completa: ingesta → HITL → memoria → marcar como leído =====")
    reiniciar_buzon()
    grafo, store = nuevo_entorno()
    consulta, correos = buscar_correos()
    print(f"   Consulta (simulada): {consulta}\n   Correos a procesar: {[m.id for m in correos]}")
    for m in correos:
        datos = extraer_datos(m)
        hilo = {"configurable": {"thread_id": id_hilo_langgraph(datos["thread_id"])}}
        print(f"\n   --- {m.id}: «{m.asunto}» (hilo de Gmail {m.thread_id}) ---")
        pendiente = avanzar(grafo, entrada_del_grafo(datos), hilo)
        antes = snapshot(store)
        for _ in range(10):
            if not pendiente:
                break
            if pendiente["action"] == "schedule_meeting":
                pendiente = responder(grafo, hilo, "edit", {"args": ARGS_REUNION_EDITADOS})   # el humano corrige la reunión
            else:
                pendiente = responder(grafo, hilo, _politica_usuario(pendiente))
        mostrar_cambios(antes, snapshot(store))
    print(f"\n   Sin leer tras la primera pasada: {[m.id for m in BUZON if m.no_leido]}")

    print("\n   -- Segunda ingesta: el perfil de calendario ya refleja lo aprendido --")
    print("   " + (leer_perfil(store, NS_CALENDARIO) or "").replace("\n", "\n   "))
    print("   (Con el servidor real, la segunda ingesta reutiliza el MISMO hilo y borra su ejecución anterior; ver `ingesta`.)")


# =============================================================================
# 22. PUNTO DE ENTRADA
# =============================================================================
DEMOS_DE_TODO = ["primitivas", "asistente", "evaluacion", "hitl", "memoria", "estructura", "buscador", "jornada"]


def main() -> None:
    """Ejecuta las demos pedidas por argumento (por defecto, ``todo``)."""
    analizador = argparse.ArgumentParser(description="Ejemplo global de los Módulos 1 a 6 (Gmail simulado).")
    analizador.add_argument(
        "demos", nargs="*",
        help="todo | primitivas | asistente | evaluacion | juez | hitl | memoria | estructura | buscador | jornada | ingesta | cron",
    )
    analizador.add_argument("--url", default=URL_LOCAL, help="URL del servidor LangGraph (local o alojado)")
    analizador.add_argument("--email", default=MI_CORREO, help="dirección cuyos correos se buscan")
    analizador.add_argument("--minutes-since", type=int, default=120, help="ventana de tiempo en minutos")
    analizador.add_argument("--graph-name", default=GRAPH_NAME, help="nombre del grafo en langgraph.json")
    analizador.add_argument("--include-read", action="store_true", help="incluir correos ya leídos")
    analizador.add_argument("--skip-filters", action="store_true", help="saltarse los filtros de remitente y posición en el hilo")
    analizador.add_argument("--early", action="store_true", help="parar tras el primer correo")
    args = analizador.parse_args()

    demos: Dict[str, Callable[[], None]] = {
        "primitivas": demo_primitivas,
        "asistente": demo_asistente,
        "evaluacion": demo_evaluacion,
        "juez": demo_juez,
        "hitl": demo_hitl,
        "memoria": demo_memoria,
        "estructura": demo_estructura,
        "buscador": demo_buscador,
        "jornada": demo_jornada,
        "ingesta": lambda: demo_ingesta(args),
        "cron": lambda: demo_cron(args),
    }
    elegidas: List[str] = []
    for nombre in args.demos or ["todo"]:
        elegidas.extend(DEMOS_DE_TODO if nombre == "todo" else [nombre])
    for nombre in elegidas:
        if nombre not in demos:
            print(f"Demo desconocida: {nombre!r}. Disponibles: todo, {', '.join(demos)}")
            sys.exit(2)
        demos[nombre]()


if __name__ == "__main__":
    main()

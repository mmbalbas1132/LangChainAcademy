"""
EJEMPLO FINAL DEL MÓDULO 2 · Scoping: aclarar la petición y generar el «brief» de investigación
==================================================================================================

Un único programa autocontenido que reúne TODO lo explicado en el Módulo 2 de «Project: Deep
Research with LangGraph». Implementa la primera fase del sistema (scope → research → write): decide si
hay que pedir una aclaración al usuario, y si no, convierte la conversación en un «brief» (la pregunta
de investigación detallada que guiará al resto del sistema). Incluye además la EVALUACIÓN de esta fase
con un LLM como juez. El paquete ``deep_research_from_scratch`` del repositorio no hace falta: sus
estados, esquemas y prompts están aquí, traducidos.

    Lección 1 · Aclarar la intención del usuario
        ``ClarifyWithUser``          Salida estructurada: ¿hace falta aclarar? + pregunta + verificación.
        ``clarify_with_user``        Nodo que enruta con ``Command``: pregunta (END) o sigue al brief.
    Lección 2 · Generar el brief
        ``ResearchQuestion``         Salida estructurada con un único campo (``research_brief``).
        ``write_research_brief``     Nodo que escribe el brief y lo deja para el supervisor.
        ``AgentState``               Estado del sistema completo (solo se usan algunas claves aquí).
    Lección 3 · Evaluar la fase con LangSmith
        ``crear_dataset``            Conversaciones de entrada + criterios de referencia.
        ``evaluate_success_criteria`` / ``evaluate_no_assumptions``   Dos evaluadores LLM-como-juez.
        ``lanzar_evaluacion``        ``client.evaluate(...)`` con la función objetivo.

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY``. Para la demo ``evaluacion``,
  además ``LANGSMITH_API_KEY`` (y ``LANGSMITH_TRACING=true`` si quieres ver las trazas).
* Paquetes: langchain, langchain-openai, langgraph, langsmith, python-dotenv, pydantic
  (ver ``requirements.txt``). Las demos ``grafo`` y ``esquemas`` no necesitan claves.

Cambiar de modelo
-----------------
Los modelos se definen en UNA línea cada uno (``MODELO_ALCANCE`` y ``MODELO_JUEZ``). El curso usa
``openai:gpt-4.1``. Alternativa DeepSeek (requiere ``pip install langchain-deepseek`` y
``DEEPSEEK_API_KEY``)::

    init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)

Límites: este módulo depende de ``with_structured_output`` (aclaración, brief y jueces); con DeepSeek
puede comportarse distinto y no se ha probado. Los evaluadores de LangSmith corren aquí, en tu
máquina, con el modelo que pongas en ``MODELO_JUEZ``.

Uso
---
    python 02-Modulo-2-Ejemplo-Final.py                    # demos baratas: grafo, esquemas, scoping
    python 02-Modulo-2-Ejemplo-Final.py scoping juez       # solo esas demos
    python 02-Modulo-2-Ejemplo-Final.py todo               # todas, incluida la evaluación en LangSmith
    # demos: grafo | esquemas | scoping | juez | evaluacion
"""

import operator
import os
import sys
import uuid
from datetime import datetime
from functools import lru_cache
from typing import Any, Callable, Dict, List, Optional, Sequence

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, get_buffer_string
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.graph.message import add_messages
from langgraph.types import Command
from pydantic import BaseModel, Field
from typing_extensions import Annotated, Literal

load_dotenv()  # OPENAI_API_KEY, LANGSMITH_*… (busca el .env hacia arriba desde este archivo)

# En Windows la consola puede no admitir tildes/emojis: forzamos UTF-8 en la salida.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


# =============================================================================
# 0. CONFIGURACIÓN DE LOS MODELOS (una sola línea que cambiar por modelo)
# =============================================================================
MODELO_ALCANCE = "openai:gpt-4.1"   # aclaración y brief (el del curso); alternativa: "deepseek:deepseek-chat"
MODELO_JUEZ = "openai:gpt-4.1"      # evaluadores LLM-como-juez (el curso usa ChatOpenAI("gpt-4.1"))


def crear_modelo(nombre: str, **opciones: Any):
    """Crea un modelo de chat de LangChain a partir de su identificador ``proveedor:modelo``.

    Se aísla en una función para poder sustituirla al probar el programa sin claves reales.

    Args:
        nombre: Identificador del modelo, por ejemplo ``"openai:gpt-4.1"``.
        **opciones: Parámetros del modelo (``temperature``, ``max_tokens``…).

    Returns:
        Un modelo de chat de LangChain.
    """
    return init_chat_model(nombre, **opciones)


@lru_cache(maxsize=1)
def modelo_alcance():
    """Devuelve (creándolo la primera vez) el modelo del scoping, con temperatura 0.

    La creación es perezosa para poder importar este archivo (por ejemplo desde ``langgraph dev``)
    sin que haga falta una clave de API hasta la primera llamada.
    """
    return crear_modelo(MODELO_ALCANCE, temperature=0.0)


# =============================================================================
# 1. UTILIDADES
# =============================================================================
_DIAS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
_MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def get_today_str() -> str:
    """Devuelve la fecha de hoy en español, p. ej. ``"sáb 31 oct 2026"``.

    El curso usa ``strftime("%a %b %-d, %Y")``; el modificador ``%-d`` no existe en Windows
    (lanza ``ValueError``) y los nombres saldrían en inglés. Esta versión es portable.
    """
    ahora = datetime.now()
    return f"{_DIAS[ahora.weekday()]} {ahora.day} {_MESES[ahora.month - 1]} {ahora.year}"


def mostrar_mensajes(mensajes: Sequence[BaseMessage]) -> None:
    """Imprime una lista de mensajes de forma legible (sustituye a ``format_messages`` del curso)."""
    for m in mensajes:
        rol = {"human": "👤 Usuario", "ai": "🤖 Asistente"}.get(m.type, m.type)
        print(f"\n[{rol}]\n{m.content}")


# =============================================================================
# 2. PROMPTS (traducidos del repositorio; las llaves {…} se rellenan con .format)
# =============================================================================
clarify_with_user_instructions = """
Estos son los mensajes intercambiados hasta ahora con el usuario que pide el informe:
<Messages>
{messages}
</Messages>

La fecha de hoy es {date}.

Evalúa si necesitas hacer una pregunta de aclaración o si el usuario ya ha dado información suficiente para que puedas empezar la investigación.
IMPORTANTE: Si en el historial de mensajes ves que ya has hecho una pregunta de aclaración, casi nunca necesitas hacer otra. Haz otra pregunta solo si es ABSOLUTAMENTE NECESARIO.

Si hay siglas, abreviaturas o términos desconocidos, pide al usuario que los aclare.
Si necesitas hacer una pregunta, sigue estas pautas:
- Sé conciso mientras reúnes toda la información necesaria
- Asegúrate de reunir toda la información necesaria para llevar a cabo la investigación de forma concisa y bien estructurada.
- Usa viñetas o listas numeradas si ayuda a la claridad. Asegúrate de usar formato markdown para que se muestre correctamente si la cadena de salida se pasa a un renderizador de markdown.
- No pidas información innecesaria ni información que el usuario ya haya dado. Si ves que el usuario ya la ha dado, no la pidas de nuevo.

Responde en formato JSON válido con estas claves exactas:
"need_clarification": boolean,
"question": "<pregunta para el usuario que aclare el alcance del informe>",
"verification": "<mensaje de verificación de que vamos a empezar la investigación>"

Si necesitas hacer una pregunta de aclaración, devuelve:
"need_clarification": true,
"question": "<tu pregunta de aclaración>",
"verification": ""

Si no necesitas hacer una pregunta de aclaración, devuelve:
"need_clarification": false,
"question": "",
"verification": "<mensaje de confirmación de que ahora vas a empezar la investigación con la información proporcionada>"

Para el mensaje de verificación cuando no hace falta aclaración:
- Confirma que tienes información suficiente para continuar
- Resume brevemente los aspectos clave de lo que entiendes de su petición
- Confirma que vas a empezar ahora el proceso de investigación
- Mantén el mensaje conciso y profesional
Responde siempre en el mismo idioma que el usuario (en español si te escribe en español).
"""

transform_messages_into_research_topic_prompt = """Se te dará un conjunto de mensajes intercambiados hasta ahora entre tú y el usuario.
Tu trabajo es traducir esos mensajes a una pregunta de investigación más detallada y concreta que se usará para guiar la investigación.

Los mensajes intercambiados hasta ahora entre tú y el usuario son:
<Messages>
{messages}
</Messages>

La fecha de hoy es {date}.

Devolverás una única pregunta de investigación que se usará para guiar la investigación.

Pautas:
1. Maximiza la concreción y el detalle
- Incluye todas las preferencias conocidas del usuario y enumera de forma explícita los atributos o dimensiones clave que hay que considerar.
- Es importante que todos los detalles del usuario queden incluidos en las instrucciones.

2. Trata con cuidado las dimensiones no indicadas
- Cuando la calidad de la investigación exija considerar dimensiones adicionales que el usuario no ha especificado, reconócelas como consideraciones abiertas y no como preferencias supuestas.
- Ejemplo: en lugar de suponer «opciones económicas», di «considera todos los rangos de precio salvo que se indiquen restricciones de coste».
- Menciona solo las dimensiones que sean realmente necesarias para una investigación completa en ese ámbito.

3. Evita suposiciones injustificadas
- No inventes nunca preferencias, restricciones o requisitos del usuario que no se hayan indicado.
- Si el usuario no ha dado un detalle concreto, anota de forma explícita que no se ha especificado.
- Guía al investigador para que trate los aspectos no especificados como flexibles en lugar de hacer suposiciones.

4. Distingue entre el alcance de la investigación y las preferencias del usuario
- Alcance de la investigación: qué temas/dimensiones hay que investigar (puede ser más amplio que lo que el usuario menciona explícitamente)
- Preferencias del usuario: restricciones, requisitos o preferencias concretos (solo debe incluirse lo que el usuario haya indicado)
- Ejemplo: «Investiga los factores de calidad del café (incluidos el origen de los granos, los métodos de tostado y las técnicas de preparación) en las cafeterías de San Francisco, con foco principal en el sabor, tal como especificó el usuario.»

5. Usa la primera persona
- Redacta la petición desde la perspectiva del usuario.

6. Fuentes
- Si hay que priorizar fuentes concretas, indícalas en la pregunta de investigación.
- Para investigación de productos y viajes, prefiere enlazar directamente a sitios web oficiales o primarios (p. ej., webs oficiales de marcas, páginas de fabricantes o plataformas de comercio electrónico reconocidas como Amazon para las opiniones de usuarios) en lugar de agregadores o blogs plagados de SEO.
- Para consultas académicas o científicas, prefiere enlazar directamente al artículo original o a la publicación oficial de la revista en lugar de artículos de revisión o resúmenes secundarios.
- Para personas, intenta enlazar directamente a su perfil de LinkedIn o a su web personal si la tienen.
- Si la consulta está en un idioma concreto, prioriza las fuentes publicadas en ese idioma.
"""

# --- Prompts de los evaluadores (Lección 3) ---------------------------------------------------
BRIEF_CRITERIA_PROMPT = """
<role>
Eres un experto evaluador de briefs de investigación, especializado en valorar si los briefs generados recogen con exactitud los criterios especificados por el usuario sin perder detalles importantes.
</role>

<task>
Determina si el brief de investigación recoge adecuadamente el criterio de éxito concreto que se te da. Devuelve una valoración binaria con un razonamiento detallado.
</task>

<evaluation_context>
Los briefs de investigación son fundamentales para guiar a los agentes de investigación posteriores. Los criterios que faltan o se recogen de forma inadecuada pueden dar lugar a una investigación incompleta que no responda a las necesidades del usuario. Una evaluación precisa garantiza la calidad de la investigación y la satisfacción del usuario.
</evaluation_context>

<criterion_to_evaluate>
{criterion}
</criterion_to_evaluate>

<research_brief>
{research_brief}
</research_brief>

<evaluation_guidelines>
RECOGIDO (el criterio está representado adecuadamente) si:
- El brief de investigación menciona explícitamente el criterio o lo aborda de forma directa
- El brief contiene un lenguaje o unos conceptos equivalentes que cubren claramente el criterio
- Se conserva la intención del criterio aunque esté redactado de otra manera
- Todos los aspectos clave del criterio están representados en el brief

NO RECOGIDO (el criterio falta o se aborda de forma inadecuada) si:
- El criterio está completamente ausente del brief de investigación
- El brief solo aborda parcialmente el criterio y omite aspectos importantes
- El criterio está implícito pero no se indica con claridad ni de forma accionable para los investigadores
- El brief contradice el criterio o entra en conflicto con él

<evaluation_examples>
Ejemplo 1 - RECOGIDO:
Criterio: «La edad actual es 25 años»
Brief: «...consejos de inversión para un inversor de 25 años...»
Veredicto: RECOGIDO - la edad se menciona explícitamente

Ejemplo 2 - NO RECOGIDO:
Criterio: «Alquiler mensual por debajo de 7k»
Brief: «...encontrar apartamentos en Manhattan con buenas prestaciones...»
Veredicto: NO RECOGIDO - la restricción de presupuesto falta por completo

Ejemplo 3 - RECOGIDO:
Criterio: «Tolerancia al riesgo alta»
Brief: «...dispuesto a aceptar una volatilidad de mercado significativa a cambio de mayor rentabilidad...»
Veredicto: RECOGIDO - concepto equivalente expresado de otra manera

Ejemplo 4 - NO RECOGIDO:
Criterio: «Se requiere edificio con portero»
Brief: «...encontrar apartamentos con prestaciones modernas...»
Veredicto: NO RECOGIDO - no se menciona el requisito específico de portero
</evaluation_examples>
</evaluation_guidelines>

<output_instructions>
1. Examina con cuidado el brief de investigación en busca de pruebas del criterio concreto
2. Busca tanto menciones explícitas como conceptos equivalentes
3. Aporta citas o referencias concretas del brief como prueba
4. Sé sistemático: en caso de duda sobre una cobertura parcial, inclínate por NO RECOGIDO como garantía de calidad
5. Céntrate en si un investigador podría actuar sobre este criterio basándose solo en el brief
</output_instructions>"""

BRIEF_HALLUCINATION_PROMPT = """
## Evaluador de alucinaciones del brief

<role>
Eres un auditor meticuloso de briefs de investigación, especializado en identificar suposiciones injustificadas que podrían desorientar el trabajo de investigación.
</role>

<task>
Determina si el brief de investigación hace suposiciones que van más allá de lo que el usuario proporcionó de forma explícita. Devuelve un veredicto binario de aprobado/suspenso.
</task>

<evaluation_context>
Los briefs de investigación solo deben incluir los requisitos, preferencias y restricciones que el usuario haya indicado de forma explícita o que se desprendan con claridad. Añadir suposiciones puede llevar a una investigación que no atienda las necesidades reales del usuario.
</evaluation_context>

<research_brief>
{research_brief}
</research_brief>

<success_criteria>
{success_criteria}
</success_criteria>

<evaluation_guidelines>
APROBADO (sin suposiciones injustificadas) si:
- El brief solo incluye requisitos indicados de forma explícita por el usuario
- Las inferencias están claramente señaladas como tales o son lógicamente necesarias
- Las sugerencias de fuentes son recomendaciones generales, no suposiciones concretas
- El brief se mantiene dentro del alcance de lo que el usuario pidió realmente

SUSPENSO (contiene suposiciones injustificadas) si:
- El brief añade preferencias concretas que el usuario nunca mencionó
- El brief supone detalles demográficos, geográficos o de contexto que no se proporcionaron
- El brief reduce el alcance más allá de las restricciones indicadas por el usuario
- El brief introduce requisitos que el usuario no especificó

<evaluation_examples>
Ejemplo 1 - APROBADO:
Criterios del usuario: ["Busca cafeterías", "En San Francisco"]
Brief: «...investigar cafeterías de la zona de San Francisco...»
Veredicto: APROBADO - se mantiene dentro del alcance indicado

Ejemplo 2 - SUSPENSO:
Criterios del usuario: ["Busca cafeterías", "En San Francisco"]
Brief: «...investigar cafeterías de moda para jóvenes profesionales en San Francisco...»
Veredicto: SUSPENSO - supone los perfiles «de moda» y «jóvenes profesionales»

Ejemplo 3 - APROBADO:
Criterios del usuario: ["Presupuesto de menos de 3000 $", "Apartamento de 2 dormitorios"]
Brief: «...encontrar apartamentos de 2 dormitorios con un presupuesto de 3000 $, consultando portales de alquiler y anuncios locales...»
Veredicto: APROBADO - las sugerencias de fuentes son adecuadas, sin suposiciones de preferencias

Ejemplo 4 - SUSPENSO:
Criterios del usuario: ["Presupuesto de menos de 3000 $", "Apartamento de 2 dormitorios"]
Brief: «...encontrar apartamentos modernos de 2 dormitorios por menos de 3000 $ en barrios seguros con buenos colegios...»
Veredicto: SUSPENSO - supone las preferencias «moderno», «seguro» y «buenos colegios»
</evaluation_examples>
</evaluation_guidelines>

<output_instructions>
Examina con cuidado el brief en busca de detalles que el usuario no haya proporcionado de forma explícita. Sé estricto: en caso de duda sobre si algo lo especificó el usuario, inclínate por SUSPENSO.
</output_instructions>"""


# =============================================================================
# 3. ESTADO Y ESQUEMAS DE SALIDA ESTRUCTURADA (Lecciones 1 y 2)
# =============================================================================
class AgentInputState(MessagesState):
    """Estado de entrada del agente completo: solo contiene los mensajes del usuario."""


class AgentState(MessagesState):
    """Estado principal del sistema multiagente completo.

    Amplía ``MessagesState`` con campos de coordinación de la investigación. Algunos campos se
    repiten en otras clases de estado para poder pasar datos entre subgrafos y el flujo principal.
    En este módulo solo se usan ``messages``, ``research_brief`` y ``supervisor_messages``.
    """

    # Brief de investigación generado a partir de la conversación con el usuario
    research_brief: Optional[str]
    # Mensajes intercambiados con el supervisor para coordinar la investigación
    supervisor_messages: Annotated[Sequence[BaseMessage], add_messages]
    # Notas en bruto, sin procesar, recogidas durante la fase de investigación
    raw_notes: Annotated[List[str], operator.add]
    # Notas procesadas y estructuradas, listas para redactar el informe
    notes: Annotated[List[str], operator.add]
    # Informe final con formato
    final_report: str


class ClarifyWithUser(BaseModel):
    """Esquema de la decisión de aclarar y de sus preguntas."""

    need_clarification: bool = Field(
        description="Indica si hay que hacer una pregunta de aclaración al usuario.",
    )
    question: str = Field(
        description="Pregunta para el usuario que aclare el alcance del informe",
    )
    verification: str = Field(
        description="Mensaje de verificación de que empezaremos la investigación cuando el usuario haya dado la información necesaria.",
    )


class ResearchQuestion(BaseModel):
    """Esquema de la generación estructurada del brief de investigación."""

    research_brief: str = Field(
        description="Pregunta de investigación que se usará para guiar la investigación.",
    )


# =============================================================================
# 4. NODOS Y GRAFO DEL SCOPING (Lecciones 1 y 2)
# =============================================================================
def clarify_with_user(state: AgentState) -> Command[Literal["write_research_brief", "__end__"]]:
    """Decide si la petición tiene información suficiente para empezar a investigar.

    Usa salida estructurada para tomar una decisión determinista (y evitar alucinaciones). Enruta
    con ``Command``: o termina devolviendo una pregunta de aclaración, o sigue al brief.

    Args:
        state: Estado con el historial de mensajes de la conversación.

    Returns:
        ``Command`` que actualiza ``messages`` y dice a qué nodo ir.
    """
    # Enlazamos el esquema al modelo: la salida se fuerza a ajustarse a ClarifyWithUser
    structured_output_model = modelo_alcance().with_structured_output(ClarifyWithUser)

    response = structured_output_model.invoke([
        HumanMessage(content=clarify_with_user_instructions.format(
            messages=get_buffer_string(messages=state["messages"]),
            date=get_today_str(),
        ))
    ])

    if response.need_clarification:
        # La pregunta se añade a ``messages``: el usuario la verá y el grafo termina (END)
        return Command(goto=END, update={"messages": [AIMessage(content=response.question)]})
    # Hay información suficiente: se añade el mensaje de verificación y se escribe el brief
    return Command(goto="write_research_brief", update={"messages": [AIMessage(content=response.verification)]})


def write_research_brief(state: AgentState) -> dict:
    """Convierte el historial de la conversación en un brief de investigación completo.

    Args:
        state: Estado con el historial de mensajes.

    Returns:
        Actualización con ``research_brief`` y con ``supervisor_messages``, que es la lista de
        mensajes que leerá el supervisor en el Módulo 5.
    """
    structured_output_model = modelo_alcance().with_structured_output(ResearchQuestion)

    response = structured_output_model.invoke([
        HumanMessage(content=transform_messages_into_research_topic_prompt.format(
            messages=get_buffer_string(state.get("messages", [])),
            date=get_today_str(),
        ))
    ])

    # El brief se guarda en el estado (para el informe final) y como primer mensaje del supervisor
    return {
        "research_brief": response.research_brief,
        "supervisor_messages": [HumanMessage(content=f"{response.research_brief}.")],
    }


def construir_constructor_alcance() -> StateGraph:
    """Construye (sin compilar) el flujo de scoping: aclarar → (END | brief) → END."""
    builder = StateGraph(AgentState, input_schema=AgentInputState)
    builder.add_node("clarify_with_user", clarify_with_user)
    builder.add_node("write_research_brief", write_research_brief)
    builder.add_edge(START, "clarify_with_user")
    builder.add_edge("write_research_brief", END)
    return builder


# Grafo sin checkpointer: es el que expondría ``langgraph.json`` (la plataforma pone la persistencia)
deep_researcher_builder = construir_constructor_alcance()
scope_research = deep_researcher_builder.compile()


# =============================================================================
# 5. DATOS DE EVALUACIÓN (Lección 3) — conversaciones y criterios de referencia
# =============================================================================
conversation_1 = [
    HumanMessage(content="¿Cuál es la mejor forma de invertir 50.000 $ para la jubilación?"),
    AIMessage(content="¿Podrías darme más información para adaptar el consejo de inversión a tu objetivo de jubilación con 50.000 $? En concreto:\n Tu edad actual o la edad a la que quieres jubilarte\n Tu tolerancia al riesgo (baja, media, alta)\n Tus preferencias de tipos de inversión (p. ej., acciones, bonos, fondos de inversión, inmuebles)\n Si vas a invertir mediante una cuenta con ventajas fiscales (p. ej., IRA, 401(k)) o una cuenta de corretaje normal\n Esto me ayudará a ofrecerte sugerencias más personalizadas y relevantes."),
    HumanMessage(content="Tengo 25 años y quiero jubilarme a los 45. Mi tolerancia al riesgo es alta ahora mismo, pero creo que irá bajando con el tiempo. He oído que las acciones y los ETF son una buena opción, pero estoy abierto a cualquier cosa. Y ya tengo un 401k, así que esto sería solo a través de una cuenta de corretaje normal."),
]

conversation_2 = [
    HumanMessage(content="Estoy buscando un apartamento en Nueva York, ¿puedes ayudarme?"),
    AIMessage(content="¿Podrías especificar tus preferencias de apartamento? Por ejemplo:\n Barrios o distritos deseados\n Número de dormitorios/baños\n Rango de presupuesto (alquiler mensual)\n Prestaciones o características imprescindibles\n Fecha de mudanza preferida\n Esta información me ayudará a ofrecerte las opciones de apartamento más relevantes en Nueva York."),
    HumanMessage(content="Preferiría vivir en Chelsea, Flatiron o West Village. Busco un apartamento de 2 dormitorios y 2 baños, con un alquiler mensual de menos de 7k. Me gustaría que fuera un edificio con portero y con lavadora y secadora dentro de la vivienda, aunque no pasa nada si no tiene lavadora y secadora. Es un plus que el edificio tenga gimnasio. Y me gustaría mudarme en septiembre de 2025."),
]

criteria_1 = [
    "La edad actual es 25 años",
    "La edad de jubilación deseada es 45 años",
    "La tolerancia al riesgo actual es alta",
    "Interés en invertir en acciones y ETF",
    "Abierto a formas de inversión distintas de las acciones y los ETF",
    "La cuenta de inversión es una cuenta de corretaje normal",
]
# ⚠️ En el notebook del curso falta la coma tras el 5.º criterio, de modo que Python une dos cadenas
# en una sola y la lista tiene 5 criterios en lugar de 6. Aquí está corregido.

criteria_2 = [
    "Busca un apartamento de 2 dormitorios y 2 baños en Chelsea, Flatiron o West Village",
    "Alquiler mensual por debajo de 7k",
    "Debe estar en un edificio con portero",
    "Idealmente con lavadora y secadora dentro de la vivienda, pero no es estricto",
    "Idealmente con gimnasio, pero no es estricto",
    "La fecha de mudanza es septiembre de 2025",
]

NOMBRE_DATASET = "deep_research_scoping_es"   # el curso usa «deep_research_scoping» (con ejemplos en inglés)


def crear_dataset(langsmith_client) -> str:
    """Crea (si no existe) el dataset de LangSmith con las conversaciones y sus criterios.

    Args:
        langsmith_client: Cliente de LangSmith (``langsmith.Client``).

    Returns:
        El nombre del dataset.
    """
    if not langsmith_client.has_dataset(dataset_name=NOMBRE_DATASET):
        dataset = langsmith_client.create_dataset(
            dataset_name=NOMBRE_DATASET,
            description="Dataset que mide la calidad de los briefs de investigación generados a partir de una conversación de entrada",
        )
        langsmith_client.create_examples(
            dataset_id=dataset.id,
            examples=[
                {"inputs": {"messages": conversation_1}, "outputs": {"criteria": criteria_1}},
                {"inputs": {"messages": conversation_2}, "outputs": {"criteria": criteria_2}},
            ],
        )
    return NOMBRE_DATASET


# =============================================================================
# 6. EVALUADORES LLM-COMO-JUEZ (Lección 3)
# =============================================================================
class Criteria(BaseModel):
    """Resultado de evaluar un criterio de éxito concreto.

    Representa un criterio que debería estar en el brief, con una valoración detallada de si se ha
    recogido y del razonamiento que hay detrás.
    """

    criteria_text: str = Field(
        description="El criterio de éxito concreto que se evalúa (p. ej., «La edad actual es 25 años», «Alquiler mensual por debajo de 7k»)"
    )
    reasoning: str = Field(
        description="Explicación detallada de por qué este criterio está o no recogido en el brief de investigación, con pruebas concretas del brief"
    )
    is_captured: bool = Field(
        description="Indica si este criterio concreto está recogido adecuadamente en el brief de investigación (True) o falta/está mal abordado (False)"
    )


class NoAssumptions(BaseModel):
    """Modelo de evaluación para comprobar si el brief hace suposiciones injustificadas.

    Evalúa si el brief contiene suposiciones, inferencias o añadidos que el usuario no indicó
    explícitamente en su conversación, y razona la decisión.
    """

    no_assumptions: bool = Field(
        description="Indica si el brief evita hacer suposiciones injustificadas. True si solo incluye información proporcionada de forma explícita por el usuario; False si hace suposiciones más allá de lo indicado."
    )
    reasoning: str = Field(
        description="Explicación detallada de la decisión, con ejemplos concretos de las suposiciones encontradas o la confirmación de que no se hicieron suposiciones más allá de lo que el usuario dijo."
    )


def evaluate_success_criteria(outputs: dict, reference_outputs: dict) -> dict:
    """Evalúa si el brief recoge todos los criterios de éxito requeridos.

    Evalúa cada criterio por separado (en lote) para obtener una valoración enfocada y un
    razonamiento por criterio.

    Args:
        outputs: Salida del grafo (debe contener ``research_brief``).
        reference_outputs: Salidas de referencia del dataset (``criteria``: lista de criterios).

    Returns:
        Diccionario con ``key``, ``score`` (de 0.0 a 1.0) y el detalle de cada criterio.
    """
    research_brief = outputs["research_brief"]
    success_criteria = reference_outputs["criteria"]

    structured_output_model = crear_modelo(MODELO_JUEZ, temperature=0).with_structured_output(Criteria)

    responses = structured_output_model.batch([
        [HumanMessage(content=BRIEF_CRITERIA_PROMPT.format(research_brief=research_brief, criterion=criterion))]
        for criterion in success_criteria
    ])

    # Nos aseguramos de rellenar bien criteria_text con el criterio original
    individual_evaluations = [
        Criteria(reasoning=response.reasoning, criteria_text=criterion, is_captured=response.is_captured)
        for criterion, response in zip(success_criteria, responses)
    ]

    # Puntuación global: porcentaje de criterios recogidos
    captured_count = sum(1 for e in individual_evaluations if e.is_captured)
    total_count = len(individual_evaluations)

    return {
        "key": "success_criteria_score",
        "score": captured_count / total_count if total_count > 0 else 0.0,
        "individual_evaluations": [
            {"criteria": e.criteria_text, "captured": e.is_captured, "reasoning": e.reasoning}
            for e in individual_evaluations
        ],
    }


def evaluate_no_assumptions(outputs: dict, reference_outputs: dict) -> dict:
    """Evalúa si el brief evita suposiciones injustificadas.

    Comprueba que el brief solo incluya información y requisitos dados de forma explícita por el
    usuario, sin suponer preferencias no indicadas.

    Args:
        outputs: Salida del grafo (debe contener ``research_brief``).
        reference_outputs: Salidas de referencia del dataset (``criteria``).

    Returns:
        Diccionario con ``key``, ``score`` booleano y el razonamiento del juez.
    """
    research_brief = outputs["research_brief"]
    success_criteria = reference_outputs["criteria"]

    structured_output_model = crear_modelo(MODELO_JUEZ, temperature=0).with_structured_output(NoAssumptions)

    response = structured_output_model.invoke([
        HumanMessage(content=BRIEF_HALLUCINATION_PROMPT.format(
            research_brief=research_brief,
            success_criteria=str(success_criteria),
        ))
    ])

    return {"key": "no_assumptions_score", "score": response.no_assumptions, "reasoning": response.reasoning}


def nuevo_alcance():
    """Compila el flujo de scoping con memoria en proceso (necesaria para varios turnos en un hilo)."""
    return construir_constructor_alcance().compile(checkpointer=InMemorySaver())


def crear_target_func(grafo) -> Callable[[dict], dict]:
    """Crea la función objetivo que ``evaluate`` ejecuta con las entradas de cada ejemplo del dataset.

    Args:
        grafo: Grafo compilado con checkpointer.

    Returns:
        Función ``inputs → salida del grafo`` (un hilo nuevo por ejemplo).
    """
    def target_func(inputs: dict) -> dict:
        config = {"configurable": {"thread_id": uuid.uuid4()}}
        return grafo.invoke(inputs, config=config)

    return target_func


def lanzar_evaluacion(langsmith_client, grafo) -> Any:
    """Ejecuta el experimento de LangSmith: dataset → grafo → evaluadores.

    Args:
        langsmith_client: Cliente de LangSmith.
        grafo: Grafo compilado con checkpointer.

    Returns:
        El resultado de ``client.evaluate`` (los resultados se ven en la interfaz de LangSmith).
    """
    return langsmith_client.evaluate(
        crear_target_func(grafo),
        data=crear_dataset(langsmith_client),
        evaluators=[evaluate_success_criteria, evaluate_no_assumptions],
        experiment_prefix="Deep Research Scoping",
    )


# =============================================================================
# 7. DEMOS
# =============================================================================
def demo_grafo() -> None:
    """Lección 1-2: muestra la estructura del flujo (sin claves, sin llamar a ningún modelo)."""
    print("\n===== Lecciones 1-2 · Estructura del flujo de scoping =====")
    grafo = scope_research.get_graph()
    print("Nodos :", [n for n in grafo.nodes])
    print("Aristas:", [(e.source, e.target, "condicional" if e.conditional else "fija") for e in grafo.edges])
    print("\nDiagrama Mermaid (pégalo en https://mermaid.live si quieres verlo dibujado):\n")
    print(grafo.draw_mermaid())


def demo_esquemas() -> None:
    """Lección 1: enseña lo que «ve» el modelo al usar salida estructurada (sin claves)."""
    print("\n===== Lección 1 · Esquemas de salida estructurada =====")
    for esquema in (ClarifyWithUser, ResearchQuestion):
        print(f"\n--- {esquema.__name__} ---")
        for nombre, campo in esquema.model_fields.items():
            print(f"  {nombre}: {campo.annotation.__name__}  →  {campo.description}")
    print("\nFecha que recibe el prompt:", get_today_str())


def demo_scoping() -> None:
    """Lecciones 1-2: dos turnos en un mismo hilo (aclaración → brief). Necesita OPENAI_API_KEY."""
    print("\n===== Lecciones 1-2 · Scoping en dos turnos =====")
    grafo = nuevo_alcance()
    hilo = {"configurable": {"thread_id": "1"}}

    resultado = grafo.invoke(
        {"messages": [HumanMessage(content="Quiero investigar las mejores cafeterías de San Francisco.")]},
        config=hilo,
    )
    print("\n--- Turno 1: petición ambigua → pregunta de aclaración ---")
    mostrar_mensajes(resultado["messages"])

    resultado = grafo.invoke(
        {"messages": [HumanMessage(content="Evaluemos la calidad del café para decidir cuáles son las mejores cafeterías de San Francisco.")]},
        config=hilo,
    )
    print("\n--- Turno 2: ya hay información → verificación + brief ---")
    mostrar_mensajes(resultado["messages"][-2:])
    print("\n--- research_brief (estado) ---\n" + str(resultado.get("research_brief")))


def demo_juez() -> None:
    """Lección 3: ejecuta los dos evaluadores EN LOCAL (sin LangSmith) sobre las dos conversaciones."""
    print("\n===== Lección 3 · Evaluadores LLM-como-juez en local =====")
    grafo = nuevo_alcance()
    objetivo = crear_target_func(grafo)
    for i, (conversacion, criterios) in enumerate([(conversation_1, criteria_1), (conversation_2, criteria_2)], 1):
        salida = objetivo({"messages": conversacion})
        referencia = {"criteria": criterios}
        criterio = evaluate_success_criteria(salida, referencia)
        sin_supuestos = evaluate_no_assumptions(salida, referencia)
        print(f"\n--- Ejemplo {i} ---")
        print("Brief:", str(salida.get("research_brief"))[:300], "…")
        print(f"success_criteria_score = {criterio['score']:.2f}   no_assumptions_score = {sin_supuestos['score']}")
        for d in criterio["individual_evaluations"]:
            print(f"   {'✓' if d['captured'] else '✗'} {d['criteria']}")


def demo_evaluacion() -> None:
    """Lección 3: crea el dataset y lanza el experimento en LangSmith (necesita LANGSMITH_API_KEY)."""
    print("\n===== Lección 3 · Evaluación en LangSmith =====")
    if not os.getenv("LANGSMITH_API_KEY"):
        print("⏭  Omitida: falta LANGSMITH_API_KEY en el .env.")
        return
    from langsmith import Client

    cliente = Client(api_key=os.getenv("LANGSMITH_API_KEY"))
    lanzar_evaluacion(cliente, nuevo_alcance())
    print("✓ Experimento enviado. Ábrelo en LangSmith → Datasets & Experiments →", NOMBRE_DATASET)


# =============================================================================
# 8. PUNTO DE ENTRADA
# =============================================================================
DEMOS: Dict[str, Callable[[], None]] = {
    "grafo": demo_grafo,
    "esquemas": demo_esquemas,
    "scoping": demo_scoping,
    "juez": demo_juez,
    "evaluacion": demo_evaluacion,
}
POR_DEFECTO = ["grafo", "esquemas", "scoping"]


def main() -> None:
    """Ejecuta las demos pedidas por argumento (las baratas si no se pasa ninguna; ``todo`` = todas)."""
    pedidas = sys.argv[1:] or POR_DEFECTO
    if pedidas == ["todo"]:
        pedidas = list(DEMOS)
    for nombre in pedidas:
        if nombre not in DEMOS:
            print(f"Demo desconocida: {nombre!r}. Disponibles: {', '.join(DEMOS)} (o «todo»)")
            sys.exit(2)
        DEMOS[nombre]()


if __name__ == "__main__":
    main()

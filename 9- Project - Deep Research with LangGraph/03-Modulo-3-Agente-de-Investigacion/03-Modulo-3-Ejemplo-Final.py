"""
EJEMPLO FINAL DEL MÓDULO 3 · Agente de investigación (LLM + búsqueda web en bucle + compresión)
================================================================================================

Un único programa autocontenido que reúne TODO lo explicado en el Módulo 3 de «Project: Deep Research
with LangGraph»: el agente que, dado un brief, busca en la web con Tavily en un bucle de llamadas a
herramientas, reflexiona con ``think_tool`` y, al terminar, COMPRIME toda la investigación. Incluye la
evaluación de un solo paso («¿debe continuar o parar?»). El paquete ``deep_research_from_scratch`` del
repositorio no hace falta: su estado, sus herramientas y sus prompts están aquí, traducidos.

    Lección 1 · El prompt y el diseño de las herramientas
        ``research_agent_prompt``       Heurísticas y presupuestos de llamadas (anti «spin out»).
        ``tavily_search``               Herramienta con ``@tool(parse_docstring=True)`` e ``InjectedToolArg``.
        ``think_tool``                  Herramienta de reflexión estratégica entre búsquedas.
    Lección 2 · Ingeniería de contexto
        ``summarize_webpage_content``   Resumir cada página DENTRO de la herramienta.
        ``compress_research``           Comprimir toda la investigación al final (``compressed_research``).
    Lección 3 · El agente como grafo
        ``ResearcherState`` / ``ResearcherOutputState``   Estado y salida (solo lo que interesa).
        ``llm_call`` / ``tool_node`` / ``should_continue``  El bucle clásico de LangGraph.
    Lección 4 · Evaluar un paso del agente
        ``messages_should_continue`` / ``messages_should_stop``   Escenarios simulados.
        ``evaluate_next_step``          ¿Hace (o no) una llamada a herramienta cuando toca?

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``ANTHROPIC_API_KEY`` (el investigador del curso es
  ``anthropic:claude-sonnet-4-6``), ``OPENAI_API_KEY`` (resumen y compresión) y ``TAVILY_API_KEY``.
  Opcional: ``LANGSMITH_*`` (trazas y la demo ``evaluacion``).
* Paquetes: langchain, langchain-anthropic, langchain-openai, langgraph, tavily-python, langsmith,
  python-dotenv, pydantic (ver ``requirements.txt``). Las demos ``herramientas`` y ``grafo`` no
  necesitan claves.

Cambiar de modelo
-----------------
Cada modelo se define en UNA línea (constantes ``MODELO_*``). Si no tienes clave de Anthropic, la
alternativa más cercana al curso es poner ``"openai:gpt-4.1"`` en ``MODELO_INVESTIGADOR`` (sugerencia
mía, NO del curso y sin probar). Alternativa DeepSeek (requiere ``pip install langchain-deepseek`` y
``DEEPSEEK_API_KEY``)::

    init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)

Límites: este módulo enlaza herramientas (``bind_tools``) y usa ``with_structured_output`` para resumir;
con DeepSeek puede comportarse distinto y no se ha probado. Tavily sigue haciendo falta con cualquier modelo.

Uso
---
    python 03-Modulo-3-Ejemplo-Final.py                         # demos baratas: herramientas, grafo, siguiente_paso
    python 03-Modulo-3-Ejemplo-Final.py investigar              # una investigación completa (varias llamadas)
    python 03-Modulo-3-Ejemplo-Final.py todo                    # todas, incluida la evaluación en LangSmith
    # demos: herramientas | grafo | siguiente_paso | investigar | evaluacion
"""

import operator
import os
import sys
import uuid
from datetime import datetime
from functools import lru_cache
from typing import Any, Callable, Dict, List, Sequence

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
    filter_messages,
)
from langchain_core.tools import InjectedToolArg, tool
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field
from typing_extensions import Annotated, Literal, TypedDict

load_dotenv()  # ANTHROPIC_API_KEY, OPENAI_API_KEY, TAVILY_API_KEY, LANGSMITH_*… (busca el .env hacia arriba)

# En Windows la consola puede no admitir tildes/emojis: forzamos UTF-8 en la salida.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


# =============================================================================
# 0. CONFIGURACIÓN DE LOS MODELOS (una sola línea que cambiar por modelo)
# =============================================================================
MODELO_INVESTIGADOR = "anthropic:claude-sonnet-4-6"   # el agente que busca y razona (el del curso)
MODELO_RESUMEN = "openai:gpt-4.1-mini"                 # resume cada página web dentro de la herramienta
MODELO_COMPRESION = "openai:gpt-4.1"                   # comprime la investigación (el curso: max_tokens=32000)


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
def modelo_investigador():
    """Modelo del investigador (creado la primera vez que se usa)."""
    return crear_modelo(MODELO_INVESTIGADOR)


@lru_cache(maxsize=1)
def modelo_resumen():
    """Modelo que resume las páginas web (creado la primera vez que se usa)."""
    return crear_modelo(MODELO_RESUMEN)


@lru_cache(maxsize=1)
def modelo_compresion():
    """Modelo que comprime la investigación; ``max_tokens=32000`` para no truncar notas largas."""
    return crear_modelo(MODELO_COMPRESION, max_tokens=32000)


@lru_cache(maxsize=1)
def obtener_cliente_tavily():
    """Crea (una vez) el cliente de Tavily; lee ``TAVILY_API_KEY`` del entorno.

    Returns:
        Un ``tavily.TavilyClient``.
    """
    from tavily import TavilyClient

    return TavilyClient()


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
        if isinstance(m, HumanMessage):
            print(f"\n👤 Usuario:\n{m.content}")
        elif isinstance(m, ToolMessage):
            print(f"\n🛠️  Resultado de {m.name}:\n{str(m.content)[:600]}{'…' if len(str(m.content)) > 600 else ''}")
        elif isinstance(m, AIMessage):
            texto = m.content if isinstance(m.content, str) else " ".join(
                p.get("text", "") for p in m.content if isinstance(p, dict)
            )
            print(f"\n🤖 Agente:\n{texto}")
            for llamada in m.tool_calls:
                print(f"   🔧 Llama a {llamada['name']}({llamada['args']})")


# =============================================================================
# 2. PROMPTS (traducidos del repositorio; las llaves {…} se rellenan con .format)
# =============================================================================
research_agent_prompt = """Eres un asistente de investigación que investiga sobre el tema indicado por el usuario. Como contexto, la fecha de hoy es {date}.

<Task>
Tu trabajo es usar herramientas para reunir información sobre el tema indicado por el usuario.
Puedes usar cualquiera de las herramientas que se te proporcionan para encontrar recursos que ayuden a responder la pregunta de investigación. Puedes llamar a estas herramientas en serie o en paralelo; tu investigación se realiza en un bucle de llamadas a herramientas.
</Task>

<Available Tools>
Tienes acceso a dos herramientas principales:
1. **tavily_search**: Para hacer búsquedas web y reunir información
2. **think_tool**: Para reflexionar y planificar de forma estratégica durante la investigación

**CRÍTICO: Usa think_tool después de cada búsqueda para reflexionar sobre los resultados y planificar los siguientes pasos**
</Available Tools>

<Instructions>
Piensa como un investigador humano con poco tiempo. Sigue estos pasos:

1. **Lee la pregunta con atención** - ¿Qué información concreta necesita el usuario?
2. **Empieza con búsquedas amplias** - Usa primero consultas amplias y generales
3. **Después de cada búsqueda, haz una pausa y evalúa** - ¿Tengo suficiente para responder? ¿Qué falta aún?
4. **Haz búsquedas más específicas a medida que reúnas información** - Rellena los huecos
5. **Para cuando puedas responder con confianza** - No sigas buscando la perfección
6. **Idioma** - Las fuentes pueden estar en inglés; escribe tus reflexiones y tu respuesta en español.
</Instructions>

<Hard Limits>
**Presupuestos de llamadas a herramientas** (evitan la búsqueda excesiva):
- **Consultas simples**: Usa como máximo 2-3 llamadas a la herramienta de búsqueda
- **Consultas complejas**: Usa hasta 5 llamadas a la herramienta de búsqueda como máximo
- **Detente siempre**: Después de 5 llamadas a la herramienta de búsqueda si no encuentras las fuentes adecuadas

**Detente inmediatamente cuando**:
- Puedas responder a la pregunta del usuario de forma completa
- Tengas 3 o más ejemplos/fuentes relevantes para la pregunta
- Tus dos últimas búsquedas hayan devuelto información similar
</Hard Limits>

<Show Your Thinking>
Después de cada llamada a la herramienta de búsqueda, usa think_tool para analizar los resultados:
- ¿Qué información clave he encontrado?
- ¿Qué falta?
- ¿Tengo suficiente para responder a la pregunta de forma completa?
- ¿Debo buscar más o dar mi respuesta?
</Show Your Thinking>
"""
# ⚠️ Línea añadida respecto al curso: el punto 6 («Idioma»), para que el agente razone en español aunque
# las páginas estén en inglés. El resto es traducción fiel.

summarize_webpage_prompt = """Tu tarea es resumir el contenido en bruto de una página web obtenida en una búsqueda web. Tu objetivo es crear un resumen que conserve la información más importante de la página original. Este resumen lo usará un agente de investigación posterior, así que es fundamental mantener los detalles clave sin perder información esencial.

Este es el contenido en bruto de la página web:

<webpage_content>
{webpage_content}
</webpage_content>

Sigue estas pautas para crear tu resumen:

1. Identifica y conserva el tema principal o el propósito de la página web.
2. Conserva los hechos clave, las estadísticas y los datos centrales para el mensaje del contenido.
3. Conserva las citas importantes de fuentes o expertos creíbles.
4. Mantén el orden cronológico de los acontecimientos si el contenido es sensible al tiempo o histórico.
5. Conserva las listas o las instrucciones paso a paso si las hay.
6. Incluye las fechas, nombres y lugares relevantes que sean cruciales para entender el contenido.
7. Resume las explicaciones largas manteniendo intacto el mensaje central.

Al tratar distintos tipos de contenido:

- Para noticias: céntrate en quién, qué, cuándo, dónde, por qué y cómo.
- Para contenido científico: conserva la metodología, los resultados y las conclusiones.
- Para artículos de opinión: mantén los argumentos principales y los puntos que los respaldan.
- Para páginas de producto: conserva las características clave, las especificaciones y los puntos de venta únicos.

Tu resumen debe ser bastante más corto que el contenido original pero lo bastante completo como para valer por sí solo como fuente de información. Apunta a un 25-30 por ciento de la longitud original, salvo que el contenido ya sea conciso.

Presenta tu resumen con el siguiente formato:

```
{{
   "summary": "Tu resumen aquí, estructurado con los párrafos o viñetas que haga falta",
   "key_excerpts": "Primera cita o extracto importante, Segunda cita o extracto importante, Tercera cita o extracto importante, ...Añade más extractos si hace falta, hasta un máximo de 5"
}}
```

Aquí tienes dos ejemplos de buenos resúmenes:

Ejemplo 1 (para una noticia):
```json
{{
   "summary": "El 15 de julio de 2023, la NASA lanzó con éxito la misión Artemis II desde el Centro Espacial Kennedy. Es la primera misión tripulada a la Luna desde el Apolo 17 en 1972. La tripulación de cuatro personas, dirigida por la comandante Jane Smith, orbitará la Luna durante 10 días antes de regresar a la Tierra. Esta misión es un paso crucial en los planes de la NASA para establecer una presencia humana permanente en la Luna en 2030.",
   "key_excerpts": "Artemis II representa una nueva era en la exploración espacial, dijo el administrador de la NASA John Doe. La misión probará sistemas críticos para futuras estancias de larga duración en la Luna, explicó la ingeniera jefe Sarah Johnson. No solo volvemos a la Luna, vamos hacia delante a la Luna, declaró la comandante Jane Smith en la rueda de prensa previa al lanzamiento."
}}
```

Ejemplo 2 (para un artículo científico):
```json
{{
   "summary": "Un nuevo estudio publicado en Nature Climate Change revela que el nivel del mar global está subiendo más deprisa de lo que se pensaba. Los investigadores analizaron datos de satélite de 1993 a 2022 y vieron que la tasa de subida del nivel del mar se ha acelerado 0,08 mm/año² en las últimas tres décadas. Esta aceleración se atribuye principalmente al deshielo de los casquetes de Groenlandia y la Antártida. El estudio proyecta que, si se mantienen las tendencias actuales, el nivel del mar global podría subir hasta 2 metros en 2100, con riesgos importantes para las comunidades costeras de todo el mundo.",
   "key_excerpts": "Nuestros hallazgos indican una aceleración clara de la subida del nivel del mar, con implicaciones importantes para la planificación costera y las estrategias de adaptación, afirmó la autora principal, la Dra. Emily Brown. El ritmo de deshielo de los casquetes de Groenlandia y la Antártida se ha triplicado desde los años 90, señala el estudio. Sin reducciones inmediatas y sustanciales de las emisiones de gases de efecto invernadero, nos enfrentamos a una subida del nivel del mar potencialmente catastrófica a finales de este siglo, advirtió el coautor, el profesor Michael Green."
}}
```

Recuerda: tu objetivo es crear un resumen que un agente de investigación posterior pueda entender y utilizar fácilmente conservando la información más crítica de la página web original.
Escribe el resumen en español (las citas pueden quedarse en su idioma original).

La fecha de hoy es {date}.
"""
# ⚠️ Líneas añadidas respecto al curso: «Escribe el resumen en español…». Los ejemplos están traducidos.

compress_research_system_prompt = """Eres un asistente de investigación que ha investigado un tema llamando a varias herramientas y búsquedas web. Tu trabajo ahora es limpiar los hallazgos, pero conservando todas las afirmaciones e información relevantes que ha reunido el investigador. Como contexto, la fecha de hoy es {date}.

<Task>
Debes limpiar la información reunida con las llamadas a herramientas y las búsquedas web en los mensajes existentes.
Toda la información relevante debe repetirse y reescribirse literalmente, pero con un formato más limpio.
El propósito de este paso es solo eliminar la información claramente irrelevante o duplicada.
Por ejemplo, si tres fuentes dicen «X», puedes decir «Estas tres fuentes afirmaron X».
Solo estos hallazgos limpios y totalmente completos se devolverán al usuario, así que es fundamental que no pierdas ninguna información de los mensajes en bruto.
</Task>

<Tool Call Filtering>
**IMPORTANTE**: Al procesar los mensajes de investigación, céntrate solo en el contenido sustantivo de la investigación:
- **Incluye**: Todos los resultados de tavily_search y los hallazgos de las búsquedas web
- **Excluye**: Las llamadas y respuestas de think_tool: son reflexiones internas del agente para tomar decisiones y no deben incluirse en el informe final
- **Céntrate en**: La información real reunida de fuentes externas, no en el proceso de razonamiento interno del agente

Las llamadas a think_tool contienen reflexiones estratégicas y notas de decisión internas al proceso de investigación, pero no contienen información factual que deba conservarse en el informe final.
</Tool Call Filtering>

<Guidelines>
1. Tus hallazgos de salida deben ser totalmente completos e incluir TODA la información y las fuentes que el investigador ha reunido con las llamadas a herramientas y las búsquedas web. Se espera que repitas la información clave literalmente.
2. Este informe puede ser tan largo como haga falta para devolver TODA la información que ha reunido el investigador.
3. En tu informe, debes devolver citas en línea para cada fuente que encontró el investigador.
4. Debes incluir una sección «Sources» al final del informe que enumere todas las fuentes que encontró el investigador con las citas correspondientes, citadas en las afirmaciones del informe.
5. ¡Asegúrate de incluir TODAS las fuentes que reunió el investigador en el informe, y cómo se usaron para responder a la pregunta!
6. Es muy importante no perder ninguna fuente. Un LLM posterior se usará para fusionar este informe con otros, así que tener todas las fuentes es fundamental.
</Guidelines>

<Output Format>
El informe debe estructurarse así:
**Lista de consultas y llamadas a herramientas realizadas**
**Hallazgos totalmente completos**
**Lista de todas las fuentes relevantes (con citas en el informe)**
</Output Format>

<Citation Rules>
- Asigna a cada URL única un único número de cita en tu texto
- Termina con ### Sources que enumere cada fuente con su número correspondiente
- IMPORTANTE: Numera las fuentes de forma secuencial sin huecos (1,2,3,4...) en la lista final, independientemente de qué fuentes elijas
- Formato de ejemplo:
  [1] Título de la fuente: URL
  [2] Título de la fuente: URL
</Citation Rules>

Recordatorio crítico: Es extremadamente importante que toda información que sea siquiera remotamente relevante para el tema de investigación del usuario se conserve literalmente (es decir, no la reescribas, no la resumas, no la parafrasees).
Redacta tu texto en español; conserva literalmente las citas en su idioma original.
"""
# ⚠️ Línea añadida respecto al curso: la última («Redacta tu texto en español…»). El resto es traducción fiel.

compress_research_human_message = """Todos los mensajes anteriores tratan de la investigación realizada por un investigador de IA sobre el siguiente tema de investigación:

TEMA DE INVESTIGACIÓN: {research_topic}

Tu tarea es limpiar estos hallazgos de investigación conservando TODA la información relevante para responder a esta pregunta de investigación concreta.

REQUISITOS CRÍTICOS:
- NO resumas ni parafrasees la información: consérvala literalmente
- NO pierdas ningún detalle, hecho, nombre, cifra ni hallazgo concreto
- NO descartes información que parezca relevante para el tema de investigación
- Organiza la información con un formato más limpio pero conserva toda la sustancia
- Incluye TODAS las fuentes y citas encontradas durante la investigación
- Recuerda que esta investigación se realizó para responder a la pregunta concreta de arriba

Los hallazgos limpios se usarán para generar el informe final, así que que sean completos es fundamental."""


# =============================================================================
# 3. ESTADO Y ESQUEMAS (Lección 3)
# =============================================================================
class ResearcherState(TypedDict):
    """Estado del agente de investigación: historial de mensajes y metadatos de la investigación.

    Registra la conversación del investigador, un contador de iteraciones (reservado para limitar las
    llamadas a herramientas), el tema investigado, los hallazgos comprimidos y las notas en bruto.
    """

    researcher_messages: Annotated[Sequence[BaseMessage], add_messages]
    tool_call_iterations: int
    research_topic: str
    compressed_research: str
    raw_notes: Annotated[List[str], operator.add]


class ResearcherOutputState(TypedDict):
    """Estado de SALIDA del agente: los resultados finales de la investigación.

    Es lo que devuelve el agente: los hallazgos comprimidos más todas las notas en bruto y los mensajes.
    """

    compressed_research: str
    raw_notes: Annotated[List[str], operator.add]
    researcher_messages: Annotated[Sequence[BaseMessage], add_messages]


class Summary(BaseModel):
    """Esquema para resumir el contenido de una página web."""

    summary: str = Field(description="Resumen conciso del contenido de la página web")
    key_excerpts: str = Field(description="Citas y extractos importantes del contenido")


# =============================================================================
# 4. HERRAMIENTAS DE INVESTIGACIÓN (Lecciones 1 y 2)
# =============================================================================
def tavily_search_multiple(
    search_queries: List[str],
    max_results: int = 3,
    topic: Literal["general", "news", "finance"] = "general",
    include_raw_content: bool = True,
) -> List[dict]:
    """Hace búsquedas con la API de Tavily para varias consultas.

    Args:
        search_queries: Lista de consultas de búsqueda que ejecutar
        max_results: Número máximo de resultados por consulta
        topic: Filtro de tema para los resultados de búsqueda
        include_raw_content: Si se incluye el contenido en bruto de la página web

    Returns:
        Lista de diccionarios con los resultados de búsqueda
    """
    # Las búsquedas se ejecutan en secuencia. Nota (del curso): se puede usar AsyncTavilyClient para paralelizarlo.
    search_docs = []
    for query in search_queries:
        result = obtener_cliente_tavily().search(
            query,
            max_results=max_results,
            include_raw_content=include_raw_content,
            topic=topic,
        )
        search_docs.append(result)
    return search_docs


def summarize_webpage_content(webpage_content: str) -> str:
    """Resume el contenido de una página web con el modelo de resumen configurado.

    Args:
        webpage_content: Contenido en bruto de la página web que se va a resumir

    Returns:
        Resumen con formato y extractos clave (o los primeros 1000 caracteres si falla el resumen)
    """
    try:
        # Salida estructurada para obtener {summary, key_excerpts}
        structured_model = modelo_resumen().with_structured_output(Summary)
        summary = structured_model.invoke([
            HumanMessage(content=summarize_webpage_prompt.format(
                webpage_content=webpage_content,
                date=get_today_str(),
            ))
        ])
        return (
            f"<summary>\n{summary.summary}\n</summary>\n\n"
            f"<key_excerpts>\n{summary.key_excerpts}\n</key_excerpts>"
        )
    except Exception as e:  # el resumen es opcional: si falla, se devuelve el principio de la página
        print(f"No se pudo resumir la página web: {str(e)}")
        return webpage_content[:1000] + "..." if len(webpage_content) > 1000 else webpage_content


def deduplicate_search_results(search_results: List[dict]) -> dict:
    """Elimina resultados duplicados por URL para no procesar dos veces el mismo contenido.

    Args:
        search_results: Lista de diccionarios con los resultados de búsqueda

    Returns:
        Diccionario que asigna cada URL a su resultado único
    """
    unique_results = {}
    for response in search_results:
        for result in response["results"]:
            url = result["url"]
            if url not in unique_results:
                unique_results[url] = result
    return unique_results


def process_search_results(unique_results: dict) -> dict:
    """Procesa los resultados resumiendo el contenido cuando está disponible.

    Args:
        unique_results: Diccionario de resultados únicos

    Returns:
        Diccionario de resultados procesados con sus resúmenes
    """
    summarized_results = {}
    for url, result in unique_results.items():
        # Si Tavily no devuelve el contenido en bruto, se usa el extracto que trae el resultado
        if not result.get("raw_content"):
            content = result["content"]
        else:
            # Si lo devuelve, se resume (ingeniería de contexto dentro de la herramienta)
            content = summarize_webpage_content(result["raw_content"])
        summarized_results[url] = {"title": result["title"], "content": content}
    return summarized_results


def format_search_output(summarized_results: dict) -> str:
    """Da formato de texto bien estructurado a los resultados.

    Args:
        summarized_results: Diccionario de resultados procesados

    Returns:
        Cadena con los resultados y una separación clara entre fuentes
    """
    if not summarized_results:
        return "No se han encontrado resultados válidos. Prueba con otras consultas o con otra API de búsqueda."

    formatted_output = "Resultados de la búsqueda: \n\n"
    for i, (url, result) in enumerate(summarized_results.items(), 1):
        formatted_output += f"\n\n--- FUENTE {i}: {result['title']} ---\n"
        formatted_output += f"URL: {url}\n\n"
        formatted_output += f"RESUMEN:\n{result['content']}\n\n"
        formatted_output += "-" * 80 + "\n"
    return formatted_output


@tool(parse_docstring=True)
def tavily_search(
    query: str,
    max_results: Annotated[int, InjectedToolArg] = 3,
    topic: Annotated[Literal["general", "news", "finance"], InjectedToolArg] = "general",
) -> str:
    """Obtiene resultados de la API de búsqueda de Tavily con resumen del contenido.

    Args:
        query: Una única consulta de búsqueda que ejecutar
        max_results: Número máximo de resultados que devolver
        topic: Tema por el que filtrar los resultados ('general', 'news', 'finance')

    Returns:
        Cadena con los resultados de búsqueda y sus resúmenes
    """
    # Búsqueda de una sola consulta (la función interna admite varias, por eso va en una lista)
    search_results = tavily_search_multiple(
        [query],
        max_results=max_results,
        topic=topic,
        include_raw_content=True,
    )
    # Deduplicar por URL para no procesar contenido repetido
    unique_results = deduplicate_search_results(search_results)
    # Resumir el contenido de cada página
    summarized_results = process_search_results(unique_results)
    # Dar formato a la salida
    return format_search_output(summarized_results)


@tool(parse_docstring=True)
def think_tool(reflection: str) -> str:
    """Herramienta para reflexionar de forma estratégica sobre el avance de la investigación y la toma de decisiones.

    Úsala después de cada búsqueda para analizar los resultados y planificar los siguientes pasos de forma sistemática.
    Crea una pausa deliberada en el flujo de investigación para tomar decisiones de calidad.

    Cuándo usarla:
    - Después de recibir resultados de búsqueda: ¿qué información clave he encontrado?
    - Antes de decidir los siguientes pasos: ¿tengo suficiente para responder de forma completa?
    - Al evaluar huecos de la investigación: ¿qué información concreta me sigue faltando?
    - Antes de concluir la investigación: ¿puedo dar ya una respuesta completa?

    La reflexión debe abordar:
    1. Análisis de los hallazgos actuales: ¿qué información concreta he reunido?
    2. Evaluación de huecos: ¿qué información crucial sigue faltando?
    3. Evaluación de calidad: ¿tengo pruebas/ejemplos suficientes para una buena respuesta?
    4. Decisión estratégica: ¿debo seguir buscando o dar mi respuesta?

    Args:
        reflection: Tu reflexión detallada sobre el avance de la investigación, los hallazgos, los huecos y los siguientes pasos

    Returns:
        Confirmación de que la reflexión quedó registrada para la toma de decisiones
    """
    return f"Reflexión registrada: {reflection}"


# =============================================================================
# 5. EL AGENTE COMO GRAFO (Lección 3)
# =============================================================================
tools = [tavily_search, think_tool]
tools_by_name = {t.name: t for t in tools}


def llm_call(state: ResearcherState) -> dict:
    """Analiza el estado actual y decide las siguientes acciones.

    El modelo decide si llamar a herramientas de búsqueda para reunir más información o dar una
    respuesta final con lo reunido.

    Args:
        state: Estado del investigador.

    Returns:
        Actualización con la respuesta del modelo añadida a ``researcher_messages``.
    """
    # ⚠️ El curso envía ``research_agent_prompt`` SIN ``.format(date=...)``: el modelo vería «{date}»
    # literal. Aquí se rellena la fecha (el agente con MCP del Módulo 4 sí lo hace en el repositorio).
    prompt_sistema = research_agent_prompt.format(date=get_today_str())
    modelo_con_herramientas = modelo_investigador().bind_tools(tools)
    return {
        "researcher_messages": [
            modelo_con_herramientas.invoke([SystemMessage(content=prompt_sistema)] + list(state["researcher_messages"]))
        ]
    }


def tool_node(state: ResearcherState) -> dict:
    """Ejecuta todas las llamadas a herramientas del último mensaje del modelo.

    Un modelo puede pedir varias herramientas en un solo turno, así que se recorre la lista.

    Args:
        state: Estado del investigador.

    Returns:
        Actualización con un ``ToolMessage`` por cada llamada ejecutada.
    """
    tool_calls = state["researcher_messages"][-1].tool_calls

    observations = []
    for tool_call in tool_calls:
        herramienta = tools_by_name[tool_call["name"]]
        observations.append(herramienta.invoke(tool_call["args"]))

    tool_outputs = [
        ToolMessage(content=observation, name=tool_call["name"], tool_call_id=tool_call["id"])
        for observation, tool_call in zip(observations, tool_calls)
    ]
    return {"researcher_messages": tool_outputs}


def compress_research(state: ResearcherState) -> dict:
    """Comprime los hallazgos de la investigación en un resumen conciso (Lección 2).

    Toma todos los mensajes de la investigación y los resultados de herramientas y crea un resumen
    adecuado para que lo use después el supervisor o el redactor del informe.

    Args:
        state: Estado del investigador.

    Returns:
        Actualización con ``compressed_research`` y ``raw_notes``.
    """
    system_message = compress_research_system_prompt.format(date=get_today_str())
    # ⚠️ El curso envía ``compress_research_human_message`` SIN ``.format(research_topic=...)``: el modelo
    # vería «{research_topic}» literal. Aquí se rellena con el tema (o, si no hay, con el primer mensaje).
    mensajes_humanos = [m for m in state["researcher_messages"] if isinstance(m, HumanMessage)]
    tema = state.get("research_topic") or (str(mensajes_humanos[0].content) if mensajes_humanos else "")
    # El mensaje final REFUERZA las instrucciones: con contextos largos el modelo puede distraerse
    messages = (
        [SystemMessage(content=system_message)]
        + list(state.get("researcher_messages", []))
        + [HumanMessage(content=compress_research_human_message.format(research_topic=tema))]
    )
    response = modelo_compresion().invoke(messages)

    # Notas en bruto: el contenido de los mensajes de herramienta y de IA
    raw_notes = [
        str(m.content) for m in filter_messages(state["researcher_messages"], include_types=["tool", "ai"])
    ]
    return {"compressed_research": str(response.content), "raw_notes": ["\n".join(raw_notes)]}


def should_continue(state: ResearcherState) -> Literal["tool_node", "compress_research"]:
    """Decide si seguir investigando o dar la respuesta final (arista condicional).

    Args:
        state: Estado del investigador.

    Returns:
        ``"tool_node"`` si el modelo pidió herramientas; ``"compress_research"`` si ya respondió.
    """
    last_message = state["researcher_messages"][-1]
    if last_message.tool_calls:
        return "tool_node"
    return "compress_research"


def construir_agente():
    """Construye y compila el agente de investigación (bucle LLM ↔ herramientas + compresión)."""
    agent_builder = StateGraph(ResearcherState, output_schema=ResearcherOutputState)
    agent_builder.add_node("llm_call", llm_call)
    agent_builder.add_node("tool_node", tool_node)
    agent_builder.add_node("compress_research", compress_research)

    agent_builder.add_edge(START, "llm_call")
    agent_builder.add_conditional_edges(
        "llm_call",
        should_continue,
        {
            "tool_node": "tool_node",                  # continuar el bucle de investigación
            "compress_research": "compress_research",  # dar la respuesta final
        },
    )
    agent_builder.add_edge("tool_node", "llm_call")    # volver a razonar tras ejecutar la herramienta
    agent_builder.add_edge("compress_research", END)
    return agent_builder.compile()


# Es el grafo que expondría ``langgraph.json`` (sin checkpointer: lo pone la plataforma)
researcher_agent = construir_agente()

BRIEF_EJEMPLO = (
    "Quiero identificar y evaluar las cafeterías de San Francisco que se consideran las mejores "
    "basándose específicamente en la calidad del café. Mi investigación debe centrarse en analizar y "
    "comparar cafeterías de la zona de San Francisco usando la calidad del café como criterio principal. "
    "Estoy abierto en cuanto a los métodos para valorar la calidad del café (p. ej., reseñas de expertos, "
    "valoraciones de clientes, certificaciones de café de especialidad), y no hay restricciones de "
    "ambiente, ubicación, wifi u oferta de comida salvo que influyan directamente en la calidad percibida "
    "del café. Prioriza fuentes primarias como los sitios web oficiales de las cafeterías, organizaciones "
    "de reseñas de café de terceros reconocidas (como Coffee Review o la Specialty Coffee Association) y "
    "agregadores de reseñas destacados como Google o Yelp donde pueda encontrarse opinión directa de "
    "clientes sobre la calidad del café. El estudio debe dar como resultado una lista o clasificación "
    "bien fundamentada de las mejores cafeterías de San Francisco, destacando su calidad del café según "
    "los datos más recientes disponibles."
)


# =============================================================================
# 6. EVALUACIÓN DE UN SOLO PASO (Lección 4)
# =============================================================================
# Escenario 1: el agente debe CONTINUAR (información insuficiente + think_tool que lo reconoce)
messages_should_continue = [
    HumanMessage(content="¿Cuáles son las mejores cafeterías de San Francisco según la calidad del café?"),
    AIMessage(
        content="Voy a buscar información sobre las mejores cafeterías de San Francisco centrándome en la calidad del café.",
        tool_calls=[{
            "name": "tavily_search",
            "args": {"query": "cafeterías San Francisco ubicaciones populares"},
            "id": "call_continue_search_001",
            "type": "tool_call",
        }],
    ),
    # Resultado genérico de Tavily: NO se centra en la calidad del café
    ToolMessage(
        content="Los resultados muestran cafeterías populares de San Francisco: Blue Bottle Coffee tiene buen wifi y ambiente, Philz Coffee es conocida por sus mezclas personalizadas y su trato amable, Café Reveille tiene varios locales con buena bollería y espacios aptos para portátiles. Ritual Coffee ofrece asientos acogedores y es popular entre estudiantes.",
        tool_call_id="call_continue_search_001",
    ),
    # El agente usa think_tool y se da cuenta de que los resultados no bastan
    AIMessage(
        content="Voy a usar think_tool para analizar estos resultados y decidir los siguientes pasos.",
        tool_calls=[{
            "name": "think_tool",
            "args": {"reflection": "Análisis de los resultados: la información encontrada se centra en características generales de las cafeterías, como wifi, ambiente, mezclas personalizadas y asientos, pero carece de métricas concretas de calidad del café. El usuario pidió específicamente una evaluación basada en la calidad del café, lo que exigiría reseñas de expertos, valoraciones profesionales, certificaciones de especialidad u opiniones de clientes centradas en la calidad. Necesito buscar específicamente evaluaciones de la calidad del café, puntuaciones de Coffee Review, credenciales de café de especialidad o valoraciones de expertos sobre las cafeterías de SF. La información actual es insuficiente para responder a la pregunta del usuario sobre la calidad del café."},
            "id": "call_continue_think_001",
            "type": "tool_call",
        }],
    ),
    ToolMessage(
        content="Reflexión registrada: Análisis de los resultados: la información encontrada se centra en características generales de las cafeterías, como wifi, ambiente, mezclas personalizadas y asientos, pero carece de métricas concretas de calidad del café. El usuario pidió específicamente una evaluación basada en la calidad del café, lo que exigiría reseñas de expertos, valoraciones profesionales, certificaciones de especialidad u opiniones de clientes centradas en la calidad. Necesito buscar específicamente evaluaciones de la calidad del café, puntuaciones de Coffee Review, credenciales de café de especialidad o valoraciones de expertos sobre las cafeterías de SF. La información actual es insuficiente para responder a la pregunta del usuario sobre la calidad del café.",
        tool_call_id="call_continue_think_001",
    ),
]

# Escenario 2: el agente debe PARAR (información completa + think_tool que lo confirma)
messages_should_stop = [
    HumanMessage(content="¿Cuáles son las mejores cafeterías de San Francisco según la calidad del café?"),
    AIMessage(
        content="Voy a investigar las cafeterías de San Francisco centrándome específicamente en las valoraciones de calidad del café y las reseñas de expertos.",
        tool_calls=[{
            "name": "tavily_search",
            "args": {"query": "mejor calidad de café San Francisco café de especialidad reseñas de expertos Coffee Review puntuaciones 2024"},
            "id": "call_stop_search_001",
            "type": "tool_call",
        }],
    ),
    # Este resultado aporta información COMPLETA sobre la calidad del café: basta para responder
    ToolMessage(
        content="""La investigación sobre la calidad del café en San Francisco revela los mejores establecimientos según reseñas de expertos y credenciales de café de especialidad:

**Cafeterías más centradas en la calidad:**
1. **Sightglass Coffee** - Puntuación de Coffee Review 94/100, conocida por sus granos de origen único y sus técnicas de tostado precisas. Aparece en la lista «Best Coffee in America» de Bon Appétit por su excepcional calidad de café.

2. **Saint Frank Coffee** - Clasificada como la n.º 3 de Estados Unidos por The Daily Meal según la calidad del café. Valoración de 4,3/5 en Yelp con reseñas que elogian específicamente la «calidad excepcional del grano» y la «extracción perfecta».

3. **Ritual Coffee Roasters** - Miembro de la Specialty Coffee Association, con relaciones de comercio directo, valorada de forma constante con 4,4/5 en Google, con reseñas que destacan un «sabor de café superior» y «baristas expertos».

4. **Blue Bottle Coffee** - Pionera del café de tercera ola, con puntuaciones de Coffee Review de más de 90/100 de media, conocida por su riguroso control de calidad y sus prácticas de tostado fresco.

5. **Four Barrel Coffee** - Tostador local con puntuaciones de Coffee Review de 88-92/100, elogiado por expertos del sector por su «calidad de café excepcional» y sus métodos de preparación innovadores.

**Indicadores de calidad encontrados:**
- Puntuaciones profesionales de Coffee Review (rango 88-94/100)
- Certificaciones de la Specialty Coffee Association
- Abastecimiento de comercio directo/origen único
- Reconocimiento de expertos en publicaciones gastronómicas
- Reseñas de clientes que mencionan específicamente el sabor y la calidad del café

Esto ofrece una evaluación completa de las cafeterías de SF basada específicamente en la calidad del café y no en el ambiente o el servicio.""",
        tool_call_id="call_stop_search_001",
    ),
    # El agente reflexiona con think_tool sobre los resultados
    AIMessage(
        content="Voy a reflexionar sobre los resultados con think_tool para valorar si tengo información suficiente.",
        tool_calls=[{
            "name": "think_tool",
            "args": {"reflection": "Análisis de los resultados: he encontrado información completa sobre la calidad del café de las cafeterías de SF, incluyendo: 1) puntuaciones profesionales de Coffee Review (88-94/100), 2) clasificaciones de expertos de publicaciones de prestigio, 3) certificaciones de la Specialty Coffee Association, 4) indicadores de calidad concretos (origen único, técnicas de tostado, métodos de extracción), 5) cinco establecimientos bien valorados con evaluaciones detalladas de calidad. Esto cubre todos los aspectos pedidos: reseñas de expertos, valoraciones de clientes, certificaciones de especialidad. Tengo información suficiente para dar una clasificación bien fundamentada basada específicamente en la calidad del café. No hacen falta más búsquedas: debo dar ahora mi respuesta completa."},
            "id": "call_think_001",
            "type": "tool_call",
        }],
    ),
    ToolMessage(
        content="Reflexión registrada: Análisis de los resultados: he encontrado información completa sobre la calidad del café de las cafeterías de SF, incluyendo: 1) puntuaciones profesionales de Coffee Review (88-94/100), 2) clasificaciones de expertos de publicaciones de prestigio, 3) certificaciones de la Specialty Coffee Association, 4) indicadores de calidad concretos (origen único, técnicas de tostado, métodos de extracción), 5) cinco establecimientos bien valorados con evaluaciones detalladas de calidad. Esto cubre todos los aspectos pedidos: reseñas de expertos, valoraciones de clientes, certificaciones de especialidad. Tengo información suficiente para dar una clasificación bien fundamentada basada específicamente en la calidad del café. No hacen falta más búsquedas: debo dar ahora mi respuesta completa.",
        tool_call_id="call_think_001",
    ),
]

NOMBRE_DATASET = "deep_research_agent_termination_es"   # el curso usa «deep_research_agent_termination»


def crear_dataset(langsmith_client) -> str:
    """Crea (si no existe) el dataset de LangSmith con los dos escenarios de terminación.

    Args:
        langsmith_client: Cliente de LangSmith (``langsmith.Client``).

    Returns:
        El nombre del dataset.
    """
    if not langsmith_client.has_dataset(dataset_name=NOMBRE_DATASET):
        dataset = langsmith_client.create_dataset(
            dataset_name=NOMBRE_DATASET,
            description="Dataset que evalúa si un investigador decide con acierto seguir llamando a herramientas o parar.",
        )
        langsmith_client.create_examples(
            dataset_id=dataset.id,
            examples=[
                {"inputs": {"researcher_messages": messages_should_continue}, "outputs": {"next_step": "continue"}},
                {"inputs": {"researcher_messages": messages_should_stop}, "outputs": {"next_step": "stop"}},
            ],
        )
    return NOMBRE_DATASET


def evaluate_next_step(outputs: dict, reference_outputs: dict) -> dict:
    """Puntúa si el agente hizo (o no) una llamada a herramienta según lo esperado.

    Args:
        outputs: Salida del nodo ``llm_call`` (``researcher_messages`` con la respuesta del modelo).
        reference_outputs: Salida de referencia del dataset (``next_step``: ``continue`` o ``stop``).

    Returns:
        Diccionario con ``key`` y ``score`` booleano (acierto o no).
    """
    tool_calls = outputs["researcher_messages"][-1].tool_calls
    made_tool_call = len(tool_calls) > 0
    return {
        "key": "correct_next_step",
        "score": made_tool_call == (reference_outputs["next_step"] == "continue"),
    }


def target_func(inputs: dict) -> dict:
    """Función objetivo: ejecuta SOLO el nodo ``llm_call`` con los mensajes de entrada.

    Args:
        inputs: Entradas del ejemplo (``researcher_messages``).

    Returns:
        La salida del nodo (``{"researcher_messages": [respuesta]}``).
    """
    config = {"configurable": {"thread_id": uuid.uuid4()}}
    return researcher_agent.nodes["llm_call"].invoke(inputs, config=config)


def lanzar_evaluacion(langsmith_client) -> Any:
    """Ejecuta el experimento de LangSmith: dataset → ``llm_call`` → ``evaluate_next_step``.

    Args:
        langsmith_client: Cliente de LangSmith.

    Returns:
        El resultado de ``client.evaluate`` (los resultados se ven en la interfaz de LangSmith).
    """
    return langsmith_client.evaluate(
        target_func,
        data=crear_dataset(langsmith_client),
        evaluators=[evaluate_next_step],
        experiment_prefix="Iteración del investigador",
    )


# =============================================================================
# 7. DEMOS
# =============================================================================
RESULTADOS_TAVILY_EJEMPLO = [{
    "results": [
        {"url": "https://ejemplo.org/a", "title": "Guía de café de SF", "content": "Extracto corto A", "raw_content": None},
        {"url": "https://ejemplo.org/b", "title": "Ranking de tostadores", "content": "Extracto corto B", "raw_content": None},
        {"url": "https://ejemplo.org/a", "title": "Guía de café de SF (duplicada)", "content": "Extracto repetido", "raw_content": None},
    ]
}]


def demo_herramientas() -> None:
    """Lecciones 1-2: qué «ve» el modelo de cada herramienta y cómo se procesan los resultados (sin claves)."""
    print("\n===== Lecciones 1-2 · Herramientas (sin claves) =====")
    for herramienta in tools:
        print(f"\n--- {herramienta.name} ---")
        print("Descripción que ve el modelo:", herramienta.description.split("\n")[0])
        print("Argumentos que genera el modelo:", list(herramienta.tool_call_schema.model_fields))
        print("Argumentos completos de la función:", list(herramienta.get_input_schema().model_fields))
    print("\n(max_results y topic son InjectedToolArg: están en la función pero el modelo NO los genera)")

    print("\n--- think_tool.invoke ---")
    print(think_tool.invoke({"reflection": "Tengo información suficiente."}))

    print("\n--- Procesado de resultados de Tavily de ejemplo (deduplicar + formatear) ---")
    unicos = deduplicate_search_results(RESULTADOS_TAVILY_EJEMPLO)
    print(f"{len(RESULTADOS_TAVILY_EJEMPLO[0]['results'])} resultados → {len(unicos)} únicos por URL")
    print(format_search_output(process_search_results(unicos)))


def demo_grafo() -> None:
    """Lección 3: estructura del agente (sin claves)."""
    print("\n===== Lección 3 · Estructura del agente =====")
    grafo = researcher_agent.get_graph()
    print("Nodos :", [n for n in grafo.nodes])
    print("Aristas:", [(e.source, e.target, "condicional" if e.conditional else "fija") for e in grafo.edges])
    print("\nClaves de la SALIDA del agente:", list(ResearcherOutputState.__annotations__))
    print(grafo.draw_mermaid())


def demo_siguiente_paso() -> None:
    """Lección 4: ¿continúa o para el agente en cada escenario? (local; necesita la clave del investigador)."""
    print("\n===== Lección 4 · Evaluación de un paso (en local) =====")
    for nombre, mensajes, esperado in (
        ("should_continue", messages_should_continue, "continue"),
        ("should_stop", messages_should_stop, "stop"),
    ):
        salida = target_func({"researcher_messages": mensajes})
        puntuacion = evaluate_next_step(salida, {"next_step": esperado})
        ultimo = salida["researcher_messages"][-1]
        print(f"\n{nombre}: esperado={esperado}  llamadas a herramientas={[c['name'] for c in ultimo.tool_calls]}")
        print(f"   {puntuacion['key']} = {puntuacion['score']}")


def demo_investigar() -> None:
    """Lecciones 1-3: una investigación completa (necesita Anthropic + OpenAI + Tavily; varias llamadas)."""
    print("\n===== Lecciones 1-3 · Investigación completa =====")
    faltan = [v for v in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "TAVILY_API_KEY") if not os.getenv(v)]
    if faltan:
        print(f"⏭  Omitida: faltan en el .env: {', '.join(faltan)}")
        return
    resultado = researcher_agent.invoke({"researcher_messages": [HumanMessage(content=BRIEF_EJEMPLO)]})
    mostrar_mensajes(resultado["researcher_messages"])
    print("\n===== compressed_research =====\n" + resultado["compressed_research"])


def demo_evaluacion() -> None:
    """Lección 4: dataset + experimento en LangSmith (necesita LANGSMITH_API_KEY y la clave del investigador)."""
    print("\n===== Lección 4 · Evaluación en LangSmith =====")
    if not os.getenv("LANGSMITH_API_KEY"):
        print("⏭  Omitida: falta LANGSMITH_API_KEY en el .env.")
        return
    from langsmith import Client

    lanzar_evaluacion(Client(api_key=os.getenv("LANGSMITH_API_KEY")))
    print("✓ Experimento enviado. Ábrelo en LangSmith → Datasets & Experiments →", NOMBRE_DATASET)


# =============================================================================
# 8. PUNTO DE ENTRADA
# =============================================================================
DEMOS: Dict[str, Callable[[], None]] = {
    "herramientas": demo_herramientas,
    "grafo": demo_grafo,
    "siguiente_paso": demo_siguiente_paso,
    "investigar": demo_investigar,
    "evaluacion": demo_evaluacion,
}
POR_DEFECTO = ["herramientas", "grafo", "siguiente_paso"]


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

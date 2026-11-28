"""
EJEMPLO FINAL DEL MÓDULO 6 · Sistema multiagente completo (scope → research → write)
====================================================================================

Un único programa autocontenido que conecta TODO el curso «Project: Deep Research with LangGraph»:

    FASE 1 · SCOPE      aclarar con el usuario y convertir la conversación en un brief (Módulo 2)
    FASE 2 · RESEARCH   un supervisor delega temas en investigadores que buscan en la web en paralelo
                        (Módulos 3 y 5; el investigador con MCP del Módulo 4 queda fuera de este flujo)
    FASE 3 · WRITE      un último nodo redacta el informe final a partir del brief y de las notas (Módulo 6)

    ``final_report_generation``     El nodo nuevo de este módulo: brief + notas + fecha → informe en markdown.
    ``construir_agente_completo``   Conecta los cuatro nodos (el supervisor entra como SUBGRAFO).
    ``agent``                       El grafo que expondría ``langgraph.json`` para ``langgraph dev``.
    ``LANGGRAPH_JSON_EJEMPLO``      Configuración de despliegue local (``langgraph dev``) de este archivo.

El paquete ``deep_research_from_scratch`` no hace falta: todo (estado, herramientas, prompts, nodos)
está aquí, traducido. Este archivo copia el código de los Módulos 2, 3 y 5 para ser autocontenido.

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY`` (scoping, resúmenes, compresión y
  redactor), ``ANTHROPIC_API_KEY`` (supervisor e investigadores del curso: ``anthropic:claude-sonnet-4-6``)
  y ``TAVILY_API_KEY``. Opcional: ``LANGSMITH_*`` (trazas).
* Paquetes: langchain, langchain-anthropic, langchain-openai, langgraph, tavily-python, python-dotenv,
  pydantic (ver ``requirements.txt``). La demo ``estructura`` no necesita claves.

Cambiar de modelo
-----------------
Cada modelo se define en UNA línea (constantes ``MODELO_*``). El redactor del curso lleva el comentario
``anthropic:claude-sonnet-4-6`` con ``max_tokens=64000`` como alternativa. Alternativa DeepSeek (requiere
``pip install langchain-deepseek`` y ``DEEPSEEK_API_KEY``), SIN probar::

    init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)

Límites: el flujo depende de ``with_structured_output`` (scoping y resúmenes) y de ``bind_tools``
(supervisor e investigadores); con DeepSeek puede comportarse distinto y no se ha probado.

Uso
---
    python 06-Modulo-6-Ejemplo-Final.py                  # demo barata: estructura (sin claves)
    python 06-Modulo-6-Ejemplo-Final.py informe          # la conversación completa → informe final (MUCHAS llamadas)
    python 06-Modulo-6-Ejemplo-Final.py todo
    # demos: estructura | informe
"""

import asyncio
import json
import operator
import os
import sys
import uuid
from datetime import datetime
from functools import lru_cache
from typing import Any, Callable, Dict, List, Optional, Sequence

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
    filter_messages,
    get_buffer_string,
)
from langchain_core.tools import InjectedToolArg, tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.graph.message import add_messages
from langgraph.types import Command
from pydantic import BaseModel, Field
from typing_extensions import Annotated, Literal, TypedDict

load_dotenv()  # OPENAI_API_KEY, ANTHROPIC_API_KEY, TAVILY_API_KEY, LANGSMITH_*… (busca el .env hacia arriba)

# En Windows la consola puede no admitir tildes/emojis: forzamos UTF-8 en la salida.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


# =============================================================================
# 0. CONFIGURACIÓN DE LOS MODELOS (una sola línea que cambiar por modelo)
# =============================================================================
MODELO_INVESTIGADOR = "anthropic:claude-sonnet-4-6"   # el agente que busca y razona (el del curso)
MODELO_RESUMEN = "openai:gpt-4.1-mini"                 # resume cada página web dentro de la herramienta
MODELO_COMPRESION = "openai:gpt-4.1"                   # comprime la investigación (el curso: max_tokens=32000)
MODELO_SUPERVISOR = "anthropic:claude-sonnet-4-6"      # el supervisor que delega (el del curso)
MODELO_ALCANCE = "openai:gpt-4.1"                      # aclaración y brief (el del curso)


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
def modelo_supervisor():
    """Modelo del supervisor (creado la primera vez que se usa)."""
    return crear_modelo(MODELO_SUPERVISOR)


@lru_cache(maxsize=1)
def modelo_alcance():
    """Devuelve (creándolo la primera vez) el modelo del scoping, con temperatura 0.

    La creación es perezosa para poder importar este archivo (por ejemplo desde ``langgraph dev``)
    sin que haga falta una clave de API hasta la primera llamada.
    """
    return crear_modelo(MODELO_ALCANCE, temperature=0.0)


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


def texto_de_contenido(contenido: Any) -> str:
    """Convierte el contenido de un mensaje a texto plano.

    Las herramientas MCP devuelven una **lista de bloques** (``[{"type": "text", "text": "…"}]``) en lugar de
    una cadena; los modelos también pueden devolver bloques. Esta función junta el texto de todos ellos.

    Args:
        contenido: ``str`` o lista de bloques (diccionarios o cadenas).

    Returns:
        El texto concatenado.
    """
    if isinstance(contenido, str):
        return contenido
    if isinstance(contenido, list):
        return "\n".join(
            bloque.get("text", "") if isinstance(bloque, dict) else str(bloque) for bloque in contenido
        )
    return str(contenido)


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
# 6. EL SUPERVISOR (Módulo 5)
# =============================================================================
lead_researcher_prompt = """Eres un supervisor de investigación. Tu trabajo es realizar la investigación llamando a la herramienta "ConductResearch". Como contexto, la fecha de hoy es {date}.

<Task>
Tu foco es llamar a la herramienta "ConductResearch" para investigar la pregunta de investigación general que te pasa el usuario.
Cuando estés completamente satisfecho con los hallazgos devueltos por las llamadas a la herramienta, debes llamar a la herramienta "ResearchComplete" para indicar que has terminado tu investigación.
</Task>

<Available Tools>
Tienes acceso a tres herramientas principales:
1. **ConductResearch**: Delegar tareas de investigación en subagentes especializados
2. **ResearchComplete**: Indicar que la investigación está completa
3. **think_tool**: Para reflexionar y planificar estratégicamente durante la investigación

**CRÍTICO: Usa think_tool antes de llamar a ConductResearch para planificar tu enfoque, y después de cada ConductResearch para valorar el progreso**
**INVESTIGACIÓN EN PARALELO**: Cuando identifiques varios subtemas independientes que se puedan explorar a la vez, haz varias llamadas a la herramienta ConductResearch en una sola respuesta para permitir la investigación en paralelo. Es más eficiente que la investigación secuencial en preguntas comparativas o con muchas facetas. Usa como máximo {max_concurrent_research_units} agentes en paralelo por iteración.
</Available Tools>

<Instructions>
Piensa como un responsable de investigación con tiempo y recursos limitados. Sigue estos pasos:

1. **Lee la pregunta con atención** - ¿Qué información concreta necesita el usuario?
2. **Decide cómo delegar la investigación** - Considera la pregunta con cuidado y decide cómo delegar. ¿Hay varias direcciones independientes que se puedan explorar a la vez?
3. **Tras cada llamada a ConductResearch, haz una pausa y valora** - ¿Tengo suficiente para responder? ¿Qué falta todavía?
</Instructions>

<Hard Limits>
**Presupuestos de delegación de tareas** (evitan delegar en exceso):
- **Sesgo hacia un solo agente** - Usa un solo agente por simplicidad salvo que la petición del usuario tenga una oportunidad clara de paralelización
- **Detente cuando puedas responder con confianza** - No sigas delegando investigación buscando la perfección
- **Limita las llamadas a herramientas** - Detente siempre tras {max_researcher_iterations} llamadas a think_tool y ConductResearch si no encuentras las fuentes adecuadas
</Hard Limits>

<Show Your Thinking>
Antes de llamar a la herramienta ConductResearch, usa think_tool para planificar tu enfoque:
- ¿Se puede dividir la tarea en subtareas más pequeñas?

Después de cada llamada a ConductResearch, usa think_tool para analizar los resultados:
- ¿Qué información clave he encontrado?
- ¿Qué falta?
- ¿Tengo suficiente para responder la pregunta de forma completa?
- ¿Debo delegar más investigación o llamar a ResearchComplete?
</Show Your Thinking>

<Scaling Rules>
**La búsqueda simple de datos, las listas y las clasificaciones** pueden usar un solo subagente:
- *Ejemplo*: Enumera las 10 mejores cafeterías de San Francisco → Usa 1 subagente

**Las comparaciones presentes en la petición del usuario** pueden usar un subagente por cada elemento de la comparación:
- *Ejemplo*: Compara los enfoques de OpenAI, Anthropic y DeepMind sobre la seguridad de la IA → Usa 3 subagentes
- Delega subtemas claros, distintos y que no se solapen

**Recordatorios importantes:**
- Cada llamada a ConductResearch crea un agente de investigación dedicado a ese tema concreto
- Otro agente distinto redactará el informe final: tú solo tienes que reunir información
- Al llamar a ConductResearch, da instrucciones completas e independientes: los subagentes no pueden ver el trabajo de los demás
- NO uses siglas ni abreviaturas en tus preguntas de investigación; sé muy claro y específico
- Redacta los temas de investigación en español
</Scaling Rules>"""
# ⚠️ Línea añadida respecto al curso: «Redacta los temas de investigación en español». El resto es traducción fiel.


class SupervisorState(TypedDict):
    """Estado del supervisor de investigación multiagente.

    Gestiona la coordinación entre el supervisor y los agentes investigadores, registrando el progreso de
    la investigación y acumulando los hallazgos de varios subagentes.

    El curso declara ``notes``, ``research_iterations`` y ``raw_notes`` con un valor por defecto
    (``= []`` / ``= 0``) dentro de la clase. En un ``TypedDict`` eso NO actúa como valor por defecto del
    estado (comprobado: LangGraph no lo aplica y la clave llega ausente), así que aquí va sin él; por eso el
    código usa ``state.get("research_iterations", 0)``.
    """

    # Mensajes intercambiados con el supervisor para coordinar y tomar decisiones
    supervisor_messages: Annotated[Sequence[BaseMessage], add_messages]
    # Brief detallado que guía la dirección general de la investigación
    research_brief: str
    # Notas procesadas y estructuradas, listas para generar el informe final
    notes: Annotated[List[str], operator.add]
    # Contador del número de iteraciones de investigación realizadas
    research_iterations: int
    # Notas en bruto sin procesar recogidas de la investigación de los subagentes
    raw_notes: Annotated[List[str], operator.add]


@tool
class ConductResearch(BaseModel):
    """Herramienta para delegar una tarea de investigación en un subagente especializado."""

    research_topic: str = Field(
        description="El tema a investigar. Debe ser un único tema y describirse con mucho detalle (al menos un párrafo).",
    )


@tool
class ResearchComplete(BaseModel):
    """Herramienta para indicar que el proceso de investigación está completo."""

    pass


# Herramientas que ve el supervisor. (El curso las llama ``supervisor_tools``, el mismo nombre que el
# nodo definido más abajo, que lo «pisa»; aquí se renombra la lista para evitar la confusión.)
herramientas_supervisor = [ConductResearch, ResearchComplete, think_tool]

# Máximo de iteraciones del supervisor (ver el aviso de la guía: es el tope del bucle del SUPERVISOR)
max_researcher_iterations = 6  # llamadas a think_tool + ConductResearch

# Máximo de agentes investigadores simultáneos; se pasa al prompt como ``max_concurrent_research_units``
max_concurrent_researchers = 3


def get_notes_from_tool_calls(messages: list[BaseMessage]) -> list[str]:
    """Extrae las notas de investigación de los ``ToolMessage`` del historial del supervisor.

    Cuando el supervisor delega con ``ConductResearch``, cada subagente devuelve sus hallazgos
    comprimidos como contenido de un ``ToolMessage``. Esta función reúne el contenido de TODOS los
    mensajes de herramienta (ver el aviso de la guía: incluye también las respuestas de ``think_tool``).

    Args:
        messages: Mensajes del historial del supervisor.

    Returns:
        Lista de cadenas con las notas extraídas de los ``ToolMessage``.
    """
    return [tool_msg.content for tool_msg in filter_messages(messages, include_types="tool")]


@lru_cache(maxsize=1)
def modelo_supervisor_con_herramientas():
    """Modelo del supervisor con sus herramientas enlazadas (creado la primera vez que se usa)."""
    return modelo_supervisor().bind_tools(herramientas_supervisor)


async def supervisor(state: SupervisorState) -> Command[Literal["supervisor_tools"]]:
    """Coordina las actividades de investigación.

    Analiza el brief y el progreso actual para decidir qué temas hay que investigar, si hacerlo en
    paralelo y cuándo está completa la investigación.

    Args:
        state: Estado del supervisor con los mensajes y el progreso.

    Returns:
        ``Command`` que pasa al nodo ``supervisor_tools`` con el estado actualizado.
    """
    supervisor_messages = state.get("supervisor_messages", [])

    # Mensaje de sistema con la fecha actual y las restricciones
    system_message = lead_researcher_prompt.format(
        date=get_today_str(),
        max_concurrent_research_units=max_concurrent_researchers,
        max_researcher_iterations=max_researcher_iterations,
    )
    messages = [SystemMessage(content=system_message)] + list(supervisor_messages)

    # Decide los siguientes pasos de la investigación
    response = await modelo_supervisor_con_herramientas().ainvoke(messages)

    return Command(
        goto="supervisor_tools",
        update={
            "supervisor_messages": [response],
            "research_iterations": state.get("research_iterations", 0) + 1,
        },
    )


async def supervisor_tools(state: SupervisorState) -> Command[Literal["supervisor", "__end__"]]:
    """Ejecuta las decisiones del supervisor: investigar o terminar el proceso.

    Se ocupa de ejecutar ``think_tool``, lanzar agentes investigadores EN PARALELO para distintos temas,
    agregar sus resultados y decidir cuándo termina la investigación.

    Args:
        state: Estado del supervisor con los mensajes y el contador de iteraciones.

    Returns:
        ``Command`` para seguir supervisando o terminar.
    """
    supervisor_messages = state.get("supervisor_messages", [])
    research_iterations = state.get("research_iterations", 0)
    most_recent_message = supervisor_messages[-1]

    # Variables para tener un único punto de retorno
    tool_messages = []
    all_raw_notes = []
    next_step = "supervisor"  # siguiente paso por defecto
    should_end = False

    # Primero se comprueban los criterios de salida
    exceeded_iterations = research_iterations >= max_researcher_iterations
    no_tool_calls = not most_recent_message.tool_calls
    research_complete = any(
        tool_call["name"] == "ResearchComplete" for tool_call in most_recent_message.tool_calls
    )

    if exceeded_iterations or no_tool_calls or research_complete:
        should_end = True
        next_step = END

    else:
        # Se ejecutan TODAS las llamadas a herramientas antes de decidir el siguiente paso
        try:
            # Separar las llamadas a think_tool de las de ConductResearch
            think_tool_calls = [
                tool_call for tool_call in most_recent_message.tool_calls if tool_call["name"] == "think_tool"
            ]
            conduct_research_calls = [
                tool_call for tool_call in most_recent_message.tool_calls if tool_call["name"] == "ConductResearch"
            ]

            # Llamadas a think_tool (síncronas)
            for tool_call in think_tool_calls:
                observation = think_tool.invoke(tool_call["args"])
                tool_messages.append(
                    ToolMessage(content=observation, name=tool_call["name"], tool_call_id=tool_call["id"])
                )

            # Llamadas a ConductResearch (asíncronas)
            if conduct_research_calls:
                # Lanzar los agentes investigadores en paralelo
                coros = [
                    researcher_agent.ainvoke(
                        {
                            "researcher_messages": [HumanMessage(content=tool_call["args"]["research_topic"])],
                            "research_topic": tool_call["args"]["research_topic"],
                        }
                    )
                    for tool_call in conduct_research_calls
                ]

                # Esperar a que terminen todas las investigaciones
                tool_results = await asyncio.gather(*coros)

                # Cada subagente devuelve su investigación comprimida en result["compressed_research"]. Se
                # escribe como contenido de un ToolMessage para que luego se pueda recuperar con
                # get_notes_from_tool_calls().
                research_tool_messages = [
                    ToolMessage(
                        content=result.get("compressed_research", "Error al sintetizar el informe de investigación"),
                        name=tool_call["name"],
                        tool_call_id=tool_call["id"],
                    )
                    for result, tool_call in zip(tool_results, conduct_research_calls)
                ]
                tool_messages.extend(research_tool_messages)

                # Agregar las notas en bruto de toda la investigación
                all_raw_notes = ["\n".join(result.get("raw_notes", [])) for result in tool_results]

        except Exception as e:
            print(f"Error en supervisor_tools: {e}")
            should_end = True
            next_step = END

    # Un único punto de retorno con las actualizaciones de estado correspondientes
    if should_end:
        return Command(
            goto=next_step,
            update={
                "notes": get_notes_from_tool_calls(supervisor_messages),
                "research_brief": state.get("research_brief", ""),
            },
        )
    else:
        return Command(
            goto=next_step,
            update={"supervisor_messages": tool_messages, "raw_notes": all_raw_notes},
        )


def construir_supervisor():
    """Construye y compila el grafo del supervisor (dos nodos: ``supervisor`` ↔ ``supervisor_tools``)."""
    supervisor_builder = StateGraph(SupervisorState)
    supervisor_builder.add_node("supervisor", supervisor)
    supervisor_builder.add_node("supervisor_tools", supervisor_tools)
    supervisor_builder.add_edge(START, "supervisor")
    return supervisor_builder.compile()


# Es el grafo que expondría ``langgraph.json`` (sin checkpointer: lo pone la plataforma)
supervisor_agent = construir_supervisor()


# =============================================================================
# 7. FASE 1 · SCOPE (Módulo 2): aclarar con el usuario y escribir el brief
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


# =============================================================================
# 8. FASE 3 · WRITE (Módulo 6): el informe final
# =============================================================================
final_report_generation_prompt = """Basándote en toda la investigación realizada, crea una respuesta completa y bien estructurada a la pregunta de investigación general:
<Research Brief>
{research_brief}
</Research Brief>

CRÍTICO: ¡Asegúrate de que la respuesta esté escrita en el mismo idioma que los mensajes humanos!
Por ejemplo, si los mensajes del usuario están en inglés, ASEGÚRATE de escribir tu respuesta en inglés. Si los mensajes del usuario están en chino, ASEGÚRATE de escribir toda tu respuesta en chino.
Esto es crítico. El usuario solo entenderá la respuesta si está escrita en el mismo idioma que su mensaje de entrada.

La fecha de hoy es {date}.

Estos son los hallazgos de la investigación que realizaste:
<Findings>
{findings}
</Findings>

Crea por favor una respuesta detallada a la pregunta de investigación general que:
1. Esté bien organizada con encabezados adecuados (# para el título, ## para las secciones, ### para las subsecciones)
2. Incluya hechos y conclusiones concretos de la investigación
3. Haga referencia a las fuentes relevantes con el formato [Título](URL)
4. Ofrezca un análisis equilibrado y exhaustivo. Sé lo más completo posible e incluye toda la información relevante para la pregunta de investigación general. Las personas te usan para investigación profunda y esperan respuestas detalladas y completas.
5. Incluya al final una sección "Fuentes" con todos los enlaces citados

Puedes estructurar tu informe de varias formas. Estos son algunos ejemplos:

Para responder a una pregunta que pide comparar dos cosas, podrías estructurar tu informe así:
1/ introducción
2/ visión general del tema A
3/ visión general del tema B
4/ comparación entre A y B
5/ conclusión

Para responder a una pregunta que pide devolver una lista de cosas, puede que solo necesites una sección que sea la lista entera.
1/ lista de cosas o tabla de cosas
O bien, podrías hacer de cada elemento de la lista una sección distinta del informe. Cuando se piden listas, no necesitas introducción ni conclusión.
1/ elemento 1
2/ elemento 2
3/ elemento 3

Para responder a una pregunta que pide resumir un tema, hacer un informe o dar una visión general, podrías estructurar tu informe así:
1/ visión general del tema
2/ concepto 1
3/ concepto 2
4/ concepto 3
5/ conclusión

Si crees que puedes responder la pregunta con una sola sección, también puedes hacerlo.
1/ respuesta

RECUERDA: «Sección» es un concepto MUY fluido y laxo. Puedes estructurar tu informe como creas mejor, incluso de formas que no aparecen en la lista anterior.
Asegúrate de que tus secciones sean coherentes y tengan sentido para el lector.

Para cada sección del informe, haz lo siguiente:
- Usa un lenguaje sencillo y claro
- Usa ## para el título de cada sección del informe (formato Markdown)
- NO te refieras NUNCA a ti mismo como el autor del informe. Debe ser un informe profesional sin lenguaje autorreferencial.
- No digas lo que estás haciendo en el informe. Escribe el informe sin ningún comentario por tu parte.
- Cada sección debe ser tan larga como haga falta para responder en profundidad a la pregunta con la información que has reunido. Se espera que las secciones sean bastante largas y detalladas. Estás escribiendo un informe de investigación profunda y los usuarios esperan una respuesta exhaustiva.
- Usa viñetas para enumerar información cuando proceda, pero por defecto escribe en forma de párrafos.

RECUERDA:
El brief y la investigación pueden estar en inglés, pero debes traducir esta información al idioma correcto al escribir la respuesta final.
Asegúrate de que el informe de la respuesta final esté en el MISMO idioma que los mensajes humanos del historial de mensajes.

Da formato al informe en markdown claro, con una estructura adecuada, e incluye referencias a las fuentes cuando proceda.

<Citation Rules>
- Asigna a cada URL única un único número de cita en tu texto
- Termina con ### Fuentes, que enumere cada fuente con su número correspondiente
- IMPORTANTE: Numera las fuentes de forma secuencial y sin huecos (1,2,3,4...) en la lista final, independientemente de qué fuentes elijas
- Cada fuente debe ser un elemento de lista independiente, de modo que en markdown se muestre como una lista.
- Ejemplo de formato:
  [1] Título de la fuente: URL
  [2] Título de la fuente: URL
- Las citas son extremadamente importantes. Asegúrate de incluirlas y presta mucha atención a hacerlas bien. Los usuarios suelen usar estas citas para buscar más información.
</Citation Rules>
"""

# El redactor escribe el informe final: se pone ``max_tokens`` alto para no truncar informes largos
MODELO_REDACTOR = "openai:gpt-4.1"   # el curso lleva comentado: anthropic:claude-sonnet-4-6 con max_tokens=64000
MAX_TOKENS_REDACTOR = 32000


@lru_cache(maxsize=1)
def modelo_redactor():
    """Modelo que redacta el informe final (creado la primera vez que se usa; ``max_tokens`` alto)."""
    return crear_modelo(MODELO_REDACTOR, max_tokens=MAX_TOKENS_REDACTOR)


async def final_report_generation(state: AgentState) -> dict:
    """Nodo de generación del informe final: sintetiza todos los hallazgos en un informe completo.

    Usa el brief (``research_brief``), las notas que dejó el supervisor (``notes``) y la fecha.

    Args:
        state: Estado del agente completo.

    Returns:
        Actualización con ``final_report`` y con el informe como mensaje en ``messages``.
    """
    notes = state.get("notes", [])
    findings = "\n".join(notes)

    final_report_prompt = final_report_generation_prompt.format(
        research_brief=state.get("research_brief", ""),
        findings=findings,
        date=get_today_str(),
    )

    final_report = await modelo_redactor().ainvoke([HumanMessage(content=final_report_prompt)])
    informe = texto_de_contenido(final_report.content)

    return {
        "final_report": informe,
        # ⚠️ Como en el curso, se añade una CADENA: ``add_messages`` la convierte en un HumanMessage
        # (comprobado), no en un AIMessage. Se traduce el prefijo; el resto no cambia.
        "messages": ["Aquí tienes el informe final: " + informe],
    }


# =============================================================================
# 9. EL SISTEMA COMPLETO (scope → research → write)
# =============================================================================
def construir_agente_completo(checkpointer=None):
    """Conecta las tres fases en un único grafo y lo compila.

    El supervisor del Módulo 5 entra como SUBGRAFO (``supervisor_agent``): comparte con el grafo padre las
    claves ``supervisor_messages``, ``research_brief``, ``notes`` y ``raw_notes``.

    Args:
        checkpointer: Persistencia opcional (``InMemorySaver()``…). Se necesita para continuar la
            conversación tras la pregunta de aclaración con el mismo ``thread_id``.

    Returns:
        El grafo compilado.
    """
    deep_researcher_builder = StateGraph(AgentState, input_schema=AgentInputState)

    # Nodos del flujo
    deep_researcher_builder.add_node("clarify_with_user", clarify_with_user)
    deep_researcher_builder.add_node("write_research_brief", write_research_brief)
    deep_researcher_builder.add_node("supervisor_subgraph", supervisor_agent)
    deep_researcher_builder.add_node("final_report_generation", final_report_generation)

    # Aristas del flujo (clarify_with_user decide con un Command si sigue o termina)
    deep_researcher_builder.add_edge(START, "clarify_with_user")
    deep_researcher_builder.add_edge("write_research_brief", "supervisor_subgraph")
    deep_researcher_builder.add_edge("supervisor_subgraph", "final_report_generation")
    deep_researcher_builder.add_edge("final_report_generation", END)

    return deep_researcher_builder.compile(checkpointer=checkpointer)


# Es el grafo que expondría ``langgraph.json`` (sin checkpointer: lo pone la plataforma)
agent = construir_agente_completo()

# Límite de pasos de LangGraph para una ejecución (ver el aviso de la guía sobre dónde se escribe)
RECURSION_LIMIT = 50

# Configuración de despliegue local (``langgraph dev``). Se guarda como ``langgraph.json`` en la carpeta del
# curso, junto a ``requirements.txt`` y ``.env``. El curso (repositorio original) apunta a sus propios módulos.
LANGGRAPH_JSON_EJEMPLO = {
    "dependencies": ["."],
    "graphs": {
        "research_agent_full": "./06-Modulo-6-Sistema-Multiagente-Completo/06-Modulo-6-Ejemplo-Final.py:agent",
    },
    "env": ".env",
    "python_version": "3.11",
}


# =============================================================================
# 10. DEMOS
# =============================================================================
MENSAJE_INICIAL = "Compara los agentes de Deep Research de Gemini y de OpenAI."
MENSAJE_SEGUIMIENTO = "Sí, los productos concretos de Deep Research."


def demo_estructura() -> None:
    """Estructura del sistema completo (sin claves)."""
    print("\n===== Estructura del sistema completo (sin claves) =====")
    grafo = agent.get_graph()
    print("Nodos :", [n for n in grafo.nodes])
    print("Aristas:", [(e.source, e.target, "condicional" if e.conditional else "fija") for e in grafo.edges])
    xray = agent.get_graph(xray=True)
    print("\nNodos con el subgrafo del supervisor desplegado (xray):")
    print("  ", [n for n in xray.nodes])
    print("\nClaves del estado AgentState:", list(AgentState.__annotations__) + ["(+ messages de MessagesState)"])
    print("\nlanggraph.json de ejemplo (para ``langgraph dev``):")
    print(json.dumps(LANGGRAPH_JSON_EJEMPLO, indent=2, ensure_ascii=False))


async def _informe() -> None:
    """Ejecuta la conversación completa: petición → aclaración → seguimiento → informe final."""
    # Con checkpointer: la segunda llamada continúa la misma conversación (mismo thread_id)
    agente = construir_agente_completo(checkpointer=InMemorySaver())
    # ``recursion_limit`` va como clave de primer nivel del config, NO dentro de ``configurable``
    config = {"configurable": {"thread_id": str(uuid.uuid4())}, "recursion_limit": RECURSION_LIMIT}

    resultado = await agente.ainvoke({"messages": [HumanMessage(content=MENSAJE_INICIAL)]}, config=config)
    if "final_report" not in resultado:
        print("\n--- El sistema pide aclaración ---")
        mostrar_mensajes(resultado["messages"])
        resultado = await agente.ainvoke({"messages": [HumanMessage(content=MENSAJE_SEGUIMIENTO)]}, config=config)

    print("\n===== Mensajes =====")
    mostrar_mensajes(resultado["messages"])
    print("\n===== final_report =====\n" + resultado.get("final_report", "(no se generó informe)"))


def demo_informe() -> None:
    """Conversación completa hasta el informe final (OpenAI + Anthropic + Tavily; MUCHAS llamadas)."""
    print("\n===== Sistema completo · informe final =====")
    faltan = [v for v in ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "TAVILY_API_KEY") if not os.getenv(v)]
    if faltan:
        print(f"⏭  Omitida: faltan en el .env: {', '.join(faltan)}")
        return
    asyncio.run(_informe())


# =============================================================================
# 11. PUNTO DE ENTRADA
# =============================================================================
DEMOS: Dict[str, Callable[[], None]] = {
    "estructura": demo_estructura,
    "informe": demo_informe,
}
POR_DEFECTO = ["estructura"]


def main() -> None:
    """Ejecuta las demos pedidas por argumento (la barata si no se pasa ninguna; ``todo`` = todas)."""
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

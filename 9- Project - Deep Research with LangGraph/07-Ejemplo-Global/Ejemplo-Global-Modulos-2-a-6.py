"""
EJEMPLO GLOBAL · Módulos 2 a 6 — «El investigador de cafeterías de San Francisco»
================================================================================

Un único programa autocontenido que reúne TODO el curso «Project: Deep Research with LangGraph» alrededor
de una misma pregunta (la del curso): *¿cuáles son las mejores cafeterías de San Francisco según la
calidad del café?* La misma pregunta recorre las demos: se aclara y se convierte en brief (Módulo 2), la
investiga un agente que busca en la web (Módulo 3) o en documentos locales con MCP (Módulo 4), la reparte un
supervisor entre investigadores en paralelo (Módulo 5) y un último nodo redacta el informe (Módulo 6).

ÍNDICE DE CONSULTA (sección → módulo)
-------------------------------------
    § 0  Configuración de modelos (una línea por modelo) y fábrica perezosa ............ M2-M6
    § 1  Utilidades: fecha portable, contenido en bloques, impresión de mensajes ........ M2-M4
    § 2  Prompts traducidos: scoping, investigador, resumen, compresión, supervisor, informe
    § 3  Estados y esquemas: ``AgentState``, ``ResearcherState``, ``SupervisorState``... ... M2, M3, M5
    § 4  Herramientas del investigador web: ``tavily_search`` + ``think_tool`` ............. M3
    § 5  Agente de investigación web (``llm_call`` ↔ ``tool_node`` → compresión) ........... M3
    § 6  Supervisor: ``ConductResearch`` en paralelo con ``asyncio.gather`` ................ M5
    § 7  Fase 1 · SCOPE: ``clarify_with_user`` y ``write_research_brief`` ................. M2
    § 8  Fase 3 · WRITE: ``final_report_generation`` ....................................... M6
    § 9  El sistema completo (scope → research → write) y ``langgraph.json`` ............... M6
    § 10 Agente de investigación con MCP (servidor de archivos, nodos ``async``) ............ M4
    § 11 Evaluaciones: scoping con jueces LLM (M2), terminación (M3), paralelismo (M5)
    § 12 Demos y punto de entrada

DEMOS (se eligen por argumento; sin argumento se ejecutan las baratas)
----------------------------------------------------------------------
    herramientas        M3 · qué ve el modelo de cada herramienta; procesado de resultados (sin claves, sin coste)
    estructura          M5/M6 · el grafo completo, el subgrafo y el langgraph.json (sin claves, sin coste)
    alcance             M2 · scoping en dos turnos: aclaración → brief                      (OPENAI)
    juez                M2 · evaluadores LLM-como-juez sobre dos conversaciones             (OPENAI)
    siguiente_paso      M3 · ¿continúa o para el investigador? (evaluación de un paso)      (ANTHROPIC)
    investigar          M3 · una investigación web completa                                 (ANTHROPIC + OPENAI + TAVILY)
    archivos            M4 · arranca el servidor MCP de archivos y llama a sus herramientas  (Node/npx)
    investigar-archivos M4 · investigación sobre documentos locales                         (Node + ANTHROPIC + OPENAI)
    paralelismo         M5 · ¿cuántos investigadores pide el supervisor?                    (ANTHROPIC)
    supervisar          M5 · el supervisor completo                                         (ANTHROPIC + OPENAI + TAVILY)
    informe             M6 · conversación completa hasta el informe final                   (las tres claves; coste alto)
    evaluacion          M2+M3+M5 · los tres experimentos en LangSmith                       (LANGSMITH + modelos)
    todo                todas las anteriores

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY``, ``ANTHROPIC_API_KEY`` y ``TAVILY_API_KEY``
  (modelos del curso: scoping/resumen/compresión/redactor/juez en OpenAI; supervisor e investigadores en
  ``anthropic:claude-sonnet-4-6``). Opcional: ``LANGSMITH_*``.
* **Node.js con ``npx``** solo para las demos ``archivos`` e ``investigar-archivos`` (MCP).
* Paquetes: ver ``requirements.txt``. Las demos ``herramientas`` y ``estructura`` no necesitan claves.

Cambiar de modelo
-----------------
Cada modelo se define en UNA línea (constantes ``MODELO_*``). Alternativa DeepSeek (requiere
``pip install langchain-deepseek`` y ``DEEPSEEK_API_KEY``), SIN probar::

    init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)

Límites: el flujo depende de ``with_structured_output`` y de ``bind_tools``; con DeepSeek puede comportarse
distinto y no se ha probado.

Uso
---
    python Ejemplo-Global-Modulos-2-a-6.py                 # demos baratas: herramientas, estructura
    python Ejemplo-Global-Modulos-2-a-6.py alcance juez    # las que se pidan
    python Ejemplo-Global-Modulos-2-a-6.py todo
"""

import asyncio
import json
import operator
import os
import shutil
import sys
import uuid
from datetime import datetime
from functools import lru_cache
from pathlib import Path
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
MODELO_JUEZ = "openai:gpt-4.1"                         # evaluadores LLM-como-juez (el curso usa ChatOpenAI("gpt-4.1"))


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
# 10. AGENTE DE INVESTIGACIÓN CON MCP (Módulo 4): herramientas de un servidor de archivos
# =============================================================================

# Carpeta que verá el servidor MCP: LangChainAcademy/<curso>/resources/files (junto a este módulo)
DIRECTORIO_ARCHIVOS = Path(__file__).resolve().parent.parent / "resources" / "files"


def construir_config_mcp(directorio: Path) -> Dict[str, Dict[str, Any]]:
    """Construye la configuración del servidor MCP de sistema de archivos.

    El cliente arrancará el servidor como subproceso con ``npx`` y hablará con él por stdin/stdout
    (``transport="stdio"``). El servidor solo podrá acceder a ``directorio`` (y sus subcarpetas).

    Args:
        directorio: Carpeta con los documentos que podrá leer el agente.

    Returns:
        Diccionario ``{nombre_del_servidor: configuración}`` para ``MultiServerMCPClient``.
    """
    # ``shutil.which`` devuelve la ruta completa (en Windows, ``npx.cmd``). El curso escribe "npx" a secas;
    # esta resolución es una precaución mía para Windows, SIN probar allí.
    comando = shutil.which("npx") or "npx"
    return {
        "filesystem": {
            "command": comando,
            "args": [
                "-y",  # instalar automáticamente el paquete si falta
                "@modelcontextprotocol/server-filesystem",
                str(directorio),  # única carpeta permitida
            ],
            "transport": "stdio",  # comunicación por stdin/stdout
        }
    }


@lru_cache(maxsize=1)
def obtener_cliente_mcp():
    """Crea (una vez) el cliente MCP de forma perezosa.

    El curso lo inicializa de forma perezosa «para evitar problemas con LangGraph Platform»: crear el
    cliente al importar el módulo no es buena idea. Aquí además importar este archivo no exige Node.

    Returns:
        Un ``MultiServerMCPClient`` configurado con ``construir_config_mcp``.
    """
    from langchain_mcp_adapters.client import MultiServerMCPClient

    return MultiServerMCPClient(construir_config_mcp(DIRECTORIO_ARCHIVOS))


async def obtener_herramientas() -> list:
    """Obtiene las herramientas del servidor MCP y les añade ``think_tool``.

    Returns:
        Lista de herramientas de LangChain: las del servidor de archivos + ``think_tool``.
    """
    herramientas_mcp = await obtener_cliente_mcp().get_tools()
    return list(herramientas_mcp) + [think_tool]


research_agent_prompt_with_mcp = """Eres un asistente de investigación que investiga sobre el tema indicado por el usuario usando archivos locales. Como contexto, la fecha de hoy es {date}.

<Task>
Tu trabajo es usar herramientas del sistema de archivos para reunir información de archivos de investigación locales.
Puedes usar cualquiera de las herramientas que se te proporcionan para encontrar y leer archivos que ayuden a responder la pregunta de investigación. Puedes llamar a estas herramientas en serie o en paralelo; tu investigación se realiza en un bucle de llamadas a herramientas.
</Task>

<Available Tools>
Tienes acceso a herramientas del sistema de archivos y de reflexión:
- **list_allowed_directories**: Ver a qué directorios puedes acceder
- **list_directory**: Listar los archivos de los directorios
- **read_file**: Leer archivos individuales
- **read_multiple_files**: Leer varios archivos a la vez
- **search_files**: Encontrar archivos que contengan un contenido concreto
- **think_tool**: Para reflexionar y planificar estratégicamente durante la investigación

**CRÍTICO: Usa think_tool después de leer archivos para reflexionar sobre lo encontrado y planificar los siguientes pasos**
</Available Tools>

<Instructions>
Piensa como un investigador humano con acceso a una biblioteca de documentos. Sigue estos pasos:

1. **Lee la pregunta con atención** - ¿Qué información concreta necesita el usuario?
2. **Explora los archivos disponibles** - Usa list_allowed_directories y list_directory para entender qué hay
3. **Identifica los archivos relevantes** - Usa search_files si hace falta para encontrar documentos que encajen con el tema
4. **Lee con estrategia** - Empieza por los archivos más relevantes y usa read_multiple_files para ser eficiente
5. **Tras leer, haz una pausa y valora** - ¿Tengo suficiente para responder? ¿Qué falta todavía?
6. **Detente cuando puedas responder con confianza** - No sigas leyendo buscando la perfección
7. **Idioma** - Los archivos pueden estar en inglés; escribe tus reflexiones y tu respuesta en español
</Instructions>

<Hard Limits>
**Presupuestos de operaciones con archivos** (evitan leer archivos en exceso):
- **Consultas simples**: Usa como máximo 3-4 operaciones con archivos
- **Consultas complejas**: Usa hasta 6 operaciones con archivos como máximo
- **Detente siempre**: Tras 6 operaciones con archivos si no puedes encontrar la información adecuada

**Detente inmediatamente cuando**:
- Puedas responder la pregunta del usuario de forma completa a partir de los archivos
- Tengas información completa de 3 o más archivos relevantes
- Tus dos últimas lecturas de archivos contengan información parecida
</Hard Limits>

<Show Your Thinking>
Tras leer archivos, usa think_tool para analizar lo que encontraste:
- ¿Qué información clave he encontrado?
- ¿Qué falta?
- ¿Tengo suficiente para responder la pregunta de forma completa?
- ¿Debo leer más archivos o dar mi respuesta?
- Cita siempre qué archivos has usado para tu información
</Show Your Thinking>"""


async def llm_call_mcp(state: ResearcherState) -> dict:
    """Analiza el estado actual y decide si usar herramientas de archivos (nodo asíncrono).

    Pasos: obtiene las herramientas del servidor MCP, las enlaza al modelo y procesa los mensajes con el
    prompt de sistema.

    Args:
        state: Estado del investigador.

    Returns:
        Actualización con la respuesta del modelo añadida a ``researcher_messages``.
    """
    herramientas = await obtener_herramientas()
    modelo_con_herramientas = modelo_investigador().bind_tools(herramientas)
    prompt_sistema = research_agent_prompt_with_mcp.format(date=get_today_str())
    # ``ainvoke`` en vez del ``invoke`` síncrono que usa el curso dentro de este nodo ``async``
    respuesta = await modelo_con_herramientas.ainvoke(
        [SystemMessage(content=prompt_sistema)] + list(state["researcher_messages"])
    )
    return {"researcher_messages": [respuesta]}


async def tool_node_mcp(state: ResearcherState) -> dict:
    """Ejecuta las llamadas a herramientas del último mensaje (asíncrono: MCP lo exige).

    MCP se comunica con el servidor (un subproceso) mediante entrada/salida entre procesos, por eso las
    herramientas MCP solo se pueden ejecutar con ``ainvoke``. Se ejecutan en secuencia, por fiabilidad.

    Args:
        state: Estado del investigador.

    Returns:
        Actualización con un ``ToolMessage`` por cada llamada ejecutada.
    """
    tool_calls = state["researcher_messages"][-1].tool_calls
    herramientas = await obtener_herramientas()
    tools_by_name = {t.name: t for t in herramientas}

    observations = []
    for tool_call in tool_calls:
        # El curso usa ``invoke`` para ``think_tool`` (síncrona) y ``ainvoke`` para las MCP; ``ainvoke`` vale
        # para ambas (una herramienta síncrona se ejecuta en un hilo), así que el flujo queda 100 % asíncrono.
        observations.append(await tools_by_name[tool_call["name"]].ainvoke(tool_call["args"]))

    tool_outputs = [
        ToolMessage(content=observation, name=tool_call["name"], tool_call_id=tool_call["id"])
        for observation, tool_call in zip(observations, tool_calls)
    ]
    return {"researcher_messages": tool_outputs}


async def compress_research_mcp(state: ResearcherState) -> dict:
    """Comprime los hallazgos de la investigación en un resumen conciso.

    Filtra las llamadas a ``think_tool`` y se centra en el contenido sustancial de los archivos leídos.

    Args:
        state: Estado del investigador.

    Returns:
        Actualización con ``compressed_research`` y ``raw_notes``.
    """
    system_message = compress_research_system_prompt.format(date=get_today_str())
    # ⚠️ El curso envía ``compress_research_human_message`` SIN ``.format(research_topic=...)`` (también en
    # la versión MCP): el modelo vería «{research_topic}» literal. Aquí se rellena con el tema o, si no
    # hay, con el primer mensaje humano.
    mensajes_humanos = [m for m in state["researcher_messages"] if isinstance(m, HumanMessage)]
    tema = state.get("research_topic") or (str(mensajes_humanos[0].content) if mensajes_humanos else "")
    messages = (
        [SystemMessage(content=system_message)]
        + list(state.get("researcher_messages", []))
        + [HumanMessage(content=compress_research_human_message.format(research_topic=tema))]
    )
    response = await modelo_compresion().ainvoke(messages)

    raw_notes = [
        str(m.content) for m in filter_messages(state["researcher_messages"], include_types=["tool", "ai"])
    ]
    return {"compressed_research": str(response.content), "raw_notes": ["\n".join(raw_notes)]}


def should_continue_mcp(state: ResearcherState) -> Literal["tool_node", "compress_research"]:
    """Decide si ejecutar herramientas o comprimir la investigación (arista condicional).

    Args:
        state: Estado del investigador.

    Returns:
        ``"tool_node"`` si el modelo pidió herramientas; ``"compress_research"`` si ya respondió.
    """
    last_message = state["researcher_messages"][-1]
    if last_message.tool_calls:
        return "tool_node"
    return "compress_research"


def construir_agente_mcp():
    """Construye y compila el agente de investigación con MCP (mismo grafo que el del Módulo 3)."""
    agent_builder_mcp = StateGraph(ResearcherState, output_schema=ResearcherOutputState)
    agent_builder_mcp.add_node("llm_call", llm_call_mcp)
    agent_builder_mcp.add_node("tool_node", tool_node_mcp)
    agent_builder_mcp.add_node("compress_research", compress_research_mcp)

    agent_builder_mcp.add_edge(START, "llm_call")
    agent_builder_mcp.add_conditional_edges(
        "llm_call",
        should_continue_mcp,
        {
            "tool_node": "tool_node",                  # ejecutar herramientas
            "compress_research": "compress_research",  # comprimir los hallazgos
        },
    )
    agent_builder_mcp.add_edge("tool_node", "llm_call")  # volver a razonar tras ejecutar la herramienta
    agent_builder_mcp.add_edge("compress_research", END)
    return agent_builder_mcp.compile()


# Grafo del agente con MCP (distinto del investigador web de la § 5: aquí las herramientas son las del servidor)
agent_mcp = construir_agente_mcp()


# =============================================================================
# 11. EVALUACIONES (Módulos 2, 3 y 5)
# =============================================================================

# ----- Módulo 2: scoping con jueces LLM -----
def construir_constructor_alcance() -> StateGraph:
    """Construye (sin compilar) el flujo de scoping: aclarar → (END | brief) → END."""
    builder = StateGraph(AgentState, input_schema=AgentInputState)
    builder.add_node("clarify_with_user", clarify_with_user)
    builder.add_node("write_research_brief", write_research_brief)
    builder.add_edge(START, "clarify_with_user")
    builder.add_edge("write_research_brief", END)
    return builder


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


criteria_2 = [
    "Busca un apartamento de 2 dormitorios y 2 baños en Chelsea, Flatiron o West Village",
    "Alquiler mensual por debajo de 7k",
    "Debe estar en un edificio con portero",
    "Idealmente con lavadora y secadora dentro de la vivienda, pero no es estricto",
    "Idealmente con gimnasio, pero no es estricto",
    "La fecha de mudanza es septiembre de 2025",
]


NOMBRE_DATASET_SCOPING = "deep_research_scoping_es"   # el curso usa «deep_research_scoping» (con ejemplos en inglés)


def crear_dataset_scoping(langsmith_client) -> str:
    """Crea (si no existe) el dataset de LangSmith con las conversaciones y sus criterios.

    Args:
        langsmith_client: Cliente de LangSmith (``langsmith.Client``).

    Returns:
        El nombre del dataset.
    """
    if not langsmith_client.has_dataset(dataset_name=NOMBRE_DATASET_SCOPING):
        dataset = langsmith_client.create_dataset(
            dataset_name=NOMBRE_DATASET_SCOPING,
            description="Dataset que mide la calidad de los briefs de investigación generados a partir de una conversación de entrada",
        )
        langsmith_client.create_examples(
            dataset_id=dataset.id,
            examples=[
                {"inputs": {"messages": conversation_1}, "outputs": {"criteria": criteria_1}},
                {"inputs": {"messages": conversation_2}, "outputs": {"criteria": criteria_2}},
            ],
        )
    return NOMBRE_DATASET_SCOPING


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


def lanzar_evaluacion_scoping(langsmith_client, grafo) -> Any:
    """Ejecuta el experimento de LangSmith: dataset → grafo → evaluadores.

    Args:
        langsmith_client: Cliente de LangSmith.
        grafo: Grafo compilado con checkpointer.

    Returns:
        El resultado de ``client.evaluate`` (los resultados se ven en la interfaz de LangSmith).
    """
    return langsmith_client.evaluate(
        crear_target_func(grafo),
        data=crear_dataset_scoping(langsmith_client),
        evaluators=[evaluate_success_criteria, evaluate_no_assumptions],
        experiment_prefix="Deep Research Scoping",
    )


# ----- Módulo 3: ¿continúa o para el investigador? (evaluación de un paso) -----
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


NOMBRE_DATASET_TERMINACION = "deep_research_agent_termination_es"   # el curso usa «deep_research_agent_termination»


def crear_dataset_terminacion(langsmith_client) -> str:
    """Crea (si no existe) el dataset de LangSmith con los dos escenarios de terminación.

    Args:
        langsmith_client: Cliente de LangSmith (``langsmith.Client``).

    Returns:
        El nombre del dataset.
    """
    if not langsmith_client.has_dataset(dataset_name=NOMBRE_DATASET_TERMINACION):
        dataset = langsmith_client.create_dataset(
            dataset_name=NOMBRE_DATASET_TERMINACION,
            description="Dataset que evalúa si un investigador decide con acierto seguir llamando a herramientas o parar.",
        )
        langsmith_client.create_examples(
            dataset_id=dataset.id,
            examples=[
                {"inputs": {"researcher_messages": messages_should_continue}, "outputs": {"next_step": "continue"}},
                {"inputs": {"researcher_messages": messages_should_stop}, "outputs": {"next_step": "stop"}},
            ],
        )
    return NOMBRE_DATASET_TERMINACION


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


def target_func_terminacion(inputs: dict) -> dict:
    """Función objetivo: ejecuta SOLO el nodo ``llm_call`` con los mensajes de entrada.

    Args:
        inputs: Entradas del ejemplo (``researcher_messages``).

    Returns:
        La salida del nodo (``{"researcher_messages": [respuesta]}``).
    """
    config = {"configurable": {"thread_id": uuid.uuid4()}}
    return researcher_agent.nodes["llm_call"].invoke(inputs, config=config)


def lanzar_evaluacion_terminacion(langsmith_client) -> Any:
    """Ejecuta el experimento de LangSmith: dataset → ``llm_call`` → ``evaluate_next_step``.

    Args:
        langsmith_client: Cliente de LangSmith.

    Returns:
        El resultado de ``client.evaluate`` (los resultados se ven en la interfaz de LangSmith).
    """
    return langsmith_client.evaluate(
        target_func_terminacion,
        data=crear_dataset_terminacion(langsmith_client),
        evaluators=[evaluate_next_step],
        experiment_prefix="Iteración del investigador",
    )


# ----- Módulo 5: ¿paraleliza el supervisor cuando toca y solo cuando toca? -----
# Dos escenarios simulados: el supervisor ya ha llamado a think_tool y ahora debe delegar.
# Los NOMBRES de las herramientas no cambian (los usa el modelo); los textos están traducidos.
should_parallelize = [
    HumanMessage(content="Compara la investigación profunda (deep research) de OpenAI con la de Gemini."),
    AIMessage(
        content="Necesito analizar esta petición para determinar si se puede paralelizar.",
        tool_calls=[
            {
                "name": "think_tool",
                "args": {
                    "reflection": "Es una tarea de comparación entre dos productos de IA distintos: la investigación profunda de OpenAI frente a la de Gemini."
                },
                "id": "call_think_1",
            }
        ],
    ),
    ToolMessage(
        content="Análisis completado: es una tarea de comparación entre dos productos de IA distintos: la investigación profunda de OpenAI frente a la de Gemini.",
        tool_call_id="call_think_1",
        name="think_tool",
    ),
]


should_not_parallelize = [
    HumanMessage(content="¿Cuáles son los tres mejores restaurantes chinos de Chelsea, en Manhattan?"),
    AIMessage(
        content="Voy a pensar si esta tarea requiere paralelización.",
        tool_calls=[
            {
                "name": "think_tool",
                "args": {
                    "reflection": "Es una tarea de clasificación/listado de restaurantes en una zona geográfica concreta (Chelsea, Manhattan)."
                },
                "id": "call_think_2",
            }
        ],
    ),
    ToolMessage(
        content="Análisis completado: es una tarea de clasificación/listado de restaurantes en una zona geográfica concreta (Chelsea, Manhattan).",
        tool_call_id="call_think_2",
        name="think_tool",
    ),
]


NOMBRE_DATASET_SUPERVISOR = "deep_research_supervisor_parallelism_es"   # el curso: «deep_research_supervisor_parallelism»


def crear_dataset_supervisor(langsmith_client) -> str:
    """Crea (si no existe) el dataset de LangSmith con los dos escenarios y el nº esperado de hilos.

    Args:
        langsmith_client: Un ``langsmith.Client``.

    Returns:
        El nombre del dataset.
    """
    if not langsmith_client.has_dataset(dataset_name=NOMBRE_DATASET_SUPERVISOR):
        dataset = langsmith_client.create_dataset(
            dataset_name=NOMBRE_DATASET_SUPERVISOR,
            description="Un dataset que evalúa si un supervisor decide con acierto cuándo paralelizar la investigación.",
        )
        langsmith_client.create_examples(
            dataset_id=dataset.id,
            examples=[
                {"inputs": {"supervisor_messages": should_parallelize}, "outputs": {"num_expected_threads": 2}},
                {"inputs": {"supervisor_messages": should_not_parallelize}, "outputs": {"num_expected_threads": 1}},
            ],
        )
    return NOMBRE_DATASET_SUPERVISOR


def evaluate_parallelism(outputs: dict, reference_outputs: dict) -> dict:
    """Evaluador: ¿el nº de llamadas a herramientas del supervisor coincide con el esperado?

    El nodo ``supervisor`` devuelve un ``Command``; LangSmith lo guarda bajo la clave ``"output"``, y la
    respuesta del modelo está en ``update["supervisor_messages"][-1]``.

    Args:
        outputs: Salida de la función objetivo (``{"output": Command}``).
        reference_outputs: Salida de referencia con ``num_expected_threads``.

    Returns:
        Diccionario ``{"key", "score"}`` de LangSmith.
    """
    tool_calls = outputs["output"].update["supervisor_messages"][-1].tool_calls
    return {
        "key": "correct_next_step",
        "score": len(tool_calls) == reference_outputs["num_expected_threads"],
    }


async def target_func_supervisor(inputs: dict) -> Command:
    """Función objetivo: ejecuta SOLO el nodo ``supervisor`` con los mensajes de entrada.

    Args:
        inputs: Diccionario con ``supervisor_messages``.

    Returns:
        El ``Command`` que devuelve el nodo.
    """
    config = {"configurable": {"thread_id": uuid.uuid4()}}
    return await supervisor_agent.nodes["supervisor"].ainvoke(inputs, config=config)


async def lanzar_evaluacion_supervisor(langsmith_client) -> Any:
    """Crea el dataset y lanza el experimento asíncrono en LangSmith (``aevaluate``).

    Args:
        langsmith_client: Un ``langsmith.Client``.

    Returns:
        El resultado de ``aevaluate``.
    """
    crear_dataset_supervisor(langsmith_client)
    return await langsmith_client.aevaluate(
        target_func_supervisor,
        data=NOMBRE_DATASET_SUPERVISOR,
        evaluators=[evaluate_parallelism],
        experiment_prefix="Paralelismo del supervisor",
    )

# =============================================================================
# 12. DEMOS (un mismo hilo: las cafeterías de San Francisco)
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
    print("\n===== M3 · Lecciones 1-2 · Herramientas (sin claves) =====")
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


def demo_alcance() -> None:
    """Lecciones 1-2: dos turnos en un mismo hilo (aclaración → brief). Necesita OPENAI_API_KEY."""
    print("\n===== M2 · Lecciones 1-2 · Scoping en dos turnos =====")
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
    print("\n===== M2 · Lección 3 · Evaluadores LLM-como-juez en local =====")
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


def demo_siguiente_paso() -> None:
    """Lección 4: ¿continúa o para el agente en cada escenario? (local; necesita la clave del investigador)."""
    print("\n===== M3 · Lección 4 · Evaluación de un paso (en local) =====")
    for nombre, mensajes, esperado in (
        ("should_continue", messages_should_continue, "continue"),
        ("should_stop", messages_should_stop, "stop"),
    ):
        salida = target_func_terminacion({"researcher_messages": mensajes})
        puntuacion = evaluate_next_step(salida, {"next_step": esperado})
        ultimo = salida["researcher_messages"][-1]
        print(f"\n{nombre}: esperado={esperado}  llamadas a herramientas={[c['name'] for c in ultimo.tool_calls]}")
        print(f"   {puntuacion['key']} = {puntuacion['score']}")


def demo_investigar_web() -> None:
    """Lecciones 1-3: una investigación completa (necesita Anthropic + OpenAI + Tavily; varias llamadas)."""
    print("\n===== M3 · Lecciones 1-3 · Investigación completa =====")
    faltan = [v for v in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "TAVILY_API_KEY") if not os.getenv(v)]
    if faltan:
        print(f"⏭  Omitida: faltan en el .env: {', '.join(faltan)}")
        return
    resultado = researcher_agent.invoke({"researcher_messages": [HumanMessage(content=BRIEF_EJEMPLO)]})
    mostrar_mensajes(resultado["researcher_messages"])
    print("\n===== compressed_research =====\n" + resultado["compressed_research"])


def _faltan_requisitos(claves: Sequence[str]) -> List[str]:
    """Lista lo que falta para una demo: ``npx`` y/o claves del entorno (sin mostrar nunca sus valores)."""
    faltan = [c for c in claves if not os.getenv(c)]
    if shutil.which("npx") is None:
        faltan.append("npx (instala Node.js)")
    if not DIRECTORIO_ARCHIVOS.is_dir():
        faltan.append(f"carpeta {DIRECTORIO_ARCHIVOS}")
    return faltan


async def _servidor_mcp() -> None:
    """Arranca el servidor MCP, lista sus herramientas y llama a dos de ellas sin usar ningún modelo."""
    print("Configuración MCP:", construir_config_mcp(DIRECTORIO_ARCHIVOS))
    print(f"Carpeta de documentos: {DIRECTORIO_ARCHIVOS}")
    print("Archivos:", sorted(p.name for p in DIRECTORIO_ARCHIVOS.iterdir()))

    herramientas = await obtener_herramientas()
    print(f"\n✓ {len(herramientas)} herramientas (incluida think_tool):")
    for h in herramientas:
        descripcion = " ".join(h.description.split())
        print(f"  - {h.name:28s} {descripcion[:77]}{'…' if len(descripcion) > 77 else ''}")

    por_nombre = {h.name: h for h in herramientas}
    print("\n--- list_allowed_directories ---")
    print(texto_de_contenido(await por_nombre["list_allowed_directories"].ainvoke({})))
    ruta = str(DIRECTORIO_ARCHIVOS / "coffee_shops_sf.md")
    print("\n--- read_file (primeros 300 caracteres) ---")
    contenido = await por_nombre["read_file"].ainvoke({"path": ruta})
    print(texto_de_contenido(contenido)[:300])


def demo_archivos() -> None:
    """Lección 1: el servidor MCP y sus herramientas (necesita Node/npx y conexión la primera vez; sin claves)."""
    print("\n===== M4 · Lección 1 · Servidor MCP de archivos =====")
    faltan = _faltan_requisitos([])
    if faltan:
        print(f"⏭  Omitida: falta {', '.join(faltan)}")
        return
    try:
        asyncio.run(asyncio.wait_for(_servidor_mcp(), timeout=120))
    except asyncio.TimeoutError:
        print(
            "⏱  El servidor MCP no respondió en 120 s. Causas habituales: npx sin conexión a npm (la primera vez "
            "descarga el paquete) o una red con proxy (el cliente MCP no pasa al subproceso todas tus variables "
            "de entorno; ver «Trampas» en la guía)."
        )


async def _investigar_archivos() -> None:
    """Ejecuta el agente completo con ``ainvoke`` y muestra la secuencia y la investigación comprimida."""
    resultado = await agent_mcp.ainvoke({"researcher_messages": [HumanMessage(content=BRIEF_EJEMPLO)]})
    mostrar_mensajes(resultado["researcher_messages"])
    print("\n===== compressed_research =====\n" + resultado["compressed_research"])


def demo_investigar_archivos() -> None:
    """Lecciones 1-2: investigación completa sobre los documentos locales (Anthropic + OpenAI + Node)."""
    print("\n===== M4 · Lecciones 1-2 · Investigación con MCP =====")
    faltan = _faltan_requisitos(["ANTHROPIC_API_KEY", "OPENAI_API_KEY"])
    if faltan:
        print(f"⏭  Omitida: falta {', '.join(faltan)}")
        return
    asyncio.run(_investigar_archivos())


def demo_paralelismo() -> None:
    """Lección 3: ¿cuántas llamadas a ConductResearch pide el supervisor en cada escenario? (necesita la clave)."""
    print("\n===== M5 · Lección 3 · Evaluación del paralelismo (en local) =====")
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("⏭  Omitida: falta ANTHROPIC_API_KEY en el .env.")
        return
    for nombre, mensajes, esperado in (
        ("should_parallelize", should_parallelize, 2),
        ("should_not_parallelize", should_not_parallelize, 1),
    ):
        comando = asyncio.run(target_func_supervisor({"supervisor_messages": mensajes}))
        puntuacion = evaluate_parallelism({"output": comando}, {"num_expected_threads": esperado})
        llamadas = comando.update["supervisor_messages"][-1].tool_calls
        print(f"\n{nombre}: esperado={esperado} hilos  llamadas={[c['name'] for c in llamadas]}")
        print(f"   {puntuacion['key']} = {puntuacion['score']}")


async def _supervisar() -> None:
    """Ejecuta el supervisor completo con ``ainvoke`` y muestra la secuencia y el balance."""
    resultado = await supervisor_agent.ainvoke({"supervisor_messages": [HumanMessage(content=BRIEF_EJEMPLO)]})
    mostrar_mensajes(resultado["supervisor_messages"])
    print(f"\nIteraciones del supervisor: {resultado['research_iterations']}")
    print(f"Notas: {len(resultado['notes'])}   Notas en bruto: {len(resultado['raw_notes'])}")


def demo_supervisar() -> None:
    """Lecciones 1-2: investigación multiagente completa (Anthropic + OpenAI + Tavily; MUCHAS llamadas)."""
    print("\n===== M5 · Lecciones 1-2 · Supervisor completo =====")
    faltan = [v for v in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "TAVILY_API_KEY") if not os.getenv(v)]
    if faltan:
        print(f"⏭  Omitida: faltan en el .env: {', '.join(faltan)}")
        return
    asyncio.run(_supervisar())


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


def demo_evaluacion() -> None:
    """Módulos 2, 3 y 5: lanza los tres experimentos en LangSmith (necesita LANGSMITH_API_KEY y los modelos)."""
    print("\n===== Evaluaciones en LangSmith (scoping, terminación y paralelismo) =====")
    faltan = [v for v in ("LANGSMITH_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY") if not os.getenv(v)]
    if faltan:
        print(f"⏭  Omitida: faltan en el .env: {', '.join(faltan)}")
        return
    from langsmith import Client

    cliente = Client(api_key=os.getenv("LANGSMITH_API_KEY"))
    lanzar_evaluacion_scoping(cliente, nuevo_alcance())
    lanzar_evaluacion_terminacion(cliente)
    asyncio.run(lanzar_evaluacion_supervisor(cliente))
    print("✓ Experimentos enviados. Ábrelos en LangSmith → Datasets & Experiments →",
          NOMBRE_DATASET_SCOPING, "|", NOMBRE_DATASET_TERMINACION, "|", NOMBRE_DATASET_SUPERVISOR)



# =============================================================================
# 13. PUNTO DE ENTRADA
# =============================================================================
DEMOS: Dict[str, Callable[[], None]] = {
    "herramientas": demo_herramientas,
    "estructura": demo_estructura,
    "alcance": demo_alcance,
    "juez": demo_juez,
    "siguiente_paso": demo_siguiente_paso,
    "investigar": demo_investigar_web,
    "archivos": demo_archivos,
    "investigar-archivos": demo_investigar_archivos,
    "paralelismo": demo_paralelismo,
    "supervisar": demo_supervisar,
    "informe": demo_informe,
    "evaluacion": demo_evaluacion,
}
POR_DEFECTO = ["herramientas", "estructura"]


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

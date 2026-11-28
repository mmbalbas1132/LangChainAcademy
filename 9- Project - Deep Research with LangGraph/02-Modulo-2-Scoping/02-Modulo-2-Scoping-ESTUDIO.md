# Módulo 2 · Scoping (definir el alcance) — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** todos los *prompts*, descripciones de campos de los esquemas, conversaciones y criterios de ejemplo y mensajes de salida de este documento y de su ejemplo final están en **español de España**. Los **nombres** de funciones, nodos (`clarify_with_user`, `write_research_brief`), campos del estado (`research_brief`, `supervisor_messages`…), claves de los evaluadores (`success_criteria_score`, `no_assumptions_score`) y etiquetas XML de los prompts se mantienen en inglés porque son identificadores técnicos. Excepciones inevitables: la documentación oficial y la interfaz de LangSmith están en inglés, y `get_buffer_string` antepone las etiquetas `Human:` y `AI:` a los mensajes (viene de LangChain).

> 📁 **Dónde ejecutar:** los fragmentos de las lecciones se ejecutan **en orden, en una misma sesión o archivo** (cada uno usa lo definido en los anteriores; el primero trae las importaciones). El ejemplo final (`02-Modulo-2-Ejemplo-Final.py`) no depende de ninguna ruta y **funciona lanzado desde cualquier carpeta**. Guía de preparación: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> **Curso:** *Project: Deep Research with LangGraph* (LangChain Academy) · **Módulo 2**
> **Qué es este documento:** reorganización *práctica* de `02-Modulo-2-Scoping.md` (que se conserva intacto en `_archivo/transcripciones-originales/`, con la transcripción completa del vídeo y el código fuente del repositorio).
> **Fuentes:** transcripción oficial del vídeo «Scoping», cuaderno `notebooks/1_scoping.ipynb` y código `src/deep_research_from_scratch/{state_scope.py, research_agent_scope.py, prompts.py}` de `langchain-ai/deep_research_from_scratch`, y, donde se indica con 📘, la documentación oficial.
> **Idioma del código:** comentarios, docstrings, *prompts* y mensajes al modelo en español de España (en el curso original los *prompts* están en inglés; se han traducido).
> **Requisito previo:** el curso supone conocimientos básicos de LangGraph y LangSmith (el vídeo de bienvenida lo dice). Entorno: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md). *El Módulo 1 del curso es solo un vídeo de visión general (resumido en la Bienvenida), por eso la carpeta del curso empieza en el 02.*

> ⚠️ **Qué está probado y qué no.** Todo lo que se ejecuta en esta guía se ha probado con un **modelo de chat simulado** (que devuelve respuestas fijas con la forma correcta) en `langgraph 1.2.18` / `langchain 1.4.7`. **No se ha probado con un modelo real** (`openai:gpt-4.1`) ni con LangSmith real (crear el dataset y lanzar `client.evaluate` necesitan tu cuenta). Las comprobaciones de la API de LangSmith (firmas de `evaluate`, `create_examples`…) se hicieron contra el SDK instalado, sin llamar a la red.

---

## Cómo usar esta guía

```
🎓 teoría (vídeo)  →  💻 código inmediato  →  🔍 lectura del resultado  →  📌 tabla de conceptos al terminar cada lección
```

| Icono | Significado |
|---|---|
| 🎓 | Teoría basada en la transcripción del vídeo |
| 💻 | Código (del cuaderno/repositorio del curso, traducido y comentado) |
| 🔍 | Qué ha pasado: lectura del código o del resultado |
| ⚠️ | Trampa, diferencia con el curso o limitación |
| 📘 | Ampliación de la documentación oficial (con URL en «Fuentes») |
| 📌 | Tabla de conceptos |

### Índice

| # | Lección | Qué aprenderás |
|---|---|---|
| 1 | [Aclarar la intención del usuario](#lección-1--aclarar-la-intención-del-usuario) | Por qué se hace *scoping*, el estado, los esquemas de salida estructurada y el nodo que decide si preguntar |
| 2 | [Generar el brief de investigación](#lección-2--generar-el-brief-de-investigación) | El nodo que convierte la conversación en un *brief*, el grafo completo y una ejecución de dos turnos |
| 3 | [Evaluar el scoping con LangSmith](#lección-3--evaluar-el-scoping-con-langsmith) | Dataset, dos evaluadores LLM-como-juez (criterios y suposiciones) y `evaluate` |
| — | [Resumen del módulo](#resumen-del-módulo-2) | Chuleta, trampas y lista de comprobación |
| — | [Ejemplo final integrador](#ejemplo-final-integrador-del-módulo-2) | Un programa que reúne todo el módulo |

---

## 0 · Preparación específica del módulo

| Necesidad | Para qué |
|---|---|
| `OPENAI_API_KEY` en el `.env` de la raíz | El curso usa `openai:gpt-4.1` para aclarar, escribir el brief y juzgar |
| `LANGSMITH_API_KEY` (opcional) | Trazar lo que se ejecuta y, sobre todo, crear el dataset y lanzar el experimento de la Lección 3. Sin ella, la Lección 3 se puede ver **en local** con `python 02-Modulo-2-Ejemplo-Final.py juez` |
| Python 3.11–3.13 | El repositorio declara `requires-python = ">=3.11,<3.14"` (ver la Bienvenida: tu entorno compartido usa 3.14) |
| Nada más | Este módulo no usa Tavily ni MCP |

### Mapa mental del módulo

```
   Mensajes del usuario
          │
          ▼
 ┌────────────────────┐   need_clarification = True
 │  clarify_with_user │ ───────────────────────────────►  END  (la pregunta se devuelve en `messages`)
 │  (salida estructur.)│
 └────────────────────┘
          │ need_clarification = False  (+ mensaje de verificación en `messages`)
          ▼
 ┌────────────────────┐
 │ write_research_brief│ ──►  `research_brief`  +  `supervisor_messages`  (para el Módulo 5)
 └────────────────────┘
          │
          ▼
         END

   Evaluación (Lección 3):  dataset (conversación + criterios) → grafo → evaluadores LLM-como-juez
                            → `success_criteria_score` y `no_assumptions_score` en LangSmith
```

---

## Lección 1 · Aclarar la intención del usuario

### 1.1 Por qué hacer *scoping* y cómo se prepara el entorno

🎓 **Teoría.** La definición del alcance (*scoping*) tiene **dos pasos**: **clarificar la intención** de la investigación con el usuario y **generar un *brief*** que el agente usará para sembrar y dirigir el proceso de investigación. El motivo: *los usuarios rara vez dan suficiente contexto en su petición inicial*. Se usa un modelo de chat con *prompt* para reunir más contexto y resolver ambigüedades **antes** de empezar: no se quiere hacer suposiciones, hacer todo el trabajo y que el usuario quede insatisfecho porque no se abordó lo que quería decir. En el vídeo se pide, además, tener configurada la clave de LangSmith: así se traza todo lo que se hace en los cuadernos y se pueden ejecutar evaluaciones (Lección 3).

🎓 **Teoría.** El primer *prompt* es `clarify_with_user_instructions`, el que se da al modelo para reunir el contexto necesario. Algo notable: se le pide una **salida estructurada** que indique si hace falta clarificación (un booleano), una pregunta de seguimiento si es así y, si no, un mensaje de verificación («vale, podemos empezar la investigación»). Ese esquema de salida **dirige el flujo posterior**.

💻 **Código** — `notebooks/1_scoping.ipynb` (celdas 1–2, traducido). Importaciones, configuración del modelo y el *prompt* de aclaración:

```python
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


_DIAS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
_MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def get_today_str() -> str:
    """Devuelve la fecha de hoy en español, p. ej. ``"sáb 31 oct 2026"``.

    El curso usa ``strftime("%a %b %-d, %Y")``; el modificador ``%-d`` no existe en Windows
    (lanza ``ValueError``) y los nombres saldrían en inglés. Esta versión es portable.
    """
    ahora = datetime.now()
    return f"{_DIAS[ahora.weekday()]} {ahora.day} {_MESES[ahora.month - 1]} {ahora.year}"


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
```

🔍 **Qué ha pasado.**
- El *prompt* lleva dos huecos que se rellenan con `.format`: `{messages}` (el historial de la conversación) y `{date}` (la fecha de hoy, para que el modelo sepa «cuándo es hoy»).
- Insiste en que, si ya se hizo una pregunta de aclaración, **casi nunca** hay que hacer otra (evita bucles de preguntas), y en no pedir lo que el usuario ya dio.
- Aunque el *prompt* dice «responde en JSON», lo que fuerza el formato no es el texto, sino `with_structured_output` (1.3).
- `crear_modelo` envuelve `init_chat_model` en una función para poder sustituirla al probar sin claves; `modelo_alcance` crea el modelo **la primera vez que se usa** (así puedes importar el archivo sin clave).

⚠️ **Diferencia con el curso: la fecha.** El curso define `get_today_str` con `datetime.now().strftime("%a %b %-d, %Y")`. El modificador `%-d` (día sin cero a la izquierda) es una extensión de la biblioteca C de Linux/macOS: **no existe en Windows**, donde se escribiría `%#d`, y los nombres salen en inglés. *No se ha probado en Windows desde aquí* (el contenedor es Linux); la versión de arriba evita el problema construyendo la fecha a mano y en español. Es una diferencia deliberada con el código del curso.

📘 **Ampliación oficial.** Los códigos de formato de `strftime` los resuelve la biblioteca C de cada plataforma, así que no todos son portables; la tabla de códigos garantizados está en la documentación de `datetime` (ver «Fuentes»).

### 1.2 Estado y esquemas de salida estructurada

🎓 **Teoría.** Los objetos de **estado** son centrales en LangGraph: son el mecanismo para guardar y pasar contexto entre las fases del flujo. Aquí se definen dos: `AgentInputState`, que hereda de `MessagesState` (el estado preconstruido con un único campo `messages` al que se puede añadir) y es lo único que recibe el sistema —la petición del usuario—, y `AgentState`, el estado **interno** del flujo, con varios campos más: algunos se usan en esta fase de *scoping* y otros más adelante. Además se definen los **esquemas** (clases Pydantic) para las salidas estructuradas de los pasos del flujo.

💻 **Código** — `notebooks/1_scoping.ipynb` (celda con `%%writefile ../src/deep_research_from_scratch/state_scope.py`, traducido):

```python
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
```

🔍 **Qué ha pasado.**
- `AgentInputState` solo tiene `messages`. `AgentState` añade `research_brief`, `supervisor_messages`, `raw_notes`, `notes` y `final_report`: son las «cajas» que irán rellenando las fases siguientes (el Módulo 5 usa `supervisor_messages` y `notes`; el Módulo 6, `final_report`).
- Los `Annotated[..., add_messages]` y `Annotated[..., operator.add]` son **reductores**: dicen cómo se combinan las actualizaciones de varios nodos (añadir a la lista en vez de sobrescribir).
- Cada `Field(description=...)` **lo ve el modelo** al generar la salida estructurada: por eso esas descripciones están en español y son precisas.
- El cuaderno usa `%%writefile` para volcar estas celdas a archivos de `src/`. Es cómodo porque, al ejecutar los cuadernos, se va poblando un paquete que luego se despliega con LangGraph (Módulo 6). En esta guía no hace falta: el ejemplo final es un solo archivo.

⚠️ **Detalle del código del curso.** En `AgentState` el curso escribe `raw_notes: Annotated[list[str], operator.add] = []` (y lo mismo con `notes`). Como `AgentState` es un `TypedDict`, ese `= []` **no actúa como valor por defecto del estado** (se comprobó en `langgraph 1.2.18`: el campo existe como anotación y la lista es solo un atributo de clase). Aquí se ha quitado para no dar a entender algo que no hace; el reductor `operator.add` sí funciona.

### 1.3 El nodo `clarify_with_user`: salida estructurada + `Command`

🎓 **Teoría.** Los nodos de LangGraph son **funciones**: reciben el estado y devuelven una actualización del estado. Este nodo enlaza el esquema `ClarifyWithUser` al modelo (`with_structured_output`) e invoca el modelo con el *prompt*, al que pasa los mensajes del estado y la fecha. La respuesta es un objeto con la forma del esquema. Si el modelo decide que hace falta más aclaración, se **va a `END`** y se devuelve la pregunta en `messages` (el usuario la ve). Si no hace falta, se **sigue a escribir el brief** y solo se añade a `messages` el mensaje de verificación (el usuario también lo ve).

💻 **Código** — `research_agent_scope.py` (traducido):

```python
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
```

🔍 **Qué ha pasado.**
- `Command(goto=..., update=...)` hace **dos cosas a la vez**: actualiza el estado (`update`) y decide el siguiente nodo (`goto`). Por eso no hace falta una arista condicional aparte.
- La anotación `Command[Literal["write_research_brief", "__end__"]]` no es decorativa: le dice a LangGraph a qué nodos puede ir este nodo (necesario para dibujar el grafo).
- `get_buffer_string` convierte la lista de mensajes en texto plano con las etiquetas `Human:` / `AI:`.

📘 **Ampliación oficial.** La documentación de LangGraph confirma el patrón: *«Use Command when you need to both update state and route to a different node»* y explica que hay que anotar el tipo de retorno con la lista de nodos de destino, necesario para dibujar el grafo y para que LangGraph sepa a qué nodos puede navegar. Advierte también de que `Command` solo añade aristas **dinámicas**: las aristas estáticas que salgan del mismo nodo se ejecutarían igualmente (por eso aquí `clarify_with_user` no tiene `add_edge` hacia otro nodo). Ver «Fuentes».

### 📌 Conceptos de la Lección 1

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| *Scoping* | Fase 1 del sistema: aclarar la petición y generar el brief | `clarify_with_user`, `write_research_brief` |
| Salida estructurada | Forzar al modelo a devolver un objeto con la forma de un esquema Pydantic | `modelo.with_structured_output(ClarifyWithUser)` |
| `Field(description=…)` | Descripción de cada campo que **ve el modelo** | `Field(description="…")` |
| `MessagesState` | Estado preconstruido con un campo `messages` al que se añade | `class AgentInputState(MessagesState)` |
| Estado de entrada vs. interno | Lo que recibe el sistema (`AgentInputState`) frente al estado completo (`AgentState`) | `StateGraph(AgentState, input_schema=AgentInputState)` |
| Reductor | Regla para combinar actualizaciones de un campo | `Annotated[list[str], operator.add]`, `add_messages` |
| `Command` | Actualizar el estado **y** elegir el siguiente nodo desde el propio nodo | `Command(goto=END, update={...})` |
| `get_buffer_string` | Mensajes → texto plano para meterlos en un prompt | `get_buffer_string(messages=state["messages"])` |

---

## Lección 2 · Generar el brief de investigación

### 2.1 El nodo `write_research_brief`

🎓 **Teoría.** La redacción del brief es directa. Se enlaza una **salida estructurada** con un único campo, `research_brief`, se invoca el modelo con los mensajes y la fecha y se le pasa un *prompt* que le dice que convierta esa lista de mensajes en un brief de investigación bien estructurado. El resultado se devuelve al estado en **dos sitios**: la clave `research_brief` (para tenerlo disponible más adelante, p. ej. en el informe final) y la lista `supervisor_messages`, que **leerá el supervisor** (Módulo 5) y sobre la que decidirá qué hacer.

💻 **Código** — el *prompt* de `prompts.py` y el nodo de `research_agent_scope.py` (traducidos):

```python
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
```

🔍 **Qué ha pasado.**
- El *prompt* contiene las reglas del buen brief: máxima concreción, tratar las dimensiones no indicadas como **abiertas** (no como preferencias supuestas), **no inventar** preferencias, distinguir *alcance de la investigación* de *preferencias del usuario*, redactar en **primera persona** y priorizar fuentes primarias/oficiales (y fuentes en el idioma de la consulta).
- El brief elimina información excesiva o irrelevante de la interacción inicial: el supervisor no recibe toda la charla, sino una pregunta limpia.
- El mensaje que se añade a `supervisor_messages` es `HumanMessage(content=f"{brief}.")`: es el primer mensaje del supervisor.

### 2.2 Montar el grafo

🎓 **Teoría.** El flujo es: se hace el paso de clarificación; se enruta condicionalmente a `END` (devolver una pregunta al usuario) o a escribir el brief si el contexto es suficiente. Como `clarify_with_user` ya decide el destino con `Command`, solo hay que añadir la arista de entrada (`START → clarify_with_user`) y la de salida (`write_research_brief → END`).

💻 **Código** — `research_agent_scope.py` (parte final) y celda de prueba del cuaderno:

```python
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


def nuevo_alcance():
    """Compila el flujo de scoping con memoria en proceso (necesaria para varios turnos en un hilo)."""
    return construir_constructor_alcance().compile(checkpointer=InMemorySaver())
```

🔍 **Qué ha pasado.**
- `StateGraph(AgentState, input_schema=AgentInputState)`: el grafo trabaja con el estado completo pero **solo acepta como entrada** `messages`.
- `scope_research` (sin checkpointer) es el objeto que el Módulo 6 registrará en `langgraph.json`; `nuevo_alcance()` compila con `InMemorySaver` para poder mantener una conversación de varios turnos en un hilo (`thread_id`) **en el cuaderno o en un script**.
- Se comprobó el dibujo del grafo: nodos `__start__`, `clarify_with_user`, `write_research_brief`, `__end__`; las dos salidas de `clarify_with_user` aparecen como aristas **condicionales** (punteadas).

### 2.3 Probarlo: dos turnos en un mismo hilo

🎓 **Teoría.** Se pasa un primer mensaje de usuario: «Quiero investigar cafeterías de San Francisco». El nodo `clarify_with_user` determina que falta información y responde con una pregunta (está bien: se le pide al usuario información de seguimiento). En el segundo turno el usuario aclara («evaluemos la calidad del café») y el sistema devuelve el mensaje de **verificación** («tengo suficiente información, continúo») y, además, escribe el **brief**. Como el hilo tiene *checkpointer*, el segundo turno ve la conversación del primero. Con la clave de LangSmith configurada, cada llamada al modelo queda trazada: se ve el *prompt* completo y la salida estructurada.

💻 **Código** — celdas de prueba del cuaderno (traducidas):

```python
def mostrar_mensajes(mensajes: Sequence[BaseMessage]) -> None:
    """Imprime una lista de mensajes de forma legible (sustituye a ``format_messages`` del curso)."""
    for m in mensajes:
        rol = {"human": "👤 Usuario", "ai": "🤖 Asistente"}.get(m.type, m.type)
        print(f"\n[{rol}]\n{m.content}")


grafo = nuevo_alcance()
hilo = {"configurable": {"thread_id": "1"}}

resultado = grafo.invoke(
    {"messages": [HumanMessage(content="Quiero investigar las mejores cafeterías de San Francisco.")]},
    config=hilo,
)
mostrar_mensajes(resultado["messages"])           # ← la pregunta de aclaración

resultado = grafo.invoke(
    {"messages": [HumanMessage(content="Evaluemos la calidad del café para decidir cuáles son las mejores cafeterías de San Francisco.")]},
    config=hilo,
)
mostrar_mensajes(resultado["messages"][-2:])      # ← la verificación
print(resultado["research_brief"])                # ← el brief
```

🔍 **Qué verás.** Primero una pregunta de aclaración (p. ej. qué criterio priorizar); después un mensaje de verificación y un `research_brief` en primera persona con todo lo que dijo el usuario y las dimensiones abiertas. *Con el modelo simulado se verificó el flujo (pregunta → verificación → brief), no la calidad del texto, que depende del modelo real.* El texto exacto variará entre ejecuciones.

### 📌 Conceptos de la Lección 2

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Brief de investigación | Pregunta de investigación detallada y sin suposiciones, a partir de la conversación | `ResearchQuestion.research_brief` |
| `supervisor_messages` | Lista de mensajes que lee el supervisor; el brief es su primer mensaje | `{"supervisor_messages": [HumanMessage(...)]}` |
| `input_schema` | Limita lo que acepta el grafo como entrada | `StateGraph(AgentState, input_schema=AgentInputState)` |
| Arista condicional con `Command` | El nodo decide el destino: no hace falta `add_conditional_edges` | `Command[Literal[...]]` |
| Checkpointer en memoria | Permite varios turnos en un mismo hilo | `compile(checkpointer=InMemorySaver())` + `thread_id` |
| Dimensiones abiertas | Aspectos no indicados por el usuario: se anotan como flexibles, no como preferencias | *prompt* de `transform_messages_into_research_topic_prompt` |

---

## Lección 3 · Evaluar el scoping con LangSmith

### 3.1 Por qué evaluar y cómo se monta el dataset

🎓 **Teoría.** Se ha construido solo **un componente** del sistema. ¿Cómo saber que funciona como se espera? Ahí entra la **evaluación**, y conviene ejecutarla **sobre subcomponentes mientras se construye** el sistema. Primer paso: un dataset pequeño, simplemente un conjunto de **conversaciones** como entradas y, como verdad de referencia, los **criterios** que un brief debería capturar de cada conversación. Así se pueden probar dos cosas: ¿el brief **captura todos los criterios**? y ¿**inventa o alucina** información fuera de los criterios dados? Ambas importan.

🎓 **Teoría.** El flujo de evaluación tiene tres pasos: **crear el dataset** a partir de los ejemplos, **escribir los evaluadores** y **ejecutar el experimento** con la API `evaluate` de LangSmith. Cada ejemplo de entrada pasa al flujo de *scoping*, que produce un brief; ese brief y los criterios se pasan a un evaluador que decide si cumple. Para ello se usa **LLM como juez**: un LLM juzga si el brief se ajusta a los criterios y produce una calificación.

💻 **Código** — celdas del cuaderno (conversaciones y criterios traducidos al español):

```python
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
```

⚠️ **Fallo del cuaderno original.** En `criteria_1` el curso olvida la **coma** tras `"Open to forms of investment beyond stocks and ETFs"`. En Python, dos cadenas literales seguidas se **unen en una sola**: la lista tenía 5 criterios en lugar de 6 y uno de ellos era una frase fusionada («…beyond stocks and ETFsInvestment account is a regular brokerage account»). Aquí está corregido.

💻 **Código** — creación del dataset con el cliente de LangSmith (`LANGSMITH_API_KEY` configurada):

```python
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
```

🔍 **Qué ha pasado.** Se crea el dataset solo si no existe (`has_dataset`) y se añaden los dos ejemplos entrada/salida: `inputs = {"messages": conversación}` y `outputs = {"criteria": criterios}`. En LangSmith aparece un dataset con esos ejemplos en la pestaña *Examples*. Se ha usado el nombre `deep_research_scoping_es` para no mezclar estos ejemplos en español con el dataset en inglés del curso si ya lo creaste. *Las firmas de `has_dataset`, `create_dataset` y `create_examples` se comprobaron contra `langsmith 0.14.12`; no se ejecutó la creación real (necesita tu cuenta).*

### 3.2 Evaluador 1: ¿el brief captura los criterios? (LLM-como-juez)

🎓 **Teoría.** Con el dataset hay que crear el **evaluador**. Aquí hay algo de arte, porque se usa un LLM como juez al que hay que hacer *prompting* con cuidado. Consejos que se aplican (el vídeo enlaza un artículo sobre ello): los **juicios binarios** de aprobado/suspenso suelen ser más fáciles que una puntuación multidimensional compleja; *prompts* bien estructurados; y dar **ejemplos** que cubran distintos escenarios. El *prompt* da pautas sobre cuándo un criterio está realmente capturado en el brief (lo menciona explícitamente) y cuándo no, con ejemplos.

🎓 **Teoría.** **En LangSmith, definir un evaluador es definir una función.** Con la API `evaluate` recibe dos entradas: las **salidas** de lo que se prueba (`outputs`) y las **salidas de referencia** del dataset (`reference_outputs`). Aquí se define un LLM con **salida estructurada** (un esquema con un booleano —¿está capturado?—, el razonamiento y el texto del criterio) y se ejecuta **en lote** (`batch`) sobre cada criterio de la lista. El resto del código calcula la fracción de criterios capturados: ese porcentaje es la puntuación. La `key` es el nombre de la métrica y lo que devuelve la función se registra en LangSmith.

💻 **Código** — *prompt*, esquema y evaluador (traducidos):

```python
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
```

🔍 **Qué ha pasado.**
- Cada criterio se juzga **por separado** (una llamada por criterio): evaluación enfocada y razonamiento propio de cada uno.
- `is_captured` es un booleano (juicio binario); el `reasoning` permite **auditar** al juez en LangSmith.
- El *prompt* termina con una regla de prudencia: ante la duda, «NO RECOGIDO».
- La puntuación es `capturados / total` (de 0.0 a 1.0).

📘 **Ampliación oficial.** La documentación de LangSmith confirma que un evaluador de código **puede aceptar cualquier subconjunto** de los argumentos `run`, `example`, `inputs`, `outputs` y `reference_outputs` (los **nombres** importan) y que puede devolver un diccionario `{"key": ..., "score": ...}` (o `"value"` para categorías), un número/booleano (métrica con el nombre de la función), una cadena o una lista de diccionarios para varias métricas. Ver «Fuentes».

### 3.3 Evaluador 2: ¿el brief inventa algo? (alucinación)

🎓 **Teoría.** Se sigue el mismo proceso para la **alucinación**: un LLM como juez comprueba si el brief ha inventado algo respecto a los criterios. La lógica es muy parecida: una función de evaluación y un esquema para estructurar la salida. Devuelve un diccionario con `key`, `score` y razonamiento.

💻 **Código**:

```python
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
```

🔍 **Qué ha pasado.** Aquí **no hay lote**: se hace una sola llamada con el brief y *todos* los criterios, y el juez devuelve un único booleano (`True` = sin suposiciones). Es una prueba **estricta**: ante la duda, «SUSPENSO».

### 3.4 Ejecutar el experimento con `evaluate`

🎓 **Teoría.** Todo se junta con `evaluate` de LangSmith: se pasa **una función objetivo** (toma un diccionario de entradas —las del dataset— y devuelve la salida del grafo, es decir, el estado), las **funciones evaluadoras** y un nombre de experimento. Por debajo, `evaluate` recorre el dataset, pasa cada entrada a la función objetivo, y pasa las salidas a cada evaluador junto con las salidas de referencia. En la interfaz se ven las entradas, las salidas de referencia, las salidas del grafo y las dos puntuaciones (`no_assumptions_score` y `success_criteria_score`); se puede abrir cada evaluación (*view evaluation run*) para ver el *prompt* del juez, su esquema, su puntuación y su razonamiento: así se **audita** al juez.

💻 **Código** — celda final del cuaderno:

```python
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
```

Uso (con `LANGSMITH_API_KEY` en el `.env`):

```python
from langsmith import Client

cliente = Client(api_key=os.getenv("LANGSMITH_API_KEY"))
lanzar_evaluacion(cliente, nuevo_alcance())
```

🔍 **Qué ha pasado.**
- La función objetivo usa un `thread_id` nuevo por ejemplo (`uuid.uuid4()`), para que los ejemplos no compartan conversación.
- `evaluate` registra en LangSmith las salidas y las puntuaciones; el experimento aparece en *Datasets & Experiments*.
- **Sin LangSmith** puedes hacer lo mismo en local: `python 02-Modulo-2-Ejemplo-Final.py juez` ejecuta el grafo y los dos evaluadores sobre las dos conversaciones e imprime las puntuaciones.
- *Se probó con el modelo simulado: el grafo y las dos funciones evaluadoras se ejecutan de punta a punta y devuelven `key`/`score` con la forma correcta. No se probó `client.evaluate` real.*

🎓 **Por qué se hace.** Es muy útil para poner a prueba cada componente del sistema mientras se construye: **no avances a construir un agente antes de saber que el *scoping* funciona** como esperas y de haberlo probado con un buen conjunto de ejemplos relevantes para tu aplicación. Un seguimiento rápido que propone el instructor: añade ejemplos al dataset (conversaciones simuladas de tu caso de uso) y compruébalos tú mismo.

### 📌 Conceptos de la Lección 3

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Dataset de LangSmith | Conjunto de ejemplos entrada/salida de referencia | `create_dataset`, `create_examples` |
| Criterios de éxito | Verdad de referencia: lo que un buen brief debe capturar | `{"criteria": [...]}` |
| LLM como juez | Un LLM puntúa la salida de otro componente | `with_structured_output(Criteria)` |
| Juicio binario | Aprobado/suspenso: más fácil de afinar que una puntuación multidimensional | `is_captured: bool`, `no_assumptions: bool` |
| Evaluador | Función `(outputs, reference_outputs) → {"key", "score"}` | `evaluate_success_criteria` |
| Función objetivo | Lo que se evalúa: recibe las entradas del ejemplo y devuelve la salida | `crear_target_func(grafo)` |
| `client.evaluate` | Ejecuta dataset → objetivo → evaluadores y registra el experimento | `lanzar_evaluacion` |
| Evaluar por componentes | Probar cada fase antes de seguir construyendo | demo `juez` / `evaluacion` |

---

## Resumen del Módulo 2

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Forzar al modelo a devolver un objeto con forma fija | `modelo.with_structured_output(MiEsquema)` |
| Que el modelo vea qué es cada campo | `Field(description="…")` en el esquema Pydantic |
| Actualizar el estado **y** elegir el siguiente nodo | `return Command(goto="nodo", update={...})` con `-> Command[Literal["nodo", "__end__"]]` |
| Terminar el grafo devolviendo una pregunta al usuario | `Command(goto=END, update={"messages": [AIMessage(content=pregunta)]})` |
| Que el grafo acepte solo `messages` como entrada | `StateGraph(AgentState, input_schema=AgentInputState)` |
| Varios turnos en una conversación | `compile(checkpointer=InMemorySaver())` + `config={"configurable": {"thread_id": "1"}}` |
| Pasar mensajes a un prompt como texto | `get_buffer_string(state["messages"])` |
| Una fecha que funcione en Windows | `get_today_str()` del ejemplo (no uses `%-d`) |
| Ver el flujo sin gastar tokens | `python 02-Modulo-2-Ejemplo-Final.py grafo esquemas` |
| Probar los evaluadores sin LangSmith | `python 02-Modulo-2-Ejemplo-Final.py juez` |
| Lanzar el experimento en LangSmith | `client.evaluate(target, data=dataset, evaluators=[...], experiment_prefix="…")` |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| `ValueError: Invalid format string` al calcular la fecha en Windows | `strftime("%-d")` no existe en Windows; usa `get_today_str()` del ejemplo (o `%#d` en Windows) |
| El grafo siempre acaba en la pregunta de aclaración | En un hilo nuevo la conversación solo tiene un mensaje; contesta en el **mismo** `thread_id` (y compila con checkpointer) |
| El segundo turno «no recuerda» el primero | Sin `checkpointer` o con otro `thread_id` cada llamada empieza de cero |
| `KeyError: 'research_brief'` al leer el resultado | Esa clave solo existe si `clarify_with_user` decidió continuar; si devolvió una pregunta, el grafo terminó antes y la clave no está en el resultado (se comprobó): usa `resultado.get("research_brief")` |
| Una lista de criterios con menos elementos de los esperados | Falta una coma entre cadenas: Python las une (el `criteria_1` del curso) |
| El evaluador falla con `KeyError: 'research_brief'` | Misma causa: el grafo terminó en una pregunta. Usa conversaciones con la aclaración ya hecha, como en el dataset |
| `has_dataset` devuelve `True` y no se añaden tus ejemplos | El dataset ya existe con otro contenido; cambia `NOMBRE_DATASET` o bórralo en LangSmith |
| `= []` en el estado «no funciona» como valor por defecto | Es un `TypedDict`: no admite valores por defecto; el reductor sí actúa |

### ✅ Lista de comprobación

- [ ] Vídeo «Scoping» visto y Lecciones 1–3 leídas
- [ ] Sé explicar por qué el *scoping* tiene dos pasos (aclarar y generar el brief) y qué problema resuelve
- [ ] Sé qué hace `with_structured_output` y por qué las `description` de los campos importan
- [ ] Sé enrutar con `Command(goto=…, update=…)` y por qué hay que anotar `Command[Literal[…]]`
- [ ] He ejecutado `python 02-Modulo-2-Ejemplo-Final.py` (demos `grafo`, `esquemas` y `scoping`)
- [ ] Sé qué son un dataset, un evaluador y una función objetivo en LangSmith
- [ ] He ejecutado `python 02-Modulo-2-Ejemplo-Final.py juez` (o la evaluación completa con LangSmith)
- [ ] Puedo explicar la diferencia entre «captura los criterios» y «no inventa suposiciones»

---

## Ejemplo final integrador del Módulo 2

Un programa autocontenido (`02-Modulo-2-Ejemplo-Final.py`) que implementa el *scoping* completo y su evaluación, con los *prompts* traducidos y sin depender del paquete `deep_research_from_scratch`.

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| `crear_modelo`, `modelo_alcance`, `MODELO_ALCANCE` | 1.1 | Modelo configurable en una línea, creado de forma perezosa |
| `get_today_str` | 1.1 | Fecha portable (sin `%-d`) y en español |
| `clarify_with_user_instructions` | 1.1 | *Prompt* de aclaración |
| `AgentInputState`, `AgentState`, `ClarifyWithUser`, `ResearchQuestion` | 1.2 | Estado y esquemas de salida estructurada |
| `clarify_with_user` | 1.3 | `with_structured_output` + `Command` |
| `transform_messages_into_research_topic_prompt`, `write_research_brief` | 2.1 | El brief |
| `construir_constructor_alcance`, `scope_research`, `nuevo_alcance` | 2.2 | El grafo |
| `demo_scoping` | 2.3 | Dos turnos en un hilo |
| `conversation_*`, `criteria_*`, `crear_dataset` | 3.1 | Dataset |
| `BRIEF_CRITERIA_PROMPT`, `Criteria`, `evaluate_success_criteria` | 3.2 | Juez de criterios |
| `BRIEF_HALLUCINATION_PROMPT`, `NoAssumptions`, `evaluate_no_assumptions` | 3.3 | Juez de suposiciones |
| `crear_target_func`, `lanzar_evaluacion`, `demo_juez`, `demo_evaluacion` | 3.4 | `evaluate` (en local o en LangSmith) |

### Código completo

```python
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
```

### Cómo ejecutarlo

Desde la carpeta del módulo (o desde cualquier otra, con la ruta completa), con el entorno activado:

```
python 02-Modulo-2-Ejemplo-Final.py                  # demos baratas: grafo, esquemas, scoping
python 02-Modulo-2-Ejemplo-Final.py grafo esquemas   # sin claves, sin coste
python 02-Modulo-2-Ejemplo-Final.py juez             # ejecuta los evaluadores en local (varias llamadas al modelo)
python 02-Modulo-2-Ejemplo-Final.py todo             # todas, incluida la evaluación en LangSmith
```

| Demo | Qué hace | Requisitos | Coste aproximado |
|---|---|---|---|
| `grafo` | Imprime nodos, aristas y el diagrama Mermaid | ninguno | 0 |
| `esquemas` | Muestra los campos y descripciones que ve el modelo | ninguno | 0 |
| `scoping` | Dos turnos (aclaración → brief) | `OPENAI_API_KEY` | 3 llamadas al modelo |
| `juez` | Grafo + 2 evaluadores sobre 2 conversaciones, en local | `OPENAI_API_KEY` | 2 briefs + (6 + 1) × 2 llamadas al juez |
| `evaluacion` | Crea el dataset y lanza `client.evaluate` | `OPENAI_API_KEY` + `LANGSMITH_API_KEY` | igual que `juez` + trazas |

🔍 **Qué verás.** `grafo` y `esquemas` imprimen estructura y no llaman a ningún modelo. `scoping` muestra la pregunta de aclaración y, tras la segunda respuesta, la verificación y el brief. `juez` imprime, por ejemplo, `success_criteria_score = 0.83` y, por criterio, `✓`/`✗`. *(Los números y textos dependen del modelo real; con el modelo simulado solo se verificó que el flujo y los formatos son correctos.)*

⚠️ **Avisos.**
- Para `evaluacion` hace falta `LANGSMITH_API_KEY`; si falta, la demo se **omite con un mensaje**.
- El dataset se llama `deep_research_scoping_es`; los resultados aparecen en LangSmith → *Datasets & Experiments*.
- Alternativa DeepSeek (cambiar `MODELO_ALCANCE`/`MODELO_JUEZ`): **sugerencia mía, no del curso y sin probar**; este módulo depende de `with_structured_output`.

---

## Fuentes

**Del curso**
- Transcripción del vídeo «Scoping», cuaderno `notebooks/1_scoping.ipynb` y código de `deep_research_from_scratch` (`state_scope.py`, `research_agent_scope.py`, `prompts.py`) — conservados en `_archivo/transcripciones-originales/02-Modulo-2-Scoping.md`.
- Repositorio: <https://github.com/langchain-ai/deep_research_from_scratch> (licencia MIT).

**Documentación oficial consultada (📘)**
- LangGraph · *Graph API* (uso de `Command`, anotación `Command[Literal[...]]` y aristas dinámicas): <https://docs.langchain.com/oss/python/langgraph/graph-api>
- LangSmith · *Code evaluator (SDK)* (argumentos `run`/`example`/`inputs`/`outputs`/`reference_outputs` y tipos de retorno): <https://docs.langchain.com/langsmith/code-evaluator-sdk>
- Python · `datetime`, *strftime() and strptime() behavior* (los códigos de formato dependen de la plataforma; no se pudo citar el texto desde aquí): <https://docs.python.org/3/library/datetime.html#strftime-and-strptime-behavior>

**Siguiente:** [Módulo 3 · Agente de investigación](../03-Modulo-3-Agente-de-Investigacion/03-Modulo-3-Agente-de-Investigacion-ESTUDIO.md)

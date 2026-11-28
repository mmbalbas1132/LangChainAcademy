# Módulo 5 · Supervisor de investigación — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** el *prompt* del supervisor, las descripciones de las herramientas `ConductResearch`/`ResearchComplete`, los escenarios de evaluación y los mensajes de salida están en **español de España**; el *prompt* pide además que los temas que delega el supervisor se redacten en español. Se mantienen en inglés los **identificadores técnicos**: nombres de herramientas (`ConductResearch`, `ResearchComplete`, `think_tool`, `tavily_search`), de nodos (`supervisor`, `supervisor_tools`), campos del estado (`supervisor_messages`, `notes`, `raw_notes`…) y etiquetas XML de los *prompts*. Excepciones inevitables: las páginas que devuelve Tavily suelen estar en inglés; la documentación oficial y las interfaces (LangSmith) también.

> 📁 **Dónde ejecutar:** los fragmentos de las lecciones se ejecutan **en orden, en un mismo archivo situado en la carpeta del módulo** (el primero carga el investigador del Módulo 3 desde su carpeta hermana). El ejemplo final (`05-Modulo-5-Ejemplo-Final.py`) **es autocontenido** —incluye el investigador— y funciona lanzado desde cualquier carpeta. Guía de preparación: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> **Curso:** *Project: Deep Research with LangGraph* (LangChain Academy) · **Módulo 5**
> **Qué es este documento:** reorganización *práctica* de `05-Modulo-5-Supervisor-de-Investigacion.md` (que se conserva intacto en `_archivo/transcripciones-originales/`, con el resumen del vídeo y el código fuente del repositorio).
> **Fuentes:** resumen del vídeo «Research Supervisor», cuaderno `notebooks/4_research_supervisor.ipynb`, código `multi_agent_supervisor.py`, `state_multi_agent_supervisor.py` y `prompts.py` de `langchain-ai/deep_research_from_scratch` y, donde se indica con 📘, la documentación oficial. De este módulo el archivo del curso solo conserva un **resumen** del vídeo (ideas clave), no la transcripción completa: lo que aquí se cuenta como «teoría» se limita a esas ideas.
> **Idioma del código:** comentarios, docstrings y *prompts* en español de España.
> **Requisito previo:** [Módulo 3](../03-Modulo-3-Agente-de-Investigacion/03-Modulo-3-Agente-de-Investigacion-ESTUDIO.md): los subagentes de este módulo son ese investigador.

> ⚠️ **Qué está probado y qué no.** Todo se ha ejecutado con **modelo de chat y cliente de Tavily simulados** (respuestas fijas con la forma correcta) en `langgraph 1.2.18` / `langchain 1.4.7` / `langchain-core 1.7.0`. Con ellos se comprobó: la secuencia del supervisor, el **paralelismo real** (dos investigadores con búsquedas de 1 s terminaron en 2,0 s en vez de ≥ 4 s), el tope de iteraciones, el comportamiento ante un error y el evaluador. **No se ha probado** con los modelos reales (`anthropic:claude-sonnet-4-6`, `openai:gpt-4.1`, `openai:gpt-4.1-mini`), ni con Tavily ni LangSmith reales: necesitan tus claves. Cómo decide un modelo real cuándo paralelizar se cuenta como lo cuenta el curso, no como verificado aquí.

---

## Cómo usar esta guía

```
🎓 teoría (vídeo)  →  💻 código inmediato  →  🔍 lectura del resultado  →  📌 tabla de conceptos al terminar cada lección
```

| Icono | Significado |
|---|---|
| 🎓 | Teoría basada en el resumen del vídeo |
| 💻 | Código (del cuaderno/repositorio del curso, traducido y comentado) |
| 🔍 | Qué ha pasado: lectura del código o del resultado |
| ⚠️ | Trampa, diferencia con el curso o limitación |
| 📘 | Ampliación de la documentación oficial (con URL en «Fuentes») |
| 📌 | Tabla de conceptos |

### Índice

| # | Lección | Qué aprenderás |
|---|---|---|
| 1 | [Por qué un supervisor](#lección-1--por-qué-un-supervisor) | Aislamiento de contexto, subagentes como herramientas, el *prompt* y el estado |
| 2 | [El supervisor como grafo](#lección-2--el-supervisor-como-grafo) | `supervisor`, `supervisor_tools`, paralelismo con `asyncio.gather` y sus límites |
| 3 | [Evaluar el paralelismo](#lección-3--evaluar-el-paralelismo) | ¿Paraleliza cuando toca y solo cuando toca? Escenarios, evaluador y `aevaluate` |
| — | [Resumen del módulo](#resumen-del-módulo-5) | Chuleta, trampas y lista de comprobación |
| — | [Ejemplo final integrador](#ejemplo-final-integrador-del-módulo-5) | Un programa que reúne todo el módulo |

---

## 0 · Preparación específica del módulo

| Necesidad | Para qué |
|---|---|
| `ANTHROPIC_API_KEY` en el `.env` de la raíz | El supervisor y los investigadores del curso son `anthropic:claude-sonnet-4-6` |
| `OPENAI_API_KEY` | Resumir páginas (`openai:gpt-4.1-mini`) y comprimir (`openai:gpt-4.1`) dentro de cada investigador |
| `TAVILY_API_KEY` | Motor de búsqueda de los investigadores |
| `LANGSMITH_API_KEY` (opcional) | Trazas y la evaluación de la Lección 3 en LangSmith |
| Python 3.11–3.13 | El repositorio declara `requires-python = ">=3.11,<3.14"` (ver la Bienvenida) |

💸 **Coste.** Una ejecución completa lanza **varios investigadores**, y cada uno hace varias búsquedas, resúmenes y una compresión. Es la parte del curso que más llamadas consume hasta ahora. 📘 Anthropic, al describir su propio sistema de investigación multiagente, afirma que «los sistemas multiagente usan unas 15 veces más tokens que los chats» y que por eso solo compensan en tareas de alto valor. Las demos baratas de este módulo son `estructura` (0 llamadas) y `paralelismo` (2 llamadas al supervisor).

### Mapa mental del módulo

```
                 ┌──────────────────────── bucle del supervisor ────────────────────────┐
  brief ─►  supervisor ──► supervisor_tools ──(¿terminar?)── sí ──► END  (notes = mensajes de herramienta)
               ▲  (decide con ConductResearch /      │
               │   ResearchComplete / think_tool)    ├─ think_tool        : reflexión (síncrona)
               │                                     └─ ConductResearch×N : N investigadores EN PARALELO (asyncio.gather)
               └──────────────── ToolMessages ◄───────────── cada uno devuelve su compressed_research
                                                              (contexto aislado, el del Módulo 3)
```

---

## Lección 1 · Por qué un supervisor

### 1.1 Aislamiento de contexto y subagentes como herramientas

🎓 **Teoría (ideas clave del vídeo).** Un sistema multiagente en el que un **supervisor delega temas en subagentes de investigación en paralelo**, cada uno con su **contexto aislado**. El motivo es el **aislamiento de contexto**: evitar el *context clash* (choque de contexto) que aparece al meter varios subtemas en una sola ventana. Los subagentes se llaman **como herramienta** (`ConductResearch`) y `ResearchComplete` marca el final. La comunicación subagente → supervisor se hace con el **`compressed_research` dentro de un mensaje de herramienta**. Y una advertencia de diseño: hay que **sesgar el *prompt* hacia un único agente**; el multiagente solo compensa con subtemas claros y sin solapamiento.

📘 **Ampliación oficial.** El artículo de ingeniería de Anthropic sobre su sistema de investigación describe el mismo patrón («orquestador-trabajadores»: un agente líder coordina y delega en subagentes que operan en paralelo con sus propias ventanas de contexto), incluye reglas de escalado de esfuerzo en el *prompt* («la búsqueda de un dato simple requiere solo 1 agente con 3–10 llamadas a herramientas»), dice que el agente líder lanza 3–5 subagentes en paralelo en vez de en serie y señala que los dominios en los que los agentes deben compartir contexto o tienen muchas dependencias entre sí «no son buenos para los sistemas multiagente hoy». Ver «Fuentes».

### 1.2 El investigador que se reutiliza

🎓 **Teoría.** Los subagentes son **el agente investigador del Módulo 3**, sin cambios. El supervisor lo invoca una vez por cada tema delegado.

💻 **Código** — cabecera del programa. Por brevedad, **en esta guía** el investigador se carga desde el ejemplo del Módulo 3 (el ejemplo final de este módulo lo trae copiado y es autocontenido):

```python
import asyncio
import importlib.util
import operator
import os
import sys
import uuid
from functools import lru_cache
from pathlib import Path
from typing import Any, List, Sequence

from dotenv import load_dotenv
from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
    filter_messages,
)
from langchain_core.tools import tool
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.types import Command
from pydantic import BaseModel, Field
from typing_extensions import Annotated, Literal, TypedDict

load_dotenv()  # ANTHROPIC_API_KEY, OPENAI_API_KEY, TAVILY_API_KEY, LANGSMITH_*… (busca el .env hacia arriba)


def cargar_modulo3():
    """Carga el ejemplo del Módulo 3 (su nombre empieza por un número, así que no se puede ``import``ar)."""
    ruta = Path(__file__).resolve().parent.parent / "03-Modulo-3-Agente-de-Investigacion" / "03-Modulo-3-Ejemplo-Final.py"
    spec = importlib.util.spec_from_file_location("modulo3", ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


modulo3 = cargar_modulo3()
researcher_agent = modulo3.researcher_agent      # el agente investigador (grafo compilado)
think_tool = modulo3.think_tool                  # la herramienta de reflexión
crear_modelo = modulo3.crear_modelo
get_today_str = modulo3.get_today_str
mostrar_mensajes = modulo3.mostrar_mensajes
BRIEF_EJEMPLO = modulo3.BRIEF_EJEMPLO

MODELO_SUPERVISOR = "anthropic:claude-sonnet-4-6"   # el supervisor que delega (el del curso)


@lru_cache(maxsize=1)
def modelo_supervisor():
    """Modelo del supervisor (creado la primera vez que se usa)."""
    return crear_modelo(MODELO_SUPERVISOR)
```

🔍 **Qué ha pasado.** El supervisor y el investigador **comparten** `think_tool`; el modelo del supervisor se define en una constante de una línea y se crea de forma perezosa.

### 1.3 El *prompt* del supervisor

🎓 **Teoría.** El *prompt* hace tres cosas: explica las herramientas (con la instrucción de **hacer varias llamadas a `ConductResearch` en una sola respuesta** para paralelizar y un máximo de agentes simultáneos), fija presupuestos (**sesgo hacia un solo agente**, parar cuando pueda responder con confianza, tope de llamadas) y da **reglas de escalado**: una lista o clasificación → 1 subagente; una comparación → un subagente por elemento comparado, con subtemas distintos y sin solapamiento.

💻 **Código** — `prompts.py` (traducido):

```python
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
```

🔍 **Qué ha pasado.**
- Los marcadores `{date}`, `{max_concurrent_research_units}` y `{max_researcher_iterations}` se rellenan con `.format` en el nodo `supervisor`.
- Tres recordatorios importantes: cada `ConductResearch` crea un agente dedicado; **otro agente redactará el informe final** (el supervisor solo reúne información); y los subagentes **no ven el trabajo de los demás**, así que cada tema debe describirse completo y sin siglas.

⚠️ **Línea añadida respecto al curso.** «Redacta los temas de investigación en español», para que los investigadores reciban el tema en el idioma del resto de *prompts*. El resto es traducción fiel.

### 1.4 El estado y las herramientas de delegación

🎓 **Teoría.** `ConductResearch` y `ResearchComplete` no son funciones: son **clases Pydantic decoradas con `@tool`**. El modelo las "llama" como a cualquier herramienta, pero el nodo `supervisor_tools` no las ejecuta como una función: **interpreta la llamada** (lanza un investigador, o termina).

💻 **Código** — `state_multi_agent_supervisor.py` (traducido):

```python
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
```

🔍 **Qué ha pasado.**
- `SupervisorState` tiene `supervisor_messages` (con reductor `add_messages`), el `research_brief`, `notes` y `raw_notes` (que **se acumulan** con `operator.add`) y el contador `research_iterations`.
- La descripción del campo `research_topic` es la que lee el modelo: pide **un único tema descrito con mucho detalle (al menos un párrafo)**.
- El modelo ve tres herramientas: `ConductResearch` (argumento `research_topic`), `ResearchComplete` (sin argumentos) y `think_tool` (`reflection`).

⚠️ **Valores por defecto en un `TypedDict`.** El curso escribe `notes: ... = []`, `research_iterations: int = 0` y `raw_notes: ... = []` dentro de la clase. En un `TypedDict` **eso no actúa como valor por defecto del estado** (se comprobó en `langgraph 1.2.18`: la clave `n: int = 0` llegó **ausente** al nodo; la lista solo queda como atributo de clase). Aquí se han quitado, y el código ya usa `state.get("research_iterations", 0)`.

⚠️ **Un nombre que se pisa.** En el curso la lista de herramientas se llama `supervisor_tools` y **el nodo `async def supervisor_tools` definido después usa el mismo nombre**, de modo que el nodo "tapa" la lista. Funciona porque el modelo se enlaza antes, pero confunde; aquí la lista se llama `herramientas_supervisor`.

### 📌 Conceptos de la Lección 1

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Aislamiento de contexto | Cada subagente tiene su propia ventana: se evita el *context clash* | un `researcher_agent.ainvoke` por tema |
| Subagente como herramienta | El supervisor "llama" a un agente igual que a una herramienta | `ConductResearch` |
| Herramienta de cierre | Marca el final de la supervisión | `ResearchComplete` |
| Sesgo hacia un agente | Paralelizar solo con subtemas claros y sin solapamiento | `Hard Limits` y `Scaling Rules` del *prompt* |
| Reglas de escalado | Lista → 1 agente; comparación → 1 por elemento | `Scaling Rules` |
| Tope de paralelismo | Máximo de agentes simultáneos, dicho al modelo en el *prompt* | `max_concurrent_researchers` |
| Clase Pydantic como herramienta | `@tool` sobre un `BaseModel`: esquema sin función | `@tool class ConductResearch(BaseModel)` |
| `compressed_research` como mensaje | El subagente devuelve su resultado como `ToolMessage` | `ToolMessage(content=result["compressed_research"])` |

---

## Lección 2 · El supervisor como grafo

### 2.1 Configuración y notas

🎓 **Teoría.** El supervisor usa el mismo modelo de investigación con sus tres herramientas enlazadas. Hay dos constantes: `max_researcher_iterations` (tope de iteraciones del bucle) y `max_concurrent_researchers` (máximo de investigadores en paralelo, que se pasa al *prompt*). Al terminar, las **notas** de la investigación se recogen de los mensajes de herramienta.

💻 **Código** — `multi_agent_supervisor.py` (traducido):

```python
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
```

⚠️ **`max_concurrent_researchers` es solo una petición al modelo.** Se inyecta en el *prompt* («usa como máximo N agentes en paralelo»), pero **el código no lo hace cumplir**: si el modelo pidiera 5 llamadas a `ConductResearch`, `supervisor_tools` lanzaría 5 investigadores. Para hacerlo cumplir habría que recortar la lista `conduct_research_calls` (*sugerencia mía, no del curso, sin probar*).

⚠️ **`notes` incluye las reflexiones.** `get_notes_from_tool_calls` recoge el contenido de **todos** los `ToolMessage`, y los de `think_tool` también lo son. Se comprobó: en una ejecución simulada con 2 reflexiones y 2 investigadores, `notes` tuvo **4 entradas**, dos de ellas del tipo «Reflexión registrada: …». Quien redacte el informe final recibirá esas reflexiones mezcladas con los hallazgos. (La demo `estructura` lo enseña sin claves.)

⚠️ **Comentario engañoso del curso.** El código dice que `max_researcher_iterations` es el máximo de iteraciones «de los agentes investigadores individuales»; en realidad **cuenta las vueltas del bucle del supervisor** (`research_iterations`).

### 2.2 Los nodos `supervisor` y `supervisor_tools`

🎓 **Teoría.** Dos nodos. **`supervisor`** analiza el brief y el progreso, decide qué investigar y devuelve un **`Command`** que lleva a `supervisor_tools` y actualiza el estado (añade su respuesta y suma 1 a `research_iterations`). **`supervisor_tools`** ejecuta las decisiones: si debe terminar (se superó el tope, no hubo llamadas a herramientas, o se llamó a `ResearchComplete`) vuelve con `goto=END` y las notas; si no, ejecuta **todas** las llamadas: las de `think_tool` en secuencia y las de `ConductResearch` **a la vez con `asyncio.gather`**, y devuelve un `ToolMessage` por cada una con el `compressed_research` del subagente, más las notas en bruto.

📘 **Ampliación oficial.** `Command` (documentación de LangGraph) permite que un nodo **actualice el estado y decida el siguiente nodo en una sola devolución** (`update=` y `goto=`). Y `asyncio.gather` (documentación de Python): con `return_exceptions=False`, la primera excepción «se propaga inmediatamente a la tarea que espera» y las demás corrutinas **no se cancelan**. Ver «Fuentes».

💻 **Código** — `multi_agent_supervisor.py` (traducido):

```python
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
```

🔍 **Qué ha pasado.**
- `supervisor` pasa al modelo el *prompt* de sistema (con fecha y límites) más el historial, y devuelve **siempre** `goto="supervisor_tools"`.
- `supervisor_tools` mira solo **el último mensaje**. Si hay `ResearchComplete`, termina **sin ejecutar** el resto de llamadas de ese mensaje.
- Cada investigador recibe como entrada el tema delegado **dos veces**: como mensaje humano y en `research_topic` (que el compresor del Módulo 3 usa; en el curso original no se rellenaba, ver el Módulo 3).
- `"\n".join(result.get("raw_notes", []))` junta las notas en bruto de cada investigador en un solo texto.
- El **bloque `try`** envuelve todo: ante cualquier error, el supervisor **imprime el error y termina**.
- El paralelismo funciona aunque `researcher_agent` tiene nodos síncronos: LangGraph los ejecuta en hilos al invocarlo con `ainvoke`. Se midió: dos investigadores cuyas búsquedas tardaban 1 s cada una (2 búsquedas por investigador) terminaron en **2,0 s**, no en 4 s.

⚠️ **Tres comportamientos que conviene conocer (comprobados con modelo simulado):**
1. **El tope cuenta respuestas, no rondas.** Con un supervisor que nunca termina (siempre pide `ConductResearch`), hubo **6 respuestas del supervisor pero solo 5 investigadores lanzados**: al llegar la 6.ª, `research_iterations` vale 6 ≥ `max_researcher_iterations` y sus llamadas **se descartan sin ejecutar**. Las iteraciones incluyen las de `think_tool`, así que un supervisor que reflexiona antes de cada delegación hace aún menos rondas.
2. **Los errores se tragan.** Si un investigador lanza una excepción, el supervisor imprime `Error en supervisor_tools: …`, **termina sin relanzar** y devuelve el estado como si nada (en la prueba: `notes` vacío). Quien llame al grafo no recibe ninguna excepción: hay que mirar la salida o las trazas. Además, por la semántica de `gather` (📘), los demás investigadores en curso **siguen ejecutándose** en segundo plano aunque el supervisor ya haya terminado.
3. **`nest_asyncio`.** El archivo del repositorio aplica `nest_asyncio` si detecta IPython (para ejecutar `async` dentro de un cuaderno). Aquí se ha omitido: en un script no hace falta, y en Jupyter basta con usar `await` directamente en la celda.

### 2.3 El grafo y su ejecución

💻 **Código** — el grafo (dos nodos, sin aristas entre ellos porque las decide el `Command`):

```python
def construir_supervisor():
    """Construye y compila el grafo del supervisor (dos nodos: ``supervisor`` ↔ ``supervisor_tools``)."""
    supervisor_builder = StateGraph(SupervisorState)
    supervisor_builder.add_node("supervisor", supervisor)
    supervisor_builder.add_node("supervisor_tools", supervisor_tools)
    supervisor_builder.add_edge(START, "supervisor")
    return supervisor_builder.compile()


# Es el grafo que expondría ``langgraph.json`` (sin checkpointer: lo pone la plataforma)
supervisor_agent = construir_supervisor()
```

🔍 **Qué ha pasado.** Solo hay una arista fija, `START → supervisor`; el resto del camino (`supervisor → supervisor_tools → supervisor | END`) lo marcan los `goto` de los `Command`, por eso `get_graph()` las dibuja como **condicionales**: LangGraph las deduce de la anotación `Command[Literal["supervisor_tools"]]` / `Command[Literal["supervisor", "__end__"]]` de cada nodo (comprobado: `supervisor → supervisor_tools`, `supervisor_tools → supervisor` y `supervisor_tools → __end__`). Sin esas anotaciones el dibujo no mostraría las flechas.

💻 **Código** — ejecución (necesita las tres claves; es asíncrono, se lanza con `ainvoke`):

```python
async def supervisar() -> None:
    resultado = await supervisor_agent.ainvoke({"supervisor_messages": [HumanMessage(content=BRIEF_EJEMPLO)]})
    mostrar_mensajes(resultado["supervisor_messages"])
    print(f"\nIteraciones del supervisor: {resultado['research_iterations']}")
    print(f"Notas: {len(resultado['notes'])}   Notas en bruto: {len(resultado['raw_notes'])}")


asyncio.run(supervisar())
```

🔍 **Qué verás.** Con un modelo real, una secuencia como `think_tool` → una o varias llamadas a `ConductResearch` → `think_tool` → `ResearchComplete`, con los resultados comprimidos de los subagentes entre medias. *Con los modelos simulados se verificó la secuencia, el paso de los resultados de los subagentes al supervisor y el estado final; el reparto real de temas depende del modelo.* El *prompt* recomienda **un solo investigador** para listas y clasificaciones y uno por elemento en las comparaciones; qué reparto hace el modelo real con el *brief* de ejemplo no se ha probado aquí.

### 📌 Conceptos de la Lección 2

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| `Command` | Un nodo actualiza el estado y decide el siguiente nodo a la vez | `Command(goto=…, update={…})` |
| Condiciones de salida | Terminar por tope, por falta de llamadas o por `ResearchComplete` | `exceeded_iterations or no_tool_calls or research_complete` |
| Paralelismo | Varios investigadores a la vez | `await asyncio.gather(*coros)` |
| `researcher_agent.ainvoke` | Lanza un subagente con su propio contexto | `{"researcher_messages": [...], "research_topic": ...}` |
| `ToolMessage` como canal | El resultado del subagente vuelve al supervisor como mensaje de herramienta | `ToolMessage(content=result["compressed_research"], …)` |
| `notes` / `raw_notes` | Hallazgos comprimidos / notas en bruto, acumulados con `operator.add` | `get_notes_from_tool_calls`, `all_raw_notes` |
| Contador de iteraciones | Cuenta vueltas del supervisor (no rondas de investigación) | `research_iterations` |
| Errores tragados | `except Exception` imprime y termina | `print(f"Error en supervisor_tools: {e}")` |

---

## Lección 3 · Evaluar el paralelismo

### 3.1 Qué se evalúa

🎓 **Teoría.** La evaluación responde: **¿paraleliza el supervisor cuando toca (comparar OpenAI con Gemini) y no cuando no toca (los mejores restaurantes en Chelsea)?** Es una evaluación de **un solo paso** como la del Módulo 3: se ejecuta únicamente el nodo `supervisor` con un historial simulado y se cuenta cuántas llamadas a `ConductResearch` hace.

### 3.2 Los dos escenarios

💻 **Código** — celda del cuaderno (traducida; los *nombres* de las herramientas no cambian):

```python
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
```

🔍 **Qué ha pasado.** Cada escenario termina justo después de que el supervisor ha llamado a `think_tool` y ha recibido su respuesta: el siguiente paso del modelo es **delegar**. En el primero se esperan **2** hilos (uno por producto comparado); en el segundo, **1**.

### 3.3 Dataset, evaluador y `aevaluate`

🎓 **Teoría.** Como en los módulos anteriores: un dataset de LangSmith con los mensajes como entrada y `num_expected_threads` como salida de referencia; una **función objetivo asíncrona** que ejecuta el nodo `supervisor` (`supervisor_agent.nodes["supervisor"].ainvoke`) y un **evaluador** que compara el número de llamadas con el esperado. Como la función objetivo es `async`, el experimento se lanza con **`aevaluate`**.

💻 **Código** — celdas del cuaderno (traducidas):

```python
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
```

Uso en local (sin LangSmith; necesita solo la clave del supervisor) y en LangSmith:

```python
for nombre, mensajes, esperado in (
    ("should_parallelize", should_parallelize, 2),
    ("should_not_parallelize", should_not_parallelize, 1),
):
    comando = asyncio.run(target_func_supervisor({"supervisor_messages": mensajes}))
    puntuacion = evaluate_parallelism({"output": comando}, {"num_expected_threads": esperado})
    print(nombre, puntuacion)

from langsmith import Client

asyncio.run(lanzar_evaluacion_supervisor(Client(api_key=os.getenv("LANGSMITH_API_KEY"))))
```

🔍 **Qué ha pasado.**
- El nodo `supervisor` **devuelve un `Command`**, no un diccionario; por eso el evaluador lee `outputs["output"].update["supervisor_messages"][-1].tool_calls` (el evaluador del curso lo lee de la clave `"output"`, que es donde LangSmith deja lo que devuelve la función objetivo cuando no es un diccionario). En local se simula con `{"output": comando}`.
- `config = {"configurable": {"thread_id": uuid.uuid4()}}` no cambia nada aquí (el grafo no lleva *checkpointer*); el curso lo incluye.
- *Se comprobó con el modelo simulado que la función objetivo y el evaluador se ejecutan y puntúan; no se ejecutó `aevaluate` real ni se probó cuántos hilos pide `claude-sonnet-4-6` en cada escenario.*

### 📌 Conceptos de la Lección 3

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Evaluación de un paso | Probar un nodo con un historial simulado | `supervisor_agent.nodes["supervisor"].ainvoke(...)` |
| Escenario "debe paralelizar" | Comparación de dos productos → 2 hilos | `should_parallelize` |
| Escenario "no debe" | Clasificación en una zona → 1 hilo | `should_not_parallelize` |
| Evaluador determinista | Cuenta llamadas y compara con lo esperado | `len(tool_calls) == num_expected_threads` |
| Salida `Command` | El evaluador la lee de `update[...]` | `outputs["output"].update["supervisor_messages"]` |
| `aevaluate` | Versión asíncrona de `evaluate` para funciones objetivo `async` | `await client.aevaluate(...)` |

---

## Resumen del Módulo 5

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Delegar un tema en un subagente | Una llamada a `ConductResearch(research_topic=…)` del modelo |
| Paralelizar | Varias llamadas a `ConductResearch` en **una** respuesta |
| Lanzar los subagentes a la vez | `await asyncio.gather(*[researcher_agent.ainvoke(...) for … in …])` |
| Pasar un resultado al supervisor | `ToolMessage(content=result["compressed_research"], tool_call_id=…)` |
| Actualizar estado y elegir el siguiente nodo | `return Command(goto="supervisor", update={…})` |
| Terminar | `Command(goto=END, …)` o llamar a `ResearchComplete` |
| Limitar las vueltas | `max_researcher_iterations` (cuenta respuestas del supervisor) |
| Recoger las notas | `get_notes_from_tool_calls(supervisor_messages)` |
| Probar un solo nodo | `grafo.nodes["supervisor"].ainvoke(entrada, config=…)` |
| Ver el módulo sin gastar tokens | `python 05-Modulo-5-Ejemplo-Final.py estructura` |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| `notes` trae reflexiones de `think_tool` | `get_notes_from_tool_calls` recoge todos los `ToolMessage`; filtra por `name == "ConductResearch"` si solo quieres hallazgos (*sugerencia mía, sin probar*) |
| Se lanzan más investigadores de los esperados | `max_concurrent_researchers` solo va en el *prompt*; el código no lo impone |
| La investigación «termina» sin avisar | `except Exception` imprime el error y cierra el bucle; revisa la salida y las trazas |
| Un investigador sigue trabajando tras un error | `asyncio.gather` no cancela los demás al propagarse una excepción |
| Se ejecutan menos rondas de las esperadas | El tope cuenta respuestas del supervisor (incluidas las de `think_tool`); la última tanda se descarta |
| `RuntimeError: asyncio.run() cannot be called from a running event loop` | Estás en Jupyter (hay un bucle activo): usa `await` en la celda |
| El nodo `supervisor` "no devuelve un diccionario" | Devuelve un `Command`: lee `.update[...]` y `.goto` |
| El supervisor delega siempre en un solo agente | Es el sesgo del *prompt*; en comparaciones debería repartir (a verificar con tu modelo) |
| Los subagentes duplican trabajo | El tema delegado debe ser completo e independiente: no ven el trabajo de los demás |
| Coste inesperado | Cada subagente es una investigación completa del Módulo 3: empieza con la demo `estructura`/`paralelismo` |
| La evaluación crea ejemplos duplicados o no cambia | El dataset ya existe: cambia `NOMBRE_DATASET_SUPERVISOR` o bórralo en LangSmith |

### ✅ Lista de comprobación

- [ ] Resumen del vídeo «Research Supervisor» leído y Lecciones 1–3 repasadas
- [ ] Sé explicar por qué aislar el contexto de cada subagente
- [ ] Sé por qué los subagentes se modelan como herramientas y qué hacen `ConductResearch` y `ResearchComplete`
- [ ] Sé en qué casos el *prompt* manda paralelizar y en cuáles no
- [ ] Sé qué hace `supervisor_tools` en cada rama (terminar / `think_tool` / `ConductResearch`)
- [ ] Sé por qué `notes` incluye reflexiones y cómo se evitaría
- [ ] He ejecutado `python 05-Modulo-5-Ejemplo-Final.py` (demos `estructura` y `paralelismo`)
- [ ] He ejecutado `python 05-Modulo-5-Ejemplo-Final.py supervisar` con mis claves (consume muchas llamadas)
- [ ] Sé qué es una evaluación de un solo paso del supervisor y qué mide

---

## Ejemplo final integrador del Módulo 5

Un programa autocontenido (`05-Modulo-5-Ejemplo-Final.py`) con el investigador del Módulo 3, el supervisor, los *prompts* traducidos y la evaluación del paralelismo, sin depender del paquete `deep_research_from_scratch`.

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| Secciones 0–5 (modelos, utilidades, *prompts* del investigador, estado, herramientas, `researcher_agent`) | Módulo 3 | El investigador, copiado tal cual para que el archivo sea autocontenido |
| `lead_researcher_prompt` | 1.3 | *Prompt* con sesgo a un agente y reglas de escalado |
| `SupervisorState`, `ConductResearch`, `ResearchComplete`, `herramientas_supervisor` | 1.4 | Estado y herramientas de delegación |
| `max_*`, `get_notes_from_tool_calls`, `modelo_supervisor*` | 2.1 | Configuración y notas |
| `supervisor`, `supervisor_tools`, `construir_supervisor` | 2.2–2.3 | Nodos con `Command` y paralelismo con `asyncio.gather` |
| `should_*`, `crear_dataset_supervisor`, `evaluate_parallelism`, `target_func_supervisor` | 3.2–3.3 | Evaluación del paralelismo |
| `demo_estructura` / `demo_paralelismo` / `demo_supervisar` / `demo_evaluacion` | 2–3 | Ejecución |

### Código completo

````python
"""
EJEMPLO FINAL DEL MÓDULO 5 · Supervisor de investigación (sistema multiagente con investigadores en paralelo)
===========================================================================================================

Un único programa autocontenido que reúne TODO lo explicado en el Módulo 5 de «Project: Deep Research
with LangGraph»: un SUPERVISOR que, en lugar de investigar él mismo, delega subtemas en varios agentes
investigadores (los del Módulo 3) que trabajan EN PARALELO, cada uno con su propia ventana de contexto
aislada, y recoge sus hallazgos comprimidos. Incluye la evaluación «¿paraleliza cuando toca y solo
cuando toca?». El paquete ``deep_research_from_scratch`` no hace falta: el investigador del Módulo 3, el
estado, las herramientas y los prompts están aquí, traducidos.

    Lección 1 · Por qué un supervisor
        ``lead_researcher_prompt``      Heurísticas: sesgo hacia UN solo agente; paralelizar solo comparaciones.
        ``ConductResearch`` / ``ResearchComplete``   Delegar un tema / terminar, como HERRAMIENTAS.
    Lección 2 · El supervisor como grafo
        ``SupervisorState``             Estado: mensajes, brief, notas, contador de iteraciones, notas en bruto.
        ``supervisor`` / ``supervisor_tools``   Decidir y ejecutar (``Command`` + ``asyncio.gather``).
    Lección 3 · Evaluar el paralelismo
        ``should_parallelize`` / ``should_not_parallelize``   Escenarios simulados.
        ``evaluate_parallelism``        ¿Cuántas llamadas a ``ConductResearch`` pide el supervisor?

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``ANTHROPIC_API_KEY`` (supervisor e investigadores del
  curso: ``anthropic:claude-sonnet-4-6``), ``OPENAI_API_KEY`` (resumen y compresión) y ``TAVILY_API_KEY``.
  Opcional: ``LANGSMITH_*`` (trazas y la demo ``evaluacion``).
* Paquetes: langchain, langchain-anthropic, langchain-openai, langgraph, tavily-python, langsmith,
  python-dotenv, pydantic (ver ``requirements.txt``). La demo ``estructura`` no necesita claves.

Cambiar de modelo
-----------------
Cada modelo se define en UNA línea (constantes ``MODELO_*``). Alternativa DeepSeek (requiere
``pip install langchain-deepseek`` y ``DEEPSEEK_API_KEY``), SIN probar::

    init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)

Límites: el supervisor y los investigadores usan ``bind_tools`` y el resumen usa
``with_structured_output``; con DeepSeek puede comportarse distinto. Tavily sigue haciendo falta.

Uso
---
    python 05-Modulo-5-Ejemplo-Final.py                  # demos baratas: estructura, paralelismo
    python 05-Modulo-5-Ejemplo-Final.py supervisar       # investigación multiagente completa (muchas llamadas)
    python 05-Modulo-5-Ejemplo-Final.py todo
    # demos: estructura | paralelismo | supervisar | evaluacion
"""

import asyncio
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
from langgraph.types import Command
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
MODELO_SUPERVISOR = "anthropic:claude-sonnet-4-6"      # el supervisor que delega (el del curso)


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
# 7. EVALUACIÓN DEL PARALELISMO (Lección 3)
# =============================================================================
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
# 8. DEMOS
# =============================================================================
def demo_estructura() -> None:
    """Lecciones 1-2: herramientas, grafo y la trampa de ``notes`` (sin claves)."""
    print("\n===== Lecciones 1-2 · Estructura del supervisor (sin claves) =====")
    for herramienta in herramientas_supervisor:
        print(f"- {herramienta.name}: argumentos que genera el modelo = {list(herramienta.tool_call_schema.model_fields)}")
    grafo = supervisor_agent.get_graph()
    print("\nNodos :", [n for n in grafo.nodes])
    print("Claves del estado:", list(SupervisorState.__annotations__))

    print("\n--- get_notes_from_tool_calls sobre un historial de ejemplo ---")
    historial = [
        HumanMessage(content="Compara A y B."),
        AIMessage(content="", tool_calls=[{"name": "think_tool", "args": {"reflection": "x"}, "id": "t1"}]),
        ToolMessage(content="Reflexión registrada: es una comparación.", name="think_tool", tool_call_id="t1"),
        AIMessage(content="", tool_calls=[{"name": "ConductResearch", "args": {"research_topic": "A"}, "id": "c1"}]),
        ToolMessage(content="HALLAZGOS COMPRIMIDOS DE A", name="ConductResearch", tool_call_id="c1"),
    ]
    for i, nota in enumerate(get_notes_from_tool_calls(historial), 1):
        print(f"  nota {i}: {nota}")
    print("(⚠️ la nota 1 es la reflexión de think_tool: el filtro recoge TODOS los mensajes de herramienta)")


def demo_paralelismo() -> None:
    """Lección 3: ¿cuántas llamadas a ConductResearch pide el supervisor en cada escenario? (necesita la clave)."""
    print("\n===== Lección 3 · Evaluación del paralelismo (en local) =====")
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
    print("\n===== Lecciones 1-2 · Supervisor completo =====")
    faltan = [v for v in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "TAVILY_API_KEY") if not os.getenv(v)]
    if faltan:
        print(f"⏭  Omitida: faltan en el .env: {', '.join(faltan)}")
        return
    asyncio.run(_supervisar())


def demo_evaluacion() -> None:
    """Lección 3: dataset + experimento asíncrono en LangSmith (necesita LANGSMITH_API_KEY y ANTHROPIC_API_KEY)."""
    print("\n===== Lección 3 · Evaluación en LangSmith =====")
    faltan = [v for v in ("LANGSMITH_API_KEY", "ANTHROPIC_API_KEY") if not os.getenv(v)]
    if faltan:
        print(f"⏭  Omitida: faltan en el .env: {', '.join(faltan)}")
        return
    from langsmith import Client

    asyncio.run(lanzar_evaluacion_supervisor(Client(api_key=os.getenv("LANGSMITH_API_KEY"))))
    print("✓ Experimento enviado. Ábrelo en LangSmith → Datasets & Experiments →", NOMBRE_DATASET_SUPERVISOR)


# =============================================================================
# 9. PUNTO DE ENTRADA
# =============================================================================
DEMOS: Dict[str, Callable[[], None]] = {
    "estructura": demo_estructura,
    "paralelismo": demo_paralelismo,
    "supervisar": demo_supervisar,
    "evaluacion": demo_evaluacion,
}
POR_DEFECTO = ["estructura", "paralelismo"]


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
````

### Cómo ejecutarlo

Desde cualquier carpeta, con el entorno activado:

```
python 05-Modulo-5-Ejemplo-Final.py                  # demos baratas: estructura, paralelismo
python 05-Modulo-5-Ejemplo-Final.py estructura       # sin claves, sin coste
python 05-Modulo-5-Ejemplo-Final.py supervisar       # investigación multiagente completa (Anthropic + OpenAI + Tavily)
python 05-Modulo-5-Ejemplo-Final.py todo             # todas, incluida la evaluación en LangSmith
```

| Demo | Qué hace | Requisitos | Coste aproximado |
|---|---|---|---|
| `estructura` | Herramientas del supervisor, nodos, claves del estado y la trampa de `notes` | ninguno | 0 |
| `paralelismo` | Ejecuta el nodo `supervisor` sobre los dos escenarios y puntúa | `ANTHROPIC_API_KEY` | 2 llamadas al modelo |
| `supervisar` | Investigación multiagente completa con búsqueda real | `ANTHROPIC_API_KEY` + `OPENAI_API_KEY` + `TAVILY_API_KEY` | **alto**: varios investigadores con búsquedas, resúmenes y compresión |
| `evaluacion` | Crea el dataset y lanza `aevaluate` | `ANTHROPIC_API_KEY` + `LANGSMITH_API_KEY` | 2 llamadas + trazas |

🔍 **Qué verás.** `estructura` imprime los argumentos que **genera el modelo** de cada herramienta, los nodos, las claves del estado y las dos notas del historial de ejemplo (con el aviso de la reflexión). `paralelismo` muestra, por escenario, el número esperado de hilos, las herramientas que llama el modelo y `correct_next_step = True/False`. `supervisar` muestra la secuencia de mensajes del supervisor y el balance (`research_iterations`, nº de `notes` y `raw_notes`). *(El contenido real depende de los modelos y de Tavily.)*

⚠️ **Avisos.**
- Si falta alguna clave, las demos que la necesitan se **omiten con un mensaje**.
- Alternativa DeepSeek o solo-OpenAI (cambiar las constantes `MODELO_*`): **sugerencia mía, no del curso y sin probar**.
- La demo `supervisar` puede tardar varios minutos y consumir bastantes créditos de API y de Tavily.

---

## Fuentes

**Del curso**
- Resumen del vídeo «Research Supervisor», cuaderno `notebooks/4_research_supervisor.ipynb` y código de `deep_research_from_scratch` (`multi_agent_supervisor.py`, `state_multi_agent_supervisor.py`, `prompts.py`) — conservados en `_archivo/transcripciones-originales/05-Modulo-5-Supervisor-de-Investigacion.md`.
- Repositorio: <https://github.com/langchain-ai/deep_research_from_scratch> (licencia MIT).

**Documentación oficial consultada (📘)**
- Anthropic · *How we built our multi-agent research system* (patrón orquestador-trabajadores, subagentes en paralelo, reglas de escalado, coste en tokens): <https://www.anthropic.com/engineering/multi-agent-research-system>
- LangGraph · *Graph API* (`Command`: actualizar estado y navegar en una devolución): <https://docs.langchain.com/oss/python/langgraph/graph-api>
- Python · `asyncio.gather` (propagación de la primera excepción; los demás no se cancelan): <https://docs.python.org/3/library/asyncio-task.html>
- LangSmith · evaluación con el SDK (`evaluate`/`aevaluate`): <https://docs.langchain.com/langsmith/code-evaluator-sdk>

**Siguiente:** [Módulo 6 · Sistema multiagente completo](../06-Modulo-6-Sistema-Multiagente-Completo/06-Modulo-6-Sistema-Multiagente-Completo-ESTUDIO.md)

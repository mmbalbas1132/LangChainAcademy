# Módulo 2 · Construyendo agentes — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** todos los *system prompts*, descripciones de *tools*, correos de ejemplo y mensajes de salida de este documento y de su ejemplo final están en **español de España**, y los prompts piden al modelo que responda en ese idioma. Los **nombres** de funciones, tools, campos del estado y valores de clasificación (`write_email`, `messages`, `triage_router`, `ignore`/`notify`/`respond`…) se mantienen en inglés porque son identificadores técnicos. Excepciones inevitables: la documentación oficial y los datos que devuelvan servicios externos están en inglés.

> 📁 **Dónde ejecutar:** los fragmentos de las lecciones se ejecutan desde la **carpeta raíz del curso** con el entorno activado (el primer fragmento carga el material de apoyo con una ruta relativa a esa carpeta). El ejemplo final (`02-Modulo-2-Ejemplo-Final.py`) calcula sus rutas desde su propia ubicación y **funciona lanzado desde cualquier carpeta**. Guía de preparación: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> **Curso:** *Project: Ambient Agents with LangGraph* (LangChain Academy) · **Módulo 2**
> **Qué es este documento:** reorganización *práctica* de `02-Modulo-2-Construyendo-Agentes.md` (que se conserva intacto en `_archivo/transcripciones-originales/` con la transcripción completa y el código fuente del repositorio).
> **Fuentes:** transcripción oficial del vídeo «Building Agents», notebook `notebooks/agent.ipynb` y código `src/email_assistant/{email_assistant,prompts,schemas}.py` de `langchain-ai/agents-from-scratch`, y, donde se indica con 📘, la documentación oficial de LangChain/LangGraph.
> **Idioma del código:** comentarios, docstrings, *prompts* y correos de ejemplo en español de España (en el curso original están en inglés; se han traducido para que todo se ejecute en español).
> **Requisito previo:** [Módulo 1](../01-Modulo-1-LangGraph-101/01-Modulo-1-LangGraph-101-ESTUDIO.md) (estado, nodos, aristas, `MessagesState`, `tool_choice`). Entorno: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).
> **Nota sobre el vídeo:** la plataforma tiene **un único vídeo** («Building Agents») además de la introducción del módulo, que no tiene transcripción. Esta guía lo reparte en cuatro lecciones temáticas, en el orden en que habla el instructor.

---

## Cómo usar esta guía

🎓 teoría (vídeo) → 💻 código inmediato → 🔍 lectura del resultado → 📌 tabla de conceptos al terminar cada lección.

| Icono | Significado |
|---|---|
| 🎓 | Teoría basada en la transcripción del vídeo |
| 💻 | Código listo para copiar, comentado y con docstrings (del notebook, traducido) |
| 🔍 | Qué ha pasado / cómo leer el resultado |
| ⚠️ | Trampa frecuente o precaución |
| 📘 | **Ampliación oficial**: dato verificado en la documentación que **no** aparece en el vídeo |
| 📌 | Tabla de conceptos de la lección |

### Índice

| # | Lección | Qué aprenderás |
|---|---|---|
| 1 | [Qué construimos y herramientas simuladas](#lección-1--qué-construimos-y-herramientas-simuladas) | Los cuatro componentes del proyecto, workflow frente a agente, herramientas *mock* |
| 2 | [El router de triaje](#lección-2--el-router-de-triaje) | Estado ampliado, `with_structured_output`, `Command(update, goto)` |
| 3 | [El agente de respuesta](#lección-3--el-agente-de-respuesta) | Agente nodo a nodo, herramienta `Done` como condición de terminación |
| 4 | [Composición, ejecución y Studio](#lección-4--composición-ejecución-y-studio) | Agente como subgrafo, comunicación vía estado, `langgraph dev` |
| – | [Resumen](#resumen-del-módulo-2) | Chuleta, trampas y checklist |
| – | [Ejemplo final integrador](#ejemplo-final-integrador-del-módulo-2) | Un programa con todo lo visto |

---

## 0 · Preparación específica del Módulo 2

| Necesidad | Para qué |
|---|---|
| `OPENAI_API_KEY` en el `.env` de la raíz | Todos los fragmentos con modelo usan `openai:gpt-4.1` (el del curso) |
| Entorno compartido activado + `pip install -r requirements.txt` | `langchain`, `langgraph`, `langchain-openai`, `pydantic`, `python-dotenv` |
| `LANGSMITH_API_KEY` + `LANGSMITH_TRACING=true` (opcional) | Ver las trazas de la Lección 4 |
| `langgraph-cli[inmem]` (opcional) | `langgraph dev` y Studio (Lección 4) |

⚠️ **Python:** el repositorio del curso exige `>=3.11,<3.14`; tu entorno compartido usa 3.14 (ver la Bienvenida, 4.1).

### Material de apoyo que reutilizan los fragmentos

El notebook original importa prompts y utilidades del paquete `email_assistant` **del repositorio** (`parse_email`, `format_email_markdown`, `triage_system_prompt`, `agent_system_prompt`…), que no está en esta carpeta. Sus equivalentes en español están en el ejemplo final de este módulo; este primer fragmento los carga para que los demás se ejecuten tal cual.

💻 **Código** — *ejecútalo primero, desde la raíz del curso*

```python
"""Carga el material de apoyo (prompts, utilidades) desde el ejemplo final del Módulo 2."""
import importlib.util
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()  # OPENAI_API_KEY, LANGSMITH_*

ruta = Path("02-Modulo-2-Construyendo-Agentes/02-Modulo-2-Ejemplo-Final.py")
spec = importlib.util.spec_from_file_location("modulo2", ruta)  # el nombre del archivo lleva guiones: no se puede importar normal
modulo2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(modulo2)

# Utilidades y prompts (en el repositorio: email_assistant.utils y email_assistant.prompts).
parse_email = modulo2.parse_email
format_email_markdown = modulo2.format_email_markdown
triage_system_prompt = modulo2.TRIAGE_SYSTEM_PROMPT
triage_user_prompt = modulo2.TRIAGE_USER_PROMPT
default_background = modulo2.DEFAULT_BACKGROUND
default_triage_instructions = modulo2.DEFAULT_TRIAGE_INSTRUCTIONS
agent_system_prompt = modulo2.AGENT_SYSTEM_PROMPT
AGENT_TOOLS_PROMPT = modulo2.AGENT_TOOLS_PROMPT
default_response_preferences = modulo2.DEFAULT_RESPONSE_PREFERENCES
default_cal_preferences = modulo2.DEFAULT_CAL_PREFERENCES

# Dos correos de ejemplo (en español).
correo_notificar = modulo2.CORREO_NOTIFICAR
correo_responder = modulo2.CORREO_RESPONDER
```

🔍 **Qué ha pasado.** Importar el módulo no llama a ningún modelo (se crea de forma perezosa), así que este fragmento no necesita clave. En el notebook del curso el equivalente son las celdas con `from email_assistant.utils import …` y `from email_assistant.prompts import …`; allí, además, se pintan los prompts con `Markdown(...)` de `rich`, solo para verlos bonitos en Jupyter (en un script basta `print`).

⚠️ Si lanzas el fragmento desde otra carpeta, ajusta `ruta` o verás `FileNotFoundError`.

---

## Mapa mental del módulo

```
  correo entrante ("email_input")
          │
          ▼
  ┌─────────────────────┐   WORKFLOW (paso fijo, siempre primero)
  │   triage_router     │   with_structured_output(RouterSchema) → reasoning + classification
  └──────┬──────┬───────┘   devuelve Command(update=estado, goto=siguiente nodo)
 ignore  │      │ notify            respond
         ▼      ▼                      │   update: messages = ["Responde al correo: …"]
        END    END (de momento)        ▼
                          ┌──────────────────────────────────────────┐
                          │  response_agent  (AGENTE, SUBGRAFO)       │
                          │  llm_call ⇄ tool_handler                  │
                          │  tools: write_email · schedule_meeting ·  │
                          │         check_calendar_availability · Done│
                          │  termina cuando se llama a Done           │
                          └──────────────────────────────────────────┘
   El router y el agente se comunican SOLO a través del estado (clave messages).
```

---

## Lección 1 · Qué construimos y herramientas simuladas

**Objetivo:** situar el módulo dentro del proyecto completo y definir las herramientas que usará el asistente.

### 1.1 Las cuatro piezas del proyecto

🎓 **Teoría.** El proyecto es un **agente ambiental que gestiona el correo**. Tiene cuatro componentes, que se corresponden con los módulos del curso:

| Componente | Módulo | Herramienta principal |
|---|---|---|
| 1. El propio agente | **2 (este)** | LangGraph (+ Studio para verlo funcionar) |
| 2. Probarlo | 3 | LangSmith (datasets, evaluaciones) |
| 3. *Human in the loop* | 4 | Agent Inbox |
| 4. Memoria (aprender preferencias) | 5 | Almacén de LangGraph |

El instructor justifica la parte de pruebas con una encuesta de LangChain a unos 1.400 profesionales sobre los retos de llevar agentes a producción: rendimiento, calidad, coste, seguridad y latencia. Y justifica el *human in the loop* porque, en un agente que vigila tu correo, **el coste de un error es muy alto**.

> *Sin código:* esta lección es de contexto. En el vídeo se enseña antes de nada el agente funcionando en LangGraph Studio (se ve en la Lección 4).

### 1.2 Herramientas simuladas (*mock*)

🎓 **Teoría.** Ya sabes definir herramientas en LangChain (Módulo 1). Aquí se definen las relevantes para un sistema de correo: `write_email`, `schedule_meeting`, `check_calendar_availability` y `done`. Son **simuladas**: no se accede a ninguna API real de correo ni de calendario en este notebook, aunque el repositorio permite conectarlo a Gmail (Módulo 6). `Done` es especial: se define como una **clase Pydantic** convertida en herramienta, y servirá de condición de terminación del agente (Lección 3).

💻 **Código** — `notebooks/agent.ipynb` (celdas 2–3, traducidas)

```python
"""Lección 1.2 · Herramientas simuladas del asistente de correo."""
from datetime import datetime
from typing import List

from langchain_core.tools import tool
from pydantic import BaseModel


@tool
def write_email(to: str, subject: str, content: str) -> str:
    """Redacta y envía un correo electrónico."""
    # Respuesta simulada: en una aplicación real se enviaría el correo.
    return f"Correo enviado a {to} con asunto «{subject}» y contenido: {content}"


@tool
def schedule_meeting(
    attendees: List[str], subject: str, duration_minutes: int, preferred_day: datetime, start_time: int
) -> str:
    """Agenda una reunión en el calendario."""
    # Respuesta simulada: en una aplicación real se consultaría y se modificaría el calendario.
    dias = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
    fecha = f"{dias[preferred_day.weekday()]} {preferred_day.day}/{preferred_day.month}/{preferred_day.year}"
    return f"Reunión «{subject}» agendada el {fecha} a las {start_time}:00 durante {duration_minutes} minutos con {len(attendees)} asistentes"


@tool
def check_calendar_availability(day: str) -> str:
    """Consulta la disponibilidad del calendario para un día."""
    # Respuesta simulada: en una aplicación real se consultaría el calendario.
    return f"Huecos libres el {day}: 9:00, 14:00, 16:00"


@tool
class Done(BaseModel):
    """El correo ya se ha enviado."""

    done: bool


print(schedule_meeting.invoke({
    "attendees": ["a@empresa.com", "b@empresa.com"], "subject": "Revisión de la API",
    "duration_minutes": 45, "preferred_day": "2026-11-03", "start_time": 15,
}))
```

🔍 **Qué ha pasado.** Se imprime «Reunión «Revisión de la API» agendada el martes 3/11/2026 a las 15:00 durante 45 minutos con 2 asistentes». Fíjate en dos cosas: (1) el argumento `preferred_day` es un `datetime`, pero al invocar con la cadena `"2026-11-03"` **Pydantic la convierte** (es lo mismo que hará el modelo al proponer los argumentos); (2) en el notebook el día se formatea con `strftime("%A, %B %d, %Y")`, que sale en el idioma de la configuración regional (normalmente inglés), por eso aquí se escribe a mano en español.

⚠️ `@tool` sobre una clase Pydantic (`Done`) convierte la clase en una herramienta cuyo esquema son sus campos (`done: bool`).

### 📌 Conceptos de la Lección 1

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Agente ambiental de correo | Escucha correos, hace triaje, responde, pide aprobación y aprende | — |
| Herramienta simulada (*mock*) | Devuelve una respuesta fija en lugar de llamar a una API real | `@tool def write_email(...)` |
| `Done` | Herramienta-clase Pydantic que señala el fin de la tarea | `@tool class Done(BaseModel): done: bool` |
| Argumentos tipados | El tipo de la firma (`datetime`, `List[str]`) valida lo que propone el modelo | `preferred_day: datetime` |

---

## Lección 2 · El router de triaje

**Objetivo:** construir el primer paso del asistente: un nodo que clasifica cada correo y decide a dónde ir.

### 2.1 Filosofía: workflow para lo fijo, agente para lo abierto

🎓 **Teoría.** Para cada correo entrante hay que tomar siempre una decisión: **¿respondemos, solo avisamos al usuario o lo ignoramos?** Como es un paso que siempre queremos dar primero, se codifica como **router** (un *workflow*). Si decide responder, se envía a un **agente**: la tarea de responder es más abierta y las herramientas dependen del contenido del correo (a veces solo se responde, a veces se agenda una reunión, a veces las dos cosas). LangGraph permite **componer** ambas cosas con facilidad (Lección 4).

| Parte | Tipo | Por qué |
|---|---|---|
| Triaje (ignore / notify / respond) | **Workflow** (router) | Siempre se hace, siempre primero, ruta conocida de antemano |
| Responder | **Agente** | Tarea abierta: qué herramientas llamar depende del correo |

### 2.2 El estado

🎓 **Teoría.** Se usa `MessagesState` —el estado preconstruido del Módulo 1— y se le **añaden dos claves**: `email_input` (el correo) y `classification_decision` (la decisión del router). Total: tres claves, `messages`, `email_input` y `classification_decision`.

💻 **Código** — `notebooks/agent.ipynb` (celda 4)

```python
"""Lección 2.2 · Estado del asistente: MessagesState + dos claves."""
from typing import Literal

from langgraph.graph import MessagesState


class State(MessagesState):
    """``MessagesState`` (clave ``messages``) ampliado con el correo y la decisión de triaje."""

    # Clave propia para la entrada del correo
    email_input: dict
    classification_decision: Literal["ignore", "respond", "notify"]
```

🔍 **Qué ha pasado.** `State` hereda la clave `messages` (que **añade** en vez de sobrescribir) y suma dos claves con el comportamiento por defecto: se **sobrescriben**.

### 2.3 Salida estructurada con `with_structured_output`

🎓 **Teoría.** Un truco simple y muy útil para cosas como el enrutamiento con LLM: muchos modelos admiten **salidas estructuradas** (es lo que ocurre por debajo al llamar a herramientas). Como es tan común, la interfaz `init_chat_model` tiene el método **`with_structured_output`**: le pasas un **esquema** y la salida se fuerza a ajustarse a él. El esquema es un modelo **Pydantic** con dos campos, `reasoning` y `classification`, **cada uno con su `description`**: el modelo conoce esas descripciones y las usa para ajustar su salida. Se le pide una decisión entre tres opciones —`ignore`, `respond` o `notify`— y su razonamiento.

💻 **Código** — `notebooks/agent.ipynb` (celda 11, primera parte)

```python
"""Lección 2.3 · Esquema del router y modelo con salida estructurada."""
from typing import Literal

from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field


class RouterSchema(BaseModel):
    """Analiza el correo sin leer y enrútalo según su contenido."""

    reasoning: str = Field(description="Razonamiento paso a paso detrás de la clasificación.")
    classification: Literal["ignore", "respond", "notify"] = Field(
        description="La clasificación del correo: 'ignore' para correos irrelevantes, "
        "'notify' para información importante que no necesita respuesta, "
        "'respond' para correos que necesitan una respuesta."
    )


# Modelo para el router: la salida debe ajustarse a RouterSchema.
llm = init_chat_model("openai:gpt-4.1", temperature=0.0)
llm_router = llm.with_structured_output(RouterSchema)

# Prueba aislada del router con el correo de mantenimiento.
autor, para, asunto, hilo = parse_email(correo_notificar)
resultado = llm_router.invoke([
    {"role": "system", "content": triage_system_prompt.format(
        background=default_background, triage_instructions=default_triage_instructions)},
    {"role": "user", "content": triage_user_prompt.format(author=autor, to=para, subject=asunto, email_thread=hilo)},
])
print(type(resultado).__name__, "|", resultado.classification)
print(resultado.reasoning)
```

🔍 **Qué ha pasado.** `resultado` **no es un mensaje, es un objeto `RouterSchema`**: accedes a `resultado.classification` y `resultado.reasoning` como atributos. Con el correo de mantenimiento de la base de datos lo esperable es `notify` (información importante que no pide respuesta). El razonamiento viene del propio modelo y puede variar de una ejecución a otra.

⚠️ Pon el campo `reasoning` **antes** que `classification` en el esquema: así el modelo razona antes de decidir. Es una práctica habitual, no una garantía.

### 2.4 El nodo `triage_router` y `Command`

🎓 **Teoría.** El nodo recibe el estado (con el correo), parsea el correo, formatea los prompts de triaje, invoca el router y extrae la decisión. Según la decisión:

| Decisión | Acción | Actualización del estado |
|---|---|---|
| `respond` | ir a `response_agent` | `messages` = el correo con «Responde al correo» + `classification_decision` |
| `ignore` | ir a `END` | solo `classification_decision` |
| `notify` | ir a `END` (de momento; se ampliará en el Módulo 4) | solo `classification_decision` |

Lo nuevo: el nodo devuelve un objeto **`Command`**. Hasta ahora devolvías un diccionario para actualizar el estado. **`Command` permite hacer a la vez dos cosas: actualizar el estado (`update`) y decidir el siguiente nodo (`goto`)**, combinando actualización y control de flujo en un solo paso. Aquí ahorra tiempo porque no hace falta especificar las aristas desde este nodo hasta `END` o hasta el agente de respuesta.

💻 **Código** — `notebooks/agent.ipynb` (celda 11, segunda parte)

```python
"""Lección 2.4 · Nodo de triaje que devuelve Command(update, goto)."""
from langgraph.graph import END
from langgraph.types import Command


def triage_router(state: State) -> Command[Literal["response_agent", "__end__"]]:
    """Analiza el contenido del correo y decide si responder, notificar o ignorar."""
    author, to, subject, email_thread = parse_email(state["email_input"])
    system_prompt = triage_system_prompt.format(
        background=default_background, triage_instructions=default_triage_instructions
    )
    user_prompt = triage_user_prompt.format(author=author, to=to, subject=subject, email_thread=email_thread)

    result = llm_router.invoke(
        [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}]
    )

    if result.classification == "respond":
        print("📧 Clasificación: RESPOND - este correo requiere respuesta")
        goto = "response_agent"
        update = {
            "messages": [
                {
                    "role": "user",
                    "content": f"Responde al correo: \n\n{format_email_markdown(subject, author, to, email_thread)}",
                }
            ],
            "classification_decision": result.classification,
        }
    elif result.classification == "ignore":
        print("🚫 Clasificación: IGNORE - este correo se puede ignorar sin problema")
        goto = END
        update = {"classification_decision": result.classification}
    elif result.classification == "notify":
        print("🔔 Clasificación: NOTIFY - este correo contiene información importante")
        # De momento vamos a END; más adelante se ampliará.
        goto = END
        update = {"classification_decision": result.classification}
    else:
        raise ValueError(f"Clasificación no válida: {result.classification}")
    return Command(goto=goto, update=update)
```

🔍 **Qué ha pasado.** La función no se ejecuta aún (el grafo se monta en la Lección 4). Observa que **en la rama `respond` el router deja el correo en `messages`**: así el agente sabrá a qué responder (Lección 4).

📘 **Ampliación oficial.** La documentación de LangGraph (guía de la API de grafos) indica que, cuando un nodo devuelve `Command` con `goto`, **la anotación del tipo de retorno** (`Command[Literal["response_agent", "__end__"]]`) es necesaria para dibujar el grafo y para que LangGraph sepa a qué nodos puede navegar el nodo. Por eso el curso la escribe aunque Python no la exija.

### 📌 Conceptos de la Lección 2

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Router | Primer paso fijo del asistente; clasifica cada correo | `def triage_router(state) -> Command[...]` |
| Estado ampliado | `MessagesState` + claves propias | `class State(MessagesState): email_input: dict` |
| Salida estructurada | El modelo devuelve un objeto que cumple un esquema Pydantic | `llm.with_structured_output(RouterSchema)` |
| `Field(description=…)` | El modelo lee la descripción de cada campo para rellenarlo | `reasoning: str = Field(description=…)` |
| `Command` | Actualiza el estado **y** decide el siguiente nodo | `Command(update={...}, goto="response_agent")` |
| Tres decisiones | `respond` → agente; `ignore`/`notify` → `END` | `if result.classification == "respond":` |

---

## Lección 3 · El agente de respuesta

**Objetivo:** construir el agente nodo a nodo, para ver lo que hay bajo la abstracción del agente prediseñado.

### 3.1 El nodo LLM

🎓 **Teoría.** Primero se traen el prompt de herramientas (qué herramientas hay) y el `agent_system_prompt` (las instrucciones). El nodo `llm_call`: define las herramientas como lista, las **enlaza** al modelo con `tool_choice="any"` (**fuerza** a llamar a una), formatea el prompt (descripciones de herramientas y preferencias de fondo) y actualiza `messages` con la salida del LLM. Se antepone el *system prompt* a los mensajes del estado en cada llamada, sin guardarlo en el estado.

💻 **Código** — `notebooks/agent.ipynb` (celdas 15–16)

```python
"""Lección 3.1 · Herramientas, modelo enlazado y nodo LLM."""
# Todas las herramientas y un diccionario nombre → herramienta
tools = [write_email, schedule_meeting, check_calendar_availability, Done]
tools_by_name = {tool.name: tool for tool in tools}

# Modelo con llamada a herramientas forzada
llm = init_chat_model("openai:gpt-4.1", temperature=0.0)
llm_with_tools = llm.bind_tools(tools, tool_choice="any")


def llm_call(state: State):
    """El LLM decide qué herramienta llamar."""
    return {
        "messages": [
            llm_with_tools.invoke(
                # Prompt de sistema (se recalcula en cada llamada)…
                [
                    {
                        "role": "system",
                        "content": agent_system_prompt.format(
                            tools_prompt=AGENT_TOOLS_PROMPT,
                            today=datetime.now().strftime("%Y-%m-%d"),  # el repositorio la calcula al importar prompts.py
                            background=default_background,
                            response_preferences=default_response_preferences,
                            cal_preferences=default_cal_preferences,
                        ),
                    }
                ]
                # …más los mensajes actuales del estado
                + state["messages"]
            )
        ]
    }
```

🔍 **Qué ha pasado.** Solo se define la función. El prompt de este curso incluye «la fecha de hoy es …» para que el modelo agende reuniones con exactitud; en el repositorio esa fecha se calcula **al importar** `prompts.py` (queda fijada mientras el proceso siga vivo), y aquí se pasa como argumento `today` (en el ejemplo final se calcula en cada llamada).

### 3.2 El nodo de herramientas

🎓 **Teoría.** El nodo `tool_handler` ejecuta las herramientas. No hay nada nuevo respecto al Módulo 1: obtiene todas las llamadas a herramientas del mensaje anterior, las invoca (buscando cada una por nombre en `tools_by_name`) y actualiza el estado con los mensajes de herramienta.

💻 **Código** — `notebooks/agent.ipynb` (celda 17)

```python
"""Lección 3.2 · Nodo que ejecuta las llamadas a herramientas."""


def tool_handler(state: State):
    """Ejecuta las llamadas a herramientas del último mensaje."""
    # Lista de mensajes de herramienta
    result = []
    # Recorremos las llamadas a herramientas
    for tool_call in state["messages"][-1].tool_calls:
        # Buscamos la herramienta por su nombre
        tool = tools_by_name[tool_call["name"]]
        # La ejecutamos
        observation = tool.invoke(tool_call["args"])
        # Creamos el mensaje de herramienta (con el id de la llamada)
        result.append({"role": "tool", "content": observation, "tool_call_id": tool_call["id"]})
    # Lo añadimos a los mensajes
    return {"messages": result}
```

⚠️ **Mismo nodo, otro nombre:** el código fuente del repositorio (`src/email_assistant/email_assistant.py`) llama a este nodo `tool_node` y el notebook lo llama `tool_handler`; hacen exactamente lo mismo. Esta guía y su ejemplo final usan el nombre del notebook.

### 3.3 Condición de terminación: la herramienta `Done`

🎓 **Teoría.** Una arista condicional sigue llamando a herramientas **hasta que se llama a `Done`**. En el Módulo 1 la condición de terminación era «no hay llamadas a herramientas»; aquí lo es **una herramienta concreta**. Es otra forma de configurar agentes con una condición de terminación alternativa. Como el modelo está forzado a llamar a alguna herramienta (`tool_choice="any"`), siempre habrá una llamada; el modelo decide terminar llamando a `Done`.

💻 **Código** — `notebooks/agent.ipynb` (celda 18)

```python
"""Lección 3.3 · Arista condicional: termina cuando se llama a Done."""


def should_continue(state: State) -> Literal["tool_handler", "__end__"]:
    """Enruta al gestor de herramientas, o termina si se llamó a Done."""
    # Último mensaje
    messages = state["messages"]
    last_message = messages[-1]

    # ¿Es una llamada a la herramienta Done?
    if last_message.tool_calls:
        for tool_call in last_message.tool_calls:
            if tool_call["name"] == "Done":
                return END
            else:
                return "tool_handler"
```

🔍 **Qué ha pasado.** Devuelve el **nombre del siguiente nodo** (recuerda: las aristas condicionales devuelven nombres; los nodos, actualizaciones).

⚠️ **Detalle del código del curso.** El bucle `for` hace `return` en la **primera** iteración, así que solo mira la primera llamada a herramienta del mensaje; y si el mensaje no tuviera llamadas devolvería `None`. Con `tool_choice="any"` y una llamada por turno (como pide el *prompt*: «una herramienta cada vez») funciona. Una versión más robusta (la del ejemplo final) comprueba todas las llamadas y termina si no hay ninguna:

> **Sugerencia (no del curso, probada con el modelo simulado):**
>
> ```python
> def should_continue(state: State) -> Literal["tool_handler", "__end__"]:
>     ultimo = state["messages"][-1]
>     if not ultimo.tool_calls or any(c["name"] == "Done" for c in ultimo.tool_calls):
>         return END
>     return "tool_handler"
> ```

### 3.4 Montar el grafo del agente

🎓 **Teoría.** Grafo muy simple: nodo LLM, nodo `tool_handler` y la arista condicional que decide si seguir o terminar. El LLM se ejecuta, llama a una herramienta (la llamada está forzada) y sigue llamando hasta que llama a `Done`, momento en que sale. **La arista de `tool_handler` vuelve a `llm_call`**: la salida de la herramienta regresa al modelo (a diferencia del Módulo 1, donde terminaba tras la herramienta).

💻 **Código** — `notebooks/agent.ipynb` (celdas 19–20)

```python
"""Lección 3.4 · Grafo del agente de respuesta."""
from langgraph.graph import END, START, StateGraph

# Construimos el workflow del agente
agent_builder = StateGraph(State)

# Nodos
agent_builder.add_node("llm_call", llm_call)
agent_builder.add_node("tool_handler", tool_handler)

# Aristas
agent_builder.add_edge(START, "llm_call")
agent_builder.add_conditional_edges(
    "llm_call",
    should_continue,
    {
        "tool_handler": "tool_handler",
        END: END,
    },
)
agent_builder.add_edge("tool_handler", "llm_call")  # el resultado de la herramienta vuelve al modelo

# Compilamos el agente
agent = agent_builder.compile()

# En el notebook: show_graph(agent) (utilidad del repositorio). Aquí, el texto Mermaid.
print(agent.get_graph().draw_mermaid())
```

🔍 **Qué ha pasado.** El diagrama muestra `__start__ → llm_call`, una arista discontinua (condicional) hacia `tool_handler` o `__end__`, y `tool_handler → llm_call`: el **bucle**.

⚠️ `show_graph` viene de `email_assistant.utils` (del repositorio); sin él, `ModuleNotFoundError`. `draw_mermaid()` devuelve texto y no necesita red.

### 📌 Conceptos de la Lección 3

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| `tool_choice="any"` | Obliga al modelo a llamar a alguna herramienta en cada turno | `llm.bind_tools(tools, tool_choice="any")` |
| Prompt de sistema por llamada | Se antepone a `messages` sin guardarlo en el estado | `[{"role": "system", ...}] + state["messages"]` |
| `tools_by_name` | Diccionario para localizar la herramienta por nombre | `{tool.name: tool for tool in tools}` |
| `tool_handler` | Ejecuta las llamadas y devuelve `ToolMessage` con el `tool_call_id` | `tool.invoke(tool_call["args"])` |
| Terminación con `Done` | La herramienta `Done` termina el bucle (en vez de «sin llamadas») | `if tool_call["name"] == "Done": return END` |
| Bucle del agente | `tool_handler` vuelve a `llm_call` | `add_edge("tool_handler", "llm_call")` |

---

## Lección 4 · Composición, ejecución y Studio

**Objetivo:** unir el router y el agente en un solo grafo, ejecutarlo y verlo en LangGraph Studio.

### 4.1 El agente como subgrafo

🎓 **Teoría.** Algo muy bueno de LangGraph es que **se compone con facilidad**. El router de triaje se añade como nodo al workflow general, y el agente de respuesta (un grafo compilado) se añade como **otro nodo**. Esto significa que el agente es un **subgrafo** del workflow general. Se añade una arista desde `START` hacia el router y se compila.

💻 **Código** — `notebooks/agent.ipynb` (celdas 21–22)

```python
"""Lección 4.1 · Router + agente como subgrafo."""
overall_workflow = (
    StateGraph(State)
    .add_node(triage_router)                 # sin nombre: usa el nombre de la función, "triage_router"
    .add_node("response_agent", agent)       # el grafo compilado del agente, como un nodo
    .add_edge(START, "triage_router")
).compile()

# Con xray=True el diagrama despliega el interior del subgrafo.
print(overall_workflow.get_graph(xray=True).draw_mermaid())
```

🔍 **Qué ha pasado.** Solo hay **una arista explícita** (`START → triage_router`). El resto del flujo lo decide el `Command` del router (`goto`). En el diagrama, las aristas del router son discontinuas (posibles destinos) y `response_agent` aparece como un recuadro con `llm_call` y `tool_handler` dentro.

📘 **Ampliación oficial.** En el repositorio (`email_assistant.py`) el grafo se declara con `StateGraph(State, input=StateInput)`, donde `StateInput` solo contiene `email_input`: así la **entrada** del grafo es solo el correo. En las versiones actuales de LangGraph el parámetro `input` está **obsoleto** y se llama **`input_schema`** (la guía de la API de grafos documenta `input_schema` y `output_schema`). La salida de `invoke` seguirá incluyendo todo el estado salvo que definas también `output_schema`. El ejemplo final usa `input_schema`.

### 4.2 Ejecutar el asistente

🎓 **Teoría.** Con un correo que solo requiere aviso, la decisión es `notify` y no ocurre nada más. Con un correo que espera respuesta, la decisión es `respond` y ocurre algo interesante: **el mensaje inicial del agente es el correo con «Responde al correo» añadido**. Eso se hizo en el router, que actualizó el estado con ese mensaje; el subgrafo del agente usa la **misma clave `messages`**, así que lo recibe y puede responder. Esa es la belleza de usar un objeto de estado compartido: **el router se comunica con el agente de forma muy simple a través del estado**. Se ve que se llama a `write_email` y luego a `Done`.

💻 **Código** — `notebooks/agent.ipynb` (celdas 23–24)

```python
"""Lección 4.2 · Dos ejecuciones: un aviso (notify) y una respuesta (respond)."""
# 1) Correo de mantenimiento: esperamos «notify» → el grafo termina sin responder.
respuesta = overall_workflow.invoke({"email_input": correo_notificar})
print("Decisión:", respuesta["classification_decision"], "| mensajes:", len(respuesta.get("messages", [])))

# 2) Duda de Alicia sobre la API: esperamos «respond» → entra el agente.
respuesta = overall_workflow.invoke({"email_input": correo_responder})
for m in respuesta["messages"]:
    m.pretty_print()
```

🔍 **Qué ha pasado.** Primera ejecución: `Decisión: notify | mensajes: 0` (el router no escribió en `messages`). Segunda: aparecen, por este orden, el mensaje de usuario «Responde al correo: …» (puesto por el router), el `AIMessage` con la llamada a `write_email`, el `ToolMessage` con la confirmación y el `AIMessage` con la llamada a `Done`. **No hay mensaje de texto final**: el bucle acaba justo al llamar a `Done`. El contenido exacto de la respuesta lo redacta el modelo y varía.

### 4.3 LangGraph Studio

🎓 **Teoría.** `langgraph dev` inicia un despliegue local y abre Studio. En el desplegable se elige `email_assistant`, que es el grafo del notebook; se puede abrir y ver dentro el **subgrafo del agente**. Al pasar un correo se ve cómo el router lo clasifica, el agente lo gestiona y termina en `Done`, con **cada paso y cada actualización de estado** inspeccionables. «Open Run in LangSmith» abre la traza: el router de triaje con su decisión y todos los *prompts* usados, y el agente con la llamada a `write_email` y luego a `Done`.

> **Sugerencia (no del curso, sin probar con Studio en el navegador): usar el ejemplo final como grafo.** Crea un `langgraph.json` en esta carpeta que apunte a la variable `email_assistant` del ejemplo final (está a nivel de módulo y **sin** *checkpointer*, como pide la plataforma; el modelo se crea de forma perezosa, así que importarlo no necesita clave):
>
> ```json
> {
>   "dependencies": ["."],
>   "graphs": { "email_assistant": "./02-Modulo-2-Ejemplo-Final.py:email_assistant" },
>   "env": "../../.env"
> }
> ```
>
> `env` es relativo a este archivo: `../../.env` es el `.env` compartido de `LangChainAcademy`. Ajusta los `..` si mueves la carpeta. Después: `langgraph dev`. Lo comprobado con el servidor real está en las notas de validación del informe final.

📘 **Ampliación oficial.** El servidor local sirve la API en `http://127.0.0.1:2024` y Studio se abre en `https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024` (ver el Módulo 1, Lección 4). En `langgraph.json`, cada entrada de `graphs` es `"nombre": "./archivo.py:variable"`.

### 📌 Conceptos de la Lección 4

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Subgrafo | Un grafo compilado usado como nodo de otro | `.add_node("response_agent", agent)` |
| Nodo por función | `add_node(fn)` usa el nombre de la función | `.add_node(triage_router)` |
| Comunicación por estado | El router deja el correo en `messages` y el agente lo lee | `update={"messages": [...]}` |
| `input_schema` | Limita la entrada del grafo (antes `input=`) | `StateGraph(State, input_schema=StateInput)` |
| Diagrama con `xray` | Despliega el interior de los subgrafos | `get_graph(xray=True).draw_mermaid()` |
| Studio | Inspección visual de nodos, subgrafos y estado | `langgraph dev` |

---

## Resumen del Módulo 2

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Ampliar `MessagesState` | `class State(MessagesState): email_input: dict` |
| Forzar salida con un esquema | `llm.with_structured_output(RouterSchema)` → objeto Pydantic |
| Actualizar estado **y** saltar | `return Command(update={...}, goto="nodo")` |
| Terminar desde un `Command` | `goto=END` |
| Anotar el retorno de ese nodo | `-> Command[Literal["response_agent", "__end__"]]` |
| Forzar llamada a herramienta | `llm.bind_tools(tools, tool_choice="any")` |
| Herramienta de fin | `@tool class Done(BaseModel): done: bool` |
| Bucle de agente | `add_edge("tool_handler", "llm_call")` + arista condicional |
| Terminar al llamar a `Done` | `if any(c["name"] == "Done" for c in msg.tool_calls): return END` |
| Usar un agente como nodo | `.add_node("response_agent", agent)` |
| Limitar la entrada del grafo | `StateGraph(State, input_schema=StateInput)` |
| Ver el interior de subgrafos | `get_graph(xray=True).draw_mermaid()` |
| Ejecutar el asistente | `asistente.invoke({"email_input": {...}})` |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| `ModuleNotFoundError: email_assistant` | El notebook importa utilidades y prompts del repositorio. Aquí se cargan desde el ejemplo final |
| `FileNotFoundError` al cargar el material de apoyo | Ejecuta el primer fragmento desde la raíz del curso, o ajusta `ruta` |
| El router ignora la descripción de los campos | Revisa las `description` del esquema Pydantic: son las instrucciones que lee el modelo |
| El grafo no dibuja las aristas del router | Falta la anotación `-> Command[Literal[...]]` del nodo |
| `LangGraphDeprecatedSinceV05: input is deprecated` | Usa `input_schema=` en vez de `input=` |
| El agente no termina nunca | El modelo no llama a `Done`; revisa el prompt (paso 8) y que `Done` esté en `tools` |
| `should_continue` devuelve `None` | Mensaje sin llamadas a herramientas; con `tool_choice="any"` no debería ocurrir (ver la sugerencia de 3.3) |
| El `ToolMessage` no casa | Falta el `tool_call_id` de la llamada |
| Fechas en inglés en la salida de `schedule_meeting` | `strftime("%A, %B")` depende de la configuración regional; formatea a mano |
| La fecha «de hoy» queda anticuada | En el repositorio se fija al importar `prompts.py`; calcúlala dentro del nodo |
| `langgraph dev` falla al compilar con checkpointer | En scripts para la plataforma **no** se pasa `checkpointer` (Módulo 6) |

### ✅ Lista de comprobación

- [ ] He visto el vídeo «Building Agents» (y la introducción del módulo, que no tiene transcripción)
- [ ] Sé explicar por qué el triaje es un workflow y la respuesta es un agente
- [ ] Tengo las herramientas simuladas y entiendo qué hace `Done`
- [ ] Sé usar `with_structured_output` con un esquema Pydantic y leer su resultado
- [ ] Sé qué hace `Command(update=…, goto=…)` y por qué se anota el tipo de retorno
- [ ] He construido el agente nodo a nodo y entiendo la terminación con `Done`
- [ ] He compuesto router + agente como subgrafo y he visto cómo se comunican por `messages`
- [ ] He ejecutado el [ejemplo final](#ejemplo-final-integrador-del-módulo-2) (`python 02-Modulo-2-Ejemplo-Final.py`)
- [ ] (Opcional) He levantado `langgraph dev` y visto el subgrafo en Studio

---

## Ejemplo final integrador del Módulo 2

Archivo: [`02-Modulo-2-Ejemplo-Final.py`](02-Modulo-2-Ejemplo-Final.py). Es un asistente de correo completo y **autocontenido** (incluye los prompts, las utilidades y las herramientas que el repositorio del curso tiene en su paquete `email_assistant`, traducidos), con una demo por función.

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| `MODELO`, `obtener_modelo()` | 2.3 | `init_chat_model` creado de forma perezosa |
| `TRIAGE_*`, `AGENT_*`, `DEFAULT_*` | 2.3, 3.1 | Prompts del router y del agente, en español |
| `parse_email`, `format_email_markdown` | 2.4 | Utilidades del repositorio |
| `write_email`, `schedule_meeting`, `check_calendar_availability`, `Done` | 1.2 | Herramientas simuladas |
| `RouterSchema`, `StateInput`, `State` | 2.2, 2.3, 4.1 | Esquema Pydantic y estado ampliado |
| `triage_router` | 2.3, 2.4 | `with_structured_output` + `Command(update, goto)` |
| `llm_call`, `tool_handler`, `should_continue`, `construir_agente` | 3.1–3.4 | Agente nodo a nodo; terminación con `Done` |
| `construir_asistente`, `email_assistant` | 4.1 | Agente como subgrafo; grafo listo para `langgraph dev` |
| `demo_herramientas`, `demo_triaje`, `demo_agente`, `demo_completo` | 1.2, 2, 3, 4 | Una demo por parte |

### Código completo

```python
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
```

### Cómo ejecutarlo

```bash
# Desde la raíz del curso, con el entorno activado (cualquier carpeta funciona):
python "02-Modulo-2-Construyendo-Agentes/02-Modulo-2-Ejemplo-Final.py"                    # todas las demos
python "02-Modulo-2-Construyendo-Agentes/02-Modulo-2-Ejemplo-Final.py" triaje completo
python "02-Modulo-2-Construyendo-Agentes/02-Modulo-2-Ejemplo-Final.py" herramientas       # no necesita clave
```

🔍 **Qué verás:** (1) las cuatro herramientas y su ejecución directa; (2) el triaje de tres correos, con la decisión de cada uno (`notify`, `ignore`, `respond`) y cuántos mensajes quedan en el estado (solo `respond` llega al agente); (3) el agente solo ante una petición de reunión: suele consultar el calendario, agendar, escribir y llamar a `Done`; (4) el asistente completo con la traza de mensajes y el diagrama Mermaid con el subgrafo desplegado.

⚠️ Las demos con modelo hacen llamadas reales a OpenAI (coste mínimo). El triaje y las respuestas pueden variar entre ejecuciones; el flujo no. `herramientas` no usa el modelo.

---

## Fuentes

**Del curso**
- Transcripción oficial del vídeo «Building Agents» y notebook `notebooks/agent.ipynb`, recogidos en `_archivo/transcripciones-originales/02-Modulo-2-Construyendo-Agentes.md`.
- Repositorio `langchain-ai/agents-from-scratch`: <https://github.com/langchain-ai/agents-from-scratch> (`src/email_assistant/email_assistant.py`, `prompts.py`, `schemas.py`).
- Página del curso: <https://academy.langchain.com/courses/take/ambient-agents>

**Documentación oficial consultada para los apartados 📘**
- Guía de la API de grafos (`Command` con `update`/`goto` y anotación del retorno, `input_schema`/`output_schema`, subgrafos): <https://docs.langchain.com/oss/python/langgraph/use-graph-api>
- Servidor local (`langgraph dev`, puerto 2024, Studio): <https://docs.langchain.com/oss/python/langgraph/local-server>

**Siguiente:** [Módulo 3 · Evaluación de agentes](../03-Modulo-3-Evaluacion-de-Agentes/03-Modulo-3-Evaluacion-de-Agentes-ESTUDIO.md).

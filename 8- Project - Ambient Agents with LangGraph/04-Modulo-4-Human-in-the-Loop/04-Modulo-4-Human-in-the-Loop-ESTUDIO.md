# Módulo 4 · Human-in-the-Loop — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** todos los *system prompts*, descripciones de *tools*, correos de ejemplo y mensajes de salida de este documento y de su ejemplo final están en **español de España**, y los prompts piden al modelo que responda en ese idioma. Los **nombres** de funciones, tools, campos del estado y **claves del protocolo de Agent Inbox** (`action_request`, `config`, `description`, `allow_accept`, `type`, `args`; valores `accept`/`edit`/`response`/`ignore`) se mantienen en inglés porque son identificadores técnicos que la bandeja espera tal cual. Excepciones inevitables: la documentación oficial y la interfaz de Agent Inbox están en inglés.

> 📁 **Dónde ejecutar:** los fragmentos de las lecciones se ejecutan desde la **carpeta raíz del curso** con el entorno activado (el primer fragmento carga el material de apoyo con una ruta relativa a esa carpeta). El ejemplo final (`04-Modulo-4-Ejemplo-Final.py`) calcula sus rutas desde su propia ubicación y **funciona lanzado desde cualquier carpeta**. Guía de preparación: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> **Curso:** *Project: Ambient Agents with LangGraph* (LangChain Academy) · **Módulo 4**
> **Qué es este documento:** reorganización *práctica* de `04-Modulo-4-Human-in-the-Loop.md` (que se conserva intacto en `_archivo/transcripciones-originales/` con la transcripción completa y el código fuente del repositorio).
> **Fuentes:** transcripción oficial del vídeo «Human-in-the-Loop», notebook `notebooks/hitl.ipynb` y código `src/email_assistant/email_assistant_hitl.py` de `langchain-ai/agents-from-scratch`, y, donde se indica con 📘, la documentación oficial (README de Agent Inbox y de LangGraph).
> **Idioma del código:** comentarios, docstrings, *prompts*, correos de ejemplo y textos que ve el modelo en español de España (en el curso original están en inglés; se han traducido para que todo se ejecute en español).
> **Requisito previo:** [Módulo 2](../02-Modulo-2-Construyendo-Agentes/02-Modulo-2-Construyendo-Agentes-ESTUDIO.md) (el asistente) y [Módulo 1](../01-Modulo-1-LangGraph-101/01-Modulo-1-LangGraph-101-ESTUDIO.md), Lección 3 (`interrupt` y `Command(resume=…)`). Entorno: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).
> **Nota sobre el vídeo:** la plataforma tiene **un único vídeo** («Human-in-the-Loop») además de la introducción del módulo, que no tiene transcripción. Esta guía lo reparte en cuatro lecciones temáticas, en el orden en que habla el instructor.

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
| 1 | [Human in the loop y Agent Inbox](#lección-1--human-in-the-loop-y-agent-inbox) | Dónde interrumpir, la carga útil del `interrupt` y las cuatro respuestas |
| 2 | [Interrupción tras el triaje](#lección-2--interrupción-tras-el-triaje) | Herramienta `Question`, `notify` → `triage_interrupt_handler` |
| 3 | [Interrupción antes de las herramientas sensibles](#lección-3--interrupción-antes-de-las-herramientas-sensibles) | `interrupt_handler`: aceptar, editar, ignorar y dar feedback |
| 4 | [Ejecutarlo: SDK y Agent Inbox](#lección-4--ejecutarlo-sdk-y-agent-inbox) | `stream` + `Command(resume=…)`, editar frente a feedback, despliegue local |
| – | [Resumen](#resumen-del-módulo-4) | Chuleta, trampas y checklist |
| – | [Ejemplo final integrador](#ejemplo-final-integrador-del-módulo-4) | Un programa con todo lo visto |

---

## 0 · Preparación específica del Módulo 4

| Necesidad | Para qué |
|---|---|
| `OPENAI_API_KEY` en el `.env` de la raíz | Todos los fragmentos con modelo usan `openai:gpt-4.1` (el del curso) |
| Entorno compartido activado + `pip install -r requirements.txt` | `langchain`, `langgraph`, `langchain-openai`, `pydantic`, `python-dotenv` |
| `langgraph-cli[inmem]` (opcional) | `langgraph dev` y Studio (Lección 4) |
| Navegador y <https://dev.agentinbox.ai/> (opcional) | Conectar Agent Inbox a tu despliegue local (Lección 4) |
| `LANGSMITH_API_KEY` + `LANGSMITH_TRACING=true` (opcional) | Ver las trazas |

⚠️ **Python:** el repositorio del curso exige `>=3.11,<3.14`; tu entorno compartido usa 3.14 (ver la Bienvenida, 4.1).

### Material de apoyo que reutilizan los fragmentos

El notebook importa prompts, esquemas y utilidades del paquete `email_assistant` **del repositorio** (`prompts`, `schemas`, `utils`, `tools.default.prompt_templates`), que no está en esta carpeta. Sus equivalentes en español están en el ejemplo final de este módulo; este primer fragmento los carga para que los demás se ejecuten tal cual.

💻 **Código** — *ejecútalo primero, desde la raíz del curso*

```python
"""Carga el material de apoyo (prompts, esquemas, utilidades) desde el ejemplo final del Módulo 4."""
import importlib.util
import uuid
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()  # OPENAI_API_KEY, LANGSMITH_*

ruta = Path("04-Modulo-4-Human-in-the-Loop/04-Modulo-4-Ejemplo-Final.py")
spec = importlib.util.spec_from_file_location("modulo4", ruta)  # el nombre lleva guiones: no se puede importar normal
modulo4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(modulo4)

# Prompts (en el repositorio: email_assistant.prompts y ...tools.default.prompt_templates)
triage_system_prompt = modulo4.TRIAGE_SYSTEM_PROMPT
triage_user_prompt = modulo4.TRIAGE_USER_PROMPT
agent_system_prompt_hitl = modulo4.AGENT_SYSTEM_PROMPT_HITL
HITL_TOOLS_PROMPT = modulo4.HITL_TOOLS_PROMPT
default_background = modulo4.DEFAULT_BACKGROUND
default_triage_instructions = modulo4.DEFAULT_TRIAGE_INSTRUCTIONS
default_response_preferences = modulo4.DEFAULT_RESPONSE_PREFERENCES
default_cal_preferences = modulo4.DEFAULT_CAL_PREFERENCES

# Esquemas (en el repositorio: email_assistant.schemas)
State, RouterSchema, StateInput = modulo4.State, modulo4.RouterSchema, modulo4.StateInput

# Utilidades (en el repositorio: email_assistant.utils)
parse_email = modulo4.parse_email
format_for_display = modulo4.format_for_display
format_email_markdown = modulo4.format_email_markdown
```

🔍 **Qué ha pasado.** Importar el módulo no llama a ningún modelo (se crea de forma perezosa), así que este fragmento no necesita clave. El notebook usa además `show_graph` (también del repositorio); aquí se sustituye por texto Mermaid. Si lanzas el fragmento desde otra carpeta, ajusta `ruta` o verás `FileNotFoundError`.

---

## Mapa mental del módulo

```
  correo ──► triage_router ──► ignore ───────────────────────────────► END
                  │
                  ├── notify ──► triage_interrupt_handler  ⏸ interrupt (Agent Inbox)
                  │                 ├─ ignore ────────────────────────► END
                  │                 └─ response (feedback) ──┐
                  └── respond ───────────────────────────────┤
                                                              ▼
                              ┌────────────────── response_agent (subgrafo) ──────────────────┐
                              │  llm_call ──► interrupt_handler ──► llm_call … ──► Done → END  │
                              │                    │                                          │
                              │  herramienta sensible (write_email · schedule_meeting · Question)
                              │                    ⏸ interrupt (Agent Inbox)                  │
                              │   accept   → ejecuta con los argumentos originales            │
                              │   edit     → edita la LLAMADA y ejecuta con los nuevos        │
                              │   response → feedback: NO ejecuta, el agente REGENERA         │
                              │   ignore   → NO ejecuta y termina                             │
                              └───────────────────────────────────────────────────────────────┘
   Agent Inbox = ver los hilos interrumpidos y enviar de vuelta  Command(resume=[{"type": …, "args": …}])
```

---

## Lección 1 · Human in the loop y Agent Inbox

**Objetivo:** entender por qué y dónde se interrumpe el asistente, y qué debe tener la carga útil para que Agent Inbox la pinte.

### 1.1 Por qué y dónde

🎓 **Teoría.** El correo es una tarea muy delicada y casi nadie confiaría en que un agente gestione su bandeja sin supervisión. *Human in the loop* añade **aprobación** sobre lo que hace el agente, lo que lo hace mucho más fácil de desplegar: hay cierta garantía de que no se desmandará y enviará un correo que no quieres que se envíe. El vídeo lo ilustra con **Agent Inbox**, una interfaz simple construida para trabajar con agentes ambientales. Se añade en **dos sitios**:

| Punto | Cuándo | Qué puede hacer el usuario |
|---|---|---|
| **Tras el aviso del router** | El triaje decide `notify` | Ignorar, o responder con feedback (y entonces se responde al correo) |
| **Antes de las llamadas sensibles** | El agente quiere llamar a `write_email`, `schedule_meeting` o `Question` | Aceptar, editar, ignorar o dar feedback (según la herramienta) |

Además, aparece una **capacidad nueva**: el agente puede **preguntar directamente al usuario** con una herramienta `Question`. Como el humano está en el bucle, el agente no tiene que adivinar cómo responder: si no está seguro, pregunta.

### 1.2 La carga útil del `interrupt`

🎓 **Teoría.** Como vimos en el Módulo 1, lo que se pasa a `interrupt` se puede presentar al usuario. Para Agent Inbox, esa carga útil tiene **tres campos** que se renderizan en la bandeja y determinan qué ve el usuario y con qué puede interactuar:

| Campo | Qué es | Dónde se ve |
|---|---|---|
| `action_request` | `action` (título/nombre de la acción) y `args` (argumentos de la llamada) | Cabecera de la tarjeta; los argumentos se muestran (y se editan) |
| `config` | Cuatro booleanos: `allow_ignore`, `allow_respond`, `allow_edit`, `allow_accept` | Qué botones aparecen |
| `description` | Texto detallado, admite Markdown (aquí: **el propio correo**) | Cuerpo de la tarjeta |

Ejemplo del vídeo: para un aviso del router, `action` es «Email Assistant: notify», `config` solo permite ignorar y responder, y `description` es el correo. Para un `write_email`, hay más opciones: editar y aceptar además de feedback e ignorar.

💻 **Código** — `notebooks/hitl.ipynb` (parte de `triage_interrupt_handler`, traducida) · *datos puros: no llama al modelo*

```python
"""Lección 1.2 · La carga útil del interrupt (lo que pinta Agent Inbox) y las respuestas posibles."""
email_markdown = format_email_markdown(
    "Mantenimiento programado", "Administración de sistemas <sysadmin@empresa.com>", "Equipo <dev@empresa.com>",
    "Esta noche, de 2:00 a 4:00, no habrá base de datos.",
)

# Lo que se pasa a interrupt([...]): una LISTA con una petición
request = {
    "action_request": {"action": "Asistente de correo: notify", "args": {}},
    "config": {
        "allow_ignore": True,    # botón «ignorar»
        "allow_respond": True,   # cuadro de texto para dar feedback
        "allow_edit": False,     # no hay nada que editar
        "allow_accept": False,   # no hay nada que aceptar
    },
    "description": email_markdown,   # el correo, como descripción
}

# Lo que devuelve Agent Inbox: una LISTA con un diccionario {"type": ..., "args": ...}
respuestas_posibles = [
    {"type": "accept"},                                                   # aceptar tal cual
    {"type": "edit", "args": {"args": {"duration_minutes": 30}}},         # editar (argumentos nuevos)
    {"type": "response", "args": "Más corto, por favor."},                # feedback en lenguaje natural
    {"type": "ignore"},                                                   # ignorar
]
for r in respuestas_posibles:
    print(r)
```

🔍 **Qué ha pasado.** Solo se imprimen cuatro diccionarios: son los **formatos que el grafo tiene que saber interpretar**. El grafo está diseñado así porque es el formato de lo que recibirá de Agent Inbox; con el SDK de Python puedes enviar tú mismo esas mismas respuestas (Lección 4).

📘 **Ampliación oficial (README de Agent Inbox).** (1) `config` son cuatro booleanos: `allow_ignore`, `allow_respond`, `allow_edit` y `allow_accept`; `description` es opcional y «debería ser detallado y puede ser Markdown». (2) La respuesta es **una lista con un único objeto** `{type, args}`: en `accept`, `args` repite la `action_request` pero **con todos los valores de `args` convertidos a cadenas**; en `edit`, `args` es una `ActionRequest` cuyos `args` son **cadenas** con las ediciones del usuario; en `response`, `args` es **una cadena** con la respuesta; en `ignore`, `args` es `null`. Por eso el código hace `interrupt([peticion])[0]` y, al editar, lee `respuesta["args"]["args"]`.

⚠️ Como la bandeja envía las ediciones **como cadenas**, `tool.invoke(edited_args)` depende de que Pydantic convierta esas cadenas al tipo de cada argumento (una cadena numérica se convierte en entero; una lista como `attendees` puede necesitar cuidado). Esto último no se ha probado con la bandeja real: las ediciones del ejemplo se envían con tipos nativos.

### 📌 Conceptos de la Lección 1

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| *Human in the loop* | Aprobación humana sobre lo que hace el agente | `interrupt([request])` |
| Agent Inbox | Interfaz para ver hilos interrumpidos y responderlos | <https://dev.agentinbox.ai/> |
| `action_request` | Acción y argumentos que se muestran | `{"action": "write_email", "args": {...}}` |
| `config` | Qué respuestas permite la bandeja | `{"allow_accept": True, ...}` |
| `description` | Texto Markdown de la tarjeta (el correo) | `"description": email_markdown` |
| Respuesta | Lista con `{type, args}`; `type` ∈ accept/edit/response/ignore | `interrupt([request])[0]` |
| `Question` | Herramienta para que el agente pregunte al usuario | `@tool class Question(BaseModel)` |

---

## Lección 2 · Interrupción tras el triaje

**Objetivo:** que un aviso del router (`notify`) llegue a Agent Inbox en lugar de terminar sin más.

### 2.1 Herramientas (con `Question`) y modelos

🎓 **Teoría.** Se definen las herramientas como antes, más la nueva **`Question`**, que solo permite al agente hacer preguntas al usuario. Como antes, se inicializa el modelo con las herramientas y se configura el router. Una diferencia: ahora el modelo se enlaza con `tool_choice="required"` (obliga a llamar a alguna herramienta). El prompt de herramientas solo cambia ligeramente, para que el agente sepa que dispone de `Question`.

💻 **Código** — `notebooks/hitl.ipynb` (celdas 2–3, traducidas)

```python
"""Lección 2.1 · Herramientas (con Question) y modelos del asistente con human in the loop."""
from datetime import datetime
from typing import List, Literal

from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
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
    dias = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
    fecha = f"{dias[preferred_day.weekday()]} {preferred_day.day}/{preferred_day.month}/{preferred_day.year}"
    return f"Reunión «{subject}» agendada el {fecha} a las {start_time}:00 durante {duration_minutes} minutos con {len(attendees)} asistentes"


@tool
def check_calendar_availability(day: str) -> str:
    """Consulta la disponibilidad del calendario para un día."""
    return f"Huecos libres el {day}: 9:00, 14:00, 16:00"


@tool
# ¡Esto es nuevo!
class Question(BaseModel):
    """Pregunta para el usuario."""

    content: str


@tool
class Done(BaseModel):
    """El correo ya se ha enviado."""

    done: bool


# Todas las herramientas del agente
tools = [write_email, schedule_meeting, check_calendar_availability, Question, Done]
tools_by_name = {tool.name: tool for tool in tools}

# Modelo para el router (salida estructurada)
llm = init_chat_model("openai:gpt-4.1", temperature=0.0)
llm_router = llm.with_structured_output(RouterSchema)

# Modelo para el agente: uso de herramientas obligatorio (de cualquiera de las disponibles)
llm = init_chat_model("openai:gpt-4.1", temperature=0.0)
llm_with_tools = llm.bind_tools(tools, tool_choice="required")

print(HITL_TOOLS_PROMPT)
```

🔍 **Qué ha pasado.** Se imprime la lista de herramientas del prompt, con la nueva `Question(content)`. En el repositorio el módulo `email_assistant_hitl.py` obtiene las herramientas con `get_tools([...])`; en el notebook se definen en la propia celda, como arriba.

⚠️ En el notebook, `@tool` sobre `Question` lleva un comentario «This is new!» entre el decorador y la clase: es legal, pero no insertes nada que no sea comentario entre ambos.

### 2.2 El router: `notify` va al nuevo nodo

🎓 **Teoría.** El nodo de triaje es muy parecido al del Módulo 2, **con un cambio de una línea**: si la decisión es `notify`, se va al nodo `triage_interrupt_handler`, que habilita el *human in the loop*. Antes, `notify` simplemente terminaba, algo «cutre»; ahora el aviso se envía a Agent Inbox.

💻 **Código** — `notebooks/hitl.ipynb` (celda 5)

```python
"""Lección 2.2 · Router de triaje: notify ahora va a triage_interrupt_handler."""


def triage_router(state: State) -> Command[Literal["triage_interrupt_handler", "response_agent", "__end__"]]:
    """Analiza el correo y decide si responder, notificar o ignorar."""
    # Analizamos el correo de entrada
    author, to, subject, email_thread = parse_email(state["email_input"])
    user_prompt = triage_user_prompt.format(author=author, to=to, subject=subject, email_thread=email_thread)

    # Correo en Markdown para Agent Inbox, por si hay que avisar
    email_markdown = format_email_markdown(subject, author, to, email_thread)

    # Prompt de sistema con el contexto y las instrucciones de triaje
    system_prompt = triage_system_prompt.format(
        background=default_background, triage_instructions=default_triage_instructions
    )

    # Ejecutamos el router
    result = llm_router.invoke(
        [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}]
    )

    # Decisión
    classification = result.classification

    if classification == "respond":
        print("📧 Clasificación: RESPOND - este correo requiere respuesta")
        goto = "response_agent"
        update = {
            "classification_decision": classification,
            "messages": [{"role": "user", "content": f"Responde al correo: {email_markdown}"}],
        }
    elif classification == "ignore":
        print("🚫 Clasificación: IGNORE - este correo se puede ignorar sin problema")
        goto = END
        update = {"classification_decision": classification}
    elif classification == "notify":
        print("🔔 Clasificación: NOTIFY - este correo contiene información importante")
        # ¡Esto es nuevo!
        goto = "triage_interrupt_handler"
        update = {"classification_decision": classification}
    else:
        raise ValueError(f"Clasificación no válida: {classification}")
    return Command(goto=goto, update=update)
```

### 2.3 El nodo `triage_interrupt_handler`

🎓 **Teoría.** Si la decisión es `notify`, el usuario puede **responder** (se envía al agente de respuesta) o **ignorar** (se termina). El nodo obtiene el correo, lo formatea, crea el objeto `request` y lo pasa a `interrupt`. El `interrupt` recibe el feedback del usuario como un diccionario: `type` es el tipo de respuesta y `args` la carga del feedback. Si es de tipo `response`, se extrae la entrada del usuario y se pone en un mensaje: «el usuario quiere responder después de todo; aquí está su feedback», y se va al agente de respuesta. Si ignoró, se va a `END`. `Command` decide el siguiente nodo según la interacción.

💻 **Código** — `notebooks/hitl.ipynb` (celda 6)

```python
"""Lección 2.3 · Interrupción tras un aviso del router."""


def triage_interrupt_handler(state: State) -> Command[Literal["response_agent", "__end__"]]:
    """Gestiona la interrupción del paso de triaje."""
    # Analizamos el correo de entrada
    author, to, subject, email_thread = parse_email(state["email_input"])

    # Correo en Markdown para Agent Inbox
    email_markdown = format_email_markdown(subject, author, to, email_thread)

    # Mensajes que se añadirán al estado
    messages = [{"role": "user", "content": f"Correo sobre el que avisar al usuario: {email_markdown}"}]

    # Interrupción que verá el usuario
    request = {
        "action_request": {"action": f"Asistente de correo: {state['classification_decision']}", "args": {}},
        "config": {
            "allow_ignore": True,
            "allow_respond": True,
            "allow_edit": False,
            "allow_accept": False,
        },
        # Correo que se muestra en Agent Inbox
        "description": email_markdown,
    }

    # Agent Inbox responde con una lista de diccionarios con una clave `type` que puede ser accept, edit, ignore o response.
    response = interrupt([request])[0]

    # Si el usuario da feedback, vamos al agente de respuesta y usamos el feedback para responder
    if response["type"] == "response":
        user_input = response["args"]
        messages.append(
            {
                "role": "user",
                "content": f"El usuario quiere responder al correo. Usa este feedback para responder: {user_input}",
            }
        )
        goto = "response_agent"

    # Si el usuario ignora el correo, terminamos
    elif response["type"] == "ignore":
        goto = END

    # Cualquier otra respuesta no es válida aquí
    else:
        raise ValueError(f"Respuesta no válida: {response}")

    return Command(goto=goto, update={"messages": messages})
```

🔍 **Qué ha pasado.** Solo se definen funciones. Fíjate en que aquí `config` **no permite** `edit` ni `accept` (no hay nada que editar ni aceptar en un aviso) y que el nodo lanza `ValueError` si llega cualquiera de ellas.

📘 **Ampliación oficial.** Un nodo que contiene `interrupt` **se reinicia desde su primera línea al reanudar** (ver Módulo 1, Lección 3.2), por eso aquí todo lo anterior al `interrupt` es solo cálculo sin efectos secundarios.

### 📌 Conceptos de la Lección 2

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| `tool_choice="required"` | Obliga a llamar a alguna herramienta | `llm.bind_tools(tools, tool_choice="required")` |
| `Question` | Herramienta-clase para preguntar al usuario | `@tool class Question(BaseModel): content: str` |
| `notify` → interrupción | El aviso va a la bandeja en vez de terminar | `goto = "triage_interrupt_handler"` |
| Permisos del aviso | Solo ignorar y responder | `allow_ignore=True, allow_respond=True` |
| Feedback → agente | El feedback viaja en un mensaje al agente de respuesta | `messages.append({... "Usa este feedback ..."})` |
| `ignore` → `END` | Termina el flujo | `goto = END` |

---

## Lección 3 · Interrupción antes de las herramientas sensibles

**Objetivo:** pedir revisión humana antes de ejecutar `write_email`, `schedule_meeting` y `Question`, y gestionar las cuatro respuestas.

### 3.1 El nodo LLM

🎓 **Teoría.** La llamada al LLM es la de antes; la única diferencia es el prompt de herramientas para *human in the loop* (que incluye `Question`). El LLM hará una llamada a herramienta que puede ser una sobre la que ahora queremos interrumpir.

💻 **Código** — `notebooks/hitl.ipynb` (celda 7)

```python
"""Lección 3.1 · Nodo LLM con el prompt HITL."""


def llm_call(state: State):
    """El LLM decide qué herramienta llamar."""
    return {
        "messages": [
            llm_with_tools.invoke(
                [
                    {
                        "role": "system",
                        "content": agent_system_prompt_hitl.format(
                            tools_prompt=HITL_TOOLS_PROMPT,
                            today=datetime.now().strftime("%Y-%m-%d"),
                            background=default_background,
                            response_preferences=default_response_preferences,
                            cal_preferences=default_cal_preferences,
                        ),
                    }
                ]
                + state["messages"]
            )
        ]
    }
```

### 3.2 Qué hacer con cada respuesta

🎓 **Teoría.** Un nuevo nodo, `interrupt_handler`, gestiona **cada llamada a herramienta** y las opciones de Agent Inbox asociadas:

| Herramienta | ignore | response (feedback) | edit | accept |
|---|---|---|---|---|
| `Question` | ✅ termina | ✅ es la respuesta a la pregunta | ❌ | ❌ |
| `write_email` | ✅ termina | ✅ el agente regenera el correo | ✅ | ✅ |
| `schedule_meeting` | ✅ termina | ✅ el agente regenera la reunión | ✅ | ✅ |
| otras (p. ej. `check_calendar_availability`) | — se ejecutan sin interrumpir — | | | |

Comportamiento de cada respuesta:

| Respuesta | Qué hace el nodo |
|---|---|
| **accept** | Ejecuta la herramienta con los argumentos originales y añade el mensaje de herramienta |
| **edit** | Edita **la propia llamada** del modelo con los argumentos nuevos y **ejecuta con ellos** |
| **ignore** | No ejecuta; añade un mensaje de herramienta que lo explica y va a `END` |
| **response** | No ejecuta; añade el feedback como mensaje de herramienta y vuelve al LLM, que **regenera** la llamada |

**El caso delicado: editar.** Podrías decir: ¿a quién le importa editar la llamada? Ya tenemos los argumentos nuevos; ejecutemos la herramienta con ellos. Pero el historial de mensajes quedaría **inconsistente**: una llamada a herramienta del modelo que dice una cosa y una herramienta ejecutada con argumentos distintos. Eso puede confundir al agente en los bucles posteriores (vería la llamada con 45 minutos y el mensaje de herramienta con 30). Por eso se edita la llamada y luego se ejecuta la herramienta.

El truco técnico: el reductor `add_messages` de `MessagesState` **sobrescribe por `id`** los mensajes existentes. Si devuelves una copia del mensaje del modelo (`model_copy`) con las llamadas actualizadas, esa copia **reemplaza** al original en el estado.

💻 **Código** — `notebooks/hitl.ipynb` (celda 8, traducida)

```python
"""Lección 3.2 · Interrupción para revisión humana de las llamadas a herramientas."""


def interrupt_handler(state: State) -> Command[Literal["llm_call", "__end__"]]:
    """Crea una interrupción para que una persona revise las llamadas a herramientas."""
    # Mensajes que se añadirán
    result = []

    # Por defecto, volvemos al nodo LLM
    goto = "llm_call"

    # Recorremos las llamadas a herramientas del último mensaje
    for tool_call in state["messages"][-1].tool_calls:

        # Herramientas sobre las que se interrumpe
        hitl_tools = ["write_email", "schedule_meeting", "Question"]

        # Si no está en la lista, se ejecuta directamente, sin interrumpir
        if tool_call["name"] not in hitl_tools:
            tool = tools_by_name[tool_call["name"]]
            observation = tool.invoke(tool_call["args"])
            result.append({"role": "tool", "content": observation, "tool_call_id": tool_call["id"]})
            continue

        # Correo original (de email_input en el estado)
        email_input = state["email_input"]
        author, to, subject, email_thread = parse_email(email_input)
        original_email_markdown = format_email_markdown(subject, author, to, email_thread)

        # Formateamos la llamada para mostrarla y le anteponemos el correo original
        tool_display = format_for_display(tool_call)
        description = original_email_markdown + tool_display

        # Qué acciones permite Agent Inbox para cada herramienta
        if tool_call["name"] == "write_email":
            config = {"allow_ignore": True, "allow_respond": True, "allow_edit": True, "allow_accept": True}
        elif tool_call["name"] == "schedule_meeting":
            config = {"allow_ignore": True, "allow_respond": True, "allow_edit": True, "allow_accept": True}
        elif tool_call["name"] == "Question":
            config = {"allow_ignore": True, "allow_respond": True, "allow_edit": False, "allow_accept": False}
        else:
            raise ValueError(f"Llamada a herramienta no válida: {tool_call['name']}")

        # Petición de interrupción: como `action`, el nombre de la herramienta; como `args`, sus argumentos
        request = {
            "action_request": {"action": tool_call["name"], "args": tool_call["args"]},
            "config": config,
            "description": description,
        }

        # Enviamos a Agent Inbox y esperamos la respuesta
        response = interrupt([request])[0]

        # Gestionamos las respuestas
        if response["type"] == "accept":
            # Ejecutamos la herramienta con los argumentos originales
            tool = tools_by_name[tool_call["name"]]
            observation = tool.invoke(tool_call["args"])
            result.append({"role": "tool", "content": observation, "tool_call_id": tool_call["id"]})

        elif response["type"] == "edit":
            tool = tools_by_name[tool_call["name"]]

            # Argumentos editados que llegan de Agent Inbox
            edited_args = response["args"]["args"]

            # Actualizamos la llamada del mensaje del modelo con el contenido editado
            ai_message = state["messages"][-1]  # el mensaje más reciente del estado
            current_id = tool_call["id"]  # id de la llamada que se edita

            # Nueva lista de llamadas: sin la editada, más la versión nueva (sin mutar la original)
            updated_tool_calls = [tc for tc in ai_message.tool_calls if tc["id"] != current_id] + [
                {"type": "tool_call", "name": tool_call["name"], "args": edited_args, "id": current_id}
            ]

            # Copia del mensaje con las llamadas actualizadas, en lugar de modificar el original.
            # Al devolverla en "messages", el reductor add_messages sobrescribe por id el mensaje existente.
            result.append(ai_message.model_copy(update={"tool_calls": updated_tool_calls}))

            if tool_call["name"] == "write_email":
                # Ejecutamos con los argumentos editados y añadimos solo el mensaje de herramienta
                observation = tool.invoke(edited_args)
                result.append({"role": "tool", "content": observation, "tool_call_id": current_id})
            elif tool_call["name"] == "schedule_meeting":
                observation = tool.invoke(edited_args)
                result.append({"role": "tool", "content": observation, "tool_call_id": current_id})
            else:
                raise ValueError(f"Llamada a herramienta no válida: {tool_call['name']}")

        elif response["type"] == "ignore":
            if tool_call["name"] == "write_email":
                # No se ejecuta; se explica al agente cómo seguir
                result.append({"role": "tool", "content": "El usuario ha ignorado este borrador de correo. Ignora este correo y termina el flujo.", "tool_call_id": tool_call["id"]})
                goto = END
            elif tool_call["name"] == "schedule_meeting":
                result.append({"role": "tool", "content": "El usuario ha ignorado este borrador de reunión. Ignora este correo y termina el flujo.", "tool_call_id": tool_call["id"]})
                goto = END
            elif tool_call["name"] == "Question":
                result.append({"role": "tool", "content": "El usuario ha ignorado esta pregunta. Ignora este correo y termina el flujo.", "tool_call_id": tool_call["id"]})
                goto = END
            else:
                raise ValueError(f"Llamada a herramienta no válida: {tool_call['name']}")

        elif response["type"] == "response":
            # El usuario da feedback en lenguaje natural
            user_feedback = response["args"]
            if tool_call["name"] == "write_email":
                # No se ejecuta; el feedback se incorpora al correo
                result.append({"role": "tool", "content": f"El usuario ha dado feedback, que podemos incorporar al correo. Feedback: {user_feedback}", "tool_call_id": tool_call["id"]})
            elif tool_call["name"] == "schedule_meeting":
                result.append({"role": "tool", "content": f"El usuario ha dado feedback, que podemos incorporar a la petición de reunión. Feedback: {user_feedback}", "tool_call_id": tool_call["id"]})
            elif tool_call["name"] == "Question":
                result.append({"role": "tool", "content": f"El usuario ha respondido a la pregunta; podemos usar su respuesta en las acciones siguientes. Feedback: {user_feedback}", "tool_call_id": tool_call["id"]})
            else:
                raise ValueError(f"Llamada a herramienta no válida: {tool_call['name']}")

        # Cualquier otra respuesta no es válida
        else:
            raise ValueError(f"Respuesta no válida: {response}")

    # Actualizamos el estado
    return Command(goto=goto, update={"messages": result})
```

🔍 **Qué ha pasado.** Solo se define la función. Observa los tres usos de `goto`: `llm_call` por defecto (se vuelve al modelo con el resultado) y `END` en cualquier `ignore`.

⚠️ **El bucle y las interrupciones múltiples.** Si el modelo hiciera varias llamadas sensibles en un solo mensaje, habría varios `interrupt` en el mismo nodo (uno por llamada). Por eso el prompt pide «una herramienta cada vez».

📘 **Ampliación oficial.** Un nodo que contiene `interrupt` **se reinicia desde el principio al reanudar**. Aquí, una consecuencia práctica: las herramientas **no sensibles** que preceden a una interrupción en el mismo mensaje (como `check_calendar_availability`) se **vuelven a ejecutar** al reanudar. Con herramientas simuladas es inocuo; con herramientas reales con efectos secundarios, ponlas después de la interrupción o hazlas idempotentes.

### 3.3 Montar el grafo

🎓 **Teoría.** El grafo del agente tiene el nodo LLM y `interrupt_handler`; **no hay arista de vuelta** `interrupt_handler → llm_call` porque la dirección la decide el propio `Command(goto=…)` del nodo. El grafo general añade el router, el manejador de interrupciones del triaje y el agente (subgrafo). Se compila **sin** checkpointer: las ejecuciones de la Lección 4 lo añaden al compilar.

💻 **Código** — `notebooks/hitl.ipynb` (celda 9)

```python
"""Lección 3.3 · Grafo del agente y grafo general."""


def should_continue(state: State) -> Literal["interrupt_handler", "__end__"]:
    """Enruta al gestor de interrupciones, o termina si se llamó a Done."""
    messages = state["messages"]
    last_message = messages[-1]
    if last_message.tool_calls:
        for tool_call in last_message.tool_calls:
            if tool_call["name"] == "Done":
                return END
            else:
                return "interrupt_handler"


# Construimos el agente
agent_builder = StateGraph(State)

# Nodos
agent_builder.add_node("llm_call", llm_call)
agent_builder.add_node("interrupt_handler", interrupt_handler)

# Aristas (interrupt_handler no necesita arista de salida: navega con Command(goto=...))
agent_builder.add_edge(START, "llm_call")
agent_builder.add_conditional_edges(
    "llm_call",
    should_continue,
    {
        "interrupt_handler": "interrupt_handler",
        END: END,
    },
)

# Compilamos el agente
response_agent = agent_builder.compile()

# Construimos el workflow general (input_schema: ver el Módulo 2, Lección 4.1)
overall_workflow = (
    StateGraph(State, input_schema=StateInput)
    .add_node(triage_router)
    .add_node(triage_interrupt_handler)
    .add_node("response_agent", response_agent)
    .add_edge(START, "triage_router")
)

email_assistant = overall_workflow.compile()
print(email_assistant.get_graph(xray=True).draw_mermaid())
```

🔍 **Qué ha pasado.** El diagrama muestra `triage_router` con aristas discontinuas hacia `triage_interrupt_handler`, `response_agent` y `__end__`, y el subgrafo con `llm_call` ⇄ `interrupt_handler`.

⚠️ Esta versión de `should_continue` es la del curso; devuelve `None` si el mensaje no tuviera llamadas (con `tool_choice="required"` siempre las hay). La del ejemplo final es más robusta (ver el Módulo 2, 3.3).

### 📌 Conceptos de la Lección 3

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Herramientas sensibles | Las que piden revisión humana antes de ejecutarse | `hitl_tools = ["write_email", "schedule_meeting", "Question"]` |
| Interrupción por llamada | Un `interrupt` por cada llamada sensible | `response = interrupt([request])[0]` |
| `accept` | Ejecuta con los argumentos originales | `tool.invoke(tool_call["args"])` |
| `edit` | Edita la llamada y ejecuta con los nuevos argumentos | `ai_message.model_copy(update={"tool_calls": ...})` |
| Historial coherente | La llamada y la ejecución deben coincidir | Reemplazo por `id` con `add_messages` |
| `ignore` | No ejecuta y termina | `goto = END` |
| `response` | Feedback como mensaje de herramienta; el agente regenera | `{"role": "tool", "content": "…Feedback: …"}` |
| `Command(goto=…)` | El nodo decide el siguiente paso; no hacen falta aristas de salida | `return Command(goto=goto, update=…)` |

---

## Lección 4 · Ejecutarlo: SDK y Agent Inbox

**Objetivo:** ejecutar el asistente hasta cada interrupción, responder con el SDK, distinguir editar de dar feedback y conectar Agent Inbox al despliegue local.

### 4.1 Aceptar

🎓 **Teoría.** Se compila el asistente con un *checkpointer*, se prepara un correo y se ejecuta con `stream` hasta que llegue a una interrupción. El objeto de interrupción se ve en el fragmento `__interrupt__`: su `value[0]['action_request']` es la llamada a herramienta con los argumentos propuestos. Para **reanudar** se usa `Command(resume=[…])` con una **lista de diccionarios con la clave `type`**: es el formato de la respuesta que se recibirá de Agent Inbox, por eso el grafo está diseñado así. Se acepta `schedule_meeting`, se llega a otra interrupción en `write_email`, se acepta y se termina. En la lista completa de llamadas hay una inicial a `check_calendar_availability` **en la que no se interrumpió**, luego `schedule_meeting` y `write_email` (interrumpidas y aprobadas) y, al final, `Done`.

💻 **Código** — `notebooks/hitl.ipynb` (celdas 11–14)

```python
"""Lección 4.1 · Ejecutar hasta la interrupción y aceptar."""
from langgraph.checkpoint.memory import InMemorySaver

# Correo al que responder
email_input_respond = {
    "to": "Lance Martín <lance@empresa.com>",
    "author": "Gestor del cliente <gestor@cliente.com>",
    "subject": "Temporada de impuestos: programemos una llamada",
    "email_thread": "Lance,\n\nOtra vez es temporada de impuestos y quería programar una llamada para hablar de tus estrategias de planificación fiscal de este año. Tengo algunas sugerencias que podrían ahorrarte dinero.\n\n¿Estás disponible la semana que viene? Me vendría mejor el martes o el jueves por la tarde, unos 45 minutos.\n\nUn saludo,\nGestor",
}

# Compilamos el grafo con un checkpointer (imprescindible para interrumpir y reanudar)
checkpointer = InMemorySaver()
graph = overall_workflow.compile(checkpointer=checkpointer)
thread_id_1 = uuid.uuid4()
thread_config_1 = {"configurable": {"thread_id": thread_id_1}}

# Ejecutamos hasta una llamada a herramienta en la que decidimos interrumpir
print("Ejecutando el grafo hasta la primera interrupción...")
for chunk in graph.stream({"email_input": email_input_respond}, config=thread_config_1):
    # Inspeccionamos el objeto de interrupción, si lo hay
    if "__interrupt__" in chunk:
        Interrupt_Object = chunk["__interrupt__"][0]
        print("\nOBJETO DE INTERRUPCIÓN:")
        print(f"Petición de acción: {Interrupt_Object.value[0]['action_request']}")

# Simulamos que el usuario acepta la llamada (primera interrupción: schedule_meeting)
print(f"\nSimulando que el usuario acepta la llamada {Interrupt_Object.value[0]['action_request']['action']}...")
for chunk in graph.stream(Command(resume=[{"type": "accept"}]), config=thread_config_1):
    if "__interrupt__" in chunk:
        Interrupt_Object = chunk["__interrupt__"][0]
        print("\nOBJETO DE INTERRUPCIÓN:")
        print(f"Petición de acción: {Interrupt_Object.value[0]['action_request']}")

# Segunda interrupción (write_email): la aceptamos también
print(f"\nSimulando que el usuario acepta la llamada {Interrupt_Object.value[0]['action_request']['action']}...")
for chunk in graph.stream(Command(resume=[{"type": "accept"}]), config=thread_config_1):
    if "__interrupt__" in chunk:
        Interrupt_Object = chunk["__interrupt__"][0]
        print("\nOBJETO DE INTERRUPCIÓN:")
        print(f"Petición de acción: {Interrupt_Object.value[0]['action_request']}")

# Historial completo del hilo
state = graph.get_state(thread_config_1)
for m in state.values["messages"]:
    m.pretty_print()
```

🔍 **Qué ha pasado.** Dos interrupciones, dos `accept`. En el historial verás: el correo («Responde al correo»), la llamada a `check_calendar_availability` **sin interrupción** y su resultado, `schedule_meeting` y su confirmación, `write_email` y su confirmación, y el `Done` final. Las llamadas exactas las decide el modelo y pueden variar.

⚠️ Hace falta el **mismo `thread_id`** en cada `stream` del mismo hilo (la configuración `thread_config_1`); con otro, empezarías un hilo nuevo.

### 4.2 Editar

🎓 **Teoría.** Se ejecuta con un correo hasta la primera interrupción (`schedule_meeting`, de 45 minutos). Se crean unos **argumentos editados** (30 minutos) y se reanuda con `Command(resume=[{"type": "edit", "args": {"args": edited_schedule_args}}])`. Luego se pausa `write_email`, y se modifica también, pasando otros argumentos editados. Así es como se suministran las cargas útiles con el SDK; son las que el agente recibirá automáticamente de Agent Inbox.

💻 **Código** — `notebooks/hitl.ipynb` (celdas 15–18)

```python
"""Lección 4.2 · Editar las llamadas y comprobar que el historial es coherente."""
# Nuevo hilo
checkpointer = InMemorySaver()
graph = overall_workflow.compile(checkpointer=checkpointer)
thread_id_2 = uuid.uuid4()
thread_config_2 = {"configurable": {"thread_id": thread_id_2}}

# Primera interrupción: el correo se clasifica como «respond» y el agente quiere schedule_meeting
print("Ejecutando el grafo hasta la primera interrupción...")
for chunk in graph.stream({"email_input": email_input_respond}, config=thread_config_2):
    if "__interrupt__" in chunk:
        Interrupt_Object = chunk["__interrupt__"][0]
        print(f"Petición de acción: {Interrupt_Object.value[0]['action_request']}")

# Simulamos que el usuario edita la llamada a schedule_meeting
print("\nSimulando que el usuario edita la llamada a schedule_meeting...")
edited_schedule_args = {
    "attendees": ["gestor@cliente.com", "lance@empresa.com"],
    "subject": "Conversación sobre planificación fiscal",
    "duration_minutes": 30,  # antes: 45
    "preferred_day": "2026-11-05",
    "start_time": 14,
}
for chunk in graph.stream(
    Command(resume=[{"type": "edit", "args": {"args": edited_schedule_args}}]), config=thread_config_2
):
    if "__interrupt__" in chunk:
        Interrupt_Object = chunk["__interrupt__"][0]
        print(f"Petición de acción: {Interrupt_Object.value[0]['action_request']}")

# Simulamos que el usuario edita la llamada a write_email
print("\nSimulando que el usuario edita la llamada a write_email...")
edited_email_args = {
    "to": "gestor@cliente.com",
    "subject": "Re: Temporada de impuestos: programemos una llamada",
    "content": "Hola, Gestor:\n\nGracias por escribirme sobre la planificación fiscal. He agendado una llamada de 30 minutos el jueves a las 14:00. ¿Te viene bien?\n\nUn saludo,\nLance Martín",
}
for chunk in graph.stream(
    Command(resume=[{"type": "edit", "args": {"args": edited_email_args}}]), config=thread_config_2
):
    if "__interrupt__" in chunk:
        Interrupt_Object = chunk["__interrupt__"][0]
        print(f"Petición de acción: {Interrupt_Object.value[0]['action_request']}")

state = graph.get_state(thread_config_2)
for m in state.values["messages"]:
    m.pretty_print()
```

🔍 **Qué ha pasado.** Mira el historial: la **propia llamada** a `schedule_meeting` tiene `duration_minutes: 30` (lo que editaste), no los 45 originales; la llamada se editó porque el manejador de interrupciones editó la llamada además de ejecutar la herramienta. Si no lo hubiera hecho, el historial tendría una llamada con 45 y un mensaje de herramienta con 30 (inconsistente), y el agente podría confundirse al redactar el correo. Lo mismo para el correo editado.

### 4.3 Feedback: la otra forma de intervenir

🎓 **Teoría.** El **feedback** es un mecanismo distinto del de **editar**: al editar, tú modificas la llamada y se ejecuta; con feedback das una indicación **en lenguaje natural** (tipo `response`, con `args` como una cadena) y dejas que el agente **regenere** la llamada. Es apropiado en algunos escenarios. En el historial se ve cómo, tras la llamada inicial, tu feedback queda capturado **como un mensaje de herramienta** y el agente hace un segundo intento viéndolo. Lo mismo con `write_email` («hazlo más corto y menos formal»).

| | **Editar** (`edit`) | **Feedback** (`response`) |
|---|---|---|
| Quién rehace la llamada | **Tú**, con argumentos concretos | **El agente**, a partir de tu texto |
| ¿Se ejecuta la herramienta en ese paso? | Sí, con tus argumentos | No: el agente propone otra llamada |
| Historial | Se **reescribe** la llamada original | Se **añade** un mensaje de herramienta con tu feedback |
| Úsalo cuando | Sabes exactamente qué debe valer cada campo | Quieres indicar una preferencia general |

💻 **Código** — `notebooks/hitl.ipynb` (celdas 20–25)

```python
"""Lección 4.3 · Feedback en lenguaje natural: el agente regenera la llamada."""
# Nuevo hilo
checkpointer = InMemorySaver()
graph = overall_workflow.compile(checkpointer=checkpointer)
thread_id_5 = uuid.uuid4()
thread_config_5 = {"configurable": {"thread_id": thread_id_5}}

# Primera interrupción: schedule_meeting
print("Ejecutando el grafo hasta la primera interrupción...")
for chunk in graph.stream({"email_input": email_input_respond}, config=thread_config_5):
    if "__interrupt__" in chunk:
        Interrupt_Object = chunk["__interrupt__"][0]
        print(f"Petición de acción: {Interrupt_Object.value[0]['action_request']}")

# Feedback sobre la reunión
print(f"\nSimulando feedback para {Interrupt_Object.value[0]['action_request']['action']}...")
for chunk in graph.stream(
    Command(resume=[{"type": "response", "args": "Agéndala a 30 minutos en lugar de 45, y prefiero reuniones por la tarde, después de las 14:00."}]),
    config=thread_config_5,
):
    if "__interrupt__" in chunk:
        Interrupt_Object = chunk["__interrupt__"][0]
        print(f"Petición de acción: {Interrupt_Object.value[0]['action_request']}")

# Aceptamos la nueva llamada a schedule_meeting
print(f"\nSimulando que el usuario acepta {Interrupt_Object.value[0]['action_request']['action']}...")
for chunk in graph.stream(Command(resume=[{"type": "accept"}]), config=thread_config_5):
    if "__interrupt__" in chunk:
        Interrupt_Object = chunk["__interrupt__"][0]
        print(f"Petición de acción: {Interrupt_Object.value[0]['action_request']}")

# Feedback sobre el correo
print(f"\nSimulando feedback para {Interrupt_Object.value[0]['action_request']['action']}...")
for chunk in graph.stream(
    Command(resume=[{"type": "response", "args": "Más corto y menos formal. Termina con una frase de que tengo ganas de la reunión."}]),
    config=thread_config_5,
):
    if "__interrupt__" in chunk:
        Interrupt_Object = chunk["__interrupt__"][0]
        print(f"Petición de acción: {Interrupt_Object.value[0]['action_request']}")

# Aceptamos el correo regenerado
print(f"\nSimulando que el usuario acepta {Interrupt_Object.value[0]['action_request']['action']}...")
for chunk in graph.stream(Command(resume=[{"type": "accept"}]), config=thread_config_5):
    if "__interrupt__" in chunk:
        Interrupt_Object = chunk["__interrupt__"][0]
        print(f"Petición de acción: {Interrupt_Object.value[0]['action_request']}")

state = graph.get_state(thread_config_5)
for m in state.values["messages"]:
    m.pretty_print()
```

🔍 **Qué ha pasado.** Tras la primera llamada a `schedule_meeting`, aparece un `ToolMessage` con tu feedback y el agente intenta una **segunda** llamada, esta vez con la duración corregida. Igual con `write_email`. El texto del nuevo correo lo redacta el modelo.

### 4.4 La herramienta `Question`

🎓 **Teoría.** Las interrupciones habilitan herramientas nuevas, en particular `Question`. Con un correo que hace una pregunta muy directa («¿quiero comida india o italiana?»), el agente llama a `Question` en lugar de adivinar. El usuario responde con tipo `response` («Hagamos india»), el agente escribe el correo, se acepta y se termina.

💻 **Código** — `notebooks/hitl.ipynb` (celdas 27–30)

```python
"""Lección 4.4 · El agente pregunta en lugar de adivinar."""
email_input_pregunta = {
    "to": "Lance Martín <lance@empresa.com>",
    "author": "Pareja <pareja@casa.example>",
    "subject": "¿Cena?",
    "email_thread": "Oye, ¿prefieres comida italiana o india esta noche?",
}

checkpointer = InMemorySaver()
graph = overall_workflow.compile(checkpointer=checkpointer)
thread_id_6 = uuid.uuid4()
thread_config_6 = {"configurable": {"thread_id": thread_id_6}}

print("Ejecutando el grafo hasta la primera interrupción...")
for chunk in graph.stream({"email_input": email_input_pregunta}, config=thread_config_6):
    if "__interrupt__" in chunk:
        Interrupt_Object = chunk["__interrupt__"][0]
        print(f"Petición de acción: {Interrupt_Object.value[0]['action_request']}")

print(f"\nSimulando la respuesta del usuario a {Interrupt_Object.value[0]['action_request']['action']}...")
for chunk in graph.stream(Command(resume=[{"type": "response", "args": "Hagamos india."}]), config=thread_config_6):
    if "__interrupt__" in chunk:
        Interrupt_Object = chunk["__interrupt__"][0]
        print(f"Petición de acción: {Interrupt_Object.value[0]['action_request']}")

print(f"\nSimulando que el usuario acepta {Interrupt_Object.value[0]['action_request']['action']}...")
for chunk in graph.stream(Command(resume=[{"type": "accept"}]), config=thread_config_6):
    if "__interrupt__" in chunk:
        Interrupt_Object = chunk["__interrupt__"][0]
        print(f"Petición de acción: {Interrupt_Object.value[0]['action_request']}")

state = graph.get_state(thread_config_6)
for m in state.values["messages"]:
    m.pretty_print()
```

🔍 **Qué ha pasado.** La primera interrupción es de la acción `Question`, con `allow_accept` y `allow_edit` desactivados; el feedback del usuario llega al agente como `ToolMessage` («El usuario ha respondido a la pregunta…»), y a partir de ahí el agente redacta el correo.

⚠️ Que el agente llame a `Question` depende del modelo y del prompt: con un modelo real puede preferir responder por su cuenta o hacer la pregunta con otras palabras.

### 4.5 Despliegue local y Agent Inbox

🎓 **Teoría.** Se ejecuta `langgraph dev` como en el Módulo 1 (se abre Studio) y se selecciona el grafo `email_assistant_hitl`. Al enviar un correo se ejecuta el router, luego el agente de respuesta, y el hilo se **interrumpe**, tal como con el SDK. Detalles del estado del despliegue:

| Aspecto | Despliegue local | Despliegue alojado |
|---|---|---|
| Servidor | *Stateless* | *Stateless* |
| Dónde se guardan los hilos | En el **sistema de archivos local**, carpeta `.langgraph_api` del proyecto | En **Postgres** |
| Hilos interrumpidos | Estado `interrupted`; visibles en Studio | Igual |

**Conectar Agent Inbox:** se entra en <https://dev.agentinbox.ai/>, se elige «add inbox» y se rellenan el **nombre del grafo** (el de `langgraph.json`, `email_assistant_hitl`), la **URL del despliegue local** (`http://127.0.0.1:2024/`) y un nombre. Aparece el mismo hilo que en Studio. Agent Inbox es solo una forma simple de ver los hilos interrumpidos del despliegue; cuando respondes (aceptar, editar, ignorar, feedback), **crea un objeto `Command` con `resume` y lo envía de vuelta al grafo**, exactamente lo que hiciste con el SDK. Tras aceptar el correo ya no hay hilos interrumpidos y, en Studio, el hilo termina en `Done`.

> **Sugerencia (no del curso, sin probar con Agent Inbox ni Studio en el navegador): usar el ejemplo final como grafo.** Crea un `langgraph.json` en esta carpeta que apunte a la variable `email_assistant` del ejemplo final (está a nivel de módulo y **sin** *checkpointer*, como pide la plataforma; en `langgraph dev` los hilos se guardan en `.langgraph_api`):
>
> ```json
> {
>   "dependencies": ["."],
>   "graphs": { "email_assistant_hitl": "./04-Modulo-4-Ejemplo-Final.py:email_assistant" },
>   "env": "../../.env"
> }
> ```
>
> `env` es relativo a este archivo: `../../.env` es el `.env` compartido de `LangChainAcademy`. Ajusta los `..` si mueves la carpeta. Luego `langgraph dev` y, en Agent Inbox, el nombre de grafo `email_assistant_hitl` y la URL `http://127.0.0.1:2024/`. Lo comprobado con el servidor real está en las notas de validación del informe final.

⚠️ La carpeta `.langgraph_api` se crea dentro del proyecto desde el que ejecutas `langgraph dev`; no la subas a ningún repositorio.

📘 **Ampliación oficial.** El servidor local sirve la API en `http://127.0.0.1:2024` (ver el Módulo 1, Lección 4.3). El modo `inmem` de `langgraph dev` es para desarrollo y pruebas, no para producción.

### 📌 Conceptos de la Lección 4

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Ejecutar hasta la interrupción | `stream` con checkpointer y `thread_id`; mirar `__interrupt__` | `chunk["__interrupt__"][0].value[0]["action_request"]` |
| Reanudar con el SDK | Misma carga útil que enviaría Agent Inbox | `Command(resume=[{"type": "accept"}])` |
| Editar | Argumentos nuevos dentro de `args.args` | `{"type": "edit", "args": {"args": {...}}}` |
| Feedback | Cadena en `args`; el agente regenera | `{"type": "response", "args": "…"}` |
| Editar ≠ feedback | Editar ejecuta con tus argumentos; feedback pide una nueva llamada | Tabla de 4.3 |
| `.langgraph_api` | Dónde viven los hilos en local | Carpeta del proyecto |
| Agent Inbox | Muestra hilos interrumpidos y envía un `Command` de vuelta | <https://dev.agentinbox.ai/> |

---

## Resumen del Módulo 4

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Pausar y pedir algo a una persona | `respuesta = interrupt([request])[0]` |
| Que Agent Inbox lo pinte | `request = {"action_request": {"action", "args"}, "config": {allow_*}, "description": md}` |
| Solo permitir ignorar y responder | `allow_ignore=True, allow_respond=True, allow_edit=False, allow_accept=False` |
| Aceptar con el SDK | `Command(resume=[{"type": "accept"}])` |
| Editar con el SDK | `Command(resume=[{"type": "edit", "args": {"args": {...}}}])` |
| Dar feedback con el SDK | `Command(resume=[{"type": "response", "args": "texto"}])` |
| Ignorar con el SDK | `Command(resume=[{"type": "ignore"}])` |
| Ver la interrupción pendiente | `chunk["__interrupt__"][0].value[0]["action_request"]` |
| Reemplazar un mensaje del estado | Devolver una copia con el mismo `id`: `msg.model_copy(update={...})` |
| Elegir el siguiente nodo desde el nodo | `return Command(update={...}, goto="llm_call")` |
| Interrumpir solo ciertas herramientas | `if tool_call["name"] not in hitl_tools: ejecutar y continue` |
| Preguntar al usuario desde el agente | Herramienta `Question` |
| Hilos en local | Carpeta `.langgraph_api` (con `langgraph dev`) |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| `ModuleNotFoundError: email_assistant` | El notebook importa prompts y esquemas del repositorio. Aquí se cargan desde el ejemplo final |
| El grafo no se pausa / error de checkpointer | `interrupt` exige compilar con checkpointer y pasar `thread_id` (en `langgraph dev` lo pone la plataforma) |
| Reanudo y empieza de cero | Otro `thread_id`: debe ser el mismo en cada `stream` del hilo |
| `TypeError` al leer la respuesta | La respuesta es una **lista**: `interrupt([request])[0]` |
| Historial inconsistente tras editar | Hay que editar **también** la llamada original, no solo ejecutar con los nuevos argumentos |
| La edición no se aplica | Los argumentos van en `{"type": "edit", "args": {"args": {...}}}` (dos niveles) |
| Agent Inbox envía las ediciones como cadenas | `tool.invoke` depende de la conversión de Pydantic; no probado con la bandeja real |
| Herramientas repetidas al reanudar | El nodo se reinicia: las no sensibles previas se vuelven a ejecutar; hazlas idempotentes |
| Varias llamadas sensibles en un mensaje | Habrá varios `interrupt` seguidos; el prompt pide «una herramienta cada vez» |
| El agente llama a `Question` o no según el día | Depende del modelo y del prompt; con `tool_choice="required"` siempre llama a alguna herramienta |
| `LangGraphDeprecatedSinceV05: input is deprecated` | Usa `input_schema=` en vez de `input=` |
| `langgraph dev` falla por el checkpointer | En scripts para la plataforma **no** se pasa `checkpointer` al compilar (Módulo 6) |

### ✅ Lista de comprobación

- [ ] He visto el vídeo «Human-in-the-Loop» (y la introducción del módulo, que no tiene transcripción)
- [ ] Sé qué campos tiene la carga útil del `interrupt` y qué pinta cada uno en Agent Inbox
- [ ] Sé las cuatro respuestas (`accept`, `edit`, `response`, `ignore`) y el formato exacto de cada una
- [ ] He hecho que un aviso `notify` pase por el `triage_interrupt_handler`
- [ ] Entiendo por qué al editar hay que editar también la llamada original
- [ ] Sé distinguir editar de dar feedback
- [ ] He ejecutado el asistente hasta la interrupción y reanudado con `Command(resume=…)`
- [ ] He visto la herramienta `Question` en acción
- [ ] He ejecutado el [ejemplo final](#ejemplo-final-integrador-del-módulo-4) (`python 04-Modulo-4-Ejemplo-Final.py`)
- [ ] (Opcional) He conectado Agent Inbox a `langgraph dev`

---

## Ejemplo final integrador del Módulo 4

Archivo: [`04-Modulo-4-Ejemplo-Final.py`](04-Modulo-4-Ejemplo-Final.py). Es un asistente de correo con *human in the loop* **autocontenido** (incluye los prompts, las utilidades y las herramientas del paquete `email_assistant` del repositorio, traducidos). Las «respuestas del usuario» las simula el propio programa, así que no necesitas Agent Inbox para ejecutarlo.

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| `MODELO`, `obtener_modelo()` | 2.1 | `init_chat_model` creado de forma perezosa |
| `HITL_TOOLS_PROMPT`, `AGENT_SYSTEM_PROMPT_HITL` | 2.1, 3.1 | Prompts del modo HITL, en español |
| `write_email`, `schedule_meeting`, `check_calendar_availability`, `Question`, `Done` | 2.1 | Herramientas simuladas + `Question` |
| `crear_peticion`, `format_for_display` | 1.2 | Carga útil del `interrupt` para Agent Inbox |
| `triage_router`, `triage_interrupt_handler` | 2.2, 2.3 | `notify` → interrupción; ignorar o responder |
| `llm_call`, `interrupt_handler`, `should_continue`, `construir_agente` | 3.1–3.3 | Interrupción por llamada sensible; aceptar/editar/ignorar/feedback |
| `overall_workflow`, `email_assistant`, `nuevo_hilo` | 3.3, 4.1 | Grafo general; compilación con y sin checkpointer |
| `avanzar`, `responder`, `aceptar_todo`, `demo_*` | 4.1–4.4 | `stream` hasta la interrupción y `Command(resume=[…])` |

### Código completo

```python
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
```

### Cómo ejecutarlo

```bash
# Desde la raíz del curso, con el entorno activado (cualquier carpeta funciona):
python "04-Modulo-4-Human-in-the-Loop/04-Modulo-4-Ejemplo-Final.py"                    # todas las demos
python "04-Modulo-4-Human-in-the-Loop/04-Modulo-4-Ejemplo-Final.py" editar feedback
python "04-Modulo-4-Human-in-the-Loop/04-Modulo-4-Ejemplo-Final.py" pregunta
```

🔍 **Qué verás:** (1) `aceptar`: dos interrupciones (`schedule_meeting`, `write_email`) aceptadas y la lista de llamadas del historial; (2) `editar`: las ediciones y la comprobación «duración en la llamada del historial: [30] → coherente»; (3) `feedback`: el agente regenera cada llamada tras tu texto; (4) `pregunta`: la herramienta `Question` y la respuesta del usuario; (5) `notificar`: un aviso del router que el usuario ignora (caso A) o convierte en respuesta (caso B).

⚠️ Con un modelo real **el flujo exacto cambia** (qué herramientas llama, cuántas revisiones pide). Por eso las demos que aceptan en bucle (`aceptar_todo`) tienen un tope de 10 aprobaciones. Las demos hacen llamadas reales a OpenAI (coste mínimo) y las interrupciones se guardan en memoria: no crean nada en LangSmith salvo trazas si tienes el trazado activado.

---

## Fuentes

**Del curso**
- Transcripción oficial del vídeo «Human-in-the-Loop», notebook `notebooks/hitl.ipynb` y código `src/email_assistant/email_assistant_hitl.py`, recogidos en `_archivo/transcripciones-originales/04-Modulo-4-Human-in-the-Loop.md`.
- Repositorio `langchain-ai/agents-from-scratch`: <https://github.com/langchain-ai/agents-from-scratch> (`src/email_assistant/{prompts,schemas,utils}.py`, `tools/default/prompt_templates.py`).
- Página del curso: <https://academy.langchain.com/courses/take/ambient-agents>

**Documentación oficial consultada para los apartados 📘**
- README de Agent Inbox (campos de la interrupción y formato de las respuestas): <https://github.com/langchain-ai/agent-inbox>
- Agent Inbox (interfaz de desarrollo): <https://dev.agentinbox.ai/>
- Interrupciones en LangGraph (reinicio del nodo al reanudar): <https://docs.langchain.com/oss/python/langgraph/interrupts>
- Servidor local (`langgraph dev`, puerto 2024): <https://docs.langchain.com/oss/python/langgraph/local-server>

**Siguiente:** [Módulo 5 · Memoria](../05-Modulo-5-Memoria/05-Modulo-5-Memoria-ESTUDIO.md).

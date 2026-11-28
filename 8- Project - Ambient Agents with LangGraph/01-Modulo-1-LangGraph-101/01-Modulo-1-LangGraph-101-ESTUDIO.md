# Módulo 1 · LangGraph 101 — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** todos los *system prompts*, descripciones de *tools*, peticiones de ejemplo y mensajes de salida de este documento y de su ejemplo final están en **español de España**, y los prompts piden al modelo que responda en ese idioma. Los **nombres** de funciones, tools y campos del estado (`write_email`, `messages`, `call_llm`…) se mantienen en inglés porque son identificadores técnicos. Excepciones inevitables: la documentación oficial y los datos que devuelvan servicios externos están en inglés.

> 📁 **Dónde ejecutar:** los fragmentos de las lecciones son independientes del resto de la carpeta (no leen archivos); ejecútalos desde la **carpeta raíz del curso** con el entorno activado. Los ejemplos finales (`*-Ejemplo-Final.py`, `Ejemplo-Global-…py`) calculan sus rutas desde su propia ubicación y **funcionan lanzados desde cualquier carpeta**. Guía de preparación: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> **Curso:** *Project: Ambient Agents with LangGraph* (LangChain Academy) · **Módulo 1**
> **Qué es este documento:** reorganización *práctica* de `01-Modulo-1-LangGraph-101.md` (que se conserva intacto en `_archivo/transcripciones-originales/` con la transcripción completa).
> **Fuentes:** transcripción oficial del vídeo «LangGraph 101», notebook `notebooks/langgraph_101.ipynb` y código `src/email_assistant/langgraph_101.py` de `langchain-ai/agents-from-scratch`, y, donde se indica con 📘, la documentación oficial de LangChain/LangGraph.
> **Idioma del código:** comentarios, docstrings, *prompts* y mensajes al modelo en español de España (en el curso original están en inglés; se han traducido para que todo se ejecute en español).
> **Requisito previo:** ninguno. Es la base de los cinco módulos siguientes. Entorno: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).
> **Nota sobre el vídeo:** la plataforma tiene **un único vídeo** («LangGraph 101») además de la introducción del módulo, que no tiene transcripción. Para estudiarlo mejor, esta guía lo reparte en cuatro lecciones temáticas, en el mismo orden en que habla el instructor.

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
| 1 | [Agentes ambientales y *tool calling*](#lección-1--agentes-ambientales-y-tool-calling) | Qué es un agente ambiental, agencia frente a predictibilidad, `init_chat_model`, `@tool`, `bind_tools` |
| 2 | [Workflows frente a agentes con LangGraph](#lección-2--workflows-frente-a-agentes-con-langgraph) | `StateGraph`, nodos, aristas, aristas condicionales, `MessagesState`, agente prediseñado |
| 3 | [Persistencia e interrupciones](#lección-3--persistencia-e-interrupciones) | *Checkpointer*, `thread_id`, `get_state`, `interrupt`, `Command(resume=…)` |
| 4 | [LangSmith, despliegue local y Studio](#lección-4--langsmith-despliegue-local-y-studio) | Trazas, `langgraph.json`, `langgraph dev`, LangGraph Studio |
| – | [Resumen](#resumen-del-módulo-1) | Chuleta, trampas y checklist |
| – | [Ejemplo final integrador](#ejemplo-final-integrador-del-módulo-1) | Un programa con todo lo visto |

---

## 0 · Preparación específica del Módulo 1

| Necesidad | Para qué |
|---|---|
| `OPENAI_API_KEY` en el `.env` de la raíz | Todos los fragmentos con modelo usan `openai:gpt-4.1` (el del curso) |
| Entorno compartido activado + `pip install -r requirements.txt` | `langchain`, `langgraph`, `langchain-openai`, `python-dotenv` |
| `LANGSMITH_API_KEY` + `LANGSMITH_TRACING=true` (opcional) | Ver las trazas de la Lección 4 |
| `langgraph-cli[inmem]` (opcional) | `langgraph dev` y Studio (Lección 4) |

⚠️ **Python:** el repositorio del curso exige `>=3.11,<3.14`; tu entorno compartido usa 3.14 (ver la Bienvenida, 4.1).

---

## Mapa mental del módulo

```
   EVENTO (llega un correo)                       ┌───────────────────────────────────────────┐
          │                                       │  Tres piezas que trabajan juntas           │
          ▼                                       │  LangChain  → modelos, @tool, bind_tools   │
   ┌──────────────┐  workflow: ruta fija          │  LangGraph  → control: estado·nodos·aristas│
   │   ROUTER     │  (lo dibujas en una pizarra)  │               persistencia·interrupciones │
   └──────┬───────┘                               │  LangSmith  → trazas y evaluación          │
          ▼                                       └───────────────────────────────────────────┘
   ┌──────────────┐  agente: bucle LLM ⇄ tools
   │  LLM + tools │  (no sabes la ruta hasta ejecutar)       L.1  ← tool calling
   └──────┬───────┘                                          L.2  ← workflow vs agente
          ▼                                                  L.3  ← checkpointer · interrupt
   checkpointer (thread_id) ─── pausa ─── humano ─── Command(resume)
          ▼
   langgraph.json ─► `langgraph dev` ─► Studio + API local (puerto 2024)       L.4
```

---

## Lección 1 · Agentes ambientales y *tool calling*

**Objetivo:** entender qué es un agente ambiental y dominar la pieza sobre la que se construyen todos los agentes: el modelo que llama a herramientas.

### 1.1 El chat no siempre es el patrón adecuado

🎓 **Teoría.** El chat es el patrón de interacción más familiar: el usuario pide algo, el agente llama a herramientas y responde. Pero hay tareas para las que no encaja. El instructor (Lance) enumera cuatro rasgos que definen a un **agente ambiental** (*ambient agent*):

| Rasgo | En un agente de chat | En un agente ambiental |
|---|---|---|
| Cómo arranca | El usuario le dice qué hacer | **Escucha eventos** pasivamente y reacciona (p. ej. «llega un correo») |
| Concurrencia | Una petición cada vez | **Muchos eventos a la vez** |
| Cuándo trabaja | Mientras el usuario espera | **En segundo plano** |
| Cuándo molesta al usuario | Siempre responde | **Solo avisa** cuando acaba, necesita una aclaración o quiere notificar algo |
| Latencia | Debe ser rápido | Puede tardar más: nadie está esperando |

> *Sin código:* esta idea es teoría pura y en el vídeo no tiene ejemplo de código.

El proyecto del curso es un **agente ambiental que gestiona el correo**: ingiere correos entrantes y hace triaje, redacta respuestas, agenda reuniones, pide aprobación humana para lo delicado y **aprende de tu feedback** con memoria.

### 1.2 Agencia frente a predictibilidad

🎓 **Teoría.** Para construirlo hay que pensar en dos ejes: la **agencia** (capacidad del sistema de tomar decisiones distintas) y la **predictibilidad** (lo previsibles que son esas decisiones). El instructor va subiendo la agencia paso a paso:

```
 baja agencia · alta predictibilidad                                   alta agencia · baja predictibilidad
 ────────────────────────────────────────────────────────────────────────────────────────────────────────►
  [correo] → LLM + write_email      [correo] → ROUTER → LLM + write_email      [correo] → LLM ⇄ {calendario,
   (siempre responde)                (el router decide si responde)             agenda, escribir} en bucle
        sistema simple                     WORKFLOW                                    AGENTE
```

- **Sistema simple:** por cada correo, siempre una llamada a `write_email`. Muy predecible, muy limitado.
- **Workflow:** llamadas a un LLM dentro de rutas de código predefinidas; aquí, un *router* antes de la herramienta decide si se envía el correo.
- **Agente:** el LLM tiene un **conjunto** de herramientas (consultar calendario, agendar reunión, escribir correo) y, cada vez que llama a una, su salida **vuelve al LLM**, que decide qué hacer después, en bucle, hasta una condición de terminación.

> «Si puedes dibujar fácilmente el flujo de control en una pizarra y es fácil enumerarlo de antemano, un workflow es apropiado, y suele tener menor latencia y coste que un agente. Si necesitas una toma de decisiones más flexible y no puedes saber hasta el momento de ejecución cómo querrás responder, un agente es más apropiado.»

*(Esta heurística se retoma en la Lección 2 con código; el curso construye después un sistema **híbrido**: router + agente.)*

### 1.3 LangChain, LangGraph y LangSmith

🎓 **Teoría.** Los tres funcionan juntos en el curso:

| Pieza | Para qué la usamos |
|---|---|
| **LangChain** | Integraciones: modelos de chat (`init_chat_model`), `@tool`, `bind_tools`, salidas estructuradas |
| **LangGraph** | Orquestación de agentes y workflows (control, persistencia, despliegue) |
| **LangSmith** | Observabilidad (trazas) y evaluación |

### 1.4 Modelos de chat: `init_chat_model` e `invoke`

🎓 **Teoría.** Los modelos de chat son la base de las aplicaciones con LLM: reciben una **lista de mensajes** y devuelven **un mensaje**. En LangChain la interfaz estándar es `init_chat_model`, a la que pasas `proveedor:modelo` y los parámetros que quieras. Todos los modelos tienen los mismos métodos; `invoke` pasa una entrada y devuelve una salida (si pasas una cadena, por debajo se convierte en un mensaje de chat). La salida es un mensaje con su `content` y sus `response_metadata`.

💻 **Código** — `notebooks/langgraph_101.ipynb` (celdas 1–4)

```python
"""Lección 1.4 · Un modelo de chat."""
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()  # carga OPENAI_API_KEY (y LANGSMITH_*) desde el .env de la raíz

# «proveedor:modelo» + parámetros. temperature=0 → respuestas lo más deterministas posible.
llm = init_chat_model("openai:gpt-4.1", temperature=0)

# Una cadena se convierte por debajo en un mensaje de usuario.
result = llm.invoke("¿Qué es un agente? Responde en español de España.")

print(type(result))                  # AIMessage
print(result.content)                # el texto de la respuesta
print(result.response_metadata)      # metadatos: modelo, uso de tokens, motivo de parada…
```

🔍 **Qué ha pasado.** `type(result)` es `AIMessage`. En el notebook, `Markdown(result.content)` (de `rich`) solo sirve para pintar el texto bonito en Jupyter; en un script basta `print`.

### 1.5 Herramientas: `@tool`

🎓 **Teoría.** Las **herramientas** son utilidades que pueden llamar los modelos de chat. En LangChain se crean a partir de funciones de Python con el decorador `@tool`: los **argumentos** y la **descripción** (el *docstring*) se infieren automáticamente y se pasan al modelo, para que sepa qué espera la herramienta. En el curso las herramientas son **simuladas** (*mock*): no acceden a ninguna API de correo real.

💻 **Código** — `notebooks/langgraph_101.ipynb` (celdas 5–8)

```python
"""Lección 1.5 · Una herramienta de correo (simulada)."""
from langchain.tools import tool


@tool
def write_email(to: str, subject: str, content: str) -> str:
    """Redacta y envía un correo electrónico."""
    # Respuesta simulada: en una aplicación real aquí se llamaría a la API de correo.
    return f"Correo enviado a {to} con asunto '{subject}' y contenido: {content}"


print(type(write_email))      # StructuredTool
print(write_email.args)       # esquema de argumentos inferido de la firma
print(write_email.description)  # el docstring: es lo que lee el modelo
```

🔍 **Qué ha pasado.** `write_email` ya no es una función: es un objeto `StructuredTool` con `name`, `description` y `args`. El **docstring es parte del prompt**: escríbelo pensando en el modelo.

### 1.6 `bind_tools` y ejecución independiente de la herramienta

🎓 **Teoría.** `bind_tools` enlaza una lista de herramientas al modelo. Dos parámetros útiles: **`tool_choice`** (con `"any"` se obliga al modelo a llamar a alguna de las herramientas, así que *siempre* llamará a una) y **`parallel_tool_calls`** (con `False`, una sola llamada cada vez; a veces los modelos hacen varias a la vez y así lo controlas). Al invocar, el modelo **no ejecuta nada**: produce una **salida estructurada** con los argumentos (`to`, `subject`, `content`). Después, **de forma independiente**, ejecutas la herramienta con esos argumentos. Es el componente fundacional para construir agentes.

💻 **Código** — `notebooks/langgraph_101.ipynb` (celdas 9–14) · *depende de 1.4 (`llm`) y 1.5 (`write_email`)*

```python
"""Lección 1.6 · Enlazar la herramienta al modelo y ejecutarla aparte.

Depende de los fragmentos 1.4 (llm) y 1.5 (write_email).
"""
# Conecta las herramientas al modelo: tool_choice="any" fuerza una llamada a herramienta;
# parallel_tool_calls=False permite como mucho una llamada por turno.
model_with_tools = llm.bind_tools([write_email], tool_choice="any", parallel_tool_calls=False)

# El modelo ya puede llamar a la herramienta.
output = model_with_tools.invoke("Redacta una respuesta a mi jefe (jefe@empresa.com) sobre la reunión de mañana")
print(type(output))          # AIMessage
print(output.tool_calls)     # lista de llamadas propuestas: nombre + argumentos + id

# Extraemos los argumentos propuestos y ejecutamos la herramienta POR SEPARADO.
args = output.tool_calls[0]["args"]
print(args)

result = write_email.invoke(args)
print(result)
```

🔍 **Qué ha pasado.** `output.content` suele venir vacío: la información está en `output.tool_calls`, p. ej. `[{'name': 'write_email', 'args': {'to': 'jefe@empresa.com', …}, 'id': 'call_…'}]`. La herramienta solo se ejecuta cuando **tú** llamas a `write_email.invoke(args)`. Esto ilustra el flujo simple del apartado 1.2: una herramienta `send_email` enlazada y forzada.

⚠️ `tool_choice="any"` y `parallel_tool_calls` dependen del proveedor. Con otros modelos (p. ej. DeepSeek) pueden comportarse distinto; no está probado en este curso.

### 📌 Conceptos de la Lección 1

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Agente ambiental | Escucha eventos, gestiona muchos a la vez, trabaja en segundo plano y avisa solo cuando hace falta | — |
| Agencia / predictibilidad | Capacidad de decidir distinto vs. lo previsibles que son esas decisiones | — |
| Workflow | LLM dentro de rutas de código predefinidas (menor latencia y coste) | — |
| Agente | LLM que llama a herramientas en bucle hasta una condición de terminación | — |
| `init_chat_model` | Interfaz estándar de modelos de chat de LangChain | `init_chat_model("openai:gpt-4.1", temperature=0)` |
| `invoke` | Una entrada → un mensaje (`AIMessage` con `content` y `response_metadata`) | `llm.invoke("…")` |
| `@tool` | Convierte una función en herramienta (argumentos y descripción inferidos) | `@tool def write_email(...)` |
| `bind_tools` | Enlaza herramientas al modelo | `llm.bind_tools([...], tool_choice="any", parallel_tool_calls=False)` |
| `tool_calls` | Salida estructurada del modelo; la herramienta se ejecuta aparte | `output.tool_calls[0]["args"]` |

---

## Lección 2 · Workflows frente a agentes con LangGraph

**Objetivo:** construir con LangGraph, de menos a más agencia: un workflow de un nodo, un agente «a mano» con bucle y el agente prediseñado.

### 2.1 Qué aporta LangGraph

🎓 **Teoría.** LangGraph es un *framework* de componentes de **bajo nivel** que permite construir y combinar con flexibilidad workflows y agentes: te sitúas donde quieras en la curva agencia/predictibilidad, o combinas ambos. Se compone de:

| Elemento | Qué es | Quién lo escribe |
|---|---|---|
| **Estado** | La información que quieres rastrear durante la aplicación (un esquema) | Tú |
| **Nodos** | Unidades de trabajo: funciones de Python (o TypeScript) que **controlas por completo**; reciben el estado y **devuelven una actualización** | Tú |
| **Aristas** | Transiciones entre nodos, dispuestas de antemano; dictan el flujo de control | Tú |

Aporta tres beneficios que el módulo recorre con ejemplos simples: **control** (esta lección), **persistencia** (Lección 3) y una **rampa de acceso** para probar, depurar y desplegar (Lección 4).

*Esquema del estado.* `StateGraph` recibe un objeto de estado. Opciones: `TypedDict` (rápido, **sin valores por defecto**), `dataclass` (admite valores por defecto) y Pydantic (algo más lento, **valida tipos**). Eliges según tu aplicación.

### 2.2 Un workflow de un solo nodo

🎓 **Teoría.** Tomamos lo que hicimos en 1.6 (modelo con herramientas → argumentos → ejecutar herramienta) y lo metemos **todo en un nodo**. Dos cosas: (1) el nodo recibe el estado (un diccionario) del que extraes las claves que quieras; (2) **devuelve un diccionario que actualiza el estado**. Por defecto, devolver una clave **sobrescribe** esa clave (más adelante, `MessagesState` hará *append*). El flujo se especifica con `add_node` y `add_edge`: de `START` al nodo y del nodo a `END`; luego se **compila**.

💻 **Código** — `notebooks/langgraph_101.ipynb` (celdas 15–18) · *depende de 1.4–1.6 (`model_with_tools`, `write_email`)*

```python
"""Lección 2.2 · Workflow de un solo nodo.

Depende de los fragmentos 1.4–1.6 (model_with_tools y write_email).
"""
from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class StateSchema(TypedDict):
    """Esquema del estado: una petición de entrada y el correo resultante."""

    request: str
    email: str


def write_email_node(state: StateSchema) -> StateSchema:
    """Nodo único: el modelo propone los argumentos y se ejecuta la herramienta.

    Args:
        state: Estado actual; se lee ``request``.

    Returns:
        Actualización del estado: ``email`` (se sobrescribe).
    """
    # Código imperativo que procesa la petición
    output = model_with_tools.invoke(state["request"])
    args = output.tool_calls[0]["args"]
    email = write_email.invoke(args)
    return {"email": email}


workflow = StateGraph(StateSchema)
workflow.add_node("write_email_node", write_email_node)
workflow.add_edge(START, "write_email_node")
workflow.add_edge("write_email_node", END)

app = workflow.compile()

# Ejecutar = invocar con un valor inicial del estado; devuelve el diccionario de estado final.
print(app.invoke({"request": "Redacta una respuesta a mi jefe (jefe@empresa.com) sobre la reunión de mañana"}))
```

🔍 **Qué ha pasado.** El resultado es `{'request': '…', 'email': 'Correo enviado a jefe@empresa.com …'}`: la salida de la herramienta se **escribió** (sobrescribiendo) en la clave `email`. Es un **workflow**: la ruta es fija y se dibuja en una línea.

### 2.3 Aristas condicionales y `MessagesState`: el agente «a mano»

🎓 **Teoría.** Con **aristas condicionales** hacemos enrutamiento condicional. Dividimos el grafo en dos nodos —*llamar al LLM* y *ejecutar la herramienta*— y una arista condicional que mira si `call_llm` hizo una llamada a herramienta: si la hizo, ejecuta la herramienta; si no, termina. Es muy común en agentes: **el enrutamiento condicional es la condición de terminación**. Además se usa **`MessagesState`**, un estado preconstruido de LangGraph con una única clave `messages` que, al actualizarse, **añade** a la lista en lugar de sobrescribir (justo lo que quieres para acumular los mensajes de la trayectoria de llamadas).

Diferencia clave que subraya el instructor: **las aristas condicionales devuelven el *nombre del siguiente nodo*; los nodos devuelven *actualizaciones del estado*.**

💻 **Código** — `notebooks/langgraph_101.ipynb` (celdas 19–21) · *depende de 1.4–1.6*

```python
"""Lección 2.3 · Nodo LLM + nodo de herramientas + arista condicional.

Depende de los fragmentos 1.4–1.6 (model_with_tools y write_email).
"""
from typing import Literal

from langgraph.graph import END, START, MessagesState, StateGraph


def call_llm(state: MessagesState) -> MessagesState:
    """Ejecuta el modelo con herramientas sobre los mensajes acumulados."""
    output = model_with_tools.invoke(state["messages"])
    return {"messages": [output]}  # MessagesState AÑADE este mensaje a la lista


def run_tool(state: MessagesState):
    """Ejecuta cada llamada a herramienta del último mensaje y devuelve los ToolMessage."""
    result = []
    for tool_call in state["messages"][-1].tool_calls:
        observation = write_email.invoke(tool_call["args"])
        # El ToolMessage debe llevar el id de la llamada a la que responde.
        result.append({"role": "tool", "content": observation, "tool_call_id": tool_call["id"]})
    return {"messages": result}


def should_continue(state: MessagesState) -> Literal["run_tool", "__end__"]:
    """Enruta a la herramienta o termina (devuelve el NOMBRE del siguiente nodo)."""
    last_message = state["messages"][-1]
    # Si el último mensaje es una llamada a herramienta, la ejecutamos.
    if last_message.tool_calls:
        return "run_tool"
    # Si no, terminamos (se responde al usuario).
    return END


workflow = StateGraph(MessagesState)
workflow.add_node("call_llm", call_llm)
workflow.add_node("run_tool", run_tool)
workflow.add_edge(START, "call_llm")
workflow.add_conditional_edges("call_llm", should_continue, {"run_tool": "run_tool", END: END})
workflow.add_edge("run_tool", END)

app = workflow.compile()

# En el notebook se dibuja con show_graph (utilidad del repo); aquí sacamos el diagrama como texto Mermaid.
print(app.get_graph().draw_mermaid())

result = app.invoke(
    {"messages": [{"role": "user", "content": "Redacta una respuesta a mi jefe (jefe@empresa.com) confirmando que quiero asistir a Interrupt."}]}
)
for m in result["messages"]:
    m.pretty_print()
```

🔍 **Qué ha pasado.** Se ven tres mensajes: la petición, el `AIMessage` con la llamada a `write_email` y el `ToolMessage` con la confirmación. Como la arista `run_tool → END` termina ahí, el modelo no llega a «ver» el resultado de la herramienta. Con solo estos componentes locales ya puedes construir muchas cosas.

⚠️ En el notebook la celda `show_graph(app)` importa `email_assistant.utils`, un paquete **del repositorio** (no está en esta carpeta): si copias esa celda sin el repo falla con `ModuleNotFoundError`. Aquí se sustituye por `draw_mermaid()`.

📘 **Ampliación oficial.** `get_graph().draw_mermaid_png()` (lo que usa `show_graph`) descarga la imagen del servicio web mermaid.ink por defecto, así que necesita red; `draw_mermaid()` devuelve solo el texto y funciona sin conexión (puedes pegarlo en <https://mermaid.live>).

### 2.4 El agente prediseñado

🎓 **Teoría.** Como los agentes son tan comunes, hay una abstracción preconstruida: en el vídeo, **`create_react_agent`**. Le pasas el modelo, la lista de herramientas y un *system prompt*. La diferencia con el grafo anterior: **tras ejecutar la herramienta, su salida vuelve al LLM**, que ve la llamada y responde con un mensaje indicando que se envió el correo; al no hacer más llamadas, el bucle termina.

💻 **Código** — `notebooks/langgraph_101.ipynb` (celda 22) · *depende de 1.4 y 1.5*

```python
"""Lección 2.4 · Agente prediseñado (como en el vídeo).

Depende de los fragmentos 1.4 (llm) y 1.5 (write_email).
"""
from langgraph.prebuilt import create_react_agent

agent = create_react_agent(
    model=llm,
    tools=[write_email],
    prompt="Responde a la petición del usuario usando las herramientas disponibles. Escribe en español de España.",
)

# Ejecutar el agente igual que antes, pasando mensajes.
result = agent.invoke(
    {"messages": [{"role": "user", "content": "Redacta una respuesta a mi jefe (jefe@empresa.com) confirmando que quiero asistir a Interrupt."}]}
)

for m in result["messages"]:
    m.pretty_print()
```

🔍 **Qué ha pasado.** Aparece un mensaje más que antes: el último `AIMessage`, sin llamadas a herramientas, con el que el modelo cierra tras ver el `ToolMessage`.

📘 **Ampliación oficial.** `create_react_agent` está **obsoleto en LangGraph v1**: la guía de migración lo sustituye por `create_agent` de `langchain.agents` (corre sobre LangGraph y añade *middleware*), y el parámetro `prompt` pasa a llamarse **`system_prompt`**. Sigue funcionando, pero emite un aviso de obsolescencia. El mismo ejemplo, actualizado (probado):

```python
from langchain.agents import create_agent

agent = create_agent(
    model=llm,
    tools=[write_email],
    system_prompt="Responde a la petición del usuario usando las herramientas disponibles. Escribe en español de España.",
)
```

*(El ejemplo final de este módulo usa `create_agent`.)*

### 📌 Conceptos de la Lección 2

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Estado | Esquema de la información que rastrea el grafo (`TypedDict`, `dataclass` o Pydantic) | `class StateSchema(TypedDict): …` |
| Nodo | Función `estado → actualización`; por defecto la clave devuelta se **sobrescribe** | `workflow.add_node("n", fn)` |
| Arista | Transición fija entre nodos | `workflow.add_edge(START, "n")` |
| Arista condicional | Función que devuelve el **nombre** del siguiente nodo | `add_conditional_edges("call_llm", should_continue, {...})` |
| `START` / `END` | Nodos especiales de entrada y salida | `from langgraph.graph import START, END` |
| `compile()` | Convierte el constructor en un grafo ejecutable | `app = workflow.compile()` |
| `MessagesState` | Estado con `messages` que **añade** en vez de sobrescribir | `StateGraph(MessagesState)` |
| Condición de terminación | Sin llamadas a herramientas (aquí); en el Módulo 2, la herramienta `Done` | `if last_message.tool_calls:` |
| Agente prediseñado | Bucle modelo ⇄ herramientas ya hecho | `create_react_agent(model, tools, prompt)` → hoy `create_agent(…, system_prompt=…)` |

---

## Lección 3 · Persistencia e interrupciones

**Objetivo:** dar memoria al grafo dentro de una conversación y poder pausarlo para pedir feedback humano.

### 3.1 *Checkpointer* y `thread_id`

🎓 **Teoría.** La persistencia es clave en un agente ambiental: permite que los agentes se **pausen** en tareas de larga duración. LangGraph tiene una capa integrada, implementada con ***checkpointers***: tras cada nodo se **guarda el estado del grafo**, de modo que, si lo pausas, ese estado queda disponible para reanudar más tarde (y, además, habilita la memoria a largo plazo del Módulo 5). Con un checkpointer hay que pasar un **`thread_id`**, que agrupa los *checkpoints* de una conversación para referenciarlos después. `agent.get_state(config)` devuelve la última instantánea del hilo.

💻 **Código** — `notebooks/langgraph_101.ipynb` (celdas 23–26) · *depende de 1.4 y 1.5*

```python
"""Lección 3.1 · Persistencia con InMemorySaver y thread_id.

Depende de los fragmentos 1.4 (llm) y 1.5 (write_email).
"""
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.prebuilt import create_react_agent

agent = create_react_agent(
    model=llm,
    tools=[write_email],
    prompt="Responde a la petición del usuario usando las herramientas disponibles. Escribe en español de España.",
    checkpointer=InMemorySaver(),   # guarda el estado tras cada nodo (en memoria: se pierde al cerrar)
)

config = {"configurable": {"thread_id": "1"}}   # el hilo de esta conversación
agent.invoke({"messages": [{"role": "user", "content": "¿Qué buenas prácticas hay para escribir correos?"}]}, config)

# Última instantánea del hilo.
state = agent.get_state(config)
for message in state.values["messages"]:
    message.pretty_print()

# Seguimos la conversación: el agente ve los mensajes anteriores porque están guardados en el hilo.
result = agent.invoke(
    {"messages": [{"role": "user", "content": "Bien, usa la lección 3 para redactar una respuesta a mi jefe confirmando que quiero asistir a Interrupt."}]},
    config,
)
for m in result["messages"]:
    m.pretty_print()

# Mismo thread_id: ahora sí, que escriba el correo.
result = agent.invoke(
    {"messages": [{"role": "user", "content": "Me gusta, escribe el correo a jefe@empresa.com"}]}, config
)
for m in result["messages"]:
    m.pretty_print()
```

🔍 **Qué ha pasado.** Tras la primera llamada, `get_state` solo muestra tu entrada y la respuesta. En la segunda, el agente propone un borrador porque **tiene los mensajes previos**; en la tercera llama a `write_email`, se ejecuta y confirma. Con otro `thread_id` empezarías de cero.

⚠️ `InMemorySaver` vive en la memoria del proceso: se pierde al cerrar el script o el kernel. En `langgraph dev` los hilos se guardan en el sistema de archivos local, y en un despliegue alojado en Postgres (Lección 4 y Módulo 6).

### 3.2 Interrupciones: `interrupt` y `Command(resume=…)`

🎓 **Teoría.** El *checkpointing* también permite **interrumpir** el grafo en puntos concretos. Se añade `interrupt(valor)` en un nodo y se compila con un *checkpointer*. Al ejecutar con `stream(..., stream_mode="updates")` (actualizaciones de cada nodo), al llegar a ese nodo el grafo **emite una interrupción** con el valor que pasaste. Para **reanudar** se usa el objeto `Command` con `resume=…`: **lo que pases a `resume` es lo que devuelve `interrupt()`** dentro del nodo; aquí se escribe en el estado como `user_feedback`. Este es el mecanismo de *human in the loop* de los Módulos 4 y 5.

💻 **Código** — `notebooks/langgraph_101.ipynb` (celdas 27–29)

```python
"""Lección 3.2 · Un grafo que se pausa para pedir feedback humano."""
from typing_extensions import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt


class State(TypedDict):
    """Estado del ejemplo."""

    input: str
    user_feedback: str


def step_1(state):
    """Primer paso: solo deja constancia en pantalla."""
    print("---Paso 1---")


def human_feedback(state):
    """Pausa el grafo y espera la respuesta del humano."""
    print("---Feedback humano---")
    # El valor del interrupt es lo que verá el usuario; lo que se pase a resume= es lo que devuelve.
    feedback = interrupt("Por favor, escribe tu feedback:")
    return {"user_feedback": feedback}


def step_3(state):
    """Tercer paso: solo se ejecuta cuando el humano ya ha respondido."""
    print("---Paso 3---")


builder = StateGraph(State)
builder.add_node("step_1", step_1)
builder.add_node("human_feedback", human_feedback)
builder.add_node("step_3", step_3)
builder.add_edge(START, "step_1")
builder.add_edge("step_1", "human_feedback")
builder.add_edge("human_feedback", "step_3")
builder.add_edge("step_3", END)

# Sin checkpointer no se puede interrumpir: hay que guardar el estado para reanudar.
memory = InMemorySaver()
graph = builder.compile(checkpointer=memory)

initial_input = {"input": "hola mundo"}
thread = {"configurable": {"thread_id": "1"}}

# Ejecuta hasta la primera interrupción.
for event in graph.stream(initial_input, thread, stream_mode="updates"):
    print(event)
    print("\n")

# Continúa la ejecución del grafo pasando el feedback humano.
for event in graph.stream(Command(resume="¡ve al paso 3!"), thread, stream_mode="updates"):
    print(event)
    print("\n")
```

🔍 **Qué ha pasado.** La primera ejecución imprime el paso 1, entra en `human_feedback` y la última emisión contiene la clave `__interrupt__` con el valor «Por favor, escribe tu feedback:». La segunda reanuda en el **mismo `thread_id`**: `interrupt()` devuelve `"¡ve al paso 3!"`, que acaba en `user_feedback`, y se ejecuta el paso 3.

⚠️ Verás «---Feedback humano---» **dos veces**: al reanudar, el nodo se ejecuta **desde el principio**.

📘 **Ampliación oficial (documentación de interrupciones).** (1) Al reanudar, el nodo se reinicia entero, por lo que el código anterior al `interrupt()` se ejecuta de nuevo: los efectos secundarios previos deben ser **idempotentes** o ir después de la interrupción / en otro nodo. (2) **No envuelvas `interrupt()` en un `try/except` genérico**: la pausa se implementa lanzando una excepción, y capturarla impide que llegue al grafo. (3) Reanudar exige el **mismo `thread_id`**; con uno nuevo empiezas un hilo vacío.

### 📌 Conceptos de la Lección 3

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Persistencia | Guardar el estado del grafo para pausar y reanudar | `compile(checkpointer=…)` |
| *Checkpointer* | Guarda un *checkpoint* tras cada nodo | `InMemorySaver()` |
| `thread_id` | Identifica la conversación/hilo al que pertenecen los checkpoints | `{"configurable": {"thread_id": "1"}}` |
| `get_state` | Última instantánea del hilo | `agent.get_state(config).values["messages"]` |
| `interrupt` | Pausa el grafo y entrega una carga útil al humano | `feedback = interrupt("…")` |
| `Command(resume=…)` | Reanuda; su valor es el retorno de `interrupt()` | `graph.stream(Command(resume="…"), thread)` |
| `stream_mode="updates"` | Emite la actualización de cada nodo (y `__interrupt__`) | `graph.stream(x, cfg, stream_mode="updates")` |

---

## Lección 4 · LangSmith, despliegue local y Studio

**Objetivo:** observar lo que hace el agente y convertir el código de un notebook en una aplicación desplegable.

### 4.1 Trazas con LangSmith

🎓 **Teoría.** Con dos variables de entorno configuradas (`LANGSMITH_TRACING=true` y `LANGSMITH_API_KEY`), **todo lo que se ejecuta queda registrado en LangSmith**. Abriendo la traza de una ejecución se ven los nodos del grafo; dentro de la llamada al modelo, las **herramientas enlazadas**, la lista de mensajes que recibió el LLM y la llamada a herramienta resultante; después el nodo de herramientas (invocación y salida como `ToolMessage`) y, al volver al agente, la última llamada al modelo con el mensaje que confirma el envío. Registra además metadatos útiles.

> *Sin código:* se configura en el `.env` (`LANGSMITH_TRACING=true`, `LANGSMITH_API_KEY=…`, `LANGSMITH_PROJECT=…`; si tu cuenta es de la UE, añade `LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com`). Mira la Bienvenida, sección 5.

### 4.2 Estructura de una aplicación desplegable

🎓 **Teoría.** Todo lo hecho en un notebook es ideal para prototipar, pero ¿cómo lo conviertes en una aplicación desplegable? La respuesta es **LangGraph Platform** (hoy, *LangSmith Deployment*): convierte tu workflow o agente en un **servidor desplegable con una API** y te da un IDE interactivo, **LangGraph Studio**. Solo hace falta una estructura de proyecto con el código de los grafos, las variables de entorno, las dependencias y, sobre todo, **`langgraph.json`**: el archivo de configuración que lista dependencias, **grafos** (nombre → ruta del archivo y variable), variables de entorno y lo necesario para arrancar el servidor.

💻 **Código** — `src/email_assistant/langgraph_101.py` (del repositorio, traducido; es el grafo de la lección 2.3 convertido en archivo)

```python
"""Grafo de la Lección 2.3 como módulo desplegable (equivalente a langgraph_101.py del repositorio)."""
from typing import Literal

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langgraph.graph import END, START, MessagesState, StateGraph

load_dotenv()


@tool
def write_email(to: str, subject: str, content: str) -> str:
    """Redacta y envía un correo electrónico."""
    # Respuesta simulada: en una aplicación real se llamaría a la API de correo.
    return f"Correo enviado a {to} con asunto '{subject}' y contenido: {content}"


llm = init_chat_model("openai:gpt-4.1", temperature=0)
model_with_tools = llm.bind_tools([write_email], tool_choice="any")


def call_llm(state: MessagesState) -> MessagesState:
    """Ejecuta el modelo."""
    output = model_with_tools.invoke(state["messages"])
    return {"messages": [output]}


def run_tool(state: MessagesState) -> MessagesState:
    """Ejecuta las llamadas a herramienta."""
    result = []
    for tool_call in state["messages"][-1].tool_calls:
        observation = write_email.invoke(tool_call["args"])
        result.append({"role": "tool", "content": observation, "tool_call_id": tool_call["id"]})
    return {"messages": result}


def should_continue(state: MessagesState) -> Literal["run_tool", "__end__"]:
    """Enruta a las herramientas o termina."""
    if state["messages"][-1].tool_calls:
        return "run_tool"
    return END


workflow = StateGraph(MessagesState)
workflow.add_node("call_llm", call_llm)
workflow.add_node("run_tool", run_tool)
workflow.add_edge(START, "call_llm")
workflow.add_conditional_edges("call_llm", should_continue, {"run_tool": "run_tool", END: END})
workflow.add_edge("run_tool", END)

# Esta variable es la que apunta langgraph.json (nombre_del_archivo.py:app).
app = workflow.compile()
```

💻 **`langgraph.json` del repositorio** (raíz del repo; lista **todos** los grafos del curso)

```json
{
    "dockerfile_lines": [],
    "graphs": {
      "langgraph101": "./src/email_assistant/langgraph_101.py:app",
      "email_assistant": "./src/email_assistant/email_assistant.py:email_assistant",
      "email_assistant_hitl": "./src/email_assistant/email_assistant_hitl.py:email_assistant",
      "email_assistant_hitl_memory": "./src/email_assistant/email_assistant_hitl_memory.py:email_assistant",
      "email_assistant_hitl_memory_gmail": "./src/email_assistant/email_assistant_hitl_memory_gmail.py:email_assistant",
      "cron": "./src/email_assistant/cron.py:graph"
    },
    "python_version": "3.11",
    "env": ".env",
    "dependencies": [
      "."
    ]
}
```

📘 **Ampliación oficial (estructura de la aplicación).** `graphs` asigna a cada grafo un nombre único y su ubicación con la forma `./ruta/archivo.py:variable`; la variable puede ser un grafo compilado o una función que lo construya. `dependencies` lista los paquetes (o rutas locales, como `"."`); `env` apunta al archivo de variables para ejecuciones locales (en producción se recomiendan las variables del propio despliegue); `dockerfile_lines` añade líneas al Dockerfile.

> **Sugerencia (no del curso, sin probar con Studio en el navegador): usar el ejemplo final como grafo.** Como tu carpeta no es el repositorio del curso, puedes crear un `langgraph.json` dentro de esta carpeta que apunte al `app` del ejemplo final (la variable `app` está definida a nivel de módulo y **sin** *checkpointer*, como pide la plataforma; el modelo se crea de forma perezosa, así que importar el archivo no necesita clave):
>
> ```json
> {
>   "dependencies": ["."],
>   "graphs": { "langgraph101": "./01-Modulo-1-Ejemplo-Final.py:app" },
>   "env": "../../.env"
> }
> ```
>
> `env` es relativo a este archivo: `../../.env` es el `.env` compartido de `LangChainAcademy`. Ajusta los `..` si mueves la carpeta. Lo comprobado con el servidor real está en las notas de validación del informe final.

### 4.3 Despliegue local y LangGraph Studio

🎓 **Teoría.** Hay varias opciones de despliegue. La más simple y gratuita es el **despliegue local**: `langgraph dev` desde la raíz del proyecto, que levanta un servidor LangGraph en tu máquina, con persistencia en el **sistema de archivos local**. Existen también opciones autoalojadas y alojadas, que usan **Postgres** (Módulo 6). Al ejecutar `langgraph dev` se abre en el navegador **LangGraph Studio**, donde ves los grafos del repositorio. En Studio: eliges `langgraph101`, rellenas el panel de entrada (`messages`), envías, y ves el estado del grafo con **cada nodo y las actualizaciones de estado** de ese nodo. Desde ahí, «Open run in LangSmith» abre la traza (la llamada al LLM en `call_llm` y la ejecución de la herramienta en `run_tool`). El servidor local también ofrece **documentación de la API** con todos sus endpoints.

💻 **Comandos**

```bash
pip install -U "langgraph-cli[inmem]"   # ya está en requirements.txt
langgraph dev                           # desde la carpeta que contiene langgraph.json
```

📘 **Ampliación oficial (servidor local).** La API se sirve en `http://127.0.0.1:2024` (documentación en `/docs`) y Studio se abre en `https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024` (con Safari, usa `langgraph dev --tunnel`). El modo `inmem` está pensado para **desarrollo y pruebas**; para producción hace falta un almacenamiento persistente. Requiere Python 3.11 o superior.

⚠️ Studio y el servidor local usan tu `LANGSMITH_API_KEY` para el acceso a Studio. Si tu cuenta de LangSmith está en la UE, revisa `LANGSMITH_ENDPOINT` en la Bienvenida.

### 📌 Conceptos de la Lección 4

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Trazado | Registro de cada ejecución en LangSmith con dos variables de entorno | `LANGSMITH_TRACING=true` |
| `langgraph.json` | Configuración del proyecto desplegable: dependencias, grafos, `env` | `"graphs": {"nombre": "./f.py:var"}` |
| LangGraph Platform / LangSmith Deployment | Convierte un grafo en servidor con API | — |
| Despliegue local | `langgraph dev`, gratis; hilos en archivos locales | `langgraph dev` |
| LangGraph Studio | IDE para inspeccionar y depurar el agente | `smith.langchain.com/studio/?baseUrl=…` |

---

## Resumen del Módulo 1

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Crear un modelo de chat | `llm = init_chat_model("openai:gpt-4.1", temperature=0)` |
| Hacer una herramienta | `@tool def f(a: str) -> str: """Descripción"""` |
| Ver los argumentos/descripción de una tool | `f.args` · `f.description` |
| Forzar que el modelo llame a una herramienta | `llm.bind_tools([f], tool_choice="any", parallel_tool_calls=False)` |
| Ejecutar la herramienta propuesta | `f.invoke(output.tool_calls[0]["args"])` |
| Definir el estado | `class S(TypedDict): a: str` · o `MessagesState` |
| Añadir nodos y aristas | `g.add_node("n", fn)` · `g.add_edge(START, "n")` |
| Enrutar según el estado | `g.add_conditional_edges("n", fn, {"x": "x", END: END})` |
| Compilar y ejecutar | `app = g.compile()` · `app.invoke({...})` |
| Un agente listo | `create_agent(model=llm, tools=[f], system_prompt="…")` |
| Persistir entre llamadas | `compile(checkpointer=InMemorySaver())` + `config={"configurable": {"thread_id": "1"}}` |
| Ver el estado del hilo | `agent.get_state(config).values` |
| Pausar para pedir feedback | `x = interrupt("pregunta")` |
| Reanudar | `graph.stream(Command(resume=valor), config)` |
| Ver el grafo | `print(app.get_graph().draw_mermaid())` |
| Levantar el servidor local + Studio | `langgraph dev` (con `langgraph.json`) |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| `ModuleNotFoundError: email_assistant` | El notebook importa utilidades del repositorio (`show_graph`, etc.). Aquí están sustituidas por código autocontenido |
| `output.content` vacío | Con `tool_choice="any"` la información está en `output.tool_calls` |
| La herramienta «no hizo nada» | El modelo solo propone argumentos; hay que ejecutar `tool.invoke(args)` (o usar un nodo/agente que lo haga) |
| El mensaje de herramienta no casa | Todo `ToolMessage` necesita el `tool_call_id` de la llamada |
| Se sobrescribe una clave del estado | Es el comportamiento por defecto; para acumular usa `MessagesState` (o un *reducer*) |
| «Checkpointer needed» al interrumpir | `interrupt` exige compilar con un *checkpointer* y pasar `thread_id` |
| El nodo se ejecuta dos veces al reanudar | Es normal: se reinicia desde el principio; pon los efectos secundarios después del `interrupt` |
| Reanudo y empieza de cero | Cambiaste el `thread_id`: debe ser el mismo |
| `create_react_agent` avisa de obsolescencia | Usa `create_agent(…, system_prompt=…)` |
| El grafo desplegado falla por el checkpointer | En scripts para `langgraph dev`/plataforma **no** se pasa `checkpointer` al compilar (Módulo 6) |

### ✅ Lista de comprobación

- [ ] He visto el vídeo «LangGraph 101» (y la introducción del módulo, que no tiene transcripción)
- [ ] Sé explicar qué es un agente ambiental y en qué se diferencia de uno de chat
- [ ] Sé decidir entre workflow y agente con la heurística de la pizarra
- [ ] He ejecutado `init_chat_model`, `@tool` y `bind_tools` y ejecutado la herramienta aparte
- [ ] He construido el workflow de un nodo y el agente «a mano» con arista condicional
- [ ] He usado `MessagesState` y sé por qué *añade* en lugar de sobrescribir
- [ ] He probado un agente con `InMemorySaver` y `thread_id`
- [ ] He pausado y reanudado un grafo con `interrupt` y `Command(resume=…)`
- [ ] He ejecutado el [ejemplo final](#ejemplo-final-integrador-del-módulo-1) (`python 01-Modulo-1-Ejemplo-Final.py`)
- [ ] (Opcional) He levantado `langgraph dev` y visto el grafo en Studio

---

## Ejemplo final integrador del Módulo 1

Archivo: [`01-Modulo-1-Ejemplo-Final.py`](01-Modulo-1-Ejemplo-Final.py). Es un programa propio y coherente (un asistente que redacta correos a un jefe) que reúne **todo** el módulo, con una demo por función.

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| `MODELO`, `obtener_modelo()` | 1.4 | `init_chat_model` configurable en una línea, creado de forma perezosa |
| `write_email` | 1.5 | `@tool` con docstring estilo Google |
| `modelo_con_herramientas()` | 1.6 | `bind_tools(tool_choice="any", parallel_tool_calls=False)` |
| `demo_modelo`, `demo_herramientas` | 1.4–1.6 | `invoke`, `tool_calls`, ejecución independiente |
| `EstadoWorkflow`, `construir_workflow`, `demo_workflow` | 2.2 | `StateGraph`, nodo único, `START`/`END` |
| `llamar_llm`, `ejecutar_herramienta`, `debe_continuar`, `construir_agente_manual`, `demo_bucle` | 2.3 | `MessagesState`, arista condicional |
| `demo_agente` | 2.4 | `create_agent` (sustituto de `create_react_agent`) |
| `demo_persistencia` | 3.1 | `InMemorySaver`, `thread_id`, `get_state` |
| `EstadoInterrupcion`, `feedback_humano`, `demo_interrupcion` | 3.2 | `interrupt`, `Command(resume=…)`, `stream_mode="updates"` |
| `app` (nivel de módulo) | 4.2–4.3 | Grafo listo para `langgraph dev` y Studio, sin *checkpointer* |

### Código completo

```python
"""
EJEMPLO FINAL DEL MÓDULO 1 · LangGraph 101 con un asistente que redacta correos
================================================================================

Un único programa que reúne TODO lo explicado en el Módulo 1 de «Project: Ambient
Agents with LangGraph»:

    Lección 1 · Agentes ambientales y *tool calling*
        ``demo_modelo``         ``init_chat_model`` e ``invoke`` (mensaje de salida y metadatos).
        ``demo_herramientas``   ``@tool``, ``bind_tools(tool_choice, parallel_tool_calls)`` y
                                ejecución independiente de la herramienta con los argumentos.
    Lección 2 · Workflows frente a agentes con LangGraph
        ``demo_workflow``       ``StateGraph`` con un solo nodo (``TypedDict``, nodos y aristas).
        ``demo_bucle``          Agente «a mano»: ``MessagesState``, arista condicional y bucle.
        ``demo_agente``         Agente prediseñado (``create_agent``; en el vídeo, ``create_react_agent``).
    Lección 3 · Persistencia e interrupciones
        ``demo_persistencia``   *Checkpointer* + ``thread_id`` + ``get_state``.
        ``demo_interrupcion``   ``interrupt`` + ``Command(resume=...)`` con ``stream_mode="updates"``.
    Lección 4 · Despliegue local y Studio
        ``app``                 Grafo de nivel de módulo, listo para ``langgraph dev`` (ver la guía).

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY``. Opcional: ``LANGSMITH_*``.
* Paquetes: langchain, langchain-openai, langgraph, python-dotenv (ver ``requirements.txt``).
* Todas las demos llaman al modelo salvo ``interrupcion``, que no lo necesita.

Cambiar de modelo
-----------------
El modelo se define en UNA línea (``MODELO``). El curso usa ``openai:gpt-4.1``. Alternativa DeepSeek
(requiere ``pip install langchain-deepseek`` y ``DEEPSEEK_API_KEY``)::

    init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)

Límites: ``tool_choice="any"`` (llamada forzada a herramientas) y la salida estructurada pueden
comportarse distinto con DeepSeek; no se ha probado. Las trazas de LangSmith no cambian de proveedor.

Uso
---
    python 01-Modulo-1-Ejemplo-Final.py                      # todas las demos
    python 01-Modulo-1-Ejemplo-Final.py modelo herramientas  # solo esas demos
    # demos: modelo | herramientas | workflow | bucle | agente | persistencia | interrupcion
"""

import sys
import uuid
from functools import lru_cache
from typing import Any, Dict, List, Literal, TypedDict

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.types import Command, interrupt

load_dotenv()  # OPENAI_API_KEY, LANGSMITH_*… (busca el .env hacia arriba desde este archivo)

# En Windows la consola puede no admitir los emojis o símbolos que a veces
# devuelve el modelo: forzamos UTF-8 (y sustituimos lo imposible) para no fallar.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# =============================================================================
# 0. CONFIGURACIÓN DEL MODELO (una sola línea que cambiar)
# =============================================================================
MODELO = "openai:gpt-4.1"   # el del curso; alternativa: "deepseek:deepseek-chat" (ver cabecera)

# Petición de ejemplo que se reutiliza en varias demos.
PETICION_JEFE = "Redacta una respuesta a mi jefe (jefe@empresa.com) sobre la reunión de mañana."
PETICION_INTERRUPT = "Redacta una respuesta a mi jefe (jefe@empresa.com) confirmando que quiero asistir a Interrupt."


@lru_cache(maxsize=1)
def obtener_modelo():
    """Crea (una sola vez) el modelo de chat del curso.

    Se crea de forma perezosa para poder importar este archivo (por ejemplo desde
    ``langgraph dev``) sin que haga falta una clave de API hasta la primera llamada.

    Returns:
        Un modelo de chat de LangChain con temperatura 0.
    """
    return init_chat_model(MODELO, temperature=0)


# =============================================================================
# 1. HERRAMIENTA (Lección 1)
# =============================================================================
@tool
def write_email(to: str, subject: str, content: str) -> str:
    """Redacta y envía un correo electrónico.

    Args:
        to: Dirección del destinatario.
        subject: Asunto del correo.
        content: Cuerpo del correo.

    Returns:
        Un texto de confirmación (en una aplicación real se llamaría a la API de correo).
    """
    # Respuesta simulada: aquí iría la llamada a Gmail u otra API de correo.
    return f"Correo enviado a {to} con asunto «{subject}» y contenido: {content}"


def modelo_con_herramientas():
    """Devuelve el modelo con ``write_email`` enlazada y llamada forzada a herramientas.

    ``tool_choice="any"`` obliga a llamar a alguna herramienta; ``parallel_tool_calls=False``
    limita a una llamada por turno (Lección 1).
    """
    return obtener_modelo().bind_tools([write_email], tool_choice="any", parallel_tool_calls=False)


# =============================================================================
# 2. DEMOS DE LA LECCIÓN 1
# =============================================================================
def demo_modelo() -> None:
    """Lección 1: ``init_chat_model`` + ``invoke`` y qué contiene el mensaje de salida."""
    print("\n===== Lección 1 · Modelo de chat =====")
    resultado = obtener_modelo().invoke("¿Qué es un agente? Responde en español de España, en una frase.")
    print("Tipo de salida :", type(resultado).__name__)
    print("Contenido      :", resultado.content)
    print("Metadatos      :", list(resultado.response_metadata))


def demo_herramientas() -> None:
    """Lección 1: la herramienta se describe sola, el modelo propone argumentos y la herramienta se ejecuta aparte."""
    print("\n===== Lección 1 · Tool calling =====")
    print("Argumentos inferidos de la firma:", list(write_email.args))
    print("Descripción (docstring)         :", write_email.description.splitlines()[0])

    salida = modelo_con_herramientas().invoke(PETICION_JEFE)
    llamada = salida.tool_calls[0]
    print("El modelo propone la llamada     :", llamada["name"], llamada["args"])

    # El modelo SOLO produce una salida estructurada; la herramienta se ejecuta de forma independiente.
    print("Resultado de ejecutar la herramienta:", write_email.invoke(llamada["args"]))


# =============================================================================
# 3. LECCIÓN 2 · WORKFLOW Y AGENTES CON LANGGRAPH
# =============================================================================
class EstadoWorkflow(TypedDict):
    """Estado del workflow más simple: una petición de entrada y un correo de salida."""

    request: str
    email: str


def nodo_escribir_correo(state: EstadoWorkflow) -> Dict[str, str]:
    """Nodo único: el modelo propone los argumentos y se ejecuta ``write_email``.

    Args:
        state: Estado actual (se lee ``request``).

    Returns:
        Actualización del estado: ``email`` se SOBRESCRIBE (comportamiento por defecto).
    """
    salida = modelo_con_herramientas().invoke(state["request"])
    return {"email": write_email.invoke(salida.tool_calls[0]["args"])}


def construir_workflow():
    """Construye y compila el workflow START -> nodo -> END (control explícito, sin bucle)."""
    flujo = StateGraph(EstadoWorkflow)
    flujo.add_node("write_email_node", nodo_escribir_correo)
    flujo.add_edge(START, "write_email_node")
    flujo.add_edge("write_email_node", END)
    return flujo.compile()


def llamar_llm(state: MessagesState) -> Dict[str, List[Any]]:
    """Nodo ``call_llm``: ejecuta el modelo con herramientas sobre los mensajes acumulados."""
    salida = modelo_con_herramientas().invoke(state["messages"])
    return {"messages": [salida]}  # MessagesState AÑADE el mensaje (no sobrescribe)


def ejecutar_herramienta(state: MessagesState) -> Dict[str, List[Dict[str, Any]]]:
    """Nodo ``run_tool``: ejecuta cada llamada a herramienta del último mensaje."""
    resultado = []
    for llamada in state["messages"][-1].tool_calls:
        observacion = write_email.invoke(llamada["args"])
        resultado.append({"role": "tool", "content": observacion, "tool_call_id": llamada["id"]})
    return {"messages": resultado}


def debe_continuar(state: MessagesState) -> Literal["run_tool", "__end__"]:
    """Arista condicional: devuelve el NOMBRE del siguiente nodo (los nodos devuelven actualizaciones).

    Returns:
        ``"run_tool"`` si el último mensaje pide una herramienta; ``END`` si no.
    """
    if state["messages"][-1].tool_calls:
        return "run_tool"
    return END


def construir_agente_manual():
    """Construye el grafo con nodo LLM, nodo de herramientas y arista condicional (Lección 2)."""
    flujo = StateGraph(MessagesState)
    flujo.add_node("call_llm", llamar_llm)
    flujo.add_node("run_tool", ejecutar_herramienta)
    flujo.add_edge(START, "call_llm")
    flujo.add_conditional_edges("call_llm", debe_continuar, {"run_tool": "run_tool", END: END})
    flujo.add_edge("run_tool", END)  # aquí terminamos tras ejecutar la herramienta (como en el vídeo)
    return flujo.compile()


# Grafo de nivel de módulo: es el que expondría ``langgraph dev`` (Lección 4).
# Se compila SIN checkpointer: la plataforma lo suministra (Módulo 6).
app = construir_agente_manual()


def demo_workflow() -> None:
    """Lección 2: un workflow de un solo nodo (la ruta es fija y se puede dibujar de antemano)."""
    print("\n===== Lección 2 · Workflow con StateGraph =====")
    resultado = construir_workflow().invoke({"request": PETICION_JEFE})
    print("Estado final:", resultado)


def demo_bucle() -> None:
    """Lección 2: agente construido nodo a nodo, con arista condicional y ``MessagesState``."""
    print("\n===== Lección 2 · Agente a mano (call_llm / run_tool) =====")
    resultado = app.invoke({"messages": [{"role": "user", "content": PETICION_INTERRUPT}]})
    for mensaje in resultado["messages"]:
        mensaje.pretty_print()
    print("\nGrafo en formato Mermaid (pégalo en mermaid.live si quieres verlo):")
    print(app.get_graph().draw_mermaid())


PROMPT_AGENTE = "Responde a la petición del usuario usando las herramientas disponibles. Escribe en español de España."


def demo_agente() -> None:
    """Lección 2: el agente prediseñado repite el bucle modelo -> herramienta -> modelo hasta terminar.

    En el vídeo se usa ``langgraph.prebuilt.create_react_agent`` (hoy obsoleto); ``create_agent``
    de ``langchain.agents`` es su sustituto y recibe el prompt en ``system_prompt``.
    """
    print("\n===== Lección 2 · Agente prediseñado =====")
    agente = create_agent(model=obtener_modelo(), tools=[write_email], system_prompt=PROMPT_AGENTE)
    resultado = agente.invoke({"messages": [{"role": "user", "content": PETICION_INTERRUPT}]})
    for mensaje in resultado["messages"]:
        mensaje.pretty_print()  # tras la herramienta, el modelo ve el resultado y cierra con un texto


# =============================================================================
# 4. LECCIÓN 3 · PERSISTENCIA E INTERRUPCIONES
# =============================================================================
def demo_persistencia() -> None:
    """Lección 3: con un checkpointer y un ``thread_id`` el agente recuerda la conversación."""
    print("\n===== Lección 3 · Persistencia (checkpointer + thread_id) =====")
    agente = create_agent(
        model=obtener_modelo(), tools=[write_email], system_prompt=PROMPT_AGENTE, checkpointer=InMemorySaver()
    )
    config = {"configurable": {"thread_id": "1"}}  # agrupa los checkpoints de una conversación

    agente.invoke({"messages": [{"role": "user", "content": "¿Qué buenas prácticas hay para escribir correos?"}]}, config)
    estado = agente.get_state(config)  # última instantánea del hilo
    print("Mensajes tras el primer turno:", len(estado.values["messages"]))

    agente.invoke({"messages": [{"role": "user", "content": "Vale, redáctalo para mi jefe (jefe@empresa.com) y envíalo."}]}, config)
    estado = agente.get_state(config)
    print("Mensajes tras el segundo turno:", len(estado.values["messages"]), "(el primero sigue en el hilo)")


class EstadoInterrupcion(TypedDict):
    """Estado del grafo de ejemplo con intervención humana."""

    input: str
    user_feedback: str


def paso_1(state: EstadoInterrupcion) -> None:
    """Primer paso: solo deja constancia en pantalla."""
    print("---Paso 1---")


def feedback_humano(state: EstadoInterrupcion) -> Dict[str, str]:
    """Pausa el grafo con ``interrupt`` y devuelve lo que el humano envíe al reanudar.

    El valor que pasas a ``interrupt`` es la carga útil que verá el usuario (en el Módulo 4,
    Agent Inbox). Lo que se pase a ``Command(resume=...)`` es lo que devuelve ``interrupt``.
    """
    print("---Feedback humano---")
    feedback = interrupt("Por favor, escribe tu feedback:")
    return {"user_feedback": feedback}


def paso_3(state: EstadoInterrupcion) -> None:
    """Tercer paso: se ejecuta cuando el humano ya ha respondido."""
    print("---Paso 3---")


def construir_grafo_interrupcion():
    """Compila el grafo paso_1 -> feedback_humano -> paso_3 con un checkpointer (obligatorio para interrumpir)."""
    constructor = StateGraph(EstadoInterrupcion)
    constructor.add_node("step_1", paso_1)
    constructor.add_node("human_feedback", feedback_humano)
    constructor.add_node("step_3", paso_3)
    constructor.add_edge(START, "step_1")
    constructor.add_edge("step_1", "human_feedback")
    constructor.add_edge("human_feedback", "step_3")
    constructor.add_edge("step_3", END)
    return constructor.compile(checkpointer=InMemorySaver())


def demo_interrupcion() -> None:
    """Lección 3: ejecutar hasta la interrupción y reanudar con ``Command(resume=...)``."""
    print("\n===== Lección 3 · Interrupción y reanudación =====")
    grafo = construir_grafo_interrupcion()
    hilo = {"configurable": {"thread_id": str(uuid.uuid4())}}

    for evento in grafo.stream({"input": "hola mundo"}, hilo, stream_mode="updates"):
        print(evento, "\n")  # la última emisión trae la clave ``__interrupt__``

    for evento in grafo.stream(Command(resume="¡ve al paso 3!"), hilo, stream_mode="updates"):
        print(evento, "\n")
    print("Estado final:", grafo.get_state(hilo).values)


# =============================================================================
# 5. PUNTO DE ENTRADA
# =============================================================================
DEMOS = {
    "modelo": demo_modelo,
    "herramientas": demo_herramientas,
    "workflow": demo_workflow,
    "bucle": demo_bucle,
    "agente": demo_agente,
    "persistencia": demo_persistencia,
    "interrupcion": demo_interrupcion,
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
python "01-Modulo-1-LangGraph-101/01-Modulo-1-Ejemplo-Final.py"                 # todas las demos
python "01-Modulo-1-LangGraph-101/01-Modulo-1-Ejemplo-Final.py" modelo herramientas
python "01-Modulo-1-LangGraph-101/01-Modulo-1-Ejemplo-Final.py" interrupcion    # no necesita clave
```

🔍 **Qué verás:** (1) el tipo de mensaje y los metadatos del modelo; (2) los argumentos que propone el modelo y el resultado de ejecutar `write_email`; (3) el estado final del workflow con la clave `email`; (4) los tres mensajes del bucle manual y el diagrama Mermaid; (5) el mensaje extra con el que el agente prediseñado cierra; (6) el recuento de mensajes que crece en el mismo hilo; (7) la pausa con `__interrupt__` y la reanudación con tu feedback.

⚠️ Las demos con modelo hacen llamadas reales a OpenAI (coste mínimo). La respuesta del modelo puede variar entre ejecuciones. `interrupcion` no usa el modelo. Para `langgraph dev`, mira la sugerencia de la sección 4.2.

---

## Fuentes

**Del curso**
- Transcripción oficial del vídeo «LangGraph 101» y notebook `notebooks/langgraph_101.ipynb`, recogidos en `_archivo/transcripciones-originales/01-Modulo-1-LangGraph-101.md`.
- Repositorio `langchain-ai/agents-from-scratch`: <https://github.com/langchain-ai/agents-from-scratch> (`src/email_assistant/langgraph_101.py`, `langgraph.json`).
- Página del curso: <https://academy.langchain.com/courses/take/ambient-agents>

**Documentación oficial consultada para los apartados 📘**
- Interrupciones (reinicio del nodo, `try/except`, `thread_id`): <https://docs.langchain.com/oss/python/langgraph/interrupts>
- Migración a LangGraph v1 (`create_react_agent` → `create_agent`, `prompt` → `system_prompt`): <https://docs.langchain.com/oss/python/migrate/langgraph-v1>
- Estructura de la aplicación (`langgraph.json`): <https://docs.langchain.com/oss/python/langgraph/application-structure>
- Servidor local (`langgraph dev`, puerto 2024, Studio): <https://docs.langchain.com/oss/python/langgraph/local-server>

**Siguiente:** [Módulo 2 · Construyendo agentes](../02-Modulo-2-Construyendo-Agentes/02-Modulo-2-Construyendo-Agentes-ESTUDIO.md).

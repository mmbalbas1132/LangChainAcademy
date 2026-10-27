# Módulo 3 · UX y Human-in-the-Loop — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** todos los *system prompts*, mensajes de ejemplo y mensajes de salida de este documento y de su ejemplo final están en **español de España**, y los prompts piden al modelo que responda en ese idioma. Los **nombres** de funciones, nodos y claves del estado (`assistant`, `tools`, `human_feedback`, `step_2`, `messages`…) se mantienen en inglés porque son identificadores técnicos (y los nombres de grafo `agent` y `dynamic_breakpoints` son los que usa el SDK).

> 📁 **Dónde ejecutar:** los fragmentos de las lecciones asumen que los ejecutas desde la **carpeta raíz del curso** con el entorno activado; los notebooks originales se sustituyen por *scripts* de Python. El ejemplo final (`03-Modulo-3-Ejemplo-Final.py`) funciona **lanzado desde cualquier carpeta**. Guía de preparación: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> **Curso:** *Introduction to LangGraph - Python* (LangChain Academy) · **Módulo 3**
> **Qué es este documento:** reorganización *práctica* de `03-Modulo-3-UX-y-Human-in-the-Loop.md` (que se conserva intacto en `_archivo/transcripciones-originales/`, con las transcripciones completas y el código original en inglés).
> **Fuentes:** transcripciones oficiales, notebooks de `langchain-ai/langchain-academy` (`module-3/`) y, donde se indica con 📘, la documentación oficial de LangChain/LangGraph. El vídeo de introducción del módulo no tiene transcripción.
> **Idioma del código:** comentarios, docstrings, *prompts* y mensajes al modelo en español de España (en el curso original están en inglés).
> **Requisito previo:** [Módulo 2](../02-Modulo-2-Estado-y-Memoria/02-Modulo-2-Estado-y-Memoria-ESTUDIO.md) (estado, reductores, `MemorySaver` y chatbot con resumen) y el agente del [Módulo 1](../01-Modulo-1-Introduccion/01-Modulo-1-Introduccion-ESTUDIO.md).

---

## Cómo usar esta guía

Cada lección sigue el mismo ritmo: `🎓 teoría → 💻 código inmediato → 🔍 lectura del resultado → 📌 tabla de conceptos`.

| Icono | Significado |
|---|---|
| 🎓 | Teoría basada en la transcripción del vídeo |
| 💻 | Código listo para copiar, comentado y con docstrings |
| 🔍 | Qué ha pasado / cómo leer el resultado |
| ⚠️ | Trampa frecuente o precaución |
| 📘 | **Ampliación oficial**: dato verificado en la documentación oficial (o comprobado ejecutándolo) que **no** aparece en el vídeo |
| 🖱️ | Paso en la interfaz de LangSmith Studio |
| 📌 | Tabla de conceptos de la lección |

> ⚠️ **De notebook a script.** Se han quitado `%pip install`, `getpass`/`_set_env` (las claves vienen del `.env` con `load_dotenv()`), `display(Image(...draw_mermaid_png()))` (se sustituye por `print(graph.get_graph().draw_mermaid())`), la comprobación de Colab y los `input()` interactivos (donde el curso pide una respuesta al usuario, el fragmento fija un valor y te indica la línea que lo sustituiría). Lo que el notebook ejecuta con `await` (el SDK) se envuelve en una función `async` y se lanza con `asyncio.run(...)`. Los fragmentos de una misma lección **se acumulan**: cada bloque dice de cuál depende.

### Índice

| # | Lección | Qué aprenderás |
|---|---|---|
| 1 | [Streaming](#lección-1--streaming) | `updates` vs `values`, tokens con `astream_events`, streaming con el SDK |
| 2 | [Breakpoints](#lección-2--breakpoints) | `interrupt_before`, `get_state().next`, reanudar con `None`, aprobación |
| 3 | [Editar el estado y feedback humano](#lección-3--editar-el-estado-y-feedback-humano) | `update_state`, reescribir por `id`, nodo `human_feedback` y `as_node` |
| 4 | [Dynamic Breakpoints](#lección-4--dynamic-breakpoints) | `NodeInterrupt`, `state.tasks`, desbloquear cambiando el estado |
| 5 | [Time Travel](#lección-5--time-travel) | `get_state_history`, *replay*, *fork* |
| – | [Resumen](#resumen-del-módulo-3) | Chuleta, trampas y checklist |
| – | [Ejemplo final integrador](#ejemplo-final-integrador-del-módulo-3) | Un programa con todo lo visto |

---

## 0 · Preparación específica del Módulo 3

| Necesidad | Para qué |
|---|---|
| Todo lo de los Módulos 1 y 2 (entorno, `.env`, `OPENAI_API_KEY`) | Base |
| `langgraph-sdk` y `langgraph-cli[inmem]` (en `requirements.txt`) | Los apartados «con la API de LangGraph» (necesitan `langgraph dev`) |
| (Opcional) `LANGSMITH_API_KEY` | Studio y trazas |
| Un **`langgraph.json`** con los grafos `agent` y `dynamic_breakpoints` | Solo para el SDK y Studio; ver [«Archivos de Studio»](#archivos-de-studio-del-módulo-3) |

El ejemplo final tiene dos demos que **no necesitan modelo ni clave** (`streaming` y `dinamico`); el resto usan el modelo del curso (`MODELO = "openai:gpt-4o"`).

---

## Mapa mental del módulo

```
 STREAMING (L.1) ──── values: estado completo │ updates: solo lo que cambia │ tokens: astream_events
        │
        ▼
 HUMAN-IN-THE-LOOP: tres motivos ──► aprobar · depurar · editar el estado
        │
        ├─ Breakpoint ESTÁTICO (L.2) ... compile(interrupt_before=[nodo]) ─► get_state().next ─► stream(None, hilo)
        │
        ├─ EDITAR (L.3) ................. update_state(hilo, {...})  ·  mismo id ⇒ sobrescribe
        │                                 nodo vacío human_feedback + update_state(..., as_node=...)
        │
        ├─ Breakpoint DINÁMICO (L.4) .... el nodo se interrumpe solo (NodeInterrupt) según los datos
        │
        └─ TIME TRAVEL (L.5) ............ get_state_history ─► replay (checkpoint_id) · fork (update_state + checkpoint)

 Todo ello exige un CHECKPOINTER (MemorySaver) y un thread_id; en Studio/API los pone la plataforma.
```

---

## Lección 1 · Streaming

**Objetivo:** emitir el estado (y los tokens) del grafo mientras se ejecuta, en local y con la API.

### 1.1 Chatbot de partida (el del Módulo 2)

🎓 **Teoría.** El módulo 3 se apoya en el *streaming* y en la memoria del módulo anterior. LangGraph tiene soporte de primera clase para el *streaming*; se muestra con el **chatbot con resumen** del Módulo 2. Hay dos métodos generales, **`.stream`** (síncrono) y **`.astream`** (asíncrono), y varias formas de emitir el estado.

💻 **Código** — `module-3/streaming-interruption.ipynb`

```python
"""Lección 1.1 · Chatbot con resumen (el del Módulo 2), sobre el que haremos streaming."""
from typing import Literal

from langchain_core.messages import HumanMessage, RemoveMessage, SystemMessage
from langchain_core.runnables import RunnableConfig
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph

# Modelo del curso
model = ChatOpenAI(model="gpt-4o", temperature=0)


class State(MessagesState):
    """Estado: los mensajes de siempre más un resumen de la conversación."""

    summary: str


def call_model(state: State, config: RunnableConfig) -> dict:
    """Llama al modelo, anteponiendo el resumen (si existe) como mensaje de sistema."""
    summary = state.get("summary", "")
    if summary:
        system_message = f"Resumen de la conversación anterior: {summary}"
        messages = [SystemMessage(content=system_message)] + state["messages"]
    else:
        messages = state["messages"]
    response = model.invoke(messages, config)
    return {"messages": response}


def summarize_conversation(state: State) -> dict:
    """Resume la conversación y borra todos los mensajes salvo los dos más recientes."""
    summary = state.get("summary", "")
    if summary:
        summary_message = (
            f"Este es el resumen de la conversación hasta ahora: {summary}\n\n"
            "Amplía el resumen teniendo en cuenta los mensajes nuevos anteriores:"
        )
    else:
        summary_message = "Crea un resumen de la conversación anterior:"

    messages = state["messages"] + [HumanMessage(content=summary_message)]
    response = model.invoke(messages)
    delete_messages = [RemoveMessage(id=m.id) for m in state["messages"][:-2]]
    return {"summary": response.content, "messages": delete_messages}


def should_continue(state: State) -> Literal["summarize_conversation", "__end__"]:
    """Devuelve el siguiente nodo: resumir si hay más de seis mensajes; si no, terminar."""
    if len(state["messages"]) > 6:
        return "summarize_conversation"
    return END


workflow = StateGraph(State)
workflow.add_node("conversation", call_model)
workflow.add_node(summarize_conversation)
workflow.add_edge(START, "conversation")
workflow.add_conditional_edges("conversation", should_continue)
workflow.add_edge("summarize_conversation", END)

memory = MemorySaver()
graph = workflow.compile(checkpointer=memory)
print(graph.get_graph().draw_mermaid())
```

🔍 **Qué ha pasado:** es el mismo grafo de la Lección 5 del Módulo 2 (el nodo `conversation` llama al modelo y, si hay más de 6 mensajes, `summarize_conversation` resume y borra). Aquí solo nos interesa **cómo se emite lo que ocurre dentro**.

### 1.2 Streaming del estado: `updates` y `values`

🎓 **Teoría.** Hay dos formas básicas de emitir el estado:

- **`values`**: el **estado completo** del grafo tras ejecutarse cada nodo. Con un esquema de tres nodos que añaden A, B y C se emitiría `A`, `AB`, `ABC`.
- **`updates`**: **solo la actualización** que hace cada nodo: `A`, `B`, `C`.

Con un hilo nuevo, `graph.stream(entrada, config, stream_mode="updates")` devuelve diccionarios `{nombre_del_nodo: actualización}`; en `values`, la entrada del usuario y la respuesta de la IA aparecen juntas en el estado completo.

💻 **Código** — depende de 1.1

```python
"""Lección 1.2 · stream_mode «updates» frente a «values»."""
# Hilo nuevo; las actualizaciones: un diccionario {nodo: cambios}
config = {"configurable": {"thread_id": "1"}}
for chunk in graph.stream({"messages": [HumanMessage(content="¡Hola! Soy Manuel")]}, config, stream_mode="updates"):
    print(chunk)

# Mismo modo, seleccionando el nodo y la clave que nos interesan
for chunk in graph.stream({"messages": [HumanMessage(content="¡Hola! Soy Manuel")]}, config, stream_mode="updates"):
    chunk["conversation"]["messages"].pretty_print()

# Hilo nuevo; el estado completo tras cada paso
config = {"configurable": {"thread_id": "2"}}
input_message = HumanMessage(content="¡Hola! Soy Manuel")
for event in graph.stream({"messages": [input_message]}, config, stream_mode="values"):
    for m in event["messages"]:
        m.pretty_print()
    print("---" * 25)
```

🔍 **Cómo leerlo:** con `updates`, al ejecutarse `conversation` solo ves el **mensaje de IA** (lo único que ese nodo añadió). Con `values` ves el estado completo: el mensaje humano **y** el de IA. En `values`, además, el primer evento es el estado de entrada antes de ejecutar nada.

📘 **Ampliación oficial (documentación de streaming de LangGraph).** Los modos disponibles son:

| `stream_mode` | Qué emite (según la documentación) |
|---|---|
| `values` | Estado completo tras cada paso |
| `updates` | Actualizaciones de estado tras cada paso; varias actualizaciones del mismo paso se emiten por separado |
| `messages` | Tuplas `(token del LLM, metadatos)` de las llamadas al modelo |
| `custom` | Datos propios emitidos desde los nodos con `get_stream_writer` |
| `checkpoints` / `tasks` | Eventos de checkpoint y de inicio/fin de tarea (requieren *checkpointer*) |
| `debug` | Toda la información disponible (checkpoints y tareas con metadatos extra) |

El curso solo usa `values`, `updates` y (con la API) `messages`.

### 1.3 Streaming de tokens con `astream_events`

🎓 **Teoría.** Muchos grafos contienen LLM, y los LLM producen *tokens*; es habitual querer verlos según se generan. Se hace con **`.astream_events`** (asíncrono). Cada evento es un diccionario con estas claves: **`event`** (el tipo), **`name`**, **`data`** y **`metadata`**; en `metadata` está **`langgraph_node`**, el nodo que lo emitió. Al imprimir todos los eventos se ve que el nodo `conversation` emite muchos eventos de tipo **`on_chat_model_stream`**: son los *tokens* del modelo. Se aíslan filtrando por tipo **y** por nodo (útil cuando varios nodos llaman a un modelo). En `data["chunk"]` hay un mensaje de IA parcial; su `content` es el trozo de texto.

💻 **Código** — depende de 1.1. Se ejecuta con `asyncio.run`, porque `astream_events` es asíncrono.

```python
"""Lección 1.3 · Tokens con astream_events (v2), filtrando por el nodo 'conversation'."""
import asyncio


async def ver_eventos(hilo: str, texto: str) -> None:
    """Imprime el nodo, el tipo y el nombre de cada evento."""
    config = {"configurable": {"thread_id": hilo}}
    async for event in graph.astream_events({"messages": [HumanMessage(content=texto)]}, config, version="v2"):
        print(f"Nodo: {event['metadata'].get('langgraph_node', '')}. Tipo: {event['event']}. Nombre: {event['name']}")


async def ver_tokens(hilo: str, texto: str, node_to_stream: str = "conversation") -> None:
    """Imprime solo los tokens del modelo del nodo indicado, separados por «|»."""
    config = {"configurable": {"thread_id": hilo}}
    async for event in graph.astream_events({"messages": [HumanMessage(content=texto)]}, config, version="v2"):
        # Tokens del modelo de chat de un nodo concreto
        if event["event"] == "on_chat_model_stream" and event["metadata"].get("langgraph_node", "") == node_to_stream:
            data = event["data"]
            print(data["chunk"].content, end="|")
    print()


asyncio.run(ver_eventos("3", "Cuéntame algo sobre los 49ers de la NFL"))
asyncio.run(ver_tokens("5", "Cuéntame algo sobre los 49ers de la NFL"))
```

🔍 **Qué verás:** primero, una lista larga de eventos (inicio y fin de cadenas, del modelo, etc.); después, solo el texto de la respuesta troceado en *tokens* (`Los| 49|ers|…`). El curso también muestra la variante que imprime `event["data"]` completo antes de quedarse con `chunk.content`.

⚠️ Con un modelo que hace **llamadas a herramientas**, los trozos de la llamada llegan con `content` vacío (los argumentos van en `tool_call_chunks`): por eso el ejemplo final ignora los trozos sin texto.

📘 **Ampliación (comprobado ejecutándolo).** En `langgraph` el método `.stream(..., stream_mode="messages")` de Python devuelve tuplas `(fragmento_de_mensaje, metadatos)`, y `metadatos["langgraph_node"]` también identifica el nodo; es la alternativa a `astream_events` sin `async`. La documentación oficial de streaming describe ese modo.

### 1.4 Streaming con la API de LangGraph (SDK)

🎓 **Teoría.** El chatbot (o el agente) se ejecuta en local en **Studio**, y la **API de LangGraph** es su *backend*; por eso se puede usar con el SDK dando solo la URL del servidor (`http://127.0.0.1:2024`). Con `client.assistants.search()` se listan los grafos servidos; el curso usa el grafo **`agent`** (el agente aritmético). Se crea un hilo con `client.threads.create()` y se hace *streaming* con `client.runs.stream(...)`:

- **`stream_mode="values"`**: cada evento tiene `event` (el tipo) y `data` (el estado). Se puede convertir la lista de mensajes a objetos con `convert_to_messages`.
- **`stream_mode="messages"`** (solo en la API): asume una clave `messages` en el estado y emite los eventos **`metadata`** (de la ejecución), **`messages/partial`** (*tokens* del modelo, incluidas las llamadas a herramienta según se van generando) y **`messages/complete`** (un mensaje completo).

💻 **Código** — necesita un servidor en marcha (ver [«Archivos de Studio»](#archivos-de-studio-del-módulo-3)) con el grafo `agent`

```python
"""Lección 1.4 · Streaming con el SDK de LangGraph (necesita `langgraph dev` en marcha)."""
import asyncio

from langchain_core.messages import HumanMessage, convert_to_messages
from langgraph_sdk import get_client

URL = "http://127.0.0.1:2024"  # servidor local de `langgraph dev` (Studio)


def format_tool_calls(tool_calls: list[dict]) -> str:
    """Convierte una lista de llamadas a herramienta en un texto legible.

    Args:
        tool_calls: lista de diccionarios con las claves ``id``, ``name`` y ``args``.

    Returns:
        El texto formateado, o «Sin llamadas a herramienta» si la lista está vacía.
    """
    if tool_calls:
        formatted_calls = [
            f"ID de la llamada: {call['id']}, función: {call['name']}, argumentos: {call['args']}"
            for call in tool_calls
        ]
        return "\n".join(formatted_calls)
    return "Sin llamadas a herramienta"


async def streaming_sdk() -> None:
    """Muestra los modos «values» y «messages» del SDK."""
    client = get_client(url=URL)
    assistants = await client.assistants.search()  # grafos que sirve el servidor
    print([a["graph_id"] for a in assistants])

    input_message = HumanMessage(content="Multiplica 2 por 3")

    # --- values: estado completo; lo convertimos a mensajes de LangChain ---
    thread = await client.threads.create()
    async for event in client.runs.stream(
        thread["thread_id"], assistant_id="agent", input={"messages": [input_message]}, stream_mode="values"
    ):
        messages = event.data.get("messages", None)
        if messages:
            print(convert_to_messages(messages)[-1])
        print("=" * 25)

    # --- messages: tokens y mensajes completos ---
    thread = await client.threads.create()
    async for event in client.runs.stream(
        thread["thread_id"], assistant_id="agent", input={"messages": [input_message]}, stream_mode="messages"
    ):
        if event.event == "metadata":
            print(f"Metadatos: ID de la ejecución - {event.data['run_id']}")
            print("-" * 50)
        elif event.event == "messages/partial":
            for data_item in event.data:
                if "role" in data_item and data_item["role"] == "user":
                    print(f"Humano: {data_item['content']}")
                else:
                    tool_calls = data_item.get("tool_calls", [])
                    invalid_tool_calls = data_item.get("invalid_tool_calls", [])
                    content = data_item.get("content", "")
                    response_metadata = data_item.get("response_metadata", {})
                    if content:
                        print(f"IA: {content}")
                    if tool_calls:
                        print("Llamadas a herramienta:")
                        print(format_tool_calls(tool_calls))
                    if invalid_tool_calls:
                        print("Llamadas a herramienta no válidas:")
                        print(format_tool_calls(invalid_tool_calls))
                    if response_metadata and response_metadata.get("finish_reason"):
                        print(f"Metadatos de la respuesta: motivo de finalización - {response_metadata['finish_reason']}")
            print("-" * 50)


asyncio.run(streaming_sdk())
```

🔍 **Qué verás:** en `values`, la entrada del usuario, la llamada a herramienta, la respuesta de la herramienta y la respuesta final. En `messages`, el flujo va emitiendo **la llamada a herramienta según se genera** y, después, la respuesta final en lenguaje natural («El resultado de multiplicar 2 por 3 es 6»).

> **Qué se ha probado y qué no:** el ejemplo final (`python 03-Modulo-3-Ejemplo-Final.py sdk`) ejecutó estos mismos modos contra un servidor `langgraph dev` real (con un modelo simulado) y obtuvo eventos `metadata`, `messages/metadata`, `messages/partial` y `messages/complete`. **No** se ha probado con un modelo real ni con Studio en el navegador. Los eventos de `messages` pueden incluir además `messages/metadata`, que el vídeo no menciona.

### 📌 Conceptos de la Lección 1

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **`.stream` / `.astream`** | Métodos de *streaming* síncrono y asíncrono | `graph.stream(...)` |
| **`values`** | Estado completo tras cada paso | `stream_mode="values"` |
| **`updates`** | Solo lo que cambia cada nodo: `{nodo: cambios}` | `stream_mode="updates"` |
| **`astream_events`** | Eventos con `event`, `name`, `data` y `metadata` | `graph.astream_events(..., version="v2")` |
| **`on_chat_model_stream`** | Evento con un fragmento (*token*) del modelo | `event["data"]["chunk"].content` |
| **`langgraph_node`** | Nodo que emitió el evento; sirve para filtrar | `event["metadata"]["langgraph_node"]` |
| **SDK de LangGraph** | Cliente de la API del servidor (Studio) | `get_client(url=URL)` |
| **`messages` (solo API)** | `metadata`, `messages/partial`, `messages/complete` | `stream_mode="messages"` |

---

## Lección 2 · Breakpoints

**Objetivo:** detener la ejecución antes de un nodo con `interrupt_before` y reanudarla tras la aprobación humana.

### 2.1 Tres motivos para el human-in-the-loop

🎓 **Teoría.** El *streaming* emite el estado en cada paso y prepara el *human-in-the-loop*. Hay al menos tres casos de uso:

1. **Aprobación**: aprobar ciertos pasos del agente, como el uso de herramientas sensibles (escribir en bases de datos o servicios externos).
2. **Depuración**: rebobinar el grafo para reproducir problemas o evitar futuros (Lección 5).
3. **Edición**: modificar directamente el estado del grafo con feedback humano (Lección 3).

Los **puntos de interrupción** (*breakpoints*) sirven para el primero: al compilar el grafo se indica un nodo y el grafo **se ejecuta hasta ese nodo y se detiene**. Existen **`interrupt_before`** y **`interrupt_after`**; el curso usa `before`.

### 2.2 El agente (el del Módulo 1) con `interrupt_before=["tools"]`

💻 **Código** — `module-3/breakpoints.ipynb`. Estas herramientas y este agente se reutilizan en las lecciones 2, 3 y 5.

```python
"""Lección 2.2 · Agente aritmético que se detiene antes de ejecutar las herramientas."""
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition


def multiply(a: int, b: int) -> int:
    """Multiplica a por b.

    Args:
        a: primer entero
        b: segundo entero
    """
    return a * b


def add(a: int, b: int) -> int:
    """Suma a y b.

    Args:
        a: primer entero
        b: segundo entero
    """
    return a + b


def divide(a: int, b: int) -> float:
    """Divide a entre b.

    Args:
        a: primer entero
        b: segundo entero
    """
    return a / b


tools = [add, multiply, divide]
llm = ChatOpenAI(model="gpt-4o")
llm_with_tools = llm.bind_tools(tools)

# Mensaje de sistema
sys_msg = SystemMessage(content="Eres un asistente útil encargado de realizar operaciones aritméticas con un conjunto de entradas.")


# Nodo
def assistant(state: MessagesState) -> dict:
    """Nodo asistente: el modelo decide si llamar a una herramienta."""
    return {"messages": [llm_with_tools.invoke([sys_msg] + state["messages"])]}


# Grafo
builder = StateGraph(MessagesState)

# Nodos: hacen el trabajo
builder.add_node("assistant", assistant)
builder.add_node("tools", ToolNode(tools))

# Aristas: determinan el flujo de control
builder.add_edge(START, "assistant")
builder.add_conditional_edges(
    "assistant",
    # Si el último mensaje del asistente es una llamada a herramienta → tools_condition va a "tools"
    # Si no lo es → tools_condition va a END
    tools_condition,
)
builder.add_edge("tools", "assistant")

memory = MemorySaver()
graph = builder.compile(interrupt_before=["tools"], checkpointer=memory)
print(graph.get_graph(xray=True).draw_mermaid())
```

🔍 **Qué ha pasado:** es el agente del Módulo 1; lo único nuevo es **`interrupt_before=["tools"]`** en `compile`. El dibujo del grafo marca la interrupción en el nodo `tools`. **El `checkpointer` es imprescindible**: sin él no hay dónde guardar el estado para reanudar.

⚠️ El `builder` se **reutiliza** en la Lección 3: `compile` puede llamarse varias veces sobre el mismo constructor, con distintas interrupciones.

### 2.3 Ejecutar hasta la interrupción y reanudar

🎓 **Teoría.** Un repaso de conceptos: un grafo es un flujo de control de nodos y aristas; en cada **paso** el *checkpointer* escribe un **checkpoint** (estado y metadatos: qué nodo va después, el id del checkpoint…). Un **hilo** es la colección de checkpoints y **`StateSnapshot`** es el tipo de los checkpoints. `graph.get_state(hilo)` devuelve el checkpoint actual; `get_state_history` la lista completa. El truco para continuar: **`graph.stream(None, hilo)` retoma desde el checkpoint actual** del hilo.

💻 **Código** — depende de 2.2

```python
"""Lección 2.3 · Ejecutar hasta la interrupción, comprobar dónde estamos y reanudar."""
# Entrada
initial_input = {"messages": HumanMessage(content="Multiplica 2 por 3")}

# Hilo
thread = {"configurable": {"thread_id": "1"}}

# Ejecuta el grafo hasta la primera interrupción
for event in graph.stream(initial_input, thread, stream_mode="values"):
    event["messages"][-1].pretty_print()

# ¿Dónde estamos detenidos?
state = graph.get_state(thread)
print(state.next)  # → ('tools',)

# Reanuda: None = «continúa desde el estado actual de este hilo»
for event in graph.stream(None, thread, stream_mode="values"):
    event["messages"][-1].pretty_print()
```

🔍 **Cómo leerlo:** llegan el mensaje humano y el mensaje de IA con la **llamada a herramienta**, y el grafo se detiene; `state.next` vale `('tools',)`, la confirmación de que estamos parados antes de ese nodo. Al reanudar, se **vuelve a emitir el estado actual** (un recordatorio) y se ejecutan la herramienta y el asistente final.

### 2.4 Paso de aprobación del usuario

💻 **Código** — depende de 2.2. El curso usa `input()`; aquí se fija la respuesta para que el fragmento sea reproducible.

```python
"""Lección 2.4 · Pedir la aprobación humana antes de ejecutar la herramienta."""
initial_input = {"messages": HumanMessage(content="Multiplica 2 por 3")}
thread = {"configurable": {"thread_id": "2"}}

# Ejecuta el grafo hasta la primera interrupción
for event in graph.stream(initial_input, thread, stream_mode="values"):
    event["messages"][-1].pretty_print()

# Feedback del usuario. En un script interactivo, sustituye la línea siguiente por:
#     user_approval = input("¿Quieres ejecutar la herramienta? (sí/no): ")
user_approval = "sí"

# Comprueba la aprobación
if user_approval.lower() in ("sí", "si", "yes"):
    # Si se aprueba, continúa la ejecución del grafo
    for event in graph.stream(None, thread, stream_mode="values"):
        event["messages"][-1].pretty_print()
else:
    print("Operación cancelada por el usuario.")
```

🔍 **Qué ha pasado:** se imprimen el mensaje humano y la llamada a herramienta, se «pregunta» al usuario y, al aprobar, se reanuda con `None` hasta el final. Si el usuario no aprueba, el hilo **queda detenido** en `tools` (puedes retomarlo más tarde con el mismo `thread_id`).

### 2.5 Breakpoints con la API de LangGraph y en Studio

🎓 **Teoría.** Con la API, **`interrupt_before` se puede pasar como argumento** de `client.runs.stream` en vez de definirlo en el código: interrumpe antes del nodo indicado. El `assistant_id` es simplemente `agent`. Para reanudar se pasa `input=None` (con el mismo `interrupt_before` si quieres que siga interrumpiendo). En el notebook de Studio se puede también **añadir el parámetro en `compile`** (en `module-1/studio/agent.py`, justo donde se compila) y reiniciar Studio: se llega al punto de interrupción en el nodo `tools` y se aprueba pulsando «continue».

💻 **Código** — necesita el servidor en marcha (ver [«Archivos de Studio»](#archivos-de-studio-del-módulo-3))

```python
"""Lección 2.5 · interrupt_before pasado por la API de LangGraph."""
import asyncio

from langchain_core.messages import HumanMessage
from langgraph_sdk import get_client


async def breakpoint_sdk() -> None:
    """Se detiene antes de «tools» y reanuda con input=None."""
    client = get_client(url="http://127.0.0.1:2024")
    initial_input = {"messages": HumanMessage(content="Multiplica 2 por 3")}
    thread = await client.threads.create()

    async for chunk in client.runs.stream(
        thread["thread_id"], assistant_id="agent", input=initial_input, stream_mode="values",
        interrupt_before=["tools"],
    ):
        print(f"Recibiendo un nuevo evento de tipo: {chunk.event}...")
        messages = chunk.data.get("messages", [])
        if messages:
            print(messages[-1])
        print("-" * 50)

    # Reanuda: entrada None
    async for chunk in client.runs.stream(
        thread["thread_id"], "agent", input=None, stream_mode="values", interrupt_before=["tools"],
    ):
        print(f"Recibiendo un nuevo evento de tipo: {chunk.event}...")
        messages = chunk.data.get("messages", [])
        if messages:
            print(messages[-1])
        print("-" * 50)


asyncio.run(breakpoint_sdk())
```

🖱️ **Studio:** con el código ya compilado con `interrupt_before=["tools"]`, lanza una ejecución y verás la pausa en `tools`; escribe «Sí, apruebo. Continúa» (o pulsa continuar) y el grafo termina. En Studio también se pueden **añadir interrupciones a mano** sobre cualquier nodo desde la interfaz (se usa en la Lección 3).

📘 **Ampliación oficial (documentación de interrupciones de LangGraph).**

- La documentación presenta las interrupciones estáticas (`interrupt_before` / `interrupt_after`) como una herramienta **para depurar y probar**: «puedes usar interrupciones estáticas como puntos de interrupción para recorrer la ejecución del grafo nodo a nodo». También indica que **no se recomiendan para flujos de human-in-the-loop** y recomienda la función `interrupt()` para ese caso (la verás en la Lección 4 como alternativa a `NodeInterrupt`).
- Para cualquier interrupción hacen falta **un *checkpointer*** y **un `thread_id`** en la configuración.

### 📌 Conceptos de la Lección 2

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Breakpoint** | Pausa del grafo en un nodo concreto | `compile(interrupt_before=[...])` |
| **`interrupt_before` / `interrupt_after`** | Pausar antes / después de ejecutar el nodo | `compile(...)` o argumento de la API |
| **Checkpoint** | Estado + metadatos en cada paso | — |
| **Hilo (*thread*)** | Colección de checkpoints | `{"configurable": {"thread_id": "1"}}` |
| **`StateSnapshot`** | Tipo de los checkpoints | `graph.get_state(hilo)` |
| **Dónde estamos** | Siguiente nodo pendiente | `graph.get_state(hilo).next` |
| **Reanudar** | `None` retoma desde el checkpoint actual | `graph.stream(None, hilo)` |
| **Aprobación** | Preguntar al usuario entre la pausa y la reanudación | `input(...)` + `stream(None, ...)` |

---

## Lección 3 · Editar el estado y feedback humano

**Objetivo:** modificar el estado de un grafo detenido con `update_state` y recoger feedback humano con un nodo ficticio.

### 3.1 Interrumpir antes del asistente y editar con `update_state`

🎓 **Teoría.** Los *breakpoints* no solo sirven para aprobar: como el grafo está parado, podemos **manipular su estado**. Se compila el mismo agente con **`interrupt_before=["assistant"]`** (cambio mínimo). Con la entrada «multiplica 2 por 3» no ocurre nada visible: entra el mensaje humano y el grafo se detiene antes de que el asistente actúe; `get_state` confirma que solo hay ese mensaje. Después se llama a **`graph.update_state(hilo, {...})`** con un mensaje humano nuevo («No, en realidad multiplica 3 por 3»). Al actualizar se aplica el ***reducer*** de esa clave: `messages` usa `add_messages`, que **añade** el mensaje (no hemos pasado `id`), así que ahora hay **dos** mensajes humanos. Se pasa `None` para continuar: el modelo ve el mensaje actualizado y formula la llamada con 3 y 3.

💻 **Código** — `module-3/edit-state-human-feedback.ipynb`. Depende del `builder` de 2.2.

```python
"""Lección 3.1 · Interrumpir ANTES del asistente y añadir un mensaje con update_state."""
# Mismo constructor; solo cambia la interrupción
graph = builder.compile(interrupt_before=["assistant"], checkpointer=MemorySaver())
print(graph.get_graph(xray=True).draw_mermaid())

# Entrada
initial_input = {"messages": "Multiplica 2 por 3"}

# Hilo
thread = {"configurable": {"thread_id": "3"}}

# Ejecuta el grafo hasta la primera interrupción (aún no ha actuado el asistente)
for event in graph.stream(initial_input, thread, stream_mode="values"):
    event["messages"][-1].pretty_print()

state = graph.get_state(thread)
print(state.next)  # → ('assistant',)

# Actualizamos el estado: sin `id` ⇒ add_messages AÑADE el mensaje
graph.update_state(
    thread,
    {"messages": [HumanMessage(content="No, en realidad multiplica 3 por 3")]},
)

new_state = graph.get_state(thread).values
for m in new_state["messages"]:
    m.pretty_print()

# Continuamos: el modelo ve los dos mensajes humanos y llama a la herramienta con 3 y 3...
for event in graph.stream(None, thread, stream_mode="values"):
    event["messages"][-1].pretty_print()

# ...y como hay interrupción antes del asistente, hace falta continuar otra vez para la respuesta final
for event in graph.stream(None, thread, stream_mode="values"):
    event["messages"][-1].pretty_print()
```

🔍 **Cómo leerlo:** tras `update_state` el estado tiene **dos** mensajes humanos («Multiplica 2 por 3» y «No, en realidad multiplica 3 por 3»). Al continuar, la herramienta devuelve **9**. Hace falta una **segunda** reanudación porque el grafo vuelve a pararse antes del asistente (`interrupt_before=["assistant"]`) tras ejecutar `tools`.

⚠️ **Acuérdate del reductor.** Cuando llames a `update_state`, piensa **qué clave actualizas y qué reductor tiene**. Para `messages` (`add_messages`) el comportamiento es: añade, salvo que el `id` coincida con uno existente (entonces sobrescribe).

### 3.2 Sobrescribir un mensaje reutilizando su `id`

💻 **Código** — depende de 3.1 (usa `graph` y `HumanMessage`)

```python
"""Lección 3.2 · Mismo id ⇒ el reductor add_messages SOBRESCRIBE en lugar de añadir."""
thread = {"configurable": {"thread_id": "4"}}
for event in graph.stream({"messages": "Multiplica 2 por 3"}, thread, stream_mode="values"):
    event["messages"][-1].pretty_print()

# Cogemos el mensaje existente y reutilizamos su id con otro contenido
original = graph.get_state(thread).values["messages"][-1]
graph.update_state(thread, {"messages": [HumanMessage(content="Multiplica 3 por 3", id=original.id)]})

mensajes = graph.get_state(thread).values["messages"]
print(len(mensajes))        # → 1 (el mensaje se ha reescrito, no se ha añadido otro)
mensajes[0].pretty_print()  # → «Multiplica 3 por 3»
```

🔍 **Qué ha pasado:** el estado sigue teniendo **un** solo mensaje, con el contenido nuevo. Es lo que se hace con la API (3.3) y al **bifurcar** un checkpoint (Lección 5).

### 3.3 Editar el estado con la API (y en Studio)

🎓 **Teoría.** Con el SDK: se crea el hilo, se lanza con **`interrupt_before=["assistant"]`**, se obtiene el estado actual con `client.threads.get_state(...)`, se coge el **último mensaje**, se **cambia solo su `content` (manteniendo su `id`)** y se envía con `client.threads.update_state(...)`. Como el `id` es el mismo, **se sobrescribe**. Después se reanuda pasando `input=None` (dos veces, por la misma razón que antes).

🖱️ **Studio:** lanza «multiply 2 and 3»; añade a mano una **interrupción antes de `assistant`** (además de la de `tools` del código) y ejecuta: el grafo se detiene. Pulsa **editar**, cambia el mensaje a «multiply 3 and 3» y **bifurca** (*fork*) el hilo; continúa hasta `tools` (devuelve 9, correcto) y deja que el asistente se ejecute para obtener «El resultado de multiplicar 3 por 3 es 9».

💻 **Código** — necesita el servidor en marcha

```python
"""Lección 3.3 · Editar el estado con la API de LangGraph."""
import asyncio

from langgraph_sdk import get_client


async def editar_sdk() -> None:
    """Edita el último mensaje conservando su id y reanuda dos veces."""
    client = get_client(url="http://127.0.0.1:2024")
    initial_input = {"messages": "Multiplica 2 por 3"}
    thread = await client.threads.create()

    async for chunk in client.runs.stream(
        thread["thread_id"], "agent", input=initial_input, stream_mode="values", interrupt_before=["assistant"],
    ):
        print(f"Recibiendo un nuevo evento de tipo: {chunk.event}...")
        messages = chunk.data.get("messages", [])
        if messages:
            print(messages[-1])
        print("-" * 50)

    current_state = await client.threads.get_state(thread["thread_id"])
    last_message = current_state["values"]["messages"][-1]
    last_message["content"] = "No, en realidad multiplica 3 por 3"  # mismo id ⇒ sobrescribe
    await client.threads.update_state(thread["thread_id"], {"messages": last_message})

    for _ in range(2):  # primera: llamada y herramienta; segunda: respuesta final
        async for chunk in client.runs.stream(
            thread["thread_id"], assistant_id="agent", input=None, stream_mode="values",
            interrupt_before=["assistant"],
        ):
            print(f"Recibiendo un nuevo evento de tipo: {chunk.event}...")
            messages = chunk.data.get("messages", [])
            if messages:
                print(messages[-1])
            print("-" * 50)


asyncio.run(editar_sdk())
```

### 3.4 Pedir feedback humano con un nodo ficticio (`human_feedback`)

🎓 **Teoría.** Para obtener **explícitamente** la entrada del usuario y modificar el estado se añade un **nodo ficticio** (*dummy node*), un nodo **sin operación** (*no-op*) que sirve solo para interrumpir antes de él. El flujo cambia: `START → human_feedback → assistant → (tools → human_feedback) | END`. Se compila con **`interrupt_before=["human_feedback"]`**. Al detenerse, se pide el texto al usuario y se llama a `update_state` con **`as_node="human_feedback"`**: la actualización se aplica **«como si» la hubiera hecho ese nodo**. Al reanudar, el grafo sigue por la arista que sale de `human_feedback` (hacia `assistant`). Tras la herramienta se vuelve a `human_feedback` y se pide de nuevo feedback; si no hay nada que añadir, se continúa sin actualizar nada.

💻 **Código** — depende de 2.2 (herramientas, `llm_with_tools`, `sys_msg`)

```python
"""Lección 3.4 · Nodo human_feedback: inyectar feedback humano en un punto concreto."""
# Mensaje de sistema
sys_msg = SystemMessage(content="Eres un asistente útil encargado de realizar operaciones aritméticas con un conjunto de entradas.")


# Nodo vacío (no-op) en el que se interrumpirá
def human_feedback(state: MessagesState) -> None:
    """No hace nada: solo existe para poder interrumpir antes de él."""


# Nodo asistente
def assistant(state: MessagesState) -> dict:
    """Nodo asistente: el modelo decide si llamar a una herramienta."""
    return {"messages": [llm_with_tools.invoke([sys_msg] + state["messages"])]}


# Grafo
builder = StateGraph(MessagesState)

# Nodos: hacen el trabajo
builder.add_node("assistant", assistant)
builder.add_node("tools", ToolNode(tools))
builder.add_node("human_feedback", human_feedback)

# Aristas: determinan el flujo de control
builder.add_edge(START, "human_feedback")
builder.add_edge("human_feedback", "assistant")
builder.add_conditional_edges("assistant", tools_condition)
builder.add_edge("tools", "human_feedback")

memory = MemorySaver()
graph = builder.compile(interrupt_before=["human_feedback"], checkpointer=memory)
print(graph.get_graph().draw_mermaid())

# Entrada y hilo
initial_input = {"messages": "Multiplica 2 por 3"}
thread = {"configurable": {"thread_id": "5"}}

# Ejecuta el grafo hasta la primera interrupción
for event in graph.stream(initial_input, thread, stream_mode="values"):
    event["messages"][-1].pretty_print()

# Feedback del usuario. En un script interactivo, sustituye la línea siguiente por:
#     user_input = input("Dime cómo quieres actualizar el estado: ")
user_input = "No, multiplica 3 por 3"

# Actualizamos el estado COMO SI fuéramos el nodo human_feedback
graph.update_state(thread, {"messages": user_input}, as_node="human_feedback")

# Continuamos: asistente → herramienta; se detiene de nuevo antes de human_feedback
for event in graph.stream(None, thread, stream_mode="values"):
    event["messages"][-1].pretty_print()

# Sin más feedback que añadir: seguimos sin actualizar el estado
for event in graph.stream(None, thread, stream_mode="values"):
    event["messages"][-1].pretty_print()
```

🔍 **Cómo leerlo:** primero se imprime el mensaje humano inicial («multiply 2 and 3»). Con `as_node="human_feedback"` el nuevo mensaje entra como si lo hubiera escrito ese nodo, por lo que el asistente ve «No, multiplica 3 por 3» y la herramienta devuelve **9**. El grafo vuelve a `human_feedback` y se detiene otra vez; al continuar sin cambios, la IA responde y el grafo termina.

📘 **Ampliación oficial (documentación de *time travel*).** Las actualizaciones de `update_state` se aplican «usando los *writers* del nodo indicado (incluidos los reductores)», y **si no pasas `as_node`, LangGraph lo infiere** a partir del historial de versiones del checkpoint. Por eso conviene indicarlo cuando hay varios candidatos, como aquí.

### 📌 Conceptos de la Lección 3

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Editar el estado** | Modificar el estado de un grafo detenido | `graph.update_state(hilo, {...})` |
| **Reductor al actualizar** | `update_state` aplica el reductor de la clave | `messages` ⇒ `add_messages` |
| **Añadir vs. sobrescribir** | Sin `id` añade; con el mismo `id` sobrescribe | `HumanMessage(content=..., id=...)` |
| **Reanudar tras editar** | `None` + mismo hilo | `graph.stream(None, hilo)` |
| **Nodo ficticio (*no-op*)** | Nodo vacío para interrumpir y recoger feedback | `def human_feedback(state): pass` |
| **`as_node`** | Aplica la actualización «como si» la hiciera ese nodo | `update_state(hilo, {...}, as_node="human_feedback")` |
| **Bifurcar en Studio** | Editar un mensaje y hacer *fork* del hilo | 🖱️ editar → *fork* |

---

## Lección 4 · Dynamic Breakpoints

**Objetivo:** que el propio grafo se interrumpa desde dentro de un nodo, según una condición evaluada en tiempo de ejecución.

### 4.1 `NodeInterrupt`

🎓 **Teoría.** Los *breakpoints* estáticos permiten al desarrollador fijar los nodos donde el grafo se detendrá: útiles para aprobar, depurar y editar el estado. Pero ¿y si queremos que **el grafo se interrumpa a sí mismo**, según alguna condición (por ejemplo, algo del propio estado)? Es un **punto de interrupción dinámico** y se consigue lanzando **`NodeInterrupt`** desde un nodo.

El ejemplo del curso: tres pasos en cadena; el paso 2 lanza `NodeInterrupt` si la entrada tiene **más de 5 caracteres**. Con «hello world» el grafo se detiene en el paso 2, que **nunca llega a imprimirse**. Para convencerse: `get_state` dice que el siguiente nodo es `step_2`; y `state.tasks` (la programación de tareas del grafo) tiene registrada la interrupción **con su mensaje**. Si se intenta **reanudar sin cambiar nada**, no pasa nada: se reejecuta el mismo nodo y se vuelve a interrumpir («estamos atascados»). La salida es **actualizar el estado** con `update_state` (por ejemplo, `input` = «hi») y continuar: ahora sí se ejecutan los pasos 2 y 3.

💻 **Código** — `module-3/dynamic-breakpoints.ipynb`

```python
"""Lección 4.1 · Punto de interrupción dinámico con NodeInterrupt."""
import warnings

from langgraph.checkpoint.memory import MemorySaver
from langgraph.errors import NodeInterrupt
from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict

# ⚠️ NodeInterrupt está marcado como obsoleto desde LangGraph 1.0 (ver 📘 más abajo). Sigue funcionando,
# así que lo usamos como en el curso y ocultamos solo ese aviso para no ensuciar la salida.
warnings.filterwarnings("ignore", message=".*NodeInterrupt is deprecated.*")


class State(TypedDict):
    """Estado: una sola cadena de entrada."""

    input: str


def step_1(state: State) -> State:
    """Paso 1: solo avisa y devuelve el estado."""
    print("---Paso 1---")
    return state


def step_2(state: State) -> State:
    """Paso 2: se interrumpe si la entrada tiene más de 5 caracteres."""
    # Lanzamos opcionalmente un NodeInterrupt si la longitud de la entrada supera los 5 caracteres
    if len(state["input"]) > 5:
        raise NodeInterrupt(f"Se ha recibido una entrada de más de 5 caracteres: {state['input']}")

    print("---Paso 2---")
    return state


def step_3(state: State) -> State:
    """Paso 3: solo avisa y devuelve el estado."""
    print("---Paso 3---")
    return state


builder = StateGraph(State)
builder.add_node("step_1", step_1)
builder.add_node("step_2", step_2)
builder.add_node("step_3", step_3)

builder.add_edge(START, "step_1")
builder.add_edge("step_1", "step_2")
builder.add_edge("step_2", "step_3")
builder.add_edge("step_3", END)

# Memoria y compilación (el checkpointer es imprescindible para poder reanudar)
memory = MemorySaver()
graph = builder.compile(checkpointer=memory)
print(graph.get_graph().draw_mermaid())
```

💻 **Código** — depende de lo anterior

```python
"""Lección 4.2 · Detenerse, inspeccionar, comprobar que seguimos atascados y desbloquear."""
initial_input = {"input": "hello world"}
thread_config = {"configurable": {"thread_id": "1"}}

# Ejecuta el grafo hasta la primera interrupción
for event in graph.stream(initial_input, thread_config, stream_mode="values"):
    print(event)

state = graph.get_state(thread_config)
print(state.next)   # → ('step_2',)
print(state.tasks)  # la interrupción (y su mensaje) queda registrada en las tareas

# Reanudar sin cambiar nada: se reejecuta step_2 y se vuelve a interrumpir
for event in graph.stream(None, thread_config, stream_mode="values"):
    print(event)
state = graph.get_state(thread_config)
print(state.next)   # → ('step_2',)  seguimos atascados

# Cambiamos el dato que provoca la interrupción y continuamos
graph.update_state(thread_config, {"input": "hi"})
for event in graph.stream(None, thread_config, stream_mode="values"):
    print(event)
print(graph.get_state(thread_config).next)  # → ()  el grafo terminó
```

🔍 **Cómo leerlo:** la primera ejecución imprime el paso 1 y se para; `state.tasks` contiene una `PregelTask` para `step_2` con la **interrupción registrada** (su `value` es el mensaje del `NodeInterrupt`). La segunda ejecución repite el atasco. Tras `update_state` con «hi» (longitud 2), se imprimen los pasos 2 y 3 y `next` queda vacío.

⚠️ **Trampas**

- Reanudar con `None` **sin cambiar el estado** no avanza: el nodo se reejecuta y vuelve a lanzar la interrupción. Hay que cambiar el estado (o la condición) antes.
- Sin *checkpointer* no hay forma de reanudar.

📘 **Ampliación (comprobada ejecutándolo con `langgraph 1.2.17`).**

- **`NodeInterrupt` está marcado como obsoleto desde LangGraph 1.0** (se retirará en la V2.0): al lanzarlo aparece el aviso *«NodeInterrupt is deprecated. Please use `langgraph.types.interrupt` instead»*. El código del curso **sigue funcionando**, y por eso se mantiene aquí; para código nuevo, usa `interrupt()` (apartado siguiente).
- En `stream_mode="values"`, el evento final de una ejecución interrumpida incluye una clave **`__interrupt__`** con la interrupción (p. ej. `{'input': 'hello world', '__interrupt__': (Interrupt(value='…', …),)}`); el vídeo no la menciona.

### 4.3 📘 La alternativa moderna: `interrupt()` y `Command(resume=...)`

🎓 **Teoría (documentación oficial de interrupciones de LangGraph).** **`interrupt()`** «pausa la ejecución del grafo y devuelve un valor a quien lo llamó». Para reanudar se invoca el grafo con un **`Command(resume=valor)`**: ese valor es lo que **devuelve** la llamada a `interrupt()` dentro del nodo. Requiere *checkpointer* y `thread_id`. Un detalle importante: al reanudar, **el nodo entero se reejecuta desde el principio**, así que el código anterior al `interrupt()` se vuelve a ejecutar.

💻 **Código** — depende de 4.1 (reutiliza `State`, `step_1`, `step_3`). **Esto no es del curso.**

```python
"""Lección 4.3 (📘) · Lo mismo con interrupt() y Command(resume=...), sin NodeInterrupt."""
from langgraph.types import Command, interrupt


def step_2_moderno(state: State) -> dict:
    """Paso 2: si la entrada es larga, pausa y usa el valor con el que se reanude."""
    if len(state["input"]) > 5:
        corregida = interrupt(f"Entrada de más de 5 caracteres: {state['input']}. Escribe otra:")
        print("---Paso 2 (reanudado)---")
        return {"input": corregida}
    print("---Paso 2---")
    return {}


builder = StateGraph(State)
builder.add_node("step_1", step_1)
builder.add_node("step_2", step_2_moderno)
builder.add_node("step_3", step_3)
builder.add_edge(START, "step_1")
builder.add_edge("step_1", "step_2")
builder.add_edge("step_2", "step_3")
builder.add_edge("step_3", END)
graph_moderno = builder.compile(checkpointer=MemorySaver())

thread_config = {"configurable": {"thread_id": "2"}}
resultado = graph_moderno.invoke({"input": "hello world"}, thread_config)
print(resultado["__interrupt__"])  # la pregunta que se le hace a quien llama

# Reanudamos entregando el valor que devolverá interrupt()
print(graph_moderno.invoke(Command(resume="hi"), thread_config))  # → {'input': 'hi'}
```

🔍 **Diferencia práctica:** con `NodeInterrupt` hay que **cambiar el estado desde fuera** (`update_state`) y reanudar con `None`; con `interrupt()` el valor de reanudación **llega directamente al nodo**, sin editar el estado a mano. Este fragmento se ha ejecutado con éxito en `langgraph 1.2.17`.

### 4.4 Breakpoints dinámicos con la API (y en Studio)

🎓 **Teoría.** El grafo `dynamic_breakpoints` corre en Studio y se usa con el SDK como cualquier otro, con `assistant_id="dynamic_breakpoints"`. Se crea un hilo, se lanza con «hello world» y, al mirar `client.threads.get_state(...)`, se ve que estamos atascados en `step_2` (y el mensaje de `NodeInterrupt` queda registrado). Se actualiza el estado con `client.threads.update_state(hilo, {"input": "hi!"})`, se vuelve a lanzar con `input=None` y el grafo termina (el siguiente nodo queda vacío).

💻 **Código** — necesita el servidor en marcha con el grafo `dynamic_breakpoints`

```python
"""Lección 4.4 · Breakpoint dinámico con la API de LangGraph."""
import asyncio

from langgraph_sdk import get_client


async def dinamico_sdk() -> None:
    """Lanza el grafo, comprueba que se detiene en step_2, edita el estado y continúa."""
    client = get_client(url="http://127.0.0.1:2024")
    assistants = await client.assistants.search()  # debe aparecer «dynamic_breakpoints»
    print([a["graph_id"] for a in assistants])

    thread = await client.threads.create()
    input_dict = {"input": "hello world"}
    async for chunk in client.runs.stream(
        thread["thread_id"], assistant_id="dynamic_breakpoints", input=input_dict, stream_mode="values",
    ):
        print(f"Recibiendo un nuevo evento de tipo: {chunk.event}...")
        print(chunk.data)
        print("\n\n")

    current_state = await client.threads.get_state(thread["thread_id"])
    print(current_state["next"])  # → ['step_2']

    await client.threads.update_state(thread["thread_id"], {"input": "hi!"})

    async for chunk in client.runs.stream(
        thread["thread_id"], assistant_id="dynamic_breakpoints", input=None, stream_mode="values",
    ):
        print(f"Recibiendo un nuevo evento de tipo: {chunk.event}...")
        print(chunk.data)
        print("\n\n")

    current_state = await client.threads.get_state(thread["thread_id"])
    print(current_state["next"])  # → []  el grafo terminó


asyncio.run(dinamico_sdk())
```

### 📌 Conceptos de la Lección 4

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Breakpoint dinámico** | Interrupción lanzada por el propio nodo según los datos | `raise NodeInterrupt("mensaje")` |
| **`state.next`** | Siguiente nodo pendiente (el que se interrumpió) | `graph.get_state(hilo).next` |
| **`state.tasks`** | Tareas pendientes; recogen la interrupción y su mensaje | `graph.get_state(hilo).tasks` |
| **Atasco** | Reanudar sin cambiar el estado reejecuta el nodo y se vuelve a interrumpir | — |
| **Desbloquear** | Cambiar el dato que causa la interrupción y continuar | `update_state(...)` + `stream(None, ...)` |
| 📘 **`interrupt()`** | Sustituto moderno de `NodeInterrupt`; el valor de reanudación llega al nodo | `interrupt(valor)` + `Command(resume=...)` |
| 📘 **`__interrupt__`** | Clave que aparece en el evento final de una ejecución interrumpida | `evento["__interrupt__"]` |

---

## Lección 5 · Time Travel

**Objetivo:** visualizar, reproducir (*replay*) y bifurcar (*fork*) estados anteriores de un grafo. En conjunto se llama **viaje en el tiempo** (*time travel*) y sirve, sobre todo, para depurar.

### 5.1 El historial de estados

🎓 **Teoría.** Se construye de nuevo el agente (tres herramientas, tipo ReAct) **sin** interrupciones. Se ejecuta con la entrada «multiply 2 and 3» en un hilo nuevo. `graph.get_state(hilo)` devuelve un **`StateSnapshot`**: el checkpoint actual, con los valores, los metadatos, el siguiente nodo (`next`, vacío si el grafo terminó) y el `checkpoint_id`. Con **`graph.get_state_history(hilo)`** se obtiene la lista de checkpoints, uno por **paso** (*super-step*): el **primer elemento es el estado actual** y se retrocede en el tiempo hasta el inicio. En este agente hay **cinco**: inicio, entrada humana, llamada a herramienta, resultado de la herramienta y respuesta final.

💻 **Código** — `module-3/time-travel.ipynb`

```python
"""Lección 5.1 · Agente sin interrupciones y su historial de checkpoints."""
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition


def multiply(a: int, b: int) -> int:
    """Multiplica a por b.

    Args:
        a: primer entero
        b: segundo entero
    """
    return a * b


def add(a: int, b: int) -> int:
    """Suma a y b.

    Args:
        a: primer entero
        b: segundo entero
    """
    return a + b


def divide(a: int, b: int) -> float:
    """Divide a entre b.

    Args:
        a: primer entero
        b: segundo entero
    """
    return a / b


tools = [add, multiply, divide]
llm = ChatOpenAI(model="gpt-4o")
llm_with_tools = llm.bind_tools(tools)

# Mensaje de sistema
sys_msg = SystemMessage(content="Eres un asistente útil encargado de realizar operaciones aritméticas con un conjunto de entradas.")


# Nodo
def assistant(state: MessagesState) -> dict:
    """Nodo asistente: el modelo decide si llamar a una herramienta."""
    return {"messages": [llm_with_tools.invoke([sys_msg] + state["messages"])]}


# Grafo
builder = StateGraph(MessagesState)
builder.add_node("assistant", assistant)
builder.add_node("tools", ToolNode(tools))
builder.add_edge(START, "assistant")
builder.add_conditional_edges("assistant", tools_condition)
builder.add_edge("tools", "assistant")

memory = MemorySaver()
graph = builder.compile(checkpointer=MemorySaver())

# Entrada y hilo
initial_input = {"messages": HumanMessage(content="Multiplica 2 por 3")}
thread = {"configurable": {"thread_id": "1"}}

# Ejecuta el grafo (sin interrupciones: llega hasta el final)
for event in graph.stream(initial_input, thread, stream_mode="values"):
    event["messages"][-1].pretty_print()

# Estado actual: un StateSnapshot (checkpoint)
print(graph.get_state(thread))

# Historial: lista de checkpoints, del más reciente al más antiguo
all_states = [s for s in graph.get_state_history(thread)]
print(len(all_states))  # → 5
for i, s in enumerate(all_states):
    print(i, "mensajes:", len(s.values.get("messages", [])), "next:", s.next)
```

🔍 **Cómo leerlo:** `[0]` es el estado final (`next=()`), y al final de la lista están la entrada humana (`next=('assistant',)`) y el estado de partida, anterior a la entrada (`next=('__start__',)`). Cada elemento de la lista es un checkpoint.

📘 **Ampliación (documentación de *time travel*).** La documentación oficial indica que el historial está en **orden cronológico inverso** (lo más reciente primero), como se comprueba aquí.

🎓 **Idea visual del vídeo.** Un grafo es el flujo de control (nodos y aristas); los **pasos** (*super-steps*) son cada nodo secuencial (los nodos paralelos comparten paso; se verán más adelante); los **checkpoints** envuelven el estado y los metadatos de cada paso; el **hilo** es la colección de checkpoints.

### 5.2 Replay

🎓 **Teoría.** Se puede **reproducir** el agente desde cualquiera de sus pasos anteriores. Al hacer `graph.stream(None, hilo)` con un `thread_id` solo, se retoma desde el **estado actual** del hilo (en un grafo terminado no pasa nada). Si además se pasa un **`checkpoint_id`** —que viene dentro de `StateSnapshot.config`— el grafo arranca **desde ese checkpoint concreto**. Para reproducir basta con pasar **`replay.config`**, que contiene el `thread_id` y el `checkpoint_id`.

💻 **Código** — depende de 5.1

```python
"""Lección 5.2 · Replay: arrancar desde un checkpoint pasado."""
to_replay = all_states[-2]  # el checkpoint de la entrada humana
print(to_replay.values)     # estado en ese punto
print(to_replay.next)       # → ('assistant',)
print(to_replay.config)     # contiene thread_id y checkpoint_id

# Pasamos la config del checkpoint (y None como entrada)
for event in graph.stream(None, to_replay.config, stream_mode="values"):
    event["messages"][-1].pretty_print()
```

🔍 **Qué verás:** el estado de partida («Multiplica 2 por 3»), la llamada a herramienta, el resultado de la herramienta y la respuesta final: el mismo recorrido de antes, a partir de ese checkpoint.

⚠️ **Discrepancia con el vídeo (comprobada).** El vídeo afirma que, al pasar un checkpoint ya ejecutado, el grafo **«reproduce, no reejecuta»** («es muy rápido porque no reejecutamos nada»). **En las versiones actuales no es así:** los nodos **posteriores** al checkpoint **se reejecutan**, incluidas las llamadas al modelo. Lo comprueba el siguiente fragmento. La documentación oficial lo explica: *«El replay reejecuta los nodos: no se limita a leer de una caché. Las llamadas a LLM, a APIs y las interrupciones se disparan de nuevo y pueden dar resultados distintos»* (traducción nuestra); y reproducir desde el **último** checkpoint (sin `next`) «no hace nada».

💻 **Código** — depende de 5.1. **Comprueba tú mismo cuántas veces se llama al modelo** (esto no es del curso).

```python
"""Lección 5.2b (📘) · ¿Reproduce o reejecuta? Contamos las llamadas al nodo asistente."""
llamadas_al_modelo = {"n": 0}


def assistant_contador(state: MessagesState) -> dict:
    """Igual que ``assistant``, pero anota cuántas veces se ejecuta."""
    llamadas_al_modelo["n"] += 1
    return assistant(state)


builder_c = StateGraph(MessagesState)
builder_c.add_node("assistant", assistant_contador)
builder_c.add_node("tools", ToolNode(tools))
builder_c.add_edge(START, "assistant")
builder_c.add_conditional_edges("assistant", tools_condition)
builder_c.add_edge("tools", "assistant")
graph_c = builder_c.compile(checkpointer=MemorySaver())

hilo_c = {"configurable": {"thread_id": "contador"}}
graph_c.invoke({"messages": HumanMessage(content="Multiplica 2 por 3")}, hilo_c)
print("Llamadas tras la ejecución inicial:", llamadas_al_modelo["n"])  # → 2 (llamada y respuesta final)

historial_c = list(graph_c.get_state_history(hilo_c))
antes = llamadas_al_modelo["n"]
graph_c.invoke(None, historial_c[-2].config)  # replay desde la entrada humana
print("Llamadas nuevas durante el replay:", llamadas_al_modelo["n"] - antes)  # → 2: se reejecuta

antes = llamadas_al_modelo["n"]
graph_c.invoke(None, historial_c[0].config)  # replay desde el ÚLTIMO checkpoint
print("Llamadas nuevas desde el último checkpoint:", llamadas_al_modelo["n"] - antes)  # → 0: no hace nada
```

### 5.3 Fork

🎓 **Teoría.** Ya conoces `graph.update_state(hilo, estado)`: crea un **checkpoint nuevo** sobre el estado actual (puedes verlo como bifurcar el estado actual y añadirlo al historial). Pero también puedes **rebobinar y bifurcar un checkpoint anterior**: se pasa su `checkpoint_id` (la `config` del `StateSnapshot`) a `update_state`. El resultado es un **checkpoint bifurcado**. Si ahora haces `graph.stream(None, config_bifurcada)`, como ese checkpoint **nunca se ha ejecutado**, LangGraph **reejecuta** el grafo desde ahí (vuelve a llamar al modelo).

Un detalle importante sobre el *reducer*: al bifurcar el checkpoint de la entrada humana se pasa un mensaje nuevo («multiply 5 and 3») **junto con el `id` del mensaje original**. Sin `id`, `add_messages` **añadiría** el mensaje (quedarían dos mensajes humanos seguidos); con el mismo `id`, lo **sobrescribe**. Cada `update_state` añade nuevos checkpoints bifurcados al hilo: el historial pasa de 5 a más.

💻 **Código** — depende de 5.1

```python
"""Lección 5.3 · Fork: bifurcar un checkpoint antiguo y reejecutar."""
to_fork = all_states[-2]
print(to_fork.values["messages"])  # el mensaje humano original (con su id)
print(to_fork.config)

# Mismo id ⇒ el reductor add_messages sobrescribe el mensaje en lugar de añadir otro
fork_config = graph.update_state(
    to_fork.config,
    {"messages": [HumanMessage(content="Multiplica 5 por 3", id=to_fork.values["messages"][0].id)]},
)
print(fork_config)  # nueva config: otro checkpoint_id

# El historial tiene ahora más checkpoints; el más reciente es el bifurcado
all_states = [state for state in graph.get_state_history(thread)]
print(len(all_states))
print(all_states[0].values["messages"])  # → «Multiplica 5 por 3»

# Reejecutamos desde la bifurcación (checkpoint nuevo ⇒ se reejecuta el grafo)
for event in graph.stream(None, fork_config, stream_mode="values"):
    event["messages"][-1].pretty_print()

print(graph.get_state(thread).values["messages"][-1].content)  # → resultado con 5 y 3 (15)
```

🔍 **Cómo leerlo:** la llamada a herramienta usa ahora **5 y 3**, la herramienta devuelve **15** y el estado actual del hilo contiene la lista completa de mensajes de la nueva rama.

📘 **Ampliación oficial (documentación de *time travel*).** *«`update_state` **no** deshace un hilo: crea un checkpoint nuevo que se ramifica desde el punto indicado; el historial original sigue intacto»* (traducción nuestra). Por eso el historial **crece** en lugar de volver atrás.

### 5.4 Time travel con la API de LangGraph

🎓 **Teoría.** Mismo agente en Studio (`agent`). **Replay:** se hace una ejecución inicial con `stream_mode="updates"`; con `client.threads.get_history(hilo)` se obtiene la lista de estados; se elige uno (el de la entrada humana, `states[-2]`) y se lanza `client.runs.stream(..., input=None, checkpoint_id=to_replay["checkpoint_id"])`: lo único nuevo es el **`checkpoint_id`**. Con `values` se emite el estado completo en cada paso; con `updates`, solo los cambios de cada nodo. **Fork:** se elige el mismo checkpoint, se toma el `id` de su primer mensaje y se llama a `client.threads.update_state(hilo, nuevo_estado, checkpoint_id=...)`, que devuelve la **nueva config** con otro `checkpoint_id`; al lanzar el *stream* con ese `checkpoint_id` se reejecuta el grafo («3 por 3 es 9»).

💻 **Código** — necesita el servidor en marcha

```python
"""Lección 5.4 · Replay y fork con la API de LangGraph."""
import asyncio

from langchain_core.messages import HumanMessage
from langgraph_sdk import get_client


async def mostrar_updates(flujo) -> None:
    """Imprime los mensajes de los nodos «assistant» y «tools» de un flujo en modo «updates»."""
    async for chunk in flujo:
        if chunk.data:
            assisant_node = chunk.data.get("assistant", {}).get("messages", [])
            tool_node = chunk.data.get("tools", {}).get("messages", [])
            if assisant_node:
                print("-" * 20 + "Nodo asistente" + "-" * 20)
                print(assisant_node[-1])
            elif tool_node:
                print("-" * 20 + "Nodo de herramientas" + "-" * 20)
                print(tool_node[-1])


async def viaje_sdk() -> None:
    """Ejecuta, reproduce y bifurca un hilo del agente servido por la API."""
    client = get_client(url="http://127.0.0.1:2024")
    initial_input = {"messages": HumanMessage(content="Multiplica 2 por 3")}

    # --- Ejecución inicial ---
    thread = await client.threads.create()
    await mostrar_updates(client.runs.stream(
        thread["thread_id"], assistant_id="agent", input=initial_input, stream_mode="updates"))

    # --- Replay desde un checkpoint ---
    states = await client.threads.get_history(thread["thread_id"])
    to_replay = states[-2]
    print(to_replay)
    async for chunk in client.runs.stream(
        thread["thread_id"], assistant_id="agent", input=None, stream_mode="values",
        checkpoint_id=to_replay["checkpoint_id"],
    ):
        print(f"Recibiendo un nuevo evento de tipo: {chunk.event}...")
        print(chunk.data)
        print("\n\n")

    # --- Fork: hilo nuevo, misma entrada ---
    thread = await client.threads.create()
    await mostrar_updates(client.runs.stream(
        thread["thread_id"], assistant_id="agent", input=initial_input, stream_mode="updates"))

    states = await client.threads.get_history(thread["thread_id"])
    to_fork = states[-2]
    print(to_fork["values"], to_fork["next"], to_fork["checkpoint_id"])

    # Mismo id ⇒ sobrescribe el mensaje humano
    forked_input = {"messages": HumanMessage(content="Multiplica 3 por 3", id=to_fork["values"]["messages"][0]["id"])}
    forked_config = await client.threads.update_state(
        thread["thread_id"], forked_input, checkpoint_id=to_fork["checkpoint_id"])
    print(forked_config)

    states = await client.threads.get_history(thread["thread_id"])
    print(states[0])  # el checkpoint bifurcado

    # Reejecutamos desde la bifurcación
    await mostrar_updates(client.runs.stream(
        thread["thread_id"], assistant_id="agent", input=None, stream_mode="updates",
        checkpoint_id=forked_config["checkpoint_id"]))


asyncio.run(viaje_sdk())
```

⚠️ El notebook original pasa un objeto `HumanMessage` dentro de `update_state` del SDK. El ejemplo final usa un **diccionario** (`{"type": "human", "content": ..., "id": ...}`), que es lo que el servidor devuelve y, probado contra un `langgraph dev` real, funciona igual.

🖱️ **Fork en Studio:** abre el agente en un hilo nuevo, lanza «multiply 2 and 3» y añade una interrupción en `assistant`. Pulsa **editar** y cambia la carga útil (por ejemplo, a 4 y 4); **ejecuta la bifurcación** y se ejecutará desde ese estado hacia delante (herramienta ⇒ 16). Repite con 8 y comprueba 32. Con un grafo tan sencillo hay pocos puntos donde bifurcar, pero con grafos de muchos pasos es una forma muy cómoda de **explorar trayectorias alternativas**; el vídeo considera la interfaz casi más fácil que el SDK.

### 📌 Conceptos de la Lección 5

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Time travel** | Visualizar, reproducir y bifurcar estados anteriores | — |
| **Paso (*super-step*)** | Cada nodo secuencial; los paralelos comparten paso | — |
| **Checkpoint / `StateSnapshot`** | Estado + metadatos + `next` + `checkpoint_id` | `graph.get_state(hilo)` |
| **Historial** | Lista de checkpoints, el más reciente primero | `list(graph.get_state_history(hilo))` |
| **Replay** | Arrancar desde un checkpoint ya ejecutado | `graph.stream(None, snapshot.config)` |
| ⚠️ **Replay reejecuta** | Los nodos posteriores se vuelven a ejecutar (también el modelo) | ver 5.2b |
| **Fork** | Checkpoint nuevo derivado de uno antiguo con el estado modificado | `graph.update_state(snapshot.config, {...})` |
| **Replay vs. re-ejecución del fork** | El checkpoint bifurcado es nuevo ⇒ se reejecuta | `graph.stream(None, fork_config)` |
| **Mismo `id` ⇒ sobrescribe** | El reductor `add_messages` reescribe en vez de añadir | `HumanMessage(..., id=...)` |
| **API** | `get_history`, `update_state(..., checkpoint_id=...)`, `stream(..., checkpoint_id=...)` | SDK |

---

## Archivos de Studio del Módulo 3

El curso trae cuatro archivos en `module-3/studio/`. El original que se conserva en `_archivo/` **solo lista sus nombres** (no incluye su código):

| Archivo original | Qué contiene (según los vídeos) |
|---|---|
| `agent.py` | El agente aritmético (grafo `agent`), usado en las lecciones 1, 2, 3 y 5 |
| `dynamic_breakpoints.py` | El grafo de tres pasos de la Lección 4 (grafo `dynamic_breakpoints`) |
| `langgraph.json` | Declara los grafos servidos |
| `requirements.txt` | Dependencias del despliegue |

💻 **Cómo servir el ejemplo final de este módulo** (adaptación nuestra; ver el recuadro de pruebas). El ejemplo deja los grafos como variables de módulo (`graph_agent` y `graph_dynamic`), **sin *checkpointer*** (Studio aporta el suyo). Un `langgraph.json` colocado en esta carpeta (`03-Modulo-3-UX-y-Human-in-the-Loop/`) podría ser:

```json
{
  "graphs": {
    "agent": "./03-Modulo-3-Ejemplo-Final.py:graph_agent",
    "dynamic_breakpoints": "./03-Modulo-3-Ejemplo-Final.py:graph_dynamic"
  },
  "env": "../../.env",
  "dependencies": ["."]
}
```

Luego, desde esa carpeta: `langgraph dev` y, en otra terminal, `python 03-Modulo-3-Ejemplo-Final.py sdk`.

> **Qué se ha probado y qué no:** con un `langgraph.json` equivalente (con `env` apuntando a un `.env` local), `langgraph dev` arrancó en un contenedor Linux con una clave falsa y listó los dos grafos (`agent` y `dynamic_breakpoints`); el SDK ejecutó `dynamic_breakpoints` de principio a fin, y el agente devolvió un evento `error` por la clave falsa (esperado). Además, **los cinco fragmentos de SDK de esta guía** y la demo `sdk` del ejemplo final (`messages`, `interrupt_before`, edición, historial, *replay* y *fork*) se ejecutaron contra otro `langgraph dev` real con un **modelo simulado**. **No** se ha probado la interfaz de Studio en el navegador ni con claves reales. La ruta `"../../.env"` (el `.env` compartido de la raíz) es una **sugerencia nuestra, no del curso**: si Studio no la encuentra, copia el `.env` a esta carpeta, como hace el curso.

⚠️ **Trampas de Studio y del SDK**

- **Ejecuta `langgraph dev` donde esté el `langgraph.json`.**
- Si el puerto 2024 está ocupado, `langgraph dev` **elige otro** y lo avisa en su salida (*«Port 2024 is already in use, using port … instead»*, visto en las pruebas): pasa esa URL al SDK, p. ej. `python 03-Modulo-3-Ejemplo-Final.py sdk http://127.0.0.1:43053`.
- Si el servidor no tiene una clave válida del modelo, los *streams* terminan con un evento `error`; el ejemplo final lo muestra en lugar de colgarse.
- Studio **no funciona en Google Colab**.
- Las interrupciones que añades **a mano** en Studio (o con `interrupt_before=` en la API) son independientes de las que ya traiga el código compilado.

---

## Resumen del Módulo 3

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Ver solo lo que cambia cada nodo | `graph.stream(x, hilo, stream_mode="updates")` |
| Ver el estado completo en cada paso | `graph.stream(x, hilo, stream_mode="values")` |
| *Tokens* del modelo de un nodo | `astream_events(..., version="v2")` + `on_chat_model_stream` + `metadata["langgraph_node"]` |
| Parar antes de un nodo | `compile(checkpointer=..., interrupt_before=["tools"])` |
| Saber dónde estoy parado | `graph.get_state(hilo).next` |
| Continuar | `graph.stream(None, hilo)` |
| Aprobar antes de ejecutar herramientas | Breakpoint en `tools` + `input()` + `stream(None, hilo)` |
| Añadir un mensaje al estado | `graph.update_state(hilo, {"messages": [HumanMessage(...)]})` |
| Reescribir un mensaje | Mismo `id` en el mensaje de `update_state` |
| Recoger feedback humano en un punto | Nodo vacío + `interrupt_before` + `update_state(..., as_node="nodo")` |
| Que el nodo se interrumpa solo | `raise NodeInterrupt("…")` 📘 (hoy obsoleto) / `interrupt(...)` + `Command(resume=...)` |
| Desatascar un `NodeInterrupt` | `update_state(hilo, {...})` y `stream(None, hilo)` |
| Ver el historial | `list(graph.get_state_history(hilo))` (el más reciente primero) |
| Reproducir desde un checkpoint | `graph.stream(None, snapshot.config)` (⚠️ reejecuta los nodos posteriores) |
| Bifurcar | `fork = graph.update_state(snapshot.config, {...})` y `graph.stream(None, fork)` |
| Lo mismo con la API | `client.runs.stream(..., interrupt_before=[...], checkpoint_id=...)`, `client.threads.update_state/get_history` |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| El grafo no se detiene o no se puede reanudar | Falta el *checkpointer* o el `thread_id` (en Studio/API los pone la plataforma) |
| Tras reanudar no pasa nada | Estabas en un breakpoint dinámico sin cambiar el estado: usa `update_state` antes |
| Hay que reanudar «una vez más» | Con `interrupt_before=["assistant"]` el grafo vuelve a pararse tras `tools` |
| Mensajes humanos duplicados tras editar | `update_state` sin `id` **añade**; para reescribir reutiliza el `id` |
| Se «edita» el mensaje equivocado | Actualiza la clave correcta y recuerda su reductor (`add_messages`) |
| `as_node` omitido ⇒ avanza por donde no esperas | Indícalo siempre que haya varios nodos candidatos |
| Esperabas que el *replay* no llamara al modelo | Hoy **reejecuta** los nodos posteriores al checkpoint (el vídeo dice lo contrario) |
| Aviso `NodeInterrupt is deprecated` | Está obsoleto desde LangGraph 1.0; en código nuevo usa `interrupt()` |
| `astream_events` en un script síncrono | Es asíncrono: envuélvelo en `async def` y `asyncio.run(...)` |
| Texto vacío al filtrar tokens | Los trozos de una llamada a herramienta no llevan texto: ignora los vacíos |
| El SDK no conecta | El servidor no está en marcha o usa otro puerto; mira la salida de `langgraph dev` |
| `await` en un script | Es de Jupyter; aquí se sustituye por `asyncio.run` |

### ✅ Lista de comprobación

- [ ] Vídeo «Module 3 Introduction» visto en la plataforma (sin transcripción)
- [ ] L1 Streaming: `updates` y `values` comparados; tokens con `astream_events` filtrados por nodo
- [ ] L1 (API): `values` y `messages` probados con el SDK (si tienes `langgraph dev`)
- [ ] L2 Breakpoints: detenido antes de `tools`, comprobado `next` y reanudado con `None`; paso de aprobación
- [ ] L3 Editar el estado: añadido un mensaje, sobrescrito otro por `id`, y nodo `human_feedback` con `as_node`
- [ ] L4 Dynamic Breakpoints: atasco con `NodeInterrupt`, desbloqueo con `update_state`, y variante con `interrupt()`
- [ ] L5 Time Travel: historial leído, replay ejecutado (comprobado que reejecuta) y fork con el mismo `id`
- [ ] (Opcional) Interrupciones y bifurcación en Studio · Encuesta del módulo
- [ ] Ejemplo final ejecutado (`streaming`, `dinamico`, `tokens`, `breakpoint`, `editar`, `feedback`, `viaje`, `sdk`)

---

## Ejemplo final integrador del Módulo 3

Un único programa, **Agente aritmético con streaming y human-in-the-loop**, que reúne todo lo explicado en este documento. Está guardado también como archivo ejecutable: `03-Modulo-3-Ejemplo-Final.py` (misma carpeta).

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| `construir_grafo_letras()`, `demo_streaming()` | 1.2 | `updates` frente a `values` (sin modelo) |
| `tokens_del_nodo()`, `demo_tokens()` | 1.3 | `astream_events` y filtro por `langgraph_node` |
| `demo_sdk()` (partes de `messages`, `interrupt_before`, edición, historial) | 1.4, 2.5, 3.3, 5.4 | SDK de LangGraph contra `langgraph dev` |
| `construir_agente(..., interrupt_before=["tools"])`, `demo_breakpoint()` | 2 | Breakpoint, `get_state().next`, reanudar con `None`, aprobación |
| `demo_editar()` | 3.1 – 3.2 | `update_state`: añadir y sobrescribir por `id` |
| `construir_agente(..., con_feedback=True)`, `demo_feedback()` | 3.4 | Nodo `human_feedback` y `as_node` |
| `EstadoEntrada`, `paso_2()`, `demo_dinamico()` | 4.1 – 4.2 | `NodeInterrupt`, `state.tasks`, desbloqueo |
| `paso_2_moderno()` y final de `demo_dinamico()` | 4.3 📘 | `interrupt()` y `Command(resume=...)` |
| `demo_viaje()` | 5 | `get_state_history`, replay y fork |
| `graph_dynamic`, `graph_agent` | «Archivos de Studio» | Grafos para `langgraph dev` / Studio |

### Código completo

```python
"""
EJEMPLO FINAL DEL MÓDULO 3 · Agente aritmético con streaming y human-in-the-loop
=================================================================================

Un único programa que reúne TODO lo explicado en el Módulo 3 de «Introduction to
LangGraph - Python». Sobre el agente aritmético del Módulo 1 (suma, multiplica, divide)
se practican las cinco lecciones; las que no necesitan modelo usan grafos mínimos.

    Lección 1 · Streaming ........... ``stream_mode`` «updates» y «values» (``demo_streaming``);
                                      tokens con ``astream_events`` filtrando por nodo (``demo_tokens``).
    Lección 2 · Breakpoints ......... ``interrupt_before=["tools"]``, ``get_state().next``, reanudar con
                                      ``stream(None, hilo)`` y paso de aprobación (``demo_breakpoint``).
    Lección 3 · Editar el estado .... ``update_state`` (añadir o sobrescribir por ``id``) y nodo vacío
                                      ``human_feedback`` con ``as_node`` (``demo_editar``, ``demo_feedback``).
    Lección 4 · Breakpoints dinámicos ``NodeInterrupt`` dentro de un nodo, ``state.tasks`` y
                                      ``update_state`` para desbloquear (``demo_dinamico``). Añade, como
                                      ampliación, la variante moderna con ``interrupt()``.
    Lección 5 · Time travel ......... ``get_state_history``, *replay* y *fork* de un checkpoint
                                      (``demo_viaje``). Ojo: hoy el *replay* reejecuta los nodos posteriores.
    SDK de LangGraph ................ todo lo anterior contra un servidor ``langgraph dev`` (``demo_sdk``).

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY`` para las demos con modelo:
  ``tokens``, ``breakpoint``, ``editar``, ``feedback`` y ``viaje``.
  Las demos ``streaming`` y ``dinamico`` NO necesitan clave.
* Paquetes: langgraph, langchain, langchain-openai, langgraph-sdk, python-dotenv.
  Para ``sdk`` además: langgraph-cli[inmem] y un ``langgraph.json`` (ver la guía).

Uso
---
    python 03-Modulo-3-Ejemplo-Final.py                    # todas las demos (sin ``sdk``)
    python 03-Modulo-3-Ejemplo-Final.py streaming dinamico # solo las que no usan modelo
    python 03-Modulo-3-Ejemplo-Final.py breakpoint         # aprobación antes de usar una herramienta
    python 03-Modulo-3-Ejemplo-Final.py sdk [URL]          # contra un servidor ya en marcha
"""

import asyncio
import operator
import os
import sys
import warnings
from collections import Counter
from typing import Annotated

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import AnyMessage, HumanMessage, SystemMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.errors import NodeInterrupt
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.types import Command, interrupt
from typing_extensions import TypedDict

load_dotenv()  # Busca el .env hacia arriba desde esta carpeta

# En Windows la consola puede no admitir ciertos símbolos: forzamos UTF-8.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# -----------------------------------------------------------------------------
# MODELO (se cambia en UNA sola línea)
# -----------------------------------------------------------------------------
# Por defecto, el del curso: OpenAI gpt-4o (con temperature=0).
# Alternativa con DeepSeek (requiere ``pip install langchain-deepseek`` y DEEPSEEK_API_KEY):
#     MODELO = "deepseek:deepseek-chat"
# Límites: no está probado con DeepSeek; el agente usa llamadas a herramientas.
MODELO = "openai:gpt-4o"

INSTRUCCIONES = "Eres un asistente útil encargado de realizar operaciones aritméticas con un conjunto de entradas."
URL_LOCAL = "http://127.0.0.1:2024"  # servidor de ``langgraph dev``


def obtener_modelo():
    """Crea el modelo de chat definido en ``MODELO``.

    Returns:
        Un modelo de chat de LangChain.
    """
    return init_chat_model(MODELO, temperature=0)


def hay_clave() -> bool:
    """Indica si existe la clave del proveedor del modelo configurado.

    Returns:
        ``True`` si la variable de entorno del proveedor está definida y no está vacía.
    """
    return bool(os.getenv(f"{MODELO.split(':')[0].upper()}_API_KEY"))


def mostrar(mensajes: list[AnyMessage]) -> None:
    """Imprime una lista de mensajes con el formato legible de LangChain.

    Args:
        mensajes: mensajes del estado del grafo.
    """
    for m in mensajes:
        m.pretty_print()


def pedir_texto(pregunta: str, por_defecto: str) -> str:
    """Pregunta algo al usuario; si no hay terminal interactiva, usa el valor por defecto.

    Args:
        pregunta: texto que se muestra al usuario.
        por_defecto: respuesta que se usa cuando el programa no se ejecuta en una terminal.

    Returns:
        La respuesta escrita por el usuario o ``por_defecto``.
    """
    if sys.stdin is not None and sys.stdin.isatty():
        return input(f"{pregunta} ")
    print(f"{pregunta} (modo no interactivo: se responde «{por_defecto}»)")
    return por_defecto


# =============================================================================
# HERRAMIENTAS Y AGENTE (el agente del Módulo 1, ahora con interrupciones)
# =============================================================================
def multiply(a: int, b: int) -> int:
    """Multiplica a por b.

    Args:
        a: primer entero
        b: segundo entero
    """
    return a * b


def add(a: int, b: int) -> int:
    """Suma a y b.

    Args:
        a: primer entero
        b: segundo entero
    """
    return a + b


def divide(a: int, b: int) -> float:
    """Divide a entre b.

    Args:
        a: primer entero
        b: segundo entero
    """
    return a / b


HERRAMIENTAS = [add, multiply, divide]


def construir_agente(llm, checkpointer=None, interrupt_before=None, con_feedback: bool = False):
    """Construye el agente ReAct aritmético, con interrupciones opcionales.

    Con ``con_feedback=True`` se añade el nodo vacío ``human_feedback`` (Lección 3): el flujo es
    ``START → human_feedback → assistant → (tools → human_feedback) | END``.

    Args:
        llm: modelo de chat de LangChain (se le enlazan las herramientas aquí).
        checkpointer: guardián de estado (p. ej. ``MemorySaver()``). Imprescindible para interrumpir.
            En Studio/``langgraph dev`` se deja en ``None``: la plataforma aporta su persistencia.
        interrupt_before: nombres de nodos antes de los cuales se detiene el grafo.
        con_feedback: si es ``True``, añade el nodo ``human_feedback``.

    Returns:
        El grafo compilado.
    """
    llm_con_herramientas = llm.bind_tools(HERRAMIENTAS)
    sys_msg = SystemMessage(content=INSTRUCCIONES)

    def assistant(state: MessagesState) -> dict:
        """Nodo asistente: el modelo decide si llamar a una herramienta."""
        return {"messages": [llm_con_herramientas.invoke([sys_msg] + state["messages"])]}

    def human_feedback(state: MessagesState) -> None:
        """Nodo vacío (*no-op*): solo existe para poder interrumpir ANTES de él e inyectar feedback."""

    builder = StateGraph(MessagesState)
    builder.add_node("assistant", assistant)
    builder.add_node("tools", ToolNode(HERRAMIENTAS))
    if con_feedback:
        builder.add_node("human_feedback", human_feedback)
        builder.add_edge(START, "human_feedback")
        builder.add_edge("human_feedback", "assistant")
        builder.add_edge("tools", "human_feedback")
    else:
        builder.add_edge(START, "assistant")
        builder.add_edge("tools", "assistant")
    # Si el último mensaje del asistente es una llamada a herramienta → «tools»; si no → END.
    builder.add_conditional_edges("assistant", tools_condition)
    return builder.compile(checkpointer=checkpointer, interrupt_before=interrupt_before)


def ejecutar(grafo, entrada, hilo: dict) -> None:
    """Hace streaming en modo ``values`` e imprime el último mensaje de cada paso.

    Args:
        grafo: grafo compilado con checkpointer.
        entrada: diccionario de entrada, o ``None`` para reanudar desde el checkpoint actual.
        hilo: configuración con el ``thread_id`` (o con ``checkpoint_id`` para *replay*/*fork*).
    """
    for evento in grafo.stream(entrada, hilo, stream_mode="values"):
        evento["messages"][-1].pretty_print()


# =============================================================================
# LECCIÓN 1 · STREAMING
# =============================================================================
class EstadoLetras(TypedDict):
    """Estado de la demo de streaming: una lista a la que cada nodo añade una letra."""

    letras: Annotated[list[str], operator.add]


def construir_grafo_letras():
    """Grafo mínimo A → B → C (sin modelo) para ver la diferencia entre ``updates`` y ``values``.

    Returns:
        El grafo compilado.
    """

    def nodo(letra: str):
        def _nodo(state: EstadoLetras) -> dict:
            return {"letras": [letra]}

        return _nodo

    builder = StateGraph(EstadoLetras)
    for letra in "ABC":
        builder.add_node(letra, nodo(letra))
    builder.add_edge(START, "A")
    builder.add_edge("A", "B")
    builder.add_edge("B", "C")
    builder.add_edge("C", END)
    return builder.compile()


def demo_streaming() -> None:
    """Lección 1 · ``updates`` emite lo que cambia cada nodo; ``values`` el estado completo."""
    print("\n===== Lección 1 · Streaming de estado (sin modelo) =====")
    grafo = construir_grafo_letras()
    print("stream_mode='updates' (solo la actualización de cada nodo):")
    for trozo in grafo.stream({"letras": []}, stream_mode="updates"):
        print("  ", trozo)
    print("stream_mode='values' (estado completo tras cada paso):")
    for trozo in grafo.stream({"letras": []}, stream_mode="values"):
        print("  ", trozo)


async def tokens_del_nodo(grafo, texto: str, hilo: dict, nodo: str = "assistant") -> None:
    """Muestra los tokens del modelo de UN nodo concreto con ``astream_events``.

    Args:
        grafo: grafo compilado.
        texto: mensaje del usuario.
        hilo: configuración con el ``thread_id``.
        nodo: nombre del nodo cuyo modelo nos interesa (``metadata["langgraph_node"]``).
    """
    tipos: Counter = Counter()
    async for evento in grafo.astream_events({"messages": [HumanMessage(content=texto)]}, hilo, version="v2"):
        tipos[(evento["metadata"].get("langgraph_node", ""), evento["event"])] += 1
        if evento["event"] == "on_chat_model_stream" and evento["metadata"].get("langgraph_node", "") == nodo:
            contenido = evento["data"]["chunk"].content
            if contenido:  # las llamadas a herramienta llegan como ``tool_call_chunks`` sin texto
                print(contenido, end="|", flush=True)
    print("\nEventos por (nodo, tipo):")
    for (n, tipo), cuantos in sorted(tipos.items()):
        print(f"   {n or '(grafo)':<12} {tipo:<24} {cuantos}")


def demo_tokens() -> None:
    """Lección 1 · Streaming de tokens con ``astream_events`` filtrado por nodo."""
    print("\n===== Lección 1 · Streaming de tokens (con modelo) =====")
    grafo = construir_agente(obtener_modelo(), MemorySaver())
    hilo = {"configurable": {"thread_id": "tokens-1"}}
    asyncio.run(tokens_del_nodo(grafo, "Multiplica 2 por 3 y cuéntame el resultado.", hilo))


# =============================================================================
# LECCIÓN 2 · BREAKPOINTS (APROBACIÓN)
# =============================================================================
def demo_breakpoint() -> None:
    """Lección 2 · Detiene el grafo antes de ``tools``, pide aprobación y reanuda con ``None``."""
    print("\n===== Lección 2 · Breakpoint con aprobación (con modelo) =====")
    grafo = construir_agente(obtener_modelo(), MemorySaver(), interrupt_before=["tools"])
    hilo = {"configurable": {"thread_id": "bp-1"}}

    ejecutar(grafo, {"messages": HumanMessage(content="Multiplica 2 por 3")}, hilo)  # se detiene antes de «tools»
    print("Siguiente nodo pendiente:", grafo.get_state(hilo).next)

    respuesta = pedir_texto("¿Quieres ejecutar la herramienta? (sí/no):", "sí")
    if respuesta.strip().lower() in ("sí", "si", "s", "yes", "y"):
        ejecutar(grafo, None, hilo)  # None = «continúa desde el checkpoint actual»
    else:
        print("Operación cancelada por el usuario.")


# =============================================================================
# LECCIÓN 3 · EDITAR EL ESTADO Y FEEDBACK HUMANO
# =============================================================================
def demo_editar() -> None:
    """Lección 3 · ``update_state`` sobre un grafo detenido: añadir un mensaje o sobrescribir uno por ``id``."""
    print("\n===== Lección 3 · Editar el estado (con modelo) =====")
    grafo = construir_agente(obtener_modelo(), MemorySaver(), interrupt_before=["assistant"])

    # A) Sin ``id``: el reductor ``add_messages`` AÑADE el mensaje.
    hilo = {"configurable": {"thread_id": "edit-1"}}
    ejecutar(grafo, {"messages": HumanMessage(content="Multiplica 2 por 3")}, hilo)  # se detiene antes del asistente
    grafo.update_state(hilo, {"messages": [HumanMessage(content="No, en realidad multiplica 3 por 3")]})
    print("\nMensajes tras actualizar (añadido):")
    mostrar(grafo.get_state(hilo).values["messages"])
    ejecutar(grafo, None, hilo)  # el modelo ve ambos mensajes y llama a la herramienta; para antes del asistente
    ejecutar(grafo, None, hilo)  # respuesta final

    # B) Con el MISMO ``id``: el reductor SOBRESCRIBE el mensaje en lugar de añadir otro.
    hilo = {"configurable": {"thread_id": "edit-2"}}
    ejecutar(grafo, {"messages": HumanMessage(content="Multiplica 2 por 3")}, hilo)
    original = grafo.get_state(hilo).values["messages"][-1]
    grafo.update_state(hilo, {"messages": [HumanMessage(content="Multiplica 3 por 3", id=original.id)]})
    mensajes = grafo.get_state(hilo).values["messages"]
    print(f"\nMensajes tras sobrescribir por id: {len(mensajes)} (sigue habiendo uno solo)")
    mostrar(mensajes)


def demo_feedback() -> None:
    """Lección 3 · Nodo vacío ``human_feedback``: la actualización se aplica «como si» lo hubiera hecho ese nodo."""
    print("\n===== Lección 3 · Nodo human_feedback (con modelo) =====")
    grafo = construir_agente(obtener_modelo(), MemorySaver(), interrupt_before=["human_feedback"], con_feedback=True)
    hilo = {"configurable": {"thread_id": "fb-1"}}

    ejecutar(grafo, {"messages": "Multiplica 2 por 3"}, hilo)  # se detiene antes de human_feedback
    texto = pedir_texto("Dime cómo quieres actualizar el estado:", "No, multiplica 3 por 3")
    grafo.update_state(hilo, {"messages": texto}, as_node="human_feedback")
    ejecutar(grafo, None, hilo)  # asistente → herramienta; vuelve a detenerse antes de human_feedback
    print("\nSin más feedback: se continúa sin actualizar el estado.")
    ejecutar(grafo, None, hilo)  # human_feedback (vacío) → asistente → respuesta final


# =============================================================================
# LECCIÓN 4 · BREAKPOINTS DINÁMICOS
# =============================================================================
class EstadoEntrada(TypedDict):
    """Estado de la demo de interrupción dinámica: una sola cadena."""

    input: str


def paso_1(state: EstadoEntrada) -> EstadoEntrada:
    """Paso 1: no hace nada, solo avisa."""
    print("---Paso 1---")
    return state


def paso_2(state: EstadoEntrada) -> EstadoEntrada:
    """Paso 2: se interrumpe a sí mismo si la entrada tiene más de 5 caracteres (como en el curso)."""
    if len(state["input"]) > 5:
        raise NodeInterrupt(f"Entrada de más de 5 caracteres: {state['input']}")
    print("---Paso 2---")
    return state


def paso_3(state: EstadoEntrada) -> EstadoEntrada:
    """Paso 3: no hace nada, solo avisa."""
    print("---Paso 3---")
    return state


def paso_2_moderno(state: EstadoEntrada) -> dict:
    """Paso 2 con ``interrupt()`` (ampliación 📘): pausa y recibe el valor con el que se reanude."""
    if len(state["input"]) > 5:
        corregida = interrupt(f"Entrada de más de 5 caracteres: {state['input']}. Escribe otra:")
        print("---Paso 2 (reanudado)---")
        return {"input": corregida}
    print("---Paso 2---")
    return {}


def construir_grafo_dinamico(paso_intermedio, checkpointer=None):
    """Grafo de tres pasos en cadena cuyo paso 2 puede interrumpirse.

    Args:
        paso_intermedio: función del paso 2 (``paso_2`` con ``NodeInterrupt`` o ``paso_2_moderno``).
        checkpointer: guardián de estado; ``None`` para Studio.

    Returns:
        El grafo compilado.
    """
    builder = StateGraph(EstadoEntrada)
    builder.add_node("step_1", paso_1)
    builder.add_node("step_2", paso_intermedio)
    builder.add_node("step_3", paso_3)
    builder.add_edge(START, "step_1")
    builder.add_edge("step_1", "step_2")
    builder.add_edge("step_2", "step_3")
    builder.add_edge("step_3", END)
    return builder.compile(checkpointer=checkpointer)


def demo_dinamico() -> None:
    """Lección 4 · ``NodeInterrupt``: el grafo se detiene solo y se desbloquea cambiando el estado."""
    print("\n===== Lección 4 · Breakpoint dinámico (sin modelo) =====")
    # ``NodeInterrupt`` está marcado como obsoleto desde LangGraph 1.0 (📘, ver la guía): lo usamos porque es
    # el del curso y sigue funcionando; ocultamos solo ese aviso para no ensuciar la salida.
    warnings.filterwarnings("ignore", message=".*NodeInterrupt is deprecated.*")

    grafo = construir_grafo_dinamico(paso_2, MemorySaver())
    hilo = {"configurable": {"thread_id": "dyn-1"}}
    for evento in grafo.stream({"input": "hello world"}, hilo, stream_mode="values"):
        print(evento)
    estado = grafo.get_state(hilo)
    print("Siguiente nodo:", estado.next)
    print("Interrupciones registradas en las tareas:", [i.value for t in estado.tasks for i in t.interrupts])

    print("Reanudar sin cambiar el estado vuelve a ejecutar el paso 2 y se detiene otra vez:")
    for evento in grafo.stream(None, hilo, stream_mode="values"):
        print(evento)
    print("Siguiente nodo:", grafo.get_state(hilo).next)

    grafo.update_state(hilo, {"input": "hi"})  # cambiamos el dato que provoca la interrupción
    for evento in grafo.stream(None, hilo, stream_mode="values"):
        print(evento)
    print("Siguiente nodo:", grafo.get_state(hilo).next, "(vacío = el grafo terminó)")

    print("\n--- 📘 Variante moderna con interrupt() y Command(resume=...) (no es del curso) ---")
    grafo = construir_grafo_dinamico(paso_2_moderno, MemorySaver())
    hilo = {"configurable": {"thread_id": "dyn-2"}}
    resultado = grafo.invoke({"input": "hello world"}, hilo)
    print("Resultado al interrumpirse:", resultado.get("__interrupt__"))
    print("Reanudado con 'hi':", grafo.invoke(Command(resume="hi"), hilo))


# =============================================================================
# LECCIÓN 5 · TIME TRAVEL
# =============================================================================
def demo_viaje() -> None:
    """Lección 5 · Historial de checkpoints, *replay* (reanuda desde uno antiguo) y *fork* (bifurca y reejecuta)."""
    print("\n===== Lección 5 · Time travel (con modelo) =====")
    grafo = construir_agente(obtener_modelo(), MemorySaver())
    hilo = {"configurable": {"thread_id": "tt-1"}}
    ejecutar(grafo, {"messages": HumanMessage(content="Multiplica 2 por 3")}, hilo)

    # Historial: el primer elemento es el estado ACTUAL; hacia el final, más antiguo.
    historial = list(grafo.get_state_history(hilo))
    print(f"\nCheckpoints del hilo: {len(historial)}")
    for i, snap in enumerate(historial):
        print(f"  [{i}] mensajes={len(snap.values.get('messages', []))} next={snap.next}")

    # REPLAY: pasar un checkpoint YA ejecutado reanuda desde ahí. OJO: en las versiones actuales los nodos
    # POSTERIORES al checkpoint se REEJECUTAN (las llamadas al modelo se repiten y pueden dar otro resultado);
    # el vídeo del curso dice que solo se «reproducen». Ver la guía (📘).
    a_reproducir = historial[-2]  # el checkpoint con la entrada humana
    print("\n--- Replay desde:", a_reproducir.config["configurable"]["checkpoint_id"])
    ejecutar(grafo, None, a_reproducir.config)

    # FORK: modificamos ese checkpoint (mismo ``id`` ⇒ sobrescribe) y reejecutamos desde la bifurcación.
    a_bifurcar = historial[-2]
    primer_mensaje = a_bifurcar.values["messages"][0]
    config_fork = grafo.update_state(
        a_bifurcar.config,
        {"messages": [HumanMessage(content="Multiplica 5 por 3", id=primer_mensaje.id)]},
    )
    print("\n--- Fork: nuevo checkpoint", config_fork["configurable"]["checkpoint_id"])
    ejecutar(grafo, None, config_fork)  # este checkpoint es nuevo ⇒ se REEJECUTA el grafo
    print(f"\nCheckpoints del hilo tras bifurcar y reejecutar: {len(list(grafo.get_state_history(hilo)))}")


# =============================================================================
# GRAFOS PARA STUDIO / ``langgraph dev`` (y para la demo del SDK)
# =============================================================================
# Studio aporta su propia persistencia: NO se pasa checkpointer. Solo se crean si hay clave,
# para que importar este archivo nunca falle.
graph_dynamic = construir_grafo_dinamico(paso_2)
if hay_clave():
    graph_agent = construir_agente(obtener_modelo())


# =============================================================================
# SDK DE LANGGRAPH (contra un servidor ya en marcha)
# =============================================================================
def resumir(mensaje: dict) -> str:
    """Resume un mensaje (en formato diccionario del SDK) en una línea.

    Args:
        mensaje: mensaje serializado por la API.

    Returns:
        Texto breve con el tipo, el contenido y las llamadas a herramienta.
    """
    llamadas = [f"{c['name']}({c['args']})" for c in mensaje.get("tool_calls", [])]
    return f"{mensaje.get('type')}: {mensaje.get('content')!r} {llamadas or ''}".strip()


async def volcar(flujo, ultimo_solo: bool = True) -> bool:
    """Consume un flujo del SDK mostrando el último mensaje de cada evento ``values``.

    Args:
        flujo: iterador asíncrono devuelto por ``client.runs.stream``.
        ultimo_solo: si es ``True``, imprime solo el último mensaje de cada estado.

    Returns:
        ``False`` si el servidor devolvió un evento de error; ``True`` en caso contrario.
    """
    async for trozo in flujo:
        if trozo.event == "error":  # p. ej. clave del modelo inválida en el servidor
            print(f"  El servidor devolvió un error: {trozo.data}")
            return False
        mensajes = trozo.data.get("messages", []) if isinstance(trozo.data, dict) else []
        if mensajes:
            print("  ", resumir(mensajes[-1] if ultimo_solo else mensajes))
    return True


async def demo_sdk(url: str = URL_LOCAL) -> None:
    """Repite lo visto en el módulo mediante el SDK: streaming, interrupciones, edición y time travel.

    Necesita un servidor (``langgraph dev``) con los grafos ``agent`` y ``dynamic_breakpoints``.

    Args:
        url: URL base de la API de LangGraph (por defecto, el servidor local de Studio).
    """
    print("\n===== SDK de LangGraph =====")
    try:
        from langgraph_sdk import get_client
    except ImportError:
        print("Se omite: falta el paquete langgraph-sdk (pip install langgraph-sdk).")
        return

    client = get_client(url=url)
    try:
        asistentes = await client.assistants.search()
    except Exception as error:  # servidor apagado, URL errónea…
        print(f"Se omite: no hay servidor en {url} ({type(error).__name__}). Lanza antes «langgraph dev».")
        return
    ids = [a["graph_id"] for a in asistentes]
    print("Grafos servidos:", ids)

    if "agent" in ids:
        entrada = {"messages": [HumanMessage(content="Multiplica 2 por 3")]}

        print("\n-- Lección 1 · stream_mode='messages': tipos de evento --")
        hilo = await client.threads.create()
        tipos: Counter = Counter()
        async for trozo in client.runs.stream(hilo["thread_id"], "agent", input=entrada, stream_mode="messages"):
            tipos[trozo.event] += 1
        print("  ", dict(tipos))  # metadata, messages/partial, messages/complete

        print("\n-- Lección 2 · interrupt_before pasado por la API --")
        hilo = await client.threads.create()
        id_hilo = hilo["thread_id"]
        if await volcar(client.runs.stream(id_hilo, "agent", input=entrada, stream_mode="values",
                                           interrupt_before=["tools"])):
            print("   siguiente:", (await client.threads.get_state(id_hilo))["next"])
            print("   -- reanudando con input=None --")
            await volcar(client.runs.stream(id_hilo, "agent", input=None, stream_mode="values",
                                            interrupt_before=["tools"]))

        print("\n-- Lección 3 · editar el último mensaje conservando su id --")
        hilo = await client.threads.create()
        id_hilo = hilo["thread_id"]
        if await volcar(client.runs.stream(id_hilo, "agent", input=entrada, stream_mode="values",
                                           interrupt_before=["assistant"])):
            ultimo = (await client.threads.get_state(id_hilo))["values"]["messages"][-1]
            ultimo["content"] = "No, en realidad multiplica 3 por 3"  # mismo id ⇒ se sobrescribe
            await client.threads.update_state(id_hilo, {"messages": ultimo})
            await volcar(client.runs.stream(id_hilo, "agent", input=None, stream_mode="values",
                                            interrupt_before=["assistant"]))

        print("\n-- Lección 5 · historial, replay y fork con checkpoint_id --")
        hilo = await client.threads.create()
        id_hilo = hilo["thread_id"]
        if await volcar(client.runs.stream(id_hilo, "agent", input=entrada, stream_mode="values")):
            estados = await client.threads.get_history(id_hilo)
            print(f"   checkpoints: {len(estados)}")
            a_reproducir = estados[-2]
            print("   -- replay --")
            await volcar(client.runs.stream(id_hilo, "agent", input=None, stream_mode="values",
                                            checkpoint_id=a_reproducir["checkpoint_id"]))
            mensaje = a_reproducir["values"]["messages"][0]
            bifurcado = await client.threads.update_state(
                id_hilo,
                {"messages": {"type": "human", "content": "Multiplica 3 por 3", "id": mensaje["id"]}},
                checkpoint_id=a_reproducir["checkpoint_id"],
            )
            print("   -- fork (se reejecuta) --")
            await volcar(client.runs.stream(id_hilo, "agent", input=None, stream_mode="values",
                                            checkpoint_id=bifurcado["checkpoint_id"]))

    if "dynamic_breakpoints" in ids:
        print("\n-- Lección 4 · breakpoint dinámico --")
        hilo = await client.threads.create()
        id_hilo = hilo["thread_id"]
        async for trozo in client.runs.stream(id_hilo, "dynamic_breakpoints", input={"input": "hello world"},
                                              stream_mode="values"):
            print("  ", trozo.event, trozo.data)
        print("   siguiente:", (await client.threads.get_state(id_hilo))["next"])
        await client.threads.update_state(id_hilo, {"input": "hi!"})
        async for trozo in client.runs.stream(id_hilo, "dynamic_breakpoints", input=None, stream_mode="values"):
            print("  ", trozo.event, trozo.data)
        print("   siguiente:", (await client.threads.get_state(id_hilo))["next"], "(vacío = terminó)")


# =============================================================================
# PUNTO DE ENTRADA
# =============================================================================
DEMOS_SIN_MODELO = {"streaming": demo_streaming, "dinamico": demo_dinamico}
DEMOS_CON_MODELO = {
    "tokens": demo_tokens,
    "breakpoint": demo_breakpoint,
    "editar": demo_editar,
    "feedback": demo_feedback,
    "viaje": demo_viaje,
}


def main(argumentos: list[str]) -> None:
    """Ejecuta las demos pedidas (o todas, salvo ``sdk``, si no se indica ninguna).

    Args:
        argumentos: nombres de demo: streaming, tokens, breakpoint, editar, feedback, dinamico, viaje, sdk [URL].
    """
    todas = {**DEMOS_SIN_MODELO, **DEMOS_CON_MODELO}
    orden = ["streaming", "tokens", "breakpoint", "editar", "feedback", "dinamico", "viaje"]
    pedidas = [a for a in argumentos if a in todas or a == "sdk"] or orden
    desconocidas = [a for a in argumentos if a not in todas and a != "sdk" and not a.startswith("http")]
    if desconocidas:
        print(f"Demos desconocidas: {desconocidas}. Disponibles: {orden + ['sdk']}")

    for nombre in pedidas:
        if nombre == "sdk":
            url = next((a for a in argumentos if a.startswith("http")), URL_LOCAL)
            asyncio.run(demo_sdk(url))
        elif nombre in DEMOS_CON_MODELO and not hay_clave():
            print(f"\nSe omite «{nombre}»: falta la clave del proveedor de {MODELO} en el .env.")
        else:
            todas[nombre]()


if __name__ == "__main__":
    main(sys.argv[1:])
```

### Cómo ejecutarlo

```bash
cd "4- Introduction to LangGraph - Python/03-Modulo-3-UX-y-Human-in-the-Loop"
python 03-Modulo-3-Ejemplo-Final.py streaming dinamico   # sin clave
python 03-Modulo-3-Ejemplo-Final.py tokens               # con OPENAI_API_KEY
python 03-Modulo-3-Ejemplo-Final.py breakpoint editar feedback viaje
python 03-Modulo-3-Ejemplo-Final.py                      # todas las demos (salvo sdk)
python 03-Modulo-3-Ejemplo-Final.py sdk [URL]            # con «langgraph dev» en marcha
```

🔍 **Qué verás:** `streaming` y `dinamico` imprimen sus resultados sin modelo. `breakpoint` y `feedback` te preguntan en la terminal; **si no hay terminal interactiva** (por ejemplo, al redirigir la salida), responden solos («sí» y «No, multiplica 3 por 3») y lo indican. `viaje` muestra los 5 checkpoints, el *replay* y el *fork*.

⚠️ Los modelos pueden variar entre ejecuciones. Para DeepSeek cambia `MODELO` (ver la cabecera); no está probado. `demo_dinamico` oculta a propósito el aviso de `NodeInterrupt` obsoleto (ver 4.2).

---

## Fuentes

**Del curso**
- Transcripciones oficiales y notebooks de `langchain-ai/langchain-academy` (`module-3/`), recogidos en `_archivo/transcripciones-originales/03-Modulo-3-UX-y-Human-in-the-Loop.md`.
- Página del curso: <https://academy.langchain.com/courses/take/intro-to-langgraph>.

**Documentación oficial consultada para los apartados 📘**
- Streaming (modos `values`, `updates`, `messages`…): <https://docs.langchain.com/oss/python/langgraph/streaming>
- Interrupciones (`interrupt()`, `Command(resume=...)`, interrupciones estáticas): <https://docs.langchain.com/oss/python/langgraph/interrupts>
- *Time travel* (replay, fork, `update_state`, orden del historial): <https://docs.langchain.com/oss/python/langgraph/use-time-travel>
- La obsolescencia de `NodeInterrupt` se comprobó por el aviso que emite `langgraph 1.2.17` al lanzarlo; la página de interrupciones consultada no la menciona.

**Siguiente:** [Módulo 4 · Construyendo tu asistente](../04-Modulo-4-Construyendo-tu-Asistente/04-Modulo-4-Construyendo-tu-Asistente-ESTUDIO.md).

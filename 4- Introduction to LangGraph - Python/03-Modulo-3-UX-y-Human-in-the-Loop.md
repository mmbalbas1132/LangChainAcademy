# Módulo 3 · UX y Human-in-the-Loop

> **Curso:** Introduction to LangGraph - Python (LangChain Academy)
> **Fuentes:** vídeos, notebooks del repositorio `langchain-ai/langchain-academy` (carpeta `module-3/`), transcripciones oficiales (`Course-Transcripts.txt`) y página del curso (https://academy.langchain.com/courses/take/intro-to-langgraph).
> **Nota de fidelidad:** el código es el de los notebooks del repositorio, **sin modificar**. Los resúmenes salen de los vídeos y notebooks; las transcripciones están traducidas al español. Si algo no estaba disponible (p. ej. vídeos de introducción sin transcripción) se indica expresamente.

## Introducción

Streaming, breakpoints, edición de estado, interrupciones dinámicas y time travel. El vídeo de introducción del módulo no tiene transcripción en el archivo oficial.

## Índice

| Lección | Tema | Notebook |
|---|---|---|
| L1 | Streaming | `module-3/streaming-interruption.ipynb` |
| L2 | Breakpoints | `module-3/breakpoints.ipynb` |
| L3 | Editing State and Human Feedback | `module-3/edit-state-human-feedback.ipynb` |
| L4 | Dynamic Breakpoints | `module-3/dynamic-breakpoints.ipynb` |
| L5 | Time Travel | `module-3/time-travel.ipynb` |

---

## L1 · Streaming

**Objetivos**
- Hacer stream de estado y tokens.

**Qué dice el vídeo**

Modos `values` y `updates`, `astream_events` y streaming con la API de LangGraph.

**Ideas clave**
- Streaming mejora la UX en agentes lentos.

**Código del notebook**

```python
%%capture --no-stderr
%pip install --quiet -U langgraph langchain_openai langgraph_sdk
```

```python
import os, getpass

def _set_env(var: str):
    if not os.environ.get(var):
        os.environ[var] = getpass.getpass(f"{var}: ")

_set_env("OPENAI_API_KEY")
```

```python
from IPython.display import Image, display
from typing import Literal

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, RemoveMessage
from langchain_core.runnables import RunnableConfig

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, START, END
from langgraph.graph import MessagesState

# LLM
model = ChatOpenAI(model="gpt-4o", temperature=0) 

# State 
class State(MessagesState):
    summary: str

# Define the logic to call the model
def call_model(state: State, config: RunnableConfig):
    
    # Get summary if it exists
    summary = state.get("summary", "")

    # If there is summary, then we add it
    if summary:
        
        # Add summary to system message
        system_message = f"Summary of conversation earlier: {summary}"

        # Append summary to any newer messages
        messages = [SystemMessage(content=system_message)] + state["messages"]
    
    else:
        messages = state["messages"]
    
    response = model.invoke(messages, config)
    return {"messages": response}

def summarize_conversation(state: State):
    
    # First, we get any existing summary
    summary = state.get("summary", "")

    # Create our summarization prompt 
    if summary:
        
        # A summary already exists
        summary_message = (
            f"This is summary of the conversation to date: {summary}\n\n"
            "Extend the summary by taking into account the new messages above:"
        )
        
    else:
        summary_message = "Create a summary of the conversation above:"

    # Add prompt to our history
    messages = state["messages"] + [HumanMessage(content=summary_message)]
    response = model.invoke(messages)
    
    # Delete all but the 2 most recent messages
    delete_messages = [RemoveMessage(id=m.id) for m in state["messages"][:-2]]
    return {"summary": response.content, "messages": delete_messages}

# Determine whether to end or summarize the conversation
def should_continue(state: State)-> Literal ["summarize_conversation",END]:
    
    """Return the next node to execute."""
    
    messages = state["messages"]
    
    # If there are more than six messages, then we summarize the conversation
    if len(messages) > 6:
        return "summarize_conversation"
    
    # Otherwise we can just end
    return END

# Define a new graph
workflow = StateGraph(State)
workflow.add_node("conversation", call_model)
workflow.add_node(summarize_conversation)

# Set the entrypoint as conversation
workflow.add_edge(START, "conversation")
workflow.add_conditional_edges("conversation", should_continue)
workflow.add_edge("summarize_conversation", END)

# Compile
memory = MemorySaver()
graph = workflow.compile(checkpointer=memory)
display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
# Create a thread
config = {"configurable": {"thread_id": "1"}}

# Start conversation
for chunk in graph.stream({"messages": [HumanMessage(content="hi! I'm Lance")]}, config, stream_mode="updates"):
    print(chunk)
```

```python
# Start conversation
for chunk in graph.stream({"messages": [HumanMessage(content="hi! I'm Lance")]}, config, stream_mode="updates"):
    chunk['conversation']["messages"].pretty_print()
```

```python
# Start conversation, again
config = {"configurable": {"thread_id": "2"}}

# Start conversation
input_message = HumanMessage(content="hi! I'm Lance")
for event in graph.stream({"messages": [input_message]}, config, stream_mode="values"):
    for m in event['messages']:
        m.pretty_print()
    print("---"*25)
```

```python
config = {"configurable": {"thread_id": "3"}}
input_message = HumanMessage(content="Tell me about the 49ers NFL team")
async for event in graph.astream_events({"messages": [input_message]}, config, version="v2"):
    print(f"Node: {event['metadata'].get('langgraph_node','')}. Type: {event['event']}. Name: {event['name']}")
```

```python
node_to_stream = 'conversation'
config = {"configurable": {"thread_id": "4"}}
input_message = HumanMessage(content="Tell me about the 49ers NFL team")
async for event in graph.astream_events({"messages": [input_message]}, config, version="v2"):
    # Get chat model tokens from a particular node 
    if event["event"] == "on_chat_model_stream" and event['metadata'].get('langgraph_node','') == node_to_stream:
        print(event["data"])
```

```python
config = {"configurable": {"thread_id": "5"}}
input_message = HumanMessage(content="Tell me about the 49ers NFL team")
async for event in graph.astream_events({"messages": [input_message]}, config, version="v2"):
    # Get chat model tokens from a particular node 
    if event["event"] == "on_chat_model_stream" and event['metadata'].get('langgraph_node','') == node_to_stream:
        data = event["data"]
        print(data["chunk"].content, end="|")
```

```python
if 'google.colab' in str(get_ipython()):
    raise Exception("Unfortunately LangGraph Studio is currently not supported on Google Colab")
```

```python
from langgraph_sdk import get_client

# This is the URL of the local development server
URL = "http://127.0.0.1:2024"
client = get_client(url=URL)

# Search all hosted graphs
assistants = await client.assistants.search()
```

```python
# Create a new thread
thread = await client.threads.create()
# Input message
input_message = HumanMessage(content="Multiply 2 and 3")
async for event in client.runs.stream(thread["thread_id"], 
                                      assistant_id="agent", 
                                      input={"messages": [input_message]}, 
                                      stream_mode="values"):
    print(event)
```

```python
from langchain_core.messages import convert_to_messages
thread = await client.threads.create()
input_message = HumanMessage(content="Multiply 2 and 3")
async for event in client.runs.stream(thread["thread_id"], assistant_id="agent", input={"messages": [input_message]}, stream_mode="values"):
    messages = event.data.get('messages',None)
    if messages:
        print(convert_to_messages(messages)[-1])
    print('='*25)
```

```python
thread = await client.threads.create()
input_message = HumanMessage(content="Multiply 2 and 3")
async for event in client.runs.stream(thread["thread_id"], 
                                      assistant_id="agent", 
                                      input={"messages": [input_message]}, 
                                      stream_mode="messages"):
    print(event.event)
```

```python
thread = await client.threads.create()
input_message = HumanMessage(content="Multiply 2 and 3")

def format_tool_calls(tool_calls):
    """
    Format a list of tool calls into a readable string.

    Args:
        tool_calls (list): A list of dictionaries, each representing a tool call.
            Each dictionary should have 'id', 'name', and 'args' keys.

    Returns:
        str: A formatted string of tool calls, or "No tool calls" if the list is empty.

    """

    if tool_calls:
        formatted_calls = []
        for call in tool_calls:
            formatted_calls.append(
                f"Tool Call ID: {call['id']}, Function: {call['name']}, Arguments: {call['args']}"
            )
        return "\n".join(formatted_calls)
    return "No tool calls"

async for event in client.runs.stream(
    thread["thread_id"],
    assistant_id="agent",
    input={"messages": [input_message]},
    stream_mode="messages",):
    
    # Handle metadata events
    if event.event == "metadata":
        print(f"Metadata: Run ID - {event.data['run_id']}")
        print("-" * 50)
    
    # Handle partial message events
    elif event.event == "messages/partial":
        for data_item in event.data:
            # Process user messages
            if "role" in data_item and data_item["role"] == "user":
                print(f"Human: {data_item['content']}")
            else:
                # Extract relevant data from the event
                tool_calls = data_item.get("tool_calls", [])
                invalid_tool_calls = data_item.get("invalid_tool_calls", [])
                content = data_item.get("content", "")
                response_metadata = data_item.get("response_metadata", {})

                if content:
                    print(f"AI: {content}")

                if tool_calls:
                    print("Tool Calls:")
                    print(format_tool_calls(tool_calls))

                if invalid_tool_calls:
                    print("Invalid Tool Calls:")
                    print(format_tool_calls(invalid_tool_calls))

                if response_metadata and response_metadata.get("finish_reason"):
                    print(f"Response Metadata: Finish Reason - {response_metadata['finish_reason']}")                    
        print("-" * 50)
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** En el módulo dos construimos una comprensión más profunda del estado y la memoria. Llegamos a un chatbot con memoria externa capaz de sostener conversaciones largas. Este módulo profundiza en *human-in-the-loop*, que se apoya en la memoria y permite a los usuarios interactuar con grafos o agentes de muchas formas distintas.

Para preparar el terreno hablaremos primero del *streaming*. LangGraph tiene soporte de primera clase para el streaming y lo mostraremos con el chatbot del módulo dos. Lo levanto de nuevo; este es el flujo del que hablamos. Digamos que quiero hacer *streaming* del estado completo de este chatbot mientras se ejecuta. En LangGraph hay dos métodos generales de streaming, `.stream` y `.astream` (síncrono y asíncrono), y hay distintas formas de hacer streaming del estado. Una es `values`: emite el estado completo del grafo después de que se llame a cada nodo. Un esquema: vamos A, AB, ABC; cada nodo solo añade A, B o C, pero se imprime el estado completo acumulado cuando hacemos streaming de `values`. Alternativamente, hacemos streaming solo de `updates`: las actualizaciones de estado que hace el nodo después de cada llamada; el primer nodo añade A, el segundo B, el tercero C. Así, `updates` frente a `values` es el primer concepto a entender.

Probemos `updates`. Creo un nuevo `thread_id`, llamo a `graph.stream` pasando una entrada y especificando `updates`. Vemos que obtenemos un diccionario con el nombre del nodo y la actualización de estado hecha por ese nodo. Podemos imprimir la actualización de estado; aquí seleccionamos el nodo que queremos mirar y cogemos la clave de estado indicada. Ahora `values`, que es el estado completo del grafo tras llamar a un nodo concreto. Creo un nuevo `thread_id` y lo lanzo. Empezamos con «Hi, I'm Lance», y luego vemos el estado completo: «Hi, I'm Lance» y el mensaje de IA de respuesta («¿en qué puedo ayudarte?») cuando se ejecuta el nodo `conversation`. Hemos visto dos formas de hacer streaming del estado: `updates`, donde solo emitimos las actualizaciones tras cada nodo, y `values`, el estado completo tras cada nodo. La diferencia: cuando se llama al nodo `conversation`, en `values` vemos el estado completo (la entrada del usuario y la respuesta de IA), mientras que con `updates` solo vemos el mensaje de IA, porque es con lo que se ha actualizado el estado al ejecutarse ese nodo.

Hablemos del *streaming de tokens*. Muchos grafos contienen LLM, y los LLM producen tokens. Es común querer hacer streaming de los tokens según los genera el LLM. Podemos hacerlo con el método `.astream_events`. Los eventos que salen son diccionarios con varias claves: la clave `event`, que es el tipo de evento; `name`, el nombre; `data` asociada al evento; y la clave `metadata`, que tiene cosas útiles, entre ellas `langgraph_node`. Creo un hilo nuevo, paso la entrada «Tell me about the 49ers» (uno de los equipos de la NFL), llamo a `graph.astream_events` con los mensajes e imprimo información de cada evento: los metadatos, `langgraph_node` si está presente, el tipo de evento y el nombre. Vemos muchas cosas. Algo interesante: cuando llegamos al nodo `conversation`, que es donde se ejecuta nuestro LLM, vemos un montón de eventos de tipo `on_chat_model_stream` con nombre OpenAI, una pista de que son eventos emitidos por nuestro LLM dentro de este nodo. Podemos aislarlos porque tenemos toda la información necesaria. Defino un hilo nuevo, paso la misma entrada, y añadimos comprobaciones: si es un evento `on_chat_model_stream` (eventos que vienen de un modelo de chat, aquí OpenAI) y —el punto clave— miramos en `metadata`, tomamos `langgraph_node`, y digamos que tenemos un nodo concreto del que queremos hacer streaming; aquí solo del nodo `conversation`. En nuestro grafo es el único nodo con llamadas a LLM, pero puedes imaginar un grafo con muchos nodos con distintas llamadas a LLM en el que quieras aislar el streaming de un nodo concreto; se hace exactamente así. Vemos el contenido: se parece mucho a la respuesta de un LLM. Un paso más: hilo nuevo, misma entrada, y por cada evento que cumpla el criterio obtenemos los datos e imprimimos. Este objeto `data` tiene una clave `chunk`, que es un mensaje de IA parcial. Obtenemos el contenido y lo imprimimos con un pequeño delimitador. Ahora tienes un buen streaming del contenido de cada fragmento de mensaje de IA.

Veamos el streaming con la API de LangGraph. Nuestro chatbot se ejecuta localmente en Studio y la API sirve de backend de Studio, por lo que es accesible mediante el SDK. Solo debo suministrar esta URL, de la que ya hemos hablado. Uso el SDK para obtener todos los grafos que se ejecutan y especifico que quiero el grafo `agent`. Creo un nuevo hilo con `client.threads.create` y suministro un mensaje de entrada, con `stream_mode="values"` como antes. Imprimimos los eventos en bruto: vemos los metadatos del evento, el evento `values` y los datos. Intuitivamente: el evento parece ser el tipo, los datos parecen ser la carga útil; en efecto, el evento es el tipo y los datos son el estado. Lo limpiamos un poco: obtenemos el estado de `data` y comprobamos si hay una clave `messages`; si hay mensajes, los convertimos a mensajes con un pequeño ayudante cómodo. Ahí está la entrada del usuario, la llamada a herramienta, la respuesta de la herramienta y la salida final del modelo de chat.

Como los mensajes son un estado tan común al trabajar con modelos de chat, en LangGraph existe un modo de streaming específico para mensajes que solo está soportado en la API. Conviene saberlo. Este modo asume que tienes una clave `messages` en tu estado, algo muy común en muchos grafos. Los eventos emitidos tienen dos atributos: el evento (el nombre del evento) y los datos asociados, igual que arriba. Lo ejecuto con el modo `messages`, mismo grafo, `agent`, misma entrada. Los tipos son algo distintos: verás `metadata`, `messages/complete` y `messages/partial`. `metadata` son metadatos de la ejecución; `messages/complete` es un mensaje completamente formado; `messages/partial` son tokens del LLM emitidos por el modelo de chat. Hablamos más de estos tipos en nuestra documentación, que te animo a mirar. Mostremos el punto clave: una pequeña función auxiliar para formatear las llamadas a herramientas. Ejecuto lo mismo de nuevo: si el evento es `metadata`, lo imprimo; si es `messages/partial`, hago algo de procesamiento: obtengo los datos, miro el rol y formateo la salida según esta lógica. Vemos los metadatos impresos y, lo más interesante, estamos haciendo streaming de la llamada a herramienta del LLM según se va generando, y de igual modo, de la respuesta del modelo de IA, que es la salida final: «El resultado de multiplicar 2 y 3 es 6». Es decir, hacemos streaming de la salida o los mensajes del modelo de chat, sean llamadas a herramientas o respuestas en lenguaje natural.

</details>

---

## L2 · Breakpoints

**Objetivos**
- Detener la ejecución antes de un nodo con `interrupt_before`.

**Qué dice el vídeo**

Se aprueba una acción antes de ejecutarla y se reanuda el grafo.

**Ideas clave**
- Los breakpoints requieren checkpointer.

**Código del notebook**

```python
%%capture --no-stderr
%pip install --quiet -U langgraph langchain_openai langgraph_sdk langgraph-prebuilt
```

```python
import os, getpass

def _set_env(var: str):
    if not os.environ.get(var):
        os.environ[var] = getpass.getpass(f"{var}: ")

_set_env("OPENAI_API_KEY")
```

```python
from langchain_openai import ChatOpenAI

def multiply(a: int, b: int) -> int:
    """Multiply a and b.

    Args:
        a: first int
        b: second int
    """
    return a * b

# This will be a tool
def add(a: int, b: int) -> int:
    """Adds a and b.

    Args:
        a: first int
        b: second int
    """
    return a + b

def divide(a: int, b: int) -> float:
    """Divide a by b.

    Args:
        a: first int
        b: second int
    """
    return a / b

tools = [add, multiply, divide]
llm = ChatOpenAI(model="gpt-4o")
llm_with_tools = llm.bind_tools(tools)
```

```python
from IPython.display import Image, display

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import MessagesState
from langgraph.graph import START, StateGraph
from langgraph.prebuilt import tools_condition, ToolNode

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

# System message
sys_msg = SystemMessage(content="You are a helpful assistant tasked with performing arithmetic on a set of inputs.")

# Node
def assistant(state: MessagesState):
   return {"messages": [llm_with_tools.invoke([sys_msg] + state["messages"])]}

# Graph
builder = StateGraph(MessagesState)

# Define nodes: these do the work
builder.add_node("assistant", assistant)
builder.add_node("tools", ToolNode(tools))

# Define edges: these determine the control flow
builder.add_edge(START, "assistant")
builder.add_conditional_edges(
    "assistant",
    # If the latest message (result) from assistant is a tool call -> tools_condition routes to tools
    # If the latest message (result) from assistant is a not a tool call -> tools_condition routes to END
    tools_condition,
)
builder.add_edge("tools", "assistant")

memory = MemorySaver()
graph = builder.compile(interrupt_before=["tools"], checkpointer=memory)

# Show
display(Image(graph.get_graph(xray=True).draw_mermaid_png()))
```

```python
# Input
initial_input = {"messages": HumanMessage(content="Multiply 2 and 3")}

# Thread
thread = {"configurable": {"thread_id": "1"}}

# Run the graph until the first interruption
for event in graph.stream(initial_input, thread, stream_mode="values"):
    event['messages'][-1].pretty_print()
```

```python
state = graph.get_state(thread)
state.next
```

```python
for event in graph.stream(None, thread, stream_mode="values"):
    event['messages'][-1].pretty_print()
```

```python
# Input
initial_input = {"messages": HumanMessage(content="Multiply 2 and 3")}

# Thread
thread = {"configurable": {"thread_id": "2"}}

# Run the graph until the first interruption
for event in graph.stream(initial_input, thread, stream_mode="values"):
    event['messages'][-1].pretty_print()

# Get user feedback
user_approval = input("Do you want to call the tool? (yes/no): ")

# Check approval
if user_approval.lower() == "yes":
    
    # If approved, continue the graph execution
    for event in graph.stream(None, thread, stream_mode="values"):
        event['messages'][-1].pretty_print()
        
else:
    print("Operation cancelled by user.")
```

```python
if 'google.colab' in str(get_ipython()):
    raise Exception("Unfortunately LangGraph Studio is currently not supported on Google Colab")
```

```python
# This is the URL of the local development server
from langgraph_sdk import get_client
client = get_client(url="http://127.0.0.1:2024")
```

```python
initial_input = {"messages": HumanMessage(content="Multiply 2 and 3")}
thread = await client.threads.create()
async for chunk in client.runs.stream(
    thread["thread_id"],
    assistant_id="agent",
    input=initial_input,
    stream_mode="values",
    interrupt_before=["tools"],
):
    print(f"Receiving new event of type: {chunk.event}...")
    messages = chunk.data.get('messages', [])
    if messages:
        print(messages[-1])
    print("-" * 50)
```

```python
async for chunk in client.runs.stream(
    thread["thread_id"],
    "agent",
    input=None,
    stream_mode="values",
    interrupt_before=["tools"],
):
    print(f"Receiving new event of type: {chunk.event}...")
    messages = chunk.data.get('messages', [])
    if messages:
        print(messages[-1])
    print("-" * 50)
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** El *streaming* nos permite emitir el estado del grafo en cada paso, y esto prepara el *human-in-the-loop*. Hay al menos tres casos de uso muy buenos para *human-in-the-loop*. Uno es la **aprobación**: ¿y si queremos aprobar ciertos pasos que debería dar nuestro agente, como el uso de herramientas? Algunas herramientas son sensibles, como escribir en bases de datos o servicios externos, y podemos querer aprobarlas como humanos antes de permitir que nuestro agente ejecute ese tipo de acciones. Otro es la **depuración**: rebobinar nuestro grafo para reproducir problemas previos o evitar futuros. Y un tercero es **editar o modificar directamente el estado** de nuestro grafo o agente con retroalimentación humana.

LangGraph ofrece varias formas de ejecutar *human-in-the-loop*. Introduzcamos primero los **puntos de interrupción** (*breakpoints*). Reconsideremos el agente simple con el que trabajamos en el módulo uno y supongamos que nos preocupa el uso de herramientas, así que queremos aprobar que el agente use cualquiera de sus herramientas (aquí son triviales, pero muestra el concepto). Solo hay que compilar un grafo con `interrupt_before` y seleccionar el nodo, en este caso el nodo de herramientas, que es donde se ejecutan. Esto significa que el grafo se ejecutará hasta ese nodo y se detendrá. También puedes usar `interrupt_after`; aquí usaremos `before`, pero ambos están disponibles.

Primero redefino las herramientas con las que trabajamos antes: es el mismo agente del módulo uno. Montamos el grafo (ya lo hemos visto) y ahora algo bueno: lo he construido con `interrupt_before=["tools"]`, y en el nodo de herramientas vemos marcada la interrupción previa. Lo ejecuto con una entrada inicial en un hilo nuevo. Entra el mensaje humano que paso, el mensaje de IA devuelve la llamada a herramienta, pero entonces nos detenemos: nuestro asistente o modelo de chat respondió, y como es una llamada a herramienta fuimos al nodo de herramientas y paramos. Como estamos detenidos en un punto concreto, podemos ver cuál es el estado y qué nodo se llamará a continuación: el siguiente nodo es `tools`. Es una forma de confirmar que realmente estamos detenidos.

Hago una pausa para repasar algunas cosas. Un grafo es un flujo de control de nodos y aristas. Cada grafo tiene un número de pasos (en nuestro caso, asistente, herramientas, etc.). En cada paso, al ejecutarse el grafo, hay un estado que nuestro checkpointer escribe como *checkpoint*, que contiene el estado y otros metadatos útiles, como a dónde ir después, un ID de checkpoint, etc. El hilo es la colección de checkpoints. `StateSnapshot` es el tipo de los checkpoints. Cuando llamo a `graph.get_state` obtengo el checkpoint actual o más reciente; lo miramos: ahí está el `StateSnapshot`, el estado actual del grafo. También puedo llamar a `get_state_history` para obtener la lista completa de checkpoints. Ahora un truco nuevo: si llamo a `graph.stream` pasando `None` y un `thread_id`, se **reejecuta desde el checkpoint actual**. Es exactamente lo que haremos. Llamo a `graph.stream` pasando `None` y el `thread_id`. Sabemos por `get_state` que el siguiente nodo a ejecutar es `tools`; tengo el mensaje de IA en mi estado. Ejecuto `stream` con `None` y mi `thread_id`: se reemite el estado actual (un recordatorio de dónde estamos), y luego se ejecutan los siguientes nodos: vamos al nodo de herramientas, ejecutamos la herramienta, se pasa de vuelta al modelo de chat y obtenemos la respuesta.

Creemos un nuevo `thread_id` y juntemos todo con un paso de aprobación específico: añado una entrada `user_approval`; si es «yes», continuamos como acabamos de hacer. Entra el mensaje humano, el mensaje de IA responde con la llamada a herramienta y entonces pedimos la entrada humana; digo «yes», quiero continuar. Entonces invocamos el grafo con el hilo actual, que empieza desde nuestro estado actual (este mensaje de IA) y continúa: se reemite el estado actual y procedemos; mensaje de herramienta, mensaje de IA y terminamos. Así funcionan los puntos de interrupción, en términos simples: muy agradables y fáciles de usar. Puedes detener un grafo en cualquier nodo y luego proceder o continuar simplemente pasando `None` con un `thread_id`, y retomará desde el estado actual del grafo.

Hablemos de los puntos de interrupción con la API de LangGraph. Como se mostró en el módulo uno, mi agente se ejecuta en Studio localmente y solo tengo que obtener la URL de mi Studio: la copio aquí y vuelvo al notebook. El `assistant_id` es simplemente `agent` y creo un nuevo hilo. Interactúo como antes pasando mi `HumanMessage`. Algo nuevo: puedo pasar `interrupt_before` a mi agente a través de la API. Recordemos que antes teníamos que definirlo al compilar el grafo; con la API puedes pasarlo como uno de los argumentos, para interrumpir antes del nodo que especifiques. Lo ejecutamos: igual que antes, aquí está la entrada del usuario y aquí la llamada a herramienta. Pasamos una entrada `None` para continuar («estoy satisfecho, sigue»): se reemite el estado actual, la llamada a herramienta, vamos al nodo de herramientas, obtenemos la respuesta y volvemos al modelo de chat para la respuesta final. Lo realmente nuevo es que puedo aplicar este `interrupt_before` a través de la API; no siempre tienes que definirlo en el código, aunque por supuesto puedes.

Mostremos cómo definirlo en el código y trabajar con él en Studio. Estoy en el repositorio, módulo uno, `studio`, `agent.py`. Bajo hasta `compile` y añado el parámetro de interrupción. Guardo, y en Studio lo reinicio y lo ejecuto: llegamos al punto de interrupción en el nodo de herramientas. Es una especie de paso de aprobación humana, así que decimos «Yes, I approve. Continue.» y terminamos. Con la API puedes hacer dos cosas buenas: pasar las interrupciones solo mediante los argumentos (puedes pasar `interrupt_before` directamente al método `stream`, una forma de implementar un punto de interrupción) o definirlas en el código, como hemos hecho en el notebook.

</details>

---

## L3 · Editing State and Human Feedback

**Objetivos**
- Editar el estado con `update_state` y obtener feedback humano.

**Qué dice el vídeo**

Se modifica el estado en una interrupción y se usa `as_node` para simular un nodo.

**Ideas clave**
- `update_state` crea un nuevo checkpoint.

**Código del notebook**

```python
%%capture --no-stderr
%pip install --quiet -U langgraph langchain_openai langgraph_sdk langgraph-prebuilt
```

```python
import os, getpass

def _set_env(var: str):
    if not os.environ.get(var):
        os.environ[var] = getpass.getpass(f"{var}: ")

_set_env("OPENAI_API_KEY")
```

```python
from langchain_openai import ChatOpenAI

def multiply(a: int, b: int) -> int:
    """Multiply a and b.

    Args:
        a: first int
        b: second int
    """
    return a * b

# This will be a tool
def add(a: int, b: int) -> int:
    """Adds a and b.

    Args:
        a: first int
        b: second int
    """
    return a + b

def divide(a: int, b: int) -> float:
    """Divide a by b.

    Args:
        a: first int
        b: second int
    """
    return a / b

tools = [add, multiply, divide]
llm = ChatOpenAI(model="gpt-4o")
llm_with_tools = llm.bind_tools(tools)
```

```python
from IPython.display import Image, display

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import MessagesState
from langgraph.graph import START, StateGraph
from langgraph.prebuilt import tools_condition, ToolNode

from langchain_core.messages import HumanMessage, SystemMessage

# System message
sys_msg = SystemMessage(content="You are a helpful assistant tasked with performing arithmetic on a set of inputs.")

# Node
def assistant(state: MessagesState):
   return {"messages": [llm_with_tools.invoke([sys_msg] + state["messages"])]}

# Graph
builder = StateGraph(MessagesState)

# Define nodes: these do the work
builder.add_node("assistant", assistant)
builder.add_node("tools", ToolNode(tools))

# Define edges: these determine the control flow
builder.add_edge(START, "assistant")
builder.add_conditional_edges(
    "assistant",
    # If the latest message (result) from assistant is a tool call -> tools_condition routes to tools
    # If the latest message (result) from assistant is a not a tool call -> tools_condition routes to END
    tools_condition,
)
builder.add_edge("tools", "assistant")

memory = MemorySaver()
graph = builder.compile(interrupt_before=["assistant"], checkpointer=memory)

# Show
display(Image(graph.get_graph(xray=True).draw_mermaid_png()))
```

```python
# Input
initial_input = {"messages": "Multiply 2 and 3"}

# Thread
thread = {"configurable": {"thread_id": "1"}}

# Run the graph until the first interruption
for event in graph.stream(initial_input, thread, stream_mode="values"):
    event['messages'][-1].pretty_print()
```

```python
state = graph.get_state(thread)
state
```

```python
graph.update_state(
    thread,
    {"messages": [HumanMessage(content="No, actually multiply 3 and 3!")]},
)
```

```python
new_state = graph.get_state(thread).values
for m in new_state['messages']:
    m.pretty_print()
```

```python
for event in graph.stream(None, thread, stream_mode="values"):
    event['messages'][-1].pretty_print()
```

```python
for event in graph.stream(None, thread, stream_mode="values"):
    event['messages'][-1].pretty_print()
```

```python
if 'google.colab' in str(get_ipython()):
    raise Exception("Unfortunately LangGraph Studio is currently not supported on Google Colab")
```

```python
# This is the URL of the local development server
from langgraph_sdk import get_client
client = get_client(url="http://127.0.0.1:2024")
```

```python
initial_input = {"messages": "Multiply 2 and 3"}
thread = await client.threads.create()
async for chunk in client.runs.stream(
    thread["thread_id"],
    "agent",
    input=initial_input,
    stream_mode="values",
    interrupt_before=["assistant"],
):
    print(f"Receiving new event of type: {chunk.event}...")
    messages = chunk.data.get('messages', [])
    if messages:
        print(messages[-1])
    print("-" * 50)
```

```python
current_state = await client.threads.get_state(thread['thread_id'])
current_state
```

```python
last_message = current_state['values']['messages'][-1]
last_message
```

```python
last_message['content'] = "No, actually multiply 3 and 3!"
last_message
```

```python
last_message
```

```python
await client.threads.update_state(thread['thread_id'], {"messages": last_message})
```

```python
async for chunk in client.runs.stream(
    thread["thread_id"],
    assistant_id="agent",
    input=None,
    stream_mode="values",
    interrupt_before=["assistant"],
):
    print(f"Receiving new event of type: {chunk.event}...")
    messages = chunk.data.get('messages', [])
    if messages:
        print(messages[-1])
    print("-" * 50)
```

```python
async for chunk in client.runs.stream(
    thread["thread_id"],
    assistant_id="agent",
    input=None,
    stream_mode="values",
    interrupt_before=["assistant"],
):
    print(f"Receiving new event of type: {chunk.event}...")
    messages = chunk.data.get('messages', [])
    if messages:
        print(messages[-1])
    print("-" * 50)
```

```python
# System message
sys_msg = SystemMessage(content="You are a helpful assistant tasked with performing arithmetic on a set of inputs.")

# no-op node that should be interrupted on
def human_feedback(state: MessagesState):
    pass

# Assistant node
def assistant(state: MessagesState):
   return {"messages": [llm_with_tools.invoke([sys_msg] + state["messages"])]}

# Graph
builder = StateGraph(MessagesState)

# Define nodes: these do the work
builder.add_node("assistant", assistant)
builder.add_node("tools", ToolNode(tools))
builder.add_node("human_feedback", human_feedback)

# Define edges: these determine the control flow
builder.add_edge(START, "human_feedback")
builder.add_edge("human_feedback", "assistant")
builder.add_conditional_edges(
    "assistant",
    # If the latest message (result) from assistant is a tool call -> tools_condition routes to tools
    # If the latest message (result) from assistant is a not a tool call -> tools_condition routes to END
    tools_condition,
)
builder.add_edge("tools", "human_feedback")

memory = MemorySaver()
graph = builder.compile(interrupt_before=["human_feedback"], checkpointer=memory)
display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
# Input
initial_input = {"messages": "Multiply 2 and 3"}

# Thread
thread = {"configurable": {"thread_id": "5"}}

# Run the graph until the first interruption
for event in graph.stream(initial_input, thread, stream_mode="values"):
    event["messages"][-1].pretty_print()
    
# Get user input
user_input = input("Tell me how you want to update the state: ")

# We now update the state as if we are the human_feedback node
graph.update_state(thread, {"messages": user_input}, as_node="human_feedback")

# Continue the graph execution
for event in graph.stream(None, thread, stream_mode="values"):
    event["messages"][-1].pretty_print()
```

```python
# Continue the graph execution
for event in graph.stream(None, thread, stream_mode="values"):
    event["messages"][-1].pretty_print()
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Hemos comentado varias motivaciones generales del *human-in-the-loop*: aprobación, depuración, edición. Hemos visto las primeras: cómo usar los puntos de interrupción para detener el grafo y aprobar ciertas acciones como llamadas a herramientas, pero aún no sabemos cómo **editar** realmente el estado del grafo una vez detenido, que es el tercer caso de uso. Lo tratamos aquí. Sabemos que podemos usar puntos de interrupción para la aprobación humana, pero además nos dan la oportunidad de modificar el estado del grafo, porque el grafo está detenido y podemos manipular y obtener el estado como queramos.

Redefinimos nuestro agente (aritmética simple) y ahora añadimos `interrupt_before` en `assistant`: un cambio mínimo respecto a antes. El flujo es el mismo, salvo que interrumpimos antes de ejecutar el asistente. Lo ejecuto: creo un hilo nuevo, paso la entrada «multiply 2 and 3» y vemos que no ocurre nada: entra el mensaje humano, pero nos hemos detenido antes de que el asistente tenga oportunidad de hacer nada. Como mostramos, podemos ejecutar `graph.get_state` pasando el hilo y obtener el estado: un `StateSnapshot` que solo contiene el mensaje humano de entrada. Ahora algo nuevo: podemos aplicar una actualización de estado. Pasamos un mensaje humano que dice «No, actually multiply 3 and 3». Todo lo que llamamos es `graph.update_state`. Miramos el nuevo estado del grafo: ahora tenemos dos mensajes humanos. Recuerda: al actualizar el estado pasamos un mensaje, y se usa el *reducer* ya definido para esa clave `messages` en nuestro grafo; la clave `messages` usa el *reducer* `add_messages`, que añade mensajes a esa clave o canal, salvo que se cumplan ciertas condiciones; por ejemplo, si el `id` del mensaje es idéntico, lo sobrescribe. Aquí simplemente añadimos porque no hemos pasado un `id` de mensaje. Ahora tenemos dos mensajes humanos: «multiply 2 and 3» y «No, actually multiply 3 and 3». Solo hay que pasar `None` para proceder desde nuestro estado actual, aplicado por este hilo. Hacemos `stream` y vemos qué pasa: es correcto; el LLM ve este mensaje actualizado, formula una llamada a herramienta («multiply 3 and 3») y obtenemos la salida del mensaje de herramienta: 9. Para terminar, solo hay que ejecutar esto de nuevo, porque nos hemos detenido otra vez en el nodo asistente (recuerda el `interrupt_before` en el asistente): actualizamos la entrada humana, fuimos al nodo de herramientas, que devolvió la salida al asistente, y nos detuvimos de nuevo. Invocamos el grafo una vez más y obtenemos el mensaje final de IA.

Mostremos brevemente cómo hacerlo en Studio. Empiezo con «multiply 2 and 3». Recuerda que tenemos una interrupción antes del nodo de herramientas, pero lo bueno es que en Studio también puedo añadir manualmente interrupciones en cualquier punto del grafo: añado una antes del nodo asistente. Ahora interrumpimos antes del asistente, y en el código ya habíamos especificado un punto de interrupción antes del nodo de herramientas. Ejecuto y nos hemos detenido. Hago lo mismo que antes: voy a editar y cambio a «multiply 3 and 3». Como he cambiado el estado, solo tengo que **bifurcar** (*fork*) mi hilo. Seguimos teniendo la interrupción anterior antes de ejecutar el nodo de herramientas, pero está bien: nos gusta esta entrada, parece correcta (3 y 3). Continuamos a herramientas; dejamos que el asistente se ejecute porque el nodo de herramientas ha devuelto 9, que creemos correcto; reejecutamos el nodo asistente y: «El resultado de multiplicar 3 por 3 es 9». Es muy fácil añadir manualmente puntos de interrupción en tu grafo en LangGraph Studio. Hemos visto claramente cómo editar el estado del grafo en Studio.

Editemos ahora el estado del grafo mediante la API de LangGraph. Recordemos que bajo Studio está la API de LangGraph y podemos interactuar con ella directamente mediante el SDK; solo hay que pasar la URL de nuestro Studio local. Suministramos el `assistant_id`, creamos un hilo nuevo y hacemos lo mismo que antes: añadimos `interrupt_before` en `assistant`, pasamos la misma entrada (2 y 3) y vemos: nos hemos detenido como se espera antes de llegar al nodo asistente. Y como antes, podemos obtener el estado actual, que contiene solo este mensaje humano, y modificarlo. Tomo el último mensaje del estado (este mensaje humano) y lo modifico: `last_message["content"] = "No, multiply 3 and 3"`. Miramos el último mensaje: ahora dice «No, actually multiply 3 and 3». Como dijimos, esto se aplicará como una actualización de estado dado el *reducer* de mensajes, pero hay un truco interesante: hemos tomado el mensaje existente y solo modificado el contenido, **manteniendo el `id` del mensaje**. Por eso, al actualizar el estado, **sobrescribimos** el valor del mensaje existente, porque hemos suministrado un `id`. Lo ejecutamos: estado actualizado. Probemos a reanudar: pasamos `None` como antes, hacemos streaming de los valores y vemos qué ocurre: procedemos con una llamada a herramienta y obtenemos el resultado de la invocación (9, como se espera). Para terminar, llamamos de nuevo con entrada `None` y ahí está la invocación final del asistente: «El resultado de multiplicar 3 por 3 es 9». Recuerda que nos detuvimos aquí porque añadimos `interrupt_before` en el asistente: el asistente formuló la llamada a herramienta, que fue al nodo de herramientas; este la ejecutó y devolvió 9 al asistente; entonces se detiene de nuevo y retomamos donde lo dejamos para obtener la respuesta final.

Hemos mostrado que puedes crear un punto de interrupción en tu grafo y editar el estado en un punto concreto. Pero quiero mostrar un buen truco: ¿y si queremos obtener explícitamente la entrada del usuario para modificar el estado? Podemos hacerlo fácilmente suministrando lo que llamaremos un **nodo ficticio** (*dummy node*), que básicamente es un nodo sin operación (*no-op*) que aceptará la retroalimentación del usuario y la inyectará en nuestro grafo en un punto concreto. Lo detallo: creamos el mismo agente de antes pero añado un pequeño nodo `human_feedback` antes del asistente. Antes interrumpíamos en el asistente y simplemente editábamos el estado del grafo; ahora añadimos un nodo previo al asistente que permitirá inyectar retroalimentación humana explícitamente, como si ese nodo se estuviera ejecutando. Definimos una entrada inicial («multiply 2 and 3»), creamos un hilo nuevo y ejecutamos el grafo hasta la primera interrupción, que esperamos en ese nodo `human_feedback`. Ahora añado esta entrada: «Tell me how you want to update the state», que pasará el usuario. Llamo a `update_state` como mostramos antes, pero con `as_node="human_feedback"`, que aplica la actualización al estado como si ese nodo `human_feedback` la hubiera realizado. Es muy simple. Lo ejecuto: aquí está el mensaje humano inicial («multiply 2 and 3») que va al nodo `human_feedback`; quiero modificarlo y digo «no, multiply 3 and 3». La llamada a herramienta se modifica en consecuencia y se devuelve el mensaje de herramienta. Hemos vuelto al nodo `human_feedback`; no hay más retroalimentación que quiera añadir, así que no necesito actualizar el estado y simplemente continúo. La IA responde y terminamos.

Es una forma muy buena de inyectar sistemáticamente retroalimentación humana en puntos concretos de tu grafo: creas un nodo ficticio con `interrupt_before` y añades la retroalimentación como si ese nodo se estuviera ejecutando, de forma muy simple con `update_state`: pasas tu `thread_id`, la actualización de estado que quieres, y llamas con `as_node="human_feedback"`, y esa actualización de estado se realiza como si la hiciera ese nodo.

</details>

---

## L4 · Dynamic Breakpoints

**Objetivos**
- Interrumpir desde dentro de un nodo con `NodeInterrupt`.

**Qué dice el vídeo**

La interrupción depende de una condición evaluada en tiempo de ejecución.

**Ideas clave**
- Útil cuando el criterio depende de los datos.

**Código del notebook**

```python
%%capture --no-stderr
%pip install --quiet -U langgraph langchain_openai langgraph_sdk
```

```python
from IPython.display import Image, display

from typing_extensions import TypedDict
from langgraph.checkpoint.memory import MemorySaver
from langgraph.errors import NodeInterrupt
from langgraph.graph import START, END, StateGraph

class State(TypedDict):
    input: str

def step_1(state: State) -> State:
    print("---Step 1---")
    return state

def step_2(state: State) -> State:
    # Let's optionally raise a NodeInterrupt if the length of the input is longer than 5 characters
    if len(state['input']) > 5:
        raise NodeInterrupt(f"Received input that is longer than 5 characters: {state['input']}")
    
    print("---Step 2---")
    return state

def step_3(state: State) -> State:
    print("---Step 3---")
    return state

builder = StateGraph(State)
builder.add_node("step_1", step_1)
builder.add_node("step_2", step_2)
builder.add_node("step_3", step_3)
builder.add_edge(START, "step_1")
builder.add_edge("step_1", "step_2")
builder.add_edge("step_2", "step_3")
builder.add_edge("step_3", END)

# Set up memory
memory = MemorySaver()

# Compile the graph with memory
graph = builder.compile(checkpointer=memory)

# View
display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
initial_input = {"input": "hello world"}
thread_config = {"configurable": {"thread_id": "1"}}

# Run the graph until the first interruption
for event in graph.stream(initial_input, thread_config, stream_mode="values"):
    print(event)
```

```python
state = graph.get_state(thread_config)
print(state.next)
```

```python
print(state.tasks)
```

```python
for event in graph.stream(None, thread_config, stream_mode="values"):
    print(event)
```

```python
state = graph.get_state(thread_config)
print(state.next)
```

```python
graph.update_state(
    thread_config,
    {"input": "hi"},
)
```

```python
for event in graph.stream(None, thread_config, stream_mode="values"):
    print(event)
```

```python
if 'google.colab' in str(get_ipython()):
    raise Exception("Unfortunately LangGraph Studio is currently not supported on Google Colab")
```

```python
from langgraph_sdk import get_client

# This is the URL of the local development server
URL = "http://127.0.0.1:2024"
client = get_client(url=URL)

# Search all hosted graphs
assistants = await client.assistants.search()
```

```python
thread = await client.threads.create()
input_dict = {"input": "hello world"}

async for chunk in client.runs.stream(
    thread["thread_id"],
    assistant_id="dynamic_breakpoints",
    input=input_dict,
    stream_mode="values",):
    
    print(f"Receiving new event of type: {chunk.event}...")
    print(chunk.data)
    print("\n\n")
```

```python
current_state = await client.threads.get_state(thread['thread_id'])
```

```python
current_state['next']
```

```python
await client.threads.update_state(thread['thread_id'], {"input": "hi!"})
```

```python
async for chunk in client.runs.stream(
    thread["thread_id"],
    assistant_id="dynamic_breakpoints",
    input=None,
    stream_mode="values",):
    
    print(f"Receiving new event of type: {chunk.event}...")
    print(chunk.data)
    print("\n\n")
```

```python
current_state = await client.threads.get_state(thread['thread_id'])
current_state
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Los puntos de interrupción (*breakpoints*) permiten al desarrollador fijar nodos concretos en los que el grafo se detendrá. Son muy útiles para la aprobación humana, para depurar y reproducir, y para editar el estado del grafo. Pero ¿qué ocurre si queremos que el grafo pueda interrumpirse a sí mismo? Puedes pensarlo como un punto de interrupción interno, que podría basarse en alguna condición, por ejemplo algo sobre el estado del grafo que lo marque o lo dispare. Podemos llamarlo **punto de interrupción dinámico**. Se logra con `NodeInterrupt`, de lo que hablamos ahora.

Primero defino un grafo muy simple en el que, en el paso 2, lanzo un `NodeInterrupt` según una condición; aquí, basada en la longitud de la entrada. Es un ejemplo muy simple. Construyo el grafo: de nuevo tres pasos, super simple; en cada caso solo imprimo el estado y devuelvo el estado, e imprimo el paso. Lo ejecutamos y vemos que el grafo se detiene en el segundo paso, que nunca llega a imprimirse por este `NodeInterrupt`: la entrada supera los cinco caracteres (pasamos «Hello world»). Convenzámonos de que realmente estamos detenidos: obtenemos el estado pasando la `thread_config`. Vemos que el paso 2 es el siguiente. También podemos mirar las tareas: `state.tasks` nos dice la programación de tareas del grafo y vemos que la interrupción del nodo está registrada aquí, con su mensaje. Intentemos reanudar: ejecutamos y no pasa nada, porque simplemente estamos reejecutando el mismo nodo repetidamente: a menos que el estado haya cambiado, estamos atascados aquí. Hablamos de cómo actualizar el estado, y lo podemos hacer fácilmente con `graph.update_state`, pasando la `thread_config` y un nuevo valor para la entrada: ahora «hi» en lugar de «hello world». El estado ahora es «hi»; intentamos continuar y funciona: pasamos a los pasos 2 y 3 con «hi». Así hemos podido evitar el `NodeInterrupt` del paso 2 porque actualizamos nuestro estado y continuamos el grafo.

Mostremos los puntos de interrupción dinámicos con la API de LangGraph. Tengo este grafo simple `dynamic_breakpoints`, definido arriba, ejecutándose en Studio, y puedo conectarme mediante el SDK. Aquí está la URL, miro la lista de mis grafos y ahí está `dynamic_breakpoints`. Me conecto, creo un hilo nuevo, especifico una entrada como arriba («Hello world»), especifico `dynamic_breakpoints` y hago streaming de las salidas. Si miramos el estado actual con `threads.get_state`, vemos que estamos atascados en el paso 2, como antes, y el mensaje de `NodeInterrupt` está registrado. Miramos cuál es el siguiente nodo: de nuevo, el paso 2. Probemos a actualizar el estado como se comentó: pasamos un `thread_id` y un estado actualizado «hi», lo ejecutamos y continuamos pasando `None` otra vez. Hemos actualizado el estado y lo pasamos mediante el `thread_id`. Procedemos y obtenemos el estado actual para ver dónde estamos: estamos en el paso 4, así que terminamos.

</details>

---

## L5 · Time Travel

**Objetivos**
- Reproducir (replay) y bifurcar (fork) checkpoints.

**Qué dice el vídeo**

Se navega por el historial de estados, se reproduce desde un checkpoint y se bifurca con un estado modificado.

**Ideas clave**
- Replay repite; fork crea una nueva rama.

**Código del notebook**

```python
%%capture --no-stderr
%pip install --quiet -U langgraph langchain_openai langgraph_sdk langgraph-prebuilt
```

```python
import os, getpass

def _set_env(var: str):
    if not os.environ.get(var):
        os.environ[var] = getpass.getpass(f"{var}: ")

_set_env("OPENAI_API_KEY")
```

```python
from langchain_openai import ChatOpenAI

def multiply(a: int, b: int) -> int:
    """Multiply a and b.

    Args:
        a: first int
        b: second int
    """
    return a * b

# This will be a tool
def add(a: int, b: int) -> int:
    """Adds a and b.

    Args:
        a: first int
        b: second int
    """
    return a + b

def divide(a: int, b: int) -> float:
    """Divide a by b.

    Args:
        a: first int
        b: second int
    """
    return a / b

tools = [add, multiply, divide]
llm = ChatOpenAI(model="gpt-4o")
llm_with_tools = llm.bind_tools(tools)
```

```python
from IPython.display import Image, display

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import MessagesState
from langgraph.graph import START, END, StateGraph
from langgraph.prebuilt import tools_condition, ToolNode

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

# System message
sys_msg = SystemMessage(content="You are a helpful assistant tasked with performing arithmetic on a set of inputs.")

# Node
def assistant(state: MessagesState):
   return {"messages": [llm_with_tools.invoke([sys_msg] + state["messages"])]}

# Graph
builder = StateGraph(MessagesState)

# Define nodes: these do the work
builder.add_node("assistant", assistant)
builder.add_node("tools", ToolNode(tools))

# Define edges: these determine the control flow
builder.add_edge(START, "assistant")
builder.add_conditional_edges(
    "assistant",
    # If the latest message (result) from assistant is a tool call -> tools_condition routes to tools
    # If the latest message (result) from assistant is a not a tool call -> tools_condition routes to END
    tools_condition,
)
builder.add_edge("tools", "assistant")

memory = MemorySaver()
graph = builder.compile(checkpointer=MemorySaver())

# Show
display(Image(graph.get_graph(xray=True).draw_mermaid_png()))
```

```python
# Input
initial_input = {"messages": HumanMessage(content="Multiply 2 and 3")}

# Thread
thread = {"configurable": {"thread_id": "1"}}

# Run the graph until the first interruption
for event in graph.stream(initial_input, thread, stream_mode="values"):
    event['messages'][-1].pretty_print()
```

```python
graph.get_state({'configurable': {'thread_id': '1'}})
```

```python
all_states = [s for s in graph.get_state_history(thread)]
```

```python
len(all_states)
```

```python
all_states[-2]
```

```python
to_replay = all_states[-2]
```

```python
to_replay
```

```python
to_replay.values
```

```python
to_replay.next
```

```python
to_replay.config
```

```python
for event in graph.stream(None, to_replay.config, stream_mode="values"):
    event['messages'][-1].pretty_print()
```

```python
to_fork = all_states[-2]
to_fork.values["messages"]
```

```python
to_fork.config
```

```python
fork_config = graph.update_state(
    to_fork.config,
    {"messages": [HumanMessage(content='Multiply 5 and 3', 
                               id=to_fork.values["messages"][0].id)]},
)
```

```python
fork_config
```

```python
all_states = [state for state in graph.get_state_history(thread) ]
all_states[0].values["messages"]
```

```python
graph.get_state({'configurable': {'thread_id': '1'}})
```

```python
for event in graph.stream(None, fork_config, stream_mode="values"):
    event['messages'][-1].pretty_print()
```

```python
graph.get_state({'configurable': {'thread_id': '1'}})
```

```python
if 'google.colab' in str(get_ipython()):
    raise Exception("Unfortunately LangGraph Studio is currently not supported on Google Colab")
```

```python
from langgraph_sdk import get_client
client = get_client(url="http://127.0.0.1:2024")
```

```python
initial_input = {"messages": HumanMessage(content="Multiply 2 and 3")}
thread = await client.threads.create()
async for chunk in client.runs.stream(
    thread["thread_id"],
    assistant_id = "agent",
    input=initial_input,
    stream_mode="updates",
):
    if chunk.data:
        assisant_node = chunk.data.get('assistant', {}).get('messages', [])
        tool_node = chunk.data.get('tools', {}).get('messages', [])
        if assisant_node:
            print("-" * 20+"Assistant Node"+"-" * 20)
            print(assisant_node[-1])
        elif tool_node:
            print("-" * 20+"Tools Node"+"-" * 20)
            print(tool_node[-1])
```

```python
states = await client.threads.get_history(thread['thread_id'])
to_replay = states[-2]
to_replay
```

```python
async for chunk in client.runs.stream(
    thread["thread_id"],
    assistant_id="agent",
    input=None,
    stream_mode="values",
    checkpoint_id=to_replay['checkpoint_id']
):      
    print(f"Receiving new event of type: {chunk.event}...")
    print(chunk.data)
    print("\n\n")
```

```python
async for chunk in client.runs.stream(
    thread["thread_id"],
    assistant_id="agent",
    input=None,
    stream_mode="updates",
    checkpoint_id=to_replay['checkpoint_id']
):
    if chunk.data:
        assisant_node = chunk.data.get('assistant', {}).get('messages', [])
        tool_node = chunk.data.get('tools', {}).get('messages', [])
        if assisant_node:
            print("-" * 20+"Assistant Node"+"-" * 20)
            print(assisant_node[-1])
        elif tool_node:
            print("-" * 20+"Tools Node"+"-" * 20)
            print(tool_node[-1])
```

```python
initial_input = {"messages": HumanMessage(content="Multiply 2 and 3")}
thread = await client.threads.create()
async for chunk in client.runs.stream(
    thread["thread_id"],
    assistant_id="agent",
    input=initial_input,
    stream_mode="updates",
):
    if chunk.data:
        assisant_node = chunk.data.get('assistant', {}).get('messages', [])
        tool_node = chunk.data.get('tools', {}).get('messages', [])
        if assisant_node:
            print("-" * 20+"Assistant Node"+"-" * 20)
            print(assisant_node[-1])
        elif tool_node:
            print("-" * 20+"Tools Node"+"-" * 20)
            print(tool_node[-1])
```

```python
states = await client.threads.get_history(thread['thread_id'])
to_fork = states[-2]
to_fork['values']
```

```python
to_fork['values']['messages'][0]['id']
```

```python
to_fork['next']
```

```python
to_fork['checkpoint_id']
```

```python
forked_input = {"messages": HumanMessage(content="Multiply 3 and 3",
                                         id=to_fork['values']['messages'][0]['id'])}

forked_config = await client.threads.update_state(
    thread["thread_id"],
    forked_input,
    checkpoint_id=to_fork['checkpoint_id']
)
```

```python
forked_config
```

```python
states = await client.threads.get_history(thread['thread_id'])
states[0]
```

```python
async for chunk in client.runs.stream(
    thread["thread_id"],
    assistant_id="agent",
    input=None,
    stream_mode="updates",
    checkpoint_id=forked_config['checkpoint_id']
):
    if chunk.data:
        assisant_node = chunk.data.get('assistant', {}).get('messages', [])
        tool_node = chunk.data.get('tools', {}).get('messages', [])
        if assisant_node:
            print("-" * 20+"Assistant Node"+"-" * 20)
            print(assisant_node[-1])
        elif tool_node:
            print("-" * 20+"Tools Node"+"-" * 20)
            print(tool_node[-1])
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Hemos hablado de varias motivaciones del *human-in-the-loop*. Una es la aprobación, donde puedes interrumpir el grafo y aprobar ciertos nodos. Otra es la edición, donde puedes editar manualmente el estado del grafo. Ahora hablemos de cómo LangGraph admite la depuración mediante la visualización, la reproducción (*replay*) e incluso la bifurcación (*fork*) de estados anteriores. En conjunto se llama **viaje en el tiempo** (*time travel*).

Construimos de nuevo nuestro agente: tres herramientas distintas, con las que ya hemos trabajado. Un agente clásico simple de estilo ReAct. Lo ejecutamos con esta entrada básica, «multiply 2 and 3», con un nuevo `thread_id`. Ahora tenemos el estado final de nuestro agente, que contiene el mensaje humano, la respuesta de IA, el mensaje de herramienta y la respuesta final de IA. Si llamamos a `graph.get_state` pasando el `thread_id`, vemos un objeto `StateSnapshot`: el checkpoint en el estado actual del grafo (en nuestro caso, el grafo terminó de ejecutarse). Se imprime el estado completo y, si miras la clave `messages` del `StateSnapshot`, tiene todo el conjunto de mensajes. Pero esta instantánea tiene otras cosas útiles: metadatos y, por ejemplo, el siguiente nodo al que ir (en este caso no habría siguiente nodo porque hemos terminado el grafo), y cosas como `checkpoint_id`. Lo primero a destacar es que `graph.get_state` obtiene el estado del grafo en un punto dado del tiempo y puedes mirarlo. Pero puedes hacer más: puedes usar `get_state_history` para ver el historial de estados en cada paso que dio tu agente. Miramos su longitud: hay cinco pasos. Y miramos el orden: el primer elemento de la lista es simplemente el estado actual, y puedes ir hacia atrás en el tiempo; este era el inicio de nuestro agente, el nodo de inicio, y si miramos más allá, ahí está nuestra entrada humana, etc. Tenemos todo el historial de estados de cada paso de nuestro agente, capturado con `graph.get_state_history`.

Visualicémoslo para construir más intuición. Aquí hay un grafo de juguete de dos nodos: el flujo de control es `START`, nodo 1, nodo 2 y `END`, y voy modificando el estado a medida que avanzo. Tu grafo es el flujo de control que dispusiste con nodos y aristas. Los pasos, técnicamente llamados *super-steps*, son básicamente cada nodo secuencial en su propio paso, que es con lo que hemos trabajado en su mayor parte. La paralelización la presentaremos más adelante; los nodos paralelos también se ejecutan en el mismo paso, pero en este caso los nodos son secuenciales, así que son pasos separados. Los checkpoints envuelven el estado y los metadatos relevantes en cada paso. Estos `StateSnapshot` son los checkpoints, nada más; `StateSnapshot` es simplemente un tipo para checkpoints. Como vimos, al llamar a `graph.get_state` obtenemos el checkpoint actual y más reciente; con `graph.get_state_history` obtenemos la lista de `StateSnapshot` o checkpoints que el grafo ha ejecutado.

Hablemos de la noción de **reproducción** (*replay*). Podemos reproducir nuestro agente desde cualquiera de sus pasos anteriores. Es sencillo. Piensa así: cuando ejecutamos `graph.stream` pasando `None` con un `thread_id`, retoma desde el estado actual de ese hilo, y eso ya lo vimos. ¿Y si pasamos también un `checkpoint_id` junto con el `thread_id`? En ese caso, el grafo arrancará desde un checkpoint concreto. Es una diferencia sutil: si pasas solo un `thread_id`, toma el estado actual del hilo; si pasas un `thread_id` y un `checkpoint_id`, puedes rebobinar a cualquier checkpoint dentro del hilo. Un ejemplo de juguete: si ejecuto `graph.stream` solo con un `thread_id`, toma el `StateSnapshot` más reciente (el azul) y ejecuta desde allí; en este ejemplo, no pasaría nada porque ya terminó. Un punto sutil pero importante: cuando paso un `checkpoint_id` que el grafo ya ejecutó en el pasado, **reproducimos, no reejecutamos**: simplemente reproducimos esos checkpoints, porque el grafo sabe que ya los ha ejecutado. Esto se conoce como *replay*. Si pasáramos el checkpoint rojo, reproduciríamos el grafo de rojo a azul y terminaría.

Probémoslo. En nuestro ejemplo de agente elegimos un checkpoint que queremos mirar: la entrada humana. Podemos ver el estado en esa entrada, el campo `next` (el siguiente nodo al que ir) y la configuración, que contiene el `thread_id` y el `checkpoint_id`. Para reproducir solo hay que pasar eso: `replay.config` contiene nuestro `checkpoint_id` y el `thread_id`, y ejecutamos desde ahí. Es muy rápido porque no reejecutamos nada: simplemente reproducimos exactamente lo que ocurrió desde esa entrada humana. Vemos que fuimos al modelo de IA, que devolvió la llamada a herramienta, al nodo de herramientas, de vuelta a la IA, y terminamos. Un ejemplo simple de reproducción desde un checkpoint especificado en tu historial de estados.

Hablemos ahora de la **bifurcación** (*forking*). Ya hemos ejecutado esto: llamamos a `graph.update_state`, pasas el `thread_id` y el estado con el que quieres actualizar, y creas un nuevo checkpoint, pero lo creas sobre el estado actual: puedes pensar que bifurcas el estado actual y lo añades como un nuevo checkpoint al historial. ¿Y si quiero rebobinar y bifurcar un checkpoint anterior, no solo el actual? Se puede: basta con pasar el `checkpoint_id` en la actualización de estado. En nuestro esquema, volviendo al grafito de dos pasos, digamos que quiero crear una bifurcación desde el primer paso: paso ese `checkpoint_id` y obtengo un checkpoint bifurcado. Ahora algo interesante: si llamo a `graph.stream` con este `checkpoint_id` bifurcado, ¿qué pasa? Esto no se ha ejecutado antes; LangGraph lo sabe y entonces **reejecuta** tu grafo con este checkpoint bifurcado, lo cual tiene todo el sentido. Es algo muy sutil pero importante de entender: reproducir frente a reejecutar. Si paso este `StateSnapshot` rojo, mi grafo sabe que ya lo ejecutó y reproduce. Si paso este `StateSnapshot` morado, el grafo sabe que nunca se ha ejecutado y reejecuta: vuelve a invocar al modelo de chat. Veámoslo.

Bifurquemos el checkpoint que contiene la entrada humana. En nuestro agente tenemos la configuración, con nuestro `thread_id` y nuestro `checkpoint_id`. Llamamos a `update_state` como en el esquema, pasando `to_fork.config`, que solo contiene un `checkpoint_id`. Y algo que quiero explicar con cuidado: pasaremos un mensaje nuevo, «multiply 5 and 3», es decir, sustituimos 2 y 3 por 5 y 3; pero además suministro el `id` de mi mensaje del checkpoint inicial, y eso lo **sobrescribirá**. ¿Por qué? Pensemos con cuidado, es sutil: la clave `messages` usa el *reducer* `add_messages`, que añade nuevos mensajes a una lista. Si no suministrara este `id`, añadiría este mensaje al anterior y tendría un estado actualizado con dos mensajes humanos seguidos. No lo quiero; quiero sobrescribir el existente, y para eso solo hay que pasar el `id`: se sobrescribe y se crea un nuevo checkpoint. Un detalle sutil que conviene recordar al hacer `update_state`: acuérdate de qué clave de estado actualizas y cuál es el *reducer* de esa clave. Aquí el *reducer* es `add_messages`, que añade salvo que suministres el `id`, en cuyo caso sobrescribe. Hacemos la actualización: tenemos una nueva configuración y un nuevo `checkpoint_id` (el último terminaba en 13; este termina en 66). Algo más interesante: miramos nuestros estados; hemos hecho varias actualizaciones, así que ahora hay nueve estados; cuando ejecutamos al principio solo había cinco. Cada vez que llamamos a `update_state` añadimos nuevos checkpoints bifurcados a esta lista en nuestro hilo. En nuestro diagrama, el hilo es una colección de checkpoints; al llamar a `update_state` creamos nuevos checkpoints bifurcados que simplemente se añaden al hilo.

Miramos el estado actual: «multiply 5 and 3», exactamente como se espera de nuestra actualización. Lo confirmamos mirando los mensajes. El estado actual coincide con el primer valor de nuestro historial de estados, así que todo bien. Ahora reejecutamos con nuestra configuración bifurcada, que suministra el `checkpoint_id` que hemos modificado. Comprobamos que funciona: modificamos esa entrada humana (5 y 3), la llamada a herramienta es 5 y 3, la salida es 15. Miramos el estado actual y se ha actualizado con la lista completa de mensajes resultante tras ejecutar el agente. Hemos podido bifurcar un checkpoint especificado y reejecutar nuestro agente con esa bifurcación.

Veamos el viaje en el tiempo con la API de LangGraph. Como dijimos, nuestro agente está desplegado localmente en Studio; tenemos la URL y nos conectamos como se muestra. Hablemos de la reproducción: primero hacemos una ejecución inicial del agente desde cero, con `stream` de `updates`, pasando esta entrada humana. Aquí mi agente se ejecuta por primera vez: entrada humana, llamada a herramienta, el nodo de herramientas responde, de vuelta al asistente, como hemos visto mucho. Ahora quiero reproducir desde un checkpoint de esa ejecución: solo hay que obtener el historial de mi hilo, que da la lista de estados, y elegir un estado a reproducir: la entrada humana, lo único que hay aquí; el siguiente nodo llama al asistente. Reproducimos desde aquí: lo único nuevo es el `checkpoint_id`, que cojo de mi configuración de reproducción; la paso con `None` y empezará a reproducir desde el checkpoint. Recuerda que reproduce porque ya sabe que se ha ejecutado. Uso `stream_mode="values"`, que emite el estado completo en cada paso. Se reemite el estado actual («multiply 2 and 3») y reproducimos lo que hicimos: llamada a herramienta, nodo de herramientas, respuesta final. Lo único nuevo es reproducir desde un checkpoint concreto aplicando el `checkpoint_id`. De igual modo, podemos reproducir haciendo streaming de `updates`, solo con una diferencia estética: solo vemos las actualizaciones del estado (nodo asistente, nodo de herramientas, nodo asistente).

Mostremos la bifurcación. Reejecutamos desde cero con un nuevo `thread_id`: entrada humana, asistente, llamada a herramienta, el nodo de herramientas se ejecuta, de vuelta al asistente. Elijo un checkpoint concreto para bifurcar, igual que antes: la entrada humana «multiply 2 and 3». Aquí está el `id` del mensaje de esta entrada humana, y veremos por qué lo usaremos. Confirmo que el siguiente nodo es el asistente y tengo el `checkpoint_id`. Son todos los materiales necesarios; ahora solo hay que editar el estado. Recuerda: modificamos el estado más reciente en la clave `messages`, que usa el *reducer* `add_messages`, que sobrescribe un mensaje si suministras el `id`. Así que construimos un mensaje nuevo, «multiply 3 and 3», con el `id` de nuestro mensaje existente, y lo sobrescribirá: sobrescribimos 2 y 3 con 3 y 3 porque suministramos el `id`. Llamamos a `update_state` con esta entrada bifurcada, el `checkpoint_id` y el `thread_id`. Tenemos una nueva configuración bifurcada, es decir, un nuevo checkpoint. Si miramos el historial de estados, este nuevo checkpoint se ha añadido: «multiply 3 and 3». Este es nuestro estado actual. Reejecutamos desde este nuevo `checkpoint_id`; como el grafo sabe que aún no se ha ejecutado, **reejecuta** cada nodo de nuestro grafo posterior a este: el siguiente nodo a llamar es el asistente. La llamada a herramienta se ejecuta con estos argumentos bifurcados, el nodo de herramientas la ejecuta y la respuesta final: 3 por 3 es 9. Esto muestra la bifurcación con la API, muy similar en concepto a lo que hicimos antes.

Veamos ahora la bifurcación en Studio. Aquí está nuestro agente, con un hilo nuevo. Lo lanzo: «multiply 2 and 3», como hemos visto mucho. Esa es nuestra primera ejecución. Digamos que quiero explorar el resultado de distintas llamadas a herramienta. Añado una interrupción en mi asistente. Pulso «edit» y puedo modificar la carga útil aquí: 4 y 4. Solo tengo que ejecutar esta bifurcación y se ejecutará desde este estado concreto hacia delante en mi grafo con esta salida actualizada. Ahora voy a mi nodo de herramientas y veo el resultado actualizado, 16; ha vuelto a mi asistente, que he pausado (por eso estamos en pausa). Puedo hacerlo de nuevo: quiero examinar otras llamadas, 8, bifurco otra vez y miro el resultado: 32. Con un grafo simple como este no hay muchos lugares donde quieras bifurcar y explorar trayectorias alternativas: es muy básico, solo itera entre el asistente y las herramientas. Pero si tienes un grafo más complejo con muchos pasos, puede haber muchos puntos donde quieras intervenir y bifurcar el estado para explorar trayectorias alternativas, y es muy fácil de hacer en Studio. De hecho, en cierto modo, usar la interfaz es casi más fácil que usar el SDK, así que a menudo prefiero explorar trayectorias alternativas aquí en Studio en vez de solo con la API. Es bueno saberlo si quieres jugar y explorar trayectorias alternativas: la bifurcación en Studio es una forma muy buena de hacerlo.

</details>

---

## Archivos de Studio del módulo 3

- `module-3/studio/agent.py`

- `module-3/studio/dynamic_breakpoints.py`

- `module-3/studio/langgraph.json`

- `module-3/studio/requirements.txt`

---

## Resumen

| Lección | Idea central |
|---|---|
| L1 | Streaming mejora la UX en agentes lentos. |
| L2 | Los breakpoints requieren checkpointer. |
| L3 | `update_state` crea un nuevo checkpoint. |
| L4 | Útil cuando el criterio depende de los datos. |
| L5 | Replay repite; fork crea una nueva rama. |

## Checklist

- [ ] L1 — Streaming
- [ ] L2 — Breakpoints
- [ ] L3 — Editing State and Human Feedback
- [ ] L4 — Dynamic Breakpoints
- [ ] L5 — Time Travel

## Siguiente

Módulo 4 · Construyendo tu asistente.

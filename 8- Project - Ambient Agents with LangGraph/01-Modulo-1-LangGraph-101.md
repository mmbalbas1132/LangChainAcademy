# Módulo 1 · LangGraph 101

> **Curso:** Project: Ambient Agents with LangGraph (LangChain Academy)
> **Fuentes:** vídeo del módulo, transcripciones oficiales (`Course-Transcripts.txt`), texto "Getting Set Up" y repositorio `langchain-ai/agents-from-scratch`. Página: https://academy.langchain.com/courses/take/ambient-agents
> **Nota de fidelidad:** el código es el del repositorio, **sin modificar**. Los resúmenes salen del vídeo y del código; las transcripciones están traducidas. Los vídeos de introducción de cada módulo y el «Course Overview» no tienen transcripción en el archivo oficial y no se resumen aquí.

## Introducción

Fundamentos para el resto del curso: qué es un agente ambiental, workflows frente a agentes, llamada a herramientas, `StateGraph`, `MessagesState`, `create_react_agent`, persistencia, interrupciones, LangSmith y despliegue local con Studio.

**Lección:** LangGraph 101 (vídeo) + notebook(s) del repo.

**Ideas clave**
- Agente ambiental = escucha eventos, gestiona varios a la vez, trabaja en segundo plano y notifica solo cuando hace falta.
- Workflow (flujo dibujable de antemano, menor latencia/coste) frente a agente (decisiones flexibles en un bucle de herramientas).
- Estado + nodos + aristas; los nodos devuelven actualizaciones del estado, las aristas condicionales devuelven el nombre del siguiente nodo.
- `MessagesState` añade mensajes en vez de sobrescribir; el checkpointer + `thread_id` da persistencia; `interrupt` + `Command(resume=...)` da human-in-the-loop.
- `langgraph dev` levanta Studio y una API local; la persistencia local usa el sistema de archivos.

**API / elementos que aparecen**
- `init_chat_model`, `@tool`, `bind_tools(tool_choice, parallel_tool_calls)`
- `StateGraph`, `add_conditional_edges`, `create_react_agent`
- checkpointer, `get_state`, `interrupt`, `Command(resume=...)`

## Código del notebook (`notebooks/langgraph_101.ipynb`)

```python
from dotenv import load_dotenv
load_dotenv("../.env", override=True)
```

```python
from langchain.chat_models import init_chat_model
llm = init_chat_model("openai:gpt-4.1", temperature=0)
```

```python
result = llm.invoke("What is an agent?")
```

```python
type(result)
```

```python
from rich.markdown import Markdown
Markdown(result.content)
```

```python
from langchain.tools import tool

@tool
def write_email(to: str, subject: str, content: str) -> str:
    """Write and send an email."""
    # Placeholder response - in real app would send email
    return f"Email sent to {to} with subject '{subject}' and content: {content}"
```

```python
type(write_email)
```

```python
write_email.args
```

```python
Markdown(write_email.description)
```

```python
# Connect tools to a chat model
model_with_tools = llm.bind_tools([write_email], tool_choice="any", parallel_tool_calls=False)

# The model will now be able to call tools
output = model_with_tools.invoke("Draft a response to my boss (boss@company.ai) about tomorrow's meeting")
```

```python
type(output)
```

```python
output
```

```python
# Extract tool calls and execute them
args = output.tool_calls[0]['args']
args
```

```python
# Call the tool
result = write_email.invoke(args)
Markdown(result)
```

```python
from typing import TypedDict
from langgraph.graph import StateGraph, START, END

class StateSchema(TypedDict):
    request: str
    email: str

workflow = StateGraph(StateSchema)
```

```python
def write_email_node(state: StateSchema) -> StateSchema:
    # Imperative code that processes the request
    output = model_with_tools.invoke(state["request"])
    args = output.tool_calls[0]['args']
    email = write_email.invoke(args)
    return {"email": email}
```

```python
workflow = StateGraph(StateSchema)
workflow.add_node("write_email_node", write_email_node)
workflow.add_edge(START, "write_email_node")
workflow.add_edge("write_email_node", END)

app = workflow.compile()
```

```python
app.invoke({"request": "Draft a response to my boss (boss@company.ai) about tomorrow's meeting"})
```

```python
from typing import Literal
from langgraph.graph import MessagesState
from email_assistant.utils import show_graph

def call_llm(state: MessagesState) -> MessagesState:
    """Run LLM"""

    output = model_with_tools.invoke(state["messages"])
    return {"messages": [output]}

def run_tool(state: MessagesState):
    """Performs the tool call"""

    result = []
    for tool_call in state["messages"][-1].tool_calls:
        observation = write_email.invoke(tool_call["args"])
        result.append({"role": "tool", "content": observation, "tool_call_id": tool_call["id"]})
    return {"messages": result}

def should_continue(state: MessagesState) -> Literal["run_tool", "__end__"]:
    """Route to tool handler, or end if Done tool called"""
    
    # Get the last message
    messages = state["messages"]
    last_message = messages[-1]
    
    # If the last message is a tool call, check if it's a Done tool call
    if last_message.tool_calls:
        return "run_tool"
    # Otherwise, we stop (reply to the user)
    return END

workflow = StateGraph(MessagesState)
workflow.add_node("call_llm", call_llm)
workflow.add_node("run_tool", run_tool)
workflow.add_edge(START, "call_llm")
workflow.add_conditional_edges("call_llm", should_continue, {"run_tool": "run_tool", END: END})
workflow.add_edge("run_tool", END)

# Run the workflow
app = workflow.compile()
```

```python
show_graph(app)
```

```python
result = app.invoke({"messages": [{"role": "user", "content": "Draft a response to my boss (boss@company.ai) confirming that I want to attend Interrupt!"}]})
for m in result["messages"]:
    m.pretty_print()
```

```python
from langgraph.prebuilt import create_react_agent

agent = create_react_agent(
    model=llm,
    tools=[write_email],
    prompt="Respond to the user's request using the tools provided."  
)

# Run the agent
result = agent.invoke(
    {"messages": [{"role": "user", "content": "Draft a response to my boss (boss@company.ai) confirming that I want to attend Interrupt!"}]}
)

for m in result["messages"]:
    m.pretty_print()
```

```python
from langgraph.checkpoint.memory import InMemorySaver

agent = create_react_agent(
    model=llm,
    tools=[write_email],
    prompt="Respond to the user's request using the tools provided.",
    checkpointer=InMemorySaver()
)

config = {"configurable": {"thread_id": "1"}}
result = agent.invoke({"messages": [{"role": "user", "content": "What are some good practices for writing emails?"}]}, config)
```

```python
# Get the latest state snapshot
config = {"configurable": {"thread_id": "1"}}
state = agent.get_state(config)
for message in state.values['messages']:
    message.pretty_print()
```

```python
# Continue the conversation
result = agent.invoke({"messages": [{"role": "user", "content": "Good, let's use lesson 3 to craft a response to my boss confirming that I want to attend Interrupt"}]}, config)
for m in result['messages']:
    m.pretty_print()
```

```python
# Continue the conversation
result = agent.invoke({"messages": [{"role": "user", "content": "I like this, let's write the email to boss@company.ai"}]}, config)
for m in result['messages']:
    m.pretty_print()
```

```python
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

from langgraph.types import Command, interrupt
from langgraph.checkpoint.memory import InMemorySaver

class State(TypedDict):
    input: str
    user_feedback: str

def step_1(state):
    print("---Step 1---")
    pass

def human_feedback(state):
    print("---human_feedback---")
    feedback = interrupt("Please provide feedback:")
    return {"user_feedback": feedback}

def step_3(state):
    print("---Step 3---")
    pass

builder = StateGraph(State)
builder.add_node("step_1", step_1)
builder.add_node("human_feedback", human_feedback)
builder.add_node("step_3", step_3)
builder.add_edge(START, "step_1")
builder.add_edge("step_1", "human_feedback")
builder.add_edge("human_feedback", "step_3")
builder.add_edge("step_3", END)

# Set up memory
memory = InMemorySaver()

# Add
graph = builder.compile(checkpointer=memory)
```

```python
show_graph(graph)
```

```python
# Input
initial_input = {"input": "hello world"}

# Thread
thread = {"configurable": {"thread_id": "1"}}

# Run the graph until the first interruption
for event in graph.stream(initial_input, thread, stream_mode="updates"):
    print(event)
    print("\n")
```

```python
# Continue the graph execution
for event in graph.stream(
    Command(resume="go to step 3!"),
    thread,
    stream_mode="updates",
):
    print(event)
    print("\n")
```

## Código fuente del repositorio

<details>
<summary><code>src/email_assistant/langgraph_101.py</code></summary>

**`src/email_assistant/langgraph_101.py`**

```python
from typing import Literal
from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langgraph.graph import MessagesState, StateGraph, END, START
from dotenv import load_dotenv
load_dotenv(".env")

@tool
def write_email(to: str, subject: str, content: str) -> str:
    """Write and send an email."""
    # Placeholder response - in real app would send email
    return f"Email sent to {to} with subject '{subject}' and content: {content}"

llm = init_chat_model("openai:gpt-4.1", temperature=0)
model_with_tools = llm.bind_tools([write_email], tool_choice="any")

def call_llm(state: MessagesState) -> MessagesState:
    """Run LLM"""

    output = model_with_tools.invoke(state["messages"])
    return {"messages": [output]}

def run_tool(state: MessagesState) -> MessagesState:
    """Performs the tool call"""

    result = []
    for tool_call in state["messages"][-1].tool_calls:
        observation = write_email.invoke(tool_call["args"])
        result.append({"role": "tool", "content": observation, "tool_call_id": tool_call["id"]})
    return {"messages": result}

def should_continue(state: MessagesState) -> Literal["run_tool", "__end__"]:
    """Route to tool handler, or end if Done tool called"""
    
    # Get the last message
    messages = state["messages"]
    last_message = messages[-1]
    
    # If the last message is a tool call, check if it's a Done tool call
    if last_message.tool_calls:
        return "run_tool"
    # Otherwise, we stop (reply to the user)
    return END

workflow = StateGraph(MessagesState)
workflow.add_node("call_llm", call_llm)
workflow.add_node("run_tool", run_tool)
workflow.add_edge(START, "call_llm")
workflow.add_conditional_edges("call_llm", should_continue, {"run_tool": "run_tool", END: END})
workflow.add_edge("run_tool", END)

app = workflow.compile()
```

</details>

## Transcripción del vídeo

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. «LangGraph Platform» es el nombre antiguo de lo que hoy es LangSmith Deployment.

**Lance:** Te damos la bienvenida a nuestro nuevo curso de LangChain Academy: construir agentes ambientales (*Ambient Agents*) con LangGraph. El chat es un patrón de interacción de usuario familiar para los agentes: el usuario le pide algo a un agente, que puede llamar a varias herramientas y responder con una salida. Pero hay muchas tareas para las que el chat no es del todo apropiado. Por ejemplo, muchos usuarios no quieren decirle a un agente que haga algo; quieren que un agente escuche pasivamente ciertos eventos y responda a ellos automáticamente. Muchas veces no queremos que los agentes gestionen una sola petición a la vez, sino muchos eventos de forma concurrente. A veces queremos que los agentes trabajen en segundo plano y solo nos avisen en momentos concretos: cuando el trabajo está hecho, cuando necesitan que aclaremos algo o cuando quieren notificarnos de algo. Y, por último, en el chat normalmente quieres que el agente trabaje rápido, pero si hace trabajo en segundo plano puede tardar mucho más: el usuario no está esperando, solo recibe una notificación del agente cuando corresponde. Esta colección de atributos es lo que llamamos **agentes ambientales**.

En este curso construiremos un agente ambiental que gestiona el correo electrónico, un gran ejemplo del tipo de tarea que querrás encomendar a agentes así: un agente que puede gestionar eficazmente tu bandeja de entrada. Ingerirá los correos entrantes y realizará acciones como redactar respuestas o programar reuniones. Como son tareas delicadas, mostraremos cómo usar *human in the loop* para aprobar ciertas acciones del agente. E, importante, introduciremos la memoria para que el agente aprenda de nuestro feedback con el tiempo. Al final del curso entenderás todos estos componentes y cómo usarlos de forma general para construir agentes que no solo gestionen correo, sino muchos tipos distintos de tareas.

¿Cómo lo construimos? Tomemos el sistema de correo más simple posible: para cada correo entrante, el asistente produce un correo de respuesta, que puede enviar mediante llamada a herramientas (de lo que hablo en un minuto). Si piensas en el sistema en términos de **agencia frente a predictibilidad** —la agencia es la capacidad del sistema de tomar decisiones distintas y la predictibilidad es lo predecibles que son esas decisiones—, este sería de baja agencia pero alta predictibilidad: siempre llamará a una herramienta para enviar un correo por cada correo entrante. El concepto central que sostiene el sistema, y los agentes en general, es la **llamada a herramientas** (*tool calling*). Imagina que tenemos una API de correo, como la de Gmail; podemos convertirla en una herramienta y enlazarla a un LLM. Al hacerlo, el LLM entiende los argumentos necesarios para llamar a esa herramienta: cuando recibe una petición, razona sobre ella y puede decidir llamar a la herramienta, pero produce una salida estructurada con los argumentos que la herramienta necesita. Después, de forma independiente, la herramienta puede ejecutarse con esos argumentos para, en este caso, enviar un correo.

Un sistema simple que siempre llama a una herramienta de correo es bastante limitado. ¿Y si no queremos responder? Hay muchas formas en que la gente ha encontrado estructurar *workflows* (flujos de trabajo): llamadas a LLM dentro de rutas de código predefinidas que implementan lógica específica. Aquí ponemos un **router** antes de la llamada a la herramienta de enviar correo; el router decide si vamos a enviar el correo. Si decide enviar, pasamos a lo que acabamos de ver: un LLM con acceso a una herramienta de correo y se envía. Con este sistema hemos subido un poco la agencia: ahora puede decidir si responde o no y, por tanto, es algo menos predecible. Llevémoslo más lejos: imagina que en lugar de darle al LLM una sola herramienta, `write_email`, le damos un conjunto de herramientas, y cada vez que llama a una herramienta devolvemos su salida al LLM. Dejamos que el LLM piense en lo que se hizo y decida qué hacer a continuación, y que siga en bucle hasta una condición de terminación. Esto, simplemente, es un **agente**, y como se ha señalado, la agencia es bastante mayor. Una forma de visualizarlo: con el sistema inicial, por cada correo entrante tomaba una única decisión, escribir una respuesta y enviarla; el agente, en cambio, puede elegir cualquier secuencia de llamadas a herramientas con las herramientas a su alcance. Si tuviera tres herramientas —consultar calendario, programar reunión y escribir correo— puede elegir cualquier secuencia según el correo de entrada.

Una pregunta muy importante: cómo pensar en workflows frente a agentes. Una buena heurística: si puedes dibujar fácilmente el flujo de control en una pizarra y es fácil enumerarlo de antemano, un workflow es apropiado, y suele tener menor latencia y coste que un agente. Pero si necesitas una toma de decisiones más flexible y no puedes saber hasta el momento de ejecución —en este caso, hasta recibir un correo— cómo querrás responder en términos de llamadas a herramientas, entonces un agente es más apropiado, y está bien intercambiar mayor razonamiento por mayor latencia y potencialmente mayor coste.

Aquí entra LangGraph: es un framework de componentes de bajo nivel que permite construir y combinar con flexibilidad workflows y agentes. LangGraph se compone de **nodos** y **aristas**: los nodos son simplemente unidades de trabajo, funciones de Python o código TypeScript que controlas explícitamente (escribirás esas funciones, como veremos, y tienes control total de lo que ocurre en el nodo). Las aristas son transiciones entre nodos que dispones de antemano al construir tu workflow o agente, y dictan el flujo de control de la aplicación. Una ventaja de LangGraph es que, al usar componentes de tan bajo nivel —solo nodos y aristas—, puedes construir muchos workflows y agentes distintos con facilidad. Te permite situarte donde quieras en esta curva: puedes construir sistemas puramente agénticos, workflows, o combinar agentes y workflows.

Algo que integramos en LangGraph y que nos parece muy importante, en particular para un agente ambiental, es una **capa de persistencia** que permite *human-in-the-loop* y memoria a largo plazo. En muchos casos es importante que los agentes puedan pausar y esperar feedback humano; eso es lo que nos da la capa de persistencia, que además nos da memoria a largo plazo. La idea central de la persistencia es el **checkpointing**: al disponer tu grafo como un conjunto de nodos, el checkpointer guardará el estado de la aplicación, y si lo pausamos, ese estado está disponible para reanudar más tarde. LangGraph también incluye un entorno de desarrollo interactivo, **LangGraph Studio**, que verás ampliamente a lo largo del curso y que ofrece una rampa de acceso sencilla al despliegue: pasarás con facilidad del código en un notebook a una aplicación desplegable.

Antes de construir nuestro agente quiero asegurarme de que entendemos claramente los fundamentos de LangGraph y cómo funciona con LangChain y LangSmith. Este esquema muestra los tres juntos: **LangChain** aporta muchas integraciones que usaremos, en particular modelos de chat y métodos muy útiles para enlazar herramientas o salidas estructuradas; **LangGraph** lo usaremos para la orquestación de agentes; **LangSmith** para la observabilidad (trazado) y la evaluación. Los tres funcionan muy bien juntos.

Los modelos de chat son la base de las aplicaciones LLM. Suelen accederse mediante una interfaz de chat que toma una lista de mensajes como entrada y devuelve un mensaje como salida. En LangChain la interfaz estándar para modelos de chat es `init_chat_model`, a la que pasas el nombre del proveedor y modelo y los parámetros que quieras. LangChain tiene métodos universales para acceder a los modelos de chat: `invoke` pasa una sola entrada al modelo y devuelve una salida; podemos pasar una cadena y por debajo se convierte en un mensaje de chat. Obtenemos un mensaje de salida con su `content` y su `response_metadata`.

Las **herramientas**, como se dijo, son utilidades que pueden ser llamadas por los modelos de chat. En LangChain se crean fácilmente a partir de funciones de Python con el decorador `@tool`; los argumentos de la herramienta y su descripción se infieren automáticamente y se pasan al modelo, para que sepa qué espera esa herramienta. La interfaz de modelos de chat de LangChain ofrece métodos comunes para trabajar con herramientas, en particular `bind_tools`: pasamos una lista de herramientas y algunos parámetros útiles. El parámetro `tool_choice` fuerza al modelo a llamar a alguna de las herramientas disponibles, así que siempre llamará a una herramienta. `parallel_tool_calls` fuerza al modelo a llamar a una sola herramienta cada vez (a veces los modelos hacen varias llamadas a herramientas a la vez y podemos controlarlo). Definimos el modelo con herramientas y lo invocamos como antes con un mensaje relacionado con su herramienta. La llamada a herramienta contiene los argumentos necesarios para ejecutarla (`to`, `subject`, `content`); podemos pasar esos argumentos directamente a nuestra herramienta `write_email` y ejecutarla. Es un concepto muy importante: puedes enlazar herramientas a LLM; los LLM pueden llamar a herramientas, lo que significa que producen una salida estructurada con los argumentos necesarios para ejecutar la herramienta, y luego la herramienta se ejecuta de forma independiente. Es el componente fundacional para construir agentes, y lo que vemos ilustra el flujo simple de antes: enlazamos una sola herramienta `send_email` a un LLM y lo forzamos a llamarla al responder a correos o peticiones entrantes.

Como se ha comentado, workflows y agentes se extienden de aquí. En el caso de los workflows, podemos incrustar llamadas a LLM en rutas de código predefinidas, como un router antes de nuestro LLM que llama a la herramienta de correo. Los agentes lo extienden un poco más, permitiendo al LLM llamar a herramientas secuencialmente en un bucle. LangGraph está por debajo de cualquier workflow o agente y aporta tres beneficios que recorreremos en código con ejemplos simples. El primero es el **control**: facilita definir o combinar agentes y workflows. El segundo es la **persistencia**: permite persistir el estado de nuestro grafo, lo que habilita memoria y human-in-the-loop. Y el tercero, una rampa de acceso sencilla para probar, depurar y desplegar aplicaciones.

Hablemos primero del control. LangGraph permite definir tus aplicaciones como un grafo con tres cosas importantes que especificar: el **estado** (la información que quieres rastrear durante la aplicación), los **nodos** (cómo quieres actualizar el estado) y las **aristas** (cómo conectas los nodos). Usamos la clase `StateGraph` para inicializar un grafo y le pasamos un objeto de estado, que es básicamente el esquema de la información que queremos rastrear. Hay varias opciones para definir el esquema: los `TypedDict` son rápidos pero no admiten valores por defecto; las `dataclass` son bastante buenas porque sí admiten valores por defecto; Pydantic es algo más lento pero permite validación de tipos. Eliges el esquema apropiado para tu aplicación. En este caso simple usamos un `TypedDict` con dos claves, `request` y `email`, ambas cadenas, e inicializamos el grafo con el esquema.

Tomamos lo que hicimos antes: llamamos a nuestro modelo con herramientas con una petición de entrada, obtenemos los argumentos y llamamos a una herramienta. Podemos ponerlo todo en un nodo del grafo, y verás dos cosas interesantes: una, el nodo recibe nuestro objeto de estado (el diccionario) del que podemos extraer las claves que queramos; dos, devuelve un diccionario, que actualiza nuestro estado. Por defecto, cuando se retorna de un nodo se sobrescribe esa clave del estado, pero al definir el objeto de estado hay formas de personalizarlo para hacer otras cosas, como añadir (*append*), de lo que hablaremos enseguida. En este caso simple, llamamos a nuestro modelo con herramientas, produce una llamada a herramienta, pasamos esos argumentos a la herramienta `write_email`, obtenemos un correo y actualizamos (sobrescribimos) la clave `email` del estado con esa salida. Especificamos el flujo de control añadiendo nodos y aristas: el único nodo `write_email_node`, y dos aristas: de START a ese nodo y de ese nodo a END. Lo compilamos. Entonces podemos ejecutar el grafo llamando a `invoke` y pasando un valor inicial al estado; inicializamos con `request` y vemos la salida de la llamada a herramienta escrita en `email` en el estado, y se devuelve el diccionario de estado.

En el caso anterior usamos aristas simples. También podemos hacer enrutamiento condicional con **aristas condicionales**. Dividamos nuestro grafo en dos nodos: llamar al LLM y ejecutar la herramienta. Añadimos una arista condicional que mira si `call_llm` hizo una llamada a herramienta y, en ese caso, ejecuta la herramienta y, si no, termina. Es algo muy común al construir agentes: usamos el enrutamiento condicional como condición de terminación. Si el agente hace una llamada a herramienta, la ejecutamos; si no, terminamos y salimos del bucle del agente. Verás otra cosa interesante: esta vez inicialicé el grafo con `MessagesState`, un objeto de estado preconstruido de LangGraph con una única clave `messages` que, al actualizarse, simplemente **añade** a la lista de mensajes en lugar de sobrescribir. Es muy útil al construir agentes porque quieres acumular mensajes a lo largo de la trayectoria de llamadas a herramientas. En la arista `should_continue` solo obtenemos el último mensaje de la lista, comprobamos si es una llamada a herramienta y, si lo es, devolvemos el nombre del siguiente nodo, `run_tool`; si no, terminamos. Una diferencia interesante: con las aristas condicionales devuelves el nombre del siguiente nodo que quieres visitar; con los nodos devuelves actualizaciones de tu estado. Compilamos y mostramos el grafo: empezamos, llamamos al modelo y, según haya llamada a herramienta o no, ejecutamos la herramienta o no. Lo probamos: pasamos nuestro mensaje de entrada, el modelo hace una llamada a herramienta, enrutamos al nodo `run_tool` y la herramienta se ejecuta. Con solo estos componentes locales puedes construir muchas cosas.

Como los agentes son tan comunes, tenemos una abstracción preconstruida, `create_react_agent`. A esta abstracción de agente solo le pasamos el modelo, la lista de herramientas y un *system prompt*. Ejecutamos el agente igual que antes, pasando mensajes, y vemos que el modelo hace una llamada a herramienta y se ejecuta. Aquí hay una pequeña diferencia respecto a antes: antes, tras ejecutar la herramienta, terminábamos. Con el agente, como se ha dicho, las llamadas a herramientas se devuelven al LLM: el modelo ve esa llamada a herramienta y nos da una respuesta indicando que se llamó a la herramienta y no hace más llamadas, lo que sale del bucle de llamada a herramientas y el agente termina. Con esto hemos visto los componentes básicos de LangGraph y la abstracción de agente.

Algo muy importante al construir agentes y workflows, como veremos mucho más adelante, es la **persistencia**. Puede ser muy útil permitir que los agentes se pausen durante tareas de larga duración. LangGraph tiene una capa de persistencia integrada para ello, implementada mediante *checkpointers*: tras cada nodo, el checkpointer guarda el estado del grafo, de modo que si pausas tu grafo, el estado queda guardado y disponible para reanudar más tarde. Pasamos un checkpointer a la misma abstracción `create_react_agent` y preguntamos sobre buenas prácticas para escribir correos. Con un checkpointer debo pasar un `thread_id`, que agrupa los checkpoints para poder referenciarlos después. Nuestro agente se ejecutó y podemos obtener el estado actual simplemente pasando el hilo: `agent.get_state(config)` y extraer todos los mensajes del estado; ahora solo vemos nuestra entrada y la respuesta del agente. Sigamos la conversación: reinvocamos el agente y digo «genial, usemos la lección tres, sé conciso, para redactar una respuesta a mi jefe», pasando la `config` que indica el hilo. El agente tiene acceso a los mensajes previos porque están guardados en el hilo y propone un correo. Sigo con el mismo thread ID: «me gusta, adelante, escribe el correo». Ahora llama a la herramienta, se ejecuta y confirma que el correo se envió.

Otra capacidad potente del checkpointing es que podemos **interrumpir** nuestro grafo en puntos muy específicos. Aquí hay un ejemplo de grafo muy simple donde quiero interrumpir en un nodo concreto, `human_feedback`, para recoger feedback del usuario. Solo hay que añadir el objeto `interrupt` al nodo y compilar el grafo con un checkpointer. Vemos el flujo del grafo, creamos un hilo como antes y ejecutamos el grafo, haciendo stream de actualizaciones de cada nodo con `stream_mode="updates"`. Al llegar al nodo de feedback humano, el grafo emite una interrupción con el valor «please provide feedback», exactamente lo que pasamos al objeto `interrupt`. Para reanudar, usamos el objeto `Command` de LangGraph y pasamos el feedback humano que queramos: invocamos el grafo de nuevo con el `Command` y `resume`; podemos pasar simplemente una cadena y el feedback llega a nuestro nodo y se escribe en el estado como `user_feedback`. Lo que pasemos a `resume` en el `Command` tras una interrupción se pasa directamente a nuestro grafo.

Como configuré dos variables de entorno, todo lo que hemos hecho queda registrado en LangSmith y puedo ver las trazas de cualquiera de las ejecuciones anteriores. En el ejemplo del agente vemos los nodos del grafo; al abrir la llamada al modelo vemos las herramientas enlazadas, que llamamos a `write_email`, la lista de mensajes que recibió el LLM y la llamada a herramienta resultante. Luego fuimos al nodo de herramientas, con la invocación y la salida como mensaje de herramienta; y finalmente volvió al agente, con la llamada al modelo sin llamada a herramienta, que responde con un mensaje de IA diciendo que el correo se envió. LangSmith es una forma muy buena de examinar tus trazas y además registra metadatos útiles.

Además de LangSmith, quiero hablar de otra funcionalidad del ecosistema LangChain que permite desplegar agentes o workflows fácilmente: **LangGraph Platform**. Todo lo que hemos hecho en un notebook es genial para pruebas y prototipado rápido, pero ¿y si quiero convertir este código en una aplicación desplegable? Ahí entra LangGraph Platform: facilita pasar de un workflow o agente a un servidor desplegable con una API para interactuar con nuestro grafo. Además, nos da un IDE interactivo, **LangGraph Studio**, muy útil para inspeccionar y depurar el agente. Para usar LangGraph Platform solo necesitamos que el proyecto tenga la estructura mostrada; lo que de verdad importa es `langgraph.json`, un archivo de configuración que verás en la raíz del repositorio y que especifica dependencias, grafos, variables de entorno y otras cosas necesarias para arrancar el servidor LangGraph. Lo principal son los nombres de los grafos y su ruta en el repo. En este directorio hay un archivo `langgraph_101.py` con parte del código que prototipamos en el notebook como grafo desplegable.

Hay varias opciones de despliegue: la más simple y gratuita es el despliegue local, que corre en tu máquina; solo hay que ejecutar `langgraph dev` desde la raíz. Este despliegue sigue teniendo persistencia: los checkpoints se escriben en el sistema de archivos local. También hay varias opciones autoalojadas y despliegues alojados que usan Postgres para la persistencia. Ejecutamos `langgraph dev` desde la raíz del repo: se abre en el navegador LangGraph Studio, donde puedes recorrer los distintos grafos del repo. Hacemos clic en `langgraph101`, uno de los grafos construidos en el notebook; abrimos el panel de entrada, `messages`, pasamos un mensaje, enviamos, y vemos el estado del grafo, con cada nodo y las actualizaciones de estado en ese nodo. También puedes hacer clic en «open run in LangSmith» y ver la traza con la llamada al LLM en el nodo `call_llm` y la ejecución de la herramienta en `run_tool`. Otra cosa: puedes ver la documentación de la API del despliegue local y explorar todos los endpoints disponibles.

Hemos cubierto muchos de los fundamentos necesarios: LangChain y algunas interfaces útiles como `init_chat_model`, herramientas y el uso de modelos de chat; lo básico de LangGraph y agentes frente a workflows; LangSmith, el despliegue de LangGraph y LangGraph Studio; la persistencia y las interrupciones, y la observabilidad con LangSmith. Son los cimientos que necesitarás en el resto del curso.

</details>

---

## Checklist

- [ ] Agente ambiental = escucha eventos, gestiona varios a la vez, trabaja en segundo plano y notifica solo cuando hace falta.
- [ ] Workflow (flujo dibujable de antemano, menor latencia/coste) frente a agente (decisiones flexibles en un bucle de herramientas).
- [ ] Estado + nodos + aristas; los nodos devuelven actualizaciones del estado, las aristas condicionales devuelven el nombre del siguiente nodo.
- [ ] `MessagesState` añade mensajes en vez de sobrescribir; el checkpointer + `thread_id` da persistencia; `interrupt` + `Command(resume=...)` da human-in-the-loop.


## Siguiente

Módulo 2 · Construyendo agentes.

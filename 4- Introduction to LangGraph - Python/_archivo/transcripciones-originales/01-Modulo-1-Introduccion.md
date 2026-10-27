# Módulo 1 · Introducción a LangGraph

> **Curso:** Introduction to LangGraph - Python (LangChain Academy)
> **Fuentes:** vídeos, notebooks del repositorio `langchain-ai/langchain-academy` (carpeta `module-1/`), transcripciones oficiales (`Course-Transcripts.txt`) y página del curso (https://academy.langchain.com/courses/take/intro-to-langgraph).
> **Nota de fidelidad:** el código es el de los notebooks del repositorio, **sin modificar**. Los resúmenes salen de los vídeos y notebooks; las transcripciones están traducidas al español. Si algo no estaba disponible (p. ej. vídeos de introducción sin transcripción) se indica expresamente.

## Introducción

Construcción de un grafo simple, cadena, router, agente ReAct y agente con memoria. 8 lecciones (la última, optativa).

## Índice

| Lección | Tema | Notebook |
|---|---|---|
| L1 | Motivación | — |
| L2 | Simple Graph | `module-1/simple-graph.ipynb` |
| L3 | LangSmith Studio | — |
| L4 | Chain | `module-1/chain.ipynb` |
| L5 | Router | `module-1/router.ipynb` |
| L6 | Agent | `module-1/agent.ipynb` |
| L7 | Agent with Memory | `module-1/agent-memory.ipynb` |
| L8 | [Opcional] Introducción al despliegue | `module-1/deployment.ipynb` |

---

## L1 · Motivación

**Objetivos**
- Entender por qué LangGraph y cuál es la hoja de ruta del curso.

**Qué dice el vídeo**

Lance motiva LangGraph: un modelo de lenguaje solo es limitado (sin herramientas, contexto externo ni flujos de varios pasos) y presenta la hoja de ruta de los módulos.

**Ideas clave**
- La transcripción detalla la motivación; también existe el PDF oficial de motivación del curso.
- Los agentes necesitan control: LangGraph se centra en agentes controlables.

_Esta lección no tiene notebook propio._

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Te damos la bienvenida al módulo uno. Antes de meternos en el código, quiero dar algunas motivaciones breves para LangGraph y una hoja de ruta del curso, para que sepas qué esperar.

Primero: un modelo de lenguaje solitario es algo limitado. No tiene acceso a herramientas ni a contexto externo como la documentación, y por sí solo no puede ejecutar flujos de varios pasos. Por eso muchas aplicaciones con LLM usan algún tipo de flujo de control con pasos antes y después de las llamadas al LLM: llamadas a herramientas, pasos de recuperación (*retrieval*), etc. Ese flujo de control forma una cadena (*chain*): un conjunto de pasos antes y después de una llamada al LLM. Lo bueno de las cadenas es que son muy fiables: los mismos pasos ocurren cada vez que se invoca la cadena. Pero para ciertos problemas queremos sistemas con LLM que elijan su propio flujo de control: una aplicación que pueda elegir su propio conjunto de pasos según el problema al que se enfrenta. Eso es, en esencia, un agente (una definición sencilla): un flujo de control definido por un LLM. Así, las cadenas son flujos de control fijos, definidos por el desarrollador, y los agentes son flujos de control definidos por el LLM.

Lo interesante es que hay muchos tipos de agentes, y puedes graduar la cantidad de control que das al LLM, de bajo a alto. En el extremo bajo están cosas como los *routers*: un LLM controla un único paso del flujo y puede elegir entre un conjunto reducido de opciones. En este ejemplo de juguete, del paso uno voy al dos o al tres según la decisión del LLM. En el otro extremo puedes tener un agente totalmente autónomo que elige cualquier secuencia de pasos de un conjunto de opciones, o incluso genera sus propios pasos, es decir, autogenera su siguiente movimiento con los recursos disponibles.

Pero hay un inconveniente: retos prácticos. Pensemos en la fiabilidad de la aplicación en el eje Y y en el nivel de control que se da al LLM en el X. Típicamente, a medida que aumentas el control que das al LLM, la fiabilidad cae: pasar de algo simple como un router a un agente totalmente autónomo degrada la fiabilidad. Esta es la motivación de LangGraph: ayudarte a «doblar» esta curva de fiabilidad, permitiéndote construir agentes que mantengan la fiabilidad incluso cuando amplías el nivel de control que das al LLM o agente. Es una frase sencilla que conviene tener en mente: por qué LangGraph y qué intentas conseguir con él.

Algunas intuiciones: en muchas aplicaciones queremos combinar la intuición del desarrollador con el control del LLM, así que puedes especificar fácilmente ciertos pasos que siempre quieres fijos (empiezas el flujo, vas al paso uno, terminas en el paso dos siempre) pero también puedes intercalar LLM en puntos arbitrarios, convirtiéndolo en un agente y dándole control arbitrario sobre el flujo. Todo esto se expresa como grafos. Los grafos contienen nodos (los pasos de tu aplicación: una llamada a herramienta, un paso de recuperación…) y aristas (*edges*), que son la conectividad entre nodos; hay mucha flexibilidad para disponerlos, y lo veremos en detalle durante el curso.

LangGraph tiene varios pilares para lograr este objetivo: persistencia, *streaming*, *human-in-the-loop* y muchas funciones avanzadas de controlabilidad. Estos pilares serán los cimientos de los módulos del curso, y los veremos en detalle; en un momento te doy la hoja de ruta. También quiero mencionar que LangGraph viene con un IDE, un entorno visual para depurar y visualizar los agentes que construyes; lo usaremos bastante y verás que es una herramienta muy útil de depuración y observabilidad.

LangGraph encaja muy bien con LangChain, otra biblioteca de código abierto con muchas integraciones (de LLM, de almacenes vectoriales, etc.). Solemos usar componentes de LangChain dentro de los flujos de LangGraph. Tomemos un ejemplo simple de arriba: una aplicación de juguete de RAG (generación aumentada por recuperación), con un paso de recuperación desde un almacén vectorial y un paso de LLM que toma los documentos recuperados y responde una pregunta. El almacén vectorial podría usar uno de LangChain (no tiene por qué) y el nodo LLM podría usar una integración de LangChain, pero no es obligatorio. **No tienes que usar LangChain con LangGraph.** LangChain te da una interfaz común con un conjunto común de métodos para invocar LLM, lo que es cómodo porque permite cambiar el modelo con facilidad. Ambos funcionan muy bien juntos y destacaremos LangChain de forma incidental, pero no es obligatorio.

Veamos qué haremos. **Módulo uno:** sentamos las bases; presentamos LangGraph Studio y las abstracciones centrales de LangGraph, y construiremos dos arquitecturas de agente interesantes: un router y un agente genérico con llamada a herramientas (verás pequeños diagramas de Studio). Al final del módulo uno habrás construido dos arquitecturas de agente, habrás levantado Studio y sabrás lo básico de LangGraph. **Módulo dos:** pasamos a la memoria; construiremos un chatbot con memoria capaz de sostener conversaciones largas, mostrando cómo usar persistencia y memoria con LangGraph. **Módulo tres:** *human-in-the-loop*: cómo intercalar al humano para aprobaciones o para editar el estado en nuestros agentes de LangGraph; ampliaremos el agente del módulo uno con *human-in-the-loop* antes de la llamada a la herramienta, y se introduce el *streaming*. **Módulo cuatro:** reúne todo en un asistente de investigación bastante complejo y personalizable; usará *human-in-the-loop*, funciones de paralelización como MapReduce, *streaming*, memoria y persistencia. Será un agente interesante y complejo que podrás personalizar fácilmente para tus propios usos.

Los módulos uno a tres sientan las bases (arquitecturas de router y agente con herramientas en el uno; un chatbot con memoria en el dos; un agente genérico con herramientas y *human-in-the-loop* en el tres). Si eres un usuario más avanzado, puedes ir más rápido y saltar al módulo cuatro, donde se junta todo; si quieres asegurarte de entender los fundamentos, dedica más tiempo a los módulos uno a tres. Ahora, vamos al código.

</details>

---

## L2 · Simple Graph

**Objetivos**
- Construir un grafo mínimo con `StateGraph`: estado, nodos, aristas y aristas condicionales.
- Compilar e invocar el grafo.

**Qué dice el vídeo**

Se construye un grafo simple de tres nodos con una arista condicional, se compila, se visualiza y se invoca.

**Ideas clave**
- Estado = esquema compartido; nodos = funciones Python; aristas = flujo.
- Las aristas condicionales deciden el siguiente nodo.

**Código del notebook**

```python
%%capture --no-stderr
%pip install --quiet -U langgraph
```

```python
from typing_extensions import TypedDict

class State(TypedDict):
    graph_state: str
```

```python
def node_1(state):
    print("---Node 1---")
    return {"graph_state": state['graph_state'] +" I am"}

def node_2(state):
    print("---Node 2---")
    return {"graph_state": state['graph_state'] +" happy!"}

def node_3(state):
    print("---Node 3---")
    return {"graph_state": state['graph_state'] +" sad!"}
```

```python
import random
from typing import Literal

def decide_mood(state) -> Literal["node_2", "node_3"]:
    
    # Often, we will use state to decide on the next node to visit
    user_input = state['graph_state'] 
    
    # Here, let's just do a 50 / 50 split between nodes 2, 3
    if random.random() < 0.5:

        # 50% of the time, we return Node 2
        return "node_2"
    
    # 50% of the time, we return Node 3
    return "node_3"
```

```python
from IPython.display import Image, display
from langgraph.graph import StateGraph, START, END

# Build graph
builder = StateGraph(State)
builder.add_node("node_1", node_1)
builder.add_node("node_2", node_2)
builder.add_node("node_3", node_3)

# Logic
builder.add_edge(START, "node_1")
builder.add_conditional_edges("node_1", decide_mood)
builder.add_edge("node_2", END)
builder.add_edge("node_3", END)

# Add
graph = builder.compile()

# View
display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
graph.invoke({"graph_state" : "Hi, this is Lance."})
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Construyamos un grafo simple para presentar los componentes centrales de LangGraph. Definiremos tres nodos (nodo 1, 2 y 3) y luego el final. La conexión (arista) entre `START` y el nodo 1 es lo que llamamos una arista normal: al iniciar el grafo vamos siempre primero al nodo 1. La conexión del nodo 1 con el 2 o el 3 es interesante: es una ramificación y la llamamos arista condicional, es decir, según una condición que definimos elegimos el nodo 2 o el nodo 3. Finalmente vamos del 2 o del 3 al final (`END`). Es un grafo simple, una buena forma de motivar los componentes centrales.

Primero instalamos LangGraph con pip. Recordemos que hay que definir el estado (*state*): el objeto que se pasa entre los nodos y aristas del grafo. En este caso lo definimos como un diccionario simple con una clave, `graph_state`. A continuación definimos los nodos: tres nodos, cada uno recibe el estado (un diccionario), extrae el valor de la clave `graph_state` (una cadena) y lo sobrescribe con algo nuevo. En el nodo 1 añadimos «I am» al valor actual y lo escribimos en el estado; el nodo 2 hace lo mismo añadiendo «happy», y el nodo 3 añadiendo «sad». Resumiendo: un estado (diccionario con una clave `graph_state`) y nodos que son funciones Python que reciben el estado y sobrescriben el valor de `graph_state`.

Las aristas conectan los nodos. Hemos hablado de las normales; ahora de las condicionales. Aquí implementamos la lógica: queremos una condición que decida cuándo elegir el nodo 2 o el 3. Recibimos el estado del grafo, pero aquí no hacemos nada con él (es un ejemplo de juguete); con probabilidad aproximada 50/50 vamos al 2 o al 3: elegimos un número aleatorio entre 0 y 1; si es menor que 0,5, vamos al 2; si no, al 3. Es una ilustración simple del tipo de lógica que se puede implementar en una arista condicional; en ejemplos más complejos tomarás el estado y razonarás sobre él para decidir adónde ir. Es solo una función: los nodos son funciones, la arista condicional es una función; los nodos actualizan el estado y la arista condicional nos dice a qué nodo ir después.

Lo juntamos en un grafo con la clase `StateGraph`, inicializada con el estado definido arriba (la llamamos `builder`). Primero añadimos los nodos 1, 2 y 3 con sus nombres. Después definimos la lógica: desde `START` (el nodo inicial del grafo) ponemos una arista normal al nodo 1; luego una arista condicional entre el nodo 1 y el 2 o 3, pasando la función `decide_mood` definida arriba (va al nodo 2 el 50 % de las veces y al nodo 3 el otro 50 %); los nodos 2 y 3 van a `END`. Compilamos el grafo (realiza comprobaciones básicas) y podemos visualizarlo: empezamos, vamos al nodo 1, y la línea discontinua indica una arista condicional que va al 2 o al 3 según la regla de `decide_mood`; ambos van al final. La visualización coincide con lo que dibujamos.

Los grafos implementan el protocolo *runnable*, una forma estándar de ejecutar componentes de LangChain (cadenas y también grafos de LangGraph), con algunos métodos estándar muy cómodos; uno es `invoke`. Solo hay que invocar el grafo con un valor inicial para el estado. Como el estado es un diccionario con una clave `graph_state`, lo invocamos con «Hi, this is Lance». El grafo se ejecuta y añade al estado lo que ponen los nodos: el nodo 1 añadió «I am», los nodos 2 o 3 «happy» o «sad». Si lo ejecutamos varias veces vemos valores distintos («I am sad», «I am happy»…) y se imprimen los nodos por los que pasamos: de 1 a 2 (añadió «happy»), de 1 a 3 (añadió «sad»), y así se actualiza el estado.

`invoke` ejecuta todo el grafo de forma síncrona: espera a que cada paso termine antes de pasar al siguiente, y al terminar devuelve el estado del grafo tras ejecutar todos los nodos; aquí, la frase completa: «Hi, this is Lance. I am sad» (si fue del nodo 1 al 3). Estos son los componentes centrales de LangGraph, un grafo muy simple como punto de partida para lo que exploraremos a continuación.

</details>

---

## L3 · LangSmith Studio

**Objetivos**
- Usar Studio para visualizar, ejecutar y depurar grafos.

**Qué dice el vídeo**

Se muestra Studio con `langgraph dev` sobre la carpeta `module-1/studio` (ver archivos al final del módulo).

**Ideas clave**
- Studio ejecuta un servidor local y se conecta a LangSmith.
- Cada grafo se declara en `langgraph.json`.

_Esta lección no tiene notebook propio._

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Ahora quiero mostrar brevemente cómo trabajar con Studio. Quizá ya lo hayas visto si viste el vídeo de configuración básica del módulo cero, pero lo muestro de nuevo por si acaso. La estructura de directorios: cada módulo tiene su carpeta y, dentro, un directorio `studio`. Hasta ahora hemos trabajado con notebooks, pero en `studio` hay un archivo `requirements.txt` con los paquetes que usaremos, varios scripts de Python que indican los grafos con los que trabajamos en Studio, y un archivo `.env` con mis claves de API. Todo esto está encapsulado y podemos cargar este directorio como proyecto en LangGraph Studio. Espero que ya hayas descargado Studio; las instrucciones están en la guía de configuración y en el vídeo de configuración.

Se carga y aparece un agente: es uno de los grafos con los que trabajamos en el módulo uno. Voy a «simple graph», el primer grafo con el que hemos trabajado, y podemos jugar con él. Hay un campo donde introducir valores del estado, igual que hicimos en el notebook, pero aquí es un IDE y puedo interactuar visualmente. Este *thread* (hilo) agrupa distintas invocaciones del grafo; hablaremos mucho más de los hilos más adelante: por ahora piensa en él como la captura del historial de cualquier ejecución del grafo. Añado un estado inicial como en el notebook, pulso enviar y el grafo se ejecuta rápidamente. Vemos qué hizo cada nodo, qué nodo se ejecuta, la entrada… Si quiero crear un hilo nuevo para otra ejecución, lo hago; cambio mi nombre y se ejecuta de nuevo. Esta vez va al nodo 2, porque nuestra arista condicional elige el 2 o el 3 al azar; puedo volver a mis invocaciones anteriores: esta es la que hice antes, que fue al nodo 3. Es una forma muy cómoda de visualizar lo que pasa en tus grafos y de seguir las distintas ejecuciones en los hilos. Hay depuración mucho más avanzada, que no es tan relevante para este grafo simple pero sí para los siguientes.

Esto es una introducción básica a cómo usaremos Studio. Recuerda que en cada módulo habrá un directorio `studio` y, para ejecutar los grafos de ese módulo, solo debes cargar ese directorio en Studio como hicimos, y todo debería funcionar sin más. Recuerda, si miras el README, que tienes que configurar el archivo `.env` en cada uno; es lo único que debes hacer manualmente porque contiene tus claves de API. Asegúrate de hacerlo (también está en el README y es sencillo) y lo demás debería funcionar.

</details>

---

## L4 · Chain

**Objetivos**
- Usar mensajes como estado (`MessagesState`).
- Enlazar herramientas a un modelo de chat.

**Qué dice el vídeo**

Se construye una cadena simple con mensajes, un modelo con herramientas enlazadas y reductores de mensajes.

**Ideas clave**
- `MessagesState` y el reductor `add_messages`.
- El modelo decide llamar a una herramienta; la salida es un `tool_call`.

**Código del notebook**

```python
%%capture --no-stderr
%pip install --quiet -U langchain_openai langchain_core langgraph
```

```python
from pprint import pprint
from langchain_core.messages import AIMessage, HumanMessage

messages = [AIMessage(content=f"So you said you were researching ocean mammals?", name="Model")]
messages.append(HumanMessage(content=f"Yes, that's right.",name="Lance"))
messages.append(AIMessage(content=f"Great, what would you like to learn about.", name="Model"))
messages.append(HumanMessage(content=f"I want to learn about the best place to see Orcas in the US.", name="Lance"))

for m in messages:
    m.pretty_print()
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
llm = ChatOpenAI(model="gpt-4o")
result = llm.invoke(messages)
type(result)
```

```python
result
```

```python
result.response_metadata
```

```python
def multiply(a: int, b: int) -> int:
    """Multiply a and b.

    Args:
        a: first int
        b: second int
    """
    return a * b

llm_with_tools = llm.bind_tools([multiply])
```

```python
tool_call = llm_with_tools.invoke([HumanMessage(content=f"What is 2 multiplied by 3", name="Lance")])
```

```python
tool_call.tool_calls
```

```python
from typing_extensions import TypedDict
from langchain_core.messages import AnyMessage

class MessagesState(TypedDict):
    messages: list[AnyMessage]
```

```python
from typing import Annotated
from langgraph.graph.message import add_messages

class MessagesState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
```

```python
from langgraph.graph import MessagesState

class MessagesState(MessagesState):
    # Add any keys needed beyond messages, which is pre-built 
    pass
```

```python
# Initial state
initial_messages = [AIMessage(content="Hello! How can I assist you?", name="Model"),
                    HumanMessage(content="I'm looking for information on marine biology.", name="Lance")
                   ]

# New message to add
new_message = AIMessage(content="Sure, I can help with that. What specifically are you interested in?", name="Model")

# Test
add_messages(initial_messages , new_message)
```

```python
from IPython.display import Image, display
from langgraph.graph import StateGraph, START, END
    
# Node
def tool_calling_llm(state: MessagesState):
    return {"messages": [llm_with_tools.invoke(state["messages"])]}

# Build graph
builder = StateGraph(MessagesState)
builder.add_node("tool_calling_llm", tool_calling_llm)
builder.add_edge(START, "tool_calling_llm")
builder.add_edge("tool_calling_llm", END)
graph = builder.compile()

# View
display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
messages = graph.invoke({"messages": HumanMessage(content="Hello!")})
for m in messages['messages']:
    m.pretty_print()
```

```python
messages = graph.invoke({"messages": HumanMessage(content="Multiply 2 and 3")})
for m in messages['messages']:
    m.pretty_print()
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Antes construimos un grafo simple con nodos, aristas normales y aristas condicionales. Ahora vamos a construir cadenas (*chains*), que combinan algunos conceptos centrales: mensajes de chat, modelos de chat, enlazar herramientas (*bind tools*) y ejecutar llamadas a herramientas dentro de LangGraph. Primero presentamos algunas de estas ideas por separado.

Primero, los mensajes: los modelos de chat interactúan con mensajes. Un ejemplo simple: creo una lista de mensajes, en este caso una conversación entre una IA y un humano; puedo asignar un nombre a cada mensaje además del contenido, y lo imprimimos. Esta lista de mensajes se puede pasar directamente a un modelo de chat. Compruebo que mi clave de OpenAI está definida, importo `ChatOpenAI`, especifico el modelo (`gpt-4o`) e invoco el LLM con esa lista de mensajes. Obtenemos un mensaje de IA. Veamos el resultado completo: el contenido (una cadena del LLM) y metadatos de la respuesta con información como los tokens del prompt, el nombre del modelo, etc. Hemos visto que podemos definir un modelo de chat, pasarle una lista de mensajes y obtener un mensaje de IA con contenido y metadatos.

Ahora presentamos las herramientas (*tools*), otra forma de usar los modelos de chat. A veces queremos conectar nuestro modelo con una herramienta externa, como una API que requiere una carga útil (*payload*) concreta para ejecutarse. Es bastante fácil. Defino una función `multiply` que recibe `a` y `b`, y solo necesito `llm.bind_tools` pasándole esa función. Ahora tenemos un LLM que conoce esa función y, como se ve en el diagrama, podemos meter lenguaje natural y producir la carga útil necesaria para ejecutar realmente esa herramienta o función. Lo vemos en la práctica: invoco el LLM como antes, ahora con el mensaje «What is 2 multiplied by 3?». No obtenemos contenido en el mensaje de IA, sino una llamada a herramienta (*tool call*), que incluye los argumentos y el nombre de la función o herramienta. Hemos visto cómo usar mensajes como entradas de los modelos de chat y cómo enlazar herramientas a modelos de chat y producir llamadas a herramientas como salidas.

Ahora llevemos estas piezas a LangGraph. La primera idea: ¿cómo usar mensajes como estado del grafo? Es sencillo: definimos la clase `MessagesState`, un `TypedDict` con una clave `messages`, que es una lista de mensajes. Un detalle: recuerda que por defecto en LangGraph sobrescribimos el valor de la clave al actualizar el estado. Aquí no queremos eso; queremos añadir a la lista cada vez, por ejemplo cuando el modelo de chat produce una salida, para conservar el historial completo de la conversación. Esto motiva la idea de las funciones *reducer*. Al definir el estado en LangGraph podemos tener una sola clave `messages` anotada con una función *reducer*, que le indica al grafo que añada a la lista de mensajes cuando recibe un mensaje nuevo. Veremos mucho más sobre los *reducers* después, pero este es un *reducer* integrado muy cómodo que usamos a menudo con mensajes. Es tan común que tenemos nuestro propio `MessagesState`, con la clave `messages` y el *reducer* `add_messages` integrados. Veamos `add_messages` por separado: una lista de mensajes, un mensaje nuevo que queremos añadir, y lo ejecutamos: simplemente añade el mensaje a nuestra lista.

Llevémoslo a un grafo. Definimos `MessagesState`, un único nodo que es nuestra llamada al modelo de chat con herramientas pasándole los mensajes del estado, y construimos el grafo: el estado definido, el nodo (el LLM con herramientas) y las aristas: de `START` al LLM con herramientas, y de este a `END`. Compilamos y lo visualizamos. Invocamos el grafo con dos tipos de entrada. Primero una entrada simple, «hello»: la entrada humana y el mensaje de IA «Hi, how can I assist you?»; responde en lenguaje natural, como se espera. Luego invocamos con un mensaje que debería provocar una llamada a herramienta: la entrada humana y el mensaje de IA es efectivamente una llamada a herramienta, con sus argumentos y el nombre `multiply`. Es igual que lo que vimos en aislamiento, pero ahora ejecutándose como parte de LangGraph.

</details>

---

## L5 · Router

**Objetivos**
- Enrutar según si el modelo llama o no a una herramienta.

**Qué dice el vídeo**

El grafo decide con `tools_condition` entre ejecutar una herramienta o terminar.

**Ideas clave**
- Un router es un grafo con una arista condicional que lee el último mensaje.

**Código del notebook**

```python
%%capture --no-stderr
%pip install --quiet -U langchain_openai langchain_core langgraph langgraph-prebuilt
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

llm = ChatOpenAI(model="gpt-4o")
llm_with_tools = llm.bind_tools([multiply])
```

```python
from IPython.display import Image, display
from langgraph.graph import StateGraph, START, END
from langgraph.graph import MessagesState
from langgraph.prebuilt import ToolNode
from langgraph.prebuilt import tools_condition

# Node
def tool_calling_llm(state: MessagesState):
    return {"messages": [llm_with_tools.invoke(state["messages"])]}

# Build graph
builder = StateGraph(MessagesState)
builder.add_node("tool_calling_llm", tool_calling_llm)
builder.add_node("tools", ToolNode([multiply]))
builder.add_edge(START, "tool_calling_llm")
builder.add_conditional_edges(
    "tool_calling_llm",
    # If the latest message (result) from assistant is a tool call -> tools_condition routes to tools
    # If the latest message (result) from assistant is a not a tool call -> tools_condition routes to END
    tools_condition,
)
builder.add_edge("tools", END)
graph = builder.compile()

# View
display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
from langchain_core.messages import HumanMessage
messages = [HumanMessage(content="Hello, what is 2 multiplied by 2?")]
messages = graph.invoke({"messages": messages})
for m in messages['messages']:
    m.pretty_print()
```

```python
if 'google.colab' in str(get_ipython()):
    raise Exception("Unfortunately LangGraph Studio is currently not supported on Google Colab")
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Construimos un grafo que usa mensajes como estado y un modelo de chat con herramientas enlazadas para hacer una de dos cosas: devolver una llamada a herramienta o devolver una respuesta en lenguaje natural, según la decisión del modelo sobre la entrada. Si la entrada es relevante para la herramienta, devuelve una llamada a herramienta; si no, responde directamente. Puedes verlo como un *router* simple: el modelo de chat enruta entre dos opciones, una respuesta directa o una llamada a herramienta. Es un tipo simple de agente: el LLM dirige el flujo de control de una aplicación, ya sea llamando a una herramienta o respondiendo directamente. Aquí hay un esquema de un router típico, donde un LLM elige uno de dos caminos posibles según la entrada.

Ampliemos un poco lo anterior con dos ideas nuevas. Una: añadimos un nodo que realmente llame a nuestra herramienta, de modo que si el modelo responde con una llamada a herramienta, podemos ejecutarla en un nodo aparte. Y añadimos una arista condicional que mira la salida del modelo de chat y decide enrutar hacia lo que llamamos el nodo de herramientas si es una llamada a herramienta; si no, termina.

Compruebo que la clave de API está definida. Esta es la función que hemos usado como herramienta (`multiply`); uso mi modelo y enlazo la herramienta. Aquí podemos usar componentes integrados de LangGraph: el nodo de herramientas integrado (`ToolNode`). Es el nodo que usaremos para llamar a la herramienta; solo hay que pasarle nuestra función en una lista, y así queda instanciado con esa herramienta y puede ejecutar nuestra función `multiply`. También añadimos `tools_condition` integrada: es una arista condicional que mira la salida del LLM y, si es una llamada a herramienta, enruta al nodo `tools`; si no, termina. Es una arista condicional integrada muy útil que se puede usar con el nodo de herramientas integrado.

Invocamos el router. Una entrada relevante para la herramienta (recordemos que definimos `multiply`): «multiply 3 and 4». Nuestro mensaje entra, el modelo responde con la llamada a herramienta, se enruta al nodo de herramientas como esperamos (la arista condicional ve que es una llamada a herramienta), se ejecuta la herramienta y responde con el mensaje de herramienta. Si la entrada es solo «hello world», vemos el mensaje humano y el modelo responde con una respuesta: «Hello, how can I help you?». No se enruta al nodo de herramientas, solo a `END`. Esto muestra cómo la arista condicional mira la salida de nuestro modelo con herramientas y decide llamar a la herramienta si es una llamada a herramienta, o terminar. Es un router muy básico que usa `tools_condition`, muy útil con modelos que llaman a herramientas.

Mostremos brevemente cómo ejecutar este router en Studio. En mi IDE abro el directorio studio del módulo uno; vemos los scripts de Python de los distintos grafos; abro `router.py`, lo mismo que en el notebook, capturado como script. En `langgraph.json` vemos que el router está definido. En Studio, con este proyecto abierto, voy a `router`. Probamos: «Hi, I'm Lance». No hay llamada a herramienta: respondemos directamente. Creo un hilo nuevo, vuelvo a `router` y pruebo «multiply 2 and 3». Ahora sí hay una llamada a herramienta: vamos al nodo de herramientas. Es una buena forma en que Studio representa las llamadas a herramientas: el nombre de la herramienta que quiere llamar y los argumentos bien formateados. Podemos entrar a ver el resultado; obtenemos un mensaje de herramienta. Es útil mirar estos grafos en Studio e interrogar cómo funcionan; podemos volver al hilo anterior: las salidas directas del LLM se enrutan de forma distinta (directamente a `END`, al usuario) frente a las llamadas a herramienta (al nodo de herramientas y luego al usuario). En este caso, el usuario recibe un mensaje de herramienta.

</details>

---

## L6 · Agent

**Objetivos**
- Convertir el router en un agente ReAct con bucle.

**Qué dice el vídeo**

Se cierra el bucle: tras ejecutar la herramienta se vuelve al modelo (act → observe → reason).

**Ideas clave**
- ReAct: actuar, observar, razonar, en bucle hasta que no haya más llamadas a herramientas.

**Código del notebook**

```python
%%capture --no-stderr
%pip install --quiet -U langchain_openai langchain_core langgraph langgraph-prebuilt
```

```python
import os, getpass

def _set_env(var: str):
    if not os.environ.get(var):
        os.environ[var] = getpass.getpass(f"{var}: ")

_set_env("OPENAI_API_KEY")
```

```python
_set_env("LANGSMITH_API_KEY")
os.environ["LANGSMITH_TRACING"] = "true"
os.environ["LANGSMITH_PROJECT"] = "langchain-academy"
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
    """Divide a and b.

    Args:
        a: first int
        b: second int
    """
    return a / b

tools = [add, multiply, divide]
llm = ChatOpenAI(model="gpt-4o")

# For this ipynb we set parallel tool calling to false as math generally is done sequentially, and this time we have 3 tools that can do math
# the OpenAI model specifically defaults to parallel tool calling for efficiency, see https://python.langchain.com/docs/how_to/tool_calling_parallel/
# play around with it and see how the model behaves with math equations!
llm_with_tools = llm.bind_tools(tools, parallel_tool_calls=False)
```

```python
from langgraph.graph import MessagesState
from langchain_core.messages import HumanMessage, SystemMessage

# System message
sys_msg = SystemMessage(content="You are a helpful assistant tasked with performing arithmetic on a set of inputs.")

# Node
def assistant(state: MessagesState):
   return {"messages": [llm_with_tools.invoke([sys_msg] + state["messages"])]}
```

```python
from langgraph.graph import START, StateGraph
from langgraph.prebuilt import tools_condition
from langgraph.prebuilt import ToolNode
from IPython.display import Image, display

# Graph
builder = StateGraph(MessagesState)

# Define nodes: these do the work
builder.add_node("assistant", assistant)
builder.add_node("tools", ToolNode(tools))

# Define edges: these determine how the control flow moves
builder.add_edge(START, "assistant")
builder.add_conditional_edges(
    "assistant",
    # If the latest message (result) from assistant is a tool call -> tools_condition routes to tools
    # If the latest message (result) from assistant is a not a tool call -> tools_condition routes to END
    tools_condition,
)
builder.add_edge("tools", "assistant")
react_graph = builder.compile()

# Show
display(Image(react_graph.get_graph(xray=True).draw_mermaid_png()))
```

```python
messages = [HumanMessage(content="Add 3 and 4. Multiply the output by 2. Divide the output by 5")]
messages = react_graph.invoke({"messages": messages})
```

```python
for m in messages['messages']:
    m.pretty_print()
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Construimos un router simple. Nuestro modelo de chat decide hacer una llamada a herramienta según la entrada del usuario o simplemente responder en lenguaje natural, y usamos una arista condicional para enrutar entre un nodo que llama a la herramienta o terminar. Esos son los fundamentos de un router. Ahora verás algo interesante: con una modificación simple a este router podemos convertirlo en una de las arquitecturas de agente genéricas más populares.

En el router anterior, invocamos el modelo y, si muestra una herramienta, devolvemos el mensaje de la herramienta al usuario. ¿Y si tomamos ese mensaje de herramienta y lo enviamos de vuelta al modelo? Esa es la idea clave. En el esquema, el router termina o va al nodo de herramientas y devuelve al usuario. ¿Y si tomamos la salida del nodo de herramientas y la devolvemos al modelo en un bucle? Esta es la intuición de una arquitectura muy popular llamada **ReAct**, que tiene tres componentes: **Act** (actuar): dejar que el modelo llame a herramientas, como hemos visto. **Observe** (observar): pasar la salida de la herramienta de vuelta al modelo. Llamas a una herramienta, se la devuelves al modelo y… **Reason** (razonar): dejar que el modelo razone sobre esa salida y decida qué hacer a continuación.

Lo interesante es que el modelo puede seguir llamando a herramientas en bucle hasta que lo considere oportuno o determine que el problema está resuelto, y entonces puede devolver una respuesta en lenguaje natural y terminar. Pero este bucle continúa mientras el modelo siga llamando a herramientas, a menos que añadas otras condiciones; en la práctica se añaden, por ejemplo un límite máximo de recursión. Esta es la intuición de una arquitectura de agente genérica muy popular. Veamos cómo construirla con bastante sencillez.

Configuramos todo como antes y usaremos LangSmith para el trazado, así que compruebo que lo tengo todo definido. Creo tres herramientas y las enlazo a mi modelo, como vimos antes. Establezco un mensaje de sistema: doy a lo que llamo mi agente unas instrucciones generales («eres un asistente útil encargado de aritmética»). El nodo `assistant` invocará al modelo según mi estado (un conjunto de mensajes) y esta instrucción del mensaje de sistema. Construimos el grafo como antes, pero verás que es un poco distinto: antes empezábamos y pasábamos a nuestro modelo de chat, ahora llamado `assistant`. Antes, la arista condicional nos enviaba al nodo de herramientas y luego terminábamos, o bien íbamos directamente al final. Ahora tenemos un enlace desde el nodo de herramientas de vuelta al asistente. Esa es la pieza nueva clave. Lo único que hicimos fue, en el *builder*, añadir una arista desde el nodo de herramientas de vuelta al asistente. Una modificación mínima con implicaciones profundas: ahora se seguirá ejecutando mientras haga llamadas a herramientas.

Probamos nuestro agente pidiéndole que llame a cada herramienta: «suma 3 y 4, multiplica ese resultado por 2, divide ese resultado final entre 5». Vemos la entrada; primero el modelo de chat responde con la llamada a herramienta «add 3 y 4»; el mensaje de herramienta es 7; vuelve al modelo, que razona sobre ello y combina 7 y 2 en la segunda instrucción; el mensaje de herramienta es 14; ese 14 vuelve al modelo, que razona y dice «dividir 14 entre 5». Obtenemos la respuesta final: el resultado tras las operaciones es 2,8. Es un ejemplo simple de tres llamadas secuenciales a herramientas hechas por nuestro agente.

Ahora quiero mostrar cómo ir un poco más allá usando LangSmith. Al inicio del curso ya habrás definido algunas variables, pero las repaso. LangSmith es una plataforma que da acceso a trazabilidad (*tracing*) y evaluación; hay muchas cosas que puedes hacer, pero por ahora aprovechemos la función de trazado. Variables de entorno que ya deberías tener (si no, defínelas): la clave de API de LangChain y, lo más importante ahora, `LANGCHAIN_PROJECT`, que permite registrar en un proyecto concreto; registraré en «langchain-academy». Voy a mi cuenta de LangSmith (inicio sesión con GitHub) y miro las trazas de esta ejecución. Voy a smith.langchain.com, a mi lista de proyectos, y ahí está el proyecto «langchain-academy» porque definí esa variable de entorno; se creó y registró allí las trazas. Abro la traza de la ejecución del agente que acabamos de hacer en el notebook: registra todo lo que ocurrió por debajo. Por ejemplo, puedo hacer clic en la invocación inicial del asistente (es `ChatOpenAI`) y vemos específicamente las funciones llamadas, el prompt (el mensaje de sistema, la entrada humana) y las tres llamadas a función hechas por el asistente, con sus cargas útiles. Vemos que pasamos por `tools_condition` en nuestro agente y que la salida contiene llamadas a herramientas, luego los nodos de herramientas que se ejecutan (`add`, `multiply`, `divide`) según las llamadas pasadas por el LLM. Volvemos al LLM o modelo de chat, pasamos el resultado de esas llamadas y obtenemos entonces nuestra respuesta en lenguaje natural. Esto nos permite ver más a fondo los distintos pasos del proceso, con metadatos útiles como el uso de tokens y la latencia. Volveremos a LangSmith varias veces durante el curso, en particular al usar distintos modelos de chat para examinar las invocaciones y las trazas del grafo. Es un complemento muy bueno de Studio, del que también hablaremos.

</details>

---

## L7 · Agent with Memory

**Objetivos**
- Dar memoria al agente con un checkpointer.

**Qué dice el vídeo**

Se compila el agente con `MemorySaver` y se usan `thread_id` para conservar el estado entre invocaciones.

**Ideas clave**
- Checkpointer + `thread_id` = memoria de la conversación.

**Código del notebook**

```python
%%capture --no-stderr
%pip install --quiet -U langchain_openai langchain_core langgraph langgraph-prebuilt
```

```python
import os, getpass

def _set_env(var: str):
    if not os.environ.get(var):
        os.environ[var] = getpass.getpass(f"{var}: ")

_set_env("OPENAI_API_KEY")
```

```python
_set_env("LANGSMITH_API_KEY")
os.environ["LANGSMITH_TRACING"] = "true"
os.environ["LANGSMITH_PROJECT"] = "langchain-academy"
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
    """Divide a and b.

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
from langgraph.graph import MessagesState
from langchain_core.messages import HumanMessage, SystemMessage

# System message
sys_msg = SystemMessage(content="You are a helpful assistant tasked with performing arithmetic on a set of inputs.")

# Node
def assistant(state: MessagesState):
   return {"messages": [llm_with_tools.invoke([sys_msg] + state["messages"])]}
```

```python
from langgraph.graph import START, StateGraph
from langgraph.prebuilt import tools_condition, ToolNode
from IPython.display import Image, display

# Graph
builder = StateGraph(MessagesState)

# Define nodes: these do the work
builder.add_node("assistant", assistant)
builder.add_node("tools", ToolNode(tools))

# Define edges: these determine how the control flow moves
builder.add_edge(START, "assistant")
builder.add_conditional_edges(
    "assistant",
    # If the latest message (result) from assistant is a tool call -> tools_condition routes to tools
    # If the latest message (result) from assistant is a not a tool call -> tools_condition routes to END
    tools_condition,
)
builder.add_edge("tools", "assistant")
react_graph = builder.compile()

# Show
display(Image(react_graph.get_graph(xray=True).draw_mermaid_png()))
```

```python
messages = [HumanMessage(content="Add 3 and 4.")]
messages = react_graph.invoke({"messages": messages})
for m in messages['messages']:
    m.pretty_print()
```

```python
messages = [HumanMessage(content="Multiply that by 2.")]
messages = react_graph.invoke({"messages": messages})
for m in messages['messages']:
    m.pretty_print()
```

```python
from langgraph.checkpoint.memory import MemorySaver
memory = MemorySaver()
react_graph_memory = builder.compile(checkpointer=memory)
```

```python
# Specify a thread
config = {"configurable": {"thread_id": "1"}}

# Specify an input
messages = [HumanMessage(content="Add 3 and 4.")]

# Run
messages = react_graph_memory.invoke({"messages": messages},config)
for m in messages['messages']:
    m.pretty_print()
```

```python
messages = [HumanMessage(content="Multiply that by 2.")]
messages = react_graph_memory.invoke({"messages": messages}, config)
for m in messages['messages']:
    m.pretty_print()
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** ReAct es una arquitectura de agente de propósito general popular que hace tres cosas: permite al agente **actuar** (en este caso, llamar a herramientas concretas), **observar** (devolver las salidas de las herramientas pasadas a nuestro LLM para que razone sobre ellas) y, como acabamos de decir, **razonar** sobre la salida y decidir qué hacer a continuación: llamar a otra herramienta o terminar. Es una arquitectura de agente genérica clásica y muy popular. Ahora la extiendo de una forma muy simple para introducir la idea de memoria.

Como antes, definimos las claves de API y de nuevo un agente con tres herramientas: `multiply`, `add`, `divide`. Igual que antes configuro mi nodo `assistant`: es nuestro LLM con las herramientas enlazadas, pasamos un mensaje de sistema que le dice que es un asistente de aritmética. Veamos la arquitectura: empezamos, el asistente recibe la entrada del usuario, de forma condicional va al nodo de herramientas si hay llamada a herramienta o termina, y esto se repite en bucle hasta que no se hacen llamadas a herramientas.

Ejecutemos el agente como antes: «suma 3 y 4». Se ejecuta, bien. Ahora digo «multiplica eso por 2». Es una nueva invocación del grafo: paso mi mensaje y vemos algo interesante: al decir «multiplica eso por 2», parece que nuestro agente no sabe qué es «eso». Queremos asociarlo con la salida de la operación inicial (7), pero simplemente hace 2 por 2. ¿Qué ocurre? No conservamos memoria del 7 de la invocación inicial porque el estado es transitorio para una única ejecución del grafo. Fue una ejecución del grafo con un estado que dio como resultado 7. Esta es una segunda ejecución independiente, con un estado nuevo y sin persistencia entre esta ejecución y la otra. Ese es nuestro problema, y podemos resolverlo con persistencia. Esto introduce la idea de memoria.

LangGraph usa *checkpointers* para guardar el estado del grafo después de cada paso, lo que da memoria. Uno de los más fáciles de usar es `MemorySaver`, un almacén clave-valor en memoria; solo hay que importarlo y compilar el grafo con `checkpointer` igual a `MemorySaver`. Veamos un ejemplo de juguete: un flujo de grafo genérico con dos nodos, cada uno es un paso de nuestro grafo. Lo que hacen estos *checkpointers* es guardar el estado del grafo en cada paso como un *checkpoint*. El checkpoint contiene el estado, pero también otras cosas: el siguiente nodo al que ir, algunos metadatos y un identificador de checkpoint (`checkpoint_id`). Lo clave: en cada paso de nuestro grafo, el checkpointer escribe un checkpoint con el estado del grafo en ese punto. Estos checkpoints se pueden asociar entre sí en lo que llamamos un **hilo** (*thread*): una colección de checkpoints.

Todo se junta así: proporciono esta configuración (`configurable`) con un `thread_id`, y la entrada de mensajes como antes; al invocar el grafo, paso mi entrada y esta configuración con un `thread_id`. Como compilé con un checkpointer, todos mis checkpoints con el estado del grafo se escribirán en este `thread_id` común, al que luego puedo hacer referencia. Ejecutemos de nuevo: «suma 3 y 4». Obtenemos 7. Ahora lo nuevo: paso este `thread_id` en la configuración de la segunda invocación y digo «multiplica eso por 2». Como proporcionamos el `thread_id`, pasamos a nuestro agente el estado de ese hilo, que contiene toda esa información, para que continúe. Ejecutamos de nuevo y vemos impreso el estado completo: lo que teníamos antes (sumar 3 y 4 = 7), lo que añadimos ahora («multiplica eso por 2») y se construye sobre el estado existente. Sabe qué es «eso» porque «eso» es 7. Multiplica y obtenemos 14.

Es una muestra muy simple de que puedes compilar tu grafo con un checkpointer, que escribe el estado del grafo en cada paso y nos permite recoger esas instantáneas (*snapshots*) o checkpoints en un hilo, que podemos pasar al grafo en futuras invocaciones para que continúe donde lo dejó. En otras palabras, tiene acceso a todo el estado previo de la primera ejecución. Es un mecanismo muy potente que usaremos en el futuro.

Veamos cómo interactuar con este agente en Studio. De vuelta en mi IDE abro el módulo uno, `studio`, y veo `agent.py`: es el mismo código con el que hemos trabajado. Algo interesante: al compilar el grafo en Studio no necesito proporcionar un checkpointer, porque Studio está respaldado por la API de LangGraph, que toma tu código, lo empaqueta y tiene su propia capa de persistencia (Postgres, aunque no tienes que preocuparte por eso). Está todo hecho por ti. En `langgraph.json` veo `agent`. Cuando abro este proyecto en Studio, esos grafos están disponibles. Estoy en el proyecto con simple graph, router y agent (ya hemos visto los dos primeros). Abro un hilo nuevo, pruebo «multiply 2 and 3». La entrada del usuario, el modelo de chat (mi asistente) formula una llamada a herramienta que indica la herramienta a ejecutar, con argumento 1 y 2, todo derivado de esta entrada en lenguaje natural. Es una forma muy buena de ver cómo funcionan realmente los agentes con herramientas: la entrada en lenguaje natural se convierte en una llamada a herramienta estructurada, que se pasa a este nodo de herramientas (instanciado con mi función `multiply` como en el código), que multiplica los valores y produce un mensaje de herramienta de 6 que vuelve a mi asistente. En el paso final responde en lenguaje natural y va a `END`: el resultado de multiplicar 2 y 3 es 6.

</details>

---

## L8 · [Opcional] Introducción al despliegue

**Objetivos**
- Ver el panorama del despliegue con LangGraph.

**Qué dice el vídeo**

Introducción optativa al despliegue (se profundiza en el módulo 6).

**Ideas clave**
- Los despliegues exponen una API; el módulo 6 lo desarrolla.

**Código del notebook**

```python
%%capture --no-stderr
%pip install --quiet -U langgraph_sdk langchain_core
```

```python
if 'google.colab' in str(get_ipython()):
    raise Exception("Unfortunately LangGraph Studio is currently not supported on Google Colab")
```

```python
from langgraph_sdk import get_client
```

```python
# This is the URL of the local development server
URL = "http://127.0.0.1:2024"
client = get_client(url=URL)

# Search all hosted graphs
assistants = await client.assistants.search()
```

```python
assistants[-3]
```

```python
# We create a thread for tracking the state of our run
thread = await client.threads.create()
```

```python
from langchain_core.messages import HumanMessage

# Input
input = {"messages": [HumanMessage(content="Multiply 3 by 2.")]}

# Stream
async for chunk in client.runs.stream(
        thread['thread_id'],
        "agent",
        input=input,
        stream_mode="values",
    ):
    if chunk.data and chunk.event != "metadata":
        print(chunk.data['messages'][-1])
```

```python
import os, getpass

def _set_env(var: str):
    if not os.environ.get(var):
        os.environ[var] = getpass.getpass(f"{var}: ")

_set_env("LANGSMITH_API_KEY")
```

```python
# Replace this with the URL of your deployed graph
URL = "https://langchain-academy-8011c561878d50b1883f7ed11b32d720.default.us.langgraph.app"
client = get_client(url=URL)

# Search all hosted graphs
assistants = await client.assistants.search()
```

```python
# Select the agent
agent = assistants[0]
```

```python
agent
```

```python
from langchain_core.messages import HumanMessage

# We create a thread for tracking the state of our run
thread = await client.threads.create()

# Input
input = {"messages": [HumanMessage(content="Multiply 3 by 2.")]}

# Stream
async for chunk in client.runs.stream(
        thread['thread_id'],
        "agent",
        input=input,
        stream_mode="values",
    ):
    if chunk.data and chunk.event != "metadata":
        print(chunk.data['messages'][-1])
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Hemos cubierto mucho terreno en este módulo. Hemos construido un agente con memoria que puede actuar (llamar a herramientas), mirar los resultados de esas llamadas y razonar sobre qué hacer después: hacer otra llamada a herramienta o terminar. Y también puede persistir el estado con un checkpointer en memoria. Ahora hablaremos de cómo desplegar esto, una de las grandes preguntas que surgen: puedo construir casi todo en un notebook, pero ¿y luego? ¿Podría ponerlo en producción? ¿Cómo? Primero quiero cubrir algunos conceptos con cuidado, porque son importantes para entender el proceso de despliegue.

Ante todo, **LangGraph**, la biblioteca con la que hemos trabajado, en Python, que permite crear agentes. Luego, la **API de LangGraph**, que empaqueta el código (tu código Python que especifica el grafo) y ofrece algunas cosas adicionales de las que no tienes que preocuparte: una cola de tareas y persistencia. Esa API puede alojarse en **LangGraph Cloud** (lo mostraremos enseguida): es tan fácil como conectar tu repositorio de GitHub. Proporciona monitorización, trazabilidad y documentación para desplegar grafos, y es accesible mediante una URL. Studio, con el que hemos trabajado, usa la API como backend, así que ya hemos estado usando la API sin haberlo explicado explícitamente. Lo bueno es que Studio puede ejecutarse localmente, como hemos hecho, o trabajar con el despliegue en la nube. Y por último, el **SDK de LangGraph**: una biblioteca de Python para interactuar programáticamente con grafos de LangGraph. Da una interfaz consistente para trabajar con estos grafos, estén servidos localmente o en la nube; podemos conectarnos mediante nuestra URL de la nube o la URL proporcionada por LangGraph Studio.

Repasemos para que tenga sentido. Primero, pruebas locales: ya lo hemos hecho con LangGraph Studio, que toma nuestro código (el que mostramos en el IDE), lo empaqueta con la API y tenemos un frontend, este IDE. Hay una URL abajo que nos permite interactuar con nuestra API local mediante el SDK. Desde `langgraph_sdk` importo `get_client`, paso la URL de LangGraph Studio ejecutándose localmente y obtengo una lista de todos los grafos que se ejecutan en local. El segundo parece ser nuestro agente, así que lo especifico. Puedo crear un hilo para gestionar el estado y ejecutarlo como hacía antes en el notebook: especifico una entrada y proporciono mi `thread_id` (este era ese agente, aquí está el `assistant_id`). Se ejecuta como antes.

Ahora, pruebas con la nube. Podemos desplegar en la nube mediante LangSmith, con varios pasos; muestro brevemente los puntos de alto nivel. En LangSmith hay una pestaña de despliegues (*deployments*); pulso «new deployment» y puedo conectar un repositorio de GitHub: estoy en el GitHub de langchain-ai y selecciono un repositorio, le doy un nombre, etc. Ya lo he hecho: tengo un despliegue llamado `langchain-academy`, en ejecución y conectado al repositorio `langchain-academy` con el que hemos trabajado. Nos da una URL, tenemos trazas recientes y algo de monitorización. Es un pequeño despliegue del proyecto con el que hemos trabajado, con el que interactuar de varias formas. Arriba está LangGraph Studio: hago clic y ahí está Studio con nuestro asistente. Probamos «multiply 2 and 3»: se ejecuta, llamada a herramienta, funciona todo. Volvemos a la URL de la API, que copio para mostrar que también podemos usar el SDK.

De vuelta en el notebook, solo necesito asegurarme de que `LANGSMITH_API_KEY` esté definida y proporcionar la URL que acabo de obtener de mi aplicación desplegada: cambio la URL (antes la URL local de Studio, ahora la URL remota de la nube). Vemos nuestros grafos alojados, como antes; comprobamos cuál es el agente (el primero), creamos un hilo como antes y lo ejecutamos. Todo funciona. Muestra en términos muy simples cómo ir de un repositorio de GitHub a un agente de LangGraph desplegado y alojado.

</details>

---

## Archivos de Studio del módulo 1

**`module-1/studio/langgraph.json`**

```json
{
  "dockerfile_lines": [],
  "graphs": {
    "simple_graph": "./simple.py:graph",
    "router": "./router.py:graph",
    "agent": "./agent.py:graph"
  },
  "env": "./.env",
  "python_version": "3.11",
  "dependencies": [
    "."
  ]
}
```

**`module-1/studio/requirements.txt`**

```
langgraph
langgraph-prebuilt
langchain-core>=1.2.28
langchain-community
langchain-openai>=1.1.14
langchain-text-splitters>=1.1.2
langsmith>=0.7.31
aiohttp>=3.13.4
```

**`module-1/studio/simple.py`**

```python
import random 
from typing import Literal
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

# State
class State(TypedDict):
    graph_state: str

# Conditional edge
def decide_mood(state) -> Literal["node_2", "node_3"]:
    
    # Often, we will use state to decide on the next node to visit
    user_input = state['graph_state'] 
    
    # Here, let's just do a 50 / 50 split between nodes 2, 3
    if random.random() < 0.5:

        # 50% of the time, we return Node 2
        return "node_2"
    
    # 50% of the time, we return Node 3
    return "node_3"

# Nodes
def node_1(state):
    print("---Node 1---")
    return {"graph_state":state['graph_state'] +" I am"}

def node_2(state):
    print("---Node 2---")
    return {"graph_state":state['graph_state'] +" happy!"}

def node_3(state):
    print("---Node 3---")
    return {"graph_state":state['graph_state'] +" sad!"}

# Build graph
builder = StateGraph(State)
builder.add_node("node_1", node_1)
builder.add_node("node_2", node_2)
builder.add_node("node_3", node_3)
builder.add_edge(START, "node_1")
builder.add_conditional_edges("node_1", decide_mood)
builder.add_edge("node_2", END)
builder.add_edge("node_3", END)

# Compile graph
graph = builder.compile()
```

**`module-1/studio/router.py`**

```python
from langchain_openai import ChatOpenAI
from langgraph.graph import MessagesState
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition

# Tool
def multiply(a: int, b: int) -> int:
    """Multiplies a and b.

    Args:
        a: first int
        b: second int
    """
    return a * b

# LLM with bound tool
llm = ChatOpenAI(model="gpt-4o")
llm_with_tools = llm.bind_tools([multiply])

# Node
def tool_calling_llm(state: MessagesState):
    return {"messages": [llm_with_tools.invoke(state["messages"])]}

# Build graph
builder = StateGraph(MessagesState)
builder.add_node("tool_calling_llm", tool_calling_llm)
builder.add_node("tools", ToolNode([multiply]))
builder.add_edge(START, "tool_calling_llm")
builder.add_conditional_edges(
    "tool_calling_llm",
    # If the latest message (result) from assistant is a tool call -> tools_condition routes to tools
    # If the latest message (result) from assistant is a not a tool call -> tools_condition routes to END
    tools_condition,
)
builder.add_edge("tools", END)

# Compile graph
graph = builder.compile()
```

**`module-1/studio/agent.py`**

```python
from langchain_core.messages import SystemMessage
from langchain_openai import ChatOpenAI

from langgraph.graph import START, StateGraph, MessagesState
from langgraph.prebuilt import tools_condition, ToolNode

def add(a: int, b: int) -> int:
    """Adds a and b.

    Args:
        a: first int
        b: second int
    """
    return a + b

def multiply(a: int, b: int) -> int:
    """Multiplies a and b.

    Args:
        a: first int
        b: second int
    """
    return a * b

def divide(a: int, b: int) -> float:
    """Divide a and b.

    Args:
        a: first int
        b: second int
    """
    return a / b

tools = [add, multiply, divide]

# Define LLM with bound tools
llm = ChatOpenAI(model="gpt-4o")
llm_with_tools = llm.bind_tools(tools)

# System message
sys_msg = SystemMessage(content="You are a helpful assistant tasked with writing performing arithmetic on a set of inputs.")

# Node
def assistant(state: MessagesState):
   return {"messages": [llm_with_tools.invoke([sys_msg] + state["messages"])]}

# Build graph
builder = StateGraph(MessagesState)
builder.add_node("assistant", assistant)
builder.add_node("tools", ToolNode(tools))
builder.add_edge(START, "assistant")
builder.add_conditional_edges(
    "assistant",
    # If the latest message (result) from assistant is a tool call -> tools_condition routes to tools
    # If the latest message (result) from assistant is a not a tool call -> tools_condition routes to END
    tools_condition,
)
builder.add_edge("tools", "assistant")

# Compile graph
graph = builder.compile()
```

---

## Resumen

| Lección | Idea central |
|---|---|
| L1 | La transcripción detalla la motivación; también existe el PDF oficial de motivación del curso. |
| L2 | Estado = esquema compartido; nodos = funciones Python; aristas = flujo. |
| L3 | Studio ejecuta un servidor local y se conecta a LangSmith. |
| L4 | `MessagesState` y el reductor `add_messages`. |
| L5 | Un router es un grafo con una arista condicional que lee el último mensaje. |
| L6 | ReAct: actuar, observar, razonar, en bucle hasta que no haya más llamadas a herramientas. |
| L7 | Checkpointer + `thread_id` = memoria de la conversación. |
| L8 | Los despliegues exponen una API; el módulo 6 lo desarrolla. |

## Checklist

- [ ] L1 — Motivación
- [ ] L2 — Simple Graph
- [ ] L3 — LangSmith Studio
- [ ] L4 — Chain
- [ ] L5 — Router
- [ ] L6 — Agent
- [ ] L7 — Agent with Memory
- [ ] L8 — [Opcional] Introducción al despliegue

## Siguiente

Módulo 2 · Estado y memoria.

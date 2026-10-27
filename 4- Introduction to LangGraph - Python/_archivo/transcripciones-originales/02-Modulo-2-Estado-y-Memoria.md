# Módulo 2 · Estado y memoria

> **Curso:** Introduction to LangGraph - Python (LangChain Academy)
> **Fuentes:** vídeos, notebooks del repositorio `langchain-ai/langchain-academy` (carpeta `module-2/`), transcripciones oficiales (`Course-Transcripts.txt`) y página del curso (https://academy.langchain.com/courses/take/intro-to-langgraph).
> **Nota de fidelidad:** el código es el de los notebooks del repositorio, **sin modificar**. Los resúmenes salen de los vídeos y notebooks; las transcripciones están traducidas al español. Si algo no estaba disponible (p. ej. vídeos de introducción sin transcripción) se indica expresamente.

## Introducción

Esquemas de estado, reductores, esquemas múltiples, gestión de mensajes y chatbots con resumen y memoria externa. El vídeo de introducción del módulo no tiene transcripción en el archivo oficial.

## Índice

| Lección | Tema | Notebook |
|---|---|---|
| L1 | State Schema | `module-2/state-schema.ipynb` |
| L2 | State Reducers | `module-2/state-reducers.ipynb` |
| L3 | Multiple Schemas | `module-2/multiple-schemas.ipynb` |
| L4 | Trim and Filter Messages | `module-2/trim-filter-messages.ipynb` |
| L5 | Chatbot con resumen de mensajes y memoria | `module-2/chatbot-summarization.ipynb` |
| L6 | Chatbot con resumen y memoria externa | `module-2/chatbot-external-memory.ipynb` |

---

## L1 · State Schema

**Objetivos**
- Definir el estado con `TypedDict`, `dataclass` o Pydantic.

**Qué dice el vídeo**

Se comparan las distintas formas de declarar el esquema de estado y sus diferencias de validación.

**Ideas clave**
- TypedDict: sin validación en ejecución; Pydantic valida.

**Código del notebook**

```python
%%capture --no-stderr
%pip install --quiet -U langgraph
```

```python
from typing_extensions import TypedDict

class TypedDictState(TypedDict):
    foo: str
    bar: str
```

```python
from typing import Literal

class TypedDictState(TypedDict):
    name: str
    mood: Literal["happy","sad"]
```

```python
import random
from IPython.display import Image, display
from langgraph.graph import StateGraph, START, END

def node_1(state):
    print("---Node 1---")
    return {"name": state['name'] + " is ... "}

def node_2(state):
    print("---Node 2---")
    return {"mood": "happy"}

def node_3(state):
    print("---Node 3---")
    return {"mood": "sad"}

def decide_mood(state) -> Literal["node_2", "node_3"]:
        
    # Here, let's just do a 50 / 50 split between nodes 2, 3
    if random.random() < 0.5:

        # 50% of the time, we return Node 2
        return "node_2"
    
    # 50% of the time, we return Node 3
    return "node_3"

# Build graph
builder = StateGraph(TypedDictState)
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
graph.invoke({"name":"Lance"})
```

```python
from dataclasses import dataclass

@dataclass
class DataclassState:
    name: str
    mood: Literal["happy","sad"]
```

```python
def node_1(state):
    print("---Node 1---")
    return {"name": state.name + " is ... "}

# Build graph
builder = StateGraph(DataclassState)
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
graph.invoke(DataclassState(name="Lance",mood="sad"))
```

```python
dataclass_instance = DataclassState(name="Lance", mood="mad")
```

```python
from pydantic import BaseModel, field_validator, ValidationError

class PydanticState(BaseModel):
    name: str
    mood: str # "happy" or "sad" 

    @field_validator('mood')
    @classmethod
    def validate_mood(cls, value):
        # Ensure the mood is either "happy" or "sad"
        if value not in ["happy", "sad"]:
            raise ValueError("Each mood must be either 'happy' or 'sad'")
        return value

try:
    state = PydanticState(name="John Doe", mood="mad")
except ValidationError as e:
    print("Validation Error:", e)
```

```python
# Build graph
builder = StateGraph(PydanticState)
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
graph.invoke(PydanticState(name="Lance",mood="sad"))
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** En el módulo uno sentamos las bases. Construimos un agente con memoria que puede actuar (por ejemplo, usar herramientas), observar la salida de esas llamadas, razonar sobre qué hacer a continuación según esas salidas y persistir el estado para permitir conversaciones largas, e incluso desplegarlo con LangGraph Platform. Ahora vamos a profundizar en el estado y la memoria en este segundo módulo.

Primero hablemos más del esquema del estado (*state schema*). Cuando defines un `StateGraph` en LangGraph, especificas un esquema: la estructura y los tipos de los datos que usará el grafo. Hemos usado sobre todo `TypedDict`, que es muy cómodo y a menudo recomendado. Un `TypedDict` es un diccionario cuyas claves tienen anotaciones de tipo específicas; ten en cuenta que no se imponen en tiempo de ejecución, pero son muy flexibles. Creemos un `TypedDict` de estado con `name` como cadena y `mood` como un `Literal` que debe ser «happy» o «sad». Podemos pasar el estado directamente a `StateGraph`, como vimos antes. Aquí hay un grafo con los nodos 1, 2 y 3 y una regla de decisión `decide_mood`, muy parecido a lo que ya hemos visto: empezamos, vamos al primer nodo y luego al 2 o al 3 según la arista condicional que decide el estado de ánimo. Lo invocamos con un diccionario (porque nuestro estado es un `TypedDict`), con el nombre «Lance», y vemos que Lance está en estado «happy».

Un `TypedDict` no es la única forma de establecer el esquema del grafo. Las *dataclasses* de Python son otra forma de definir datos estructurados y ofrecen una sintaxis bastante concisa. De nuevo `name` cadena y `mood`, como antes. Solo modificamos ligeramente los grafos: en lugar de `state["name"]` para obtenerlo de un diccionario, usamos `state.name` para obtenerlo de una dataclass. Una diferencia mínima en cómo accedemos a los valores. Lo ejecutamos pasando la dataclass y funciona igual que antes.

Un problema tanto de las dataclasses como de los `TypedDict` con los que hemos trabajado es que las anotaciones de tipo no se imponen en tiempo de ejecución, así que potencialmente puedes asignar un valor inválido sin que salte un error. Lo mostramos: definimos la dataclass con `mood` como `Literal` («debería ser happy o sad»), pero le asignamos «mad». No hay error. Eso es un problema; los comprobadores de tipos lo detectarían, pero en tiempo de ejecución no. **Pydantic** es una forma muy buena de tratarlo: proporciona validación de datos y es muy popular. Definimos nuestro estado con Pydantic: `name` es una cadena, `mood` es de nuevo un `Literal`, pero podemos proporcionar un validador sobre `mood` que confirme que es «happy» o «sad»; si no, lanza un error. Intentamos crear un objeto con «John Doe» y mood «mad» y obtenemos el error de validación: solo se permiten estados happy o sad. Podemos suministrarlo a LangGraph como estado; si pasamos un valor inválido para `mood`, obtenemos el error esperado, y «sad» funciona. Pydantic es útil si queremos aplicar validación a cualquiera de las claves del estado.

</details>

---

## L2 · State Reducers

**Objetivos**
- Controlar cómo se actualizan las claves del estado con reductores.

**Qué dice el vídeo**

Se ven `operator.add`, `add_messages`, reductores personalizados y `RemoveMessage` para borrar mensajes.

**Ideas clave**
- Sin reductor, un valor se sobrescribe; con reductor se combina.

**Código del notebook**

```python
%%capture --no-stderr
%pip install --quiet -U langchain_core langgraph
```

```python
from typing_extensions import TypedDict
from IPython.display import Image, display
from langgraph.graph import StateGraph, START, END

class State(TypedDict):
    foo: int

def node_1(state):
    print("---Node 1---")
    return {"foo": state['foo'] + 1}

# Build graph
builder = StateGraph(State)
builder.add_node("node_1", node_1)

# Logic
builder.add_edge(START, "node_1")
builder.add_edge("node_1", END)

# Add
graph = builder.compile()

# View
display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
graph.invoke({"foo" : 1})
```

```python
class State(TypedDict):
    foo: int

def node_1(state):
    print("---Node 1---")
    return {"foo": state['foo'] + 1}

def node_2(state):
    print("---Node 2---")
    return {"foo": state['foo'] + 1}

def node_3(state):
    print("---Node 3---")
    return {"foo": state['foo'] + 1}

# Build graph
builder = StateGraph(State)
builder.add_node("node_1", node_1)
builder.add_node("node_2", node_2)
builder.add_node("node_3", node_3)

# Logic
builder.add_edge(START, "node_1")
builder.add_edge("node_1", "node_2")
builder.add_edge("node_1", "node_3")
builder.add_edge("node_2", END)
builder.add_edge("node_3", END)

# Add
graph = builder.compile()

# View
display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
from langgraph.errors import InvalidUpdateError
try:
    graph.invoke({"foo" : 1})
except InvalidUpdateError as e:
    print(f"InvalidUpdateError occurred: {e}")
```

```python
from operator import add
from typing import Annotated

class State(TypedDict):
    foo: Annotated[list[int], add]

def node_1(state):
    print("---Node 1---")
    return {"foo": [state['foo'][0] + 1]}

# Build graph
builder = StateGraph(State)
builder.add_node("node_1", node_1)

# Logic
builder.add_edge(START, "node_1")
builder.add_edge("node_1", END)

# Add
graph = builder.compile()

# View
display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
graph.invoke({"foo" : [1]})
```

```python
def node_1(state):
    print("---Node 1---")
    return {"foo": [state['foo'][-1] + 1]}

def node_2(state):
    print("---Node 2---")
    return {"foo": [state['foo'][-1] + 1]}

def node_3(state):
    print("---Node 3---")
    return {"foo": [state['foo'][-1] + 1]}

# Build graph
builder = StateGraph(State)
builder.add_node("node_1", node_1)
builder.add_node("node_2", node_2)
builder.add_node("node_3", node_3)

# Logic
builder.add_edge(START, "node_1")
builder.add_edge("node_1", "node_2")
builder.add_edge("node_1", "node_3")
builder.add_edge("node_2", END)
builder.add_edge("node_3", END)

# Add
graph = builder.compile()

# View
display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
graph.invoke({"foo" : [1]})
```

```python
try:
    graph.invoke({"foo" : None})
except TypeError as e:
    print(f"TypeError occurred: {e}")
```

```python
def reduce_list(left: list | None, right: list | None) -> list:
    """Safely combine two lists, handling cases where either or both inputs might be None.

    Args:
        left (list | None): The first list to combine, or None.
        right (list | None): The second list to combine, or None.

    Returns:
        list: A new list containing all elements from both input lists.
               If an input is None, it's treated as an empty list.
    """
    if not left:
        left = []
    if not right:
        right = []
    return left + right

class DefaultState(TypedDict):
    foo: Annotated[list[int], add]

class CustomReducerState(TypedDict):
    foo: Annotated[list[int], reduce_list]
```

```python
def node_1(state):
    print("---Node 1---")
    return {"foo": [2]}

# Build graph
builder = StateGraph(DefaultState)
builder.add_node("node_1", node_1)

# Logic
builder.add_edge(START, "node_1")
builder.add_edge("node_1", END)

# Add
graph = builder.compile()

# View
display(Image(graph.get_graph().draw_mermaid_png()))

try:
    print(graph.invoke({"foo" : None}))
except TypeError as e:
    print(f"TypeError occurred: {e}")
```

```python
# Build graph
builder = StateGraph(CustomReducerState)
builder.add_node("node_1", node_1)

# Logic
builder.add_edge(START, "node_1")
builder.add_edge("node_1", END)

# Add
graph = builder.compile()

# View
display(Image(graph.get_graph().draw_mermaid_png()))

try:
    print(graph.invoke({"foo" : None}))
except TypeError as e:
    print(f"TypeError occurred: {e}")
```

```python
from typing import Annotated
from langgraph.graph import MessagesState
from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages

# Define a custom TypedDict that includes a list of messages with add_messages reducer
class CustomMessagesState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    added_key_1: str
    added_key_2: str
    # etc

# Use MessagesState, which includes the messages key with add_messages reducer
class ExtendedMessagesState(MessagesState):
    # Add any keys needed beyond messages, which is pre-built 
    added_key_1: str
    added_key_2: str
    # etc
```

```python
from langgraph.graph.message import add_messages
from langchain_core.messages import AIMessage, HumanMessage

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
# Initial state
initial_messages = [AIMessage(content="Hello! How can I assist you?", name="Model", id="1"),
                    HumanMessage(content="I'm looking for information on marine biology.", name="Lance", id="2")
                   ]

# New message to add
new_message = HumanMessage(content="I'm looking for information on whales, specifically", name="Lance", id="2")

# Test
add_messages(initial_messages , new_message)
```

```python
from langchain_core.messages import RemoveMessage

# Message list
messages = [AIMessage("Hi.", name="Bot", id="1")]
messages.append(HumanMessage("Hi.", name="Lance", id="2"))
messages.append(AIMessage("So you said you were researching ocean mammals?", name="Bot", id="3"))
messages.append(HumanMessage("Yes, I know about whales. But what others should I learn about?", name="Lance", id="4"))

# Isolate messages to delete
delete_messages = [RemoveMessage(id=m.id) for m in messages[:-2]]
print(delete_messages)
```

```python
add_messages(messages , delete_messages)
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Hemos visto varias formas de definir el esquema de estado de LangGraph: `TypedDict`, objetos Pydantic o *dataclasses*. Ahora vamos a profundizar en los **reducers**, que especifican cómo se realizan las actualizaciones del estado en claves o canales concretos de tu esquema. Empecemos usando `TypedDict` como esquema de estado: un grafo simple con un nodo. Lo invocamos y devuelve `foo` igual a 2 cuando pasamos `foo` igual a 1, porque en nuestro único nodo incrementamos `foo` en uno. Un ejemplo simplísimo. Pensémoslo un poco más: miramos lo que entra y lo que sale, y en el nodo simplemente sobrescribimos el valor de `foo` con `foo + 1`. Es un punto interesante: por defecto, LangGraph no sabe cuál es la forma preferida de actualizar el estado, así que simplemente sobrescribe el valor. El estado final del grafo es 2 porque hemos sobrescrito el 1 con la actualización realizada. Al definir tu esquema, por defecto, cuando haces actualizaciones, sobrescribes el valor previo en esa clave o canal del estado.

Veamos un caso simple de ramificación: `START`, el nodo 1 va al nodo 2 y al nodo 3, y ambos van a `END`. Lo invocamos como antes, y hago algo interesante: intento capturar los errores de actualización inválida si ocurren. Vemos: `InvalidUpdateError` en la clave `foo`: «Can receive only one value per step. Use an Annotated key to handle multiple values». Piensa en lo que ocurre: hablamos antes de los pasos (*steps*). Los nodos 2 y 3 se ejecutan en paralelo, por lo que forman parte del mismo paso. En esos dos nodos actualizo la misma clave de estado `foo`, intentando incrementarla en uno en ambos. Si incremento esa misma clave compartida en ambos sitios a la vez, es ambiguo cuál conservar. Por eso recibimos `InvalidUpdateError`: solo puede recibir una actualización por paso. Si intentas hacer actualizaciones simultáneas de la misma clave en el mismo paso, es ambiguo por defecto porque dos nodos sobrescriben el valor al mismo tiempo.

Aquí entran en juego los *reducers*. Nos dan una forma general de abordar este problema y otros, porque nos permiten especificar cómo realizar las actualizaciones del estado. Al definir el esquema de estado solo hay que suministrar a la clave el tipo `Annotated` e incluir una función *reducer*. Aquí usamos `operator.add` del módulo `operator` integrado de Python; aplicado a listas, realiza la concatenación de listas. Podemos decir que la clave o canal de estado `foo` es una lista de eventos y que concatenaremos valores a ella a medida que avanzamos por el grafo. Probémoslo con un único nodo: tomo lo que hay en `foo`, lo incremento en uno y lo actualizo como una lista nueva. Lo ejecuto y veo `[1, 2]`: no sobrescribo el valor 1 en este nodo, sino que añado un nuevo valor a la lista, el 2. Como la clave `foo` ahora tiene esta función *reducer*, sabe cómo manejar las actualizaciones; como es una lista, añade valores a mi lista. Veamos ahora un grafo de ejemplo con tres nodos y la misma ramificación: no hay problema. Como en cada nodo simplemente añado el valor a la lista `foo`, que tiene una función *reducer* definida aquí, que añade valores a la lista a medida que avanzamos, no hay problema en actualizar simultáneamente en el mismo paso. Así, los *reducers* son extremadamente útiles y críticos en casos con ramificación en que hay que realizar actualizaciones simultáneas del estado en varios nodos dentro de un mismo paso.

Una excepción interesante: ¿qué ocurre si paso `None` a `foo`? Capturo el error y vemos que no se puede concatenar una lista con `NoneType`. Hay casos en que el valor de entrada es inválido para nuestro *reducer* actual. Esto motiva la necesidad de definir a veces *reducers* personalizados para manejar tipos concretos de actualización; aquí, un caso límite con entradas nulas. Podemos definir una función arbitraria que combine listas de forma segura y usarla como *reducer*. Defino la clase `CustomReducerState` para mostrar la que usa nuestro *reducer* personalizado. Con el estado de *reducer* por defecto obtenemos el error de antes; con el estado de *reducer* personalizado funciona: aunque pasemos `None`, lo maneja sin problema y en el nodo añadimos 2 a la lista. Un ejemplo muy simple de cómo usar un *reducer* personalizado para casos interesantes.

En el módulo uno vimos cómo usar `add_messages` para manejar mensajes en el estado, y que `MessagesState` es un atajo útil con la clave `messages` y el *reducer* `add_messages` integrados. Muestro dos ejemplos equivalentes: siempre puedo definir un `MessagesState` personalizado como `TypedDict` con una clave `messages` que es una lista de mensajes y usa el *reducer* `add_messages`, y añadir claves arbitrarias; o bien usar el `MessagesState` integrado que ya trae la clave `messages`, y añadir las claves que quiera. Normalmente usaremos el integrado por brevedad, pero son equivalentes. Hablemos un poco del *reducer* `add_messages`: tengo una lista inicial de mensajes y un mensaje nuevo; llamo a `add_messages(lista_inicial, nuevo_mensaje)` y simplemente lo añade, como se espera.

En LangGraph, al usar mensajes, a cada mensaje se le asigna un `id`, lo que permite hacer cosas interesantes. Una: si proporcionas el `id` de un mensaje y lo pasas al *reducer* `add_messages`, sobrescribirá el valor del mensaje existente con ese mismo `id`. No lo añade a la lista, sino que cambia el valor de ese mensaje humano con ese `id`: un buen truco, la reescritura. La segunda, la eliminación, es algo más sutil pero también muy interesante. Tengo una lista de mensajes, cada uno con un `id`. Para borrar algunos de ellos puedo usar `RemoveMessage`, que se importa de `langchain_core`; iterando por la lista, por ejemplo, para eliminar todos menos los dos más recientes. Lo ejecuto y vemos que ahora tengo dos objetos `RemoveMessage` con `id` especificados; si los paso con el *reducer* `add_messages` junto a la lista inicial de mensajes, borra los dos mensajes por `id` según lo especificado. Es un truco muy bueno para podar y gestionar tu historial de mensajes; veremos cómo usarlo en una sesión futura.

</details>

---

## L3 · Multiple Schemas

**Objetivos**
- Usar esquemas privados, de entrada y de salida.

**Qué dice el vídeo**

Se definen esquemas distintos para entrada/salida y estados privados entre nodos.

**Ideas clave**
- `input_schema` y `output_schema` filtran lo que entra y sale del grafo.

**Código del notebook**

```python
%%capture --no-stderr
%pip install --quiet -U langgraph
```

```python
from typing_extensions import TypedDict
from IPython.display import Image, display
from langgraph.graph import StateGraph, START, END

class OverallState(TypedDict):
    foo: int

class PrivateState(TypedDict):
    baz: int

def node_1(state: OverallState) -> PrivateState:
    print("---Node 1---")
    return {"baz": state['foo'] + 1}

def node_2(state: PrivateState) -> OverallState:
    print("---Node 2---")
    return {"foo": state['baz'] + 1}

# Build graph
builder = StateGraph(OverallState)
builder.add_node("node_1", node_1)
builder.add_node("node_2", node_2)

# Logic
builder.add_edge(START, "node_1")
builder.add_edge("node_1", "node_2")
builder.add_edge("node_2", END)

# Add
graph = builder.compile()

# View
display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
graph.invoke({"foo" : 1})
```

```python
class OverallState(TypedDict):
    question: str
    answer: str
    notes: str

def thinking_node(state: OverallState):
    return {"answer": "bye", "notes": "... his name is Lance"}

def answer_node(state: OverallState):
    return {"answer": "bye Lance"}

graph = StateGraph(OverallState)
graph.add_node("answer_node", answer_node)
graph.add_node("thinking_node", thinking_node)
graph.add_edge(START, "thinking_node")
graph.add_edge("thinking_node", "answer_node")
graph.add_edge("answer_node", END)

graph = graph.compile()

# View
display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
graph.invoke({"question":"hi"})
```

```python
class InputState(TypedDict):
    question: str

class OutputState(TypedDict):
    answer: str

class OverallState(TypedDict):
    question: str
    answer: str
    notes: str

def thinking_node(state: InputState):
    return {"answer": "bye", "notes": "... his is name is Lance"}

def answer_node(state: OverallState) -> OutputState:
    return {"answer": "bye Lance"}

graph = StateGraph(OverallState, input_schema=InputState, output_schema=OutputState)
graph.add_node("answer_node", answer_node)
graph.add_node("thinking_node", thinking_node)
graph.add_edge(START, "thinking_node")
graph.add_edge("thinking_node", "answer_node")
graph.add_edge("answer_node", END)

graph = graph.compile()

# View
display(Image(graph.get_graph().draw_mermaid_png()))

graph.invoke({"question":"hi"})
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Normalmente todos los nodos del grafo se comunican con un único esquema, y un único esquema contiene las claves o canales de entrada y salida del grafo. Pero hay casos en que queremos más control. Considera el caso 1: los nodos internos del grafo pueden pasarse información que no es necesaria en la entrada o la salida del grafo; podría ser comunicación interna entre nodos que no queremos exponer al usuario al final de la operación del grafo. También podemos usar un esquema de entrada y otro de salida distintos: según la aplicación, la entrada puede contener solo una entrada de usuario, mientras que la salida puede contener varios valores que no son relevantes en el momento de la entrada.

Veamos varias formas de personalizar el esquema. Primero el caso del **estado privado** (*private state*): útil para todo lo que se necesita como parte de la lógica de trabajo intermedia del grafo pero que no es relevante para la entrada o salida global. Defino `OverallState` con una clave y `PrivateState` con otra. Mi primer nodo recibe `OverallState`: cuando escribo `state: OverallState`, esta anotación de tipo especifica el esquema del valor de estado, es decir, el esquema de la entrada del nodo. La anotación del tipo de retorno nos dice el estado en el que escribimos: aquí escribimos en `baz` de `PrivateState`. Del mismo modo, el segundo nodo recibe `PrivateState` y escribe en `OverallState`, que sí tiene `foo`. Construimos el grafo: nodo 1, nodo 2, lo invocamos y vemos que `foo` está en la salida. Definimos el `StateGraph` con `OverallState`, que tiene `foo`, por lo que `foo` está presente en la salida; `baz` solo está en `PrivateState`, con el que interactúan los nodos entre sí. El nodo 1 habla con el nodo 2 y usan `PrivateState` para comunicarse, pero `PrivateState` no forma parte de `OverallState`, que se devuelve al usuario al final de la operación del grafo.

Hagámoslo más explícito para tener un esquema de entrada y de salida específicos y distintos en nuestro grafo. Primero defino `OverallState` con `question`, `answer`, `notes`. Tendré dos nodos, `thinking_node` y `answer_node`, ambos usando `OverallState`, y ejecuto el grafo. Al invocarlo, la salida es `OverallState` y contiene estos valores intermedios: la pregunta, la respuesta y algunas notas. Ahora puedo definir un esquema de entrada y de salida específicos para mi grafo. Piensa en estos esquemas de entrada y salida como **filtros** sobre `OverallState` que especifican qué quiero en la entrada y qué quiero en la salida. Aquí está `OverallState`; la entrada solo quiero que contenga `question`; la salida solo quiero que contenga `answer`. Bastante intuitivo: el usuario pasa una pregunta y recibe una respuesta, y todo lo demás queda oculto al usuario en el momento de la respuesta. Defino `thinking_node`, que recibe `InputState` y escribe en `OverallState`; `answer_node` recibe `OverallState`; y aquí proporciono la anotación de tipo, porque al definir el grafo suministro `OverallState` pero indico estos filtros: entrada como `InputState` y salida como `OutputState`. Cuando el grafo termina, este filtro de salida se aplica al estado que se devuelve al usuario; por eso incluyo la anotación de tipo para `OutputState`. Como `OutputState` solo contiene `answer`, solo se devuelve `answer` al usuario. Ejecuto el grafo y vemos que solo se devuelve `answer` por el filtro de salida aplicado sobre `OverallState`. Es un mecanismo muy simple pero útil para restringir lo que está presente en los esquemas de entrada y salida de un grafo, en particular si quieres que sean distintos. Lo usaremos más adelante.

</details>

---

## L4 · Trim and Filter Messages

**Objetivos**
- Recortar y filtrar mensajes para controlar el contexto.

**Qué dice el vídeo**

Se usan `RemoveMessage`, filtrado y `trim_messages`.

**Ideas clave**
- Reducir el historial ahorra tokens y latencia.

**Código del notebook**

```python
%%capture --no-stderr
%pip install --quiet -U langchain_core langgraph langchain_openai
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
from pprint import pprint
from langchain_core.messages import AIMessage, HumanMessage
messages = [AIMessage(f"So you said you were researching ocean mammals?", name="Bot")]
messages.append(HumanMessage(f"Yes, I know about whales. But what others should I learn about?", name="Lance"))

for m in messages:
    m.pretty_print()
```

```python
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(model="gpt-4o")
llm.invoke(messages)
```

```python
from IPython.display import Image, display
from langgraph.graph import MessagesState
from langgraph.graph import StateGraph, START, END

# Node
def chat_model_node(state: MessagesState):
    return {"messages": llm.invoke(state["messages"])}

# Build graph
builder = StateGraph(MessagesState)
builder.add_node("chat_model", chat_model_node)
builder.add_edge(START, "chat_model")
builder.add_edge("chat_model", END)
graph = builder.compile()

# View
display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
output = graph.invoke({'messages': messages})
for m in output['messages']:
    m.pretty_print()
```

```python
from langchain_core.messages import RemoveMessage

# Nodes
def filter_messages(state: MessagesState):
    # Delete all but the 2 most recent messages
    delete_messages = [RemoveMessage(id=m.id) for m in state["messages"][:-2]]
    return {"messages": delete_messages}

def chat_model_node(state: MessagesState):    
    return {"messages": [llm.invoke(state["messages"])]}

# Build graph
builder = StateGraph(MessagesState)
builder.add_node("filter", filter_messages)
builder.add_node("chat_model", chat_model_node)
builder.add_edge(START, "filter")
builder.add_edge("filter", "chat_model")
builder.add_edge("chat_model", END)
graph = builder.compile()

# View
display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
# Message list with a preamble
messages = [AIMessage("Hi.", name="Bot", id="1")]
messages.append(HumanMessage("Hi.", name="Lance", id="2"))
messages.append(AIMessage("So you said you were researching ocean mammals?", name="Bot", id="3"))
messages.append(HumanMessage("Yes, I know about whales. But what others should I learn about?", name="Lance", id="4"))

# Invoke
output = graph.invoke({'messages': messages})
for m in output['messages']:
    m.pretty_print()
```

```python
# Node
def chat_model_node(state: MessagesState):
    return {"messages": [llm.invoke(state["messages"][-1:])]}

# Build graph
builder = StateGraph(MessagesState)
builder.add_node("chat_model", chat_model_node)
builder.add_edge(START, "chat_model")
builder.add_edge("chat_model", END)
graph = builder.compile()

# View
display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
messages.append(output['messages'][-1])
messages.append(HumanMessage(f"Tell me more about Narwhals!", name="Lance"))
```

```python
for m in messages:
    m.pretty_print()
```

```python
# Invoke, using message filtering
output = graph.invoke({'messages': messages})
for m in output['messages']:
    m.pretty_print()
```

```python
from langchain_core.messages import trim_messages

# Node
def chat_model_node(state: MessagesState):
    messages = trim_messages(
            state["messages"],
            max_tokens=100,
            strategy="last",
            token_counter=ChatOpenAI(model="gpt-4o"),
            allow_partial=False,
        )
    return {"messages": [llm.invoke(messages)]}

# Build graph
builder = StateGraph(MessagesState)
builder.add_node("chat_model", chat_model_node)
builder.add_edge(START, "chat_model")
builder.add_edge("chat_model", END)
graph = builder.compile()

# View
display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
messages.append(output['messages'][-1])
messages.append(HumanMessage(f"Tell me where Orcas live!", name="Lance"))
```

```python
# Example of trimming messages
trim_messages(
            messages,
            max_tokens=100,
            strategy="last",
            token_counter=ChatOpenAI(model="gpt-4o"),
            allow_partial=False
        )
```

```python
# Invoke, using message trimming in the chat_model_node 
messages_out_trim = graph.invoke({'messages': messages})
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Ya tenemos una comprensión más profunda de varias cosas: cómo personalizar el estado del grafo, cómo definir *reducers* de estado personalizados y cómo usar varios esquemas de estado. Ahora empezaremos a usar estos conceptos en LangGraph y construiremos hacia un chatbot con memoria a largo plazo. Primero quiero hablar de formas de trabajar con mensajes, porque nuestro chatbot usará mensajes y manejarlos en chatbots es, en algunos casos, un reto.

Primero definimos algunos mensajes: unas preguntas sobre mamíferos marinos. Recordemos que podemos pasar una lista de mensajes a un modelo de chat. Ejecutamos nuestro modelo de chat en un grafo simple con `MessagesState`, el predefinido: definimos un `StateGraph` pasando `MessagesState` y un único nodo que invoca nuestro LLM según los mensajes contenidos en el estado del grafo. Muy simple. Definimos el grafo y lo invocamos con nuestra lista de mensajes: vemos la entrada y la respuesta del modelo.

Aquí está el reto: un problema práctico al trabajar con mensajes es gestionar conversaciones largas. Una conversación larga con, por ejemplo, un agente puede consumir muchísimos tokens. Imagina un diálogo de decenas de mensajes: son muchos tokens pasados al LLM, lo que puede ser costoso en tiempo (latencia) y en coste real o uso de tokens. Hay varias formas de abordarlo. Una, que ya vimos: `RemoveMessage`. Definimos una función `filter_messages` que recibe nuestro estado y decide borrar todos salvo los dos más recientes: aplico `RemoveMessage` según los `id` de los mensajes de mi lista y conservo solo los dos más recientes, y los devuelvo. Esto es sutil y muy interesante: el *reducer* `add_messages` que usa por defecto `MessagesState` reconoce `RemoveMessage` y elimina mensajes del estado según los `id` especificados. Una forma simple y buena de eliminar mensajes de tu cola de mensajes: aplicar `RemoveMessage` por `id` y usar el *reducer* `add_messages` predefinido. Lo ponemos en práctica con un grafo simple. Creamos una lista de mensajes con un preámbulo arbitrario («Hi», «Hi»…) y lo invocamos: terminamos la invocación porque aplicamos `filter_messages`, y el estado recorta los dos primeros mensajes y conserva los dos más recientes. Recortamos el preámbulo y obtenemos la respuesta final. Es una forma muy simple de usar el *reducer* `add_messages` integrado con `MessagesState`, junto con `RemoveMessage`, para eliminar mensajes por `id` de la cola.

Si no necesitas o no quieres modificar el estado del grafo, puedes hacer cosas triviales como invocar tu modelo de chat con un subconjunto de la lista de mensajes. Aquí un ejemplo: tomo los mensajes del estado y cojo solo el último. Construyamos la lista: teníamos un conjunto de mensajes definido antes, le añadimos la salida más reciente del LLM y una pregunta nueva. Vemos la lista completa: el largo preámbulo («Hi», «Hi», «You're researching ocean mammals», «I want to know about whales»), la salida del LLM y una pregunta de seguimiento. Invocamos el grafo con esta lista larga. Queremos que en el nodo solo se invoque al LLM con el último mensaje de la lista, pero que nuestro estado no cambie. Miraremos en LangSmith para confirmar que el LLM solo ve el último mensaje; es también un buen caso de estudio del uso de LangSmith durante el desarrollo. Ejecutamos: el estado sigue conteniendo todos los mensajes y hay una respuesta sobre los narvales. Vamos a LangSmith para ver qué pasó realmente por debajo: el proyecto `langchain-academy`, abrimos la última invocación, vemos el grafo con un modelo de chat, y al abrirlo vemos que la entrada al modelo es solo «Tell me more about Narwhals» y nos da una buena respuesta; todo el historial queda excluido, que es exactamente lo que queremos. Es una ilustración y validación de que este ejemplo trivial de filtrado funcionó.

Un enfoque complementario muy bueno es el **recorte** (*trimming*). Es útil porque permite recortar mensajes según un número especificado de tokens, lo cual es relevante porque los LLM tienen ventanas de contexto con una longitud de tokens concreta y podemos querer ajustar la entrada en consecuencia. Importamos `trim_messages` de `langchain_core` y especificamos el número de tokens que queremos. Hay algunos trucos: la estrategia `last` para empezar desde el mensaje más reciente o final de la lista, y `allow_partial=True`, que significa que se pueden cortar mensajes por la mitad. Probamos `trim_messages` sobre toda la lista: si no permito parciales, solo obtenemos el último mensaje, «Tell me where Orcas live». Si permito parciales, obtenemos parte del mensaje anterior, pero no todo. Por ahora lo dejo en `False`. Invocamos y vuelvo a LangSmith: vemos la invocación y el grafo; en OpenAI, solo pasamos «Tell me where orcas live!», y se ejecutó muy rápido porque los tokens eran pocos. Esto mostró que el recorte es otra buena forma de restringir el número total de tokens pasados a tu LLM en conversaciones largas de mensajes.

</details>

---

## L5 · Chatbot con resumen de mensajes y memoria

**Objetivos**
- Resumir la conversación para mantener contexto largo.

**Qué dice el vídeo**

Un chatbot que resume mensajes antiguos y los elimina del estado, con memoria vía checkpointer.

**Ideas clave**
- El resumen se guarda en el estado y se inyecta en el prompt.

**Código del notebook**

```python
%%capture --no-stderr
%pip install --quiet -U langchain_core langgraph langchain_openai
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
model = ChatOpenAI(model="gpt-4o",temperature=0)
```

```python
from langgraph.graph import MessagesState
class State(MessagesState):
    summary: str
```

```python
from langchain_core.messages import SystemMessage, HumanMessage, RemoveMessage

# Define the logic to call the model
def call_model(state: State):
    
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
    
    response = model.invoke(messages)
    return {"messages": response}
```

```python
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
```

```python
from langgraph.graph import END
from typing_extensions import Literal
# Determine whether to end or summarize the conversation
def should_continue(state: State) -> Literal ["summarize_conversation",END]:
    
    """Return the next node to execute."""
    
    messages = state["messages"]
    
    # If there are more than six messages, then we summarize the conversation
    if len(messages) > 6:
        return "summarize_conversation"
    
    # Otherwise we can just end
    return END
```

```python
from IPython.display import Image, display
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, START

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
input_message = HumanMessage(content="hi! I'm Lance")
output = graph.invoke({"messages": [input_message]}, config) 
for m in output['messages'][-1:]:
    m.pretty_print()

input_message = HumanMessage(content="what's my name?")
output = graph.invoke({"messages": [input_message]}, config) 
for m in output['messages'][-1:]:
    m.pretty_print()

input_message = HumanMessage(content="i like the 49ers!")
output = graph.invoke({"messages": [input_message]}, config) 
for m in output['messages'][-1:]:
    m.pretty_print()
```

```python
graph.get_state(config).values.get("summary","")
```

```python
input_message = HumanMessage(content="i like Nick Bosa, isn't he the highest paid defensive player?")
output = graph.invoke({"messages": [input_message]}, config) 
for m in output['messages'][-1:]:
    m.pretty_print()
```

```python
graph.get_state(config).values.get("summary","")
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Hemos visto cómo personalizar el grafo, el esquema de estado y el *reducer*, y varias formas de recortar y filtrar mensajes. Ahora voy a dar un paso más y mostrar un truco muy práctico y útil que usa LLM para producir un **resumen continuo** (*running summary*) de una conversación. Es otro medio de compresión que intenta preservar la información mejor que simplemente filtrar o recortar mensajes antiguos.

Preparamos todo: definimos nuestro LLM como siempre y usamos `MessagesState`, pero añado una clave `summary`. Recordemos que `MessagesState` tiene la clave `messages` integrada; añado esta clave nueva que contendrá un resumen continuo de la conversación. Creo un nodo `call_model`, con pocas cosas simples: obtiene el resumen si está presente; si hay resumen, lo añade a los mensajes; si no, toma lo que hay en `messages`; invoca el modelo y escribe la respuesta en `messages`. También creamos un nodo `summarize_conversation` que recibe el estado y comprueba de nuevo si existe un resumen. Si existe, añadimos nuestro resumen existente al nuevo prompt de resumen: «este es un resumen de la conversación hasta la fecha; amplíalo añadiendo la nueva información». Si no, tenemos un prompt de resumen muy simple que dice «crea un resumen de la conversación anterior». Pasamos nuestros mensajes junto con el mensaje de resumen (las instrucciones de qué hacer), invocamos el modelo y se produce un resumen de lo que haya en `messages`. Luego usamos el truco de `RemoveMessage` como hemos visto para borrar todos los mensajes salvo los dos más recientes (ajustable). Actualizamos la clave `messages` con `delete_messages`, que elimina por `id` los mensajes especificados de la cola, y añadimos nuestro resumen a la clave `summary`. Una arista condicional determina si continuar o producir un resumen: fijamos un filtro arbitrario, si hay más de seis mensajes, producir un resumen; puedes ajustarlo.

Sabemos que el estado es transitorio para una única ejecución del grafo, lo que limita nuestra capacidad de tener conversaciones largas de varios turnos. Como dijimos al final del módulo uno, usamos persistencia: el checkpointer `MemorySaver`, un almacén clave-valor en memoria. Solo hay que compilar el grafo con nuestro checkpointer y nos da memoria. Lo dibujamos. Haremos preguntas a nuestro chatbot y con el tiempo acumulará un historial de mensajes, con la ayuda de nuestro checkpointer; si el historial supera cierto número (aquí, seis mensajes) creamos un resumen de la conversación y eliminamos de nuestro estado todos menos los dos mensajes más recientes, y seguimos. Así creamos un resumen continuo que comprime toda la información antigua y puede continuar indefinidamente, sobre todo porque usamos un checkpointer que persiste la memoria de la conversación en el tiempo.

Refresco algo: el checkpointer guarda nuestro estado en cada checkpoint. Piensa en cada paso de nuestro grafo: en cada paso el checkpointer guarda un checkpoint que contiene el estado del grafo, y todo se recoge en este hilo, referenciado por un `thread_id`. Creamos un hilo, especificamos un ID, y aquí comienzo una conversación: «Hi, I am Lance». Como paso un hilo, puedo retomar donde lo dejé. Lo probamos: «¿Cómo me llamo?» y luego «Me gustan los 49ers» (un equipo de fútbol americano). La IA responde; preguntamos «¿cómo me llamo?» y responde «Mencionaste que te llamas Lance. ¿En qué puedo ayudarte?». Paso «I like the 49ers» y la IA responde «Es genial oírlo». Aún no hay resumen porque todavía tenemos menos de seis mensajes, como definimos. Añado otra respuesta, preguntando por un jugador concreto de los 49ers: una entrada humana más y una salida del modelo más, lo que debería llevarnos a seis mensajes o más. Y ahora sí hay un resumen de la conversación: me presenté, expresé mi apoyo a los 49ers, pregunté por Nick Bosa… una representación comprimida de toda la conversación. En resumen: hemos montado un asistente que puede resumir conversaciones cuando se alargan demasiado (más de seis mensajes); este resumen continuo vive en el estado; usamos un checkpointer para persistir el estado a través del tiempo y poder seguir conversando; y producimos el resumen continuo para que la conversación dentro del estado nunca sea muy larga. Buenos trucos.

Veámoslo en LangSmith para confirmar que esto es lo que ocurre. En nuestro proyecto `langchain-academy` hay varias invocaciones del grafo, una por cada entrada: son invocaciones independientes y usamos esa memoria externa para persistir la conversación entre invocaciones. La primera fue simple: «Hi, I'm Lance» y el modelo responde. La siguiente: «¿Cómo me llamo?», con el historial completo de mensajes: «Hi, I'm Lance», la respuesta, «What's my name?», «Tu nombre es Lance». Un punto sutil: en esta invocación lo único que pasé fue «What's my name?», pero como teníamos toda la conversación en el estado, añadimos mi nueva entrada a esa conversación completa que vivía en el estado, y toda esa conversación se pasa al LLM. Es porque mi checkpointer guardó todas las actualizaciones y yo solo añado mi entrada más reciente al estado guardado y lo paso. Así hay que pensar en lo que ocurre. En la tercera invocación: inicio de conversación, respuesta de la IA, humano, IA, humano, IA: ya estamos en seis. En una más, recordemos que tras seis empezamos a producir resúmenes: vemos la conversación completa, pregunto por un jugador y responde; ahora se activa la ruta a la sumarización, va al nodo `summarize_conversation` y en `ChatAnthropic` vemos que pasamos la conversación completa al modelo y produce una pequeña salida. Esto muestra exactamente cómo pasamos de una conversación simple en distintas invocaciones a un estado interno de resumen actualizado continuamente, que nos permite tener una conversación larga con nuestro asistente sin un gran uso de tokens, porque comprimimos la conversación a medida que avanzamos.

</details>

---

## L6 · Chatbot con resumen y memoria externa

**Objetivos**
- Persistir el estado en una base de datos externa (SQLite).

**Qué dice el vídeo**

Se sustituye la memoria en RAM por un checkpointer SQLite para que el estado sobreviva entre sesiones.

**Ideas clave**
- Un checkpointer externo persiste los hilos.

**Código del notebook**

```python
%%capture --no-stderr
%pip install --quiet -U langgraph-checkpoint-sqlite langchain_core langgraph langchain_openai
```

```python
import os, getpass

def _set_env(var: str):
    if not os.environ.get(var):
        os.environ[var] = getpass.getpass(f"{var}: ")

_set_env("OPENAI_API_KEY")
```

```python
import sqlite3
# In memory
conn = sqlite3.connect(":memory:", check_same_thread = False)
```

```python
# pull file if it doesn't exist and connect to local db
!mkdir -p state_db && [ ! -f state_db/example.db ] && wget -P state_db https://github.com/langchain-ai/langchain-academy/raw/main/module-2/state_db/example.db

db_path = "state_db/example.db"
conn = sqlite3.connect(db_path, check_same_thread=False)
```

```python
# Here is our checkpointer 
from langgraph.checkpoint.sqlite import SqliteSaver
memory = SqliteSaver(conn)
```

```python
from typing_extensions import Literal
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, RemoveMessage

from langgraph.graph import END
from langgraph.graph import MessagesState


model = ChatOpenAI(model="gpt-4o",temperature=0)

class State(MessagesState):
    summary: str

# Define the logic to call the model
def call_model(state: State):
    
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
    
    response = model.invoke(messages)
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
```

```python
from IPython.display import Image, display
from langgraph.graph import StateGraph, START

# Define a new graph
workflow = StateGraph(State)
workflow.add_node("conversation", call_model)
workflow.add_node(summarize_conversation)

# Set the entrypoint as conversation
workflow.add_edge(START, "conversation")
workflow.add_conditional_edges("conversation", should_continue)
workflow.add_edge("summarize_conversation", END)

# Compile
graph = workflow.compile(checkpointer=memory)
display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
# Create a thread
config = {"configurable": {"thread_id": "1"}}

# Start conversation
input_message = HumanMessage(content="hi! I'm Lance")
output = graph.invoke({"messages": [input_message]}, config) 
for m in output['messages'][-1:]:
    m.pretty_print()

input_message = HumanMessage(content="what's my name?")
output = graph.invoke({"messages": [input_message]}, config) 
for m in output['messages'][-1:]:
    m.pretty_print()

input_message = HumanMessage(content="i like the 49ers!")
output = graph.invoke({"messages": [input_message]}, config) 
for m in output['messages'][-1:]:
    m.pretty_print()
```

```python
config = {"configurable": {"thread_id": "1"}}
graph_state = graph.get_state(config)
graph_state
```

```python
# Create a thread
config = {"configurable": {"thread_id": "1"}}
graph_state = graph.get_state(config)
graph_state
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Hemos construido un chatbot que admite conversaciones largas de dos formas. Una: tiene memoria; usamos un checkpointer en memoria que nos permite persistir la memoria de la conversación mientras exista, en nuestro caso, esta sesión del notebook. La segunda: hacemos un resumen de los mensajes del chat después de que se hayan creado cierto número de mensajes, lo que reduce el uso total de tokens y hace más viable tener conversaciones muy largas. Un inconveniente es que este chatbot no puede persistir indefinidamente: solo vive durante la sesión del notebook porque usamos un checkpointer en memoria. Podemos hacerlo mejor.

LangGraph admite varios checkpointers que funcionan con bases de datos externas; aquí mostraremos SQLite, aunque hay otros a tener en cuenta, como Postgres, para producción. SQLite es una base de datos SQL pequeña, rápida y muy popular, y un muy buen punto de partida para trabajar con checkpointers de bases de datos externas. Solo hay que importar SQLite; si pasas `":memory:"` al conectar, funcionará en memoria como antes; en cambio, si pasas una ruta, se conectará a una base de datos en esa ruta. Lo probamos: definimos nuestro checkpointer, lo llamamos `memory`, nos conectamos y creamos el chatbot, el mismo código con el que ya trabajamos. Lo visualizamos: empezamos, la IA responde y tras cierto número de respuestas (en nuestro caso, mira la arista, seis mensajes) produce un resumen en este nodo; el resumen se guarda en nuestro estado porque definimos la clave `summary`, y es accesible. Luego llamamos al modelo, comprobamos si existe el resumen y, si es así, lo añadimos a nuestros mensajes y seguimos. Así se sostiene una conversación larga.

Lo ponemos en marcha. Creo un nuevo `thread_id`, de nuevo con mi checkpointer SQLite, y paso mi entrada: «Hi, I'm Lance». Obtenemos la respuesta del mensaje de IA. Si quiero obtener el estado de mi grafo, solo paso esta configuración con un `thread_id` a `get_state` y veo el estado: obtenemos un `StateSnapshot` y vemos el conjunto actual de mensajes del grafo. El beneficio de un checkpointer como SQLite es que escribimos en una base de datos local en mi máquina, así que persiste en el tiempo. Por ejemplo, reinicio este notebook: interrumpo el kernel y lo reinicio. Si usara un checkpointer en memoria como antes, el historial se perdería (estaría viviendo en la memoria de mi sesión de notebook). Pero ahora usamos el checkpointer SQLite, así que este estado se guarda localmente en mi máquina. Solo debo volver arriba y redefinir mi grafo (porque el notebook se reinició): recreamos el guardado de memoria y recompilamos el grafo. Ahora tenemos un grafo de nuevo, pero no lo vuelvo a ejecutar: solo bajo y compruebo que puedo obtener el estado del grafo, aunque estemos en una nueva sesión del notebook, proporcionando el `thread_id`. Ahí está: el estado que guardamos localmente en disco, persistido aunque estemos en una nueva sesión de notebook. Hemos mostrado cómo el checkpointer SQLite permite persistir el estado entre distintas sesiones del notebook porque vive en disco en una base de datos SQLite.

Mostremos ahora el mismo chatbot ejecutándose en LangGraph Studio. Studio tiene su propia capa de persistencia integrada que puedes utilizar y que ofrece una funcionalidad similar entre distintas sesiones. Estoy en mi IDE, mirando el código: aquí está `chatbot.py`, el chatbot que hemos definido, el mismo código del notebook. Recuerda: voy a mi `langgraph.json` y lo añado; todo bastante estándar, ya lo hicimos. Recuerda que este archivo `.py` será empaquetado por la API y añadirá automáticamente una capa de persistencia que se usa con Studio. Esa capa de persistencia es Postgres en el caso de LangGraph Studio. Así se juntan los hilos: hemos usado Studio todo el tiempo y tiene persistencia integrada a través de la API, que en realidad es Postgres. Muy bien.

Vamos a Studio y exploramos un poco más; algunos conceptos tendrán más sentido ahora. Tenemos un hilo nuevo, nuestro código aquí: es nuestro chatbot, empaquetado por la API que proporciona persistencia, y podemos interactuar con él. Todo se ejecuta localmente: «Hi, I am Lance». Enviamos y la IA responde. Sigo interactuando: «I like the 49ers». Responde bien. Pregunto quién es su entrenador: el entrenador principal, Kyle Shanahan. Y recordemos que deberíamos producir este resumen una vez pasemos de seis mensajes, lo que ocurrirá en la siguiente ronda. «Cuéntame sobre su padre, que también es un famoso entrenador», y aprendemos sobre Mike Shanahan. Sigue ejecutándose y… aquí está: ¡genial! Vemos que se alcanza el resumen de la conversación, ahora tenemos un resumen continuo de la conversación y eliminamos muchos de los mensajes más antiguos. Podemos ver cómo funciona todo en tiempo real. Aquí tenemos un `thread_id` asociado a esta conversación. Creamos un hilo nuevo: «Hi, this is Lance. Cuéntame sobre el mayor rival de los 49ers»: batallas de playoffs con los Cowboys, contendientes al Super Bowl en los 80 y 90, etc. Volvamos: tenemos persistencia aquí. Puedo volver a aquella conversación sobre los 49ers y Mike Shanahan, el padre de Kyle Shanahan, y comprobar que podemos retomar donde lo dejamos: «¿Quién fue el mejor jugador de Mike Shanahan?», y ahí está la respuesta. Tenemos persistencia local mediante Postgres en este caso, porque la API de LangGraph empaqueta nuestro código con una capa de persistencia automáticamente que sirve a Studio, y puede gestionar todos nuestros hilos desde Studio. Se ve muy bien.

</details>

---

## Archivos de Studio del módulo 2

- `module-2/studio/chatbot.py`

- `module-2/studio/langgraph.json`

- `module-2/studio/requirements.txt`

---

## Resumen

| Lección | Idea central |
|---|---|
| L1 | TypedDict: sin validación en ejecución; Pydantic valida. |
| L2 | Sin reductor, un valor se sobrescribe; con reductor se combina. |
| L3 | `input_schema` y `output_schema` filtran lo que entra y sale del grafo. |
| L4 | Reducir el historial ahorra tokens y latencia. |
| L5 | El resumen se guarda en el estado y se inyecta en el prompt. |
| L6 | Un checkpointer externo persiste los hilos. |

## Checklist

- [ ] L1 — State Schema
- [ ] L2 — State Reducers
- [ ] L3 — Multiple Schemas
- [ ] L4 — Trim and Filter Messages
- [ ] L5 — Chatbot con resumen de mensajes y memoria
- [ ] L6 — Chatbot con resumen y memoria externa

## Siguiente

Módulo 3 · UX y Human-in-the-Loop.

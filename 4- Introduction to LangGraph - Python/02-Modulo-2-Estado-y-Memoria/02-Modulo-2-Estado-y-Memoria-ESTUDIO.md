# Módulo 2 · Estado y memoria — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** todos los *system prompts*, mensajes de ejemplo y mensajes de salida de este documento y de su ejemplo final están en **español de España**, y los prompts piden al modelo que responda en ese idioma. Los **nombres** de funciones, nodos y campos del estado (`node_1`, `summary`, `messages`, `foo`…) se mantienen en inglés porque son identificadores técnicos. Los valores `happy`/`sad` del curso se han traducido a `contento`/`triste` (son datos, no identificadores).

> 📁 **Dónde ejecutar:** los fragmentos de las lecciones asumen que los ejecutas desde la **carpeta raíz del curso** con el entorno activado; los notebooks originales se sustituyen por *scripts* de Python. El ejemplo final (`02-Modulo-2-Ejemplo-Final.py`) calcula sus rutas desde su propia ubicación y funciona **lanzado desde cualquier carpeta**. Guía de preparación: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> **Curso:** *Introduction to LangGraph - Python* (LangChain Academy) · **Módulo 2**
> **Qué es este documento:** reorganización *práctica* de `02-Modulo-2-Estado-y-Memoria.md` (que se conserva intacto en `_archivo/transcripciones-originales/`, con las transcripciones completas y el código original en inglés).
> **Fuentes:** transcripciones oficiales, notebooks de `langchain-ai/langchain-academy` (`module-2/`) y, donde se indica con 📘, la documentación oficial de LangChain/LangGraph. El vídeo de introducción del módulo no tiene transcripción.
> **Idioma del código:** comentarios, docstrings, *prompts* y mensajes al modelo en español de España (en el curso original están en inglés).
> **Requisito previo:** [Módulo 1](../01-Modulo-1-Introduccion/01-Modulo-1-Introduccion-ESTUDIO.md) (grafos, `MessagesState`, `MemorySaver` y `thread_id`).

---

## Cómo usar esta guía

Cada lección sigue el mismo ritmo: `🎓 teoría → 💻 código inmediato → 🔍 lectura del resultado → 📌 tabla de conceptos`.

| Icono | Significado |
|---|---|
| 🎓 | Teoría basada en la transcripción del vídeo |
| 💻 | Código listo para copiar, comentado y con docstrings |
| 🔍 | Qué ha pasado / cómo leer el resultado |
| ⚠️ | Trampa frecuente o precaución |
| 📘 | **Ampliación oficial**: dato verificado en la documentación oficial que **no** aparece en el vídeo |
| 📌 | Tabla de conceptos de la lección |

> ⚠️ **De notebook a script.** Se han quitado `%pip install`, `getpass`/`_set_env` (las claves vienen del `.env` con `load_dotenv()`), `display(Image(...draw_mermaid_png()))` (se sustituye por `print(graph.get_graph().draw_mermaid())`) y los comandos de shell (`!mkdir`, `!wget`). Los fragmentos de una misma lección **se acumulan**: cada bloque dice de cuál depende.

### Índice

| # | Lección | Qué aprenderás |
|---|---|---|
| 1 | [State Schema](#lección-1--state-schema) | `TypedDict`, `dataclass` y Pydantic como esquema de estado |
| 2 | [State Reducers](#lección-2--state-reducers) | Sobrescritura, ramas paralelas, `operator.add`, reductores propios, `add_messages`, `RemoveMessage` |
| 3 | [Multiple Schemas](#lección-3--multiple-schemas) | Estado privado, `input_schema` y `output_schema` |
| 4 | [Trim and Filter Messages](#lección-4--trim-and-filter-messages) | `RemoveMessage`, filtrar, `trim_messages` |
| 5 | [Chatbot con resumen y memoria](#lección-5--chatbot-con-resumen-de-mensajes-y-memoria) | Resumen continuo en el estado + `MemorySaver` |
| 6 | [Chatbot con memoria externa](#lección-6--chatbot-con-resumen-y-memoria-externa) | `SqliteSaver`, persistencia entre sesiones, Studio |
| – | [Resumen](#resumen-del-módulo-2) | Chuleta, trampas y checklist |
| – | [Ejemplo final integrador](#ejemplo-final-integrador-del-módulo-2) | Un programa con todo lo visto |

---

## 0 · Preparación específica del Módulo 2

| Necesidad | Para qué |
|---|---|
| Todo lo del [Módulo 1](../01-Modulo-1-Introduccion/01-Modulo-1-Introduccion-ESTUDIO.md) (entorno, `.env`, `OPENAI_API_KEY`) | Base |
| `langgraph-checkpoint-sqlite` (en `requirements.txt`) | `SqliteSaver` de la Lección 6 |
| `pydantic` (se instala con LangChain) | Esquema con validación (Lección 1) |
| (Opcional) `LANGSMITH_API_KEY` | Ver en las trazas lo que recibe realmente el modelo (Lección 4) |
| (Opcional) Acceso a GitHub | El notebook de la Lección 6 descarga `state_db/example.db`; aquí **no hace falta** (el ejemplo crea su propia base de datos) |

Las lecciones 1–3 (y las demos `esquemas`, `reductores`, `multiples` del ejemplo final) **no necesitan modelo ni clave**.

---

## Mapa mental del módulo

```
 ESTADO ── esquema ─────── TypedDict · dataclass · Pydantic (valida la ENTRADA)             (L.1)
   │
   ├─ cómo se ACTUALIZA ─── sin reductor: sobrescribe │ con reductor: combina               (L.2)
   │                        operator.add · reductor propio · add_messages (+ id, RemoveMessage)
   │
   ├─ qué VE cada parte ─── estado privado · input_schema / output_schema (filtros)          (L.3)
   │
   ├─ cuánto HISTORIAL ──── RemoveMessage (borra) · [-1:] (filtra) · trim_messages (tokens)  (L.4)
   │                        └─► resumen continuo en el estado ("summary")                    (L.5)
   │
   └─ dónde se GUARDA ───── MemorySaver (RAM) ─► SqliteSaver (disco) ─► Postgres (producción)  (L.5-L.6)
```

---

## Lección 1 · State Schema

**Objetivo:** definir el estado del grafo con `TypedDict`, `dataclass` o Pydantic y entender sus diferencias de validación.

### 1.1 `TypedDict`

🎓 **Teoría.** Cuando defines un `StateGraph` especificas un **esquema**: la estructura y los tipos de los datos que usará el grafo. Lo habitual es un **`TypedDict`**: un diccionario cuyas claves tienen anotaciones de tipo. Es muy cómodo y flexible, pero **los tipos no se imponen en tiempo de ejecución**. Ejemplo: `name` como cadena y `mood` como un `Literal` que solo admite dos valores (en el curso «happy» o «sad»). El esquema se pasa directamente a `StateGraph`. El grafo es el de siempre: `START → node_1 → (node_2 | node_3) → END`, con una arista condicional que decide el ánimo. Se invoca con un **diccionario** y, al ser un `TypedDict`, los nodos leen con `state["name"]`.

💻 **Código** — `module-2/state-schema.ipynb`

```python
"""Lección 1.1 · Esquema de estado con TypedDict."""
import random
from typing import Literal

from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict


class TypedDictState(TypedDict):
    """Estado: un nombre y un ánimo restringido a dos valores (solo para el comprobador de tipos)."""

    name: str
    mood: Literal["contento", "triste"]


def node_1(state: TypedDictState) -> dict:
    """Primer nodo: añade texto al nombre (lectura como diccionario)."""
    print("---Nodo 1---")
    return {"name": state["name"] + " está ... "}


def node_2(state) -> dict:
    """Rama «contento»."""
    print("---Nodo 2---")
    return {"mood": "contento"}


def node_3(state) -> dict:
    """Rama «triste»."""
    print("---Nodo 3---")
    return {"mood": "triste"}


def decide_mood(state) -> Literal["node_2", "node_3"]:
    """Arista condicional: reparte al 50 % entre los nodos 2 y 3."""
    if random.random() < 0.5:
        return "node_2"
    return "node_3"


# Construir el grafo
builder = StateGraph(TypedDictState)
builder.add_node("node_1", node_1)
builder.add_node("node_2", node_2)
builder.add_node("node_3", node_3)
builder.add_edge(START, "node_1")
builder.add_conditional_edges("node_1", decide_mood)
builder.add_edge("node_2", END)
builder.add_edge("node_3", END)
graph = builder.compile()

print(graph.invoke({"name": "Manuel"}))   # → {'name': 'Manuel está ... ', 'mood': 'contento' | 'triste'}
```

### 1.2 `dataclass`

🎓 **Teoría.** Las *dataclasses* de Python son otra forma de definir datos estructurados con sintaxis concisa. La única diferencia práctica: en lugar de `state["name"]` se accede con **`state.name`**. Se invoca pasando **la propia dataclass**. Y funciona igual.

💻 **Código** (reutiliza `node_2`, `node_3`, `decide_mood` de 1.1)

```python
"""Lección 1.2 · Esquema de estado con dataclass."""
from dataclasses import dataclass


@dataclass
class DataclassState:
    """Estado como dataclass: se accede con ``state.name``."""

    name: str
    mood: Literal["contento", "triste"]


def node_1(state: DataclassState) -> dict:
    """Primer nodo: lectura por atributo."""
    print("---Nodo 1---")
    return {"name": state.name + " está ... "}


builder = StateGraph(DataclassState)
builder.add_node("node_1", node_1)
builder.add_node("node_2", node_2)
builder.add_node("node_3", node_3)
builder.add_edge(START, "node_1")
builder.add_conditional_edges("node_1", decide_mood)
builder.add_edge("node_2", END)
builder.add_edge("node_3", END)
graph = builder.compile()

print(graph.invoke(DataclassState(name="Manuel", mood="triste")))
```

### 1.3 El problema: los tipos no se validan; la solución: Pydantic

🎓 **Teoría.** Tanto `TypedDict` como `dataclass` tienen un problema: **las anotaciones de tipo no se imponen en ejecución**, así que puedes asignar un valor inválido sin que salte ningún error. Se muestra creando la dataclass con `mood="mad"` (debería ser «happy» o «sad»): **no hay error** (un comprobador de tipos estático lo detectaría, pero no en ejecución). **Pydantic** resuelve esto: aporta **validación de datos** y es muy popular. Se define `name: str` y `mood: str` con un **validador** (`field_validator`) que lanza un error si no es uno de los valores permitidos. Crear el objeto con un valor inválido da `ValidationError`; usado como estado del grafo, un valor inválido provoca el error esperado y un valor válido funciona.

💻 **Código** (reutiliza `node_1` de 1.2, `node_2`, `node_3`, `decide_mood`)

```python
"""Lección 1.3 · Validación en ejecución con Pydantic."""
from pydantic import BaseModel, ValidationError, field_validator

# La dataclass NO valida: este objeto inválido se crea sin error
dataclass_instance = DataclassState(name="Manuel", mood="enfadado")
print(dataclass_instance)


class PydanticState(BaseModel):
    """Estado con validación Pydantic."""

    name: str
    mood: str  # «contento» o «triste»

    @field_validator("mood")
    @classmethod
    def validate_mood(cls, value: str) -> str:
        """Garantiza que el ánimo sea «contento» o «triste».

        Args:
            value: valor recibido.

        Returns:
            El mismo valor si es válido.

        Raises:
            ValueError: si no es uno de los valores permitidos.
        """
        if value not in ["contento", "triste"]:
            raise ValueError("Cada ánimo debe ser «contento» o «triste»")
        return value


try:
    state = PydanticState(name="Manuel García", mood="enfadado")
except ValidationError as e:
    print("Error de validación:", e)

# Como esquema del grafo
builder = StateGraph(PydanticState)
builder.add_node("node_1", node_1)   # lee con state.name, como la dataclass
builder.add_node("node_2", node_2)
builder.add_node("node_3", node_3)
builder.add_edge(START, "node_1")
builder.add_conditional_edges("node_1", decide_mood)
builder.add_edge("node_2", END)
builder.add_edge("node_3", END)
graph = builder.compile()

print(graph.invoke(PydanticState(name="Manuel", mood="triste")))   # válido: funciona
# graph.invoke(PydanticState(name="Manuel", mood="enfadado"))      # inválido: ValidationError al construirlo
```

🔍 **Qué ha pasado.** Con Pydantic el error aparece **al construir el estado** con un valor inválido, antes de ejecutar nada. Con `TypedDict` y `dataclass` el valor inválido viaja por el grafo sin queja.

⚠️ **Trampa: Pydantic valida la entrada, no todo.** 📘 Según la documentación oficial, *«la validación en tiempo de ejecución solo ocurre en las entradas del primer nodo del grafo, no en los nodos siguientes ni en las salidas»*, y la **salida del grafo no es una instancia del modelo Pydantic** (es un diccionario). Comprobado ejecutándolo con `langgraph 1.2.16`: una entrada `{"name": "Manuel", "mood": "enfadado"}` lanza `ValidationError`, pero si un **nodo intermedio** devolviera `{"mood": "enfadado"}`, ese valor **no** se rechaza.

📘 **Ampliación oficial (documentación de la Graph API).** El esquema por defecto es `TypedDict`; se recomienda `dataclass` si quieres **valores por defecto**; Pydantic ofrece validación recursiva pero **es más lento** que las otras dos opciones.

### 📌 Conceptos de la Lección 1

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Esquema de estado** | Estructura y tipos de los datos del grafo | `StateGraph(Esquema)` |
| **`TypedDict`** | Diccionario tipado, flexible, sin validación en ejecución | `state["name"]` |
| **`dataclass`** | Datos estructurados concisos; acceso por atributo | `state.name` |
| **Pydantic** | Validación de datos en la entrada del grafo | `BaseModel`, `@field_validator` |
| **`Literal`** | Restringe valores posibles (solo comprobador estático) | `Literal["contento", "triste"]` |
| **Salida del grafo** | Siempre un diccionario, aunque el esquema sea una clase | `graph.invoke(...)` |

---

## Lección 2 · State Reducers

**Objetivo:** controlar **cómo se actualizan** las claves del estado con reductores.

### 2.1 Por defecto, se sobrescribe

🎓 **Teoría.** Los **reductores** (*reducers*) especifican cómo se realizan las actualizaciones del estado en claves o canales concretos del esquema. Un grafo simple de un nodo con `foo: int`: se invoca con `foo = 1` y devuelve `foo = 2`, porque el nodo **sobrescribe** `foo` con `foo + 1`. **Por defecto, LangGraph no sabe cuál es la forma preferida de actualizar el estado, así que simplemente sobrescribe el valor.**

💻 **Código** — `module-2/state-reducers.ipynb`

```python
"""Lección 2.1 · Sin reductor, una actualización sobrescribe el valor."""
from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict


class State(TypedDict):
    foo: int


def node_1(state: State) -> dict:
    """Incrementa ``foo`` (sobrescribiendo el valor anterior)."""
    print("---Nodo 1---")
    return {"foo": state["foo"] + 1}


builder = StateGraph(State)
builder.add_node("node_1", node_1)
builder.add_edge(START, "node_1")
builder.add_edge("node_1", END)
graph = builder.compile()

print(graph.invoke({"foo": 1}))   # → {'foo': 2}
```

### 2.2 Ramas paralelas y `InvalidUpdateError`

🎓 **Teoría.** Caso de ramificación: `START → node_1 → node_2` y `node_1 → node_3`, ambos a `END`. **Los nodos 2 y 3 se ejecutan en paralelo, en el mismo paso** (*step*), y los dos actualizan **la misma clave** `foo`. ¿Cuál se conserva? Es ambiguo, y LangGraph lanza **`InvalidUpdateError`**: *«Can receive only one value per step. Use an Annotated key to handle multiple values»*.

💻 **Código** (reutiliza `State` y `node_1` de 2.1)

```python
"""Lección 2.2 · Dos nodos paralelos escribiendo la misma clave sin reductor."""
from langgraph.errors import InvalidUpdateError


def node_2(state: State) -> dict:
    print("---Nodo 2---")
    return {"foo": state["foo"] + 1}


def node_3(state: State) -> dict:
    print("---Nodo 3---")
    return {"foo": state["foo"] + 1}


builder = StateGraph(State)
builder.add_node("node_1", node_1)
builder.add_node("node_2", node_2)
builder.add_node("node_3", node_3)
builder.add_edge(START, "node_1")
builder.add_edge("node_1", "node_2")   # node_2 y node_3 salen de node_1: mismo paso, en paralelo
builder.add_edge("node_1", "node_3")
builder.add_edge("node_2", END)
builder.add_edge("node_3", END)
graph = builder.compile()

try:
    graph.invoke({"foo": 1})
except InvalidUpdateError as e:
    print(f"Se produjo InvalidUpdateError: {e}")
```

### 2.3 Un reductor con `Annotated` y `operator.add`

🎓 **Teoría.** Los reductores resuelven esto y más. Al definir el esquema se da a la clave el tipo **`Annotated`** con una **función reductora**. Con **`operator.add`** (módulo estándar), aplicado a listas, **concatena**. La clave `foo` pasa a ser «una lista de eventos» a la que se van añadiendo valores. Con un nodo: entra `[1]`, el nodo devuelve `[2]` y el resultado es **`[1, 2]`**: no se sobrescribe, **se añade**. Con la ramificación de tres nodos **ya no hay problema**: cada nodo añade su valor a la lista y se puede actualizar simultáneamente en el mismo paso. Los reductores son **críticos** cuando hay ramificación con actualizaciones simultáneas.

💻 **Código**

```python
"""Lección 2.3 · operator.add como reductor: las listas se concatenan."""
from operator import add
from typing import Annotated


class State(TypedDict):
    foo: Annotated[list[int], add]   # reductor: concatenar listas


def node_1(state: State) -> dict:
    """Devuelve el primer elemento incrementado, como lista nueva."""
    print("---Nodo 1---")
    return {"foo": [state["foo"][0] + 1]}


builder = StateGraph(State)
builder.add_node("node_1", node_1)
builder.add_edge(START, "node_1")
builder.add_edge("node_1", END)
graph = builder.compile()
print(graph.invoke({"foo": [1]}))   # → {'foo': [1, 2]}


# Con ramas paralelas: ya no hay conflicto
def node_1(state: State) -> dict:
    print("---Nodo 1---")
    return {"foo": [state["foo"][-1] + 1]}


def node_2(state: State) -> dict:
    print("---Nodo 2---")
    return {"foo": [state["foo"][-1] + 1]}


def node_3(state: State) -> dict:
    print("---Nodo 3---")
    return {"foo": [state["foo"][-1] + 1]}


builder = StateGraph(State)
builder.add_node("node_1", node_1)
builder.add_node("node_2", node_2)
builder.add_node("node_3", node_3)
builder.add_edge(START, "node_1")
builder.add_edge("node_1", "node_2")
builder.add_edge("node_1", "node_3")
builder.add_edge("node_2", END)
builder.add_edge("node_3", END)
graph = builder.compile()
print(graph.invoke({"foo": [1]}))   # → {'foo': [1, 2, 3, 3]}
```

🔍 **Qué ha pasado.** El resultado `[1, 2, 3, 3]` muestra que los nodos 2 y 3 **añadieron los dos** su `3` (cada uno partía de `[1, 2]`). El orden entre ramas paralelas no está garantizado (📘 *«las actualizaciones de un super-paso paralelo pueden no ordenarse de forma consistente»*).

### 2.4 Reductores propios: el caso de `None`

🎓 **Teoría.** ¿Y si pasamos `None` a `foo`? Falla con `TypeError` (no se puede concatenar una lista con `NoneType`): hay entradas **inválidas para el reductor actual**. Esto motiva los **reductores personalizados**: una función arbitraria que combine las listas de forma segura (aquí, tratando `None` como lista vacía). Con el esquema de reductor por defecto (`add`) da el error; con el de reductor personalizado funciona aunque pasemos `None`.

💻 **Código**

```python
"""Lección 2.4 · Reductor personalizado que tolera None."""


def reduce_list(left: list | None, right: list | None) -> list:
    """Combina dos listas de forma segura, aunque alguna entrada sea ``None``.

    Args:
        left: primera lista (la que ya hay en el estado), o ``None``.
        right: segunda lista (la actualización), o ``None``.

    Returns:
        Una lista nueva con los elementos de ambas; ``None`` se trata como lista vacía.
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


def node_1(state) -> dict:
    print("---Nodo 1---")
    return {"foo": [2]}


for esquema in (DefaultState, CustomReducerState):
    builder = StateGraph(esquema)
    builder.add_node("node_1", node_1)
    builder.add_edge(START, "node_1")
    builder.add_edge("node_1", END)
    graph = builder.compile()
    try:
        print(esquema.__name__, "→", graph.invoke({"foo": None}))
    except TypeError as e:
        print(f"{esquema.__name__} → TypeError: {e}")
```

📘 **Ampliación oficial (documentación de la Graph API).** Un reductor que *combina* no **vacía** un campo cuando un nodo devuelve un valor vacío. Para **forzar el valor** saltándose el reductor, LangGraph ofrece **`Overwrite`** (`from langgraph.types import Overwrite`; comprobado que existe en `langgraph 1.2.16`): *«cuando un nodo devuelve un valor envuelto con `Overwrite`, el reductor se omite y el canal toma ese valor directamente»*. Solo un nodo puede usar `Overwrite` sobre la misma clave en un mismo super-paso; si varios lo intentan, se lanza `InvalidUpdateError`.

### 2.5 Reductores y mensajes: `MessagesState` y `add_messages`

🎓 **Teoría.** En el Módulo 1 se vio `add_messages`. `MessagesState` es un atajo con la clave `messages` y el reductor `add_messages` integrados. Dos formas equivalentes de añadir claves propias: un `TypedDict` con `messages: Annotated[list[AnyMessage], add_messages]` más tus claves, o **heredar** de `MessagesState` y añadir las claves (lo habitual, por brevedad). `add_messages(lista_inicial, mensaje_nuevo)` simplemente **añade**.

💻 **Código**

```python
"""Lección 2.5 · Dos formas equivalentes de definir un estado de mensajes ampliado."""
from typing import Annotated

from langchain_core.messages import AIMessage, AnyMessage, HumanMessage
from langgraph.graph import MessagesState
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict


# (a) A mano: TypedDict con el reductor add_messages
class CustomMessagesState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    added_key_1: str
    added_key_2: str


# (b) Heredando del estado prediseñado (lo habitual)
class ExtendedMessagesState(MessagesState):
    """``messages`` + ``add_messages`` ya vienen incluidos; solo se añaden claves."""

    added_key_1: str
    added_key_2: str


# Estado inicial y mensaje nuevo
initial_messages = [AIMessage(content="¡Hola! ¿En qué puedo ayudarte?", name="Modelo"),
                    HumanMessage(content="Busco información sobre biología marina.", name="Manuel")]
new_message = AIMessage(content="Claro. ¿Qué te interesa en concreto?", name="Modelo")

print(add_messages(initial_messages, new_message))   # lista con los 3 mensajes
```

### 2.6 Reescribir y borrar mensajes por `id`

🎓 **Teoría.** En LangGraph a cada mensaje se le asigna un **`id`**, lo que permite dos trucos:

1. **Reescribir:** si pasas a `add_messages` un mensaje con **el mismo `id`** que uno existente, **sobrescribe** ese mensaje en lugar de añadirlo.
2. **Borrar:** con **`RemoveMessage`** (de `langchain_core.messages`) se indica el `id` de los mensajes a eliminar; pasados a `add_messages` junto a la lista, **se borran por `id`**. Es un buen truco para podar el historial.

💻 **Código**

```python
"""Lección 2.6 · Reescribir y borrar mensajes por id."""
from langchain_core.messages import RemoveMessage

# --- Reescribir: el mismo id sustituye al mensaje existente ---
initial_messages = [AIMessage(content="¡Hola! ¿En qué puedo ayudarte?", name="Modelo", id="1"),
                    HumanMessage(content="Busco información sobre biología marina.", name="Manuel", id="2")]
new_message = HumanMessage(content="Busco información sobre ballenas, en concreto.", name="Manuel", id="2")
print(add_messages(initial_messages, new_message))   # 2 mensajes: el id="2" quedó reescrito

# --- Borrar: RemoveMessage por id ---
messages = [AIMessage("Hola.", name="Bot", id="1")]
messages.append(HumanMessage("Hola.", name="Manuel", id="2"))
messages.append(AIMessage("¿Dices que investigabas mamíferos marinos?", name="Bot", id="3"))
messages.append(HumanMessage("Sí, conozco las ballenas. ¿Qué otros debería estudiar?", name="Manuel", id="4"))

# Aislar los mensajes a borrar: todos menos los dos más recientes
delete_messages = [RemoveMessage(id=m.id) for m in messages[:-2]]
print(delete_messages)

print(add_messages(messages, delete_messages))   # quedan solo los mensajes id="3" y id="4"
```

⚠️ **Trampa: sin `id` no se puede borrar.** Los mensajes que pasan por un grafo con `add_messages` reciben un `id` automático; los que creas a mano para probar (`add_messages(lista, RemoveMessage(...))`) deben llevarlo explícito, como arriba.

### 📌 Conceptos de la Lección 2

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Reductor** | Función que dice cómo combinar el valor actual con la actualización | `Annotated[tipo, función]` |
| **Sobrescritura por defecto** | Sin reductor, el valor nuevo sustituye al anterior | — |
| **Paso (*step*)** | Los nodos que salen de un mismo nodo se ejecutan en paralelo en el mismo paso | `add_edge("n1","n2")`, `add_edge("n1","n3")` |
| **`InvalidUpdateError`** | Dos nodos del mismo paso escriben una clave sin reductor | `from langgraph.errors import InvalidUpdateError` |
| **`operator.add`** | Reductor que concatena listas | `Annotated[list[int], add]` |
| **Reductor propio** | Función `(left, right) -> nuevo` que maneja casos límite (`None`) | `reduce_list` |
| **`Overwrite`** 📘 | Salta el reductor y fija el valor | `from langgraph.types import Overwrite` |
| **`MessagesState`** | Estado prediseñado con `messages` + `add_messages` (se hereda) | `class E(MessagesState): clave: str` |
| **`id` de mensaje** | Identificador; mismo `id` ⇒ reescribe | `HumanMessage(..., id="2")` |
| **`RemoveMessage`** | Orden de borrar un mensaje por `id` | `RemoveMessage(id=m.id)` |

---

## Lección 3 · Multiple Schemas

**Objetivo:** usar **estado privado** y esquemas de **entrada y salida** distintos.

### 3.1 Estado privado

🎓 **Teoría.** Normalmente todos los nodos se comunican con **un único esquema**, que contiene también las claves de entrada y salida del grafo. A veces queremos más control: (1) los nodos internos pueden pasarse información **que no hace falta en la entrada ni en la salida** (comunicación interna que no queremos exponer al usuario); (2) podemos querer **entrada y salida distintas**.

Primero el **estado privado**: útil para la lógica de trabajo intermedia. Se definen `OverallState` (con `foo`) y `PrivateState` (con `baz`). En el primer nodo, `state: OverallState` es el **esquema de lo que recibe** y la anotación de **retorno** (`-> PrivateState`) dice **en qué estado escribe**: aquí escribe `baz`. El segundo nodo recibe `PrivateState` y escribe en `OverallState`. El grafo se define con `OverallState`, así que **`foo` está en la salida; `baz`, no**.

💻 **Código** — `module-2/multiple-schemas.ipynb`

```python
"""Lección 3.1 · Estado privado: «baz» solo lo ven los nodos."""
from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict


class OverallState(TypedDict):
    foo: int


class PrivateState(TypedDict):
    baz: int


def node_1(state: OverallState) -> PrivateState:
    """Lee el estado global y escribe en el estado privado."""
    print("---Nodo 1---")
    return {"baz": state["foo"] + 1}


def node_2(state: PrivateState) -> OverallState:
    """Lee el estado privado y escribe en el estado global."""
    print("---Nodo 2---")
    return {"foo": state["baz"] + 1}


builder = StateGraph(OverallState)
builder.add_node("node_1", node_1)
builder.add_node("node_2", node_2)
builder.add_edge(START, "node_1")
builder.add_edge("node_1", "node_2")
builder.add_edge("node_2", END)
graph = builder.compile()

print(graph.invoke({"foo": 1}))   # → {'foo': 3}: «baz» no aparece
```

### 3.2 Esquemas de entrada y de salida

🎓 **Teoría.** Primero, sin filtros: `OverallState` con `question`, `answer` y `notes`; dos nodos (`thinking_node` y `answer_node`). Al invocar, **la salida es `OverallState` completo**, con los valores intermedios (pregunta, respuesta y notas). Ahora se definen un **esquema de entrada** y uno de **salida**: piensa en ellos como **filtros sobre `OverallState`**. La entrada solo contiene `question`; la salida solo `answer`. El usuario pasa una pregunta y recibe una respuesta; **todo lo demás queda oculto**. Se pasan al construir el grafo: `StateGraph(OverallState, input_schema=InputState, output_schema=OutputState)`. El filtro de salida se aplica al estado que se devuelve al usuario al terminar.

💻 **Código**

```python
"""Lección 3.2 · input_schema y output_schema como filtros del estado global."""


class OverallState(TypedDict):
    question: str
    answer: str
    notes: str


def thinking_node(state: OverallState) -> dict:
    return {"answer": "adiós", "notes": "... el usuario se llama Manuel"}


def answer_node(state: OverallState) -> dict:
    return {"answer": "adiós, Manuel"}


# --- Sin filtros: la salida trae TODO ---
graph = StateGraph(OverallState)
graph.add_node("answer_node", answer_node)
graph.add_node("thinking_node", thinking_node)
graph.add_edge(START, "thinking_node")
graph.add_edge("thinking_node", "answer_node")
graph.add_edge("answer_node", END)
graph = graph.compile()
print(graph.invoke({"question": "hola"}))   # {'question': 'hola', 'answer': 'adiós, Manuel', 'notes': '...'}


# --- Con filtros: entrada = solo pregunta; salida = solo respuesta ---
class InputState(TypedDict):
    question: str


class OutputState(TypedDict):
    answer: str


def thinking_node(state: InputState) -> dict:
    """Recibe solo la entrada filtrada y escribe en el estado global."""
    return {"answer": "adiós", "notes": "... el usuario se llama Manuel"}


def answer_node(state: OverallState) -> OutputState:
    """Lee el estado global y devuelve solo la parte de salida."""
    return {"answer": "adiós, Manuel"}


graph = StateGraph(OverallState, input_schema=InputState, output_schema=OutputState)
graph.add_node("answer_node", answer_node)
graph.add_node("thinking_node", thinking_node)
graph.add_edge(START, "thinking_node")
graph.add_edge("thinking_node", "answer_node")
graph.add_edge("answer_node", END)
graph = graph.compile()
print(graph.invoke({"question": "hola"}))   # → {'answer': 'adiós, Manuel'}
```

🔍 **Qué ha pasado.** El estado interno sigue teniendo `question`, `answer` y `notes`, pero **el usuario solo ve `answer`**. Es un mecanismo simple y útil para restringir qué entra y qué sale de un grafo (se aprovecha más adelante en el curso).

⚠️ **Trampa: nombres de parámetros.** En el vídeo se usan `input_schema=` y `output_schema=`. En código antiguo verás `input=` y `output=`: siguen aceptándose, pero están **obsoletos desde LangGraph 0.5** (en `langgraph 1.2.16` emiten el aviso `LangGraphDeprecatedSinceV05`, comprobado). Usa siempre los nombres con `_schema`.

📘 **Ampliación oficial (documentación de la Graph API).** *«Observa que la salida de `invoke` solo incluye el esquema de salida.»* El estado privado sirve para datos que *«solo se comparten entre ciertos nodos»*: un nodo que solo conoce el estado global **no puede acceder** a los datos privados que otro nodo devolvió.

### 📌 Conceptos de la Lección 3

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Estado privado** | Claves que solo intercambian algunos nodos; no salen al usuario | `def n(state: A) -> Privado` |
| **Anotación de entrada del nodo** | El tipo del parámetro `state` indica qué esquema lee el nodo | `def node(state: PrivateState)` |
| **Anotación de retorno** | Indica en qué esquema escribe el nodo | `-> OverallState` |
| **`input_schema`** | Filtra lo que el usuario puede pasar | `StateGraph(Overall, input_schema=Entrada)` |
| **`output_schema`** | Filtra lo que se devuelve al usuario | `StateGraph(Overall, output_schema=Salida)` |

---

## Lección 4 · Trim and Filter Messages

**Objetivo:** recortar y filtrar mensajes para **controlar el contexto** que recibe el modelo.

### 4.1 El reto: conversaciones largas

🎓 **Teoría.** Se construirá un chatbot con memoria a largo plazo, y los chatbots usan mensajes, que **en algunos casos son un reto**: una conversación larga con un agente puede consumir muchísimos tokens (decenas de mensajes pasados al LLM). Eso cuesta **latencia** y **dinero** (uso de tokens). Hay varias formas de abordarlo. Primero se monta el grafo base: un `StateGraph(MessagesState)` con **un nodo** que invoca al modelo con los mensajes del estado.

💻 **Código** — `module-2/trim-filter-messages.ipynb`

```python
"""Lección 4.1 · Grafo base con un modelo de chat."""
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, MessagesState, StateGraph

load_dotenv()

messages = [AIMessage("¿Así que decías que estabas investigando mamíferos marinos?", name="Bot")]
messages.append(HumanMessage("Sí, conozco las ballenas. ¿Qué otros debería estudiar?", name="Manuel"))
for m in messages:
    m.pretty_print()

llm = ChatOpenAI(model="gpt-4o")


def chat_model_node(state: MessagesState) -> dict:
    """Nodo: invoca al modelo con TODOS los mensajes del estado."""
    return {"messages": llm.invoke(state["messages"])}


builder = StateGraph(MessagesState)
builder.add_node("chat_model", chat_model_node)
builder.add_edge(START, "chat_model")
builder.add_edge("chat_model", END)
graph = builder.compile()

output = graph.invoke({"messages": messages})
for m in output["messages"]:
    m.pretty_print()
```

### 4.2 Borrar con `RemoveMessage` (reductor `add_messages`)

🎓 **Teoría.** Una forma, ya vista: **`RemoveMessage`**. Una función `filter_messages` recibe el estado y **borra todos los mensajes salvo los dos más recientes**. Es sutil e interesante: el reductor **`add_messages`** (el de `MessagesState`) **reconoce `RemoveMessage`** y elimina del estado los mensajes con esos `id`. Se prueba con una lista con un **preámbulo inútil** («Hola.», «Hola.»): tras `filter_messages` el estado conserva solo los dos últimos y se obtiene la respuesta final.

💻 **Código** (reutiliza `llm`, `AIMessage`, `HumanMessage`)

```python
"""Lección 4.2 · Filtrar borrando mensajes del estado."""
from langchain_core.messages import RemoveMessage


def filter_messages(state: MessagesState) -> dict:
    """Borra todos los mensajes menos los 2 más recientes.

    Args:
        state: estado con el historial de mensajes.

    Returns:
        ``{"messages": [RemoveMessage, ...]}``; ``add_messages`` los elimina por ``id``.
    """
    delete_messages = [RemoveMessage(id=m.id) for m in state["messages"][:-2]]
    return {"messages": delete_messages}


def chat_model_node(state: MessagesState) -> dict:
    """Nodo: invoca al modelo con los mensajes que queden."""
    return {"messages": [llm.invoke(state["messages"])]}


builder = StateGraph(MessagesState)
builder.add_node("filter", filter_messages)
builder.add_node("chat_model", chat_model_node)
builder.add_edge(START, "filter")
builder.add_edge("filter", "chat_model")
builder.add_edge("chat_model", END)
graph = builder.compile()

# Lista con un preámbulo; los id son necesarios para poder borrar
messages = [AIMessage("Hola.", name="Bot", id="1")]
messages.append(HumanMessage("Hola.", name="Manuel", id="2"))
messages.append(AIMessage("¿Así que decías que estabas investigando mamíferos marinos?", name="Bot", id="3"))
messages.append(HumanMessage("Sí, conozco las ballenas. ¿Qué otros debería estudiar?", name="Manuel", id="4"))

output = graph.invoke({"messages": messages})
for m in output["messages"]:
    m.pretty_print()   # el preámbulo (ids 1 y 2) ya no está en el estado
```

### 4.3 Filtrar sin tocar el estado

🎓 **Teoría.** Si **no quieres modificar el estado**, basta con invocar al modelo con **un subconjunto** de la lista: aquí, solo `state["messages"][-1:]`. Se amplía la lista con la última salida y una pregunta nueva (sobre los narvales), se invoca y **el estado conserva todos los mensajes**, aunque el modelo solo vea el último. Para **confirmarlo** se abre la traza en LangSmith (proyecto `langchain-academy`): la entrada del modelo es solo «Cuéntame más sobre los narvales».

💻 **Código** (reutiliza `messages` y `output` de 4.2)

```python
"""Lección 4.3 · El modelo ve solo el último mensaje; el estado se conserva entero."""


def chat_model_node(state: MessagesState) -> dict:
    """Nodo: invoca al modelo únicamente con el último mensaje."""
    return {"messages": [llm.invoke(state["messages"][-1:])]}


builder = StateGraph(MessagesState)
builder.add_node("chat_model", chat_model_node)
builder.add_edge(START, "chat_model")
builder.add_edge("chat_model", END)
graph = builder.compile()

messages.append(output["messages"][-1])
messages.append(HumanMessage("¡Cuéntame más sobre los narvales!", name="Manuel"))
for m in messages:
    m.pretty_print()

output = graph.invoke({"messages": messages})
for m in output["messages"]:
    m.pretty_print()   # el estado conserva TODOS los mensajes; el modelo solo recibió el último
```

🔍 **Qué ha pasado.** Aquí **no se borra nada**: el filtrado afecta solo a lo que se envía al modelo. Es la opción más simple cuando el historial completo debe seguir disponible para otras partes del grafo.

### 4.4 Recortar por tokens: `trim_messages`

🎓 **Teoría.** Un enfoque complementario es el **recorte** (*trimming*): recorta mensajes según un **número de tokens**, relevante porque los LLM tienen **ventanas de contexto** de longitud limitada. Se importa `trim_messages` de `langchain_core` y se especifica `max_tokens`. Trucos: **`strategy="last"`** empieza por el mensaje más reciente; **`allow_partial=True`** permite cortar mensajes por la mitad. En el vídeo: sin parciales, de toda la lista solo se obtiene el último mensaje («Cuéntame dónde viven las orcas»); con parciales, parte del mensaje anterior. En LangSmith se ve que solo se pasó ese mensaje y que la ejecución fue **muy rápida** porque los tokens eran pocos.

💻 **Código** (reutiliza `messages`, `output`, `llm`)

```python
"""Lección 4.4 · Recortar el historial por número de tokens."""
from langchain_core.messages import trim_messages


def chat_model_node(state: MessagesState) -> dict:
    """Nodo: recorta el historial a un máximo de tokens antes de invocar al modelo."""
    recortados = trim_messages(
        state["messages"],
        max_tokens=100,                          # presupuesto de tokens
        strategy="last",                         # conserva los mensajes MÁS RECIENTES
        token_counter=ChatOpenAI(model="gpt-4o"),  # el propio modelo cuenta los tokens
        allow_partial=False,                     # no cortar mensajes por la mitad
    )
    return {"messages": [llm.invoke(recortados)]}


builder = StateGraph(MessagesState)
builder.add_node("chat_model", chat_model_node)
builder.add_edge(START, "chat_model")
builder.add_edge("chat_model", END)
graph = builder.compile()

messages.append(output["messages"][-1])
messages.append(HumanMessage("¡Cuéntame dónde viven las orcas!", name="Manuel"))

# Ejemplo de recorte aislado
print(trim_messages(messages, max_tokens=100, strategy="last",
                    token_counter=ChatOpenAI(model="gpt-4o"), allow_partial=False))

# Invocar con el recorte dentro del nodo
messages_out_trim = graph.invoke({"messages": messages})
```

⚠️ **Trampas del recorte**

- Con `token_counter=ChatOpenAI(...)`, la cuenta usa el *tokenizer* del modelo (para OpenAI, `tiktoken`, que puede necesitar red la primera vez). 📘 `trim_messages` admite también **`token_counter="approximate"`** (conteo aproximado y sin red, comprobado en `langchain-core 1.7.0`); el ejemplo final lo usa.
- Los tres métodos **no son equivalentes**: borrar (`RemoveMessage`) cambia el estado; filtrar (`[-1:]`) y recortar (`trim_messages`) solo cambian lo que ve el modelo.

📘 **Ampliación oficial (documentación de memoria de LangGraph).**

- La documentación recomienda `trim_messages(..., strategy="last", token_counter=count_tokens_approximately, max_tokens=128, start_on="human", end_on=("human", "tool"))`. `start_on` y `end_on` ayudan a que el historial recortado **empiece por un mensaje de usuario** y **no deje una llamada a herramienta sin su resultado**: *«la mayoría de los proveedores exigen que un mensaje del asistente con llamadas a herramientas vaya seguido de los mensajes `tool` correspondientes»*.
- Para vaciar **todos** los mensajes se usa `REMOVE_ALL_MESSAGES` (`from langgraph.graph.message import REMOVE_ALL_MESSAGES`, valor `"__remove_all__"`).
- La propia documentación avisa de que recortar o borrar mensajes **puede perder información**, y por eso existe el resumen (Lección 5). `count_tokens_approximately` se importa de `langchain_core.messages.utils`.
- Con LangChain v1, la forma «moderna» de resumir en agentes creados con `create_agent` es `SummarizationMiddleware` (se estudia en el Módulo 3 del curso «Introduction to LangChain»); este curso lo hace a mano con un nodo de LangGraph, que es lo que sigue.

### 📌 Conceptos de la Lección 4

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Coste de conversaciones largas** | Más tokens ⇒ más latencia y dinero | — |
| **Borrar (`RemoveMessage`)** | Elimina mensajes del **estado** por `id` | `[RemoveMessage(id=m.id) for m in msgs[:-2]]` |
| **Filtrar** | El modelo recibe un subconjunto; el estado no cambia | `llm.invoke(state["messages"][-1:])` |
| **Recortar (`trim_messages`)** | Limita por número de tokens | `trim_messages(msgs, max_tokens=100, strategy="last", …)` |
| **`strategy="last"`** | Conserva los mensajes más recientes | — |
| **`allow_partial`** | Permite cortar un mensaje por la mitad | `allow_partial=False` |
| **`token_counter`** | Quién cuenta los tokens (modelo, función o `"approximate"`) | `token_counter="approximate"` 📘 |
| **LangSmith para verificar** | Comprobar qué recibe realmente el modelo | Proyecto `langchain-academy` |

---

## Lección 5 · Chatbot con resumen de mensajes y memoria

**Objetivo:** **resumir** la conversación para mantener contexto largo sin gastar tokens de más.

### 5.1 La idea: un resumen continuo en el estado

🎓 **Teoría.** Un truco muy práctico: usar un LLM para producir un **resumen continuo** (*running summary*) de la conversación. Es otro medio de compresión que intenta **preservar la información** mejor que filtrar o recortar mensajes antiguos. Se usa `MessagesState` con una **clave nueva `summary`** que contendrá el resumen continuo. Se necesitan tres piezas:

| Pieza | Qué hace |
|---|---|
| **`call_model`** | Lee el resumen (si existe) y, si lo hay, lo antepone como mensaje de sistema; invoca al modelo y escribe la respuesta en `messages` |
| **`summarize_conversation`** | Si ya hay resumen, pide **ampliarlo** con los mensajes nuevos; si no, pide **crearlo**. Después **borra todos los mensajes salvo los 2 más recientes** (ajustable) con `RemoveMessage` y guarda el resumen en `summary` |
| **`should_continue`** (arista condicional) | Si hay **más de seis mensajes**, va a resumir; si no, termina (umbral arbitrario, ajustable) |

```
 START ─► conversation ──should_continue──► summarize_conversation ─► END
                  └──────(≤ 6 mensajes)────────────────────────────► END
```

💻 **Código** — `module-2/chatbot-summarization.ipynb`

```python
"""Lección 5.1 · Estado, nodo de conversación, nodo de resumen y arista condicional."""
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, RemoveMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, MessagesState
from typing_extensions import Literal

load_dotenv()

model = ChatOpenAI(model="gpt-4o", temperature=0)


class State(MessagesState):
    """Estado: los mensajes (con ``add_messages``) y un resumen continuo."""

    summary: str


def call_model(state: State) -> dict:
    """Nodo de conversación: antepone el resumen (si existe) a los mensajes.

    Args:
        state: estado con ``messages`` y, quizá, ``summary``.

    Returns:
        ``{"messages": respuesta}``.
    """
    # Obtener el resumen, si existe
    summary = state.get("summary", "")

    if summary:
        # Anteponerlo como mensaje de sistema a los mensajes más recientes
        system_message = f"Resumen de la conversación anterior: {summary}"
        messages = [SystemMessage(content=system_message)] + state["messages"]
    else:
        messages = state["messages"]

    response = model.invoke(messages)
    return {"messages": response}


def summarize_conversation(state: State) -> dict:
    """Nodo de resumen: crea o amplía el resumen y borra los mensajes antiguos.

    Args:
        state: estado con ``messages`` y, quizá, ``summary``.

    Returns:
        ``{"summary": nuevo_resumen, "messages": [RemoveMessage, ...]}``.
    """
    summary = state.get("summary", "")

    # Construir la petición de resumen
    if summary:
        summary_message = (
            f"Este es el resumen de la conversación hasta ahora: {summary}\n\n"
            "Amplíalo teniendo en cuenta los mensajes nuevos de arriba:"
        )
    else:
        summary_message = "Crea un resumen de la conversación de arriba:"

    # Añadir la petición al historial y pedir el resumen al modelo
    messages = state["messages"] + [HumanMessage(content=summary_message)]
    response = model.invoke(messages)

    # Borrar todos los mensajes menos los 2 más recientes
    delete_messages = [RemoveMessage(id=m.id) for m in state["messages"][:-2]]
    return {"summary": response.content, "messages": delete_messages}


def should_continue(state: State) -> Literal["summarize_conversation", END]:
    """Arista condicional: ¿resumir o terminar?

    Args:
        state: estado con ``messages``.

    Returns:
        ``"summarize_conversation"`` si hay más de seis mensajes; ``END`` en otro caso.
    """
    messages = state["messages"]
    if len(messages) > 6:
        return "summarize_conversation"
    return END
```

### 5.2 Compilar con memoria y conversar

🎓 **Teoría.** El estado es **transitorio para una única ejecución del grafo**; para conversaciones largas de varios turnos se usa persistencia: el *checkpointer* **`MemorySaver`**. Con él, en cada paso se guarda un *checkpoint* con el estado, agrupados en un **hilo** (`thread_id`). Al pasar un `thread_id`, se retoma donde se dejó **y solo hay que enviar el mensaje nuevo**: el *checkpointer* añade ese mensaje al estado guardado y se pasa **toda la conversación** al LLM. Se prueba: «Hola, soy …» → «¿Cómo me llamo?» → «Me gusta un equipo». Mientras haya **menos de seis mensajes no hay resumen**; al pasar el umbral se activa la ruta `summarize_conversation` y el resumen aparece en el estado: una **representación comprimida** de toda la conversación, y el estado vuelve a quedarse corto. Así la conversación puede continuar **indefinidamente**.

💻 **Código** (reutiliza `State`, `call_model`, `summarize_conversation`, `should_continue`)

```python
"""Lección 5.2 · Compilar con MemorySaver y conversar."""
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import START, StateGraph

# Definir el grafo
workflow = StateGraph(State)
workflow.add_node("conversation", call_model)
workflow.add_node(summarize_conversation)   # sin nombre explícito: usa el de la función

# Punto de entrada: la conversación
workflow.add_edge(START, "conversation")
workflow.add_conditional_edges("conversation", should_continue)
workflow.add_edge("summarize_conversation", END)

# Compilar con memoria
memory = MemorySaver()
graph = workflow.compile(checkpointer=memory)
print(graph.get_graph().draw_mermaid())

# Crear un hilo
config = {"configurable": {"thread_id": "1"}}

# Conversar (cada invocación envía SOLO el mensaje nuevo)
input_message = HumanMessage(content="¡Hola! Soy Manuel.")
output = graph.invoke({"messages": [input_message]}, config)
for m in output["messages"][-1:]:
    m.pretty_print()

input_message = HumanMessage(content="¿Cómo me llamo?")
output = graph.invoke({"messages": [input_message]}, config)
for m in output["messages"][-1:]:
    m.pretty_print()

input_message = HumanMessage(content="¡Me gusta el Racing de Ferrol!")
output = graph.invoke({"messages": [input_message]}, config)
for m in output["messages"][-1:]:
    m.pretty_print()

# Todavía no hay resumen (hay 6 mensajes, no MÁS de 6)
print(repr(graph.get_state(config).values.get("summary", "")))

# Una invocación más → se supera el umbral y se genera el resumen
input_message = HumanMessage(content="Me gusta mucho el Racing de Ferrol, ¿sabes quién es su entrenador?")
output = graph.invoke({"messages": [input_message]}, config)
for m in output["messages"][-1:]:
    m.pretty_print()

print(graph.get_state(config).values.get("summary", ""))
```

🔍 **Qué ha pasado.** Cada `invoke` es una ejecución independiente del grafo; **la memoria es el *checkpointer***. Mira las trazas de LangSmith (si las tienes activadas): la segunda invocación recibe en el modelo *toda* la conversación aunque tú solo enviaste «¿Cómo me llamo?». Al superar los 6 mensajes, la última invocación pasa por `summarize_conversation`, que envía la conversación completa al modelo y recibe un texto corto.

⚠️ **Trampas del resumen**

- El umbral es **«más de seis»** (`> 6`): con exactamente 6 mensajes todavía no se resume.
- Sin `id` en los mensajes, `RemoveMessage` no puede borrarlos; los mensajes que pasan por el grafo ya lo llevan.
- 📘 Tras borrar mensajes asegúrate de que el historial restante sea **válido para tu proveedor** (algunos exigen que empiece con un mensaje de usuario y que cada llamada a herramienta conserve su resultado). Aquí no hay herramientas, así que no es un problema.

### 📌 Conceptos de la Lección 5

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Resumen continuo** | Resumen que se amplía con cada tanda de mensajes | `class State(MessagesState): summary: str` |
| **Nodo de conversación** | Antepone el resumen y llama al modelo | `[SystemMessage(...)] + state["messages"]` |
| **Nodo de resumen** | Resume y borra los antiguos | `{"summary": …, "messages": [RemoveMessage…]}` |
| **Umbral** | Cuándo resumir (aquí, `> 6` mensajes) | `len(messages) > 6` |
| **Mensajes conservados** | Cuántos quedan tras resumir (aquí, 2) | `state["messages"][:-2]` |
| **`state.get("summary", "")`** | Lee una clave que quizá aún no exista | — |
| **Checkpointer + `thread_id`** | Persistencia entre invocaciones | `compile(checkpointer=MemorySaver())` |
| **`get_state(config)`** | Lee la instantánea actual del hilo | `graph.get_state(config).values` |
| **`add_node(función)`** | Registra un nodo con el nombre de la función | `workflow.add_node(summarize_conversation)` |

---

## Lección 6 · Chatbot con resumen y memoria externa

**Objetivo:** **persistir el estado en una base de datos externa** (SQLite) para que sobreviva entre sesiones.

### 6.1 El límite de `MemorySaver` y la solución

🎓 **Teoría.** El chatbot anterior admite conversaciones largas de dos formas: tiene memoria (un *checkpointer* en memoria) y resume los mensajes pasado cierto número. Su inconveniente: **no puede persistir indefinidamente**; solo vive durante la sesión del notebook (o del programa) porque el *checkpointer* está en memoria. LangGraph admite *checkpointers* con **bases de datos externas**; aquí se usa **SQLite** (base de datos SQL pequeña, rápida y muy popular, buen punto de partida) y se menciona **Postgres para producción**. Se conecta con `sqlite3.connect(...)`: con `":memory:"` funciona en RAM como antes; **con una ruta, se conecta a un archivo**.

💻 **Código** — `module-2/chatbot-external-memory.ipynb`

```python
"""Lección 6.1 · Conectar un SqliteSaver (reutiliza State, call_model, summarize_conversation, should_continue)."""
import sqlite3
from pathlib import Path

# En memoria (se pierde al terminar)
conn = sqlite3.connect(":memory:", check_same_thread=False)

# En disco. El notebook original descarga state_db/example.db con wget; aquí se crea uno propio.
Path("state_db").mkdir(exist_ok=True)
db_path = "state_db/example.db"
conn = sqlite3.connect(db_path, check_same_thread=False)

# El checkpointer
from langgraph.checkpoint.sqlite import SqliteSaver

memory = SqliteSaver(conn)
```

⚠️ **Trampa de datos externos.** El notebook original ejecuta `!wget` para bajar `module-2/state_db/example.db` del repositorio. **No hace falta**: SQLite **crea el archivo si no existe**. Si quisieras el del curso, descárgalo de `https://github.com/langchain-ai/langchain-academy/raw/main/module-2/state_db/example.db` y colócalo en `state_db/` de la raíz del curso.

### 6.2 Compilar el mismo chatbot con el nuevo *checkpointer*

🎓 **Teoría.** Es **el mismo chatbot** (mismo `State`, mismos nodos y misma arista condicional); solo cambia `compile(checkpointer=memory)`, con `memory` ahora el `SqliteSaver`. Se crea un hilo, se conversa y se obtiene el estado con **`get_state(config)`**, que devuelve un **`StateSnapshot`** con el conjunto actual de mensajes.

💻 **Código** (reutiliza `State`, nodos y `should_continue` de la Lección 5)

```python
"""Lección 6.2 · El mismo grafo, ahora con memoria en disco."""
workflow = StateGraph(State)
workflow.add_node("conversation", call_model)
workflow.add_node(summarize_conversation)
workflow.add_edge(START, "conversation")
workflow.add_conditional_edges("conversation", should_continue)
workflow.add_edge("summarize_conversation", END)

graph = workflow.compile(checkpointer=memory)   # ← SqliteSaver en lugar de MemorySaver

config = {"configurable": {"thread_id": "1"}}

for texto in ("¡Hola! Soy Manuel.", "¿Cómo me llamo?", "¡Me gusta el Racing de Ferrol!"):
    output = graph.invoke({"messages": [HumanMessage(content=texto)]}, config)
    for m in output["messages"][-1:]:
        m.pretty_print()

graph_state = graph.get_state(config)
print(graph_state)   # StateSnapshot(values={...}, next=(), config={...}, ...)
```

### 6.3 Persistencia entre sesiones

🎓 **Teoría.** La ventaja del *checkpointer* SQLite es que escribe en una base de datos **en disco**, así que **persiste en el tiempo**. En el vídeo se **reinicia el kernel** del notebook: con un *checkpointer* en memoria el historial se habría perdido. Con SQLite, basta con **volver a definir el grafo** (el notebook se reinició) y llamar a `get_state` con el mismo `thread_id`: **el estado guardado sigue ahí**, en una sesión nueva.

💻 **Código** (en un programa nuevo; vuelve a definir `State`, los nodos y `should_continue`)

```python
"""Lección 6.3 · Recuperar el estado tras «reiniciar» (nueva conexión, nuevo grafo)."""
conn = sqlite3.connect("state_db/example.db", check_same_thread=False)
memory = SqliteSaver(conn)
graph = workflow.compile(checkpointer=memory)   # el grafo se vuelve a compilar, pero el estado está en disco

config = {"configurable": {"thread_id": "1"}}
graph_state = graph.get_state(config)
print(graph_state)   # los mensajes de la «sesión» anterior siguen ahí
```

### 6.4 El chatbot en Studio

🖱️ **Pasos** (según el vídeo; el archivo `chatbot.py` de `module-2/studio/` es el mismo código del notebook)

| # | Acción | Resultado |
|---|---|---|
| 1 | En `langgraph.json` del módulo, declarar el grafo `chatbot` (`./chatbot.py:graph`) | La API empaqueta el código y **añade automáticamente su propia capa de persistencia** (Postgres en Studio) |
| 2 | Abrir Studio y crear un hilo; conversar («Hi, I am Lance» → «I like the 49ers»…) | El chatbot responde; cada hilo tiene su `thread_id` |
| 3 | Superar los 6 mensajes | Se ve en tiempo real cómo se alcanza el resumen y se borran mensajes antiguos |
| 4 | Crear un hilo nuevo y luego volver al anterior | La conversación **se retoma donde se dejó** (persistencia local) |

> Nota: el archivo original del curso solo lista los nombres de los archivos de Studio del módulo 2 (`chatbot.py`, `langgraph.json`, `requirements.txt`); su contenido no está en la carpeta. Por eso en Studio **no se pasa `checkpointer`** al compilar (lo aporta la API), como en el Módulo 1.

⚠️ **Trampa: dos capas de persistencia.** Si compilas con `SqliteSaver` **y** lo sirves con `langgraph dev`, la API gestiona su propia persistencia; no esperes que Studio lea tu archivo `.db`.

📘 **Ampliación oficial (documentación de LangGraph y del paquete).**

- **Producción:** *«En producción, usa un *checkpointer* respaldado por una base de datos»*: `PostgresSaver` (`langgraph-checkpoint-postgres`; asíncrono: `AsyncPostgresSaver`; llama a `setup()` la primera vez), `MongoDBSaver` (`langgraph-checkpoint-mongodb`) o `RedisSaver` (`langgraph-checkpoint-redis`).
- **Límite de `SqliteSaver`:** su documentación en el propio paquete (`langgraph-checkpoint-sqlite 3.1.2`) indica que está pensado para **usos ligeros y síncronos (demos y proyectos pequeños)** y que **no escala a varios hilos**; para uso asíncrono existe `AsyncSqliteSaver`.
- **Alternativa de ciclo de vida:** `SqliteSaver.from_conn_string("archivo.db")` es un **gestor de contexto** (`with … as memory:`) que abre y cierra la conexión por ti; `check_same_thread=False` es seguro porque la implementación usa un cerrojo.

### 📌 Conceptos de la Lección 6

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Checkpointer externo** | Guarda el estado fuera de la memoria del proceso | `SqliteSaver(conn)` |
| **SQLite** | Base de datos en un archivo; ideal para empezar | `sqlite3.connect("ruta.db", check_same_thread=False)` |
| **`":memory:"`** | Conexión SQLite que vive en RAM (se pierde) | `sqlite3.connect(":memory:")` |
| **`StateSnapshot`** | Instantánea del estado de un hilo | `graph.get_state(config)` |
| **Persistencia entre sesiones** | El estado sobrevive a reinicios (mismo `thread_id`) | — |
| **Persistencia de Studio** | La API aporta Postgres automáticamente | `langgraph dev` |
| **Postgres/Mongo/Redis** 📘 | *Checkpointers* para producción | `PostgresSaver` |

---

## Resumen del Módulo 2

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Esquema simple y flexible | `class S(TypedDict): campo: str` |
| Valores por defecto en el estado | `@dataclass class S: campo: str = ""` 📘 |
| Validar la **entrada** del grafo | `class S(BaseModel)` + `@field_validator` |
| Acumular (concatenar) en una lista | `campo: Annotated[list[int], operator.add]` |
| Combinar con una regla propia | `campo: Annotated[list[int], mi_reductor]` |
| Forzar un valor saltándose el reductor 📘 | `return {"campo": Overwrite(valor)}` |
| Añadir claves a un estado de mensajes | `class S(MessagesState): clave: str` |
| Reescribir un mensaje | Reenviarlo con el **mismo `id`** a `add_messages` |
| Borrar mensajes | `return {"messages": [RemoveMessage(id=m.id) for m in msgs[:-2]]}` |
| Estado interno que el usuario no ve | Esquema privado: `def nodo(state: A) -> Privado` |
| Filtrar entrada / salida | `StateGraph(Overall, input_schema=I, output_schema=O)` |
| Que el modelo vea solo lo último | `llm.invoke(state["messages"][-1:])` |
| Recortar por tokens | `trim_messages(msgs, max_tokens=N, strategy="last", token_counter="approximate")` |
| Resumir conversaciones | Clave `summary` + nodo que resume y borra + arista `len(msgs) > N` |
| Memoria en RAM / en disco | `MemorySaver()` / `SqliteSaver(sqlite3.connect("x.db", check_same_thread=False))` |
| Leer lo guardado de un hilo | `graph.get_state({"configurable": {"thread_id": "1"}})` |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| `InvalidUpdateError` | Dos nodos del mismo paso escriben la misma clave sin reductor: usa `Annotated[..., reductor]` |
| `TypeError` al concatenar con `None` | `operator.add` no admite `None`: escribe un reductor propio |
| Un valor inválido pasa sin error | `TypedDict` y `dataclass` no validan; usa Pydantic (solo valida la **entrada**) |
| `RemoveMessage` no borra nada | El mensaje no tiene `id` o la clave no usa `add_messages` |
| Historial inválido tras borrar | No dejes un `AIMessage` con `tool_calls` sin su `ToolMessage`; algunos proveedores exigen empezar por un mensaje de usuario |
| `trim_messages` falla sin red | El contador de tokens del modelo necesita su *tokenizer*: usa `token_counter="approximate"` |
| El estado sigue largo tras «filtrar» | `[-1:]` no borra: solo cambia lo que ve el modelo; usa `RemoveMessage` |
| El resumen no aparece | Hasta superar el umbral (`> 6` mensajes) no se activa `summarize_conversation` |
| El agente «olvida» al reiniciar | Estás usando `MemorySaver`; cambia a `SqliteSaver` (o Postgres en producción) |
| `StateGraph(..., input=…)` avisa de obsoleto | Usa `input_schema=` / `output_schema=` |
| `await`/`!wget` en un script | Son de Jupyter; aquí se sustituyen por Python normal |

### ✅ Lista de comprobación

- [ ] Vídeo «Module 2 Introduction» visto en la plataforma (sin transcripción)
- [ ] L1 State Schema: los tres esquemas probados y el `ValidationError` de Pydantic visto
- [ ] L2 State Reducers: `InvalidUpdateError`, `operator.add`, reductor propio y `RemoveMessage` ejecutados
- [ ] L3 Multiple Schemas: estado privado y filtros de entrada/salida
- [ ] L4 Trim and Filter: los tres métodos comparados (y, si tienes LangSmith, la traza revisada)
- [ ] L5 Chatbot con resumen: superado el umbral y leído `summary`
- [ ] L6 Memoria externa: reiniciado el programa y recuperado el hilo desde SQLite
- [ ] (Opcional) Chatbot probado en Studio · Encuesta del módulo
- [ ] Ejemplo final ejecutado (`esquemas`, `reductores`, `multiples`, `recorte`, `resumen`, `sqlite`)

---

## Ejemplo final integrador del Módulo 2

Un único programa, **Tutor de estudio con estado y memoria**, que reúne todo lo explicado en este documento. Está guardado también como archivo ejecutable: `02-Modulo-2-Ejemplo-Final.py` (misma carpeta).

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| `EstadoTypedDict`, `EstadoDataclass`, `EstadoPydantic`, `demo_esquemas()` | 1 | Tres esquemas de estado y su validación |
| `EstadoSobrescribe`, `EstadoAcumula`, `EstadoReductorPropio`, `reduce_list`, `demo_reductores()` | 2.1 – 2.4 | Sobrescritura, `InvalidUpdateError`, `operator.add`, reductor propio |
| Parte final de `demo_reductores()` | 2.5 – 2.6 | `add_messages`, reescritura por `id`, `RemoveMessage` |
| `EstadoGeneral`, `EstadoPrivado`, `EntradaPregunta`, `SalidaRespuesta`, `demo_esquemas_multiples()` | 3 | Estado privado, `input_schema`, `output_schema` |
| `demo_recorte()` | 4 | `RemoveMessage`, `[-1:]`, `trim_messages` |
| `State`, `construir_tutor()` (`call_model`, `summarize_conversation`, `should_continue`) | 5.1 | Resumen continuo en el estado y arista condicional |
| `demo_resumen()` con `MemorySaver` | 5.2 | Persistencia por `thread_id`, `get_state` |
| `abrir_checkpointer_sqlite()` y `demo_sqlite()` | 6 | `SqliteSaver`, estado que sobrevive entre «sesiones» |

### Código completo

```python
"""
EJEMPLO FINAL DEL MÓDULO 2 · Tutor de estudio con estado y memoria
===================================================================

Un único programa que reúne TODO lo explicado en el Módulo 2 de «Introduction to
LangGraph - Python». Primero se practican, sin modelo, las piezas del *estado*
(esquemas, reductores, esquemas múltiples) y de la gestión de mensajes; después se
construye un **tutor** con resumen continuo y memoria persistente:

    Lección 1 · State Schema ........ ``TypedDict`` / ``dataclass`` / Pydantic (``demo_esquemas``).
    Lección 2 · State Reducers ...... sobrescritura, ``InvalidUpdateError`` en ramas paralelas,
                                      ``operator.add``, reductor propio que tolera ``None``,
                                      ``add_messages`` (añadir, reescribir por ``id``) y
                                      ``RemoveMessage`` (``demo_reductores``).
    Lección 3 · Multiple Schemas .... estado privado y filtros ``input_schema`` / ``output_schema``
                                      (``demo_esquemas_multiples``).
    Lección 4 · Trim and Filter ..... ``RemoveMessage`` en un nodo, invocar con un subconjunto de
                                      mensajes y ``trim_messages`` (``demo_recorte``).
    Lección 5 · Chatbot con resumen . clave ``summary`` en el estado, nodo que resume y borra,
                                      arista condicional y ``MemorySaver`` (``demo_resumen``).
    Lección 6 · Memoria externa ..... ``SqliteSaver``: el estado sobrevive entre ejecuciones
                                      (``demo_sqlite``).

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY`` para ``recorte``,
  ``resumen`` y ``sqlite``. Las demos ``esquemas``, ``reductores`` y ``multiples`` NO necesitan clave.
* Paquetes: langgraph, langgraph-checkpoint-sqlite, langchain, langchain-openai, pydantic,
  python-dotenv.
* La demo ``sqlite`` crea (si no existe) ``state_db/tutor.db`` en la raíz del curso.

Uso
---
    python 02-Modulo-2-Ejemplo-Final.py                       # todas las demos
    python 02-Modulo-2-Ejemplo-Final.py esquemas reductores   # solo las que no usan modelo
    python 02-Modulo-2-Ejemplo-Final.py resumen               # tutor con resumen (memoria en RAM)
    python 02-Modulo-2-Ejemplo-Final.py sqlite                # tutor con memoria en disco
"""

import operator
import os
import random
import sqlite3
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, Literal

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import (
    AIMessage,
    AnyMessage,
    HumanMessage,
    RemoveMessage,
    SystemMessage,
    trim_messages,
)
from langgraph.checkpoint.memory import MemorySaver
from langgraph.errors import InvalidUpdateError
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.graph.message import add_messages
from pydantic import BaseModel, ValidationError, field_validator
from typing_extensions import TypedDict

load_dotenv()  # Busca el .env hacia arriba desde esta carpeta

# En Windows la consola puede no admitir ciertos símbolos: forzamos UTF-8.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Carpeta raíz del curso (esta carpeta está un nivel por debajo): las rutas NUNCA dependen
# del directorio desde el que se lance el script.
RAIZ_CURSO = Path(__file__).resolve().parent.parent
RUTA_BD = RAIZ_CURSO / "state_db" / "tutor.db"

# -----------------------------------------------------------------------------
# MODELO (se cambia en UNA sola línea)
# -----------------------------------------------------------------------------
# Por defecto, el del curso: OpenAI gpt-4o (con temperature=0).
# Alternativa con DeepSeek (requiere ``pip install langchain-deepseek`` y DEEPSEEK_API_KEY):
#     MODELO = "deepseek:deepseek-chat"
# Límites: no está probado con DeepSeek; el resumen y el chat no usan salida estructurada.
MODELO = "openai:gpt-4o"

MAX_TOKENS_RECORTE = 40   # presupuesto de tokens que se deja ver al modelo en la demo de recorte
UMBRAL_RESUMEN = 6        # se resume cuando el estado supera este número de mensajes (como en el curso)
MENSAJES_A_CONSERVAR = 2  # tras resumir, se conservan solo los N mensajes más recientes
INSTRUCCIONES = "Eres un tutor paciente. Responde siempre en español de España y de forma breve."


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


# =============================================================================
# LECCIÓN 1 · ESQUEMAS DE ESTADO: TypedDict, dataclass y Pydantic
# =============================================================================
class EstadoTypedDict(TypedDict):
    """Esquema con ``TypedDict``: flexible, SIN validación en ejecución."""

    name: str
    mood: Literal["contento", "triste"]


@dataclass
class EstadoDataclass:
    """Esquema con ``dataclass``: sintaxis concisa (``state.name``), sin validación en ejecución."""

    name: str
    mood: Literal["contento", "triste"]


class EstadoPydantic(BaseModel):
    """Esquema con Pydantic: VALIDA los datos de entrada del grafo."""

    name: str
    mood: str  # «contento» o «triste»

    @field_validator("mood")
    @classmethod
    def validar_mood(cls, valor: str) -> str:
        """Comprueba que el ánimo sea uno de los permitidos.

        Args:
            valor: texto recibido.

        Returns:
            El mismo valor si es válido.

        Raises:
            ValueError: si no es «contento» ni «triste».
        """
        if valor not in ("contento", "triste"):
            raise ValueError("El ánimo debe ser «contento» o «triste»")
        return valor


def decidir_animo(state) -> Literal["node_2", "node_3"]:
    """Arista condicional de juguete: reparte al 50 % entre los nodos 2 y 3.

    Args:
        state: estado actual (no se usa).

    Returns:
        ``"node_2"`` o ``"node_3"``.
    """
    return "node_2" if random.random() < 0.5 else "node_3"


def construir_grafo_animo(esquema, acceso_por_atributo: bool):
    """Construye el grafo ``node_1 → (node_2 | node_3)`` para cualquiera de los tres esquemas.

    Args:
        esquema: ``EstadoTypedDict``, ``EstadoDataclass`` o ``EstadoPydantic``.
        acceso_por_atributo: ``True`` para dataclass y Pydantic (``state.name``);
            ``False`` para ``TypedDict`` (``state["name"]``).

    Returns:
        Grafo compilado.
    """

    def node_1(state) -> dict:
        nombre = state.name if acceso_por_atributo else state["name"]
        return {"name": nombre + " está ..."}

    builder = StateGraph(esquema)
    builder.add_node("node_1", node_1)
    builder.add_node("node_2", lambda state: {"mood": "contento"})
    builder.add_node("node_3", lambda state: {"mood": "triste"})
    builder.add_edge(START, "node_1")
    builder.add_conditional_edges("node_1", decidir_animo)
    builder.add_edge("node_2", END)
    builder.add_edge("node_3", END)
    return builder.compile()


def demo_esquemas() -> None:
    """Lección 1: los tres esquemas y qué validan (o no) en ejecución."""
    print("\n===== Lección 1 · Esquemas de estado (sin modelo) =====")
    print("TypedDict →", construir_grafo_animo(EstadoTypedDict, False).invoke({"name": "Manuel"}))
    print("dataclass →", construir_grafo_animo(EstadoDataclass, True).invoke(EstadoDataclass("Manuel", "triste")))

    # Ni TypedDict ni dataclass comprueban el tipo en ejecución: «enfadado» pasa sin error.
    print("dataclass con valor inválido (sin error):", EstadoDataclass(name="Manuel", mood="enfadado"))

    # Pydantic sí valida: el estado inválido lanza ValidationError.
    try:
        EstadoPydantic(name="Manuel", mood="enfadado")
    except ValidationError as error:
        print("Pydantic rechaza «enfadado»:", error.errors()[0]["msg"])

    grafo = construir_grafo_animo(EstadoPydantic, True)
    print("Pydantic válido →", grafo.invoke(EstadoPydantic(name="Manuel", mood="triste")))
    try:  # la validación del grafo se aplica a la ENTRADA
        grafo.invoke({"name": "Manuel", "mood": "enfadado"})
    except ValidationError:
        print("El grafo también rechaza una entrada inválida.")
    print("(La salida del grafo es un diccionario, no una instancia del modelo Pydantic.)")


# =============================================================================
# LECCIÓN 2 · REDUCTORES
# =============================================================================
def reduce_list(left: list | None, right: list | None) -> list:
    """Reductor propio: combina dos listas tolerando ``None`` en cualquiera de ellas.

    Args:
        left: lista que ya hay en el estado, o ``None``.
        right: lista de la actualización, o ``None``.

    Returns:
        Una lista nueva con los elementos de ambas (``None`` cuenta como lista vacía).
    """
    return (left or []) + (right or [])


class EstadoSobrescribe(TypedDict):
    """Sin reductor: cada actualización SOBRESCRIBE el valor."""

    foo: int


class EstadoAcumula(TypedDict):
    """Con ``operator.add``: las listas se CONCATENAN."""

    foo: Annotated[list[int], operator.add]


class EstadoReductorPropio(TypedDict):
    """Con un reductor propio que tolera ``None``."""

    foo: Annotated[list[int], reduce_list]


def construir_ramas_paralelas(esquema, lista: bool):
    """Grafo ``node_1 → (node_2 ‖ node_3)`` donde ambos nodos finales escriben la MISMA clave.

    Args:
        esquema: esquema de estado con la clave ``foo``.
        lista: ``True`` si ``foo`` es una lista (cada nodo añade ``[último + 1]``).

    Returns:
        Grafo compilado.
    """

    def incrementar(state) -> dict:
        return {"foo": [state["foo"][-1] + 1]} if lista else {"foo": state["foo"] + 1}

    builder = StateGraph(esquema)
    for nombre in ("node_1", "node_2", "node_3"):
        builder.add_node(nombre, incrementar)
    builder.add_edge(START, "node_1")
    builder.add_edge("node_1", "node_2")   # node_2 y node_3 se ejecutan en el MISMO paso (en paralelo)
    builder.add_edge("node_1", "node_3")
    builder.add_edge("node_2", END)
    builder.add_edge("node_3", END)
    return builder.compile()


def demo_reductores() -> None:
    """Lección 2: sobrescritura, ramas paralelas, reductores y manejo de mensajes por ``id``."""
    print("\n===== Lección 2 · Reductores (sin modelo) =====")

    # 2.1 Sin reductor se sobrescribe: foo pasa de 1 a 2.
    builder = StateGraph(EstadoSobrescribe)
    builder.add_node("node_1", lambda state: {"foo": state["foo"] + 1})
    builder.add_edge(START, "node_1")
    builder.add_edge("node_1", END)
    print("Sobrescritura:", builder.compile().invoke({"foo": 1}))

    # 2.2 Dos nodos paralelos escriben la misma clave sin reductor → ambigüedad → error.
    try:
        construir_ramas_paralelas(EstadoSobrescribe, lista=False).invoke({"foo": 1})
    except InvalidUpdateError as error:
        print("InvalidUpdateError (sin reductor, ramas paralelas):", str(error).splitlines()[0])

    # 2.3 Con operator.add las dos escrituras se concatenan y no hay conflicto.
    print("operator.add:", construir_ramas_paralelas(EstadoAcumula, lista=True).invoke({"foo": [1]}))

    # 2.4 Un valor None rompe operator.add, pero no el reductor propio.
    def node_1(state) -> dict:
        return {"foo": [2]}

    for esquema in (EstadoAcumula, EstadoReductorPropio):
        builder = StateGraph(esquema)
        builder.add_node("node_1", node_1)
        builder.add_edge(START, "node_1")
        builder.add_edge("node_1", END)
        try:
            print(f"{esquema.__name__} con None →", builder.compile().invoke({"foo": None}))
        except TypeError as error:
            print(f"{esquema.__name__} con None → TypeError: {error}")

    # 2.5 add_messages: añadir, reescribir por id y borrar con RemoveMessage.
    inicial = [AIMessage("¡Hola! ¿En qué puedo ayudarte?", name="Modelo", id="1"),
               HumanMessage("Busco información sobre biología marina.", name="Manuel", id="2")]
    print("añadir  →", [m.content for m in add_messages(inicial, AIMessage("¿Qué te interesa?", id="3"))])
    print("reescribir (mismo id=2) →",
          [m.content for m in add_messages(inicial, HumanMessage("Busco información sobre ballenas.", id="2"))])
    mensajes = [AIMessage("Hola.", id="1"), HumanMessage("Hola.", id="2"),
                AIMessage("¿Dices que investigabas mamíferos marinos?", id="3"),
                HumanMessage("Sí, conozco las ballenas. ¿Qué otros debería estudiar?", id="4")]
    borrar = [RemoveMessage(id=m.id) for m in mensajes[:-2]]
    print("RemoveMessage → quedan:", [m.id for m in add_messages(mensajes, borrar)])


# =============================================================================
# LECCIÓN 3 · ESQUEMAS MÚLTIPLES: estado privado y filtros de entrada/salida
# =============================================================================
class EstadoGeneral(TypedDict):
    """Estado global (el que se devuelve al usuario salvo que se filtre)."""

    foo: int


class EstadoPrivado(TypedDict):
    """Estado privado: solo lo intercambian los nodos; no forma parte del estado global."""

    baz: int


class EntradaPregunta(TypedDict):
    """Filtro de entrada: el usuario solo aporta la pregunta."""

    question: str


class SalidaRespuesta(TypedDict):
    """Filtro de salida: el usuario solo recibe la respuesta."""

    answer: str


class EstadoCompleto(TypedDict):
    """Estado interno completo con notas que el usuario no ve."""

    question: str
    answer: str
    notes: str


def demo_esquemas_multiples() -> None:
    """Lección 3: estado privado entre nodos y filtros ``input_schema`` / ``output_schema``."""
    print("\n===== Lección 3 · Esquemas múltiples (sin modelo) =====")

    # 3.1 Estado privado: node_1 escribe «baz» (privado) y node_2 lo lee y escribe «foo».
    def node_1(state: EstadoGeneral) -> EstadoPrivado:
        return {"baz": state["foo"] + 1}

    def node_2(state: EstadoPrivado) -> EstadoGeneral:
        return {"foo": state["baz"] + 1}

    builder = StateGraph(EstadoGeneral)
    builder.add_node("node_1", node_1)
    builder.add_node("node_2", node_2)
    builder.add_edge(START, "node_1")
    builder.add_edge("node_1", "node_2")
    builder.add_edge("node_2", END)
    print("Estado privado → la salida solo trae «foo»:", builder.compile().invoke({"foo": 1}))

    # 3.2 Sin filtros se devuelve el estado completo, con las notas internas.
    def pensar(state: EstadoCompleto) -> dict:
        return {"answer": "adiós", "notes": "... el usuario se llama Manuel"}

    def responder(state: EstadoCompleto) -> dict:
        return {"answer": "adiós, Manuel"}

    sin_filtros = StateGraph(EstadoCompleto)
    sin_filtros.add_node("thinking_node", pensar)
    sin_filtros.add_node("answer_node", responder)
    sin_filtros.add_edge(START, "thinking_node")
    sin_filtros.add_edge("thinking_node", "answer_node")
    sin_filtros.add_edge("answer_node", END)
    print("Sin filtros   →", sin_filtros.compile().invoke({"question": "hola"}))

    # 3.3 Con input_schema y output_schema el usuario solo ve pregunta → respuesta.
    con_filtros = StateGraph(EstadoCompleto, input_schema=EntradaPregunta, output_schema=SalidaRespuesta)
    con_filtros.add_node("thinking_node", pensar)
    con_filtros.add_node("answer_node", responder)
    con_filtros.add_edge(START, "thinking_node")
    con_filtros.add_edge("thinking_node", "answer_node")
    con_filtros.add_edge("answer_node", END)
    print("Con filtros   →", con_filtros.compile().invoke({"question": "hola"}))


# =============================================================================
# LECCIÓN 4 · RECORTAR Y FILTRAR MENSAJES
# =============================================================================
def mensajes_de_ejemplo() -> list[AnyMessage]:
    """Conversación de ejemplo con un preámbulo inútil al principio.

    Returns:
        Lista de mensajes con ``id`` (necesarios para poder borrarlos).
    """
    return [AIMessage("Hola.", name="Tutor", id="1"),
            HumanMessage("Hola.", name="Manuel", id="2"),
            AIMessage("¿Dices que estabas investigando mamíferos marinos?", name="Tutor", id="3"),
            HumanMessage("Sí, conozco las ballenas. ¿Qué otros debería estudiar?", name="Manuel", id="4")]


def demo_recorte() -> None:
    """Lección 4: tres formas de reducir lo que ve el modelo (borrar, filtrar y recortar)."""
    print("\n===== Lección 4 · Recortar y filtrar mensajes =====")
    llm = obtener_modelo()

    # 4.1 Borrar de verdad del estado con RemoveMessage (y el reductor add_messages).
    def filtrar(state: MessagesState) -> dict:
        return {"messages": [RemoveMessage(id=m.id) for m in state["messages"][:-2]]}

    def nodo_chat(state: MessagesState) -> dict:
        return {"messages": [llm.invoke(state["messages"])]}

    builder = StateGraph(MessagesState)
    builder.add_node("filter", filtrar)
    builder.add_node("chat_model", nodo_chat)
    builder.add_edge(START, "filter")
    builder.add_edge("filter", "chat_model")
    builder.add_edge("chat_model", END)
    salida = builder.compile().invoke({"messages": mensajes_de_ejemplo()})
    print("RemoveMessage → el estado queda con", len(salida["messages"]), "mensajes (2 + la respuesta):")
    for m in salida["messages"]:
        m.pretty_print()

    # 4.2 Filtrar SIN tocar el estado: el modelo solo ve el último mensaje.
    def nodo_ultimo(state: MessagesState) -> dict:
        return {"messages": [llm.invoke(state["messages"][-1:])]}

    builder = StateGraph(MessagesState)
    builder.add_node("chat_model", nodo_ultimo)
    builder.add_edge(START, "chat_model")
    builder.add_edge("chat_model", END)
    mensajes = mensajes_de_ejemplo() + [HumanMessage("Cuéntame más sobre los narvales.", name="Manuel")]
    salida = builder.compile().invoke({"messages": mensajes})
    print(f"Último mensaje → el estado conserva {len(salida['messages'])} mensajes; el modelo solo vio 1.")

    # 4.3 Recortar por tokens con trim_messages. En el curso el contador es el propio modelo
    # (token_counter=ChatOpenAI(...)); aquí se usa el contador aproximado, que funciona sin red.
    def recortar(mensajes: list[AnyMessage]) -> list[AnyMessage]:
        return trim_messages(mensajes, max_tokens=MAX_TOKENS_RECORTE, strategy="last",
                             token_counter="approximate", allow_partial=False)

    mensajes.append(HumanMessage("Cuéntame dónde viven las orcas.", name="Manuel"))
    print(f"trim_messages (max_tokens={MAX_TOKENS_RECORTE}): de {len(mensajes)} mensajes "
          f"se conservan {len(recortar(mensajes))}.")

    def nodo_recorte(state: MessagesState) -> dict:
        return {"messages": [llm.invoke(recortar(state["messages"]))]}

    builder = StateGraph(MessagesState)
    builder.add_node("chat_model", nodo_recorte)
    builder.add_edge(START, "chat_model")
    builder.add_edge("chat_model", END)
    builder.compile().invoke({"messages": mensajes})
    print("El nodo invocó al modelo con la lista recortada (el estado sigue completo).")


# =============================================================================
# LECCIONES 5 y 6 · TUTOR CON RESUMEN CONTINUO Y MEMORIA
# =============================================================================
class State(MessagesState):
    """Estado del tutor: los mensajes (``add_messages``) y un resumen continuo."""

    summary: str


def construir_tutor(modelo, checkpointer):
    """Construye el tutor: conversa y, si el historial es largo, lo resume y lo poda.

    Args:
        modelo: modelo de chat.
        checkpointer: ``MemorySaver`` (RAM) o ``SqliteSaver`` (disco).

    Returns:
        Grafo compilado con el *checkpointer* indicado.
    """

    def call_model(state: State) -> dict:
        """Nodo de conversación: inyecta el resumen (si existe) antes de los mensajes."""
        mensajes = [SystemMessage(content=INSTRUCCIONES)]
        resumen = state.get("summary", "")
        if resumen:
            mensajes.append(SystemMessage(content=f"Resumen de la conversación anterior: {resumen}"))
        return {"messages": modelo.invoke(mensajes + state["messages"])}

    def summarize_conversation(state: State) -> dict:
        """Nodo de resumen: crea o amplía el resumen y borra los mensajes antiguos."""
        resumen = state.get("summary", "")
        if resumen:
            peticion = (f"Este es el resumen de la conversación hasta ahora: {resumen}\n\n"
                        "Amplíalo teniendo en cuenta los mensajes nuevos de arriba:")
        else:
            peticion = "Crea un resumen de la conversación de arriba:"
        respuesta = modelo.invoke(state["messages"] + [HumanMessage(content=peticion)])
        # Se borran todos los mensajes menos los más recientes (el ``id`` identifica cada uno).
        borrar = [RemoveMessage(id=m.id) for m in state["messages"][:-MENSAJES_A_CONSERVAR]]
        return {"summary": respuesta.content, "messages": borrar}

    def should_continue(state: State) -> Literal["summarize_conversation", "__end__"]:
        """Arista condicional: resume si hay más de ``UMBRAL_RESUMEN`` mensajes; si no, termina."""
        return "summarize_conversation" if len(state["messages"]) > UMBRAL_RESUMEN else END

    workflow = StateGraph(State)
    workflow.add_node("conversation", call_model)
    workflow.add_node(summarize_conversation)       # el nombre del nodo es el de la función
    workflow.add_edge(START, "conversation")
    workflow.add_conditional_edges("conversation", should_continue)
    workflow.add_edge("summarize_conversation", END)
    return workflow.compile(checkpointer=checkpointer)


def conversar(grafo, config: dict, texto: str) -> None:
    """Envía un mensaje al tutor e imprime su respuesta.

    Args:
        grafo: tutor compilado.
        config: configuración con el ``thread_id``.
        texto: mensaje del usuario.
    """
    print(f"\n> Tú: {texto}")
    salida = grafo.invoke({"messages": [HumanMessage(content=texto)]}, config)
    salida["messages"][-1].pretty_print()


def demo_resumen() -> None:
    """Lección 5: resumen continuo con memoria en RAM (se pierde al terminar el programa)."""
    print("\n===== Lección 5 · Tutor con resumen y MemorySaver =====")
    tutor = construir_tutor(obtener_modelo(), MemorySaver())
    config = {"configurable": {"thread_id": "1"}}
    for texto in ("¡Hola! Soy Manuel.", "¿Cómo me llamo?", "Me gusta el Racing de Ferrol.",
                  "Me gusta mucho Racing de Ferrol, ¿sabes quién es su entrenador?"):
        conversar(tutor, config, texto)
        print("  (resumen actual:", repr(tutor.get_state(config).values.get("summary", "")), ")")


def abrir_checkpointer_sqlite(ruta: Path):
    """Abre (o crea) la base de datos SQLite y devuelve un ``SqliteSaver``.

    Args:
        ruta: archivo de la base de datos.

    Returns:
        Tupla ``(conexión, SqliteSaver)``; hay que cerrar la conexión al terminar.
    """
    from langgraph.checkpoint.sqlite import SqliteSaver

    ruta.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(ruta), check_same_thread=False)
    return conn, SqliteSaver(conn)


def demo_sqlite() -> None:
    """Lección 6: memoria en disco; cada ejecución del programa continúa el mismo hilo."""
    print("\n===== Lección 6 · Tutor con memoria externa (SQLite) =====")
    try:
        import langgraph.checkpoint.sqlite  # noqa: F401
    except ImportError:
        print("Se omite: falta el paquete langgraph-checkpoint-sqlite (pip install langgraph-checkpoint-sqlite).")
        return

    config = {"configurable": {"thread_id": "tutor-sqlite"}}

    # «Sesión» 1: abrimos la base de datos y conversamos.
    conn, memoria = abrir_checkpointer_sqlite(RUTA_BD)
    tutor = construir_tutor(obtener_modelo(), memoria)
    previos = len(tutor.get_state(config).values.get("messages", []))
    print(f"Base de datos: {RUTA_BD}\nMensajes ya guardados en el hilo de ejecuciones anteriores: {previos}")
    conversar(tutor, config, "Hola, soy Manuel. ¿Qué recuerdas de mí?")
    conn.close()

    # «Sesión» 2: conexión y grafo NUEVOS (como tras reiniciar el notebook); el estado sigue en disco.
    conn, memoria = abrir_checkpointer_sqlite(RUTA_BD)
    tutor = construir_tutor(obtener_modelo(), memoria)
    estado = tutor.get_state(config)
    print(f"\nTras «reiniciar»: el hilo conserva {len(estado.values['messages'])} mensajes "
          f"y resumen = {estado.values.get('summary', '') != ''}.")
    conn.close()
    print("Para empezar de cero, borra el archivo anterior o usa otro thread_id.")


# =============================================================================
# PUNTO DE ENTRADA
# =============================================================================
DEMOS_SIN_MODELO = {"esquemas": demo_esquemas, "reductores": demo_reductores, "multiples": demo_esquemas_multiples}
DEMOS_CON_MODELO = {"recorte": demo_recorte, "resumen": demo_resumen, "sqlite": demo_sqlite}


def main(argumentos: list[str]) -> None:
    """Ejecuta las demos pedidas (o todas si no se indica ninguna).

    Args:
        argumentos: nombres de demo: esquemas, reductores, multiples, recorte, resumen, sqlite.
    """
    todas = {**DEMOS_SIN_MODELO, **DEMOS_CON_MODELO}
    pedidas = [a for a in argumentos if a in todas] or list(todas)
    desconocidas = [a for a in argumentos if a not in todas]
    if desconocidas:
        print(f"Demos desconocidas: {desconocidas}. Disponibles: {list(todas)}")
    for nombre in pedidas:
        if nombre in DEMOS_CON_MODELO and not hay_clave():
            print(f"\nSe omite «{nombre}»: falta la clave del proveedor de {MODELO} en el .env.")
        else:
            todas[nombre]()


if __name__ == "__main__":
    main(sys.argv[1:])
```

### Cómo ejecutarlo

```bash
cd "4- Introduction to LangGraph - Python/02-Modulo-2-Estado-y-Memoria"
python 02-Modulo-2-Ejemplo-Final.py esquemas reductores multiples   # sin clave
python 02-Modulo-2-Ejemplo-Final.py recorte                          # con OPENAI_API_KEY
python 02-Modulo-2-Ejemplo-Final.py resumen                          # tutor con resumen (RAM)
python 02-Modulo-2-Ejemplo-Final.py sqlite                           # tutor con memoria en disco
python 02-Modulo-2-Ejemplo-Final.py                                  # todas las demos
```

🔍 **Qué verás:** las demos sin modelo imprimen los resultados de cada concepto (incluido el `InvalidUpdateError`). `resumen` muestra cómo el campo `summary` aparece al superar los 6 mensajes. En `sqlite`, la primera línea indica **cuántos mensajes había ya en el hilo** de ejecuciones anteriores: **ejecútalo dos veces** para ver la persistencia real.

⚠️ `sqlite` crea `state_db/tutor.db` en la **raíz del curso**; borra ese archivo para empezar de cero. Los modelos pueden variar entre ejecuciones. Para DeepSeek cambia `MODELO` (ver la cabecera); no está probado.

---

## Fuentes

**Del curso**
- Transcripciones oficiales y notebooks de `langchain-ai/langchain-academy` (`module-2/`), recogidos en `_archivo/transcripciones-originales/02-Modulo-2-Estado-y-Memoria.md`.
- Página del curso: <https://academy.langchain.com/courses/take/intro-to-langgraph>.

**Documentación oficial consultada para los apartados 📘**
- Graph API (esquemas, reductores, `Overwrite`, Pydantic): <https://docs.langchain.com/oss/python/langgraph/graph-api> y <https://docs.langchain.com/oss/python/langgraph/use-graph-api>
- Memoria de corto plazo (recortar, borrar, resumir, *checkpointers* de producción): <https://docs.langchain.com/oss/python/langgraph/add-memory>
- Persistencia: <https://docs.langchain.com/oss/python/langgraph/persistence>
- Referencia de `SqliteSaver`: <https://reference.langchain.com/python/langgraph.checkpoint.sqlite/SqliteSaver> (y su docstring en el paquete `langgraph-checkpoint-sqlite`)

**Siguiente:** [Módulo 3 · UX y Human-in-the-Loop](../03-Modulo-3-UX-y-Human-in-the-Loop/03-Modulo-3-UX-y-Human-in-the-Loop-ESTUDIO.md).

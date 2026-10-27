# Módulo 5 · Memoria a largo plazo — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** todos los *system prompts*, mensajes de ejemplo y mensajes de salida de este documento y de su ejemplo final están en **español de España**, y los prompts piden al modelo que responda en ese idioma. Los **nombres** de funciones, nodos, esquemas y claves (`call_model`, `write_memory`, `UserProfile`, `ToDo`, `update_todos`, `task_mAIstro`…) se mantienen en inglés porque son identificadores técnicos; también los valores `"not started"`, `"in progress"`, `"done"`, `"archived"` del estado de una tarea, que forman parte del esquema.

> 📁 **Dónde ejecutar:** los fragmentos de las lecciones asumen que los ejecutas desde la **carpeta raíz del curso** con el entorno activado; los notebooks originales se sustituyen por *scripts* de Python. El ejemplo final (`05-Modulo-5-Ejemplo-Final.py`) funciona **lanzado desde cualquier carpeta**. Guía de preparación: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> **Curso:** *Introduction to LangGraph - Python* (LangChain Academy) · **Módulo 5**
> **Qué es este documento:** reorganización *práctica* de `05-Modulo-5-Memoria-a-Largo-Plazo.md` (que se conserva intacto en `_archivo/transcripciones-originales/`, con las transcripciones completas y el código original en inglés).
> **Fuentes:** transcripciones oficiales, notebooks de `langchain-ai/langchain-academy` (`module-5/`) y, donde se indica con 📘, la documentación oficial o lo comprobado ejecutándolo. La lección 1 y el vídeo de introducción no tienen notebook.
> **Idioma del código:** comentarios, docstrings, *prompts* y mensajes al modelo en español de España (en el curso original están en inglés).
> **Requisito previo:** [Módulo 2](../02-Modulo-2-Estado-y-Memoria/02-Modulo-2-Estado-y-Memoria-ESTUDIO.md) (*checkpointers* y memoria **dentro** del hilo) y [Módulo 4](../04-Modulo-4-Construyendo-tu-Asistente/04-Modulo-4-Construyendo-tu-Asistente-ESTUDIO.md) (salida estructurada con `with_structured_output`).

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

> ⚠️ **De notebook a script.** Se han quitado `%pip install`, `getpass`/`_set_env` (las claves vienen del `.env` con `load_dotenv()`) y `display(Image(...draw_mermaid_png()))` (se sustituye por `print(graph.get_graph().draw_mermaid())`). Los fragmentos de una misma lección **se acumulan**: cada bloque dice de cuál depende.
>
> ⚠️ **Nombres que cambian respecto al notebook.** Los notebooks de este módulo repiten los mismos nombres con contenido distinto (`MODEL_SYSTEM_MESSAGE`, `TRUSTCALL_INSTRUCTION`, el esquema `UserProfile`…). Aquí, para que el ejemplo final quepa en **un solo archivo**, el *prompt* de cada variante lleva un sufijo (`_COLECCION`, `_AGENTE`…) y el perfil de tipo `TypedDict` se llama `UserProfileDict`. El resto de nombres es el del curso.

### Índice

| # | Lección | Qué aprenderás |
|---|---|---|
| 1 | [Memoria a corto vs. largo plazo](#lección-1--memoria-a-corto-vs-largo-plazo) | Tipos de memoria (semántica, episódica, procedimental), perfil frente a colección, cuándo escribir |
| 2 | [LangGraph Store](#lección-2--langgraph-store) | `put`, `get`, `search` y un chatbot con memoria entre hilos |
| 3 | [Memory Schema + Profile](#lección-3--memory-schema--profile) | Salida estructurada y **Trustcall** para mantener un perfil |
| 4 | [Memory Schema + Collection](#lección-4--memory-schema--collection) | Una colección de memorias con `enable_inserts` |
| 5 | [Agente con memoria a largo plazo](#lección-5--agente-con-memoria-a-largo-plazo) | **task_mAIstro**: perfil, tareas e instrucciones |
| – | [Resumen](#resumen-del-módulo-5) | Chuleta, trampas y checklist |
| – | [Ejemplo final integrador](#ejemplo-final-integrador-del-módulo-5) | Un programa con todo lo visto |

---

## 0 · Preparación específica del Módulo 5

| Necesidad | Para qué |
|---|---|
| Todo lo de los Módulos 1–4 (entorno, `.env`, `OPENAI_API_KEY`) | Base |
| Paquete **`trustcall`** (está en `requirements.txt`) | El extractor que actualiza esquemas con parches JSON (lecciones 3–5) |
| (Opcional) `LANGSMITH_API_KEY` | Ver las trazas de Trustcall (`extract` → `validate` → `patch`) y de task_mAIstro |

La demo `store` del ejemplo final y la lección 2.1 **no necesitan modelo ni claves**. **No hace falta Tavily** en este módulo.

⚠️ **Coste.** Cada turno de los chatbots hace **dos llamadas** al modelo (responder y escribir la memoria), y con Trustcall la escritura puede encadenar varias (extraer, validar, parchear). task_mAIstro añade la decisión y la actualización. El vídeo no da cifras para este módulo.

⚠️ **Python.** El curso pide Python >3.11 y <3.14 (ver la [Bienvenida](../00-Bienvenida-y-preparacion.md)). `trustcall` (y sus dependencias `jsonpatch` y `dydantic`) **no se han probado en Python 3.14** en este trabajo; las pruebas se hicieron con Python 3.13 y `trustcall 0.0.39`.

---

## Mapa mental del módulo

```
 CORTO PLAZO (dentro del hilo)  ─►  checkpointer  ─►  historial del chat      (Módulo 2)
 LARGO PLAZO (entre hilos)      ─►  STORE         ─►  memorias del USUARIO    (este módulo)
                                       │
            namespace (directorio) ────┤  ("memory", user_id)
            clave     (archivo)    ────┤  "user_memory"  |  UUID
            valor     (diccionario)────┘  {"memory": "..."}
 TIPOS DE MEMORIA                          FORMAS DE GUARDARLA
   semántica ... hechos            ────►     PERFIL ......... un documento que se actualiza  (L.3)
   episódica .. acciones pasadas             COLECCIÓN ...... muchos documentos, clave UUID  (L.4)
   procedimental . instrucciones   ────►     INSTRUCCIONES .. el propio prompt que se reescribe (L.5)
 CUÁNDO ESCRIBIR:  en el camino caliente (mientras chateas)  |  en segundo plano
                                       │
                                       ▼
 TRUSTCALL: el LLM propone solo un PARCHE JSON → se valida → se corrige si falla  (L.3-5)
                                       │
                                       ▼
 task_mAIstro (L.5):  task_mAIstro ──► ¿actualizar? ──► update_profile | update_todos | update_instructions
                           ▲__________________ cada llamada a herramienta se cierra con su ToolMessage ____|
```

---

## Lección 1 · Memoria a corto vs. largo plazo

**Objetivo:** distinguir la memoria **dentro** del hilo y la memoria **entre** hilos, y conocer los tipos de memoria a largo plazo y cuándo escribirlos. Esta lección **no tiene notebook**: es el marco conceptual.

### 1.1 Qué es la memoria y los dos alcances

🎓 **Teoría.** La definición clásica de las ciencias cognitivas: la memoria es una función cognitiva que permite **almacenar, recuperar y usar información** para comprender el presente y el futuro. En una aplicación de IA se piensa de dos formas:

| | Memoria a **corto plazo** | Memoria a **largo plazo** |
|---|---|---|
| Alcance | Dentro de **una sesión o hilo** | **Entre** sesiones o hilos del mismo usuario |
| Ejemplo | El historial de una conversación | Perfil, preferencias o tareas del usuario |
| Mecanismo en LangGraph | ***Checkpointing*** (Módulo 2) | **LangGraph Store** (este módulo) |

En ambos casos se toma la información y se **pasa a un LLM** para obtener respuestas personalizadas. De la memoria a corto plazo ya se habló: gestionarla suele ser gestionar historiales de chat (**filtrar**/truncar los mensajes antiguos o **resumirlos**).

El vídeo abre con **Task Maestro**, una aplicación de lista de tareas que el ponente usa a diario y que se construye desde cero a lo largo del módulo: se le da información personal (actualiza el perfil), preferencias para crear tareas (actualiza instrucciones) y tareas en lenguaje natural (las añade y las edita). Se ejecuta en Studio en su portátil, así que perfil, instrucciones y tareas se guardan **localmente**. Preguntarle «¿qué tengo que hacer esta tarde?» funciona porque tiene las tareas en memoria y sabe quién es el usuario.

### 1.2 Dos preguntas: ¿qué tipo? y ¿cuándo?

🎓 **Teoría.** Para pensar la memoria a largo plazo, el vídeo propone dos preguntas: **¿qué tipo de memoria** nos importa? y **¿cuándo** se actualiza?

**Tipos** (los de la memoria humana, trasladados a agentes; el vídeo cita el artículo **CoALA**):

| Tipo | En personas | En agentes | Ejemplo del módulo |
|---|---|---|---|
| **Semántica** | Hechos: lo aprendido, el modelo de bici que tengo | Hechos sobre un usuario o las tareas de una lista | Perfil del usuario, lista de tareas |
| **Episódica** | Experiencias: los paseos en bici que di | Acciones pasadas del agente: qué intentó hacer | *Few-shot*: trayectorias previas con una herramienta, para guiar su uso futuro |
| **Procedimental** | Habilidades: cómo montar en bici | **Instrucciones**, como el *prompt* del agente | Instrucciones para crear tareas, que el agente reescribe |

**Perfil o colección** (dos formas de estructurar los hechos):

| | **Perfil** (documento único) | **Colección** (varios documentos) |
|---|---|---|
| Qué es | Una representación única, p. ej. del usuario, que se actualiza con la conversación | Muchas memorias pequeñas a las que se **añade** y que se **editan** (p. ej., las tareas) |
| Ventaja | Fácil de recuperar | Fácil de ampliar |
| Inconveniente | Difícil de mantener cuando crece | Con cientos de elementos, el reto pasa a la **recuperación** |

El mecanismo de actualización es parecido: se pasan al LLM la conversación y la memoria antigua, y se escribe la nueva. Para la memoria **procedimental** el vídeo recuerda que los LLM son buenos redactores de *prompts*: partiendo de un *prompt* inicial y de retroalimentación humana («esto me gusta / no me gusta») se puede reescribir el propio *prompt* (así enseñaron a Claude a escribir un *prompt* de resumen de artículos científicos en tuits). Aplicado a la memoria: se pasan la conversación y las **instrucciones antiguas** a un LLM y este escribe instrucciones nuevas.

**¿Cuándo escribir?**

| | **En el camino caliente** (*hot path*) | **En segundo plano** |
|---|---|---|
| Cómo | Llega un mensaje, se actualiza la memoria, el chatbot responde | Un proceso separado, que se ejecuta algún tiempo después |
| Ventajas | Actualizaciones en tiempo real y transparentes para el usuario (lo que hace ChatGPT y la app de ejemplo) | Menos riesgo para la experiencia o el rendimiento |
| Inconvenientes | Puede afectar a la latencia y al rendimiento si el agente ya es complejo | Hay que ajustar con cuidado la **frecuencia**, si quieres memorias disponibles enseguida |

En este módulo se usa **el camino caliente**. (El vídeo menciona una plantilla de referencia sobre la actualización en segundo plano; no se detalla.)

### 1.3 Adónde vamos

🎓 **Teoría.** El agente final tiene **memoria semántica** (un perfil y una colección de tareas) y **memoria procedimental** (reescribe sus propias instrucciones). Se llega paso a paso: el **Store** (L2), un **perfil** con esquema y Trustcall (L3), una **colección** (L4) y el **agente** que decide cuándo y en qué memoria escribir (L5).

### 📌 Conceptos de la Lección 1

| Concepto | Qué es / para qué sirve |
|---|---|
| **Memoria a corto plazo** | Dentro del hilo; se guarda con un *checkpointer* |
| **Memoria a largo plazo** | Entre hilos; se guarda en el **Store** |
| **Semántica** | Hechos (perfil, tareas) |
| **Episódica** | Acciones pasadas del agente (ejemplos *few-shot*) |
| **Procedimental** | Instrucciones (el *prompt*), que el propio agente puede reescribir |
| **Perfil** | Un documento por usuario, que se parchea |
| **Colección** | Varias memorias; se actualizan y se insertan |
| **Camino caliente** | Escribir la memoria mientras se atiende al usuario |
| **En segundo plano** | Escribir la memoria con un proceso aparte |

---

## Lección 2 · LangGraph Store

**Objetivo:** guardar y recuperar memorias con el Store (espacio de nombres, clave y valor) e integrarlo en un chatbot que recuerda al usuario **entre hilos**.

### 2.1 La API del Store

🎓 **Teoría.** El **LangGraph Memory Store** ofrece una forma de almacenar y recuperar memorias **entre hilos**. Es una clase base de código abierto para almacenes clave–valor persistentes; `InMemoryStore` persiste solo en memoria durante la vida del programa. Al guardar un objeto se necesitan **tres cosas**:

| Pieza | Analogía | En el código |
|---|---|---|
| **Espacio de nombres** (*namespace*) | Un directorio | Una **tupla**, p. ej. `(user_id, "memories")` |
| **Clave** (*key*) | El nombre de un archivo | Una cadena; aquí un UUID |
| **Valor** (*value*) | El contenido | **Un diccionario** |

Operaciones: **`put`** guarda por espacio de nombres y clave; **`search`** recupera todo lo de un espacio de nombres; **`get`** recupera un objeto por espacio de nombres **y** clave. En ambos casos se obtiene el valor, la clave, el espacio de nombres y metadatos.

💻 **Código** — `module-5/memory_store.ipynb`

```python
"""Lección 2.1 · El Store: espacio de nombres, clave y valor."""
import uuid

from langgraph.store.memory import InMemoryStore

in_memory_store = InMemoryStore()

# Espacio de nombres de la memoria que se va a guardar
user_id = "1"
namespace_for_memory = (user_id, "memories")

# Guarda una memoria en el espacio de nombres, con una clave
key = str(uuid.uuid4())

# El valor tiene que ser un diccionario
value = {"food_preference": "Me gusta la pizza"}

# Guarda la memoria
in_memory_store.put(namespace_for_memory, key, value)

# Busca (devuelve una lista)
memories = in_memory_store.search(namespace_for_memory)
print(type(memories))

# Metadatos
print(memories[0].dict())

# La clave y el valor
print(memories[0].key, memories[0].value)

# Recupera la memoria por espacio de nombres y clave
memory = in_memory_store.get(namespace_for_memory, key)
print(memory.dict())
```

🔍 **Qué verás:** `search` devuelve una **lista** de elementos con `namespace`, `key`, `value`, `created_at`, `updated_at` y `score` (vacío si no hay búsqueda semántica); `get` devuelve uno solo (sin `score`).

⚠️ **Trampas**

- El **valor debe ser un diccionario**; si guardas una cadena, falla. Por eso las memorias de cadena se guardan como `{"memory": "..."}`.
- El espacio de nombres es una **tupla** de cadenas; sus etiquetas **no pueden estar vacías**.
- `put` con una clave que ya existe **sobrescribe** esa memoria: así se mantiene un perfil (una clave fija). Para una colección se usa una clave nueva (UUID) por memoria.
- `InMemoryStore` **desaparece al terminar el programa**.

📘 **Ampliación oficial.** Además de `put`, `get` y `search`, el Store tiene **`delete(namespace, key)`** y **`list_namespaces()`** (comprobado ejecutándolo con `langgraph 1.2.17`: `list_namespaces()` devolvió `[('1', 'memories'), …]` y tras `delete`, `get` devolvió `None`). La documentación oficial indica que, una vez compilado un grafo con `store`, «LangGraph inyecta automáticamente el almacén en tus funciones de nodo»; que `search` admite búsqueda **semántica** si el Store se crea con un índice de *embeddings* (el curso no la usa); y que **en producción** se usa un almacén respaldado por una base de datos (p. ej. `PostgresStore`) en lugar de `InMemoryStore` (traducción nuestra de <https://docs.langchain.com/oss/python/langgraph/add-memory>).

### 2.2 Un chatbot con memoria a corto y a largo plazo

🎓 **Teoría.** El chatbot tiene **dos memorias**: a corto plazo, un *checkpointer* (el historial dentro de un hilo) y a largo plazo, el **Store** (entre hilos). El flujo: **entrada del usuario → llamar al modelo → responder → escribir la memoria en el Store**. Al continuar el chat, las memorias del Store se vuelven a mostrar al modelo y se actualizan.

- **`call_model`** recibe el estado, la **configuración** (de donde sale el `user_id`) y **el almacén** (`store`): «lo realmente nuevo; puedes pasar el almacén a los nodos del grafo». Con un espacio de nombres y una clave recupera la memoria; si existe, extrae su valor; si no, dice que no hay memoria. La inyecta en el *prompt* de sistema y responde.
- **`write_memory`** quiere **seguir actualizando** la memoria, no sobrescribirla a ciegas: obtiene la memoria existente, se la pasa a un *prompt* `CREATE_MEMORY_INSTRUCTION` (le pide al LLM que revise el chat y la información existente, la **fusione** y la escriba) y guarda el resultado con **la misma clave**, como diccionario `{"memory": ...}`.
- **Lo nuevo al compilar:** `builder.compile(checkpointer=..., store=...)`. Ese almacén es accesible en **todos** los nodos.

💻 **Código** — depende de 2.1. Necesita `OPENAI_API_KEY`.

```python
"""Lección 2.2 · Chatbot con memoria a corto plazo (checkpointer) y a largo plazo (Store)."""
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.runnables.config import RunnableConfig
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.store.base import BaseStore

# Modelo de chat
model = ChatOpenAI(model="gpt-4o", temperature=0)

# Instrucciones del chatbot
IDIOMA = "Responde siempre en español de España."
MODEL_SYSTEM_MESSAGE = f"""Eres un asistente útil con memoria que proporciona información sobre el usuario.
Si tienes memoria de este usuario, úsala para personalizar tus respuestas.
{IDIOMA}
Esta es la memoria (puede estar vacía): {{memory}}"""
CREATE_MEMORY_INSTRUCTION = """Estás recopilando información sobre el usuario para personalizar tus respuestas.

INFORMACIÓN ACTUAL DEL USUARIO:
{memory}

INSTRUCCIONES:
1. Revisa con atención el historial del chat que aparece más abajo.
2. Identifica información nueva sobre el usuario, como:
   - Datos personales (nombre, lugar)
   - Preferencias (gustos, aversiones)
   - Intereses y aficiones
   - Experiencias pasadas
   - Objetivos o planes de futuro
3. Fusiona la información nueva con la memoria existente.
4. Da formato a la memoria como una lista con viñetas clara.
5. Si la información nueva contradice la memoria existente, conserva la versión más reciente.

Recuerda: incluye solo información factual que el usuario haya dicho directamente. No hagas suposiciones ni inferencias.

A partir del historial del chat de abajo, actualiza la información del usuario:"""


def call_model(state: MessagesState, config: RunnableConfig, store: BaseStore):
    """Carga la memoria del Store y la usa para personalizar la respuesta del chatbot."""
    # Obtiene el ID de usuario de la configuración
    user_id = config["configurable"]["user_id"]

    # Recupera la memoria del Store
    namespace = ("memory", user_id)
    key = "user_memory"
    existing_memory = store.get(namespace, key)

    # Extrae el contenido de la memoria si existe
    if existing_memory:
        # El valor es un diccionario con la clave «memory»
        existing_memory_content = existing_memory.value.get("memory")
    else:
        existing_memory_content = "No hay memoria previa."

    # Da formato a la memoria dentro del mensaje de sistema
    system_msg = MODEL_SYSTEM_MESSAGE.format(memory=existing_memory_content)

    # Responde con la memoria y con el historial del chat
    response = model.invoke([SystemMessage(content=system_msg)] + state["messages"])

    return {"messages": response}


def write_memory(state: MessagesState, config: RunnableConfig, store: BaseStore):
    """Reflexiona sobre el historial del chat y guarda la memoria en el Store."""
    user_id = config["configurable"]["user_id"]

    # Recupera la memoria existente del Store
    namespace = ("memory", user_id)
    existing_memory = store.get(namespace, "user_memory")

    # Extrae la memoria
    if existing_memory:
        existing_memory_content = existing_memory.value.get("memory")
    else:
        existing_memory_content = "No hay memoria previa."

    # Pide al modelo que actualice la memoria
    system_msg = CREATE_MEMORY_INSTRUCTION.format(memory=existing_memory_content)
    new_memory = model.invoke([SystemMessage(content=system_msg)] + state["messages"])

    # Sobrescribe la memoria existente en el Store (el valor es un diccionario)
    key = "user_memory"
    store.put(namespace, key, {"memory": new_memory.content})


# Define el grafo
builder = StateGraph(MessagesState)
builder.add_node("call_model", call_model)
builder.add_node("write_memory", write_memory)
builder.add_edge(START, "call_model")
builder.add_edge("call_model", "write_memory")
builder.add_edge("write_memory", END)

# Store para la memoria a largo plazo (entre hilos)
across_thread_memory = InMemoryStore()

# Checkpointer para la memoria a corto plazo (dentro del hilo)
within_thread_memory = MemorySaver()

# Compila el grafo con el checkpointer y el store
graph = builder.compile(checkpointer=within_thread_memory, store=across_thread_memory)
print(graph.get_graph(xray=1).draw_mermaid())
```

⚠️ El *prompt* `CREATE_MEMORY_INSTRUCTION` del notebook original empieza por **cuatro** comillas (`""""You are…`), con una comilla literal de más al principio del texto; aquí se ha quitado.

### 2.3 Dos hilos, un usuario

💻 **Código** — depende de 2.2

```python
"""Lección 2.3 · La memoria escrita en el hilo 1 se usa en el hilo 2."""
# Damos un thread_id (memoria a corto plazo) y un user_id (memoria a largo plazo)
config = {"configurable": {"thread_id": "1", "user_id": "1"}}

# Entrada del usuario
input_messages = [HumanMessage(content="Hola, me llamo Lance")]

# Ejecuta el grafo
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()

input_messages = [HumanMessage(content="Me gusta pasear en bici por San Francisco")]
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()

# Memoria a corto plazo: el historial guardado por el checkpointer en el hilo 1
thread = {"configurable": {"thread_id": "1"}}
state = graph.get_state(thread).values
for m in state["messages"]:
    m.pretty_print()

# Memoria a largo plazo: lo que hay en el Store
user_id = "1"
namespace = ("memory", user_id)
existing_memory = across_thread_memory.get(namespace, "user_memory")
print(existing_memory.dict())

# Hilo NUEVO (thread_id distinto), MISMO usuario
config = {"configurable": {"thread_id": "2", "user_id": "1"}}
input_messages = [HumanMessage(content="¡Hola! ¿Dónde me recomiendas ir en bici?")]
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()

input_messages = [HumanMessage(content="Genial, ¿hay panaderías cerca? Me gusta tomar un cruasán después de la bici.")]
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()
```

🔍 **Cómo leerlo:** en el hilo 1 el modelo responde y, después, `write_memory` guarda algo como «el usuario se llama Lance; le gusta pasear en bici por San Francisco». En el hilo 2 **no hay historial**, pero el modelo sabe tu nombre y que estás en San Francisco, porque lo toma del Store: en la traza de LangSmith se ve esa memoria **dentro del *prompt* de sistema** de `call_model`, sin más historial. Esa es la idea principal del módulo. Los modelos pueden redactar la memoria de forma distinta cada vez.

⚠️ El `user_id` **tiene que venir en la configuración** (`config["configurable"]["user_id"]`): sin él, el grafo lanza `KeyError`.

### 2.4 En Studio: la pestaña de memoria

🖱️ **Pasos (vídeo).** Es el mismo grafo, en un entorno interactivo donde también se **ven las memorias**. Abre el campo *configurable* y añade un `user_id` (p. ej. `test-user`); preséntate y el modelo responde y escribe la memoria. En la **pestaña de memoria** el primer nivel es `memory` (la primera parte del espacio de nombres `("memory", user_id)`), debajo aparece el `user_id` que escribiste, la clave `user_memory` y su valor, el diccionario `memory`. (Otros espacios de nombres que se ven en la lista son de otros grafos del mismo proyecto.) Abre un **hilo nuevo** con el mismo `user_id` y pregunta «¿dónde debería ir en bici?»: sabe que estás en San Francisco.

> El ejemplo final lee el `user_id` con `obtener_id_usuario(config)`, que usa `default-user` si falta (como hace el vídeo en Studio). 📘 **Comprobado con `langgraph dev`** (`langgraph-api 0.16.6`): si no escribes `user_id`, el servidor **entrega una cadena vacía**, y el Store rechaza esa etiqueta con `InvalidNamespaceError` («Namespace labels cannot be empty strings»); por eso el ejemplo final trata la cadena vacía como «sin usuario» (`... or ID_USUARIO_POR_DEFECTO`).

### 📌 Conceptos de la Lección 2

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Store** | Almacén clave–valor para memorias **entre** hilos | `InMemoryStore()` |
| **Espacio de nombres** | Tupla que agrupa memorias (un «directorio») | `("memory", user_id)` |
| **Clave** | Identifica una memoria dentro del espacio | `"user_memory"` / `str(uuid.uuid4())` |
| **Valor** | Diccionario con el contenido | `{"memory": "..."}` |
| **`put` / `get` / `search`** | Guardar / leer una / leer todas | `store.put(ns, key, value)` |
| **`store` en un nodo** | Se inyecta si el grafo se compila con él | `def call_model(state, config, store: BaseStore)` |
| **`compile(checkpointer=…, store=…)`** | Memoria a corto **y** a largo plazo | `builder.compile(checkpointer=…, store=…)` |
| **`user_id` en `config`** | Separa las memorias de cada usuario | `config["configurable"]["user_id"]` |
| **Escribir en el camino caliente** | Nodo `write_memory` tras responder | `call_model → write_memory` |

---

## Lección 3 · Memory Schema + Profile

**Objetivo:** guardar la memoria como un **perfil estructurado** y mantenerlo con **Trustcall**, que solo genera el cambio necesario.

### 3.1 Un perfil con esquema, directamente en el Store

🎓 **Teoría.** La memoria de la Lección 2 era una **cadena**. Pero a menudo se quiere **un único esquema** que se va actualizando con la interacción del usuario. Python tiene muchos tipos de datos estructurados (`TypedDict`, diccionarios, JSON, Pydantic). Se define un `TypedDict` con un nombre (cadena) y unos intereses (lista de cadenas), se crea una instancia y, como ya es un diccionario, **se guarda tal cual** en el Store; se recupera por espacio de nombres (`(user_id, "memory")`) y clave (`user_profile`).

💻 **Código** — `module-5/memoryschema_profile.ipynb`. Parte del Store de 2.1.

```python
"""Lección 3.1 · Un perfil con esquema (TypedDict) guardado en el Store."""
from typing import List

from typing_extensions import TypedDict


class UserProfileDict(TypedDict):
    """Perfil de usuario con campos tipados (en el notebook se llama UserProfile)."""

    user_name: str  # nombre preferido del usuario
    interests: List[str]  # lista de intereses del usuario


# Instancia del TypedDict
user_profile: UserProfileDict = {"user_name": "Lance", "interests": ["bici", "tecnología", "café"]}
print(user_profile)

# Store nuevo
in_memory_store = InMemoryStore()

# Espacio de nombres y clave de la memoria
user_id = "1"
namespace_for_memory = (user_id, "memory")
key = "user_profile"
value = user_profile
in_memory_store.put(namespace_for_memory, key, value)

# Busca y recupera por clave
for m in in_memory_store.search(namespace_for_memory):
    print(m.dict())
profile = in_memory_store.get(namespace_for_memory, "user_profile")
print(profile.value)
```

### 3.2 De un chat no estructurado a un esquema: `with_structured_output`

🎓 **Teoría.** ¿Cómo se convierte un chat no estructurado en el esquema? La interfaz de los modelos de chat de LangChain tiene **`with_structured_output`**: se le pasa un esquema y, según el proveedor, **fuerza** la salida a esa estructura. Por debajo, normalmente usa **llamada a herramientas** (a veces el modo JSON, si el proveedor lo ofrece). Es la misma idea de las herramientas del Módulo 1: se enlaza un esquema al modelo y, con `tool_choice`, se le obliga a producir una salida que lo cumpla.

💻 **Código** — depende de 3.1 y 2.2 (usa `model`). Necesita `OPENAI_API_KEY`.

```python
"""Lección 3.2 · Salida estructurada con el esquema TypedDict."""
# Enlaza el esquema al modelo
model_with_structure = model.with_structured_output(UserProfileDict)

# Invoca el modelo: la salida cumple el esquema
structured_output = model_with_structure.invoke([HumanMessage("Me llamo Lance y me gusta la bici.")])
print(structured_output)
```

🔍 **Qué verás:** un diccionario con `user_name` («Lance») e `interests` (la bici): información no estructurada comprimida en el esquema que te interesa.

### 3.3 El chatbot con perfil (versión `with_structured_output`)

🎓 **Teoría.** Es el mismo chatbot; solo cambia **`write_memory`**: invoca `model_with_structure` con un `SystemMessage` («crea o actualiza una memoria de perfil») y la conversación, y el resultado, que ya es un diccionario, se **escribe directamente** en el Store, sobreescribiendo la clave `user_memory`. El curso repite el bloque que da formato al perfil en los dos nodos; aquí se factoriza en `formatear_perfil` (refactorización nuestra, mismo comportamiento).

💻 **Código** — depende de 2.2 y 3.2

```python
"""Lección 3.3 · Chatbot cuya memoria es un perfil (with_structured_output)."""
from typing import Optional

CREATE_MEMORY_INSTRUCTION_PERFIL = """Crea o actualiza una memoria de perfil del usuario a partir de su historial de chat.
Se guardará como memoria a largo plazo. Si ya existe una memoria, simplemente actualízala.
Esta es la memoria existente (puede estar vacía): {memory}"""


def formatear_perfil(perfil: Optional[dict]) -> Optional[str]:
    """Da formato de texto al perfil para el mensaje de sistema (``None`` si no hay perfil)."""
    if not perfil:
        return None
    lineas = [f"Nombre: {perfil.get('user_name', 'Desconocido')}"]
    if "user_location" in perfil:
        lineas.append(f"Ubicación: {perfil.get('user_location', 'Desconocida')}")
    lineas.append(f"Intereses: {', '.join(perfil.get('interests', []))}")
    return "\n".join(lineas)


def call_model(state: MessagesState, config: RunnableConfig, store: BaseStore):
    """Carga el perfil del Store y lo usa para personalizar la respuesta."""
    user_id = config["configurable"]["user_id"]
    existing_memory = store.get(("memory", user_id), "user_memory")
    formatted_memory = formatear_perfil(existing_memory.value if existing_memory else None)
    system_msg = MODEL_SYSTEM_MESSAGE.format(memory=formatted_memory)
    response = model.invoke([SystemMessage(content=system_msg)] + state["messages"])
    return {"messages": response}


def write_memory(state: MessagesState, config: RunnableConfig, store: BaseStore):
    """Reflexiona sobre el historial del chat y guarda el perfil en el Store."""
    user_id = config["configurable"]["user_id"]
    namespace = ("memory", user_id)
    existing_memory = store.get(namespace, "user_memory")
    formatted_memory = formatear_perfil(existing_memory.value if existing_memory else None)

    # Invoca el modelo para producir una salida estructurada que cumpla el esquema
    system_msg = CREATE_MEMORY_INSTRUCTION_PERFIL.format(memory=formatted_memory)
    new_memory = model_with_structure.invoke([SystemMessage(content=system_msg)] + state["messages"])

    # Sobrescribe el perfil existente
    key = "user_memory"
    store.put(namespace, key, new_memory)


# Define el grafo
builder = StateGraph(MessagesState)
builder.add_node("call_model", call_model)
builder.add_node("write_memory", write_memory)
builder.add_edge(START, "call_model")
builder.add_edge("call_model", "write_memory")
builder.add_edge("write_memory", END)

across_thread_memory = InMemoryStore()
within_thread_memory = MemorySaver()
graph = builder.compile(checkpointer=within_thread_memory, store=across_thread_memory)

# Ejecuta (hilo 1, usuario 1)
config = {"configurable": {"thread_id": "1", "user_id": "1"}}
input_messages = [
    HumanMessage(content="Hola, me llamo Lance y me gusta pasear en bici por San Francisco y comer en panaderías.")
]
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()

# Lo que se ha guardado
existing_memory = across_thread_memory.get(("memory", "1"), "user_memory")
print(existing_memory.value)
```

🔍 **Qué verás:** `{'user_name': 'Lance', 'interests': [...]}` con lo que dijiste (en el vídeo, bici, San Francisco y, tras ampliar el mensaje, panaderías). Lo bueno: el modelo comprime el historial en un esquema concreto que se escribe en el Store y se puede actualizar continuamente.

### 3.4 El problema: esquemas complejos y regenerar todo

🎓 **Teoría.** `with_structured_output` **no siempre es fiable** cuando el esquema se complica: el vídeo lo prueba con un modelo Pydantic muy anidado (preferencias de telegrama, código Morse, semáforo y ejercicios de confianza) y el modelo lanza un **error de validación**. Hay un segundo problema: el chatbot **regenera el perfil entero** cada vez que guarda una memoria, lo que **malgasta tokens** (aunque cambie algo mínimo) y, si el esquema es grande, **puede perder información**. Ambos motivan **Trustcall**.

💻 **Código** — depende de 3.2. Necesita `OPENAI_API_KEY`. El resultado depende del modelo: puede fallar o no.

```python
"""Lección 3.4 · Un esquema complejo con with_structured_output."""
from typing import List, Optional

from pydantic import BaseModel, ValidationError


class OutputFormat(BaseModel):
    """Una preferencia y la frase en la que se reveló."""

    preference: str
    sentence_preference_revealed: str


class TelegramPreferences(BaseModel):
    """Preferencias sobre telegramas."""

    preferred_encoding: Optional[List[OutputFormat]] = None
    favorite_telegram_operators: Optional[List[OutputFormat]] = None
    preferred_telegram_paper: Optional[List[OutputFormat]] = None


class MorseCode(BaseModel):
    """Preferencias sobre el código Morse."""

    preferred_key_type: Optional[List[OutputFormat]] = None
    favorite_morse_abbreviations: Optional[List[OutputFormat]] = None


class Semaphore(BaseModel):
    """Preferencias sobre el semáforo de banderas."""

    preferred_flag_color: Optional[List[OutputFormat]] = None
    semaphore_skill_level: Optional[List[OutputFormat]] = None


class TrustFallPreferences(BaseModel):
    """Preferencias sobre el ejercicio de confianza (dejarse caer)."""

    preferred_fall_height: Optional[List[OutputFormat]] = None
    trust_level: Optional[List[OutputFormat]] = None
    preferred_catching_technique: Optional[List[OutputFormat]] = None


class CommunicationPreferences(BaseModel):
    """Preferencias de comunicación."""

    telegram: TelegramPreferences
    morse_code: MorseCode
    semaphore: Semaphore


class UserPreferences(BaseModel):
    """Preferencias del usuario."""

    communication_preferences: CommunicationPreferences
    trust_fall_preferences: TrustFallPreferences


class TelegramAndTrustFallPreferences(BaseModel):
    """Esquema raíz: las preferencias pertinentes del usuario."""

    pertinent_user_preferences: UserPreferences


# Conversación de ejemplo (traducida al español)
CONVERSACION_TELEGRAMA = """Operador: ¿En qué puedo ayudarle con su telegrama, señor?
Cliente: Necesito enviar un mensaje sobre nuestro ejercicio de confianza.
Operador: Por supuesto. ¿Código Morse o codificación estándar?
Cliente: Morse, por favor. Me encanta usar una llave recta.
Operador: Excelente. ¿Cuál es su mensaje?
Cliente: Dile que estoy listo para una caída más alta y que prefiero la formación en diamante para sujetarme.
Operador: Hecho. ¿Uso nuestro papel «Temerario» para este mensaje tan atrevido?
Cliente: ¡Perfecto! Envíalo con tu paloma mensajera más rápida.
Operador: Llegará en menos de una hora, señor."""

# Enlaza el esquema al modelo
model_with_structure = model.with_structured_output(TelegramAndTrustFallPreferences)

# Invoca el modelo
try:
    model_with_structure.invoke(
        f"""Extrae las preferencias de la siguiente conversación:
    <convo>
    {CONVERSACION_TELEGRAMA}
    </convo>"""
    )
except ValidationError as e:
    print(e)
```

🔍 **Qué verás:** en el vídeo, un `ValidationError` (tarda un poco porque intenta encajar la conversación en un esquema tan complejo). Con otro modelo o en otra ejecución puede que no falle: **no es determinista**. Si no falla, no imprime nada.

### 3.5 Trustcall: extraer un esquema

🎓 **Teoría.** **Trustcall** es una biblioteca de código abierto para **actualizar esquemas JSON**, creada por un ingeniero de LangChain (Will) a partir de estos dos retos. Se usa con `create_extractor(modelo, tools=[Esquema], tool_choice="Esquema")`: el esquema se pasa **como herramienta** y `tool_choice` obliga al modelo a extraer siempre para ese esquema. El resultado del `invoke` es un diccionario con **tres cosas**:

| Clave | Qué contiene |
|---|---|
| `messages` | Los mensajes de la IA con las **llamadas a herramientas** que hizo |
| `responses` | Las llamadas a herramientas **ya parseadas** al esquema: objetos Pydantic (`.model_dump()` los vuelve diccionarios) |
| `response_metadata` | Metadatos; solo son relevantes en las **actualizaciones** (aquí, `json_doc_id`) |

💻 **Código** — depende de 3.2 (usa `model`). Necesita `OPENAI_API_KEY`.

```python
"""Lección 3.5 · Trustcall: extraer un perfil con un esquema de Pydantic."""
from langchain_core.messages import AIMessage
from pydantic import BaseModel, Field
from trustcall import create_extractor

# Conversación de ejemplo
conversation = [
    HumanMessage(content="Hola, soy Lance."),
    AIMessage(content="Encantado de conocerte, Lance."),
    HumanMessage(content="Me encanta pasear en bici por San Francisco."),
]


# Esquema (el nombre de la clase es el nombre de la herramienta: «UserProfile»)
class UserProfile(BaseModel):
    """Perfil de un usuario (versión Pydantic; el nombre de la clase es el nombre de la herramienta de Trustcall)."""

    user_name: str = Field(description="El nombre preferido del usuario")
    user_location: str = Field(description="El lugar donde está el usuario")
    interests: list = Field(description="Lista de intereses del usuario")


# Crea el extractor
trustcall_extractor = create_extractor(
    model,
    tools=[UserProfile],
    tool_choice="UserProfile",  # obliga a usar la herramienta UserProfile
)

# Instrucción
system_msg = "Extrae el perfil del usuario de la siguiente conversación"

# Invoca el extractor
result = trustcall_extractor.invoke({"messages": [SystemMessage(content=system_msg)] + conversation})

for m in result["messages"]:
    m.pretty_print()

schema = result["responses"]
print(schema)
print(schema[0].model_dump())
print(result["response_metadata"])
```

🔍 **Cómo leerlo:** `messages` trae la llamada a la herramienta `UserProfile` con argumentos que cumplen exactamente el esquema; `responses[0]` es el objeto `UserProfile` ya construido (no solo los argumentos en bruto). Con `model_dump()` (Pydantic v2) lo conviertes en un diccionario, que es lo que se guarda en el Store.

### 3.6 Trustcall: actualizar con parches JSON

🎓 **Teoría.** La magia está en las **actualizaciones**: en vez de regenerar el esquema, Trustcall pide al modelo **solo un parche JSON** (*JSON patch*), es decir, un subconjunto de lo que cambia; después **aplica el parche, valida y reintenta si hay errores**. Para actualizar se pasa lo existente en **`existing`**, como `{nombre de la herramienta: documento}` (aquí `{"UserProfile": ...}`), junto con la conversación actualizada y una instrucción del tipo «actualiza el documento JSON existente».

💻 **Código** — depende de 3.5

```python
"""Lección 3.6 · Trustcall: actualizar un perfil existente (parche JSON)."""
# Conversación actualizada
updated_conversation = [
    HumanMessage(content="Hola, soy Lance."),
    AIMessage(content="Encantado de conocerte, Lance."),
    HumanMessage(content="Me encanta pasear en bici por San Francisco."),
    AIMessage(content="¡San Francisco es una gran ciudad! ¿Adónde vas después de la bici?"),
    HumanMessage(content="Me encanta ir a una panadería después de la bici."),
]

# Instrucción de actualización
system_msg = "Actualiza la memoria (documento JSON) para incorporar la información nueva de la siguiente conversación"

# Invoca el extractor con la conversación y el perfil existente (con el nombre de la herramienta: UserProfile)
result = trustcall_extractor.invoke(
    {"messages": [SystemMessage(content=system_msg)] + updated_conversation},
    {"existing": {"UserProfile": schema[0].model_dump()}},
)

for m in result["messages"]:
    m.pretty_print()

print(result["response_metadata"])
updated_schema = result["responses"][0]
print(updated_schema.model_dump())
```

🔍 **Qué verás:** en `messages`, el modelo no repite el perfil completo: llama a la herramienta interna **`PatchDoc`** con un `json_doc_id` y los parches; `responses[0]` es el perfil ya actualizado (con la panadería entre los intereses) y `response_metadata` indica en `json_doc_id` qué documento se editó. Los modelos pueden variar.

⚠️ **`existing` y el nombre de la herramienta.** El nombre de la clave (`"UserProfile"`) tiene que ser **el de la herramienta** (el nombre de la clase del esquema). El segundo argumento de `invoke` es la configuración, donde se pasa `existing`.

📘 **Ampliación oficial** (README de Trustcall): «los LLM tienen dificultades al generar o modificar grandes bloques de JSON»; Trustcall hace que el modelo **emita operaciones de parche JSON** (RFC 6902) y, cuando falla la validación, en lugar de regenerarlo todo, **pide un parche conciso** que corrija el error en cuestión (traducción nuestra de <https://github.com/hinthornw/trustcall>).

### 3.7 Lo que hace Trustcall por debajo (LangSmith)

🎓 **Teoría.** En LangSmith, la traza de Trustcall tiene varios pasos: **`extract`** (la llamada al modelo con tu *prompt*, la conversación y el esquema), **`validate`** (comprueba si la salida cumple el esquema; con el esquema complejo aparecen errores de validación), **`patch`** (llama de nuevo al modelo con una herramienta interna, **`PatchFunctionErrors`**, que no escribes tú, para crear un parche JSON que corrija específicamente el error, con sus `planned_edits`) y otra **`validate`**, que ya pasa. Esa capacidad de **validar, detectar errores, parchear y volver a validar** es lo que le permite autocorregirse donde la extracción en bruto falla.

💻 **Código** — depende de 3.4. Necesita `OPENAI_API_KEY`.

```python
"""Lección 3.7 · El mismo esquema complejo, ahora con Trustcall."""
bound = create_extractor(
    model,
    tools=[TelegramAndTrustFallPreferences],
    tool_choice="TelegramAndTrustFallPreferences",
)

result = bound.invoke(
    f"""Extrae las preferencias de la siguiente conversación:
<convo>
{CONVERSACION_TELEGRAMA}
</convo>"""
)

# Extrae las preferencias
print(result["responses"][0])
```

### 3.8 El chatbot con Trustcall

🎓 **Teoría.** Cambia solo **`write_memory`**: obtiene la memoria existente, la formatea para Trustcall (`{"UserProfile": memoria}`, o `None` si no hay), invoca el extractor con la instrucción de Trustcall, el historial y el esquema existente, y guarda el perfil actualizado como diccionario (`result["responses"][0].model_dump()`). Por debajo, Trustcall extrae, y si hay errores, los parchea.

💻 **Código** — depende de 3.3 y 3.5

```python
"""Lección 3.8 · Chatbot con perfil actualizado por Trustcall."""
TRUSTCALL_INSTRUCTION_PERFIL = (
    "Crea o actualiza la memoria (documento JSON) para incorporar la información de la siguiente conversación:"
)


def call_model(state: MessagesState, config: RunnableConfig, store: BaseStore):
    """Carga el perfil del Store y lo usa para personalizar la respuesta."""
    user_id = config["configurable"]["user_id"]
    existing_memory = store.get(("memory", user_id), "user_memory")
    formatted_memory = formatear_perfil(existing_memory.value if existing_memory else None)
    system_msg = MODEL_SYSTEM_MESSAGE.format(memory=formatted_memory)
    response = model.invoke([SystemMessage(content=system_msg)] + state["messages"])
    return {"messages": response}


def write_memory(state: MessagesState, config: RunnableConfig, store: BaseStore):
    """Reflexiona sobre el historial del chat y guarda el perfil en el Store."""
    user_id = config["configurable"]["user_id"]
    namespace = ("memory", user_id)
    existing_memory = store.get(namespace, "user_memory")

    # El perfil existente se pasa como {nombre de la herramienta: documento JSON}
    existing_profile = {"UserProfile": existing_memory.value} if existing_memory else None

    # Invoca el extractor
    result = trustcall_extractor.invoke(
        {"messages": [SystemMessage(content=TRUSTCALL_INSTRUCTION_PERFIL)] + state["messages"], "existing": existing_profile}
    )

    # El perfil actualizado, como objeto JSON (diccionario)
    updated_profile = result["responses"][0].model_dump()

    # Guarda el perfil actualizado
    store.put(namespace, "user_memory", updated_profile)


builder = StateGraph(MessagesState)
builder.add_node("call_model", call_model)
builder.add_node("write_memory", write_memory)
builder.add_edge(START, "call_model")
builder.add_edge("call_model", "write_memory")
builder.add_edge("write_memory", END)

across_thread_memory = InMemoryStore()
within_thread_memory = MemorySaver()
graph = builder.compile(checkpointer=within_thread_memory, store=across_thread_memory)

# Hilo 1, usuario 1
config = {"configurable": {"thread_id": "1", "user_id": "1"}}
for texto in ("Hola, me llamo Lance", "Me gusta pasear en bici por San Francisco"):
    for chunk in graph.stream({"messages": [HumanMessage(content=texto)]}, config, stream_mode="values"):
        chunk["messages"][-1].pretty_print()

existing_memory = across_thread_memory.get(("memory", "1"), "user_memory")
print(existing_memory.dict())
print(existing_memory.value)  # el perfil guardado como objeto JSON

# Se amplía el perfil
for chunk in graph.stream({"messages": [HumanMessage(content="También me gusta ir a panaderías")]}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()

# Hilo NUEVO, mismo usuario: el perfil viaja entre hilos
config = {"configurable": {"thread_id": "2", "user_id": "1"}}
for chunk in graph.stream({"messages": [HumanMessage(content="¿Qué panaderías me recomiendas?")]}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()
```

🔍 **Cómo leerlo:** es el mismo comportamiento que antes, pero la memoria es un **objeto estructurado** actualizado con Trustcall. En el hilo 2 recomienda panaderías **de San Francisco** porque lo sabe por el perfil; en LangSmith, el perfil aparece en el mensaje de sistema de `call_model`.

⚠️ **Trampas**

- Al llamar a Trustcall con `existing`, el valor guardado debe **tener la forma del esquema**. Si el Store ya contenía otra cosa en la misma clave (p. ej., el `{"memory": "..."}` de la Lección 2), el parche no encaja.
- 🖱️ **En Studio los grafos comparten el Store.** Los grafos de las lecciones 2 y 3 escriben ambos en `("memory", user_id)` y `user_memory`, pero con **formas distintas** (una cadena frente a un perfil). **Sugerencia (no del curso):** usa un `user_id` distinto en cada grafo. En una prueba con modelo simulado, el grafo del perfil falló al intentar parchear el documento `{"memory": ...}` que había dejado el grafo de la Lección 2.
- `existing_memory.value` es el diccionario guardado: `existing_memory.dict()` incluye además los metadatos.

🖱️ **Studio (vídeo).** El grafo se ve igual; lo lanzas, escribes algo, abres un hilo nuevo y preguntas por panaderías: sabe que estás en San Francisco. Las memorias de la pestaña de memoria ahora son un esquema estructurado.

### 📌 Conceptos de la Lección 3

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Perfil** | Memoria semántica de un único documento | `store.put(ns, "user_memory", perfil)` |
| **`with_structured_output`** | Fuerza que el modelo devuelva el esquema | `model.with_structured_output(Esquema)` |
| **Límite de la salida estructurada** | Falla con esquemas complejos y regenera todo | `ValidationError` |
| **Trustcall** | Extrae y **actualiza** esquemas con parches JSON | `create_extractor(model, tools=[…], tool_choice="…")` |
| **`tool_choice`** | Obliga a usar siempre esa herramienta/esquema | `tool_choice="UserProfile"` |
| **`responses`** | Objetos del esquema ya parseados | `result["responses"][0].model_dump()` |
| **`existing`** | Documentos que se van a actualizar, `{herramienta: doc}` | `{"existing": {"UserProfile": doc}}` |
| **Bucle de Trustcall** | `extract → validate → patch → validate` | `PatchDoc`, `PatchFunctionErrors` (internas) |

---

## Lección 4 · Memory Schema + Collection

**Objetivo:** guardar la memoria como una **colección** de documentos que Trustcall puede actualizar e insertar.

### 4.1 Esquema y colección

🎓 **Teoría.** A veces se quiere una **colección flexible** que crezca con el tiempo: p. ej. los elementos de una lista de tareas. (El perfil, en cambio, es una representación única que se mantiene.) Un esquema simple de memoria tiene solo un `content`; la colección es una **lista** de esos objetos. Con `with_structured_output(MemoryCollection)` el modelo devuelve varias memorias a la vez (el vídeo: «Mi nombre es Lance» y «Me gusta pasear en bici»), cada una un modelo Pydantic que se vuelca a diccionario con `model_dump()`.

Una diferencia importante con el perfil: **la clave**. Con un perfil único la clave era siempre la misma (se sobrescribía); ahora se guardan memorias distintas, así que **cada una lleva una clave única: un UUID**.

💻 **Código** — `module-5/memoryschema_collection.ipynb`. Necesita `OPENAI_API_KEY`.

```python
"""Lección 4.1 · Esquema de memoria, colección y guardado con claves UUID."""
from pydantic import BaseModel, Field


class Memory(BaseModel):
    """Una memoria sobre el usuario (esquema de la colección)."""

    content: str = Field(
        description="El contenido principal de la memoria. Por ejemplo: el usuario se interesó por aprender francés."
    )


class MemoryCollection(BaseModel):
    """Una colección de memorias (para ``with_structured_output``)."""

    memories: list[Memory] = Field(description="Una lista de memorias sobre el usuario.")


# Enlaza el esquema al modelo
model_with_structure = model.with_structured_output(MemoryCollection)

# Invoca el modelo: la salida cumple el esquema
memory_collection = model_with_structure.invoke([HumanMessage("Me llamo Lance. Me gusta la bici.")])
print(memory_collection.memories)
print(memory_collection.memories[0].model_dump())

# Store nuevo
in_memory_store = InMemoryStore()

# Espacio de nombres de la memoria
user_id = "1"
namespace_for_memory = (user_id, "memories")

# Guarda cada memoria con SU PROPIA clave (UUID)
for memoria in memory_collection.memories:
    in_memory_store.put(namespace_for_memory, str(uuid.uuid4()), memoria.model_dump())

# Busca todas
for m in in_memory_store.search(namespace_for_memory):
    print(m.dict())
```

### 4.2 Trustcall con `enable_inserts`

🎓 **Teoría.** Actualizar una colección tiene el mismo reto que el perfil (cada memoria puede ser compleja), y Trustcall lo resuelve con parches JSON y validación. Y además permite una **colección**: solo hay que añadir **`enable_inserts=True`**, y Trustcall podrá **actualizar elementos existentes y añadir elementos nuevos**.

💻 **Código** — depende de 4.1

```python
"""Lección 4.2 · Trustcall con inserciones: extraer memorias de una conversación."""
# Crea el extractor
trustcall_extractor = create_extractor(
    model,
    tools=[Memory],
    tool_choice="Memory",
    enable_inserts=True,
)

# Instrucción
instruction = """Extrae las memorias de la siguiente conversación:"""

# Conversación
conversation = [
    HumanMessage(content="Hola, soy Lance."),
    AIMessage(content="Encantado de conocerte, Lance."),
    HumanMessage(content="Esta mañana di un buen paseo en bici por San Francisco."),
]

# Invoca el extractor
result = trustcall_extractor.invoke({"messages": [SystemMessage(content=instruction)] + conversation})

# Los mensajes contienen las llamadas a herramientas
for m in result["messages"]:
    m.pretty_print()

# Las respuestas contienen las memorias que cumplen el esquema
for m in result["responses"]:
    print(m)

# Los metadatos contienen la llamada a la herramienta
for m in result["response_metadata"]:
    print(m)
```

🔍 **Qué verás:** una llamada a herramienta que extrae una memoria sencilla (en el vídeo, el paseo en bici); sin `existing`, solo hay inserciones nuevas.

### 4.3 Actualizar e insertar a la vez

🎓 **Teoría.** Ahora se continúa la conversación con más detalle (comió un cruasán en Tartine; está pensando en volver a Japón). Se pasan **las memorias existentes** como **tuplas `(id, nombre de la herramienta, valor)`**. El resultado trae **dos llamadas a herramienta**: una **actualiza** la memoria inicial del paseo con la información adicional, y otra **crea** una memoria nueva (el viaje a Japón). En los metadatos, **`json_doc_id` identifica la memoria que se ha editado** (en el vídeo, un `json_doc_id` 0); la memoria nueva no lo trae. Se piensa así: ejecutas el extractor con una lista de documentos existentes y las llamadas a herramienta **actualizan** los existentes e **insertan** los nuevos.

💻 **Código** — depende de 4.2

```python
"""Lección 4.3 · Actualizar memorias existentes e insertar otras nuevas."""
# Conversación actualizada
updated_conversation = [
    AIMessage(content="Qué bien, ¿qué hiciste después?"),
    HumanMessage(content="Fui a Tartine y me comí un cruasán."),
    AIMessage(content="¿En qué más estás pensando?"),
    HumanMessage(content="¡Estaba pensando en Japón y en volver este invierno!"),
]

# Instrucción actualizada
system_msg = "Actualiza las memorias existentes y crea otras nuevas a partir de la siguiente conversación:"

# Guardamos las memorias existentes con un ID, una clave (el nombre de la herramienta) y un valor
tool_name = "Memory"
existing_memories = (
    [(str(i), tool_name, memory.model_dump()) for i, memory in enumerate(result["responses"])]
    if result["responses"]
    else None
)
print(existing_memories)

# Invoca el extractor con la conversación actualizada y las memorias existentes
result = trustcall_extractor.invoke(
    {"messages": [SystemMessage(content=system_msg)] + updated_conversation, "existing": existing_memories}
)

# Los mensajes del modelo indican que se hicieron dos llamadas a herramientas
for m in result["messages"]:
    m.pretty_print()

# Las respuestas contienen las memorias que cumplen el esquema
for m in result["responses"]:
    print(m)

# Los metadatos: ``json_doc_id`` = la memoria que se editó
for m in result["response_metadata"]:
    print(m)
```

⚠️ El notebook original define `system_msg` pero **no lo pasa** en esta llamada (envía solo `updated_conversation`). Aquí se pasa como `SystemMessage` (corrección nuestra, para que la instrucción llegue al modelo).

### 4.4 El chatbot con colección

🎓 **Teoría.** El esquema y el extractor son los de arriba; las instrucciones del chatbot cargan las memorias existentes. La **única diferencia** con el perfil es que `call_model` usa **`store.search(namespace)`** (una lista de memorias) en lugar de `get` (una sola) y las formatea como viñetas. Al escribir, se pasan a Trustcall las memorias existentes **formateadas como tuplas**, con la **clave del Store** como id. Después viene la parte importante:

- Si Trustcall **inserta** una memoria nueva → no hay `json_doc_id` → la clave es **un UUID nuevo** (`rmeta.get("json_doc_id", str(uuid.uuid4()))`).
- Si **actualiza** una existente → el `json_doc_id` de los metadatos es **la clave que le dimos** → se **sobrescribe** esa memoria en el Store.

`merge_message_runs` junta mensajes consecutivos del mismo tipo (aquí, la instrucción y el historial) en uno solo.

💻 **Código** — depende de 4.1 y 4.2

```python
"""Lección 4.4 · Chatbot cuya memoria es una colección actualizada con Trustcall."""
import uuid

from langchain_core.messages import merge_message_runs

# Instrucciones del chatbot y de Trustcall
MODEL_SYSTEM_MESSAGE_COLECCION = f"""Eres un chatbot útil. Estás diseñado para ser un compañero del usuario.

Tienes una memoria a largo plazo que registra la información que vas aprendiendo sobre el usuario con el tiempo.
{IDIOMA}

Memoria actual (puede incluir memorias actualizadas durante esta conversación):

{{memory}}"""
TRUSTCALL_INSTRUCTION_COLECCION = """Reflexiona sobre la siguiente interacción.

Usa las herramientas proporcionadas para conservar las memorias necesarias sobre el usuario.

Usa llamadas a herramientas en paralelo para gestionar a la vez las actualizaciones y las inserciones:"""


def call_model(state: MessagesState, config: RunnableConfig, store: BaseStore):
    """Carga las memorias del Store y las usa para personalizar la respuesta."""
    user_id = config["configurable"]["user_id"]

    # Recupera TODAS las memorias del usuario (search devuelve una lista)
    namespace = ("memories", user_id)
    memories = store.search(namespace)

    # Da formato a las memorias para el mensaje de sistema
    info = "\n".join(f"- {mem.value['content']}" for mem in memories)
    system_msg = MODEL_SYSTEM_MESSAGE_COLECCION.format(memory=info)

    response = model.invoke([SystemMessage(content=system_msg)] + state["messages"])
    return {"messages": response}


def write_memory(state: MessagesState, config: RunnableConfig, store: BaseStore):
    """Reflexiona sobre el historial del chat y actualiza la colección de memorias."""
    user_id = config["configurable"]["user_id"]
    namespace = ("memories", user_id)

    # Recupera las memorias existentes para dar contexto a Trustcall
    existing_items = store.search(namespace)

    # Formato que espera Trustcall: (clave, nombre de la herramienta, valor)
    tool_name = "Memory"
    existing_memories = (
        [(existing_item.key, tool_name, existing_item.value) for existing_item in existing_items]
        if existing_items
        else None
    )

    # Junta la instrucción y el historial del chat
    updated_messages = list(
        merge_message_runs(messages=[SystemMessage(content=TRUSTCALL_INSTRUCTION_COLECCION)] + state["messages"])
    )

    # Invoca el extractor
    result = trustcall_extractor.invoke({"messages": updated_messages, "existing": existing_memories})

    # Guarda las memorias de Trustcall en el Store
    for r, rmeta in zip(result["responses"], result["response_metadata"]):
        store.put(
            namespace,
            rmeta.get("json_doc_id", str(uuid.uuid4())),
            r.model_dump(mode="json"),
        )


builder = StateGraph(MessagesState)
builder.add_node("call_model", call_model)
builder.add_node("write_memory", write_memory)
builder.add_edge(START, "call_model")
builder.add_edge("call_model", "write_memory")
builder.add_edge("write_memory", END)

across_thread_memory = InMemoryStore()
within_thread_memory = MemorySaver()
graph = builder.compile(checkpointer=within_thread_memory, store=across_thread_memory)
print(graph.get_graph(xray=1).draw_mermaid())

# Hilo 1, usuario 1
config = {"configurable": {"thread_id": "1", "user_id": "1"}}
for texto in ("Hola, me llamo Lance", "Me gusta pasear en bici por San Francisco"):
    for chunk in graph.stream({"messages": [HumanMessage(content=texto)]}, config, stream_mode="values"):
        chunk["messages"][-1].pretty_print()

# Las memorias guardadas (una lista)
namespace = ("memories", "1")
for m in across_thread_memory.search(namespace):
    print(m.dict())

# Se amplía
for chunk in graph.stream({"messages": [HumanMessage(content="También me gusta ir a panaderías")]}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()

# Hilo NUEVO, mismo usuario
config = {"configurable": {"thread_id": "2", "user_id": "1"}}
for chunk in graph.stream({"messages": [HumanMessage(content="¿Qué panaderías me recomiendas?")]}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()
```

🔍 **Cómo leerlo:** tras «me llamo Lance» y «me gusta la bici por San Francisco», el Store tiene **una memoria por hecho**, cada una con su clave. Puedes afinar mucho las reglas de escritura de memorias (en el *prompt* de sistema y en el esquema); este es un ejemplo mínimo en el que el esquema es solo el contenido. En el hilo 2 recomienda panaderías de San Francisco **porque las memorias se cargaron** en la llamada al modelo.

⚠️ **Trampas**

- `r.model_dump(mode="json")` (no solo `model_dump()`): el Store guarda JSON; con `mode="json"` fechas y otros tipos se convierten a texto.
- El orden `zip(result["responses"], result["response_metadata"])` casa cada respuesta con **sus** metadatos.
- El `id` de cada memoria existente que le pasas a Trustcall **tiene que ser la clave del Store**; si no, un `json_doc_id` no apuntaría a nada.

🖱️ **Studio (vídeo).** Abre el grafo de la colección, cuéntale algo que hiciste («también fui en bici por Marin Headlands»): conversa con normalidad y además escribe memoria (el nodo `write_memory` muestra `null`: simplemente no devuelve nada al usuario). En un hilo nuevo pregunta «¿qué panaderías sugerirías después de ir en bici?»; la pestaña de memoria ahora muestra una **lista** de memorias, cada una con información distinta.

### 📌 Conceptos de la Lección 4

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Colección** | Varias memorias, cada una con su clave | `store.search(namespace)` |
| **Clave UUID** | Una clave única por memoria nueva | `str(uuid.uuid4())` |
| **`enable_inserts`** | Trustcall puede **añadir** documentos además de actualizar | `create_extractor(..., enable_inserts=True)` |
| **`existing` como lista** | Tuplas `(id, herramienta, valor)` | `(item.key, "Memory", item.value)` |
| **`json_doc_id`** | En los metadatos: la memoria que se **editó** (sin él, es nueva) | `rmeta.get("json_doc_id", str(uuid.uuid4()))` |
| **Búsqueda frente a lectura** | `search` (lista) en vez de `get` (una) | `store.search(("memories", user_id))` |
| **`merge_message_runs`** | Junta mensajes consecutivos del mismo tipo | `merge_message_runs(messages=[…])` |

---

## Lección 5 · Agente con memoria a largo plazo

**Objetivo:** construir **task_mAIstro**, un agente que **decide cuándo** y **en qué tipo de memoria** guardar: perfil, lista de tareas o instrucciones.

### 5.1 Qué cambia respecto a los chatbots

🎓 **Teoría.** Los chatbots anteriores **siempre** reflexionaban y guardaban memoria, con el mismo flujo de control. task_mAIstro **decide cuándo** guardar: por eso es un **agente** (toma decisiones que dictan el flujo). Además guarda en **varios tipos** de memoria: un **perfil** (información del usuario), una **colección de tareas** (ToDo) y, además de la memoria semántica, **memoria procedimental**: **instrucciones** dadas por el usuario sobre cómo crear las tareas.

### 5.2 Ver los cambios de Trustcall: el *listener* `Spy`

🎓 **Teoría.** Para que el agente informe «esta es la actualización exacta que hice», hay que ver **qué parche concreto añadió** Trustcall. El extractor es un *runnable* de LangChain, así que se le puede añadir un ***listener*** con **`with_listeners(on_end=spy)`** y obtener las ***runs*** (los pasos de su ejecución). Como Trustcall hace todas sus actualizaciones mediante **llamadas a herramientas**, basta recorrer el árbol de *runs* y quedarse con las que son de tipo `chat_model`. La clase `Spy` (totalmente personalizable) guarda esas llamadas en `called_tools`.

En la salida, la herramienta **`PatchDoc`** (interna de Trustcall, no un esquema tuyo) lleva `planned_edits` (el plan), el `json_doc_id` y los `patches`. Una función pequeña, `extract_tool_info`, lo formatea como texto: «documento X actualizado, plan, contenido añadido» y «nuevo Memory creado». **Ese texto se devolverá al agente** para que responda al usuario con los cambios reales.

💻 **Código** — `module-5/memory_agent.ipynb`. Parte de 4.1. Necesita `OPENAI_API_KEY`.

```python
"""Lección 5.2 · El espía (listener) que muestra las llamadas a herramientas de Trustcall."""


class Spy:
    """Escucha las ejecuciones de Trustcall y guarda las llamadas a herramientas que hizo el modelo.

    Attributes:
        called_tools: lista (una entrada por llamada al modelo) con las llamadas a herramientas hechas.
    """

    def __init__(self):
        """Crea el espía con la lista de llamadas vacía."""
        self.called_tools = []

    def __call__(self, run) -> None:
        """Recorre el árbol de ejecuciones y recoge las llamadas a herramientas de los modelos de chat."""
        q = [run]
        while q:
            r = q.pop()
            if r.child_runs:
                q.extend(r.child_runs)
            if r.run_type == "chat_model":
                self.called_tools.append(r.outputs["generations"][0][0]["message"]["kwargs"]["tool_calls"])


# Inicializa el espía
spy = Spy()

# Crea el extractor y añade el espía como listener
trustcall_extractor = create_extractor(model, tools=[Memory], tool_choice="Memory", enable_inserts=True)
trustcall_extractor_see_all_tool_calls = trustcall_extractor.with_listeners(on_end=spy)

# Primera extracción (con el extractor normal, sin listener)
instruction = """Extrae las memorias de la siguiente conversación:"""
conversation = [
    HumanMessage(content="Hola, soy Lance."),
    AIMessage(content="Encantado de conocerte, Lance."),
    HumanMessage(content="Esta mañana di un buen paseo en bici por San Francisco."),
]
result = trustcall_extractor.invoke({"messages": [SystemMessage(content=instruction)] + conversation})

# Actualización, esta vez con el extractor «espiado»
updated_conversation = [
    AIMessage(content="Qué bien, ¿qué hiciste después?"),
    HumanMessage(content="Fui a Tartine y me comí un cruasán."),
    AIMessage(content="¿En qué más estás pensando?"),
    HumanMessage(content="¡Estaba pensando en Japón y en volver este invierno!"),
]
system_msg = "Actualiza las memorias existentes y crea otras nuevas a partir de la siguiente conversación:"
tool_name = "Memory"
existing_memories = (
    [(str(i), tool_name, memory.model_dump()) for i, memory in enumerate(result["responses"])]
    if result["responses"]
    else None
)
result = trustcall_extractor_see_all_tool_calls.invoke(
    {"messages": [SystemMessage(content=system_msg)] + updated_conversation, "existing": existing_memories}
)

# Metadatos: el documento 0 se editó y se creó otro nuevo
for m in result["response_metadata"]:
    print(m)

# Respuestas ya parseadas
for m in result["responses"]:
    print(m)

# Todo lo que hizo Trustcall por debajo
print(spy.called_tools)
```

💻 **Código** — depende del anterior

```python
"""Lección 5.2b · Formatear lo que hizo Trustcall (parches y documentos nuevos)."""


def extract_tool_info(tool_calls: list, schema_name: str = "Memory") -> str:
    """Resume lo que hizo Trustcall: documentos actualizados (parches) y documentos nuevos.

    Args:
        tool_calls: ``spy.called_tools`` (lista de listas de llamadas a herramientas).
        schema_name: nombre de la herramienta del esquema (por ejemplo ``"Memory"``, ``"ToDo"``).

    Returns:
        Un texto con el plan y el contenido de cada actualización y de cada documento nuevo.
    """
    changes = []

    for call_group in tool_calls:
        for call in call_group:
            if call["name"] == "PatchDoc":
                patches = call["args"].get("patches") or [{}]  # (defensivo: puede no haber parches)
                changes.append(
                    {
                        "type": "update",
                        "doc_id": call["args"]["json_doc_id"],
                        "planned_edits": call["args"]["planned_edits"],
                        "value": patches[0].get("value"),
                    }
                )
            elif call["name"] == schema_name:
                changes.append({"type": "new", "value": call["args"]})

    # Da formato al resultado como una sola cadena
    result_parts = []
    for change in changes:
        if change["type"] == "update":
            result_parts.append(
                f"Documento {change['doc_id']} actualizado:\n"
                f"Plan: {change['planned_edits']}\n"
                f"Contenido añadido: {change['value']}"
            )
        else:
            result_parts.append(f"Nuevo {schema_name} creado:\nContenido: {change['value']}")

    return "\n\n".join(result_parts)


# Inspecciona spy.called_tools para ver exactamente qué pasó durante la extracción
schema_name = "Memory"
changes = extract_tool_info(spy.called_tools, schema_name)
print(changes)
```

🔍 **Qué verás:** algo como «Documento 0 actualizado: Plan: … Contenido añadido: … / Nuevo Memory creado: Contenido: …». **Esto es lo que el agente recibirá como respuesta de la herramienta.**

⚠️ En el original, `extract_tool_info` lee `call['args']['patches'][0]['value']` sin comprobar: si un parche no trae `value` (por ejemplo, una operación de borrado) o no hay parches, falla con `KeyError`/`IndexError`. Aquí se lee con `.get` (blindaje nuestro; el resultado normal no cambia).

### 5.3 El esquema de decisión y los esquemas de memoria

🎓 **Teoría.** task_mAIstro tiene **tres tipos de memoria**. Para **obligar al agente a elegir entre ellos** se usa un truco: una **herramienta de memoria**, un `TypedDict` (`UpdateMemory`) con un único campo que solo admite uno de tres valores (`'user'`, `'todo'`, `'instructions'`). El agente la llama cuando quiere actualizar memoria y devuelve una de las tres opciones: es un buen truco para **forzar una decisión y un esquema de salida concreto**.

Los esquemas, personalizables (son los que le gustan al ponente): un perfil `Profile` (nombre, ubicación, trabajo, conexiones, intereses) y una tarea `ToDo` (tarea, tiempo para completarla, fecha límite, soluciones y estado).

💻 **Código** — depende de 5.2

```python
"""Lección 5.3 · Herramienta de decisión y esquemas del perfil y de las tareas."""
from datetime import datetime
from typing import Literal, Optional

from typing_extensions import TypedDict


class UpdateMemory(TypedDict):
    """Decisión sobre qué tipo de memoria actualizar"""

    update_type: Literal["user", "todo", "instructions"]


class Profile(BaseModel):
    """Este es el perfil del usuario con el que estás chateando"""

    name: Optional[str] = Field(description="El nombre del usuario", default=None)
    location: Optional[str] = Field(description="El lugar donde está el usuario", default=None)
    job: Optional[str] = Field(description="El trabajo del usuario", default=None)
    connections: list[str] = Field(
        description="Conexiones personales del usuario, como familiares, amigos o compañeros de trabajo",
        default_factory=list,
    )
    interests: list[str] = Field(description="Intereses que tiene el usuario", default_factory=list)


class ToDo(BaseModel):
    """Una tarea de la lista del usuario."""

    task: str = Field(description="La tarea que hay que completar.")
    time_to_complete: Optional[int] = Field(description="Tiempo estimado para completar la tarea (minutos).")
    deadline: Optional[datetime] = Field(
        description="Fecha límite para completar la tarea (si procede)", default=None
    )
    solutions: list[str] = Field(
        description=(
            "Lista de soluciones concretas y accionables (por ejemplo, ideas específicas, proveedores de "
            "servicios u opciones concretas relevantes para completar la tarea)"
        ),
        min_length=1,  # el curso usa ``min_items=1`` (obsoleto en Pydantic v2)
        default_factory=list,
    )
    status: Literal["not started", "in progress", "done", "archived"] = Field(
        description="Estado actual de la tarea", default="not started"
    )


# Extractor de Trustcall para actualizar el perfil (un solo documento)
profile_extractor = create_extractor(model, tools=[Profile], tool_choice="Profile")
```

⚠️ **`min_items` → `min_length`.** El notebook usa `Field(min_items=1)`; en Pydantic v2 es un parámetro **obsoleto** (genera un aviso de deprecación). Aquí se usa `min_length=1` (corrección nuestra; no se ha comparado el comportamiento del modelo real con ambos).

### 5.4 El flujo, los *prompts* y los nodos

🎓 **Teoría.**

```
START ─► task_mAIstro ──(route_message)──┬─► update_profile ──┐
              ▲                          ├─► update_todos ────┤  (cada uno responde con un ToolMessage)
              └──────────────────────────┴─► update_instructions ┘
                                         └─► END   (si el modelo no llamó a ninguna herramienta)
```

- **`task_mAIstro`** (el núcleo): carga las tres memorias (en tres espacios de nombres distintos: `("profile", user_id)`, `("todo", user_id)` y `("instructions", user_id)`), las inyecta en el *prompt* de sistema y llama a un modelo con **`UpdateMemory` enlazada**. Decide **una de cuatro cosas**: actualizar la lista de tareas, las instrucciones o el perfil, o **responder directamente** (sin llamada a herramienta → `END`). El *prompt* le dice cuándo usar cada tipo y **qué comunicar** al usuario: no decirle que actualizó el perfil; sí decírselo cuando actualiza las tareas; no decirle que actualizó las instrucciones; y, **ante la duda, actualizar la lista de tareas**.
- **`route_message`** (arista condicional): mira el último mensaje; si es una llamada a herramienta, lee `update_type` y enruta a `update_profile`, `update_todos` o `update_instructions`.
- **`update_profile`**: igual que el perfil de la Lección 3, con `profile_extractor` (sin inserciones: es un solo documento).
- **`update_todos`**: igual que la colección de la Lección 4, con el extractor de `ToDo` y `enable_inserts`, **más el espía**: devuelve al agente `extract_tool_info(spy.called_tools, "ToDo")`.
- **`update_instructions`**: la **memoria procedimental**. Llama al modelo con las instrucciones actuales y el historial y guarda las nuevas bajo la clave `user_instructions`.
- ⚠️ **Cada llamada a herramienta necesita su `ToolMessage`.** Cuando un modelo de chat llama a una herramienta espera un mensaje de herramienta que **confirme que se ejecutó**. Los tres nodos `update_*` devuelven un mensaje con `"role": "tool"` y el `tool_call_id` de la llamada. El vídeo lo califica de **crucial** al construir agentes.
- ⚠️ **`state["messages"][:-1]`.** A Trustcall se le pasan los mensajes **sin el último** (la llamada a herramienta del agente, que aún no tiene respuesta).

💻 **Código** — depende de 5.2 y 5.3. Necesita `OPENAI_API_KEY`.

```python
"""Lección 5.4 · task_mAIstro: prompts, nodos, arista condicional y grafo."""
from langgraph.graph import END

MODEL_SYSTEM_MESSAGE_AGENTE = f"""Eres un chatbot útil.

Estás diseñado para ser un compañero del usuario y ayudarle a llevar su lista de tareas (ToDo).
{IDIOMA}

Tienes una memoria a largo plazo que registra tres cosas:
1. El perfil del usuario (información general sobre él)
2. La lista de tareas (ToDo) del usuario
3. Instrucciones generales para actualizar la lista de tareas

Este es el perfil actual del usuario (puede estar vacío si aún no se ha recogido información):
<user_profile>
{{user_profile}}
</user_profile>

Esta es la lista de tareas actual (puede estar vacía si aún no se ha añadido ninguna):
<todo>
{{todo}}
</todo>

Estas son las preferencias actuales indicadas por el usuario para actualizar la lista de tareas (pueden estar vacías si aún no se ha indicado ninguna):
<instructions>
{{instructions}}
</instructions>

Estas son tus instrucciones para razonar sobre los mensajes del usuario:

1. Razona con cuidado sobre los mensajes del usuario tal y como se presentan a continuación.

2. Decide si hay que actualizar alguna parte de tu memoria a largo plazo:
- Si el usuario ha dado información personal, actualiza su perfil llamando a la herramienta UpdateMemory con el tipo `user`
- Si se mencionan tareas, actualiza la lista de tareas llamando a la herramienta UpdateMemory con el tipo `todo`
- Si el usuario ha indicado preferencias sobre cómo actualizar la lista de tareas, actualiza las instrucciones llamando a la herramienta UpdateMemory con el tipo `instructions`

3. Dile al usuario que has actualizado tu memoria, si procede:
- No le digas al usuario que has actualizado su perfil
- Dile al usuario cuándo actualizas la lista de tareas
- No le digas al usuario que has actualizado las instrucciones

4. Ante la duda, actualiza la lista de tareas. No hace falta pedir permiso explícito.

5. Responde con naturalidad al usuario después de llamar a la herramienta para guardar memorias, o si no se llamó a ninguna herramienta."""
TRUSTCALL_INSTRUCTION_AGENTE = """Reflexiona sobre la siguiente interacción.

Usa las herramientas proporcionadas para conservar las memorias necesarias sobre el usuario.

Usa llamadas a herramientas en paralelo para gestionar a la vez las actualizaciones y las inserciones.

Hora del sistema: {time}"""
CREATE_INSTRUCTIONS = """Reflexiona sobre la siguiente interacción.

A partir de esta interacción, actualiza tus instrucciones sobre cómo actualizar los elementos de la lista de tareas.

Usa cualquier comentario del usuario para actualizar cómo le gusta que se añadan los elementos, etc.

Tus instrucciones actuales son:

<current_instructions>
{current_instructions}
</current_instructions>"""


def task_mAIstro(state: MessagesState, config: RunnableConfig, store: BaseStore):
    """Carga las memorias del Store y las usa para personalizar la respuesta (o decide actualizarlas)."""
    user_id = config["configurable"]["user_id"]

    # Perfil
    memories = store.search(("profile", user_id))
    user_profile = memories[0].value if memories else None

    # Tareas
    memories = store.search(("todo", user_id))
    todo = "\n".join(f"{mem.value}" for mem in memories)

    # Instrucciones personalizadas
    memories = store.search(("instructions", user_id))
    instructions = memories[0].value if memories else ""

    system_msg = MODEL_SYSTEM_MESSAGE_AGENTE.format(user_profile=user_profile, todo=todo, instructions=instructions)

    # Responde con la memoria y el historial; la herramienta UpdateMemory fuerza una decisión estructurada
    response = model.bind_tools([UpdateMemory], parallel_tool_calls=False).invoke(
        [SystemMessage(content=system_msg)] + state["messages"]
    )
    return {"messages": [response]}


def update_profile(state: MessagesState, config: RunnableConfig, store: BaseStore):
    """Reflexiona sobre el historial del chat y actualiza el perfil."""
    user_id = config["configurable"]["user_id"]
    namespace = ("profile", user_id)

    existing_items = store.search(namespace)
    tool_name = "Profile"
    existing_memories = (
        [(existing_item.key, tool_name, existing_item.value) for existing_item in existing_items]
        if existing_items
        else None
    )

    # [:-1] quita el último mensaje (la llamada a herramienta del agente, que aún no tiene su ToolMessage)
    trustcall_instruction_formatted = TRUSTCALL_INSTRUCTION_AGENTE.format(time=datetime.now().isoformat())
    updated_messages = list(
        merge_message_runs(messages=[SystemMessage(content=trustcall_instruction_formatted)] + state["messages"][:-1])
    )

    result = profile_extractor.invoke({"messages": updated_messages, "existing": existing_memories})

    for r, rmeta in zip(result["responses"], result["response_metadata"]):
        store.put(namespace, rmeta.get("json_doc_id", str(uuid.uuid4())), r.model_dump(mode="json"))

    # Responde a la llamada a herramienta del agente
    tool_calls = state["messages"][-1].tool_calls
    return {"messages": [{"role": "tool", "content": "perfil actualizado", "tool_call_id": tool_calls[0]["id"]}]}


def update_todos(state: MessagesState, config: RunnableConfig, store: BaseStore):
    """Reflexiona sobre el historial del chat y actualiza la lista de tareas."""
    user_id = config["configurable"]["user_id"]
    namespace = ("todo", user_id)

    existing_items = store.search(namespace)
    tool_name = "ToDo"
    existing_memories = (
        [(existing_item.key, tool_name, existing_item.value) for existing_item in existing_items]
        if existing_items
        else None
    )

    trustcall_instruction_formatted = TRUSTCALL_INSTRUCTION_AGENTE.format(time=datetime.now().isoformat())
    updated_messages = list(
        merge_message_runs(messages=[SystemMessage(content=trustcall_instruction_formatted)] + state["messages"][:-1])
    )

    # El espía permite ver qué parches y qué documentos nuevos ha producido Trustcall
    spy = Spy()
    todo_extractor = create_extractor(model, tools=[ToDo], tool_choice=tool_name, enable_inserts=True).with_listeners(
        on_end=spy
    )

    result = todo_extractor.invoke({"messages": updated_messages, "existing": existing_memories})

    for r, rmeta in zip(result["responses"], result["response_metadata"]):
        store.put(namespace, rmeta.get("json_doc_id", str(uuid.uuid4())), r.model_dump(mode="json"))

    # Responde a la llamada a herramienta del agente, con el detalle de lo que hizo Trustcall
    tool_calls = state["messages"][-1].tool_calls
    todo_update_msg = extract_tool_info(spy.called_tools, tool_name)
    return {"messages": [{"role": "tool", "content": todo_update_msg, "tool_call_id": tool_calls[0]["id"]}]}


def update_instructions(state: MessagesState, config: RunnableConfig, store: BaseStore):
    """Reflexiona sobre el historial del chat y actualiza las instrucciones (memoria procedimental)."""
    user_id = config["configurable"]["user_id"]
    namespace = ("instructions", user_id)

    existing_memory = store.get(namespace, "user_instructions")

    system_msg = CREATE_INSTRUCTIONS.format(current_instructions=existing_memory.value if existing_memory else None)
    new_memory = model.invoke(
        [SystemMessage(content=system_msg)]
        + state["messages"][:-1]
        + [HumanMessage(content="Por favor, actualiza las instrucciones según la conversación")]
    )

    # Sobrescribe las instrucciones (misma clave)
    store.put(namespace, "user_instructions", {"memory": new_memory.content})
    tool_calls = state["messages"][-1].tool_calls
    return {
        "messages": [{"role": "tool", "content": "instrucciones actualizadas", "tool_call_id": tool_calls[0]["id"]}]
    }


def route_message(
    state: MessagesState, config: RunnableConfig, store: BaseStore
) -> Literal["__end__", "update_todos", "update_instructions", "update_profile"]:
    """Arista condicional: decide si hay que actualizar la memoria y cuál."""
    message = state["messages"][-1]
    if len(message.tool_calls) == 0:
        return END
    tool_call = message.tool_calls[0]
    if tool_call["args"]["update_type"] == "user":
        return "update_profile"
    elif tool_call["args"]["update_type"] == "todo":
        return "update_todos"
    elif tool_call["args"]["update_type"] == "instructions":
        return "update_instructions"
    else:
        raise ValueError


# Crea el grafo y todos los nodos
builder = StateGraph(MessagesState)
builder.add_node("task_mAIstro", task_mAIstro)
builder.add_node("update_todos", update_todos)
builder.add_node("update_profile", update_profile)
builder.add_node("update_instructions", update_instructions)
builder.add_edge(START, "task_mAIstro")
builder.add_conditional_edges("task_mAIstro", route_message)
builder.add_edge("update_todos", "task_mAIstro")
builder.add_edge("update_profile", "task_mAIstro")
builder.add_edge("update_instructions", "task_mAIstro")

# Store para la memoria a largo plazo (entre hilos) y checkpointer para la de corto plazo (dentro del hilo)
across_thread_memory = InMemoryStore()
within_thread_memory = MemorySaver()

# Compilamos el grafo con el checkpointer y el store
graph = builder.compile(checkpointer=within_thread_memory, store=across_thread_memory)
print(graph.get_graph(xray=1).draw_mermaid())
```

⚠️ **Detalles que conviene saber**

- **`parallel_tool_calls=False`** es un parámetro de **OpenAI**: obliga a hacer **una sola** llamada a herramienta por turno, y por eso `route_message` mira solo `tool_calls[0]`. Con otro proveedor puede no existir.
- Las instrucciones se guardan como `{"memory": texto}`, pero `task_mAIstro` interpola **el diccionario entero** (`memories[0].value`) en el *prompt*; funciona, aunque el modelo ve `{'memory': '…'}`. Es el comportamiento del curso y se mantiene.
- El *prompt* de Trustcall incluye la **hora del sistema** (`datetime.now()`), que permite al modelo interpretar fechas relativas («a finales de noviembre»).
- `route_message` lleva `Literal[...]` como tipo de retorno: así LangGraph sabe, **sin** `path_map`, a qué nodos puede ir la arista y los dibuja en el grafo.

### 5.5 task_mAIstro en acción

💻 **Código** — depende de 5.4. Necesita `OPENAI_API_KEY`.

```python
"""Lección 5.5 · Perfil, tareas, instrucciones y un hilo nuevo."""


def decir(texto: str, config: dict) -> None:
    """Envía un mensaje al grafo e imprime cada actualización del último mensaje."""
    for chunk in graph.stream({"messages": [HumanMessage(content=texto)]}, config, stream_mode="values"):
        chunk["messages"][-1].pretty_print()


# thread_id: memoria a corto plazo; user_id: memoria a largo plazo
config = {"configurable": {"thread_id": "1", "user_id": "Lance"}}

# 1) Perfil
decir("Me llamo Lance. Vivo en SF con mi mujer. Tengo una hija de 1 año.", config)

# 2) Una tarea
decir("Mi mujer me ha pedido que reserve clases de natación para la bebé.", config)

# 3) Instrucciones sobre cómo crear las tareas (memoria procedimental)
decir("Al crear o actualizar tareas, incluye negocios o proveedores locales concretos.", config)
for memory in across_thread_memory.search(("instructions", "Lance")):
    print(memory.value)

# 4) Otra tarea, que ya usa las instrucciones
decir("Tengo que arreglar la cerradura eléctrica Yale atascada de la puerta.", config)
for memory in across_thread_memory.search(("todo", "Lance")):
    print(memory.value)

# 5) Actualizar una tarea existente y añadir otra
decir("Lo de las clases de natación tengo que tenerlo hecho a finales de noviembre.", config)
decir("Tengo que devolver la llamada al concesionario City Toyota para programar la revisión del coche.", config)
for memory in across_thread_memory.search(("todo", "Lance")):
    print(memory.value)

# 6) Hilo NUEVO, mismo usuario: responde con la memoria, sin llamar a herramientas
config = {"configurable": {"thread_id": "2", "user_id": "Lance"}}
decir("Tengo 30 minutos, ¿qué tareas puedo hacer?", config)
decir("Sí, dame algunas opciones a las que llamar para las clases de natación.", config)
```

🔍 **Qué verás (vídeo):**

1. **Perfil:** una llamada a herramienta (`user`), el perfil se actualiza y **no se dice nada** al usuario sobre cómo.
2. **Tarea:** llamada a `todo`; el mensaje de herramienta viene directamente de Trustcall («se crea una nueva tarea») y el modelo responde «he añadido una nueva tarea a tu lista».
3. **Instrucciones:** llamada a `instructions`; en el Store aparecen las instrucciones nuevas.
4. **Otra tarea:** el mensaje de herramienta detalla lo que hizo Trustcall: **creó** la tarea nueva y **actualizó** la anterior con negocios locales (en el vídeo, una escuela de natación concreta).
5. **Actualizar:** «tiene que estar hecho a finales de noviembre» añade la fecha límite a la tarea existente.
6. **Hilo nuevo:** responde con la lista de tareas y el tiempo estimado, **sin llamadas a herramienta**.

Los modelos varían entre ejecuciones; no esperes exactamente los mismos textos.

🎓 **En LangSmith (vídeo).** En la traza de `task_mAIstro`, la llamada al modelo muestra enlazada la herramienta `UpdateMemory` y, cuando se llama, devuelve `todo`; el enrutador va a `update_todos`; dentro está la llamada a Trustcall, cuyo modelo llama a **`PatchDoc`** con las **ediciones planificadas** sobre la tarea existente (p. ej., «añadir una fecha límite»). Así se ve, mano a mano con LangSmith, qué ocurre bajo el capó.

### 5.6 En Studio: `default-user` y uso real

🖱️ **Pasos (vídeo).** En la pestaña de memoria aparece `default-user`: es lo que usa Studio cuando **no se especifica `user_id`** en el campo *configurable*. Puedes preguntar de forma abierta («¿qué tengo que hacer hoy o mañana?», «¿hay algo que necesite hacer sí o sí mañana?»), actualizar tareas en lenguaje natural, añadir nuevas, salir de la aplicación y volver más tarde: **las memorias se guardan localmente**. La clave: puedes cambiar los esquemas de las tareas o del perfil y reutilizar estos principios en otras aplicaciones centradas en la memoria.

### 📌 Conceptos de la Lección 5

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Agente frente a chatbot** | El modelo **decide** cuándo guardar memoria | `model.bind_tools([UpdateMemory])` |
| **Herramienta de decisión** | Fuerza elegir entre tres tipos de memoria | `update_type: Literal['user','todo','instructions']` |
| **Memoria semántica** | Perfil (documento) y tareas (colección) | `("profile", uid)`, `("todo", uid)` |
| **Memoria procedimental** | Instrucciones que el agente reescribe | `("instructions", uid)` / `user_instructions` |
| **`route_message`** | Arista condicional según `update_type` | `add_conditional_edges("task_mAIstro", route_message)` |
| **`ToolMessage` de respuesta** | Toda llamada a herramienta se cierra con su respuesta | `{"role": "tool", "content": …, "tool_call_id": …}` |
| **`Spy` / `with_listeners`** | Ver los parches que aplica Trustcall | `extractor.with_listeners(on_end=spy)` |
| **`PatchDoc`** | Herramienta interna: `json_doc_id`, `planned_edits`, `patches` | `extract_tool_info` |
| **`[:-1]`** | Excluye la llamada a herramienta aún sin respuesta | `state["messages"][:-1]` |
| **`default-user`** | `user_id` por defecto en Studio | `config["configurable"]["user_id"]` |

---

## Archivos de Studio del Módulo 5

El curso trae siete archivos en `module-5/studio/`. El original que se conserva en `_archivo/` **solo lista sus nombres** (no incluye su código):

| Archivo original | Qué contiene (según los vídeos) |
|---|---|
| `memory_store.py` | El chatbot con memoria de cadena de la Lección 2 |
| `memoryschema_profile.py` | El chatbot con perfil y Trustcall de la Lección 3 |
| `memoryschema_collection.py` | El chatbot con colección de la Lección 4 (el vídeo lo abre como `chatbot_memory_collection`) |
| `memory_agent.py` | task_mAIstro, la Lección 5 |
| `configuration.py` | La configuración (el `user_id`; el vídeo dice que Studio usa `default-user` si no se indica) |
| `langgraph.json` | Declara los grafos servidos |
| `requirements.txt` | Dependencias del proyecto de Studio |

💻 **Cómo servir el ejemplo final de este módulo** (adaptación nuestra; ver el recuadro de pruebas). El ejemplo deja los grafos como variables de módulo, **sin *checkpointer* ni *store*** (Studio aporta los suyos). Un `langgraph.json` colocado en esta carpeta (`05-Modulo-5-Memoria-a-Largo-Plazo/`) podría ser:

```json
{
  "graphs": {
    "memory_store": "./05-Modulo-5-Ejemplo-Final.py:graph_memory_store",
    "memoryschema_profile": "./05-Modulo-5-Ejemplo-Final.py:graph_memoryschema_profile",
    "memoryschema_collection": "./05-Modulo-5-Ejemplo-Final.py:graph_memoryschema_collection",
    "memory_agent": "./05-Modulo-5-Ejemplo-Final.py:graph_memory_agent"
  },
  "env": "../../.env",
  "dependencies": ["."]
}
```

Luego, desde esa carpeta: `langgraph dev` y, en otra terminal, `python 05-Modulo-5-Ejemplo-Final.py sdk`, que lanza `memory_agent` y **lee con el SDK** lo que se guardó en el Store del servidor (lo que Studio muestra en su pestaña de memoria; es una ampliación nuestra, no está en el curso). Las variables de módulo solo se crean si hay clave del modelo en el entorno.

> **Qué se ha probado y qué no:** con un modelo **simulado** (sin proveedor real ni claves reales), `langgraph dev` arrancó con este `langgraph.json` y el archivo real del ejemplo final, sirvió los cuatro grafos y el SDK los ejecutó; el Store que aporta el servidor recibió las memorias (se leyeron con `client.store.search_items`). Se comprobó también que, sin `user_id`, el servidor lo entrega **vacío** y que con el ajuste del ejemplo se usa `default-user`. **No se ha probado** con claves reales de OpenAI, ni la interfaz web de Studio en un navegador, ni cómo guarda `langgraph dev` las memorias entre reinicios. La ruta `"env": "../../.env"` es una suposición nuestra para esta estructura de carpetas.

⚠️ **Trampas de Studio y del servidor local**

- **Ejecuta `langgraph dev` donde esté el `langgraph.json`.** El servidor crea una carpeta **`.langgraph_api/`** ahí (comprobado): es donde guarda lo local; no la borres si quieres conservar las memorias entre ejecuciones.
- Si no escribes `user_id`, el servidor lo entrega vacío (ver 2.4) y el ejemplo usa `default-user`.
- Los grafos de las lecciones 2 y 3 **comparten espacio de nombres** (ver 3.8): usa un `user_id` por grafo.
- Si el puerto 2024 está ocupado, `langgraph dev` elige otro y lo avisa: pásalo al SDK (`python 05-Modulo-5-Ejemplo-Final.py sdk http://127.0.0.1:PUERTO`).
- Studio **no funciona en Google Colab**.

---

## Resumen del Módulo 5

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Un almacén de memorias entre hilos | `store = InMemoryStore()` y `builder.compile(checkpointer=…, store=store)` |
| Guardar una memoria | `store.put(("memory", user_id), "user_memory", {"memory": "…"})` |
| Leer una / todas | `store.get(ns, key)` / `store.search(ns)` |
| Acceder al almacén en un nodo | `def nodo(state, config: RunnableConfig, store: BaseStore)` |
| El usuario de la ejecución | `config["configurable"]["user_id"]` |
| Que el modelo devuelva un esquema | `model.with_structured_output(Esquema)` |
| Actualizar un perfil con un parche | `create_extractor(model, tools=[Esquema], tool_choice="Esquema")` + `existing={"Esquema": doc}` |
| Una colección con altas y ediciones | `enable_inserts=True` + `existing=[(clave, "Esquema", valor)]` |
| Saber qué memoria se editó | `rmeta.get("json_doc_id", str(uuid.uuid4()))` |
| Ver los parches de Trustcall | `extractor.with_listeners(on_end=spy)` → `spy.called_tools` |
| Obligar al agente a elegir | `bind_tools([UpdateMemory])` con `Literal[...]` |
| Cerrar una llamada a herramienta | `{"role": "tool", "content": …, "tool_call_id": …}` |
| Borrar / listar | 📘 `store.delete(ns, key)` / `store.list_namespaces()` |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| `KeyError: 'user_id'` | Falta `user_id` en `config["configurable"]`; pásalo siempre |
| `InvalidNamespaceError` («labels cannot be empty») | `user_id` vacío (pasa en `langgraph dev` si no lo escribes) |
| Falla `put` | El valor no es un diccionario |
| Se pierden las memorias al salir | `InMemoryStore` vive solo en memoria |
| Perfil sobrescrito del todo | Es lo esperado con una clave fija; para parches, usa Trustcall |
| `ValidationError` con esquemas complejos | Límite de `with_structured_output`; Trustcall valida y parchea |
| Trustcall no encuentra el documento | `existing` mal formado: `{"NombreHerramienta": doc}` o `(id, herramienta, valor)` |
| El `json_doc_id` no apunta a nada | El id de las memorias existentes no es la clave del Store |
| Llamada a herramienta sin respuesta | Falta el `ToolMessage` con su `tool_call_id` (los proveedores esperan la respuesta de cada llamada) |
| El agente no distingue sus tipos de memoria | Revisa `UpdateMemory` y el *prompt* de `task_mAIstro` |
| `parallel_tool_calls` da error | Es un parámetro de OpenAI; quítalo con otro proveedor |
| Los grafos de Studio se pisan | Comparten espacio de nombres: usa otro `user_id` |
| `min_items` avisa de obsoleto | Pydantic v2: `min_length` |

### ✅ Lista de comprobación

- [ ] Vídeo «Module 5 Introduction» visto en la plataforma (sin transcripción) y la Lección 1 leída
- [ ] L2 Store: `put`, `get` y `search` ejecutados; chatbot con memoria probado en dos hilos
- [ ] L3 Perfil: `with_structured_output` y Trustcall (extracción y actualización con `existing`)
- [ ] L3: esquema complejo con y sin Trustcall (opcional)
- [ ] L4 Colección: `enable_inserts`, tuplas `existing` y `json_doc_id` entendidos
- [ ] L5 task_mAIstro: `Spy`, `UpdateMemory`, tres nodos de actualización y `ToolMessage`
- [ ] (Opcional) Los cuatro grafos en Studio y la pestaña de memoria · Encuesta del módulo
- [ ] Ejemplo final ejecutado (`store`, `chatbot`, `perfil`, `trustcall`, `coleccion`, `agente`)

---

## Ejemplo final integrador del Módulo 5

Un único programa, **Agente con memoria a largo plazo (task_mAIstro)**, que reúne todo lo explicado en este documento. Está guardado también como archivo ejecutable: `05-Modulo-5-Ejemplo-Final.py` (misma carpeta).

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| `demo_store()` | 1 – 2.1 | `put`/`get`/`search`, perfil frente a colección, `list_namespaces`/`delete` |
| `construir_chatbot_store()`, `demo_chatbot()` | 2.2 – 2.3 | Chatbot con memoria de cadena entre hilos |
| `obtener_id_usuario()` | 2.4 | `user_id` vacío o ausente → `default-user` |
| `UserProfileDict`, `UserProfile`, `formatear_perfil()`, `construir_chatbot_perfil()`, `demo_perfil()` | 3.1 – 3.3, 3.8 | Perfil con `with_structured_output` y con Trustcall |
| `TelegramAndTrustFallPreferences` (y esquemas anidados), `demo_complejo()` | 3.4, 3.7 | Esquema complejo con y sin Trustcall |
| `Memory`, `MemoryCollection`, `construir_chatbot_coleccion()`, `demo_coleccion()` | 4 | Colección con `enable_inserts` y claves UUID |
| `Spy`, `extract_tool_info()`, `demo_trustcall()` | 3.5 – 3.6, 4.2 – 4.3, 5.2 | Extraer, actualizar, insertar y espiar a Trustcall |
| `Profile`, `ToDo`, `UpdateMemory`, `construir_agente()`, `demo_agente()` | 5 | task_mAIstro: tres memorias, `route_message` y `ToolMessage` |
| `demo_chat()` | 5.6 | Conversar con el agente en la terminal (ampliación nuestra) |
| `graph_memory_store`, `graph_memoryschema_profile`, `graph_memoryschema_collection`, `graph_memory_agent`, `demo_sdk()` | «Archivos de Studio» | Grafos para `langgraph dev` y lectura del Store con el SDK |

### Código completo

```python
"""
EJEMPLO FINAL DEL MÓDULO 5 · Agente con memoria a largo plazo (task_mAIstro)
============================================================================

Un único programa que reúne TODO lo explicado en el Módulo 5 de «Introduction to
LangGraph - Python»: el *LangGraph Store*, los chatbots con memoria (cadena, perfil con
Trustcall y colección) y el agente **task_mAIstro**, que decide cuándo y en qué tipo de
memoria guardar (perfil, lista de tareas o instrucciones).

    Lección 1 · Memoria a corto vs. largo plazo .. conceptos (perfil frente a colección; hilo
                                                    frente a usuario): ``demo_store`` los muestra.
    Lección 2 · LangGraph Store .................. ``put`` / ``get`` / ``search`` (``demo_store``) y
                                                    chatbot con memoria entre hilos (``demo_chatbot``).
    Lección 3 · Memory Schema + Profile .......... salida estructurada y Trustcall (``demo_perfil``,
                                                    ``demo_trustcall``, ``demo_complejo``).
    Lección 4 · Memory Schema + Collection ....... colección con ``enable_inserts`` (``demo_coleccion``).
    Lección 5 · Agente con memoria ............... task_mAIstro: tres memorias, ``Spy`` y ``ToolMessage``
                                                    (``demo_agente``; ``demo_chat`` para conversar).

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY`` para las demos con modelo.
  La demo ``store`` NO necesita modelo ni claves.
* Paquetes: langgraph, langchain, langchain-openai, trustcall, pydantic, python-dotenv
  (y langgraph-sdk para ``sdk``).
* Todo se guarda en un ``InMemoryStore``: **desaparece al terminar el programa** (como en el curso).

Uso
---
    python 05-Modulo-5-Ejemplo-Final.py                      # solo la demo sin modelo (store)
    python 05-Modulo-5-Ejemplo-Final.py chatbot perfil       # con OPENAI_API_KEY
    python 05-Modulo-5-Ejemplo-Final.py trustcall coleccion  # el extractor y la colección
    python 05-Modulo-5-Ejemplo-Final.py agente               # task_mAIstro con las entradas del curso
    python 05-Modulo-5-Ejemplo-Final.py chat                 # conversar con task_mAIstro (terminal)
    python 05-Modulo-5-Ejemplo-Final.py todas                # todas las demos (menos chat y sdk)
    python 05-Modulo-5-Ejemplo-Final.py sdk [URL]            # con «langgraph dev» en marcha
"""

import asyncio
import os
import sys
import uuid
from datetime import datetime
from typing import List, Literal, Optional

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import (
    AIMessage,
    HumanMessage,
    SystemMessage,
    merge_message_runs,
)
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.store.base import BaseStore
from langgraph.store.memory import InMemoryStore
from pydantic import BaseModel, Field, ValidationError
from trustcall import create_extractor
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
# Límites: no está probado con DeepSeek; este módulo usa llamada a herramientas y salida
# estructurada (Trustcall, ``with_structured_output``), cuyo soporte depende del proveedor,
# y ``parallel_tool_calls=False`` es un parámetro de OpenAI.
MODELO = "openai:gpt-4o"

URL_LOCAL = "http://127.0.0.1:2024"        # servidor de ``langgraph dev``
ID_USUARIO_POR_DEFECTO = "default-user"    # el que usa el curso en Studio si no se indica ``user_id``
IDIOMA = "Responde siempre en español de España."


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


def obtener_id_usuario(config: RunnableConfig) -> str:
    """Obtiene el ``user_id`` de la configuración del grafo.

    El curso lo lee con ``config["configurable"]["user_id"]``; en Studio, si no se escribe, usa
    ``default-user``. Aquí se hace igual en todas partes para que el mismo grafo sirva en el *script* y
    en Studio. Se comprobó con ``langgraph dev`` (langgraph-api 0.16.6) que, si no se indica, el servidor
    entrega ``user_id`` como **cadena vacía** (no falta la clave), y el Store rechaza espacios de nombres
    con etiquetas vacías; por eso se usa ``or`` y no solo el valor por defecto de ``get``.

    Args:
        config: configuración de la ejecución (``{"configurable": {"user_id": ...}}``).

    Returns:
        El identificador del usuario (o ``ID_USUARIO_POR_DEFECTO`` si falta o está vacío).
    """
    return config["configurable"].get("user_id") or ID_USUARIO_POR_DEFECTO


def ejecutar(grafo, texto: str, config: dict) -> None:
    """Envía un mensaje al grafo e imprime cada actualización del último mensaje.

    Args:
        grafo: grafo compilado con ``MessagesState``.
        texto: mensaje del usuario.
        config: configuración con ``thread_id`` (memoria a corto plazo) y ``user_id`` (a largo plazo).
    """
    for chunk in grafo.stream({"messages": [HumanMessage(content=texto)]}, config, stream_mode="values"):
        chunk["messages"][-1].pretty_print()


def mostrar_memorias(store: BaseStore, namespace: tuple, titulo: str = "") -> None:
    """Imprime todo lo que hay guardado en un espacio de nombres del Store.

    Args:
        store: almacén de memoria a largo plazo.
        namespace: espacio de nombres a consultar (por ejemplo ``("todo", "Lance")``).
        titulo: texto opcional que se imprime antes del contenido.
    """
    if titulo:
        print(titulo)
    memorias = store.search(namespace)
    if not memorias:
        print("  (vacío)")
    for memoria in memorias:
        print(f"  [{memoria.key}] {memoria.value}")


# =============================================================================
# LECCIONES 1 y 2 · EL STORE (sin modelo)
# =============================================================================
def demo_store() -> None:
    """Muestra la API del Store: espacio de nombres, clave y valor; perfil frente a colección.

    No necesita modelo ni claves.
    """
    print("\n===== Lecciones 1 y 2 · LangGraph Store =====")
    in_memory_store = InMemoryStore()

    # Un espacio de nombres (como un directorio), una clave (como un archivo) y un valor (un diccionario)
    user_id = "1"
    namespace_for_memory = (user_id, "memories")
    key = str(uuid.uuid4())
    value = {"food_preference": "Me gusta la pizza"}  # el valor DEBE ser un diccionario
    in_memory_store.put(namespace_for_memory, key, value)

    # search: todas las memorias de un espacio de nombres (devuelve una lista)
    memories = in_memory_store.search(namespace_for_memory)
    print("search ->", type(memories).__name__, "con", len(memories), "elemento(s)")
    print("metadatos:", memories[0].dict())
    print("clave y valor:", memories[0].key, memories[0].value)

    # get: una memoria concreta por espacio de nombres y clave
    memory = in_memory_store.get(namespace_for_memory, key)
    print("get ->", memory.dict())

    # Perfil (una sola clave que se sobrescribe) frente a colección (una clave nueva por memoria)
    perfil: dict = {"user_name": "Lance", "interests": ["bici", "tecnología", "café"]}
    in_memory_store.put(("perfil", user_id), "user_profile", perfil)
    in_memory_store.put(("perfil", user_id), "user_profile", {**perfil, "interests": perfil["interests"] + ["pizza"]})
    print("\nPerfil (sigue habiendo UNA sola memoria):")
    mostrar_memorias(in_memory_store, ("perfil", user_id))

    for contenido in ("Me llamo Lance", "Me gusta pasear en bici por San Francisco"):
        in_memory_store.put(("coleccion", user_id), str(uuid.uuid4()), {"content": contenido})
    print("\nColección (una clave UUID por memoria):")
    mostrar_memorias(in_memory_store, ("coleccion", user_id))

    # Operaciones que el curso no usa (ver la guía, 📘): ``list_namespaces`` y ``delete``
    print("\nEspacios de nombres:", in_memory_store.list_namespaces())
    in_memory_store.delete(namespace_for_memory, key)
    print("Tras delete, get ->", in_memory_store.get(namespace_for_memory, key))


# =============================================================================
# LECCIÓN 2 · CHATBOT CON MEMORIA ENTRE HILOS (cadena de texto)
# =============================================================================
MODEL_SYSTEM_MESSAGE = f"""Eres un asistente útil con memoria que proporciona información sobre el usuario.
Si tienes memoria de este usuario, úsala para personalizar tus respuestas.
{IDIOMA}
Esta es la memoria (puede estar vacía): {{memory}}"""

# Crea la memoria nueva a partir del historial del chat y de la memoria existente
CREATE_MEMORY_INSTRUCTION = """Estás recopilando información sobre el usuario para personalizar tus respuestas.

INFORMACIÓN ACTUAL DEL USUARIO:
{memory}

INSTRUCCIONES:
1. Revisa con atención el historial del chat que aparece más abajo.
2. Identifica información nueva sobre el usuario, como:
   - Datos personales (nombre, lugar)
   - Preferencias (gustos, aversiones)
   - Intereses y aficiones
   - Experiencias pasadas
   - Objetivos o planes de futuro
3. Fusiona la información nueva con la memoria existente.
4. Da formato a la memoria como una lista con viñetas clara.
5. Si la información nueva contradice la memoria existente, conserva la versión más reciente.

Recuerda: incluye solo información factual que el usuario haya dicho directamente. No hagas suposiciones ni inferencias.

A partir del historial del chat de abajo, actualiza la información del usuario:"""


def construir_chatbot_store(llm, checkpointer=None, store=None):
    """Construye el chatbot de la Lección 2: responde con memoria y la reescribe en cada turno.

    Flujo: ``START → call_model → write_memory → END``. La memoria es **una sola cadena** guardada en
    ``("memory", user_id)`` con la clave ``user_memory``.

    Args:
        llm: modelo de chat.
        checkpointer: memoria a corto plazo (dentro del hilo); ``None`` si lo aporta Studio.
        store: memoria a largo plazo (entre hilos); ``None`` si lo aporta Studio.

    Returns:
        El grafo compilado.
    """

    def call_model(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Carga la memoria del Store y la usa para personalizar la respuesta."""
        user_id = obtener_id_usuario(config)

        # Recupera la memoria del Store
        namespace = ("memory", user_id)
        key = "user_memory"
        existing_memory = store.get(namespace, key)

        # Extrae el contenido de la memoria si existe
        if existing_memory:
            # El valor es un diccionario con la clave «memory»
            existing_memory_content = existing_memory.value.get("memory")
        else:
            existing_memory_content = "No hay memoria previa."

        # Da formato a la memoria dentro del mensaje de sistema
        system_msg = MODEL_SYSTEM_MESSAGE.format(memory=existing_memory_content)

        # Responde con la memoria y con el historial del chat
        response = llm.invoke([SystemMessage(content=system_msg)] + state["messages"])
        return {"messages": response}

    def write_memory(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Reflexiona sobre el historial del chat y guarda la memoria en el Store."""
        user_id = obtener_id_usuario(config)

        # Recupera la memoria existente del Store
        namespace = ("memory", user_id)
        existing_memory = store.get(namespace, "user_memory")

        # Extrae la memoria
        if existing_memory:
            existing_memory_content = existing_memory.value.get("memory")
        else:
            existing_memory_content = "No hay memoria previa."

        # Pide al modelo que actualice la memoria
        system_msg = CREATE_MEMORY_INSTRUCTION.format(memory=existing_memory_content)
        new_memory = llm.invoke([SystemMessage(content=system_msg)] + state["messages"])

        # Sobrescribe la memoria existente en el Store (el valor es un diccionario)
        key = "user_memory"
        store.put(namespace, key, {"memory": new_memory.content})

    builder = StateGraph(MessagesState)
    builder.add_node("call_model", call_model)
    builder.add_node("write_memory", write_memory)
    builder.add_edge(START, "call_model")
    builder.add_edge("call_model", "write_memory")
    builder.add_edge("write_memory", END)
    return builder.compile(checkpointer=checkpointer, store=store)


def demo_chatbot() -> None:
    """Lección 2: la memoria escrita en un hilo se usa en otro hilo del mismo usuario."""
    print("\n===== Lección 2 · Chatbot con memoria (cadena de texto) =====")
    across_thread_memory = InMemoryStore()  # memoria a largo plazo (entre hilos)
    within_thread_memory = MemorySaver()    # memoria a corto plazo (dentro del hilo)
    graph = construir_chatbot_store(obtener_modelo(), within_thread_memory, across_thread_memory)
    print(graph.get_graph(xray=1).draw_mermaid())

    # Hilo 1 (memoria a corto plazo) y user_id (memoria a largo plazo)
    config = {"configurable": {"thread_id": "1", "user_id": "1"}}
    ejecutar(graph, "Hola, me llamo Lance", config)
    ejecutar(graph, "Me gusta pasear en bici por San Francisco", config)

    # Lo que hay en el hilo (corto plazo) y lo que hay en el Store (largo plazo)
    thread = {"configurable": {"thread_id": "1"}}
    print("\nMensajes del hilo 1:", len(graph.get_state(thread).values["messages"]))
    existing_memory = across_thread_memory.get(("memory", "1"), "user_memory")
    print("Memoria del usuario:", existing_memory.dict())

    # Hilo NUEVO, mismo usuario: no hay historial, pero sí memoria
    config = {"configurable": {"thread_id": "2", "user_id": "1"}}
    ejecutar(graph, "¡Hola! ¿Dónde me recomiendas ir en bici?", config)
    ejecutar(graph, "Genial, ¿hay panaderías cerca? Me gusta tomar un cruasán después de la bici.", config)


# =============================================================================
# LECCIÓN 3 · PERFIL CON ESQUEMA (salida estructurada y Trustcall)
# =============================================================================
class UserProfileDict(TypedDict):
    """Perfil de usuario con campos tipados (versión TypedDict, para ``with_structured_output``)."""

    user_name: str  # nombre preferido del usuario
    interests: List[str]  # lista de intereses del usuario


class UserProfile(BaseModel):
    """Perfil de un usuario (versión Pydantic; el nombre de la clase es el nombre de la herramienta de Trustcall)."""

    user_name: str = Field(description="El nombre preferido del usuario")
    user_location: str = Field(description="El lugar donde está el usuario")
    interests: list = Field(description="Lista de intereses del usuario")


# Esquema anidado y complejo del curso (con ``with_structured_output`` puede fallar la validación)
class OutputFormat(BaseModel):
    """Una preferencia y la frase en la que se reveló."""

    preference: str
    sentence_preference_revealed: str


class TelegramPreferences(BaseModel):
    """Preferencias sobre telegramas."""

    preferred_encoding: Optional[List[OutputFormat]] = None
    favorite_telegram_operators: Optional[List[OutputFormat]] = None
    preferred_telegram_paper: Optional[List[OutputFormat]] = None


class MorseCode(BaseModel):
    """Preferencias sobre el código Morse."""

    preferred_key_type: Optional[List[OutputFormat]] = None
    favorite_morse_abbreviations: Optional[List[OutputFormat]] = None


class Semaphore(BaseModel):
    """Preferencias sobre el semáforo de banderas."""

    preferred_flag_color: Optional[List[OutputFormat]] = None
    semaphore_skill_level: Optional[List[OutputFormat]] = None


class TrustFallPreferences(BaseModel):
    """Preferencias sobre el ejercicio de confianza (dejarse caer)."""

    preferred_fall_height: Optional[List[OutputFormat]] = None
    trust_level: Optional[List[OutputFormat]] = None
    preferred_catching_technique: Optional[List[OutputFormat]] = None


class CommunicationPreferences(BaseModel):
    """Preferencias de comunicación."""

    telegram: TelegramPreferences
    morse_code: MorseCode
    semaphore: Semaphore


class UserPreferences(BaseModel):
    """Preferencias del usuario."""

    communication_preferences: CommunicationPreferences
    trust_fall_preferences: TrustFallPreferences


class TelegramAndTrustFallPreferences(BaseModel):
    """Esquema raíz: las preferencias pertinentes del usuario."""

    pertinent_user_preferences: UserPreferences


# Conversación de ejemplo para el esquema complejo (traducida al español)
CONVERSACION_TELEGRAMA = """Operador: ¿En qué puedo ayudarle con su telegrama, señor?
Cliente: Necesito enviar un mensaje sobre nuestro ejercicio de confianza.
Operador: Por supuesto. ¿Código Morse o codificación estándar?
Cliente: Morse, por favor. Me encanta usar una llave recta.
Operador: Excelente. ¿Cuál es su mensaje?
Cliente: Dile que estoy listo para una caída más alta y que prefiero la formación en diamante para sujetarme.
Operador: Hecho. ¿Uso nuestro papel «Temerario» para este mensaje tan atrevido?
Cliente: ¡Perfecto! Envíalo con tu paloma mensajera más rápida.
Operador: Llegará en menos de una hora, señor."""

MODEL_SYSTEM_MESSAGE_PERFIL = MODEL_SYSTEM_MESSAGE  # el mismo prompt del chatbot, con otra memoria

# Crea o actualiza el perfil a partir del historial del chat (versión con with_structured_output)
CREATE_MEMORY_INSTRUCTION_PERFIL = """Crea o actualiza una memoria de perfil del usuario a partir de su historial de chat.
Se guardará como memoria a largo plazo. Si ya existe una memoria, simplemente actualízala.
Esta es la memoria existente (puede estar vacía): {memory}"""

# Instrucción para Trustcall (versión con perfil)
TRUSTCALL_INSTRUCTION_PERFIL = (
    "Crea o actualiza la memoria (documento JSON) para incorporar la información de la siguiente conversación:"
)


def formatear_perfil(perfil: Optional[dict]) -> Optional[str]:
    """Da formato de texto al perfil para insertarlo en el mensaje de sistema.

    El curso repite este bloque dentro de ``call_model`` y de ``write_memory``; aquí se factoriza.
    El perfil de la versión TypedDict no tiene ``user_location``; en ese caso no se muestra.

    Args:
        perfil: diccionario guardado en el Store (``user_name``, ``interests`` y, a veces, ``user_location``).

    Returns:
        El texto con el nombre, la ubicación (si hay) y los intereses; o ``None`` si no hay perfil.
    """
    if not perfil:
        return None
    lineas = [f"Nombre: {perfil.get('user_name', 'Desconocido')}"]
    if "user_location" in perfil:
        lineas.append(f"Ubicación: {perfil.get('user_location', 'Desconocida')}")
    lineas.append(f"Intereses: {', '.join(perfil.get('interests', []))}")
    return "\n".join(lineas)


def construir_chatbot_perfil(llm, checkpointer=None, store=None, con_trustcall: bool = True):
    """Construye el chatbot de la Lección 3: la memoria es un **perfil** estructurado.

    Con ``con_trustcall=False`` el perfil se regenera entero en cada turno con
    ``with_structured_output(UserProfileDict)``. Con ``con_trustcall=True`` (el del curso al final de la
    lección) Trustcall solo aplica un parche JSON y reintenta si falla la validación.

    Args:
        llm: modelo de chat.
        checkpointer: memoria a corto plazo; ``None`` si lo aporta Studio.
        store: memoria a largo plazo; ``None`` si lo aporta Studio.
        con_trustcall: ``True`` para usar Trustcall; ``False`` para ``with_structured_output``.

    Returns:
        El grafo compilado.
    """
    model_with_structure = llm.with_structured_output(UserProfileDict)
    trustcall_extractor = create_extractor(
        llm,
        tools=[UserProfile],
        tool_choice="UserProfile",  # obliga a usar la herramienta UserProfile
    )

    def call_model(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Carga el perfil del Store y lo usa para personalizar la respuesta."""
        user_id = obtener_id_usuario(config)
        existing_memory = store.get(("memory", user_id), "user_memory")
        formatted_memory = formatear_perfil(existing_memory.value if existing_memory else None)
        system_msg = MODEL_SYSTEM_MESSAGE_PERFIL.format(memory=formatted_memory)
        response = llm.invoke([SystemMessage(content=system_msg)] + state["messages"])
        return {"messages": response}

    def write_memory(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Reflexiona sobre el historial del chat y guarda el perfil en el Store."""
        user_id = obtener_id_usuario(config)
        namespace = ("memory", user_id)
        existing_memory = store.get(namespace, "user_memory")

        if con_trustcall:
            # El perfil existente se pasa como {nombre de la herramienta: documento JSON}
            existing_profile = {"UserProfile": existing_memory.value} if existing_memory else None
            result = trustcall_extractor.invoke(
                {
                    "messages": [SystemMessage(content=TRUSTCALL_INSTRUCTION_PERFIL)] + state["messages"],
                    "existing": existing_profile,
                }
            )
            # El perfil actualizado, como diccionario (``model_dump`` de Pydantic v2)
            updated_profile = result["responses"][0].model_dump()
        else:
            formatted_memory = formatear_perfil(existing_memory.value if existing_memory else None)
            system_msg = CREATE_MEMORY_INSTRUCTION_PERFIL.format(memory=formatted_memory)
            updated_profile = model_with_structure.invoke([SystemMessage(content=system_msg)] + state["messages"])

        # Sobrescribe el perfil existente (misma clave)
        store.put(namespace, "user_memory", updated_profile)

    builder = StateGraph(MessagesState)
    builder.add_node("call_model", call_model)
    builder.add_node("write_memory", write_memory)
    builder.add_edge(START, "call_model")
    builder.add_edge("call_model", "write_memory")
    builder.add_edge("write_memory", END)
    return builder.compile(checkpointer=checkpointer, store=store)


def demo_perfil() -> None:
    """Lección 3: perfil estructurado con ``with_structured_output`` y con Trustcall."""
    print("\n===== Lección 3 · Chatbot con perfil estructurado =====")
    llm = obtener_modelo()

    # Con salida estructurada: se regenera el perfil entero cada vez
    print("--- Versión with_structured_output (UserProfileDict) ---")
    store_a = InMemoryStore()
    grafo_a = construir_chatbot_perfil(llm, MemorySaver(), store_a, con_trustcall=False)
    config = {"configurable": {"thread_id": "1", "user_id": "1"}}
    ejecutar(grafo_a, "Hola, me llamo Lance y me gusta pasear en bici por San Francisco y comer en panaderías.", config)
    print("Perfil guardado:", store_a.get(("memory", "1"), "user_memory").value)

    # Con Trustcall: solo se parchea lo que cambia
    print("\n--- Versión Trustcall (UserProfile) ---")
    store_b = InMemoryStore()
    grafo_b = construir_chatbot_perfil(llm, MemorySaver(), store_b, con_trustcall=True)
    ejecutar(grafo_b, "Hola, me llamo Lance", config)
    ejecutar(grafo_b, "Me gusta pasear en bici por San Francisco", config)
    print("Perfil guardado:", store_b.get(("memory", "1"), "user_memory").value)
    ejecutar(grafo_b, "También me gusta ir a panaderías", config)
    print("Perfil actualizado:", store_b.get(("memory", "1"), "user_memory").value)

    # Hilo nuevo, mismo usuario: el perfil viaja entre hilos
    config = {"configurable": {"thread_id": "2", "user_id": "1"}}
    ejecutar(grafo_b, "¿Qué panaderías me recomiendas?", config)


def demo_complejo() -> None:
    """Lección 3: un esquema anidado complejo con ``with_structured_output`` frente a Trustcall.

    El curso muestra que ``with_structured_output`` puede lanzar ``ValidationError`` con esquemas
    complicados y que Trustcall lo corrige validando y parcheando. El resultado depende del modelo.
    """
    print("\n===== Lección 3 · Esquema complejo: with_structured_output frente a Trustcall =====")
    llm = obtener_modelo()
    peticion = (
        "Extrae las preferencias de la siguiente conversación:\n"
        f"<convo>\n{CONVERSACION_TELEGRAMA}\n</convo>"
    )

    print("--- with_structured_output ---")
    try:
        resultado = llm.with_structured_output(TelegramAndTrustFallPreferences).invoke(peticion)
        print("Esta vez NO falló la validación:", resultado)
    except ValidationError as error:
        print("ValidationError (esperado a veces con esquemas complejos):")
        print(error)

    print("\n--- Trustcall ---")
    bound = create_extractor(
        llm,
        tools=[TelegramAndTrustFallPreferences],
        tool_choice="TelegramAndTrustFallPreferences",
    )
    result = bound.invoke(peticion)
    print(result["responses"][0])


# =============================================================================
# LECCIONES 3-5 · TRUSTCALL: EXTRAER, ACTUALIZAR, INSERTAR Y ESPIAR
# =============================================================================
class Memory(BaseModel):
    """Una memoria sobre el usuario (esquema de la colección)."""

    content: str = Field(
        description="El contenido principal de la memoria. Por ejemplo: el usuario se interesó por aprender francés."
    )


class MemoryCollection(BaseModel):
    """Una colección de memorias (para ``with_structured_output``)."""

    memories: list[Memory] = Field(description="Una lista de memorias sobre el usuario.")


class Spy:
    """Escucha las ejecuciones de Trustcall y guarda las llamadas a herramientas que hizo el modelo.

    Se usa con ``extractor.with_listeners(on_end=spy)``. Así se ven los parches JSON (``PatchDoc``) que
    Trustcall aplicó, algo que ``result["responses"]`` no muestra.

    Attributes:
        called_tools: lista (una entrada por llamada al modelo) con las llamadas a herramientas hechas.
    """

    def __init__(self):
        """Crea el espía con la lista de llamadas vacía."""
        self.called_tools = []

    def __call__(self, run) -> None:
        """Recorre el árbol de ejecuciones y recoge las llamadas a herramientas de los modelos de chat.

        Args:
            run: ejecución raíz que entrega LangChain al terminar (``on_end``).
        """
        q = [run]
        while q:
            r = q.pop()
            if r.child_runs:
                q.extend(r.child_runs)
            if r.run_type == "chat_model":
                self.called_tools.append(r.outputs["generations"][0][0]["message"]["kwargs"]["tool_calls"])


def extract_tool_info(tool_calls: list, schema_name: str = "Memory") -> str:
    """Resume lo que hizo Trustcall: documentos actualizados (parches) y documentos nuevos.

    Args:
        tool_calls: ``spy.called_tools`` (lista de listas de llamadas a herramientas).
        schema_name: nombre de la herramienta del esquema (por ejemplo ``"Memory"``, ``"ToDo"``).

    Returns:
        Un texto con el plan y el contenido de cada actualización y de cada documento nuevo.
    """
    changes = []

    for call_group in tool_calls:
        for call in call_group:
            if call["name"] == "PatchDoc":
                patches = call["args"].get("patches") or [{}]  # (defensivo: puede no haber parches)
                changes.append(
                    {
                        "type": "update",
                        "doc_id": call["args"]["json_doc_id"],
                        "planned_edits": call["args"]["planned_edits"],
                        "value": patches[0].get("value"),
                    }
                )
            elif call["name"] == schema_name:
                changes.append({"type": "new", "value": call["args"]})

    # Da formato al resultado como una sola cadena
    result_parts = []
    for change in changes:
        if change["type"] == "update":
            result_parts.append(
                f"Documento {change['doc_id']} actualizado:\n"
                f"Plan: {change['planned_edits']}\n"
                f"Contenido añadido: {change['value']}"
            )
        else:
            result_parts.append(f"Nuevo {schema_name} creado:\nContenido: {change['value']}")

    return "\n\n".join(result_parts)


def demo_trustcall() -> None:
    """Lecciones 3-5: el extractor de Trustcall (perfil y colección), ``json_doc_id`` y el ``Spy``."""
    print("\n===== Lecciones 3-5 · Trustcall =====")
    llm = obtener_modelo()

    # --- Perfil: extraer y luego actualizar con ``existing`` --------------------------------
    conversation = [
        HumanMessage(content="Hola, soy Lance."),
        AIMessage(content="Encantado de conocerte, Lance."),
        HumanMessage(content="Me encanta pasear en bici por San Francisco."),
    ]
    extractor_perfil = create_extractor(llm, tools=[UserProfile], tool_choice="UserProfile")
    result = extractor_perfil.invoke(
        {"messages": [SystemMessage(content="Extrae el perfil del usuario de la siguiente conversación")] + conversation}
    )
    for m in result["messages"]:
        m.pretty_print()
    schema = result["responses"]
    print("responses:", schema)
    print("model_dump:", schema[0].model_dump())
    print("response_metadata:", result["response_metadata"])

    updated_conversation = conversation + [
        AIMessage(content="¡San Francisco es una gran ciudad! ¿Adónde vas después de la bici?"),
        HumanMessage(content="Me encanta ir a una panadería después de la bici."),
    ]
    result = extractor_perfil.invoke(
        {
            "messages": [
                SystemMessage(content="Actualiza la memoria (documento JSON) para incorporar la información nueva de la siguiente conversación")
            ]
            + updated_conversation
        },
        {"existing": {"UserProfile": schema[0].model_dump()}},
    )
    print("\nPerfil actualizado:", result["responses"][0].model_dump())
    print("response_metadata:", result["response_metadata"])

    # --- Colección: actualizar e insertar con ``enable_inserts`` ------------------------------
    spy = Spy()
    extractor = create_extractor(llm, tools=[Memory], tool_choice="Memory", enable_inserts=True)
    extractor_espiado = extractor.with_listeners(on_end=spy)

    instruccion = "Extrae las memorias de la siguiente conversación:"
    conversation = [
        HumanMessage(content="Hola, soy Lance."),
        AIMessage(content="Encantado de conocerte, Lance."),
        HumanMessage(content="Esta mañana di un buen paseo en bici por San Francisco."),
    ]
    result = extractor.invoke({"messages": [SystemMessage(content=instruccion)] + conversation})
    print("\nMemorias extraídas:")
    for m in result["responses"]:
        print(" ", m)

    updated_conversation = [
        AIMessage(content="Qué bien, ¿qué hiciste después?"),
        HumanMessage(content="Fui a Tartine y me comí un cruasán."),
        AIMessage(content="¿En qué más estás pensando?"),
        HumanMessage(content="¡Estaba pensando en Japón y en volver este invierno!"),
    ]
    system_msg = "Actualiza las memorias existentes y crea otras nuevas a partir de la siguiente conversación:"
    # Memorias existentes: (id, nombre de la herramienta, valor)
    tool_name = "Memory"
    existing_memories = (
        [(str(i), tool_name, memory.model_dump()) for i, memory in enumerate(result["responses"])]
        if result["responses"]
        else None
    )
    print("existing:", existing_memories)
    result = extractor_espiado.invoke(
        {"messages": [SystemMessage(content=system_msg)] + updated_conversation, "existing": existing_memories}
    )
    print("\nresponses tras actualizar:")
    for m in result["responses"]:
        print(" ", m)
    print("response_metadata (json_doc_id = memoria que se editó):")
    for m in result["response_metadata"]:
        print(" ", m)

    # Lo que hizo Trustcall por debajo: parches y documentos nuevos
    print("\nLlamadas a herramientas que vio el espía:")
    print(extract_tool_info(spy.called_tools, "Memory"))


# =============================================================================
# LECCIÓN 4 · COLECCIÓN DE MEMORIAS
# =============================================================================
MODEL_SYSTEM_MESSAGE_COLECCION = f"""Eres un chatbot útil. Estás diseñado para ser un compañero del usuario.

Tienes una memoria a largo plazo que registra la información que vas aprendiendo sobre el usuario con el tiempo.
{IDIOMA}

Memoria actual (puede incluir memorias actualizadas durante esta conversación):

{{memory}}"""

TRUSTCALL_INSTRUCTION_COLECCION = """Reflexiona sobre la siguiente interacción.

Usa las herramientas proporcionadas para conservar las memorias necesarias sobre el usuario.

Usa llamadas a herramientas en paralelo para gestionar a la vez las actualizaciones y las inserciones:"""


def construir_chatbot_coleccion(llm, checkpointer=None, store=None):
    """Construye el chatbot de la Lección 4: la memoria es una **colección** de ``Memory``.

    Cada memoria es un elemento del Store con clave UUID. Trustcall (``enable_inserts=True``) decide
    cuáles actualizar y cuáles crear; ``json_doc_id`` en los metadatos indica la clave que se sobrescribe.

    Args:
        llm: modelo de chat.
        checkpointer: memoria a corto plazo; ``None`` si lo aporta Studio.
        store: memoria a largo plazo; ``None`` si lo aporta Studio.

    Returns:
        El grafo compilado.
    """
    trustcall_extractor = create_extractor(
        llm,
        tools=[Memory],
        tool_choice="Memory",
        enable_inserts=True,  # permite al extractor insertar memorias nuevas
    )

    def call_model(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Carga las memorias del Store y las usa para personalizar la respuesta."""
        user_id = obtener_id_usuario(config)

        # Recupera TODAS las memorias del usuario (search devuelve una lista)
        namespace = ("memories", user_id)
        memories = store.search(namespace)

        # Da formato a las memorias para el mensaje de sistema
        info = "\n".join(f"- {mem.value['content']}" for mem in memories)
        system_msg = MODEL_SYSTEM_MESSAGE_COLECCION.format(memory=info)

        response = llm.invoke([SystemMessage(content=system_msg)] + state["messages"])
        return {"messages": response}

    def write_memory(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Reflexiona sobre el historial del chat y actualiza la colección de memorias."""
        user_id = obtener_id_usuario(config)
        namespace = ("memories", user_id)

        # Recupera las memorias existentes para dar contexto a Trustcall
        existing_items = store.search(namespace)

        # Formato que espera Trustcall: (clave, nombre de la herramienta, valor)
        tool_name = "Memory"
        existing_memories = (
            [(existing_item.key, tool_name, existing_item.value) for existing_item in existing_items]
            if existing_items
            else None
        )

        # Junta la instrucción y el historial del chat
        updated_messages = list(
            merge_message_runs(messages=[SystemMessage(content=TRUSTCALL_INSTRUCTION_COLECCION)] + state["messages"])
        )

        result = trustcall_extractor.invoke({"messages": updated_messages, "existing": existing_memories})

        # Guarda en el Store lo que devuelve Trustcall: si hay ``json_doc_id`` se sobrescribe esa memoria;
        # si no, es una memoria nueva y su clave es un UUID
        for r, rmeta in zip(result["responses"], result["response_metadata"]):
            store.put(
                namespace,
                rmeta.get("json_doc_id", str(uuid.uuid4())),
                r.model_dump(mode="json"),
            )

    builder = StateGraph(MessagesState)
    builder.add_node("call_model", call_model)
    builder.add_node("write_memory", write_memory)
    builder.add_edge(START, "call_model")
    builder.add_edge("call_model", "write_memory")
    builder.add_edge("write_memory", END)
    return builder.compile(checkpointer=checkpointer, store=store)


def demo_coleccion() -> None:
    """Lección 4: la colección crece y se actualiza con Trustcall; se usa en otro hilo."""
    print("\n===== Lección 4 · Chatbot con colección de memorias =====")

    # Primero, a mano: salida estructurada de una colección y una clave UUID por memoria
    model_with_structure = obtener_modelo().with_structured_output(MemoryCollection)
    memory_collection = model_with_structure.invoke([HumanMessage("Me llamo Lance. Me gusta la bici.")])
    store_manual = InMemoryStore()
    for memoria in memory_collection.memories:
        store_manual.put(("1", "memories"), str(uuid.uuid4()), memoria.model_dump())
    mostrar_memorias(store_manual, ("1", "memories"), "Colección guardada a mano:")

    # Ahora, con el chatbot: Trustcall decide qué actualizar y qué insertar
    across_thread_memory = InMemoryStore()
    graph = construir_chatbot_coleccion(obtener_modelo(), MemorySaver(), across_thread_memory)
    print(graph.get_graph(xray=1).draw_mermaid())

    config = {"configurable": {"thread_id": "1", "user_id": "1"}}
    ejecutar(graph, "Hola, me llamo Lance", config)
    ejecutar(graph, "Me gusta pasear en bici por San Francisco", config)
    mostrar_memorias(across_thread_memory, ("memories", "1"), "\nMemorias tras dos mensajes:")

    ejecutar(graph, "También me gusta ir a panaderías", config)
    mostrar_memorias(across_thread_memory, ("memories", "1"), "\nMemorias tras el tercero:")

    config = {"configurable": {"thread_id": "2", "user_id": "1"}}
    ejecutar(graph, "¿Qué panaderías me recomiendas?", config)


# =============================================================================
# LECCIÓN 5 · AGENTE task_mAIstro (perfil + tareas + instrucciones)
# =============================================================================
class Profile(BaseModel):
    """Este es el perfil del usuario con el que estás chateando"""

    name: Optional[str] = Field(description="El nombre del usuario", default=None)
    location: Optional[str] = Field(description="El lugar donde está el usuario", default=None)
    job: Optional[str] = Field(description="El trabajo del usuario", default=None)
    connections: list[str] = Field(
        description="Conexiones personales del usuario, como familiares, amigos o compañeros de trabajo",
        default_factory=list,
    )
    interests: list[str] = Field(description="Intereses que tiene el usuario", default_factory=list)


class ToDo(BaseModel):
    """Una tarea de la lista del usuario."""

    task: str = Field(description="La tarea que hay que completar.")
    time_to_complete: Optional[int] = Field(description="Tiempo estimado para completar la tarea (minutos).")
    deadline: Optional[datetime] = Field(
        description="Fecha límite para completar la tarea (si procede)", default=None
    )
    solutions: list[str] = Field(
        description=(
            "Lista de soluciones concretas y accionables (por ejemplo, ideas específicas, proveedores de "
            "servicios u opciones concretas relevantes para completar la tarea)"
        ),
        min_length=1,  # el curso usa ``min_items=1`` (obsoleto en Pydantic v2)
        default_factory=list,
    )
    status: Literal["not started", "in progress", "done", "archived"] = Field(
        description="Estado actual de la tarea", default="not started"
    )


class UpdateMemory(TypedDict):
    """Decisión sobre qué tipo de memoria actualizar"""

    update_type: Literal["user", "todo", "instructions"]


# Instrucción del chatbot para elegir qué actualizar y qué herramientas llamar
MODEL_SYSTEM_MESSAGE_AGENTE = f"""Eres un chatbot útil.

Estás diseñado para ser un compañero del usuario y ayudarle a llevar su lista de tareas (ToDo).
{IDIOMA}

Tienes una memoria a largo plazo que registra tres cosas:
1. El perfil del usuario (información general sobre él)
2. La lista de tareas (ToDo) del usuario
3. Instrucciones generales para actualizar la lista de tareas

Este es el perfil actual del usuario (puede estar vacío si aún no se ha recogido información):
<user_profile>
{{user_profile}}
</user_profile>

Esta es la lista de tareas actual (puede estar vacía si aún no se ha añadido ninguna):
<todo>
{{todo}}
</todo>

Estas son las preferencias actuales indicadas por el usuario para actualizar la lista de tareas (pueden estar vacías si aún no se ha indicado ninguna):
<instructions>
{{instructions}}
</instructions>

Estas son tus instrucciones para razonar sobre los mensajes del usuario:

1. Razona con cuidado sobre los mensajes del usuario tal y como se presentan a continuación.

2. Decide si hay que actualizar alguna parte de tu memoria a largo plazo:
- Si el usuario ha dado información personal, actualiza su perfil llamando a la herramienta UpdateMemory con el tipo `user`
- Si se mencionan tareas, actualiza la lista de tareas llamando a la herramienta UpdateMemory con el tipo `todo`
- Si el usuario ha indicado preferencias sobre cómo actualizar la lista de tareas, actualiza las instrucciones llamando a la herramienta UpdateMemory con el tipo `instructions`

3. Dile al usuario que has actualizado tu memoria, si procede:
- No le digas al usuario que has actualizado su perfil
- Dile al usuario cuándo actualizas la lista de tareas
- No le digas al usuario que has actualizado las instrucciones

4. Ante la duda, actualiza la lista de tareas. No hace falta pedir permiso explícito.

5. Responde con naturalidad al usuario después de llamar a la herramienta para guardar memorias, o si no se llamó a ninguna herramienta."""

# Instrucción para Trustcall (con la hora del sistema, para interpretar «mañana», «fin de mes»…)
TRUSTCALL_INSTRUCTION_AGENTE = """Reflexiona sobre la siguiente interacción.

Usa las herramientas proporcionadas para conservar las memorias necesarias sobre el usuario.

Usa llamadas a herramientas en paralelo para gestionar a la vez las actualizaciones y las inserciones.

Hora del sistema: {time}"""

# Instrucciones para actualizar la memoria procedimental
CREATE_INSTRUCTIONS = """Reflexiona sobre la siguiente interacción.

A partir de esta interacción, actualiza tus instrucciones sobre cómo actualizar los elementos de la lista de tareas.

Usa cualquier comentario del usuario para actualizar cómo le gusta que se añadan los elementos, etc.

Tus instrucciones actuales son:

<current_instructions>
{current_instructions}
</current_instructions>"""


def construir_agente(llm, checkpointer=None, store=None):
    """Construye task_mAIstro, el agente con memoria a largo plazo de la Lección 5.

    El nodo ``task_mAIstro`` decide (con la herramienta ``UpdateMemory``) si hay que actualizar el perfil,
    la lista de tareas o las instrucciones; ``route_message`` enruta al nodo correspondiente, que escribe
    en el Store y **responde con un ToolMessage** a la llamada a herramienta del agente.

    Memorias (espacio de nombres → contenido):
        * ``("profile", user_id)`` — un perfil (un solo documento, parcheado por Trustcall).
        * ``("todo", user_id)`` — colección de tareas (``enable_inserts``).
        * ``("instructions", user_id)`` — memoria procedimental (clave ``user_instructions``).

    Args:
        llm: modelo de chat con soporte de llamada a herramientas.
        checkpointer: memoria a corto plazo; ``None`` si lo aporta Studio.
        store: memoria a largo plazo; ``None`` si lo aporta Studio.

    Returns:
        El grafo compilado.
    """
    # Extractor de Trustcall para actualizar el perfil del usuario (un solo documento)
    profile_extractor = create_extractor(llm, tools=[Profile], tool_choice="Profile")

    def task_mAIstro(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Carga las memorias del Store y las usa para personalizar la respuesta (o decide actualizarlas)."""
        user_id = obtener_id_usuario(config)

        # Perfil
        memories = store.search(("profile", user_id))
        user_profile = memories[0].value if memories else None

        # Tareas
        memories = store.search(("todo", user_id))
        todo = "\n".join(f"{mem.value}" for mem in memories)

        # Instrucciones personalizadas
        memories = store.search(("instructions", user_id))
        instructions = memories[0].value if memories else ""

        system_msg = MODEL_SYSTEM_MESSAGE_AGENTE.format(user_profile=user_profile, todo=todo, instructions=instructions)

        # Responde con la memoria y el historial; la herramienta UpdateMemory fuerza una decisión estructurada
        response = llm.bind_tools([UpdateMemory], parallel_tool_calls=False).invoke(
            [SystemMessage(content=system_msg)] + state["messages"]
        )
        return {"messages": [response]}

    def update_profile(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Reflexiona sobre el historial del chat y actualiza el perfil."""
        user_id = obtener_id_usuario(config)
        namespace = ("profile", user_id)

        existing_items = store.search(namespace)
        tool_name = "Profile"
        existing_memories = (
            [(existing_item.key, tool_name, existing_item.value) for existing_item in existing_items]
            if existing_items
            else None
        )

        # [:-1] quita el último mensaje (la llamada a herramienta del agente, que aún no tiene su ToolMessage)
        trustcall_instruction_formatted = TRUSTCALL_INSTRUCTION_AGENTE.format(time=datetime.now().isoformat())
        updated_messages = list(
            merge_message_runs(messages=[SystemMessage(content=trustcall_instruction_formatted)] + state["messages"][:-1])
        )

        result = profile_extractor.invoke({"messages": updated_messages, "existing": existing_memories})

        for r, rmeta in zip(result["responses"], result["response_metadata"]):
            store.put(namespace, rmeta.get("json_doc_id", str(uuid.uuid4())), r.model_dump(mode="json"))

        # Responde a la llamada a herramienta del agente: cada tool_call necesita su ToolMessage
        tool_calls = state["messages"][-1].tool_calls
        return {"messages": [{"role": "tool", "content": "perfil actualizado", "tool_call_id": tool_calls[0]["id"]}]}

    def update_todos(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Reflexiona sobre el historial del chat y actualiza la lista de tareas."""
        user_id = obtener_id_usuario(config)
        namespace = ("todo", user_id)

        existing_items = store.search(namespace)
        tool_name = "ToDo"
        existing_memories = (
            [(existing_item.key, tool_name, existing_item.value) for existing_item in existing_items]
            if existing_items
            else None
        )

        trustcall_instruction_formatted = TRUSTCALL_INSTRUCTION_AGENTE.format(time=datetime.now().isoformat())
        updated_messages = list(
            merge_message_runs(messages=[SystemMessage(content=trustcall_instruction_formatted)] + state["messages"][:-1])
        )

        # El espía permite ver qué parches y qué documentos nuevos ha producido Trustcall
        spy = Spy()
        todo_extractor = create_extractor(
            llm, tools=[ToDo], tool_choice=tool_name, enable_inserts=True
        ).with_listeners(on_end=spy)

        result = todo_extractor.invoke({"messages": updated_messages, "existing": existing_memories})

        for r, rmeta in zip(result["responses"], result["response_metadata"]):
            store.put(namespace, rmeta.get("json_doc_id", str(uuid.uuid4())), r.model_dump(mode="json"))

        # Responde a la llamada a herramienta del agente, con el detalle de lo que hizo Trustcall
        tool_calls = state["messages"][-1].tool_calls
        todo_update_msg = extract_tool_info(spy.called_tools, tool_name)
        return {"messages": [{"role": "tool", "content": todo_update_msg, "tool_call_id": tool_calls[0]["id"]}]}

    def update_instructions(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Reflexiona sobre el historial del chat y actualiza las instrucciones (memoria procedimental)."""
        user_id = obtener_id_usuario(config)
        namespace = ("instructions", user_id)

        existing_memory = store.get(namespace, "user_instructions")

        system_msg = CREATE_INSTRUCTIONS.format(
            current_instructions=existing_memory.value if existing_memory else None
        )
        new_memory = llm.invoke(
            [SystemMessage(content=system_msg)]
            + state["messages"][:-1]
            + [HumanMessage(content="Por favor, actualiza las instrucciones según la conversación")]
        )

        # Sobrescribe las instrucciones (misma clave)
        store.put(namespace, "user_instructions", {"memory": new_memory.content})
        tool_calls = state["messages"][-1].tool_calls
        return {
            "messages": [{"role": "tool", "content": "instrucciones actualizadas", "tool_call_id": tool_calls[0]["id"]}]
        }

    def route_message(
        state: MessagesState, config: RunnableConfig, store: BaseStore
    ) -> Literal["__end__", "update_todos", "update_instructions", "update_profile"]:
        """Arista condicional: decide si hay que actualizar la memoria y cuál."""
        message = state["messages"][-1]
        if len(message.tool_calls) == 0:
            return END
        tool_call = message.tool_calls[0]
        if tool_call["args"]["update_type"] == "user":
            return "update_profile"
        elif tool_call["args"]["update_type"] == "todo":
            return "update_todos"
        elif tool_call["args"]["update_type"] == "instructions":
            return "update_instructions"
        else:
            raise ValueError

    builder = StateGraph(MessagesState)
    builder.add_node("task_mAIstro", task_mAIstro)
    builder.add_node("update_todos", update_todos)
    builder.add_node("update_profile", update_profile)
    builder.add_node("update_instructions", update_instructions)
    builder.add_edge(START, "task_mAIstro")
    builder.add_conditional_edges("task_mAIstro", route_message)
    builder.add_edge("update_todos", "task_mAIstro")
    builder.add_edge("update_profile", "task_mAIstro")
    builder.add_edge("update_instructions", "task_mAIstro")
    return builder.compile(checkpointer=checkpointer, store=store)


def demo_agente() -> None:
    """Lección 5: task_mAIstro con las entradas del curso (perfil, tareas, instrucciones, otro hilo)."""
    print("\n===== Lección 5 · Agente con memoria a largo plazo (task_mAIstro) =====")
    across_thread_memory = InMemoryStore()
    graph = construir_agente(obtener_modelo(), MemorySaver(), across_thread_memory)
    print(graph.get_graph(xray=1).draw_mermaid())

    user_id = "Lance"
    config = {"configurable": {"thread_id": "1", "user_id": user_id}}

    # 1) Perfil
    ejecutar(graph, "Me llamo Lance. Vivo en SF con mi mujer. Tengo una hija de 1 año.", config)
    # 2) Tarea
    ejecutar(graph, "Mi mujer me ha pedido que reserve clases de natación para la bebé.", config)
    # 3) Instrucciones (memoria procedimental)
    ejecutar(graph, "Al crear o actualizar tareas, incluye negocios o proveedores locales concretos.", config)
    mostrar_memorias(across_thread_memory, ("instructions", user_id), "\nInstrucciones guardadas:")
    # 4) Otra tarea, que ya usa las instrucciones
    ejecutar(graph, "Tengo que arreglar la cerradura eléctrica Yale atascada de la puerta.", config)
    mostrar_memorias(across_thread_memory, ("todo", user_id), "\nTareas guardadas:")
    # 5) Actualizar una tarea existente
    ejecutar(graph, "Lo de las clases de natación tengo que tenerlo hecho a finales de noviembre.", config)
    ejecutar(graph, "Tengo que devolver la llamada al concesionario City Toyota para programar la revisión del coche.", config)
    mostrar_memorias(across_thread_memory, ("todo", user_id), "\nTareas guardadas:")

    # 6) Hilo NUEVO, mismo usuario: responde con la memoria, sin llamar a herramientas
    config = {"configurable": {"thread_id": "2", "user_id": user_id}}
    ejecutar(graph, "Tengo 30 minutos, ¿qué tareas puedo hacer?", config)
    ejecutar(graph, "Sí, dame algunas opciones a las que llamar para las clases de natación.", config)


def demo_chat() -> None:
    """Conversa con task_mAIstro desde la terminal (ampliación nuestra, no está en el curso).

    Escribe un mensaje y pulsa Intro; una línea vacía (o «salir») termina. Las memorias viven en un
    ``InMemoryStore``: desaparecen al cerrar el programa. Si no hay terminal interactiva, no hace nada.
    """
    print("\n===== Chat con task_mAIstro =====")
    if sys.stdin is None or not sys.stdin.isatty():
        print("Se omite: hace falta una terminal interactiva (ejecútalo desde una consola).")
        return
    store = InMemoryStore()
    graph = construir_agente(obtener_modelo(), MemorySaver(), store)
    config = {"configurable": {"thread_id": "chat", "user_id": ID_USUARIO_POR_DEFECTO}}
    print("Escribe tus mensajes (línea vacía o «salir» para terminar).")
    while True:
        texto = input("\nTú: ").strip()
        if not texto or texto.lower() == "salir":
            break
        ejecutar(graph, texto, config)
    mostrar_memorias(store, ("todo", ID_USUARIO_POR_DEFECTO), "\nTareas guardadas:")


# =============================================================================
# GRAFOS PARA LANGGRAPH STUDIO (``langgraph dev``) — sin checkpointer ni store propios
# =============================================================================
# Studio y ``langgraph dev`` aportan su propio checkpointer y su propio Store (la pestaña «Memory» de
# Studio muestra su contenido). Solo se crean si hay clave del modelo, para poder importar este archivo
# sin ella.
if hay_clave():
    graph_memory_store = construir_chatbot_store(obtener_modelo())
    graph_memoryschema_profile = construir_chatbot_perfil(obtener_modelo())
    graph_memoryschema_collection = construir_chatbot_coleccion(obtener_modelo())
    graph_memory_agent = construir_agente(obtener_modelo())


async def demo_sdk(url: str = URL_LOCAL) -> None:
    """Ampliación nuestra (no está en el curso): usa el servidor de ``langgraph dev`` y lee su Store.

    Lanza ``memory_agent`` con un ``user_id`` y consulta con el SDK lo que se ha guardado, que es lo que
    Studio enseña en su pestaña de memoria.

    Args:
        url: dirección del servidor (por defecto, ``URL_LOCAL``).
    """
    print("\n===== SDK de LangGraph (Store del servidor) =====")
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
    if "memory_agent" not in ids:
        print("Se omite: el servidor no sirve el grafo «memory_agent» (ver la guía).")
        return

    user_id = "sdk-user"
    hilo = await client.threads.create()
    entrada = {"messages": [{"role": "user", "content": "Me llamo Lance. Tengo que reservar clases de natación."}]}
    async for evento in client.runs.stream(
        hilo["thread_id"],
        assistant_id="memory_agent",
        input=entrada,
        config={"configurable": {"user_id": user_id}},
        stream_mode="values",
    ):
        if evento.event == "error":  # p. ej. clave inválida en el servidor
            print("Error del servidor:", evento.data)
            return

    for espacio in ("profile", "todo", "instructions"):
        respuesta = await client.store.search_items([espacio, user_id])
        print(f"\n{espacio}:")
        for item in respuesta["items"]:
            print(f"  [{item['key']}] {item['value']}")


# =============================================================================
# PROGRAMA PRINCIPAL
# =============================================================================
DEMOS_SIN_MODELO = {"store": demo_store}
DEMOS_CON_MODELO = {
    "chatbot": demo_chatbot,
    "perfil": demo_perfil,
    "trustcall": demo_trustcall,
    "complejo": demo_complejo,
    "coleccion": demo_coleccion,
    "agente": demo_agente,
}
DEMOS_INTERACTIVAS = {"chat": demo_chat}


def main(argumentos: list) -> None:
    """Ejecuta las demos pedidas por la línea de comandos.

    Sin argumentos, ejecuta solo las que no usan modelo. ``todas`` ejecuta todas menos ``chat`` y ``sdk``.

    Args:
        argumentos: nombres de demos (``store``, ``chatbot``, ``perfil``, ``trustcall``, ``complejo``,
            ``coleccion``, ``agente``, ``chat``, ``todas``) y, opcionalmente, ``sdk [URL]``.
    """
    pedidas = list(argumentos)
    if "sdk" in pedidas:
        indice = pedidas.index("sdk")
        resto = pedidas[indice + 1 :]
        url = resto[0] if resto and resto[0].startswith("http") else URL_LOCAL
        asyncio.run(demo_sdk(url))
        pedidas = pedidas[:indice]
    elif not pedidas:
        pedidas = list(DEMOS_SIN_MODELO)
    if "todas" in pedidas:
        pedidas = list(DEMOS_SIN_MODELO) + list(DEMOS_CON_MODELO)

    todas = {**DEMOS_SIN_MODELO, **DEMOS_CON_MODELO, **DEMOS_INTERACTIVAS}
    for nombre in pedidas:
        if nombre not in todas:
            print(f"Demo desconocida: «{nombre}». Opciones: {', '.join(todas)}, todas, sdk.")
            continue
        if nombre in DEMOS_CON_MODELO or nombre in DEMOS_INTERACTIVAS:
            if not hay_clave():
                print(f"\nSe omite «{nombre}»: falta la clave del modelo ({MODELO.split(':')[0].upper()}_API_KEY en el .env).")
                continue
        todas[nombre]()


if __name__ == "__main__":
    main(sys.argv[1:])
```

### Cómo ejecutarlo

```bash
cd "4- Introduction to LangGraph - Python/05-Modulo-5-Memoria-a-Largo-Plazo"
python 05-Modulo-5-Ejemplo-Final.py                         # solo la demo sin modelo (store)
python 05-Modulo-5-Ejemplo-Final.py chatbot perfil          # con OPENAI_API_KEY
python 05-Modulo-5-Ejemplo-Final.py trustcall coleccion     # el extractor y la colección
python 05-Modulo-5-Ejemplo-Final.py agente                  # task_mAIstro con las entradas del curso
python 05-Modulo-5-Ejemplo-Final.py chat                    # conversar con task_mAIstro (terminal)
python 05-Modulo-5-Ejemplo-Final.py todas                   # todas las demos (menos chat y sdk)
python 05-Modulo-5-Ejemplo-Final.py sdk [URL]               # con «langgraph dev» en marcha
```

🔍 **Qué verás:** sin argumentos solo se ejecuta `store` (sin modelo). `agente` repite las entradas del curso y, tras cada paso importante, imprime lo que quedó en el Store (instrucciones y tareas). `chat` necesita una terminal interactiva (una línea vacía o «salir» termina).

⚠️ Los modelos pueden variar entre ejecuciones. Todo se guarda en un `InMemoryStore`: **al terminar el programa, las memorias desaparecen**. Para DeepSeek cambia `MODELO` (ver la cabecera); no está probado y `parallel_tool_calls=False` es un parámetro de OpenAI.

---

## Fuentes

**Del curso**
- Transcripciones oficiales y notebooks de `langchain-ai/langchain-academy` (`module-5/`), recogidos en `_archivo/transcripciones-originales/05-Modulo-5-Memoria-a-Largo-Plazo.md`.
- Página del curso: <https://academy.langchain.com/courses/take/intro-to-langgraph>.

**Documentación oficial consultada para los apartados 📘**
- Memoria a largo plazo y *store* (inyección en los nodos, búsqueda semántica, almacenes de producción): <https://docs.langchain.com/oss/python/langgraph/add-memory>
- Persistencia (el *checkpointer* en memoria se pierde al reiniciar; enlaza con el *store*): <https://docs.langchain.com/oss/python/langgraph/persistence>
- Trustcall (parches JSON, `existing`, `enable_inserts`): <https://github.com/hinthornw/trustcall>
- Lo siguiente se comprobó **ejecutándolo** (`langgraph 1.2.17`, `trustcall 0.0.39`, `langgraph-api 0.16.6`): `delete` y `list_namespaces` del Store, la forma de `search`/`get`, el valor vacío de `user_id` en `langgraph dev`, la carpeta `.langgraph_api/` y la lectura del Store con `langgraph-sdk` (`client.store.search_items`).

**Siguiente:** [Módulo 6 · Despliegue](../06-Modulo-6-Despliegue/06-Modulo-6-Despliegue-ESTUDIO.md).

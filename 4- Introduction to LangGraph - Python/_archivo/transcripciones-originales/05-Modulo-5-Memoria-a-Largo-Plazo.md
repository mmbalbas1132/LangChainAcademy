# Módulo 5 · Memoria a largo plazo

> **Curso:** Introduction to LangGraph - Python (LangChain Academy)
> **Fuentes:** vídeos, notebooks del repositorio `langchain-ai/langchain-academy` (carpeta `module-5/`), transcripciones oficiales (`Course-Transcripts.txt`) y página del curso (https://academy.langchain.com/courses/take/intro-to-langgraph).
> **Nota de fidelidad:** el código es el de los notebooks del repositorio, **sin modificar**. Los resúmenes salen de los vídeos y notebooks; las transcripciones están traducidas al español. Si algo no estaba disponible (p. ej. vídeos de introducción sin transcripción) se indica expresamente.

## Introducción

Memoria a corto vs. largo plazo, LangGraph Store, esquemas de perfil y colección con Trustcall y el agente task_mAIstro.

## Índice

| Lección | Tema | Notebook |
|---|---|---|
| L1 | Memoria a corto vs. largo plazo | — |
| L2 | LangGraph Store | `module-5/memory_store.ipynb` |
| L3 | Memory Schema + Profile | `module-5/memoryschema_profile.ipynb` |
| L4 | Memory Schema + Collection | `module-5/memoryschema_collection.ipynb` |
| L5 | Construye un agente con memoria a largo plazo | `module-5/memory_agent.ipynb` |

---

## L1 · Memoria a corto vs. largo plazo

**Objetivos**
- Distinguir memoria a corto plazo (dentro del hilo) y a largo plazo (entre hilos).

**Qué dice el vídeo**

Se presenta el concepto de memoria y los tipos: semántica, episódica y procedimental, junto con el agente motivador task_mAIstro.

**Ideas clave**
- Perfil frente a colección.

_Esta lección no tiene notebook propio._

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Te damos la bienvenida al módulo cinco de LangChain Academy. Nos hace mucha ilusión hablar en este módulo de la **memoria a largo plazo**. La memoria es una de las formas más interesantes de personalizar las aplicaciones de IA. Quiero mostrártelo en la práctica con una aplicación que construí para mí llamada **Task Maestro**: una aplicación que uso para gestionar mi propia lista de tareas, algo que he construido personalmente para mí. Pero lo desgranaremos a lo largo del módulo y lo construiremos desde cero.

Funciona así. Puedo interactuar con ella y darle información general sobre mí: «Soy Lance, vivo en San Francisco con mi mujer y tengo un hijo de un año». Vemos que llama a este nodo `update_profile` y actualiza mi perfil general. También puedo darle preferencias o instrucciones generales para crear tareas; por ejemplo, que siempre quiero que me dé negocios o servicios locales que pueda usar para lograr cosas, si es aplicable. Puedo darle tareas, de nuevo en lenguaje natural: la añade y además registra algunos lugares concretos a los que puedo ir. Puedo actualizar tareas simplemente en lenguaje natural, algo que me gusta mucho: me gusta poder decirle las cosas de forma natural y que sepa automáticamente qué actualizar por debajo. Vemos que confirma las actualizaciones de esa tarea concreta. Lo ejecuto todo en mi portátil con la aplicación LangGraph Studio, lo que significa que estas tareas, así como mis instrucciones y mi perfil, se almacenan localmente en mi portátil.

Muestro un ejemplo de uso: a menudo vengo a mi aplicación y digo simplemente «¿qué tengo que hacer esta tarde?». Lo bueno es que tiene todas mis tareas almacenadas en memoria y recuerda quién soy, así que puede mirar esas tareas y decirme qué priorizar. Por ejemplo, en este caso de juguete tengo una sola tarea; la vuelve a mostrar y me dice que esto es lo que tengo que hacer porque fijé un plazo para el final del día. Esto destaca de verdad el poder de la memoria personalizada a largo plazo y de los agentes de IA. Todo lo necesario para construirlo lo veremos en este módulo, y construiremos esta aplicación desde cero, lo que esperamos que sea instructivo y útil, porque puedes modificarla fácilmente para tu propio caso de uso. Si quieres una aplicación de tareas como esta, puedes personalizarla a tus preferencias, o puedes aplicar estos principios de memoria a largo plazo a otras aplicaciones. Quiero destacar que la memoria a largo plazo en agentes de IA es de lo más potente que se puede aprender, y tenemos muchas ganas de profundizar en ella en este módulo.

Primero repasemos algunos fundamentos conceptuales y luego nos sumergiremos en el código. Ahora que has probado la memoria con la aplicación que mostramos, veamos los fundamentos conceptuales necesarios para llegar adonde queremos ir. Primero, ¿qué es la memoria? La definición clásica de las ciencias cognitivas: la memoria es una función cognitiva que permite a las personas almacenar, recuperar y usar información para comprender su presente y su futuro. En el contexto de las aplicaciones de IA, que acabamos de introducir, puedes pensar en la memoria de dos formas distintas. Los hilos (*threads*) de LangGraph almacenan, por ejemplo, el historial de conversación entre un bot de IA y un usuario dentro de una sola sesión de chat; el usuario puede volver a esa sesión más adelante y el hilo contiene todo el historial. Alternativamente, está lo que podemos llamar memoria entre sesiones o entre hilos (*cross-session / cross-thread*): la idea de que cierta información pueda persistir, por ejemplo sobre el usuario, en todas las sesiones con ese usuario o todos los hilos de chat. En el caso que vimos antes serían, por ejemplo, las tareas; podría ser un perfil de usuario, preferencias del usuario u otras cosas. Lo importante es que es información que queremos que esté presente en cada sesión con el usuario. Así, cuando piensas en memoria a corto frente a largo plazo, el alcance es dentro de la sesión o hilo, o entre sesiones e hilos. Casos de uso de ejemplo para el corto plazo: persistir el historial conversacional durante un chat. Para el largo plazo: recordar información sobre un usuario concreto a través de todas las sesiones con ese usuario.

Hay distintos mecanismos para la memoria a corto y a largo plazo en LangGraph. Para el corto plazo usamos *checkpointing*, del que hablamos mucho en módulos anteriores. Para el largo plazo vamos a introducir algo nuevo llamado **LangGraph Store**. En cualquier caso, podemos tomar información de la memoria a corto plazo (por ejemplo, un checkpointer) o del largo plazo (por ejemplo, el Store) y pasarla a un LLM para obtener respuestas personalizadas, como vimos un poco en la aplicación de demostración del principio. De la memoria a corto plazo hablamos bastante en módulos anteriores, y recordarás que gestionarla suele consistir en gestionar historiales de chat: hay distintas técnicas, por ejemplo filtrar o resumir historiales de chat. El resumen produce una representación condensada de un chat; el filtrado trunca, por ejemplo, los mensajes más antiguos.

Para la memoria a largo plazo ayuda pensar en varias dimensiones; este es un marco que me gusta, con dos preguntas: ¿cuál es el **tipo** de memoria que nos importa? y ¿**cuándo** quieres actualizar la memoria? Hablemos primero de los tipos. En la memoria humana a largo plazo hay tres tipos: semántica, episódica y procedimental. Las memorias **semánticas** son hechos: lo que aprendí en la escuela, el modelo de bici que tengo. La memoria **episódica** son recuerdos o experiencias reales: los paseos en bici que di. La memoria **procedimental** son instrucciones, como las habilidades motoras necesarias para montar en bici. Hay un buen trabajo que traslada estas ideas a los agentes, en particular el artículo CoALA, enlazado aquí. En el caso de los agentes, puedes pensar en la memoria semántica como hechos, como hechos sobre un usuario o las tareas en mi lista de tareas. La memoria episódica, en el caso de los agentes, son las acciones pasadas del agente o lo que el agente ha intentado hacer realmente: por ejemplo, las herramientas que intenta usar. La procedimental son instrucciones, como el prompt del agente.

Hablemos de ellas una a una. Primero, los hechos: ¿cómo estructuras los hechos? Hay al menos dos formas de pensarlo. Una es estructurar los hechos como un **perfil** único. Por ejemplo, en la aplicación de la que hablamos se guardó un perfil de usuario que contiene información general sobre mí, como mi familia, mis intereses, dónde vivo; y a medida que converso con el chatbot, puede actualizar ese perfil. Esa es la intuición de la memoria semántica gestionada en un perfil único: puedes imaginar ese perfil como información general sobre un usuario. Alternativamente, la información semántica puede almacenarse en lo que podemos considerar una **colección**. En la aplicación de la que hablamos, por ejemplo, una colección es mi lista de tareas: tiene un montón de tareas distintas, y quiero poder añadir a ella y editar elementos existentes de la lista. El mecanismo es básicamente el mismo: puedes tomar una conversación y una lista antigua, pasar ambas a un LLM y actualizar para crear una lista nueva; pero es una forma ligeramente distinta de pensar la memoria semántica a largo plazo. Hay pros y contras entre ambas y sirven para aplicaciones distintas. Un perfil como documento único es una representación única y fácil de recuperar, por ejemplo de un usuario, pero puede ser difícil de mantener a medida que crece. Una lista, en cambio, o algo como las tareas, a lo que quiero poder simplemente añadir elementos (las tareas son pequeñas y de alcance reducido). El inconveniente: si esa lista creciera mucho, la recuperación puede ser un reto; por ejemplo, imagina que tengo cientos de tareas: ¿cómo las recupero para razonar? Con eso trasladas el reto de la gestión a la recuperación.

Hablemos de la memoria **episódica**: acciones pasadas del agente. Hemos hecho algún trabajo sobre esto y hay mucha literatura sobre los ejemplos *few-shot*: una forma muy buena de proporcionar ejemplos o memoria episódica a los agentes. Por ejemplo, puedes pasar a un agente las trayectorias de razonamiento anteriores que realizó con herramientas concretas, para darle una idea de cómo usar mejor esa herramienta en el futuro. En nuestras entradas del blog hablamos de formas de usar prompts *few-shot* para mejorar el rendimiento de las llamadas a herramientas, y en ellas mostramos muchos casos de un agente intentando llamar a una herramienta, el error que cometió (por ejemplo, la corrección del usuario), la corrección en la llamada a la herramienta y la respuesta final correcta. Da al agente ejemplos específicos de cosas que hizo antes, concretamente llamadas previas a herramientas, para ayudar a guiar su uso futuro de esa herramienta, como ejemplo.

Hablemos de la memoria **procedimental**. Hay mucho trabajo interesante que muestra que los LLM son muy buenos redactores de prompts o ingenieros de prompts. Lo hicimos enseñando a Claude a escribir un prompt de resumen de alta calidad. La intuición es muy simple: partimos de un prompt inicial, que no es muy bueno; pasamos artículos científicos que queremos resumir en tuits; hace una primera pasada, revisamos los tuits y damos al modelo ingeniero de prompts algo de retroalimentación manual: le damos el tuit generado y decimos «esto me gusta» o «esto no me gusta»; usa esa retroalimentación para regenerar un nuevo prompt, y volvemos a intentarlo. Ejecutando eso unas cuantas veces, vimos que podíamos obtener resúmenes de artículos de muy alta calidad, ajustados al estilo que queremos, simplemente dando retroalimentación a un LLM para que reescriba su propio prompt de resumen. Esto puede usarse muy bien en el contexto de la memoria a largo plazo: podemos tomar una conversación y un conjunto antiguo de instrucciones, pasar ambas a un LLM y hacer que escriba nuevas instrucciones que se guardan en la memoria a largo plazo. De hecho, el agente final que construiremos lo usará para actualizar la forma en que quiero gestionar mi lista de tareas. De nuevo, vemos los distintos tipos de memoria: semántica (hechos), episódica (experiencias o recuerdos, acciones pasadas del agente) y procedimental (instrucciones, por ejemplo el prompt).

La segunda pregunta es **cuándo** quieres actualizar las memorias. Hay dos formas de pensarlo. Una es en el **camino caliente** (*hot path*) de la aplicación: estoy interactuando con ella, llega un mensaje del usuario, se actualiza una memoria, el chatbot responde, etc. Así funciona exactamente la aplicación de tareas que mostramos. Alternativamente, podemos abstraer por completo la creación de memoria del usuario: puede ser un proceso separado que se ejecuta un tiempo después. Hay compromisos entre ambos enfoques. En el estilo de actualización de memoria en el camino caliente, que es lo que vemos, por ejemplo, que hace ChatGPT y lo que hace nuestra aplicación de ejemplo, ofrece actualizaciones de memoria en tiempo real y puede ser transparente para el usuario, lo que es bueno de muchas formas. Sin embargo, actualizar la memoria puede afectar a la experiencia del usuario o a la latencia y puede degradar el rendimiento si tienes, por ejemplo, un agente complejo con muchas otras herramientas y ahora le das al agente la responsabilidad adicional de gestionar memorias. Alternativamente, puedes ejecutar la creación de memoria en segundo plano como un proceso separado: menor riesgo de degradación de la experiencia o del rendimiento, pero la frecuencia de actualización de la memoria debe ajustarse con cuidado. Si quieres que las memorias sean accesibles de inmediato, necesitas asegurarte de que tu servicio de memoria se ejecute con una frecuencia suficientemente alta para que las memorias se creen cuando las necesitas. Hay compromisos, pero por ahora nos centraremos en el estilo del camino caliente, por ejemplo en lo que construiremos en este curso. Tenemos una buena plantilla a la que puedes referirte que habla mucho de la actualización de memoria en segundo plano.

Al principio establecimos la motivación de adónde vamos: construiremos un **agente con memoria**. Tiene la capacidad de escribir memorias a largo plazo; en este caso, serán mi lista de tareas. Esto puede extenderse fácilmente a muchos otros tipos de aplicaciones cambiando el esquema de memoria que quieres guardar. También actualizará una memoria de perfil, por ejemplo un perfil de usuario estático, junto con la colección de tareas, como acabamos de decir. Y tendrá la capacidad de actualizar sus propias instrucciones. Usará tanto memoria semántica (para las tareas y un perfil) como memoria procedimental para actualizar sus propias instrucciones. A lo largo de las próximas dos o tres lecciones tendrás todos los fundamentos necesarios para construirlo tú mismo. Vamos al código.

</details>

---

## L2 · LangGraph Store

**Objetivos**
- Guardar y recuperar memorias con el Store (espacio de nombres, clave, valor).

**Qué dice el vídeo**

Operaciones `put`, `get` y `search` y uso del almacén en un chatbot.

**Ideas clave**
- El Store comparte memoria entre hilos.

**Código del notebook**

```python
%%capture --no-stderr
%pip install -U langchain_openai langgraph langchain_core
```

```python
import os, getpass

def _set_env(var: str):
    if not os.environ.get(var):
        os.environ[var] = getpass.getpass(f"{var}: ")

_set_env("LANGSMITH_API_KEY")
os.environ["LANGSMITH_TRACING"] = "true"
os.environ["LANGSMITH_PROJECT"] = "langchain-academy"
```

```python
import uuid
from langgraph.store.memory import InMemoryStore
in_memory_store = InMemoryStore()
```

```python
# Namespace for the memory to save
user_id = "1"
namespace_for_memory = (user_id, "memories")

# Save a memory to namespace as key and value
key = str(uuid.uuid4())

# The value needs to be a dictionary  
value = {"food_preference" : "I like pizza"}

# Save the memory
in_memory_store.put(namespace_for_memory, key, value)
```

```python
# Search 
memories = in_memory_store.search(namespace_for_memory)
type(memories)
```

```python
# Metatdata 
memories[0].dict()
```

```python
# The key, value
print(memories[0].key, memories[0].value)
```

```python
# Get the memory by namespace and key
memory = in_memory_store.get(namespace_for_memory, key)
memory.dict()
```

```python
_set_env("OPENAI_API_KEY")
```

```python
# Chat model 
from langchain_openai import ChatOpenAI

# Initialize the LLM
model = ChatOpenAI(model="gpt-4o", temperature=0)
```

```python
from IPython.display import Image, display

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.store.base import BaseStore

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.runnables.config import RunnableConfig

# Chatbot instruction
MODEL_SYSTEM_MESSAGE = """You are a helpful assistant with memory that provides information about the user. 
If you have memory for this user, use it to personalize your responses.
Here is the memory (it may be empty): {memory}"""

# Create new memory from the chat history and any existing memory
CREATE_MEMORY_INSTRUCTION = """"You are collecting information about the user to personalize your responses.

CURRENT USER INFORMATION:
{memory}

INSTRUCTIONS:
1. Review the chat history below carefully
2. Identify new information about the user, such as:
   - Personal details (name, location)
   - Preferences (likes, dislikes)
   - Interests and hobbies
   - Past experiences
   - Goals or future plans
3. Merge any new information with existing memory
4. Format the memory as a clear, bulleted list
5. If new information conflicts with existing memory, keep the most recent version

Remember: Only include factual information directly stated by the user. Do not make assumptions or inferences.

Based on the chat history below, please update the user information:"""

def call_model(state: MessagesState, config: RunnableConfig, store: BaseStore):

    """Load memory from the store and use it to personalize the chatbot's response."""
    
    # Get the user ID from the config
    user_id = config["configurable"]["user_id"]

    # Retrieve memory from the store
    namespace = ("memory", user_id)
    key = "user_memory"
    existing_memory = store.get(namespace, key)

    # Extract the actual memory content if it exists and add a prefix
    if existing_memory:
        # Value is a dictionary with a memory key
        existing_memory_content = existing_memory.value.get('memory')
    else:
        existing_memory_content = "No existing memory found."

    # Format the memory in the system prompt
    system_msg = MODEL_SYSTEM_MESSAGE.format(memory=existing_memory_content)
    
    # Respond using memory as well as the chat history
    response = model.invoke([SystemMessage(content=system_msg)]+state["messages"])

    return {"messages": response}

def write_memory(state: MessagesState, config: RunnableConfig, store: BaseStore):

    """Reflect on the chat history and save a memory to the store."""
    
    # Get the user ID from the config
    user_id = config["configurable"]["user_id"]

    # Retrieve existing memory from the store
    namespace = ("memory", user_id)
    existing_memory = store.get(namespace, "user_memory")
        
    # Extract the memory
    if existing_memory:
        existing_memory_content = existing_memory.value.get('memory')
    else:
        existing_memory_content = "No existing memory found."

    # Format the memory in the system prompt
    system_msg = CREATE_MEMORY_INSTRUCTION.format(memory=existing_memory_content)
    new_memory = model.invoke([SystemMessage(content=system_msg)]+state['messages'])

    # Overwrite the existing memory in the store 
    key = "user_memory"

    # Write value as a dictionary with a memory key
    store.put(namespace, key, {"memory": new_memory.content})

# Define the graph
builder = StateGraph(MessagesState)
builder.add_node("call_model", call_model)
builder.add_node("write_memory", write_memory)
builder.add_edge(START, "call_model")
builder.add_edge("call_model", "write_memory")
builder.add_edge("write_memory", END)

# Store for long-term (across-thread) memory
across_thread_memory = InMemoryStore()

# Checkpointer for short-term (within-thread) memory
within_thread_memory = MemorySaver()

# Compile the graph with the checkpointer fir and store
graph = builder.compile(checkpointer=within_thread_memory, store=across_thread_memory)

# View
display(Image(graph.get_graph(xray=1).draw_mermaid_png()))
```

```python
# We supply a thread ID for short-term (within-thread) memory
# We supply a user ID for long-term (across-thread) memory 
config = {"configurable": {"thread_id": "1", "user_id": "1"}}

# User input 
input_messages = [HumanMessage(content="Hi, my name is Lance")]

# Run the graph
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()
```

```python
# User input 
input_messages = [HumanMessage(content="I like to bike around San Francisco")]

# Run the graph
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()
```

```python
thread = {"configurable": {"thread_id": "1"}}
state = graph.get_state(thread).values
for m in state["messages"]: 
    m.pretty_print()
```

```python
# Namespace for the memory to save
user_id = "1"
namespace = ("memory", user_id)
existing_memory = across_thread_memory.get(namespace, "user_memory")
existing_memory.dict()
```

```python
# We supply a user ID for across-thread memory as well as a new thread ID
config = {"configurable": {"thread_id": "2", "user_id": "1"}}

# User input 
input_messages = [HumanMessage(content="Hi! Where would you recommend that I go biking?")]

# Run the graph
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()
```

```python
# User input 
input_messages = [HumanMessage(content="Great, are there any bakeries nearby that I can check out? I like a croissant after biking.")]

# Run the graph
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Hemos dicho que la memoria es una función cognitiva que permite a las personas almacenar, recuperar y usar información para comprender su presente y su futuro. Hablamos de varios tipos de memoria a largo plazo que pueden usarse en aplicaciones de IA. Ahora profundicemos y mostremos cómo se puede usar el **LangGraph Memory Store** para guardar y recuperar memorias a largo plazo. Lo integraremos en un chatbot con la capacidad de guardar memorias sobre un usuario.

Primero, usamos LangSmith para el trazado como en módulos anteriores de esta academia, así que asegúrate de que la clave de API está definida. Presentemos ahora el LangGraph Store. El LangGraph Memory Store simplemente ofrece una forma de almacenar y recuperar memorias entre hilos en LangGraph. Es una clase base de código abierto para almacenes clave-valor persistentes. Lo importamos y ya podemos trabajar con este almacén dentro de esta sesión del notebook de Jupyter, y persistirá en memoria durante la vida de esta sesión concreta.

Al guardar objetos en el Store necesitas tres cosas: un **espacio de nombres** (*namespace*), que puedes ver como un directorio; una **clave** (*key*), que es como el nombre de un archivo; y un **valor** (*value*), que es simplemente un diccionario con el contenido. Un esquema: aquí está el almacén con dos espacios de nombres distintos, uno de perfil de usuario y otro de memorias de usuario. En el perfil guardo la clave `profile` con algún diccionario como valor; en las memorias guardo un montón de memorias, con sus claves, y para cada memoria el valor es un diccionario. Podemos usar el método `put` para guardar objetos en el almacén por espacio de nombres y clave, como vemos aquí. Podemos usar `search` para recuperar objetos del almacén por espacio de nombres y `get` para recuperar objetos concretos por espacio de nombres y clave. Vemos que en ambos casos obtenemos el valor, la clave que guardamos, el espacio de nombres y algunos metadatos.

Hemos presentado el LangGraph Store; incorporémoslo a un chatbot. Este chatbot tendrá dos cosas: memoria a corto plazo dentro del hilo mediante un checkpointer (ya hablamos bastante de eso; consulta módulos anteriores, especialmente el dos): el checkpointer almacena el historial de chat dentro de un hilo dado; y además del checkpointer, usamos el almacén para la memoria entre hilos o a largo plazo. El flujo de nuestro chatbot será: recibir una entrada del usuario, llamar a un modelo de chat, responder al usuario y luego escribir en el almacén las memorias, por ejemplo la información específica del usuario. Podemos continuar el chat, y las memorias del almacén se volverán a mostrar cuando se llame al modelo, y las memorias escritas en el almacén se actualizarán a medida que avanza el chat.

Miremos el primer nodo, `call_model`. Tomamos el estado (`MessagesState`, que ya hemos visto), una configuración (`config`) que nos permitirá obtener el `user_id`, y el almacén (`store`): esto es lo realmente nuevo. Puedes pasar el almacén a los nodos de tu grafo y es accesible. Como vimos arriba con el `user_id`, definimos un espacio de nombres, una clave, y los usamos para obtener una memoria existente. Esta memoria será un diccionario, que formateamos como corresponde: si existe, extraemos el valor de la memoria; si no, decimos que no se encontró memoria. Pasamos esa memoria existente a nuestro prompt de sistema, que está aquí: «Eres un asistente útil con memoria que proporciona información sobre un usuario. Si tienes alguna memoria, úsala para personalizar tus respuestas. Esta es tu memoria:» y la inyectamos justo ahí. Respondemos y lo devolvemos a nuestra clave de estado.

La parte más interesante es cuando escribimos memoria. Tomamos el estado, la configuración y el almacén. Como antes, obtenemos el `user_id` y la memoria existente del almacén. Lo interesante: queremos seguir actualizando esta memoria, no sobrescribirla, así que obtenemos el valor de la memoria existente, como antes, y lo pasamos a un prompt `create_memory`. Aquí básicamente pedimos a un LLM que mire el chat, mire la información de usuario existente y la actualice; puedes ser tan específico como quieras: es solo un ejemplo de lo que podrías hacer. Decimos: «estás recopilando información del usuario; revisa el historial de chat, identifica detalles específicos del usuario, detalles personales, preferencias, intereses, etc.; fusiona la información con la memoria existente y escríbela». Es decir, pedimos a un modelo que mire el historial de chat, mire la memoria existente y actualice la memoria. Obtenemos la nueva memoria y de nuevo la escribimos en el almacén con la misma clave que usamos arriba: espacio de nombres y clave, y la escribimos como un diccionario `memory` con el contenido de la salida del modelo.

Dos cosas importantes. Construir nuestro grafo nos resulta muy familiar, pero lo nuevo ahora es al compilarlo: suministramos un checkpointer como antes, pero también un almacén de memoria, como presentamos arriba, con el parámetro `store`. Eso es lo nuevo: `builder.compile(checkpointer=..., store=...)`, y ese almacén es accesible en todos nuestros nodos. Podemos interactuar con nuestro grafo: suministramos un hilo para el checkpointer y un `user_id` para la memoria a largo plazo. Recuerda que el `user_id` se obtiene en nuestros nodos mediante la configuración. Pasamos una entrada: «me gusta pasear en bici por San Francisco». Obtenemos una buena respuesta. Siempre podemos usar `graph.get_state` pasando nuestro hilo para mirar el estado actual guardado por nuestros checkpointers: es el historial de chat, nuestra memoria a corto plazo, lo que rastrea el checkpointer, y todo se guarda en este `thread_id`. Y recuerda que, como compilamos con nuestro almacén, siempre podemos mirar qué hay en el almacén. Ahí está: guarda la memoria, información de usuario actualizada: «el nombre del usuario es Lance; al usuario le gusta pasear en bici por San Francisco».

Lancemos un hilo nuevo, con un nuevo `thread_id` y el mismo `user_id`: «¿Dónde me recomendarías ir en bici?». Es bastante genial: sabe mi nombre, sabe que estoy en San Francisco y me da muchas respuestas personalizadas. No necesito repetir esa información porque la extrae de la memoria. Esa es la idea principal. Miremos LangSmith para ver qué ocurrió por debajo: esta es esa primera entrada que di al crear un nuevo hilo: «¡Hola! ¿Dónde me recomendarías ir en bici?». Vemos `call_model`, `write_memory`; abrimos la llamada al modelo y ahí ocurre la magia: vemos el prompt de sistema, donde hemos inyectado la memoria extraída del almacén. Por eso sabe que me llamo Lance y que estoy en San Francisco y pudo personalizar la respuesta. No hay otro historial de chat aquí: todo viene de la memoria a largo plazo, suministrada mediante el prompt de sistema.

Veamos un poco más en Studio. Es el mismo grafo con el que hemos trabajado, pero Studio es un buen entorno interactivo donde podemos ver el progreso y también mirar las memorias. Si abres este campo configurable, siempre puedes añadir un `user_id`: añado `test-user` y puedo presentarme. El modelo responde, se escribe la memoria; si quiero ver qué se ha guardado en el almacén, abro la pestaña de memoria. Recuerda que estamos guardando memorias con el espacio de nombres `("memory", user_id)`; por eso el primer campo que ves aquí es `memory`. Estos otros son espacios de nombres con los que he trabajado en este mismo proyecto, por lo que también están guardados y accesibles aquí en el almacén; hablaremos de ellos luego. Lo bueno es que ves `memory` y el `user_id` que acabamos de introducir como configuración. Lo abro: `user_memory` es mi clave. Este es el valor: un diccionario `memory`. Y ese es el perfil de usuario con el que hemos estado trabajando. Pruebo abriendo un hilo nuevo, una conversación nueva con el mismo chatbot. Establezco la configuración, el mismo `user_id` (recuerda que las memorias tienen espacio de nombres `memory` + `user_id`). `user_id` establecido, y pregunto «¿Dónde debería ir en bici?». Sabe que estoy en San Francisco y me da buenas recomendaciones. De nuevo, usa la memoria guardada en el almacén para personalizar las respuestas porque proporcioné el `user_id` y las memorias tienen espacio de nombres `memory` + `user_id`.

Esta es una ilustración muy simple y fundamental de cómo funciona el almacén y de cómo puedes incorporarlo, en este caso, a un chatbot muy simple para darle memoria a largo plazo entre hilos. Construiremos sobre esto hacia el agente que mostraremos al final, pero esto son los fundamentos: cómo trabajar con el almacén, cómo funciona la API del almacén y cómo incorporarlo a los grafos con mucha facilidad y visualizar las memorias muy bien en LangGraph Studio.

</details>

---

## L3 · Memory Schema + Profile

**Objetivos**
- Guardar memorias como perfil estructurado con Trustcall.

**Qué dice el vídeo**

Salida estructurada, Trustcall y parches JSON para actualizar un perfil.

**Ideas clave**
- Trustcall evita regenerar el esquema completo.

**Código del notebook**

```python
%%capture --no-stderr
%pip install -U langchain_openai langgraph trustcall langchain_core
```

```python
import os, getpass

def _set_env(var: str):
    # Check if the variable is set in the OS environment
    env_value = os.environ.get(var)
    if not env_value:
        # If not set, prompt the user for input
        env_value = getpass.getpass(f"{var}: ")
    
    # Set the environment variable for the current process
    os.environ[var] = env_value

_set_env("LANGSMITH_API_KEY")
os.environ["LANGSMITH_TRACING"] = "true"
os.environ["LANGSMITH_PROJECT"] = "langchain-academy"
```

```python
from typing import TypedDict, List

class UserProfile(TypedDict):
    """User profile schema with typed fields"""
    user_name: str  # The user's preferred name
    interests: List[str]  # A list of the user's interests
```

```python
# TypedDict instance
user_profile: UserProfile = {
    "user_name": "Lance",
    "interests": ["biking", "technology", "coffee"]
}
user_profile
```

```python
import uuid
from langgraph.store.memory import InMemoryStore

# Initialize the in-memory store
in_memory_store = InMemoryStore()

# Namespace for the memory to save
user_id = "1"
namespace_for_memory = (user_id, "memory")

# Save a memory to namespace as key and value
key = "user_profile"
value = user_profile
in_memory_store.put(namespace_for_memory, key, value)
```

```python
# Search 
for m in in_memory_store.search(namespace_for_memory):
    print(m.dict())
```

```python
# Get the memory by namespace and key
profile = in_memory_store.get(namespace_for_memory, "user_profile")
profile.value
```

```python
_set_env("OPENAI_API_KEY")
```

```python
from pydantic import BaseModel, Field

from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI

# Initialize the model
model = ChatOpenAI(model="gpt-4o", temperature=0)

# Bind schema to model
model_with_structure = model.with_structured_output(UserProfile)

# Invoke the model to produce structured output that matches the schema
structured_output = model_with_structure.invoke([HumanMessage("My name is Lance, I like to bike.")])
structured_output
```

```python
from IPython.display import Image, display

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.store.base import BaseStore

from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langchain_core.runnables.config import RunnableConfig

# Chatbot instruction
MODEL_SYSTEM_MESSAGE = """You are a helpful assistant with memory that provides information about the user. 
If you have memory for this user, use it to personalize your responses.
Here is the memory (it may be empty): {memory}"""

# Create new memory from the chat history and any existing memory
CREATE_MEMORY_INSTRUCTION = """Create or update a user profile memory based on the user's chat history. 
This will be saved for long-term memory. If there is an existing memory, simply update it. 
Here is the existing memory (it may be empty): {memory}"""

def call_model(state: MessagesState, config: RunnableConfig, store: BaseStore):

    """Load memory from the store and use it to personalize the chatbot's response."""
    
    # Get the user ID from the config
    user_id = config["configurable"]["user_id"]

    # Retrieve memory from the store
    namespace = ("memory", user_id)
    existing_memory = store.get(namespace, "user_memory")

    # Format the memories for the system prompt
    if existing_memory and existing_memory.value:
        memory_dict = existing_memory.value
        formatted_memory = (
            f"Name: {memory_dict.get('user_name', 'Unknown')}\n"
            f"Interests: {', '.join(memory_dict.get('interests', []))}"
        )
    else:
        formatted_memory = None

    # Format the memory in the system prompt
    system_msg = MODEL_SYSTEM_MESSAGE.format(memory=formatted_memory)

    # Respond using memory as well as the chat history
    response = model.invoke([SystemMessage(content=system_msg)]+state["messages"])

    return {"messages": response}

def write_memory(state: MessagesState, config: RunnableConfig, store: BaseStore):

    """Reflect on the chat history and save a memory to the store."""
    
    # Get the user ID from the config
    user_id = config["configurable"]["user_id"]

    # Retrieve existing memory from the store
    namespace = ("memory", user_id)
    existing_memory = store.get(namespace, "user_memory")

    # Format the memories for the system prompt
    if existing_memory and existing_memory.value:
        memory_dict = existing_memory.value
        formatted_memory = (
            f"Name: {memory_dict.get('user_name', 'Unknown')}\n"
            f"Interests: {', '.join(memory_dict.get('interests', []))}"
        )
    else:
        formatted_memory = None
        
    # Format the existing memory in the instruction
    system_msg = CREATE_MEMORY_INSTRUCTION.format(memory=formatted_memory)

    # Invoke the model to produce structured output that matches the schema
    new_memory = model_with_structure.invoke([SystemMessage(content=system_msg)]+state['messages'])

    # Overwrite the existing use profile memory
    key = "user_memory"
    store.put(namespace, key, new_memory)

# Define the graph
builder = StateGraph(MessagesState)
builder.add_node("call_model", call_model)
builder.add_node("write_memory", write_memory)
builder.add_edge(START, "call_model")
builder.add_edge("call_model", "write_memory")
builder.add_edge("write_memory", END)

# Store for long-term (across-thread) memory
across_thread_memory = InMemoryStore()

# Checkpointer for short-term (within-thread) memory
within_thread_memory = MemorySaver()

# Compile the graph with the checkpointer fir and store
graph = builder.compile(checkpointer=within_thread_memory, store=across_thread_memory)

# View
display(Image(graph.get_graph(xray=1).draw_mermaid_png()))
```

```python
# We supply a thread ID for short-term (within-thread) memory
# We supply a user ID for long-term (across-thread) memory 
config = {"configurable": {"thread_id": "1", "user_id": "1"}}

# User input 
input_messages = [HumanMessage(content="Hi, my name is Lance and I like to bike around San Francisco and eat at bakeries.")]

# Run the graph
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()
```

```python
# Namespace for the memory to save
user_id = "1"
namespace = ("memory", user_id)
existing_memory = across_thread_memory.get(namespace, "user_memory")
existing_memory.value
```

```python
from typing import List, Optional

class OutputFormat(BaseModel):
    preference: str
    sentence_preference_revealed: str

class TelegramPreferences(BaseModel):
    preferred_encoding: Optional[List[OutputFormat]] = None
    favorite_telegram_operators: Optional[List[OutputFormat]] = None
    preferred_telegram_paper: Optional[List[OutputFormat]] = None

class MorseCode(BaseModel):
    preferred_key_type: Optional[List[OutputFormat]] = None
    favorite_morse_abbreviations: Optional[List[OutputFormat]] = None

class Semaphore(BaseModel):
    preferred_flag_color: Optional[List[OutputFormat]] = None
    semaphore_skill_level: Optional[List[OutputFormat]] = None

class TrustFallPreferences(BaseModel):
    preferred_fall_height: Optional[List[OutputFormat]] = None
    trust_level: Optional[List[OutputFormat]] = None
    preferred_catching_technique: Optional[List[OutputFormat]] = None

class CommunicationPreferences(BaseModel):
    telegram: TelegramPreferences
    morse_code: MorseCode
    semaphore: Semaphore

class UserPreferences(BaseModel):
    communication_preferences: CommunicationPreferences
    trust_fall_preferences: TrustFallPreferences

class TelegramAndTrustFallPreferences(BaseModel):
    pertinent_user_preferences: UserPreferences
```

```python
from pydantic import ValidationError

# Bind schema to model
model_with_structure = model.with_structured_output(TelegramAndTrustFallPreferences)

# Conversation
conversation = """Operator: How may I assist with your telegram, sir?
Customer: I need to send a message about our trust fall exercise.
Operator: Certainly. Morse code or standard encoding?
Customer: Morse, please. I love using a straight key.
Operator: Excellent. What's your message?
Customer: Tell him I'm ready for a higher fall, and I prefer the diamond formation for catching.
Operator: Done. Shall I use our "Daredevil" paper for this daring message?
Customer: Perfect! Send it by your fastest carrier pigeon.
Operator: It'll be there within the hour, sir."""

# Invoke the model
try:
    model_with_structure.invoke(f"""Extract the preferences from the following conversation:
    <convo>
    {conversation}
    </convo>""")
except ValidationError as e:
    print(e)
```

```python
# Conversation
conversation = [HumanMessage(content="Hi, I'm Lance."), 
                AIMessage(content="Nice to meet you, Lance."), 
                HumanMessage(content="I really like biking around San Francisco.")]
```

```python
from trustcall import create_extractor

# Schema 
class UserProfile(BaseModel):
    """User profile schema with typed fields"""
    user_name: str = Field(description="The user's preferred name")
    interests: List[str] = Field(description="A list of the user's interests")

# Initialize the model
model = ChatOpenAI(model="gpt-4o", temperature=0)

# Create the extractor
trustcall_extractor = create_extractor(
    model,
    tools=[UserProfile],
    tool_choice="UserProfile"
)

# Instruction
system_msg = "Extract the user profile from the following conversation"

# Invoke the extractor
result = trustcall_extractor.invoke({"messages": [SystemMessage(content=system_msg)]+conversation})
```

```python
for m in result["messages"]: 
    m.pretty_print()
```

```python
schema = result["responses"]
schema
```

```python
schema[0].model_dump()
```

```python
result["response_metadata"]
```

```python
# Update the conversation
updated_conversation = [HumanMessage(content="Hi, I'm Lance."), 
                        AIMessage(content="Nice to meet you, Lance."), 
                        HumanMessage(content="I really like biking around San Francisco."),
                        AIMessage(content="San Francisco is a great city! Where do you go after biking?"),
                        HumanMessage(content="I really like to go to a bakery after biking."),]

# Update the instruction
system_msg = f"""Update the memory (JSON doc) to incorporate new information from the following conversation"""

# Invoke the extractor with the updated instruction and existing profile with the corresponding tool name (UserProfile)
result = trustcall_extractor.invoke({"messages": [SystemMessage(content=system_msg)]+updated_conversation}, 
                                    {"existing": {"UserProfile": schema[0].model_dump()}})
```

```python
for m in result["messages"]: 
    m.pretty_print()
```

```python
result["response_metadata"]
```

```python
updated_schema = result["responses"][0]
updated_schema.model_dump()
```

```python
bound = create_extractor(
    model,
    tools=[TelegramAndTrustFallPreferences],
    tool_choice="TelegramAndTrustFallPreferences",
)

# Conversation
conversation = """Operator: How may I assist with your telegram, sir?
Customer: I need to send a message about our trust fall exercise.
Operator: Certainly. Morse code or standard encoding?
Customer: Morse, please. I love using a straight key.
Operator: Excellent. What's your message?
Customer: Tell him I'm ready for a higher fall, and I prefer the diamond formation for catching.
Operator: Done. Shall I use our "Daredevil" paper for this daring message?
Customer: Perfect! Send it by your fastest carrier pigeon.
Operator: It'll be there within the hour, sir."""

result = bound.invoke(
    f"""Extract the preferences from the following conversation:
<convo>
{conversation}
</convo>"""
)

# Extract the preferences
result["responses"][0]
```

```python
from IPython.display import Image, display

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, MessagesState, START, END
from langchain_core.runnables.config import RunnableConfig
from langgraph.checkpoint.memory import MemorySaver
from langgraph.store.base import BaseStore

# Initialize the model
model = ChatOpenAI(model="gpt-4o", temperature=0)

# Schema 
class UserProfile(BaseModel):
    """ Profile of a user """
    user_name: str = Field(description="The user's preferred name")
    user_location: str = Field(description="The user's location")
    interests: list = Field(description="A list of the user's interests")

# Create the extractor
trustcall_extractor = create_extractor(
    model,
    tools=[UserProfile],
    tool_choice="UserProfile", # Enforces use of the UserProfile tool
)

# Chatbot instruction
MODEL_SYSTEM_MESSAGE = """You are a helpful assistant with memory that provides information about the user. 
If you have memory for this user, use it to personalize your responses.
Here is the memory (it may be empty): {memory}"""

# Extraction instruction
TRUSTCALL_INSTRUCTION = """Create or update the memory (JSON doc) to incorporate information from the following conversation:"""

def call_model(state: MessagesState, config: RunnableConfig, store: BaseStore):

    """Load memory from the store and use it to personalize the chatbot's response."""
    
    # Get the user ID from the config
    user_id = config["configurable"]["user_id"]

    # Retrieve memory from the store
    namespace = ("memory", user_id)
    existing_memory = store.get(namespace, "user_memory")

    # Format the memories for the system prompt
    if existing_memory and existing_memory.value:
        memory_dict = existing_memory.value
        formatted_memory = (
            f"Name: {memory_dict.get('user_name', 'Unknown')}\n"
            f"Location: {memory_dict.get('user_location', 'Unknown')}\n"
            f"Interests: {', '.join(memory_dict.get('interests', []))}"      
        )
    else:
        formatted_memory = None

    # Format the memory in the system prompt
    system_msg = MODEL_SYSTEM_MESSAGE.format(memory=formatted_memory)

    # Respond using memory as well as the chat history
    response = model.invoke([SystemMessage(content=system_msg)]+state["messages"])

    return {"messages": response}

def write_memory(state: MessagesState, config: RunnableConfig, store: BaseStore):

    """Reflect on the chat history and save a memory to the store."""
    
    # Get the user ID from the config
    user_id = config["configurable"]["user_id"]

    # Retrieve existing memory from the store
    namespace = ("memory", user_id)
    existing_memory = store.get(namespace, "user_memory")
        
    # Get the profile as the value from the list, and convert it to a JSON doc
    existing_profile = {"UserProfile": existing_memory.value} if existing_memory else None
    
    # Invoke the extractor
    result = trustcall_extractor.invoke({"messages": [SystemMessage(content=TRUSTCALL_INSTRUCTION)]+state["messages"], "existing": existing_profile})
    
    # Get the updated profile as a JSON object
    updated_profile = result["responses"][0].model_dump()

    # Save the updated profile
    key = "user_memory"
    store.put(namespace, key, updated_profile)

# Define the graph
builder = StateGraph(MessagesState)
builder.add_node("call_model", call_model)
builder.add_node("write_memory", write_memory)
builder.add_edge(START, "call_model")
builder.add_edge("call_model", "write_memory")
builder.add_edge("write_memory", END)

# Store for long-term (across-thread) memory
across_thread_memory = InMemoryStore()

# Checkpointer for short-term (within-thread) memory
within_thread_memory = MemorySaver()

# Compile the graph with the checkpointer fir and store
graph = builder.compile(checkpointer=within_thread_memory, store=across_thread_memory)

# View
display(Image(graph.get_graph(xray=1).draw_mermaid_png()))
```

```python
# We supply a thread ID for short-term (within-thread) memory
# We supply a user ID for long-term (across-thread) memory 
config = {"configurable": {"thread_id": "1", "user_id": "1"}}

# User input 
input_messages = [HumanMessage(content="Hi, my name is Lance")]

# Run the graph
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()
```

```python
# User input 
input_messages = [HumanMessage(content="I like to bike around San Francisco")]

# Run the graph
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()
```

```python
# Namespace for the memory to save
user_id = "1"
namespace = ("memory", user_id)
existing_memory = across_thread_memory.get(namespace, "user_memory")
existing_memory.dict()
```

```python
# The user profile saved as a JSON object
existing_memory.value
```

```python
# User input 
input_messages = [HumanMessage(content="I also enjoy going to bakeries")]

# Run the graph
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()
```

```python
# We supply a thread ID for short-term (within-thread) memory
# We supply a user ID for long-term (across-thread) memory 
config = {"configurable": {"thread_id": "2", "user_id": "1"}}

# User input 
input_messages = [HumanMessage(content="What bakeries do you recommend for me?")]

# Run the graph
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Acabamos de construir un chatbot muy simple que usa memoria a corto plazo (dentro del hilo) para persistir las conversaciones y memoria a largo plazo (entre hilos) para guardar hechos sobre un usuario en todos los hilos con ese usuario. Guardó esas memorias semánticas o hechos sobre un usuario simplemente como cadenas, y lo hizo en el camino caliente mientras el usuario chateaba con él. Pero no siempre queremos que las memorias sean simplemente una cadena. A menudo queremos actualizar, por ejemplo, un único esquema con nueva información a lo largo de la interacción con el usuario, y eso es lo que mostraremos ahora. Presentamos una biblioteca muy buena llamada **Trustcall** que ayuda con esto.

Como antes, usaremos LangSmith: defino mi clave de API. Python tiene muchos tipos de datos estructurados: `TypedDict`, diccionarios, objetos JSON, objetos Pydantic. Creemos un `TypedDict` para un ejemplo `UserProfile` con un nombre y algunos intereses: el nombre es una cadena (`TypedDict` permite anotaciones de tipo) y `interests` es una lista de cadenas. Creamos una instancia (nombre, intereses). Como vimos antes, podemos guardar este diccionario directamente en nuestro almacén; nada nuevo. Podemos buscar en el almacén cualquier memoria por espacio de nombres (de nuevo, `user_id`, `memory`) y obtener las memorias por clave; la clave aquí es `user_profile`. Obtenemos nuestro diccionario de vuelta. Es un ejemplo muy simple de guardar memorias con un esquema concreto: un `TypedDict` guardado directamente en el almacén (ya es un diccionario, sin problema) y recuperado.

Eso está muy bien para definir un esquema de memoria, pero ¿cómo conviertes realmente un chat no estructurado con un usuario en un esquema concreto? En LangChain, la interfaz del modelo de chat tiene un método `with_structured_output` que permite pasar un esquema y usará el proveedor con el que trabajes para forzar que la salida se ajuste a esa estructura. Veámoslo: inicializo un modelo (`gpt-4o`), llamo a `model.with_structured_output` y paso el esquema que definimos aquí, creando `model_with_structure`. Ahora puedo invocarlo con una lista de mensajes: «Hi, my name's Lance. I like to bike». ¿Y qué obtengo? Un buen objeto estructurado: `user_name` Lance, `interests` biking. Toma información no estructurada de mensajes y la comprime en el esquema que me interesa. Este concepto de generación de salida estructurada es extremadamente útil para todo tipo de cosas; la creación de memoria es solo uno de los casos de uso muy específicos, pero es extremadamente importante y útil aquí.

Usémoslo con un chatbot, igual que antes. La única diferencia es que en nuestro nodo `write_memory` usamos ese `model_with_structure`, lo invocamos con un `SystemMessage` (que, como vimos, simplemente instruye: «crea un perfil de memoria») y pasamos nuestro conjunto de mensajes (la conversación actual), y creará una memoria nueva que se ajusta al esquema. Como es un diccionario, podemos escribirlo directamente en nuestro almacén. Muy fácil. Creamos el grafo, un `thread_id`, un nuevo `user_id`: «Hi, I'm Lance. I like to bike around San Francisco». Lo ejecutamos y comprobamos nuestro almacén para ver qué memorias se escribieron (pasamos el `user_id`, creamos el espacio de nombres correcto): `user_name` Lance, intereses biking, San Francisco, como anoté en el chat. Incluso podemos probar a modificarlo: «My name is Lance. I like to bike in San Francisco and eat at bakeries». Lo ejecuto y comprobamos la memoria: nuestros intereses se han ampliado con las panaderías. Lo realmente genial es que puede mirar el historial de chat de una conversación y comprimirlo en un esquema concreto, y luego escribirlo en nuestro almacén; y nuestra memoria tiene este tipo de esquema que puede actualizarse continuamente.

`with_structured_output` es extremadamente útil. Pero ¿qué ocurre si queremos un esquema de memoria muy complejo, algo que podrías necesitar en ciertas aplicaciones? Aquí tomo un modelo Pydantic complejo con un montón de anidamiento: un ejemplo de esquema complejo con el que quizá quiera trabajar algún día. No te preocupes por los detalles; es más bien un ejemplo para mostrar un esquema complejo que puede funcionar o no con la salida estructurada. Como antes, tomo una conversación abierta, creo `model.with_structured_output`, paso mi esquema y lo invoco, dentro de un `try/except` por errores de validación. Tarda un poco porque es un esquema muy complejo en el que intenta mapear esta conversación, y vemos que lanza un error de validación. Es porque `with_structured_output` no siempre es fiable a medida que los esquemas se vuelven más complicados. Esta es la motivación de la biblioteca que queremos presentar, **Trustcall**. En LangChain llevamos tiempo trabajando en memoria y nos hemos topado exactamente con este problema: puede ser muy difícil extraer esquemas complejos con modelos de chat. Ese es el problema uno. Quiero presentar un segundo problema importante: en el chatbot anterior, recuerda que regenerábamos el esquema de perfil desde cero cada vez que guardábamos una nueva memoria. Es ineficiente porque desperdiciamos tokens del modelo regenerando el esquema entero aunque cambie algo mínimo. Y piensa en otro caso: ¿y si quiero hacer una pequeña actualización y el esquema es muy grande? Puedo perder información al regenerar todo ese esquema cada vez que reescribo la memoria. Esta es la segunda motivación de Trustcall. La primera, como se dijo, es que los esquemas complejos pueden ser difíciles de generar o extraer. Y la segunda, que extraer esquemas enteros desde cero puede ser ineficiente o, peor, provocar pérdida de información.

Trustcall es una biblioteca de código abierto para actualizar esquemas JSON desarrollada por uno de los ingenieros de LangChain, Will, motivada por estos retos. Mostremos un uso simple de extracción con Trustcall y te cuento un poco qué ocurre por debajo. Primero creo una conversación simulada y uso `create_extractor` de Trustcall (importo `create_extractor`). Creo un esquema, en este caso un modelo Pydantic simple, `UserProfile` con `user_name` e `interests`. Creo un extractor pasando mi modelo; como antes, paso mi esquema como herramienta (*tool*) y el parámetro `tool_choice`, que le dice al modelo que siempre intente extraer para este esquema. En algunos módulos anteriores de LangChain Academy hablamos mucho de la llamada a herramientas; refresquemos rápidamente: con la llamada a herramientas podemos enlazar, por ejemplo, un esquema a un modelo de chat, y se puede forzar al modelo de chat a producir salidas que se ajusten a ese esquema. Esto es exactamente lo que ocurre por debajo cuando usamos `with_structured_output`: en muchos casos, según el proveedor, usa llamada a herramientas; a veces usa modo JSON, porque algunos proveedores lo ofrecen, pero como regla general puedes pensar que, por debajo, la salida estructurada usa llamada a herramientas. En esencia, suministro un esquema al modelo y, particularmente cuando se suministra `tool_choice`, se fuerza al modelo a producir una salida que se ajusta a ese esquema.

Lo ejecutamos: creo mi extractor, paso el modelo, paso el perfil y le digo que fuerce la salida a ajustarse a este esquema. Le doy un prompt de sistema («extrae el perfil de usuario de la siguiente conversación»), paso mi conversación (definida arriba) y lo invoco. Obtenemos tres cosas. Primero, un resultado que es un diccionario con `messages`: una lista de mensajes de IA que contienen las llamadas a herramientas que hizo. Ahí están las llamadas a herramientas, igual que vimos antes con las salidas estructuradas: mi conversación («Soy Lance, me gusta pasear en bici por San Francisco»), el esquema `user_name`, `interests`; la llamada a herramienta crea la carga útil que coincide con este esquema, con argumentos que se ajustan exactamente. Lo bueno es que `responses` son las llamadas a herramientas parseadas que coinciden con nuestro esquema: obtenemos el objeto `UserProfile` real en lugar de solo los argumentos en bruto, un objeto Pydantic: va de llamadas a herramientas en bruto a un modelo Pydantic parseado. Podemos tomar el modelo Pydantic y volcarlo a un diccionario con `model_dump` de Pydantic v2. Y finalmente obtenemos `response_metadata`, que aún no es relevante: solo se aplica a las actualizaciones, de las que hablaremos enseguida.

Motivemos la idea de actualización. Hablamos antes de qué ocurre si regeneramos un esquema desde cero: puede ser ineficiente y se puede perder información. La magia de Trustcall es que, al hacer actualizaciones, pedirá al modelo que produzca solo un **parche JSON** (*JSON patch*), es decir, solo un subconjunto del esquema que queremos actualizar. Lo bueno es que hace la operación de tomar el parche JSON, incorporarlo al esquema, realizar una validación y reintentar por nosotros si hay errores. Ahí es donde Trustcall es extremadamente útil. Probémoslo: aquí hay una conversación actualizada. Puedo suministrar un mensaje de sistema: «actualiza el documento JSON existente para incorporar la nueva información». El esquema salió de aquí; podemos ejecutar `schema.model_dump` para obtener un diccionario (o un JSON). Para refrescar: `schema` era una lista de mensajes de herramienta parseados que se ajustan exactamente al esquema suministrado, el modelo Pydantic `UserProfile`. Volcamos eso como diccionario, lo pasamos a Trustcall en este campo `existing` junto con `UserProfile` (el nombre de la herramienta, como ves aquí): este es el esquema resultante del uso de la herramienta `UserProfile`. Aquí está nuestro nuevo conjunto de mensajes y lo que queremos hacer es actualizar el esquema; aquí está el esquema actualizado. Usemos también Trustcall para probar el esquema complejo con el que trabajamos antes: de nuevo creamos un extractor suministrando el esquema, forzamos la elección de herramienta y pasamos una conversación. Funciona.

Abramos LangSmith para construir más intuición sobre lo que ocurre por debajo. Estoy mirando la traza; abro Trustcall: son varios pasos distintos. Miramos `extract`: aquí está nuestra llamada a OpenAI. Esto es lo interesante: este es el prompt que suministramos, aquí la conversación, aquí el esquema que proporcionamos. Parece que simplemente llama a esta herramienta e intenta producir un objeto estructurado que se ajuste a nuestro esquema. Aquí empiezan cosas interesantes: va a `validate`, donde intenta validar nuestro esquema, y vemos algunos errores de validación: intenta ver si la salida estructurada resultante se ajusta al esquema que suministramos. Hace esta validación por nosotros. Luego `patch`: llama de nuevo a un modelo, con una nueva herramienta `PatchFunctionErrors`, que está dentro de Trustcall y que no proporcionamos explícitamente; intenta corregir los errores de validación resultantes de la extracción original. Aquí entramos en las tripas de Trustcall, que te pueden interesar o no, así que te dejo que profundices si te importa; la intuición es simplemente que intentará crear un parche JSON para arreglar específicamente el error presentado. Vemos el error, los `planned_edits` articulados («el campo telegram se estableció incorrectamente»), y hace un montón de trabajo para intentar crear un parche JSON; aplica el parche y luego vemos que vuelve a ejecutar la validación, la validación pasa y termina. Esta capacidad de ejecutar validación, detectar errores, parchearlos con parches JSON y validar de nuevo es lo que le permite autocorregirse en los casos en que falla la extracción en bruto. Esa es la intuición principal de por qué Trustcall es tan útil para trabajar con esquemas complejos.

De vuelta en el notebook, hemos presentado Trustcall, una biblioteca muy buena para actualizar y crear salidas estructuradas. Modifiquemos ligeramente nuestro chatbot. Las únicas diferencias: en las instrucciones del modelo de chat, el nodo `call_model` es igual; en el nodo `write_memory` suministramos nuestras instrucciones de Trustcall y hacemos lo que mostramos arriba: obtenemos las memorias existentes, las formateamos para Trustcall (de nuevo, nombre del esquema, es decir, nombre de la herramienta, y la memoria existente) e invocamos el extractor con las instrucciones de Trustcall, el historial de mensajes y un esquema existente. Realiza una actualización y por debajo Trustcall hace todo lo que acabamos de mostrar: intentará extraer según nuestro esquema; si hay errores, intentará parchearlos y corregirlos. Obtenemos un perfil actualizado simplemente volcando el objeto Pydantic a un diccionario, y ponemos ese diccionario en nuestro almacén. Eso es todo. Veámoslo: la funcionalidad debería reflejar exactamente lo que vimos antes. «Soy Lance, encantado de conocerte. Me gusta pasear en bici por San Francisco». En este caso, la memoria es este objeto estructurado, que es la única diferencia. Podemos mirar el valor; de nuevo, es el diccionario. Y como antes, empezamos un hilo nuevo con el mismo usuario: «¿Qué panaderías recomiendas?», y me da un montón de buenas recomendaciones localizadas en San Francisco, que solo sabe por esta memoria estructurada propagada al nuevo hilo. Lo vemos en LangSmith: abro el nodo `call_model` y la llamada a ChatOpenAI, y vemos que el perfil está presente en el mensaje de sistema, por lo que cuando hago una pregunta abierta sobre panaderías conoce mi ubicación y condiciona la respuesta según ella. Vemos lo mismo en Studio: el grafo se ve igual, lo lanzo, escribo algo de memoria, creo un hilo nuevo y pregunto sobre panaderías; sabe que estoy en San Francisco y ofrece sugerencias locales. Es lo mismo que vimos antes, no muy distinto, pero hemos subido un poco la complejidad porque ahora, si miras nuestras memorias, se ajustan a un esquema estructurado, y estas memorias también se actualizan con Trustcall para crear el esquema y actualizarlo según corresponda. Seguiremos construyendo desde aquí, aumentando la complejidad, hasta llegar a nuestro agente con memoria.

</details>

---

## L4 · Memory Schema + Collection

**Objetivos**
- Guardar memorias como colección con `enable_inserts`.

**Qué dice el vídeo**

Una colección de memorias que Trustcall actualiza e inserta.

**Ideas clave**
- La clave de cada memoria es un UUID.

**Código del notebook**

```python
%%capture --no-stderr
%pip install -U langchain_openai langgraph trustcall langchain_core
```

```python
import os, getpass

def _set_env(var: str):
    # Check if the variable is set in the OS environment
    env_value = os.environ.get(var)
    if not env_value:
        # If not set, prompt the user for input
        env_value = getpass.getpass(f"{var}: ")
    
    # Set the environment variable for the current process
    os.environ[var] = env_value

_set_env("LANGSMITH_API_KEY")
os.environ["LANGSMITH_TRACING"] = "true"
os.environ["LANGSMITH_PROJECT"] = "langchain-academy"
```

```python
from pydantic import BaseModel, Field

class Memory(BaseModel):
    content: str = Field(description="The main content of the memory. For example: User expressed interest in learning about French.")

class MemoryCollection(BaseModel):
    memories: list[Memory] = Field(description="A list of memories about the user.")
```

```python
_set_env("OPENAI_API_KEY")
```

```python
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI

# Initialize the model
model = ChatOpenAI(model="gpt-4o", temperature=0)

# Bind schema to model
model_with_structure = model.with_structured_output(MemoryCollection)

# Invoke the model to produce structured output that matches the schema
memory_collection = model_with_structure.invoke([HumanMessage("My name is Lance. I like to bike.")])
memory_collection.memories
```

```python
memory_collection.memories[0].model_dump()
```

```python
import uuid
from langgraph.store.memory import InMemoryStore

# Initialize the in-memory store
in_memory_store = InMemoryStore()

# Namespace for the memory to save
user_id = "1"
namespace_for_memory = (user_id, "memories")

# Save a memory to namespace as key and value
key = str(uuid.uuid4())
value = memory_collection.memories[0].model_dump()
in_memory_store.put(namespace_for_memory, key, value)

key = str(uuid.uuid4())
value = memory_collection.memories[1].model_dump()
in_memory_store.put(namespace_for_memory, key, value)
```

```python
# Search 
for m in in_memory_store.search(namespace_for_memory):
    print(m.dict())
```

```python
from trustcall import create_extractor

# Create the extractor
trustcall_extractor = create_extractor(
    model,
    tools=[Memory],
    tool_choice="Memory",
    enable_inserts=True,
)
```

```python
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

# Instruction
instruction = """Extract memories from the following conversation:"""

# Conversation
conversation = [HumanMessage(content="Hi, I'm Lance."), 
                AIMessage(content="Nice to meet you, Lance."), 
                HumanMessage(content="This morning I had a nice bike ride in San Francisco.")]

# Invoke the extractor
result = trustcall_extractor.invoke({"messages": [SystemMessage(content=instruction)] + conversation})
```

```python
# Messages contain the tool calls
for m in result["messages"]:
    m.pretty_print()
```

```python
# Responses contain the memories that adhere to the schema
for m in result["responses"]: 
    print(m)
```

```python
# Metadata contains the tool call  
for m in result["response_metadata"]: 
    print(m)
```

```python
# Update the conversation
updated_conversation = [AIMessage(content="That's great, did you do after?"), 
                        HumanMessage(content="I went to Tartine and ate a croissant."),                        
                        AIMessage(content="What else is on your mind?"),
                        HumanMessage(content="I was thinking about my Japan, and going back this winter!"),]

# Update the instruction
system_msg = """Update existing memories and create new ones based on the following conversation:"""

# We'll save existing memories, giving them an ID, key (tool name), and value
tool_name = "Memory"
existing_memories = [(str(i), tool_name, memory.model_dump()) for i, memory in enumerate(result["responses"])] if result["responses"] else None
existing_memories
```

```python
# Invoke the extractor with our updated conversation and existing memories
result = trustcall_extractor.invoke({"messages": updated_conversation, 
                                     "existing": existing_memories})
```

```python
# Messages from the model indicate two tool calls were made
for m in result["messages"]:
    m.pretty_print()
```

```python
# Responses contain the memories that adhere to the schema
for m in result["responses"]: 
    print(m)
```

```python
# Metadata contains the tool call  
for m in result["response_metadata"]: 
    print(m)
```

```python
from IPython.display import Image, display

import uuid

from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.store.memory import InMemoryStore
from langchain_core.messages import merge_message_runs
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.runnables.config import RunnableConfig
from langgraph.checkpoint.memory import MemorySaver
from langgraph.store.base import BaseStore

# Initialize the model
model = ChatOpenAI(model="gpt-4o", temperature=0)

# Memory schema
class Memory(BaseModel):
    content: str = Field(description="The main content of the memory. For example: User expressed interest in learning about French.")

# Create the Trustcall extractor
trustcall_extractor = create_extractor(
    model,
    tools=[Memory],
    tool_choice="Memory",
    # This allows the extractor to insert new memories
    enable_inserts=True,
)

# Chatbot instruction
MODEL_SYSTEM_MESSAGE = """You are a helpful chatbot. You are designed to be a companion to a user. 

You have a long term memory which keeps track of information you learn about the user over time.

Current Memory (may include updated memories from this conversation): 

{memory}"""

# Trustcall instruction
TRUSTCALL_INSTRUCTION = """Reflect on following interaction. 

Use the provided tools to retain any necessary memories about the user. 

Use parallel tool calling to handle updates and insertions simultaneously:"""

def call_model(state: MessagesState, config: RunnableConfig, store: BaseStore):

    """Load memories from the store and use them to personalize the chatbot's response."""
    
    # Get the user ID from the config
    user_id = config["configurable"]["user_id"]

    # Retrieve memory from the store
    namespace = ("memories", user_id)
    memories = store.search(namespace)

    # Format the memories for the system prompt
    info = "\n".join(f"- {mem.value['content']}" for mem in memories)
    system_msg = MODEL_SYSTEM_MESSAGE.format(memory=info)

    # Respond using memory as well as the chat history
    response = model.invoke([SystemMessage(content=system_msg)]+state["messages"])

    return {"messages": response}

def write_memory(state: MessagesState, config: RunnableConfig, store: BaseStore):

    """Reflect on the chat history and update the memory collection."""
    
    # Get the user ID from the config
    user_id = config["configurable"]["user_id"]

    # Define the namespace for the memories
    namespace = ("memories", user_id)

    # Retrieve the most recent memories for context
    existing_items = store.search(namespace)

    # Format the existing memories for the Trustcall extractor
    tool_name = "Memory"
    existing_memories = ([(existing_item.key, tool_name, existing_item.value)
                          for existing_item in existing_items]
                          if existing_items
                          else None
                        )

    # Merge the chat history and the instruction
    updated_messages=list(merge_message_runs(messages=[SystemMessage(content=TRUSTCALL_INSTRUCTION)] + state["messages"]))

    # Invoke the extractor
    result = trustcall_extractor.invoke({"messages": updated_messages, 
                                        "existing": existing_memories})

    # Save the memories from Trustcall to the store
    for r, rmeta in zip(result["responses"], result["response_metadata"]):
        store.put(namespace,
                  rmeta.get("json_doc_id", str(uuid.uuid4())),
                  r.model_dump(mode="json"),
            )

# Define the graph
builder = StateGraph(MessagesState)
builder.add_node("call_model", call_model)
builder.add_node("write_memory", write_memory)
builder.add_edge(START, "call_model")
builder.add_edge("call_model", "write_memory")
builder.add_edge("write_memory", END)

# Store for long-term (across-thread) memory
across_thread_memory = InMemoryStore()

# Checkpointer for short-term (within-thread) memory
within_thread_memory = MemorySaver()

# Compile the graph with the checkpointer fir and store
graph = builder.compile(checkpointer=within_thread_memory, store=across_thread_memory)

# View
display(Image(graph.get_graph(xray=1).draw_mermaid_png()))
```

```python
# We supply a thread ID for short-term (within-thread) memory
# We supply a user ID for long-term (across-thread) memory 
config = {"configurable": {"thread_id": "1", "user_id": "1"}}

# User input 
input_messages = [HumanMessage(content="Hi, my name is Lance")]

# Run the graph
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()
```

```python
# User input 
input_messages = [HumanMessage(content="I like to bike around San Francisco")]

# Run the graph
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()
```

```python
# Namespace for the memory to save
user_id = "1"
namespace = ("memories", user_id)
memories = across_thread_memory.search(namespace)
for m in memories:
    print(m.dict())
```

```python
# User input 
input_messages = [HumanMessage(content="I also enjoy going to bakeries")]

# Run the graph
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()
```

```python
# We supply a thread ID for short-term (within-thread) memory
# We supply a user ID for long-term (across-thread) memory 
config = {"configurable": {"thread_id": "2", "user_id": "1"}}

# User input 
input_messages = [HumanMessage(content="What bakeries do you recommend for me?")]

# Run the graph
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Estamos construyendo hacia nuestro agente con memoria. Hablamos del concepto de memoria a largo plazo, de usar el LangGraph Store para guardar memorias a largo plazo, y acabamos de mostrar cómo guardar memorias como un único perfil de objeto estructurado. Ahora extendamos esto un poco para hablar también de las **colecciones de memoria**. Recuerda que hablamos de perfiles y colecciones: el perfil es una representación única de, por ejemplo, un usuario que guardas como memoria; la colección es un conjunto de memorias distintas que puedes propagar y actualizar. Como antes, usaremos LangGraph y definimos nuestra clave de API de LangSmith.

Hablemos de los esquemas de colección. Los presentamos un poco antes, pero a veces queremos una colección flexible para almacenar información con el tiempo y permitir que crezca. Por ejemplo, volviendo a nuestro agente de ejemplo motivador, construiremos una aplicación o agente de lista de tareas y queremos que los elementos de la lista crezcan con el tiempo. Alternativamente, también queremos mantener un perfil de usuario, por ejemplo información sobre un usuario, que es una representación única; de eso hablamos antes: se mantiene y actualiza continuamente. Las colecciones son muy útiles en los casos en que queremos la adición abierta de nuevas memorias a lo largo del tiempo.

Consideremos un esquema simple para memorias: aquí hay un ejemplo; contiene solo algún contenido (`content`). Y una colección es simplemente una lista de objetos de memoria. Podemos usar `with_structured_output` para producir salidas que se ajusten a este esquema. Lo probamos: invocamos un modelo con salida estructurada, pasamos un mensaje y obtenemos dos objetos de memoria: uno es «Mi nombre es Lance» y el segundo «Me gusta pasear en bici». Ambos son modelos Pydantic, como vimos aquí. Podemos obtener uno de nuestra colección, volcarlo a un diccionario (lo vimos antes) y, por supuesto, guardar cada uno en el almacén. Algo interesante aquí: recuerda que antes guardábamos en el almacén espacio de nombres, clave y valor. Antes, cuando teníamos un perfil único como memoria, la clave era siempre la misma: sobrescribíamos cada vez. Ahora guardamos memorias distintas, así que queremos una colección de claves distintas, y en este caso cada una será un UUID único. Podemos usar `search` para obtenerlas todas por nuestro espacio de nombres e imprimirlas: el valor es simplemente el diccionario que almacenamos, con el espacio de nombres y algunos metadatos.

En cuanto a actualizar, también se aplica el mismo reto que vimos antes: cada memoria de nuestra colección podría tener un esquema complicado. Necesitamos la capacidad de actualizar cualquier memoria dada, aunque el esquema sea complicado; es el mismo reto que teníamos con un perfil único y que motivó el uso de Trustcall. Hablamos de Trustcall como una forma muy buena de generar esquemas complejos y de actualizarlos. La intuición detrás de Trustcall es el uso de parches JSON y validación para comprobar que el objeto extraído realmente cumple el esquema suministrado; si falla la validación, Trustcall intentará aplicar parches JSON a las incorrecciones y hará un bucle de parche y validación hasta que la validación pase. Lo que es realmente genial es que Trustcall también permite crear una lista o colección de memorias. Solo hay que proporcionar `enable_inserts`: así, Trustcall podrá actualizar elementos de una lista o añadir elementos nuevos a la lista, con esa flexibilidad. Como antes, creamos un `trustcall_extractor`, le proporcionamos el esquema `Memory` y marcamos `enable_inserts=True`. Lo lanzamos con una instrucción básica («extrae memorias») y una conversación como antes. Lo ejecutamos y miramos la salida: aquí hay una llamada a herramienta, que extrae una memoria que se ajusta a nuestro esquema, muy simple, solo un campo `content`; el objeto resultante es «bike ride» detallado. Los metadatos son la llamada a herramienta en este caso. También actualizo la conversación: añadí un poco más de detalle sobre lo que hice tras mi paseo: comí un cruasán, y además aporto una reflexión sobre lo que he estado pensando. Doy estas instrucciones actualizadas y mis memorias existentes (que se suministran como una tupla con un `id`, el nombre de la herramienta `Memory` y la memoria misma, por ejemplo como diccionario). Invocamos el extractor con la conversación actualizada y las memorias existentes. Se ejecuta y vemos ahora dos llamadas a herramienta distintas. Miramos las respuestas: una actualiza mi memoria inicial sobre el paseo en bici con información adicional sobre lo que hice, y además guarda que comí un cruasán en Tartine, y que estoy pensando en un viaje a Japón, como memoria independiente y separada. Lo interesante en los metadatos: enmendó la memoria inicial; ese `json_doc_id` identifica la memoria que esta llamada a herramienta modifica con nueva información, y crea una nueva memoria, indicada por esta otra llamada a herramienta. Así hay que pensarlo: ejecutas el extractor proporcionándole una lista de documentos existentes, y las llamadas a herramienta actualizarán los documentos existentes e insertarán documentos nuevos. Eso es todo, muy simple. Es genial para trabajar con esquemas de colección porque nos permite pasar una colección existente y, con llamadas a herramientas, actualizar elementos de la lista y añadir elementos nuevos. Todo hecho por nosotros.

Lo añado ahora a mi chatbot. Aquí está mi esquema de memoria, como definimos arriba; aquí nuestro `trustcall_extractor`, como definimos arriba; y esto es igual que vimos antes: tenemos instrucciones del chatbot que cargan las memorias existentes; ahora tendremos la instrucción de Trustcall, que coincidirá con lo que vimos antes (puedes modificar estas instrucciones, pero aquí las mantenemos bastante simples). Lo único distinto respecto a lo que vimos con el perfil es que llamo a `store.search` con el espacio de nombres para extraer todas mis memorias como lista y las formateo como corresponde, y las paso al prompt así. Es muy similar; la única diferencia menor es que antes usábamos `get` para extraer un único objeto de memoria, y ahora usamos `search` para obtener una lista. Del mismo modo, al escribir memorias simplemente invocamos nuestro extractor como vimos arriba: pasamos las memorias existentes, que obtenemos aquí del almacén. Las formateamos como tupla, como vimos arriba, con una clave, un nombre de herramienta y el diccionario mismo.

Aquí es donde la magia de Trustcall resulta útil. Recuerda que guardamos cada memoria en el espacio de nombres (aquí simplemente `memories` y `user_id`, sin cambios), pero cada memoria tiene alguna clave. Esa clave será simplemente un UUID si es una memoria nueva; pero si el extractor de Trustcall proporciona un ID de documento en los metadatos de la respuesta, sabemos que queremos actualizar una memoria existente, así que simplemente sobrescribimos según ese ID de documento. ¿Cómo se proporciona ese `json_doc_id`? Cuando damos a Trustcall las memorias existentes, le proporcionamos los ID aquí: ese ID es la clave. Recorrámoslo lógicamente. Si empezamos desde cero, usamos el extractor, no hay memorias en nuestro almacén, hacemos la extracción, cada memoria tiene un UUID definido aquí y la escribimos en el almacén. Luego, la segunda vez, obtenemos todas las memorias existentes, todas con un UUID único como clave, y se las damos a Trustcall como tuplas. Trustcall decide actualizar algunas memorias existentes y conserva el UUID de esa memoria. Si decide actualizar una memoria existente, ese UUID está presente en `json_doc_id` en los metadatos, y simplemente lo escribimos de vuelta en el almacén con el ID de documento correspondiente. Así actualizamos muy bien las memorias existentes en el LangGraph Store.

Creamos un grafo: es el mismo flujo que hemos visto. Lo lanzamos: «Hi, my name's Lance». La funcionalidad no parecerá muy distinta. «Me gusta pasear en bici por San Francisco». Miramos las memorias que hemos escrito: tiene una memoria «soy Lance» y otra «me gusta pasear en bici por San Francisco». Puedes ajustar mucho las reglas por las que escribe memorias, en el prompt de sistema y en el esquema, pero este es un ejemplo muy simple donde el esquema es solo el contenido y alguna información sobre la memoria. Continúo la conversación: bicicleta y panaderías. Creo un hilo nuevo, el mismo usuario: «¿Qué panaderías recomiendas?». Igual que antes, recomienda un montón de panaderías de San Francisco porque lo ha extraído de las memorias. Veámoslo un poco en Studio para explorar cómo son esas memorias guardadas en el almacén. Abrimos `chatbot_memory_collection`, interactúo y le doy algo que hice: se encarga de la escritura de memoria. «También fui en bici por Marin Headlands». Conversa conmigo normalmente y además hace esta escritura de memoria; veo que se llama al nodo de memoria (el `null` solo significa que el nodo no devuelve nada al usuario, y está bien). Abro un hilo nuevo y pregunto «¿qué panaderías sugerirías después de ir en bici?». Llama al modelo y sugiere un montón de panaderías de SF porque las tiene en memoria. Podemos mirar las memorias aquí y ahora vemos que, en lugar de un único perfil, hay una lista y cada memoria tiene información distinta sobre lo que hice. Se extrajeron al contexto para responder la pregunta; podemos abrir la ejecución en LangSmith y ver en esa llamada al modelo, en ChatOpenAI, que las memorias existentes se cargan aquí. Por eso puede condicionar la respuesta según mis preferencias individualizadas.

Estamos construyendo bien hacia nuestro agente con memoria. Hablamos inicialmente de conceptos generales de memoria, de usar un LangGraph Store con un chatbot simple, modificamos el chatbot con un esquema estructurado para un perfil de usuario y ahora lo modificamos para incluir un esquema para una colección de memorias. Podemos reunirlo todo en nuestro agente.

</details>

---

## L5 · Construye un agente con memoria a largo plazo

**Objetivos**
- Construir task_mAIstro con perfil, lista de tareas e instrucciones.

**Qué dice el vídeo**

Un agente que decide cuándo guardar memoria y en cuál de los tres tipos, usando un listener (spy) para informar de los cambios de Trustcall.

**Ideas clave**
- Cada llamada a herramienta necesita su `ToolMessage` de respuesta.

**Código del notebook**

```python
%%capture --no-stderr
%pip install -U langchain_openai langgraph trustcall langchain_core
```

```python
import os, getpass

def _set_env(var: str):
    # Check if the variable is set in the OS environment
    env_value = os.environ.get(var)
    if not env_value:
        # If not set, prompt the user for input
        env_value = getpass.getpass(f"{var}: ")
    
    # Set the environment variable for the current process
    os.environ[var] = env_value

_set_env("LANGSMITH_API_KEY")
os.environ["LANGSMITH_TRACING"] = "true"
os.environ["LANGSMITH_PROJECT"] = "langchain-academy"
```

```python
_set_env("OPENAI_API_KEY")
```

```python
from pydantic import BaseModel, Field

class Memory(BaseModel):
    content: str = Field(description="The main content of the memory. For example: User expressed interest in learning about French.")

class MemoryCollection(BaseModel):
    memories: list[Memory] = Field(description="A list of memories about the user.")
```

```python
from trustcall import create_extractor
from langchain_openai import ChatOpenAI

# Inspect the tool calls made by Trustcall
class Spy:
    def __init__(self):
        self.called_tools = []

    def __call__(self, run):
        # Collect information about the tool calls made by the extractor.
        q = [run]
        while q:
            r = q.pop()
            if r.child_runs:
                q.extend(r.child_runs)
            if r.run_type == "chat_model":
                self.called_tools.append(
                    r.outputs["generations"][0][0]["message"]["kwargs"]["tool_calls"]
                )

# Initialize the spy
spy = Spy()

# Initialize the model
model = ChatOpenAI(model="gpt-4o", temperature=0)

# Create the extractor
trustcall_extractor = create_extractor(
    model,
    tools=[Memory],
    tool_choice="Memory",
    enable_inserts=True,
)

# Add the spy as a listener
trustcall_extractor_see_all_tool_calls = trustcall_extractor.with_listeners(on_end=spy)
```

```python
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

# Instruction
instruction = """Extract memories from the following conversation:"""

# Conversation
conversation = [HumanMessage(content="Hi, I'm Lance."), 
                AIMessage(content="Nice to meet you, Lance."), 
                HumanMessage(content="This morning I had a nice bike ride in San Francisco.")]

# Invoke the extractor
result = trustcall_extractor.invoke({"messages": [SystemMessage(content=instruction)] + conversation})
```

```python
# Messages contain the tool calls
for m in result["messages"]:
    m.pretty_print()
```

```python
# Responses contain the memories that adhere to the schema
for m in result["responses"]: 
    print(m)
```

```python
# Metadata contains the tool call  
for m in result["response_metadata"]: 
    print(m)
```

```python
# Update the conversation
updated_conversation = [AIMessage(content="That's great, did you do after?"), 
                        HumanMessage(content="I went to Tartine and ate a croissant."),                        
                        AIMessage(content="What else is on your mind?"),
                        HumanMessage(content="I was thinking about my Japan, and going back this winter!"),]

# Update the instruction
system_msg = """Update existing memories and create new ones based on the following conversation:"""

# We'll save existing memories, giving them an ID, key (tool name), and value
tool_name = "Memory"
existing_memories = [(str(i), tool_name, memory.model_dump()) for i, memory in enumerate(result["responses"])] if result["responses"] else None
existing_memories
```

```python
# Invoke the extractor with our updated conversation and existing memories
result = trustcall_extractor_see_all_tool_calls.invoke({"messages": updated_conversation, 
                                                        "existing": existing_memories})
```

```python
# Metadata contains the tool call  
for m in result["response_metadata"]: 
    print(m)
```

```python
# Messages contain the tool calls
for m in result["messages"]:
    m.pretty_print()
```

```python
# Parsed responses
for m in result["responses"]:
    print(m)
```

```python
# Inspect the tool calls made by Trustcall
spy.called_tools
```

```python
def extract_tool_info(tool_calls, schema_name="Memory"):
    """Extract information from tool calls for both patches and new memories.
    
    Args:
        tool_calls: List of tool calls from the model
        schema_name: Name of the schema tool (e.g., "Memory", "ToDo", "Profile")
    """

    # Initialize list of changes
    changes = []
    
    for call_group in tool_calls:
        for call in call_group:
            if call['name'] == 'PatchDoc':
                changes.append({
                    'type': 'update',
                    'doc_id': call['args']['json_doc_id'],
                    'planned_edits': call['args']['planned_edits'],
                    'value': call['args']['patches'][0]['value']
                })
            elif call['name'] == schema_name:
                changes.append({
                    'type': 'new',
                    'value': call['args']
                })

    # Format results as a single string
    result_parts = []
    for change in changes:
        if change['type'] == 'update':
            result_parts.append(
                f"Document {change['doc_id']} updated:\n"
                f"Plan: {change['planned_edits']}\n"
                f"Added content: {change['value']}"
            )
        else:
            result_parts.append(
                f"New {schema_name} created:\n"
                f"Content: {change['value']}"
            )
    
    return "\n\n".join(result_parts)

# Inspect spy.called_tools to see exactly what happened during the extraction
schema_name = "Memory"
changes = extract_tool_info(spy.called_tools, schema_name)
print(changes)
```

```python
from typing import TypedDict, Literal

# Update memory tool
class UpdateMemory(TypedDict):
    """ Decision on what memory type to update """
    update_type: Literal['user', 'todo', 'instructions']
```

```python
_set_env("OPENAI_API_KEY")
```

```python
import uuid
from IPython.display import Image, display

from datetime import datetime
from trustcall import create_extractor
from typing import Optional
from pydantic import BaseModel, Field

from langchain_core.runnables import RunnableConfig
from langchain_core.messages import merge_message_runs, HumanMessage, SystemMessage

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, MessagesState, END, START
from langgraph.store.base import BaseStore
from langgraph.store.memory import InMemoryStore

from langchain_openai import ChatOpenAI

# Initialize the model
model = ChatOpenAI(model="gpt-4o", temperature=0)

# User profile schema
class Profile(BaseModel):
    """This is the profile of the user you are chatting with"""
    name: Optional[str] = Field(description="The user's name", default=None)
    location: Optional[str] = Field(description="The user's location", default=None)
    job: Optional[str] = Field(description="The user's job", default=None)
    connections: list[str] = Field(
        description="Personal connection of the user, such as family members, friends, or coworkers",
        default_factory=list
    )
    interests: list[str] = Field(
        description="Interests that the user has", 
        default_factory=list
    )

# ToDo schema
class ToDo(BaseModel):
    task: str = Field(description="The task to be completed.")
    time_to_complete: Optional[int] = Field(description="Estimated time to complete the task (minutes).")
    deadline: Optional[datetime] = Field(
        description="When the task needs to be completed by (if applicable)",
        default=None
    )
    solutions: list[str] = Field(
        description="List of specific, actionable solutions (e.g., specific ideas, service providers, or concrete options relevant to completing the task)",
        min_items=1,
        default_factory=list
    )
    status: Literal["not started", "in progress", "done", "archived"] = Field(
        description="Current status of the task",
        default="not started"
    )

# Create the Trustcall extractor for updating the user profile 
profile_extractor = create_extractor(
    model,
    tools=[Profile],
    tool_choice="Profile",
)

# Chatbot instruction for choosing what to update and what tools to call 
MODEL_SYSTEM_MESSAGE = """You are a helpful chatbot. 

You are designed to be a companion to a user, helping them keep track of their ToDo list.

You have a long term memory which keeps track of three things:
1. The user's profile (general information about them) 
2. The user's ToDo list
3. General instructions for updating the ToDo list

Here is the current User Profile (may be empty if no information has been collected yet):
<user_profile>
{user_profile}
</user_profile>

Here is the current ToDo List (may be empty if no tasks have been added yet):
<todo>
{todo}
</todo>

Here are the current user-specified preferences for updating the ToDo list (may be empty if no preferences have been specified yet):
<instructions>
{instructions}
</instructions>

Here are your instructions for reasoning about the user's messages:

1. Reason carefully about the user's messages as presented below. 

2. Decide whether any of the your long-term memory should be updated:
- If personal information was provided about the user, update the user's profile by calling UpdateMemory tool with type `user`
- If tasks are mentioned, update the ToDo list by calling UpdateMemory tool with type `todo`
- If the user has specified preferences for how to update the ToDo list, update the instructions by calling UpdateMemory tool with type `instructions`

3. Tell the user that you have updated your memory, if appropriate:
- Do not tell the user you have updated the user's profile
- Tell the user them when you update the todo list
- Do not tell the user that you have updated instructions

4. Err on the side of updating the todo list. No need to ask for explicit permission.

5. Respond naturally to user user after a tool call was made to save memories, or if no tool call was made."""

# Trustcall instruction
TRUSTCALL_INSTRUCTION = """Reflect on following interaction. 

Use the provided tools to retain any necessary memories about the user. 

Use parallel tool calling to handle updates and insertions simultaneously.

System Time: {time}"""

# Instructions for updating the ToDo list
CREATE_INSTRUCTIONS = """Reflect on the following interaction.

Based on this interaction, update your instructions for how to update ToDo list items. 

Use any feedback from the user to update how they like to have items added, etc.

Your current instructions are:

<current_instructions>
{current_instructions}
</current_instructions>"""

# Node definitions
def task_mAIstro(state: MessagesState, config: RunnableConfig, store: BaseStore):

    """Load memories from the store and use them to personalize the chatbot's response."""
    
    # Get the user ID from the config
    user_id = config["configurable"]["user_id"]

    # Retrieve profile memory from the store
    namespace = ("profile", user_id)
    memories = store.search(namespace)
    if memories:
        user_profile = memories[0].value
    else:
        user_profile = None

    # Retrieve task memory from the store
    namespace = ("todo", user_id)
    memories = store.search(namespace)
    todo = "\n".join(f"{mem.value}" for mem in memories)

    # Retrieve custom instructions
    namespace = ("instructions", user_id)
    memories = store.search(namespace)
    if memories:
        instructions = memories[0].value
    else:
        instructions = ""
    
    system_msg = MODEL_SYSTEM_MESSAGE.format(user_profile=user_profile, todo=todo, instructions=instructions)

    # Respond using memory as well as the chat history
    response = model.bind_tools([UpdateMemory], parallel_tool_calls=False).invoke([SystemMessage(content=system_msg)]+state["messages"])

    return {"messages": [response]}

def update_profile(state: MessagesState, config: RunnableConfig, store: BaseStore):

    """Reflect on the chat history and update the memory collection."""
    
    # Get the user ID from the config
    user_id = config["configurable"]["user_id"]

    # Define the namespace for the memories
    namespace = ("profile", user_id)

    # Retrieve the most recent memories for context
    existing_items = store.search(namespace)

    # Format the existing memories for the Trustcall extractor
    tool_name = "Profile"
    existing_memories = ([(existing_item.key, tool_name, existing_item.value)
                          for existing_item in existing_items]
                          if existing_items
                          else None
                        )

    # Merge the chat history and the instruction
    TRUSTCALL_INSTRUCTION_FORMATTED=TRUSTCALL_INSTRUCTION.format(time=datetime.now().isoformat())
    updated_messages=list(merge_message_runs(messages=[SystemMessage(content=TRUSTCALL_INSTRUCTION_FORMATTED)] + state["messages"][:-1]))

    # Invoke the extractor
    result = profile_extractor.invoke({"messages": updated_messages, 
                                         "existing": existing_memories})

    # Save the memories from Trustcall to the store
    for r, rmeta in zip(result["responses"], result["response_metadata"]):
        store.put(namespace,
                  rmeta.get("json_doc_id", str(uuid.uuid4())),
                  r.model_dump(mode="json"),
            )
    tool_calls = state['messages'][-1].tool_calls
    return {"messages": [{"role": "tool", "content": "updated profile", "tool_call_id":tool_calls[0]['id']}]}

def update_todos(state: MessagesState, config: RunnableConfig, store: BaseStore):

    """Reflect on the chat history and update the memory collection."""
    
    # Get the user ID from the config
    user_id = config["configurable"]["user_id"]

    # Define the namespace for the memories
    namespace = ("todo", user_id)

    # Retrieve the most recent memories for context
    existing_items = store.search(namespace)

    # Format the existing memories for the Trustcall extractor
    tool_name = "ToDo"
    existing_memories = ([(existing_item.key, tool_name, existing_item.value)
                          for existing_item in existing_items]
                          if existing_items
                          else None
                        )

    # Merge the chat history and the instruction
    TRUSTCALL_INSTRUCTION_FORMATTED=TRUSTCALL_INSTRUCTION.format(time=datetime.now().isoformat())
    updated_messages=list(merge_message_runs(messages=[SystemMessage(content=TRUSTCALL_INSTRUCTION_FORMATTED)] + state["messages"][:-1]))

    # Initialize the spy for visibility into the tool calls made by Trustcall
    spy = Spy()
    
    # Create the Trustcall extractor for updating the ToDo list 
    todo_extractor = create_extractor(
    model,
    tools=[ToDo],
    tool_choice=tool_name,
    enable_inserts=True
    ).with_listeners(on_end=spy)

    # Invoke the extractor
    result = todo_extractor.invoke({"messages": updated_messages, 
                                    "existing": existing_memories})

    # Save the memories from Trustcall to the store
    for r, rmeta in zip(result["responses"], result["response_metadata"]):
        store.put(namespace,
                  rmeta.get("json_doc_id", str(uuid.uuid4())),
                  r.model_dump(mode="json"),
            )
        
    # Respond to the tool call made in task_mAIstro, confirming the update
    tool_calls = state['messages'][-1].tool_calls

    # Extract the changes made by Trustcall and add the the ToolMessage returned to task_mAIstro
    todo_update_msg = extract_tool_info(spy.called_tools, tool_name)
    return {"messages": [{"role": "tool", "content": todo_update_msg, "tool_call_id":tool_calls[0]['id']}]}

def update_instructions(state: MessagesState, config: RunnableConfig, store: BaseStore):

    """Reflect on the chat history and update the memory collection."""
    
    # Get the user ID from the config
    user_id = config["configurable"]["user_id"]
    
    namespace = ("instructions", user_id)

    existing_memory = store.get(namespace, "user_instructions")
        
    # Format the memory in the system prompt
    system_msg = CREATE_INSTRUCTIONS.format(current_instructions=existing_memory.value if existing_memory else None)
    new_memory = model.invoke([SystemMessage(content=system_msg)]+state['messages'][:-1] + [HumanMessage(content="Please update the instructions based on the conversation")])

    # Overwrite the existing memory in the store 
    key = "user_instructions"
    store.put(namespace, key, {"memory": new_memory.content})
    tool_calls = state['messages'][-1].tool_calls
    return {"messages": [{"role": "tool", "content": "updated instructions", "tool_call_id":tool_calls[0]['id']}]}

# Conditional edge
def route_message(state: MessagesState, config: RunnableConfig, store: BaseStore) -> Literal[END, "update_todos", "update_instructions", "update_profile"]:

    """Reflect on the memories and chat history to decide whether to update the memory collection."""
    message = state['messages'][-1]
    if len(message.tool_calls) ==0:
        return END
    else:
        tool_call = message.tool_calls[0]
        if tool_call['args']['update_type'] == "user":
            return "update_profile"
        elif tool_call['args']['update_type'] == "todo":
            return "update_todos"
        elif tool_call['args']['update_type'] == "instructions":
            return "update_instructions"
        else:
            raise ValueError

# Create the graph + all nodes
builder = StateGraph(MessagesState)

# Define the flow of the memory extraction process
builder.add_node(task_mAIstro)
builder.add_node(update_todos)
builder.add_node(update_profile)
builder.add_node(update_instructions)
builder.add_edge(START, "task_mAIstro")
builder.add_conditional_edges("task_mAIstro", route_message)
builder.add_edge("update_todos", "task_mAIstro")
builder.add_edge("update_profile", "task_mAIstro")
builder.add_edge("update_instructions", "task_mAIstro")

# Store for long-term (across-thread) memory
across_thread_memory = InMemoryStore()

# Checkpointer for short-term (within-thread) memory
within_thread_memory = MemorySaver()

# We compile the graph with the checkpointer and store
graph = builder.compile(checkpointer=within_thread_memory, store=across_thread_memory)

# View
display(Image(graph.get_graph(xray=1).draw_mermaid_png()))
```

```python
# We supply a thread ID for short-term (within-thread) memory
# We supply a user ID for long-term (across-thread) memory 
config = {"configurable": {"thread_id": "1", "user_id": "Lance"}}

# User input to create a profile memory
input_messages = [HumanMessage(content="My name is Lance. I live in SF with my wife. I have a 1 year old daughter.")]

# Run the graph
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()
```

```python
# User input for a ToDo
input_messages = [HumanMessage(content="My wife asked me to book swim lessons for the baby.")]

# Run the graph
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()
```

```python
# User input to update instructions for creating ToDos
input_messages = [HumanMessage(content="When creating or updating ToDo items, include specific local businesses / vendors.")]

# Run the graph
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()
```

```python
# Check for updated instructions
user_id = "Lance"

# Search 
for memory in across_thread_memory.search(("instructions", user_id)):
    print(memory.value)
```

```python
# User input for a ToDo
input_messages = [HumanMessage(content="I need to fix the jammed electric Yale lock on the door.")]

# Run the graph
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()
```

```python
# Namespace for the memory to save
user_id = "Lance"

# Search 
for memory in across_thread_memory.search(("todo", user_id)):
    print(memory.value)
```

```python
# User input to update an existing ToDo
input_messages = [HumanMessage(content="For the swim lessons, I need to get that done by end of November.")]

# Run the graph
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()
```

```python
# User input for a ToDo
input_messages = [HumanMessage(content="Need to call back City Toyota to schedule car service.")]

# Run the graph
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()
```

```python
# Namespace for the memory to save
user_id = "Lance"

# Search 
for memory in across_thread_memory.search(("todo", user_id)):
    print(memory.value)
```

```python
# We supply a thread ID for short-term (within-thread) memory
# We supply a user ID for long-term (across-thread) memory 
config = {"configurable": {"thread_id": "2", "user_id": "Lance"}}

# Chat with the chatbot
input_messages = [HumanMessage(content="I have 30 minutes, what tasks can I get done?")]

# Run the graph
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()
```

```python
# Chat with the chatbot
input_messages = [HumanMessage(content="Yes, give me some options to call for swim lessons.")]

# Run the graph
for chunk in graph.stream({"messages": input_messages}, config, stream_mode="values"):
    chunk["messages"][-1].pretty_print()
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Hemos construido un chatbot simple que guarda memorias semánticas en un perfil de usuario o en una colección, y hemos presentado Trustcall como forma de actualizar cualquiera de los dos esquemas. Ahora quiero juntar estas ideas para construir un agente con memoria a largo plazo. Nuestro agente, que presentamos brevemente al inicio de este módulo, se llama **task_mAIstro**. De hecho lo uso para gestionar mi propia lista de tareas.

Hablemos de las diferencias entre este agente y los chatbots anteriores. Los chatbots anteriores siempre reflexionaban sobre la conversación y guardaban memorias. Task_mAIstro **decide cuándo** guardar memorias, y eso lo convierte en un agente frente al chatbot que siempre sigue el mismo flujo de control: tiene la capacidad de tomar decisiones que dictan el flujo de control de la aplicación. Además, los chatbots guardaban en un perfil o en una colección según la variante. Task_mAIstro puede guardar en varios tipos de memoria: en un perfil para recoger información del usuario y en una colección de tareas (ToDo). Y además de la memoria semántica, puede guardar **memoria procedimental**: instrucciones, dadas por el usuario, sobre cómo crear las tareas.

Entremos en el código. Primero usamos LangSmith como antes. Antes de ver el agente, algo importante. Hemos usado mucho Trustcall, una gran forma de crear y actualizar esquemas JSON. ¿Y si queremos más visibilidad sobre los cambios concretos que hace Trustcall? Hablamos de que Trustcall usa parches JSON para actualizar una memoria; pero ¿y si quiero saber con precisión el parche que añadió? Esto es muy útil en nuestro agente porque queremos que nos informe cuando se hace una actualización: «esta es la actualización precisa que hice en la memoria». Para ello hay que ver cómo obtener visibilidad de las actualizaciones de Trustcall. Al principio es mayormente repaso: creo un esquema de memoria y una lista, que es una colección de memorias. Lo único nuevo: creo un **listener** para el extractor de Trustcall. Es algo que proporciona LangChain: `with_listeners`, al que pasas, por ejemplo, una clase que vamos a definir. La intuición clave es que `trustcall_extractor` es un objeto *runnable* de LangChain, lo que significa que podemos añadirle un listener y obtener las *runs* (los pasos de la ejecución del extractor), pescarlas y procesarlas. En particular, podemos obtener cada vez que Trustcall hace una llamada a herramienta. Como dijimos, Trustcall hace todas sus actualizaciones JSON mediante llamada a herramientas, así que es una forma limpia de extraer con precisión qué hace. Solo necesito crear la clase `Spy` (totalmente personalizable), inicializarla, inicializar el modelo, crear el extractor de Trustcall como antes y añadirle `with_listeners(spy)`.

Ejecutemos Trustcall como antes: paso una instrucción y una conversación (aquí no uso el listener, es el `trustcall_extractor` normal); veo las llamadas a herramientas, las respuestas y los metadatos. Actualizo la conversación y formateo la memoria existente como antes: «Lance tuvo un buen paseo en bici en San Francisco esta mañana». Ahora llamo a nuestro extractor con listener. En los metadatos de respuesta vemos dos cosas: el documento inicial que pasamos, `json_doc_id` 0, fue editado, y además se creó una memoria nueva. Es lo que nos dicen los metadatos: cuando aparece `json_doc_id`, indica que hizo una edición sobre una memoria existente. Y vemos que las llamadas a herramientas se parsean a las respuestas finales. Pero si queremos ver bajo el capó todas las ediciones que hizo Trustcall para producir esa memoria editada, usamos `spy.called_tools`. Ahí vemos la herramienta **PatchDoc**: es una herramienta interna de Trustcall, no un esquema nuestro, y nos dice las ediciones planeadas (`planned_edits`) para esa memoria concreta. Esto será muy útil en el agente porque da visibilidad de qué cambios hace Trustcall en registros o documentos existentes; en nuestro caso, tareas. Podemos escribir una pequeña función para formatearlo de forma agradable, llamarla sobre `spy.called_tools` y el nombre del esquema, y obtenemos una cadena que dice: «planeó actualizar este documento con estos cambios; este es el contenido añadido; y además creó una memoria nueva». Es una representación textual de lo que se hizo para crear o actualizar memorias, directamente desde Trustcall, lo cual es muy útil al construir el agente: le comunicamos «esto es lo que hizo Trustcall», y el agente puede responder al humano con algo sensato basado en cambios reales.

Ahora construyamos el agente. Task_mAIstro tendrá acceso a **tres tipos de memoria**: un perfil del usuario, una colección de tareas, e instrucciones sobre cómo crear tareas. Para obligar al agente a decidir entre los tres tipos, uso un buen truco: creo una **herramienta de memoria**, un `TypedDict` que devuelve uno de tres tipos. El agente llamará a esta herramienta cuando quiera actualizar memoria y nos devolverá una de las tres opciones. Es un truco muy bueno para forzar una decisión y un esquema de salida concreto de un agente.

Planteemos la lógica. Hemos hecho cosas muy parecidas con los chatbots. Primero definimos esquemas: un perfil de usuario con varios campos (totalmente personalizable): nombre, ubicación, trabajo, conexiones, intereses; y nuestro esquema de colección, que será una lista de tareas con: tarea, tiempo para completarla, fecha límite, soluciones y estado. Todo esto es personalizable; son simplemente los esquemas que a mí me gusta usar cuando construí este agente para mí.

El flujo: el usuario da una entrada y va al nodo **task_mAIstro**, el componente lógico central, con un modelo que tiene enlazada la herramienta de memoria y decide, según la entrada, hacer una de cuatro cosas: (1) actualizar la lista de tareas, (2) actualizar instrucciones, (3) actualizar el perfil, o (4) responder directamente. Usa llamada a herramientas para devolver una salida estructurada que enruta a uno de los tres nodos; si no hay llamada a herramienta, responde directo y va a `END`.

Veamos el nodo en detalle: es muy parecido a lo anterior. Traemos el estado, la configuración y el almacén; obtenemos el `user_id`. Tenemos varios tipos de memoria pero no es problema: están en espacios de nombres ligeramente distintos en el almacén (`user_id` + profile, todos, instructions). Para cada tipo extraemos las memorias existentes y las formateamos (si hay perfil, el perfil; si hay tareas, se formatean; si hay instrucciones, se extraen). Tomamos el mensaje de sistema del modelo y lo formateamos con el perfil, las tareas y las instrucciones. Este mensaje, definido arriba, puedes leerlo en detalle por tu cuenta; la intuición: «aquí está el perfil actual del usuario, la lista de tareas actual y las instrucciones actuales», y le informas de los tipos de memoria a largo plazo que mantiene: perfil, tareas e instrucciones generales. Luego le instruyes sobre la llamada a herramientas: mira la interacción, decide si quieres actualizar tu memoria a largo plazo y, si es información personal, llama a la herramienta `UpdateMemory` con `user`; si son tareas, con `todo`; si son instrucciones generales, con `instructions`. También hay instrucciones simples sobre qué comunicar al usuario: no le digas que actualizaste el perfil; sí dile si actualizaste las tareas; no le digas si actualizaste instrucciones. Todo personalizable; así me gusta a mí: ante la duda, actualiza la lista y responde con naturalidad tras hacer la llamada a la herramienta. Simple. Enlazamos la herramienta `UpdateMemory` al modelo, lo invocamos con el prompt y los mensajes del estado y respondemos. Tras responder podemos ir a varios sitios: `END`, `update_todos`, `update_instructions`, `update_profile`. Eso lo hace la **arista condicional** `route_message`: empezamos, vamos a task_mAIstro y de ahí a `route_message`. Es muy simple: miramos el último mensaje del modelo, si es una llamada a herramienta extraemos el argumento (`user`, `todo` o `instructions`, según el tipo de memoria que el agente quiere actualizar) y enrutamos al nodo correspondiente.

Veamos los nodos. **update_profile**: obtenemos el `user_id`, el espacio de nombres, los elementos existentes del almacén para el perfil, formateamos el perfil actual e invocamos el `profile_extractor` de Trustcall con nuestros mensajes y el perfil existente; guardamos las actualizaciones del perfil en el almacén. Un punto sutil pero importante: devolvemos un **mensaje de herramienta (ToolMessage)** al agente indicando que su llamada a herramienta original para actualizar el perfil se ha hecho. Es algo muy importante en la llamada a herramientas: cuando un modelo de chat hace una llamada a herramienta espera un mensaje de herramienta de vuelta que verifique que realmente se ejecutó. Al construir estos grafos de agente es crucial que, cada vez que el agente hace una llamada a herramienta, respondamos con el `ToolMessage` correspondiente diciendo «sí, esa llamada se realizó». Ese punto motiva también lo que dijimos sobre el *spy*.

**update_todos**: el perfil suele ser un único documento (puedes hacerlo de varios documentos cambiando el extractor de Trustcall, activando el flag de inserciones; ahora solo aplica parches JSON a un perfil). Con las tareas hacemos actualizaciones sobre una colección, así que la complejidad aumenta un poco. El inicio del flujo es igual: obtener el ID de usuario, el espacio de nombres, los elementos existentes y formatearlos. Es prácticamente el mismo prompt. Lo distinto: definimos de nuevo el spy, lo inicializamos y creamos el extractor con el spy como listener; pasamos la herramienta `ToDo` (el nombre de la herramienta es `ToDo`) y habilitamos inserciones (`enable_inserts`) en la lista. Ejecutamos el extractor como antes con los mensajes y las memorias existentes, y guardamos todo en el almacén. Aquí viene el truco: tomamos la llamada a herramienta inicial y la función que definimos, `extract_tool_info`, y la llamamos con `spy.called_tools`. Vuelca toda la información sobre lo que hizo Trustcall (parcheo, actualización de memorias o tareas, creación de tareas nuevas) en un buen mensaje de actualización de herramienta que devolvemos al agente. Este es el punto clave y por eso me tomé la molestia de presentarlo al principio: cuando devuelves al agente las actualizaciones específicas hechas por Trustcall, el agente da una respuesta mucho más sensata al humano («he hecho estas actualizaciones precisas en estas tareas»). Cierra el círculo entre lo que Trustcall hace bajo el capó en la gestión de memoria y lo que el agente comunica al usuario.

Por último **update_instructions**: la memoria procedimental, que permite al usuario especificar al agente cómo quiere que se guarden las tareas. Como antes, obtenemos el ID de usuario y el espacio de nombres, y las instrucciones existentes (espacio de nombres `instructions`, clave `user_instructions`). Las pasamos al prompt de sistema formateadas, invocamos el modelo con el prompt de sistema y el historial actual, generamos las nuevas instrucciones y las guardamos bajo la misma clave `user_instructions`. De nuevo devolvemos una llamada a herramienta indicando que las instrucciones se actualizaron. El router ya lo cubrimos. Esto perfila el flujo general de task_mAIstro.

Veámoslo en acción. Paso un `thread_id` para la memoria a corto plazo y mi `user_id` para la memoria entre hilos (largo plazo). Entrada: «Me llamo Lance. Vivo en SF con mi mujer. Tengo una hija de 1 año». Rápido: vemos las llamadas a herramienta al perfil de usuario, el perfil se actualiza, y no se devuelve nada al usuario sobre cómo se actualizó. Ahora una tarea: «mi mujer me pidió que reserve clases de natación para el bebé». Llama a la herramienta ToDo, correcto, y este mensaje de herramienta que mencioné viene directamente de Trustcall: sabemos con precisión qué hizo y lo anotamos como «se crea una nueva tarea», y el modelo responde bien: «he añadido una nueva tarea a tu lista». Ahora actualizo instrucciones: «al crear o actualizar la lista de tareas, incluye negocios específicos o locales». Se llama a la herramienta de instrucciones y el modelo responde. Busco qué tengo en memoria: en instrucciones están las instrucciones que acabo de dar. Le doy una tarea nueva y obtenemos una descripción muy detallada de lo que Trustcall hizo: creó una tarea nueva y actualizó la anterior con negocios locales; incluye la escuela de natación La Petite Baleen, que es justo la escuela que estaba mirando. Me da una buena respuesta de lo añadido. Compruebo la lista en memoria: tengo dos tareas (reservar las clases de natación y arreglar la cerradura de la puerta) y puedo decir: «lo de las clases de natación tiene que estar hecho a finales de noviembre».

Veamos la traza para reforzarlo. Aquí está mi entrada más reciente y todo el historial. Paso a paso: task_mAIstro recibió la entrada; en la llamada al modelo de chat vemos enlazada la herramienta `UpdateMemory`, y en LangSmith se ve cuándo se llama una herramienta por esta marca *called*; bajando vemos que se llamó y devuelve `todo`: el modelo miró la entrada y decidió actualizar la lista de tareas. Enruta a `update_todos`; dentro está la llamada a Trustcall; en la llamada a ChatOpenAI dentro de Trustcall vemos que llama a la herramienta **PatchDoc**, la que mencionamos al hablar del spy, y vemos las ediciones planeadas sobre la tarea existente: decide añadir una fecha límite. Es genial porque puedes trabajar de la mano con LangSmith para ver lo que ocurre bajo el capó en tu aplicación de lista de tareas. Puedo seguir añadiendo tareas y comprobando la memoria. También puedo crear un hilo nuevo (nueva conversación, mismo `user_id`) y preguntar de forma abierta: «Tengo 30 minutos. ¿Qué tarea puedo hacer?» y me da sugerencias según el tiempo estimado; puedo seguir conversando. En este caso responde directamente, sin llamadas a herramienta.

De vuelta en Studio, te muestro un ejemplo de uso real de mi app task_mAIstro. En la pestaña de memoria vemos `default-user`, que soy yo: cuando abro LangGraph Studio y no especifico `user_id` en el campo configurable, usa `default-user` por comodidad. Ahí hay un montón de tareas mías. Puedo preguntar de forma abierta, mira mis tareas, actualizarlas en lenguaje natural, añadir nuevas, salir de la app y volver más tarde: mis memorias se guardan localmente. Puedo preguntar «¿qué tengo que hacer hoy o mañana?» o «¿hay algo que necesito hacer sí o sí mañana?» y el agente mira lo que vence próximamente y me da respuestas razonables. Es un caso de uso popular, la gestión de tareas, muy mejorado por la memoria a largo plazo: quiero un agente que recuerde lo que tengo que hacer durante largos periodos y me ayude a seguirlo con una buena interfaz en lenguaje natural.

La clave es que puedes tomar esto y modificarlo como quieras: cambiar los esquemas de las tareas o del perfil, y usar estos principios para construir otras aplicaciones centradas en memoria. Esta app es solo una de las muchas cosas que puedes construir combinando el poder de los agentes y la memoria a largo plazo. Espero que sea un buen punto de partida para sentar las bases y que te diviertas construyendo aplicaciones centradas en la memoria.

</details>

---

## Archivos de Studio del módulo 5

- `module-5/studio/configuration.py`

- `module-5/studio/langgraph.json`

- `module-5/studio/memory_agent.py`

- `module-5/studio/memory_store.py`

- `module-5/studio/memoryschema_collection.py`

- `module-5/studio/memoryschema_profile.py`

- `module-5/studio/requirements.txt`

---

## Resumen

| Lección | Idea central |
|---|---|
| L1 | Perfil frente a colección. |
| L2 | El Store comparte memoria entre hilos. |
| L3 | Trustcall evita regenerar el esquema completo. |
| L4 | La clave de cada memoria es un UUID. |
| L5 | Cada llamada a herramienta necesita su `ToolMessage` de respuesta. |

## Checklist

- [ ] L1 — Memoria a corto vs. largo plazo
- [ ] L2 — LangGraph Store
- [ ] L3 — Memory Schema + Profile
- [ ] L4 — Memory Schema + Collection
- [ ] L5 — Construye un agente con memoria a largo plazo

## Siguiente

Módulo 6 · Despliegue.

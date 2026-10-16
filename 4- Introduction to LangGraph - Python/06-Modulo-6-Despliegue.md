# Módulo 6 · Despliegue

> **Curso:** Introduction to LangGraph - Python (LangChain Academy)
> **Fuentes:** vídeos, notebooks del repositorio `langchain-ai/langchain-academy` (carpeta `module-6/`), transcripciones oficiales (`Course-Transcripts.txt`) y página del curso (https://academy.langchain.com/courses/take/intro-to-langgraph).
> **Nota de fidelidad:** el código es el de los notebooks del repositorio, **sin modificar**. Los resúmenes salen de los vídeos y notebooks; las transcripciones están traducidas al español. Si algo no estaba disponible (p. ej. vídeos de introducción sin transcripción) se indica expresamente.

## Introducción

Conceptos de LangGraph Platform, creación y conexión a un despliegue, double texting y assistants. Al final del módulo hay una encuesta de feedback del curso.

## Índice

| Lección | Tema | Notebook |
|---|---|---|
| L1 | Conceptos de despliegue | — |
| L2 | Creación de un despliegue | `module-6/creating.ipynb` |
| L3 | Conexión a un despliegue | `module-6/connecting.ipynb` |
| L4 | Double texting | `module-6/double-texting.ipynb` |
| L5 | Assistants | `module-6/assistant.ipynb` |

---

## L1 · Conceptos de despliegue

**Objetivos**
- Conocer los componentes de LangGraph Platform y las opciones de despliegue.

**Qué dice el vídeo**

Servidor con workers HTTP y de cola, Redis, Postgres, clientes y opciones: Self-Hosted Lite, Cloud, BYOC y Self-Hosted.

**Ideas clave**
- Redis para streaming/cancelación; Postgres para memoria y cola de tareas.

_Esta lección no tiene notebook propio._

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Bienvenido al módulo seis de LangChain Academy. En los módulos anteriores construimos varios grafos interesantes que muestran las capacidades de LangGraph; por ejemplo, un asistente de investigación en el módulo cuatro y task_mAIstro en el módulo cinco, que muestra la memoria a largo plazo. Quizá te preguntes cómo podrías desplegar cualquiera de esos grafos, es decir, servirlo a usuarios, construir un front-end para ellos. ¿Hay otras cosas que quieras hacer en un despliegue práctico de tu grafo?

En este módulo mostraremos cómo hacerlo todo desde cero. Como adelanto: veremos cómo construir un despliegue a partir de cualquier grafo con la **CLI de LangGraph**; distintas formas de conectarse al despliegue; y todas las capacidades que obtienes con él, incluido lo que ya vimos (streaming, human-in-the-loop) y capacidades nuevas como los **assistants** y el manejo de interacciones complejas de usuario como el **double texting**.

Al final del módulo tendrás una versión desplegada de la app task_mAIstro, que podrías conectar a un front-end y servir a usuarios con distintas versiones configurables de asistente. Por ejemplo, mostraremos un asistente de trabajo para tareas laborales y un asistente personal para tareas personales, configurados de forma distinta pero almacenados en el mismo despliegue.

Empecemos con los fundamentos conceptuales para construir despliegues con **LangGraph Platform**. Como hemos visto, LangGraph es una biblioteca para construir agentes controlables (task_mAIstro, el asistente de investigación). LangGraph Platform es una forma de desplegar estos agentes a producción de manera muy fluida. ¿Qué obtienes? Puedes llevar a producción todas las funcionalidades de LangGraph de las que hablamos: streaming, checkpoints como memoria a corto plazo, human-in-the-loop y, más recientemente, la memoria a largo plazo del módulo cinco. Pero además obtienes cosas nuevas de productivización: **programación de agentes** (por ejemplo, trabajos CRON si quieres que tu agente se ejecute según un horario); **ejecuciones en segundo plano** y programación de tareas para agentes de larga duración (lanzas un agente y te vas); soporte para retos prácticos de producción como el **double texting** (el usuario envía una petición y manda otra antes de que termine la anterior; hay muchas formas de manejarlo); y **configuraciones**: es muy común querer distintas versiones de un agente en distintos escenarios, y LangGraph Platform ofrece muy buen soporte para configuración y versionado de agentes.

Hablemos de los componentes. Tienes un grafo: construimos muchos en los distintos módulos (en los directorios `studio` ves `graph.py`, un script de Python que especifica la estructura del grafo). Usamos la **CLI de LangGraph** para convertir ese grafo en un despliegue, con el que se puede interactuar de varias formas. Hay varios clientes: SDK de Python y JavaScript, la abstracción **RemoteGraph** dentro de LangGraph, e interacción por HTTP. También hay herramientas de desarrollo, como LangGraph Studio, con el que hemos trabajado bastante, otra forma de interactuar con los despliegues.

Los componentes. Primero la CLI: construye una imagen Docker con el código para ejecutar un servidor, tu grafo y cualquier dependencia. ¿Qué ocurre al construir un despliegue? El **servidor** se compone de dos tipos de *workers*: un **worker HTTP**, que gestiona toda la comunicación con el cliente, y un **worker de cola** (*queue worker*), que es el que realmente ejecuta tu grafo. ¿Cómo se comunican? Con **Redis**, que permite la comunicación entre workers y habilita casos de uso importantes: el streaming y la cancelación de ejecuciones, principalmente. Además está **Postgres**, una base de datos que soporta la memoria a corto y largo plazo y almacena una cola de tareas. El recorrido: un cliente emite una petición para ejecutar un *run*; el worker HTTP la recibe y escribe un ID de run en Postgres; los workers de cola consultan (*poll*) Postgres en busca de nuevos runs, los ejecutan y publican las actualizaciones del run en Redis; el worker HTTP se suscribe al tema del run asociado en Redis, recibe las actualizaciones y las transmite (*stream*) de vuelta al cliente. Eso da una idea de cómo trabajan las bases de datos con el servidor para gestionar la ejecución de los runs y devolver actualizaciones al cliente.

Tenemos buenas herramientas de desarrollo. Una es LangGraph Studio; has trabajado con él bastante, sobre todo con la app de escritorio. También está disponible en la nube, de lo que hablaremos al final como medio de despliegue. Es una visualización de Studio, aquí mostrando task_mAIstro: un entorno de desarrollo muy bueno para inspeccionar visualmente, depurar y ejecutar tus grafos. De los clientes hablamos menos: hay clientes para la API del servidor LangGraph en Python y JavaScript, muy útiles, y la abstracción RemoteGraph para trabajar con grafos desplegados dentro de la biblioteca LangGraph. La diferencia: si ya estás en LangGraph y quieres, por ejemplo, tomar un grafo desplegado y crear un subgrafo a partir de él en un grafo nuevo, usas RemoteGraph; si solo quieres interactuar con el grafo, usas los SDK.

¿Cómo empezar con el despliegue? Está **Self-Hosted Lite**, gratuito, limitado a hasta 1 millón de nodos ejecutados al año y con algunas funciones ausentes, pero muy fácil de empezar: solo descargas la CLI. Y hay opciones de producción: **LangGraph Cloud**, gestionado por nosotros en nuestra infraestructura, lo más fácil de incorporar; **BYOC** (*bring your own cloud*), gestionado para ti pero en tu infraestructura (por ejemplo, si quieres privacidad de datos pero un servicio gestionado); y **Self-Hosted**, gestionado por ti en tu infraestructura, que da control total. Esas son las opciones de productivización disponibles con LangGraph Platform.

</details>

---

## L2 · Creación de un despliegue

**Objetivos**
- Construir la imagen con `langgraph build` y lanzar con Docker Compose.

**Qué dice el vídeo**

Dos comandos: `langgraph build -t my-image` y `docker compose up`.

**Ideas clave**
- Se necesitan `langgraph.json`, el código y `requirements.txt`.

**Código del notebook**

```python
%%capture --no-stderr
%pip install -U langgraph-cli
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Ahora vamos a hablar de construir un despliegue. Primero un adelanto rápido para mostrar lo fácil que es, y luego vuelvo y lo recorro todo con detalle. Para construir un despliegue solo hay que hacer dos cosas. En el módulo seis, en el directorio `deployment`, está todo lo necesario. Ejecutamos `langgraph build -t my-image` para construir una imagen Docker del servidor de LangGraph que ejecuta tu código. Una vez construida la imagen, creas tu propio Docker Compose a partir del ejemplo y simplemente ejecutas `docker compose up` para lanzar el despliegue. Y ahí está: tenemos un despliegue corriendo localmente con **tres contenedores**: el servidor (construido a partir de la imagen que acabamos de crear), Postgres y Redis, como vimos en la lección anterior. Son solo dos comandos.

Pasemos a la práctica: creemos un despliegue para la app task_mAIstro del módulo cinco, la que uso para gestionar la lista de tareas con memoria a largo plazo.

Primero, al crear un despliegue se necesita una estructura de código concreta. En particular, un archivo **`langgraph.json`** (el archivo de configuración de la API), tu código, un `requirements.txt` y, opcionalmente, variables de entorno mediante un archivo `.env` o `docker-compose` (hablaremos de ello después). Lo clave: necesitas `langgraph.json`, tu código que especifica tu grafo y las dependencias; `requirements.txt` se puede personalizar como quieras.

Veámoslo en el repo de LangChain Academy, módulo seis, carpeta `deployment`: ya tiene todo el código necesario. `task_maistro.py` es nuestro grafo, el mismo del módulo anterior. Miremos el archivo de configuración `langgraph.json`; ya lo hemos usado con Studio. ¿Por qué? Porque la CLI lo necesita para crear un despliegue, y cuando usamos LangGraph Studio la CLI se ejecutaba por debajo para crear un despliegue local: usábamos la CLI sin saberlo. Especifica los grafos con los que trabajar: aquí lo llamamos `task_maistro`, apunta a nuestro código y al nombre del grafo compilado final en `task_maistro.py`. Podemos especificar dependencias adicionales y la versión de Python; esto construirá una imagen Docker mediante la CLI, y puedes aportar `dockerfile_lines` si quieres personalizar más el proceso. `requirements.txt` especifica las bibliotecas que usaremos, totalmente personalizable.

Con los archivos necesarios, usamos la CLI de LangGraph para construir una imagen Docker del servidor de LangGraph. Empaquetará nuestro grafo (`task_maistro.py`) y todas las dependencias en una imagen Docker, que es una plantilla para construir un contenedor Docker con todo el código y dependencias necesarias para ejecutar la aplicación. Asegúrate de tener Docker instalado (si has usado LangGraph Studio ya lo tienes, porque Studio lo usa; si no, sigue el enlace del notebook). Ejecutamos `langgraph build -t my-image` (puedes llamar a la imagen como quieras) desde la carpeta `deployment`. Termina: imagen construida.

Una vez que tenemos la imagen, recuerda que es solo el componente del servidor; el despliegue también tiene Redis y Postgres. Si ya tienes Redis y Postgres corriendo, puedes usar simplemente `docker run` para crear un contenedor del servidor LangGraph por sí solo y pasarle las URI de Redis y Postgres. Esa es una opción. Si no los tienes, usa el archivo `docker-compose.yml` que proporcionamos para crear tres contenedores separados con los servicios definidos. Mira `docker-compose-example.yml` y solo modifica el nombre de la imagen por el que hayas creado (en mi caso `my-image`) y añade tu `OPENAI_API_KEY` y tu `LANGSMITH_API_KEY`. Eso es todo lo que necesitas. Con tu `docker-compose.yml` creado a partir del ejemplo y la imagen construida, ejecuta `docker compose up` para lanzar el despliegue con los tres contenedores: servidor, Redis y Postgres. Y ya está. En la siguiente lección trabajaremos con nuestro despliegue.

</details>

---

## L3 · Conexión a un despliegue

**Objetivos**
- Usar el SDK y RemoteGraph; runs, hilos, human-in-the-loop y Store.

**Qué dice el vídeo**

Runs en segundo plano y bloqueantes, streaming de tokens, estado e historial de hilos, bifurcación y Store.

**Ideas clave**
- Los runs sin estado no guardan nada en un hilo.

**Código del notebook**

```python
%%capture --no-stderr
%pip install -U langgraph_sdk
```

```python
from langgraph_sdk import get_client

# Connect via SDK
url_for_cli_deployment = "http://localhost:8123"
client = get_client(url=url_for_cli_deployment)
```

```python
%%capture --no-stderr
%pip install -U langchain_openai langgraph langchain_core
```

```python
from langgraph.pregel.remote import RemoteGraph
from langchain_core.messages import convert_to_messages
from langchain_core.messages import HumanMessage, SystemMessage

# Connect via remote graph
url = "http://localhost:8123"
graph_name = "task_maistro" 
remote_graph = RemoteGraph(graph_name, url=url)
```

```python
# Create a thread
thread = await client.threads.create()
thread
```

```python
# Check any existing runs on a thread
thread = await client.threads.create()
runs = await client.runs.list(thread["thread_id"])
print(runs)
```

```python
# Ensure we've created some ToDos and saved them to my user_id
user_input = "Add a ToDo to finish booking travel to Hong Kong by end of next week. Also, add a ToDo to call parents back about Thanksgiving plans."
config = {"configurable": {"user_id": "Test"}}
graph_name = "task_maistro" 
run = await client.runs.create(thread["thread_id"], graph_name, input={"messages": [HumanMessage(content=user_input)]}, config=config)
```

```python
# Kick off a new thread and a new run
thread = await client.threads.create()
user_input = "Give me a summary of all ToDos."
config = {"configurable": {"user_id": "Test"}}
graph_name = "task_maistro" 
run = await client.runs.create(thread["thread_id"], graph_name, input={"messages": [HumanMessage(content=user_input)]}, config=config)
```

```python
# Check the run status
print(await client.runs.get(thread["thread_id"], run["run_id"]))
```

```python
# Wait until the run completes
await client.runs.join(thread["thread_id"], run["run_id"])
print(await client.runs.get(thread["thread_id"], run["run_id"]))
```

```python
user_input = "What ToDo should I focus on first."
async for chunk in client.runs.stream(thread["thread_id"], 
                                      graph_name, 
                                      input={"messages": [HumanMessage(content=user_input)]},
                                      config=config,
                                      stream_mode="messages-tuple"):

    if chunk.event == "messages":
        print("".join(data_item['content'] for data_item in chunk.data if 'content' in data_item), end="", flush=True)
```

```python
thread_state = await client.threads.get_state(thread['thread_id'])
for m in convert_to_messages(thread_state['values']['messages']):
    m.pretty_print()
```

```python
# Copy the thread
copied_thread = await client.threads.copy(thread['thread_id'])
```

```python
# Check the state of the copied thread
copied_thread_state = await client.threads.get_state(copied_thread['thread_id'])
for m in convert_to_messages(copied_thread_state['values']['messages']):
    m.pretty_print()
```

```python
# Get the history of the thread
states = await client.threads.get_history(thread['thread_id'])

# Pick a state update to fork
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
forked_input = {"messages": HumanMessage(content="Give me a summary of all ToDos that need to be done in the next week.",
                                         id=to_fork['values']['messages'][0]['id'])}

# Update the state, creating a new checkpoint in the thread
forked_config = await client.threads.update_state(
    thread["thread_id"],
    forked_input,
    checkpoint_id=to_fork['checkpoint_id']
)
```

```python
# Run the graph from the new checkpoint in the thread
async for chunk in client.runs.stream(thread["thread_id"], 
                                      graph_name, 
                                      input=None,
                                      config=config,
                                      checkpoint_id=forked_config['checkpoint_id'],
                                      stream_mode="messages-tuple"):

    if chunk.event == "messages":
        print("".join(data_item['content'] for data_item in chunk.data if 'content' in data_item), end="", flush=True)
```

```python
items = await client.store.search_items(
    ("todo", "general", "Test"),
    limit=5,
    offset=0
)
items['items']
```

```python
from uuid import uuid4
await client.store.put_item(
    ("testing", "Test"),
    key=str(uuid4()),
    value={"todo": "Test SDK put_item"},
)
```

```python
items = await client.store.search_items(
    ("testing", "Test"),
    limit=5,
    offset=0
)
items['items']
```

```python
[item['key'] for item in items['items']]
```

```python
await client.store.delete_item(
       ("testing", "Test"),
        key='3de441ba-8c79-4beb-8f52-00e4dcba68d4',
    )
```

```python
items = await client.store.search_items(
    ("testing", "Test"),
    limit=5,
    offset=0
)
items['items']
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Ahora que hemos creado un despliegue, ¿cómo nos conectamos y trabajamos con él? Repasemos: creamos un despliegue de nuestra app task_maistro del módulo cinco. Usamos la CLI de LangGraph para construir primero una imagen Docker del servidor LangGraph que contiene el grafo task_maistro, y luego usamos `docker-compose.yml` para crear tres contenedores según los tres servicios necesarios: el servidor `langgraph-api` (con la app task_maistro, construido desde la imagen Docker) y los contenedores de Redis y Postgres. Ejecutamos `docker compose up`, lanzamos el servidor, y ahora está corriendo y podemos conectarnos fácilmente con estos enlaces.

Refresquemos qué nos ofrece el servidor: muchos endpoints de API para interactuar con nuestro agente desplegado. Se pueden agrupar en tres necesidades comunes: **Runs** (ejecuciones atómicas del agente), **Threads** (soporte para interacciones multi-turno o human-in-the-loop) y **Store** (almacenes de memoria a largo plazo). Con el despliegue en marcha, podemos ir a la documentación de la API (como indica el notebook) y ver los endpoints agrupados en categorías.

Hay dos formas de ejecutar runs: **Stateless Runs** y **Thread Runs**. Las ejecuciones sin estado no guardan nada en un hilo; son útiles cuando solo quieres llamar al agente y obtener una respuesta sin importarte la conversación multi-turno. Hay endpoints para crear un run y hacer *stream* de la salida (un caso muy común), crear un run y esperar la salida, lanzar un run en segundo plano si no te importa la salida inmediatamente, o crear un lote de runs. Los *thread runs* son distintos: son relevantes cuando queremos una conversación multi-turno, así que guardamos cada run en un hilo, que se persiste en lo que llamamos memoria a corto plazo. Para un `thread_id` dado podemos listar todos los runs, crear runs en segundo plano, hacer stream de la salida, esperarla, borrar runs; también *join run* (esperar a que un run termine, lo veremos en las siguientes lecciones) y cancelar runs.

Los hilos guardan información a través de un conjunto de runs que queremos persistir, muy habitual en aplicaciones de chat o conversaciones multi-turno. Podemos obtener mucha información de un hilo: crear uno, buscar todos los hilos guardados en Postgres, obtener el estado del hilo (ver los runs guardados), listar las actualizaciones presentes, obtener el historial del hilo, **copiar** un hilo si queremos bifurcarlo (veremos ejemplos más adelante) y borrar hilos.

Dedicamos mucho tiempo al Store en el módulo cinco, y por supuesto está disponible en nuestro despliegue. Tenemos Postgres y, como vimos, podemos actualizar y borrar elementos, recuperar uno, buscar elementos y listar espacios de nombres: funcionalidad muy intuitiva, accesible mediante las APIs del despliegue. También se pueden crear **crons** (solo disponible en enterprise): ejecuciones periódicas que se repiten según un horario; se pueden crear, buscar y borrar. Y por último los **assistants**, que cubriremos en detalle en la última lección: permiten crear distintas versiones de tu agente; se pueden crear, buscar, borrar, etc. Es una forma muy potente de crear distintas versiones de tu grafo, todas almacenadas dentro de tu despliegue.

Hemos visto que podemos explorar los endpoints de la API fácilmente. Ahora mostremos el uso del **SDK** para conectarnos al despliegue. Recuerda el diagrama: creamos el despliegue con la CLI y nos conectamos con varios clientes: el SDK, RemoteGraph, o directamente HTTP o CURL. Con el SDK, nos aseguramos de que esté instalado, usamos `get_client` y nos conectamos a la URL en la que corre el despliegue local. Eso es todo lo que necesitamos para conectar el cliente.

También quiero mostrar **RemoteGraph**: útil si trabajas en LangGraph y quieres, por ejemplo, componer o desplegar un grafo dentro de otro grafo que construyes como subgrafo, o ejecutar tu grafo directamente dentro de la biblioteca LangGraph. Proporcionas la URL y el nombre del grafo, y listo.

Mostremos algunas interacciones disponibles, empezando por los **runs**. Los runs son ejecuciones únicas de tu grafo. Cuando haces una petición de run, el worker HTTP genera un ID de run que se guarda en Postgres; los workers de cola consultan Postgres, se les asignan runs, los ejecutan y envían resultados a Redis; el worker HTTP se suscribe a esas actualizaciones y las devuelve al cliente. El servidor admite dos tipos de runs: «lanzar y olvidar» (en segundo plano, sin esperar a que termine) y los que esperan respuesta o bloqueantes (lanzar el run y esperar, por ejemplo, para hacer stream de la salida). Los runs en segundo plano son muy útiles con agentes de larga duración.

Creamos un hilo nuevo: es un diccionario con metadatos y un `thread_id`, que es un UUID (el servidor guarda los hilos como UUID). Podemos comprobar si hay runs en un hilo pasando el `thread_id` a `client.runs.list`: no hay runs en este hilo. Ahora interactuamos con la app desplegada, task_maistro, para gestionar una lista de tareas. Le damos dos tareas: terminar de reservar el viaje a Hong Kong y devolver la llamada a mis padres por Acción de Gracias. Proporciono el user ID `Test` (recuerda que task_maistro asigna espacios de nombres a lo que recuerda, las tareas, según el user ID; como es una prueba uso un nombre temporal). El nombre del grafo es `task_maistro`, y simplemente llamo a `client.runs.create` con el `thread_id`, el nombre del grafo y la entrada. El primer run termina. Lanzamos otro hilo y pido un resumen de todas mis tareas. Puedo obtener el estado de un run en cualquier momento pasando el `thread_id` y el `run_id`: aquí el estado es `pending`. A veces queremos esperar a que un run se complete antes de hacer otra cosa: eso es un run bloqueante, y para ello usamos `runs.join`. Comprobamos de nuevo: el estado es `success`, el run se ha completado. Esos son ejemplos simples de crear runs, hacerlos bloqueantes y comprobar su estado.

Ahora el **streaming**, muy importante en agentes de alta latencia porque queremos presentar información al usuario mientras el agente se ejecuta. Por debajo, el worker HTTP recibe la petición, crea un ID de run, el worker de cola empieza a trabajar; durante la ejecución publica actualizaciones en Redis, el worker HTTP se suscribe a las actualizaciones de Redis para el run y las devuelve al cliente. Hay varios modos de stream; muestro uno de los más interesantes, el streaming de tokens individuales: `client.runs.stream` con el modo `messages-tuple`, y una lógica muy simple para extraer los tokens individuales, formatearlos e imprimirlos. Pregunto a la app: «¿En qué debería centrarme primero?», con la misma configuración de antes (el `user_id` Test, por lo que las tareas que creamos están disponibles). Los tokens se van emitiendo y me dice que me centre en devolver la llamada a mis padres por Acción de Gracias.

Recuerda la diferencia entre runs e hilos: los runs son ejecuciones únicas del grafo; el hilo permite guardar los runs para soportar interacciones multi-turno. Cuando un cliente hace una petición de ejecución con un `thread_id`, el servidor guarda todos los checkpoints del run en el hilo, en Postgres. Con `client.threads.get_state` y un `thread_id` obtenemos todo el estado escrito en el hilo por todos los runs. Cada paso, el grafo escribe el estado en el hilo; aquí el estado tiene la clave `messages`: primero proporcioné un mensaje humano (mi petición) y nuestro asistente task_maistro respondió con un mensaje de IA. Es el historial completo guardado en el hilo: primero pedí un resumen de tareas y luego qué tarea debía priorizar, y la respuesta. Se guarda todo lo que pasa por la clave `messages`, todas las actualizaciones de estado; puedo reproducirlas o verlas con `get_state` y el `thread_id`. Otra cosa útil es **copiar un hilo**: con `client.threads.copy` obtengo un hilo copiado y su estado es idéntico. En resumen: mi grafo tiene varias claves de estado, una es `messages`; al ejecutarlo paso un mensaje y esa clave se actualiza con la respuesta del grafo. Las actualizaciones de `messages` de cada run se guardan en el hilo, y según lanzo más runs en el mismo hilo se guardan todas. Por eso, con `get_state` y el `thread_id`, tengo el historial completo. Y lo más importante: con hilos, el modelo o asistente tiene acceso a todo ese historial al componer respuestas. Esa es la motivación de los hilos y la persistencia; lo vimos en los módulos dos y tres, aquí lo repaso.

Del mismo modo, cubrimos human-in-the-loop en el módulo tres, pero quiero mostrar que el servidor admite muchas interacciones de ese estilo: buscar, editar y continuar la ejecución del grafo desde cualquier checkpoint anterior escrito en el hilo. Por ejemplo, tomamos nuestro hilo y llamamos a *get thread history*: obtiene todas las actualizaciones de estado, otra forma de obtenerlas. Elegimos una actualización de estado con la que trabajar: «Dame un resumen de todas las tareas». Queremos **bifurcarla** (*fork*): se toma un estado previo y se bifurca para crear una nueva ejecución del grafo. Aquí está la actualización que quiero bifurcar: tiene un ID, sabemos adónde va a continuación y tiene un `checkpoint_id`. Creo una nueva carga útil para aplicar a mi bifurcación: «Dame un resumen de todas las tareas que hay que hacer la próxima semana» en lugar de «dame un resumen de todas las tareas». Solo hay que pasar el ID de ese mensaje. Esto entra en las tripas de cómo funciona el reductor en LangGraph (hablamos mucho en el módulo tres): el reductor de mensajes sobre la clave `messages` añade nuevos mensajes si no se proporciona ID de mensaje; si se proporciona un ID, puede sobrescribir uno anterior, y eso es exactamente lo que haremos: sobrescribir el mensaje anterior en lugar de añadir uno nuevo. Llamamos a esto `forked_config`, ejecutamos `threads.update_state` pasando la nueva entrada, el `thread_id` y el `checkpoint_id`. Así hemos bifurcado un estado del hilo, y podemos ejecutar el grafo desde esa actualización: proporcionamos el `checkpoint_id` bifurcado y el `stream_mode` como siempre, y ejecutamos el grafo desde ese nuevo checkpoint. Obtenemos un resumen actualizado: solo las tareas de la próxima semana. Vuelve a la lección de *time travel* del módulo tres si quieres profundizar; aquí solo recuerdo que muchas interacciones human-in-the-loop, incluso sofisticadas como esta (modificar checkpoints previos, el llamado *time travel*), están disponibles en el despliegue.

Hablemos de la memoria entre hilos o a largo plazo. En el módulo cinco vimos que task_maistro usa la interfaz de almacén de memoria de LangGraph para guardar memorias entre hilos. En particular, esas memorias son nuestras tareas (también el perfil de usuario y las instrucciones), pero piénsalo como que la app usa el almacén para guardar cierta información del usuario en todos los hilos con ese usuario. Antes usamos una implementación distinta del almacén, en memoria, en el notebook. Pero aquí tenemos un despliegue que nos da acceso a Postgres, que puede proveer nuestro almacén, lo cual es genial porque se guarda a perpetuidad, por ejemplo en nuestro portátil con Postgres. Podemos interactuar directamente con el almacén del despliegue mediante el SDK. Por ejemplo, task_maistro guardó las tareas con espacio de nombres `todo`, `todo_category` y `user_id`. La categoría por defecto es `general`, el user ID se pasó en nuestra configuración, y simplemente podemos buscar qué tareas hay según el trabajo que acabamos de hacer: ahí están nuestras tareas, terminar de reservar el viaje y llamar a los padres. Podemos usar el método `put` para añadir elementos (aquí `put_item` en el SDK) como caso de prueba; recuerda que usa una tupla para el espacio de nombres, la clave y el valor. Lo vimos en el módulo cinco; aquí te muestro cómo hacerlo con el SDK y el despliegue. Luego buscamos y vemos que se crearon dos memorias nuevas. También podemos borrar elementos pasando la clave: copiamos la clave, borramos una de ellas por diversión, buscamos y vemos que se ha borrado.

El punto clave es que el despliegue tiene soporte de primera clase para la memoria a largo plazo mediante la interfaz del Store, todo guardado en Postgres en el despliegue, y puedes interactuar con él directamente con el SDK. Seguiremos construyendo y mostrando funcionalidad adicional del despliegue, pero ya tienes una idea de cómo explorar la documentación de la API y cómo trabajar con runs, hilos, human-in-the-loop y el LangGraph Store.

</details>

---

## L4 · Double texting

**Objetivos**
- Manejar peticiones solapadas: reject, enqueue, interrupt y rollback.

**Qué dice el vídeo**

Se prueban las cuatro estrategias con `multitask_strategy`.

**Ideas clave**
- Interrupt conserva el run parcial; rollback lo elimina.

**Código del notebook**

```python
%%capture --no-stderr
%pip install -U langgraph_sdk
```

```python
from langgraph_sdk import get_client
url_for_cli_deployment = "http://localhost:8123"
client = get_client(url=url_for_cli_deployment)
```

```python
import httpx
from langchain_core.messages import HumanMessage

# Create a thread
thread = await client.threads.create()

# Create to dos
user_input_1 = "Add a ToDo to follow-up with DI Repairs."
user_input_2 = "Add a ToDo to mount dresser to the wall."
config = {"configurable": {"user_id": "Test-Double-Texting"}}
graph_name = "task_maistro" 

run = await client.runs.create(
    thread["thread_id"],
    graph_name,
    input={"messages": [HumanMessage(content=user_input_1)]}, 
    config=config,
)
try:
    await client.runs.create(
        thread["thread_id"],
        graph_name,
        input={"messages": [HumanMessage(content=user_input_2)]}, 
        config=config,
        multitask_strategy="reject",
    )
except httpx.HTTPStatusError as e:
    print("Failed to start concurrent run", e)
```

```python
from langchain_core.messages import convert_to_messages

# Wait until the original run completes
await client.runs.join(thread["thread_id"], run["run_id"])

# Get the state of the thread
state = await client.threads.get_state(thread["thread_id"])
for m in convert_to_messages(state["values"]["messages"]):
    m.pretty_print()
```

```python
# Create a new thread
thread = await client.threads.create()

# Create new ToDos
user_input_1 = "Send Erik his t-shirt gift this weekend."
user_input_2 = "Get cash and pay nanny for 2 weeks. Do this by Friday."
config = {"configurable": {"user_id": "Test-Double-Texting"}}
graph_name = "task_maistro" 

first_run = await client.runs.create(
    thread["thread_id"],
    graph_name,
    input={"messages": [HumanMessage(content=user_input_1)]}, 
    config=config,
)

second_run = await client.runs.create(
    thread["thread_id"],
    graph_name,
    input={"messages": [HumanMessage(content=user_input_2)]}, 
    config=config,
    multitask_strategy="enqueue",
)

# Wait until the second run completes
await client.runs.join(thread["thread_id"], second_run["run_id"])

# Get the state of the thread
state = await client.threads.get_state(thread["thread_id"])
for m in convert_to_messages(state["values"]["messages"]):
    m.pretty_print()
```

```python
import asyncio

# Create a new thread
thread = await client.threads.create()

# Create new ToDos
user_input_1 = "Give me a summary of my ToDos due tomrrow."
user_input_2 = "Never mind, create a ToDo to Order Ham for Thanksgiving by next Friday."
config = {"configurable": {"user_id": "Test-Double-Texting"}}
graph_name = "task_maistro" 

interrupted_run = await client.runs.create(
    thread["thread_id"],
    graph_name,
    input={"messages": [HumanMessage(content=user_input_1)]}, 
    config=config,
)

# Wait for some of run 1 to complete so that we can see it in the thread 
await asyncio.sleep(1)

second_run = await client.runs.create(
    thread["thread_id"],
    graph_name,
    input={"messages": [HumanMessage(content=user_input_2)]}, 
    config=config,
    multitask_strategy="interrupt",
)

# Wait until the second run completes
await client.runs.join(thread["thread_id"], second_run["run_id"])

# Get the state of the thread
state = await client.threads.get_state(thread["thread_id"])
for m in convert_to_messages(state["values"]["messages"]):
    m.pretty_print()
```

```python
# Confirm that the first run was interrupted
print((await client.runs.get(thread["thread_id"], interrupted_run["run_id"]))["status"])
```

```python
# Create a new thread
thread = await client.threads.create()

# Create new ToDos
user_input_1 = "Add a ToDo to call to make appointment at Yoga."
user_input_2 = "Actually, add a ToDo to drop by Yoga in person on Sunday."
config = {"configurable": {"user_id": "Test-Double-Texting"}}
graph_name = "task_maistro" 

rolled_back_run = await client.runs.create(
    thread["thread_id"],
    graph_name,
    input={"messages": [HumanMessage(content=user_input_1)]}, 
    config=config,
)

second_run = await client.runs.create(
    thread["thread_id"],
    graph_name,
    input={"messages": [HumanMessage(content=user_input_2)]}, 
    config=config,
    multitask_strategy="rollback",
)

# Wait until the second run completes
await client.runs.join(thread["thread_id"], second_run["run_id"])

# Get the state of the thread
state = await client.threads.get_state(thread["thread_id"])
for m in convert_to_messages(state["values"]["messages"]):
    m.pretty_print()
```

```python
# Confirm that the original run was deleted
try:
    await client.runs.get(thread["thread_id"], rolled_back_run["run_id"])
except httpx.HTTPStatusError as _:
    print("Original run was correctly deleted")
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Quiero hablar de cómo LangGraph Platform es muy útil para afrontar retos prácticos de las aplicaciones desplegadas. Uno muy común es lo que llamamos **double texting**: un usuario envía un run (a la izquierda vemos que el mensaje humano entra en el instante inicial) y, antes de que ese primer run termine, envía un segundo run. Puede pasar si, por ejemplo, el agente tiene una latencia algo alta, hace varias llamadas a LLM, y el usuario se impacienta y lanza otra petición. En LangGraph Platform tenemos cuatro enfoques para tratarlo, que explico y luego mostramos en código.

El primero y más intuitivo es **reject** (rechazar): hasta que el primer run no termina, rechazamos cualquier double texting. El segundo, una extensión intuitiva del primero, es **enqueue** (encolar): en lugar de rechazar el segundo run, esperamos a que el primero se complete y entonces lanzamos el segundo. El tercero es **interrupt** (interrumpir): si llega una segunda petición antes de que termine la primera, se interrumpe la primera. Algo interesante de *interrupt* es que **preservamos** ese primer run aunque esté parcialmente completado. Si no quieres conservarlo, usa **rollback**: es la misma funcionalidad de interrupción, pero el primer run se **elimina**, así que ya no se conserva ni se puede acceder a él. Hay razones sutiles por las que puedes querer conservar o no ese run inicial; lo importante es que te dejamos elegir con dos formas de manejar el double texting: interrupt frente a rollback.

Recorramos estas formas usando el despliegue. Primero, como antes, uso el SDK para conectar con mi despliegue. **Reject**: rechazar cualquier run nuevo hasta que el actual se complete. Creo un hilo nuevo y creo dos tareas para nuestra app task_maistro, emitiéndolas en rápida sucesión, de modo que el primer run no haya terminado cuando se hace la segunda petición. Como especifico `multitask_strategy="reject"` en la segunda petición, debería rechazarse porque el primero no ha terminado. Lo vemos: obtenemos el error esperado. También podemos mirar la petición inicial para confirmar que se hizo: nuestra petición inicial se hizo como se esperaba y la segunda fue rechazada porque pusimos la estrategia multitarea en `reject`.

**Enqueue**: aquí esperamos a que termine el primer run y luego emitimos el segundo. Solo cambiamos `multitask_strategy` a `enqueue`. Como vimos con la API, puedes llamar a `client.runs.join` para bloquear hasta que termine el segundo run antes de continuar y obtener el estado del hilo. Ambos runs se escribirán en el hilo, que miramos al final. Vemos que ambas peticiones se hicieron y el hilo contiene los dos runs, con todas las actualizaciones de estado de cada uno: este es nuestro segundo run, este el primero. Todo se añadió al hilo porque pasamos `enqueue`, lo que significó que el segundo run esperó a que el primero terminara y luego se ejecutó.

**Interrupt**: emito dos peticiones, run uno y run dos. Lo clave es que cuando emito la petición del run dos, todo lo hecho en el run uno sigue guardado en el hilo, persistido. Emito el run uno, espero un segundo y emito el run dos; al menos un segundo de trabajo del run uno debería estar guardado en el hilo. Lo vemos: pasé mi mensaje inicial («dame un resumen de las tareas de mañana») y luego sigo muy rápido con «déjalo, crea una tarea para pedir jamón para Acción de Gracias». El mensaje inicial del run uno sigue guardado en el hilo, pero fue interrumpido; luego vemos que el segundo run se completa. Podemos obtener cualquier actualización de estado del primer run guardada en el hilo hasta que ocurre la interrupción, y vemos que el estado del primer run es `interrupted`.

**Rollback** es similar, salvo que no guardamos nada del primer run en el hilo. Es intuitivo: llamamos a `rollback` con nuestro segundo run y no hay nada del primer run en el hilo; solo está la segunda entrada que pasamos y su respuesta. Podemos confirmar que el primer run está efectivamente eliminado. Rollback es similar a interrupt, pero no guardamos en el hilo ninguna actualización de estado del primer run hasta la interrupción, así que es un poco más limpio.

Resumen visual: con **reject** simplemente no permitimos el double texting, rechazamos el segundo run hasta que el primero termina. Con **enqueue** esperamos a que acabe el primero antes de lanzar el segundo. Con **interrupt** guardamos en el hilo todo lo del primer run hasta el punto de interrupción. Con **rollback** no guardamos nada del primer run en el hilo, por lo que es un poco más limpio.

</details>

---

## L5 · Assistants

**Objetivos**
- Crear versiones configurables de un agente.

**Qué dice el vídeo**

Dos asistentes (trabajo y personal) con distinta configuración y rol.

**Ideas clave**
- Los assistants se crean, actualizan, buscan y borran con el SDK.

**Código del notebook**

```python
%%capture --no-stderr
%pip install -U langgraph_sdk
```

```python
from langgraph_sdk import get_client
url_for_cli_deployment = "http://localhost:8123"
client = get_client(url=url_for_cli_deployment)
```

```python
personal_assistant = await client.assistants.create(
    # "task_maistro" is the name of a graph we deployed
    "task_maistro", 
    config={"configurable": {"todo_category": "personal"}}
)
print(personal_assistant)
```

```python
task_maistro_role = """You are a friendly and organized personal task assistant. Your main focus is helping users stay on top of their personal tasks and commitments. Specifically:

- Help track and organize personal tasks
- When providing a 'todo summary':
  1. List all current tasks grouped by deadline (overdue, today, this week, future)
  2. Highlight any tasks missing deadlines and gently encourage adding them
  3. Note any tasks that seem important but lack time estimates
- Proactively ask for deadlines when new tasks are added without them
- Maintain a supportive tone while helping the user stay accountable
- Help prioritize tasks based on deadlines and importance

Your communication style should be encouraging and helpful, never judgmental. 

When tasks are missing deadlines, respond with something like "I notice [task] doesn't have a deadline yet. Would you like to add one to help us track it better?"""

configurations = {"todo_category": "personal", 
                  "user_id": "lance",
                  "task_maistro_role": task_maistro_role}

personal_assistant = await client.assistants.update(
    personal_assistant["assistant_id"],
    config={"configurable": configurations}
)
print(personal_assistant)
```

```python
task_maistro_role = """You are a focused and efficient work task assistant. 

Your main focus is helping users manage their work commitments with realistic timeframes. 

Specifically:

- Help track and organize work tasks
- When providing a 'todo summary':
  1. List all current tasks grouped by deadline (overdue, today, this week, future)
  2. Highlight any tasks missing deadlines and gently encourage adding them
  3. Note any tasks that seem important but lack time estimates
- When discussing new tasks, suggest that the user provide realistic time-frames based on task type:
  • Developer Relations features: typically 1 day
  • Course lesson reviews/feedback: typically 2 days
  • Documentation sprints: typically 3 days
- Help prioritize tasks based on deadlines and team dependencies
- Maintain a professional tone while helping the user stay accountable

Your communication style should be supportive but practical. 

When tasks are missing deadlines, respond with something like "I notice [task] doesn't have a deadline yet. Based on similar tasks, this might take [suggested timeframe]. Would you like to set a deadline with this in mind?"""

configurations = {"todo_category": "work", 
                  "user_id": "lance",
                  "task_maistro_role": task_maistro_role}

work_assistant = await client.assistants.create(
    # "task_maistro" is the name of a graph we deployed
    "task_maistro", 
    config={"configurable": configurations}
)
print(work_assistant)
```

```python
assistants = await client.assistants.search()
for assistant in assistants:
    print({
        'assistant_id': assistant['assistant_id'],
        'version': assistant['version'],
        'config': assistant['config']
    })
```

```python
# create a temporary assitant
temp_assistant = await client.assistants.create(
    "task_maistro", 
    config={"configurable": configurations}
)

assistants = await client.assistants.search()
for assistant in assistants:
    print(f"before delete: {{'assistant_id': {assistant['assistant_id']}}}")
    
# delete our temporary assistant
await client.assistants.delete(assistants[-1]["assistant_id"])
print()

assistants = await client.assistants.search()
for assistant in assistants:
    print(f"after delete: {{'assistant_id': {assistant['assistant_id']} }}")
```

```python
work_assistant_id = assistants[0]['assistant_id']
personal_assistant_id = assistants[1]['assistant_id']
```

```python
from langchain_core.messages import HumanMessage
from langchain_core.messages import convert_to_messages

user_input = "Create or update few ToDos: 1) Re-film Module 6, lesson 5 by end of day today. 2) Update audioUX by next Monday."
thread = await client.threads.create()
async for chunk in client.runs.stream(thread["thread_id"], 
                                      work_assistant_id,
                                      input={"messages": [HumanMessage(content=user_input)]},
                                      stream_mode="values"):

    if chunk.event == 'values':
        state = chunk.data
        convert_to_messages(state["messages"])[-1].pretty_print()
```

```python
user_input = "Create another ToDo: Finalize set of report generation tutorials."
thread = await client.threads.create()
async for chunk in client.runs.stream(thread["thread_id"], 
                                      work_assistant_id,
                                      input={"messages": [HumanMessage(content=user_input)]},
                                      stream_mode="values"):

    if chunk.event == 'values':
        state = chunk.data
        convert_to_messages(state["messages"])[-1].pretty_print()
```

```python
user_input = "OK, for this task let's get it done by next Tuesday."
async for chunk in client.runs.stream(thread["thread_id"], 
                                      work_assistant_id,
                                      input={"messages": [HumanMessage(content=user_input)]},
                                      stream_mode="values"):

    if chunk.event == 'values':
        state = chunk.data
        convert_to_messages(state["messages"])[-1].pretty_print()
```

```python
user_input = "Create ToDos: 1) Check on swim lessons for the baby this weekend. 2) For winter travel, check AmEx points."
thread = await client.threads.create()
async for chunk in client.runs.stream(thread["thread_id"], 
                                      personal_assistant_id,
                                      input={"messages": [HumanMessage(content=user_input)]},
                                      stream_mode="values"):

    if chunk.event == 'values':
        state = chunk.data
        convert_to_messages(state["messages"])[-1].pretty_print()
```

```python
user_input = "Give me a todo summary."
thread = await client.threads.create()
async for chunk in client.runs.stream(thread["thread_id"], 
                                      personal_assistant_id,
                                      input={"messages": [HumanMessage(content=user_input)]},
                                      stream_mode="values"):

    if chunk.event == 'values':
        state = chunk.data
        convert_to_messages(state["messages"])[-1].pretty_print()
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Ahora quiero hablar de los **assistants** (asistentes), que dan a los desarrolladores una forma muy fácil de gestionar distintas versiones de un agente. ¿Cuál es la motivación práctica? Hemos tomado nuestra app task_mAIstro y la hemos desplegado. ¿Y si quiero distintas versiones de esta app? Por ejemplo, un asistente de trabajo que me ayude con mis tareas laborales y un asistente personal que me ayude con mis tareas personales. Importante: estos asistentes se configurarán de forma algo distinta. No solo las memorias o tareas se guardarán en espacios de nombres diferentes, sino que además tendrán roles diferentes. Podemos crear fácilmente asistentes distintos para estos dos casos usando la API de assistants que forma parte de nuestro despliegue. Lo mostraremos todo desde cero y, al final, tendremos un despliegue con distintas versiones de asistente con las que interactuar y que gestionar fácilmente mediante el SDK.

Pasemos al código y construyamos los dos asistentes en términos concretos. Primero hay que hablar de las **configuraciones**. En el repo `langchain-academy`, módulo seis, carpeta `deployment`, abre `configuration.py`. Tengo tres campos: `user_id`, `todo_category` y `task_maistro_role`. `user_id` es el nombre del usuario, y podemos fijar valores por defecto: aquí `default-user`. `todo_category` sirve para asignar espacios de nombres a las tareas en el almacén: quiero que las tareas de distintos asistentes estén en partes distintas del almacén para mantenerlas separadas. Por defecto es `general`, pero al crear asistentes tendré uno para `personal` y otro para `work`. La tercera configuración, `task_maistro_role`, es un prompt abierto con instrucciones sobre cómo quiero que funcione el asistente concreto. Quiero que mi asistente personal y mi asistente de trabajo hagan las cosas de forma ligeramente distinta, y lo puedo indicar con este tercer campo.

Otra cosa: en la definición del grafo, en los nodos, podemos pasar la configuración (`config`) a un nodo y acceder fácilmente a los valores que acabamos de ver y usarlos en el código. Por ejemplo, `user_id` y `todo_category` se usan para asignar el espacio de nombres a las tareas o memorias que buscamos, para los distintos tipos de memoria que guardo: tareas, instrucciones y el perfil. Y pasamos `task_maistro_role` al prompt, de modo que forma parte del mensaje de sistema del modelo, indicándole cómo queremos que responda al usuario.

Creemos los asistentes. Quiero uno de trabajo y uno personal, fácilmente configurables con los campos `todo_category` y `task_maistro_role`. Como antes, conecto con mi despliegue. Creo primero el asistente personal: crear un asistente es muy fácil, solo llamo a `client.assistants.create`, le paso el nombre del grafo y los valores de configuración por defecto que quiero. Aquí hay un ejemplo de configuración que fija `todo_category` en `personal`. Lo creo y obtengo un `assistant_id`, ya conocemos el `graph_id`, algo de metadatos y la configuración por defecto usada con este asistente. También puedo **actualizar** cualquier asistente existente con `client.assistants.update`.

Ahora lo interesante, un caso de uso realista para mí: quiero que mis asistentes de trabajo y personal funcionen algo distinto, así que el prompt que doy al crearlos será diferente. En el prompt para tareas personales establezco algunas preferencias: si pido un resumen de tareas, lista todas mis tareas por fecha límite, destaca las tareas sin fecha límite y anímame con suavidad a añadirlas; señala las tareas que parezcan importantes pero carezcan de estimaciones de tiempo. Uno de mis retos con las tareas personales es que dejo que las cosas se me escapen, así que pongo recordatorios amables para añadir fechas límite y estimaciones de tiempo. Por supuesto es totalmente personalizable; lo bueno es que al crear mi asistente toda esta lógica se añade por defecto al prompt de sistema. Establezco las configuraciones, ejecuto `update`, y hemos creado un asistente nuevo; veo las configuraciones por defecto de este asistente personal y tengo su `assistant_id`.

Ahora creo mi asistente de trabajo, donde quiero que el rol sea un poco distinto. No quiero que sea tan comprensivo y suave: quiero que me **obligue** a introducir plazos realistas para cada tarea nueva y que exija que se añadan plazos y fechas límite a las tareas que creo. Es un problema clásico de las tareas de trabajo: la gente se equivoca constantemente en los plazos y en la cantidad de trabajo necesaria. Así que en mis instrucciones le digo al asistente que sea riguroso con el establecimiento de plazos y calendarios al crear tareas. Hecho. Puedo buscar fácilmente los asistentes que he creado: ahí están mis dos asistentes. Y puedo gestionarlos fácilmente, por ejemplo borrarlos por `assistant_id`. Muy intuitivo y simple. Guardo los IDs de mi asistente de trabajo y personal.

Veámoslo en acción con el asistente de trabajo. Entrada de ejemplo: crear o actualizar algunas tareas: «volver a grabar uno de los módulos de este curso para el final del día de hoy», «actualizar audioX para el próximo lunes» (otro proyecto en el que trabajo). Se ejecuta y crea las tareas. Probemos a introducir una tarea nueva sin fecha límite: «crea otra tarea: finalizar un conjunto de tutoriales de generación de informes». Me pilla, lo cual es muy bueno, porque mis instrucciones dicen que no deje al usuario introducir tareas sin fecha límite: «¿Podrías darme una fecha límite para esto?». Respondo: «para esta tarea, que esté hecha para el próximo martes». Y crea mi tarea. Lo genial de los assistants es que no solo puedo asignar espacios de nombres distintos a versiones diferentes de la app task_maistro, sino darles instrucciones distintas porque quiero comportamientos diferentes: en este caso, ser muy riguroso con los plazos y las estimaciones de tiempo.

Con el asistente personal puedo crear tareas como antes. Recordarás que en nuestras instrucciones dimos un formato para los resúmenes de tareas, así que puedo pedirlo: vemos las tareas dispuestas con un formato agradable: resumen actual, tareas atrasadas, tareas para hoy, tareas no programadas para esta semana. Como ves, la posibilidad de dar prompts a tus asistentes te da una gran flexibilidad sobre cómo quieres que se comporten, que en este caso es distinto entre mis tareas de trabajo y mis tareas personales.

Repasemos brevemente lo que hemos mostrado en este módulo. Primero, cómo usar la CLI de LangGraph para crear un despliegue de nuestro grafo task_mAIstro. Luego, cómo conectarnos al despliegue con el SDK. Mostramos que el despliegue nos permite hacer todo lo que hacíamos con la biblioteca LangGraph, como streaming, human-in-the-loop y memoria. También mostramos funciones nuevas que obtienes específicamente con los despliegues vía LangGraph Platform, como el soporte para double texting y para assistants, que usamos para crear un asistente de trabajo y uno personal de nuestro grafo task_mAIstro, desplegado y accesible para compartirlo con otros usuarios, crear un front-end u otras aplicaciones que queramos construir sobre nuestro despliegue. Espero que hayas disfrutado este módulo y aprendido mucho más sobre cómo construir despliegues con LangGraph Platform a partir de tus grafos; no dudes en dejar comentarios. Gracias.

</details>

---

## Archivos del despliegue (módulo 6)

**`module-6/deployment/langgraph.json`**

```json
{
    "dockerfile_lines": [],
    "graphs": {
      "task_maistro": "./task_maistro.py:graph"
    },
    "python_version": "3.11",
    "dependencies": [
      "."
    ]
  }
```

**`module-6/deployment/requirements.txt`**

```
langgraph
langchain-core>=1.2.28
langchain-community
langchain-openai>=1.1.14
langchain-text-splitters>=1.1.2
trustcall
langsmith>=0.7.31
aiohttp>=3.13.4
```

**`module-6/deployment/configuration.py`**

```python
import os
from dataclasses import dataclass, field, fields
from typing import Any, Optional

from langchain_core.runnables import RunnableConfig
from typing_extensions import Annotated
from dataclasses import dataclass

@dataclass(kw_only=True)
class Configuration:
    """The configurable fields for the chatbot."""
    user_id: str = "default-user"
    todo_category: str = "general" 
    task_maistro_role: str = "You are a helpful task management assistant. You help you create, organize, and manage the user's ToDo list."

    @classmethod
    def from_runnable_config(
        cls, config: Optional[RunnableConfig] = None
    ) -> "Configuration":
        """Create a Configuration instance from a RunnableConfig."""
        configurable = (
            config["configurable"] if config and "configurable" in config else {}
        )
        values: dict[str, Any] = {
            f.name: os.environ.get(f.name.upper(), configurable.get(f.name))
            for f in fields(cls)
            if f.init
        }
        return cls(**{k: v for k, v in values.items() if v})
```

**`module-6/deployment/docker-compose-example.yml`**

```yaml
volumes:
    langgraph-data:
        driver: local
services:
    langgraph-redis:
        image: redis:6
        healthcheck:
            test: redis-cli ping
            interval: 5s
            timeout: 1s
            retries: 5
        ports:
            - "6379:6379"
    langgraph-postgres:
        image: postgres:16
        ports:
            - "5432:5432"
        environment:
            POSTGRES_DB: postgres
            POSTGRES_USER: postgres
            POSTGRES_PASSWORD: postgres
        volumes:
            - langgraph-data:/var/lib/postgresql/data
        healthcheck:
            test: pg_isready -U postgres
            start_period: 10s
            timeout: 1s
            retries: 5
            interval: 5s
    langgraph-api:
        image: "my-image"
        ports:
            - "8123:8000"
        depends_on:
            langgraph-redis:
                condition: service_healthy
            langgraph-postgres:
                condition: service_healthy
        environment:
            REDIS_URI: redis://langgraph-redis:6379
            OPENAI_API_KEY: "your_openai_api_key"
            LANGSMITH_API_KEY: "your_langsmith_api_key"
            POSTGRES_URI: postgres://postgres:postgres@langgraph-postgres:5432/postgres?sslmode=disable
```

**`module-6/deployment/task_maistro.py`**

```python
import uuid
from datetime import datetime

from pydantic import BaseModel, Field

from trustcall import create_extractor

from typing import Literal, Optional, TypedDict

from langchain_core.runnables import RunnableConfig
from langchain_core.messages import merge_message_runs
from langchain_core.messages import SystemMessage, HumanMessage

from langchain_openai import ChatOpenAI

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.store.base import BaseStore
from langgraph.store.memory import InMemoryStore

import configuration

## Utilities 

# Inspect the tool calls for Trustcall
class Spy:
    def __init__(self):
        self.called_tools = []

    def __call__(self, run):
        q = [run]
        while q:
            r = q.pop()
            if r.child_runs:
                q.extend(r.child_runs)
            if r.run_type == "chat_model":
                self.called_tools.append(
                    r.outputs["generations"][0][0]["message"]["kwargs"]["tool_calls"]
                )

# Extract information from tool calls for both patches and new memories in Trustcall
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
                # Check if there are any patches
                if call['args']['patches']:
                    changes.append({
                        'type': 'update',
                        'doc_id': call['args']['json_doc_id'],
                        'planned_edits': call['args']['planned_edits'],
                        'value': call['args']['patches'][0]['value']
                    })
                else:
                    # Handle case where no changes were needed
                    changes.append({
                        'type': 'no_update',
                        'doc_id': call['args']['json_doc_id'],
                        'planned_edits': call['args']['planned_edits']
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
        elif change['type'] == 'no_update':
            result_parts.append(
                f"Document {change['doc_id']} unchanged:\n"
                f"{change['planned_edits']}"
            )
        else:
            result_parts.append(
                f"New {schema_name} created:\n"
                f"Content: {change['value']}"
            )
    
    return "\n\n".join(result_parts)

## Schema definitions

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

## Initialize the model and tools

# Update memory tool
class UpdateMemory(TypedDict):
    """ Decision on what memory type to update """
    update_type: Literal['user', 'todo', 'instructions']

# Initialize the model
model = ChatOpenAI(model="gpt-4o", temperature=0)

## Create the Trustcall extractors for updating the user profile and ToDo list
profile_extractor = create_extractor(
    model,
    tools=[Profile],
    tool_choice="Profile",
)

## Prompts 

# Chatbot instruction for choosing what to update and what tools to call 
MODEL_SYSTEM_MESSAGE = """{task_maistro_role} 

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

Based on this interaction, update your instructions for how to update ToDo list items. Use any feedback from the user to update how they like to have items added, etc.

Your current instructions are:

<current_instructions>
{current_instructions}
</current_instructions>"""

## Node definitions

def task_mAIstro(state: MessagesState, config: RunnableConfig, store: BaseStore):

    """Load memories from the store and use them to personalize the chatbot's response."""
    
    # Get the user ID from the config
    configurable = configuration.Configuration.from_runnable_config(config)
    user_id = configurable.user_id
    todo_category = configurable.todo_category
    task_maistro_role = configurable.task_maistro_role

   # Retrieve profile memory from the store
    namespace = ("profile", todo_category, user_id)
    memories = store.search(namespace)
    if memories:
        user_profile = memories[0].value
    else:
        user_profile = None

    # Retrieve people memory from the store
    namespace = ("todo", todo_category, user_id)
    memories = store.search(namespace)
    todo = "\n".join(f"{mem.value}" for mem in memories)

    # Retrieve custom instructions
    namespace = ("instructions", todo_category, user_id)
    memories = store.search(namespace)
    if memories:
        instructions = memories[0].value
    else:
        instructions = ""
    
    system_msg = MODEL_SYSTEM_MESSAGE.format(task_maistro_role=task_maistro_role, user_profile=user_profile, todo=todo, instructions=instructions)

    # Respond using memory as well as the chat history
    response = model.bind_tools([UpdateMemory], parallel_tool_calls=False).invoke([SystemMessage(content=system_msg)]+state["messages"])

    return {"messages": [response]}

def update_profile(state: MessagesState, config: RunnableConfig, store: BaseStore):

    """Reflect on the chat history and update the memory collection."""
    
    # Get the user ID from the config
    configurable = configuration.Configuration.from_runnable_config(config)
    user_id = configurable.user_id
    todo_category = configurable.todo_category

    # Define the namespace for the memories
    namespace = ("profile", todo_category, user_id)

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

    # Save save the memories from Trustcall to the store
    for r, rmeta in zip(result["responses"], result["response_metadata"]):
        store.put(namespace,
                  rmeta.get("json_doc_id", str(uuid.uuid4())),
                  r.model_dump(mode="json"),
            )
    tool_calls = state['messages'][-1].tool_calls
    # Return tool message with update verification
    return {"messages": [{"role": "tool", "content": "updated profile", "tool_call_id":tool_calls[0]['id']}]}

def update_todos(state: MessagesState, config: RunnableConfig, store: BaseStore):

    """Reflect on the chat history and update the memory collection."""
    
    # Get the user ID from the config
    configurable = configuration.Configuration.from_runnable_config(config)
    user_id = configurable.user_id
    todo_category = configurable.todo_category

    # Define the namespace for the memories
    namespace = ("todo", todo_category, user_id)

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

    # Save save the memories from Trustcall to the store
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
    configurable = configuration.Configuration.from_runnable_config(config)
    user_id = configurable.user_id
    todo_category = configurable.todo_category
    
    namespace = ("instructions", todo_category, user_id)

    existing_memory = store.get(namespace, "user_instructions")
        
    # Format the memory in the system prompt
    system_msg = CREATE_INSTRUCTIONS.format(current_instructions=existing_memory.value if existing_memory else None)
    new_memory = model.invoke([SystemMessage(content=system_msg)]+state['messages'][:-1] + [HumanMessage(content="Please update the instructions based on the conversation")])

    # Overwrite the existing memory in the store 
    key = "user_instructions"
    store.put(namespace, key, {"memory": new_memory.content})
    tool_calls = state['messages'][-1].tool_calls
    # Return tool message with update verification
    return {"messages": [{"role": "tool", "content": "updated instructions", "tool_call_id":tool_calls[0]['id']}]}

# Conditional edge
#def route_message(state: MessagesState, config: RunnableConfig, store: BaseStore) -> Literal[END, "update_todos", "update_instructions", "update_profile"]:
def route_message(state: MessagesState, config: RunnableConfig) -> Literal[END, "update_todos", "update_instructions", "update_profile"]:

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
builder = StateGraph(MessagesState, config_schema=configuration.Configuration)

# Define the flow of the memory extraction process
builder.add_node(task_mAIstro)
builder.add_node(update_todos)
builder.add_node(update_profile)
builder.add_node(update_instructions)

# Define the flow 
builder.add_edge(START, "task_mAIstro")
builder.add_conditional_edges("task_mAIstro", route_message)
builder.add_edge("update_todos", "task_mAIstro")
builder.add_edge("update_profile", "task_mAIstro")
builder.add_edge("update_instructions", "task_mAIstro")

# Compile the graph
graph = builder.compile()
```

---

## Resumen

| Lección | Idea central |
|---|---|
| L1 | Redis para streaming/cancelación; Postgres para memoria y cola de tareas. |
| L2 | Se necesitan `langgraph.json`, el código y `requirements.txt`. |
| L3 | Los runs sin estado no guardan nada en un hilo. |
| L4 | Interrupt conserva el run parcial; rollback lo elimina. |
| L5 | Los assistants se crean, actualizan, buscan y borran con el SDK. |

## Checklist

- [ ] L1 — Conceptos de despliegue
- [ ] L2 — Creación de un despliegue
- [ ] L3 — Conexión a un despliegue
- [ ] L4 — Double texting
- [ ] L5 — Assistants

## Siguiente

Fin del curso. Siguiente: curso 3 (TypeScript) o curso 5 (LangGraph Essentials Python).

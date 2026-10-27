# Módulo 6 · Despliegue — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** todos los *system prompts*, mensajes de ejemplo y mensajes de salida de este documento y de su ejemplo final están en **español de España**, y los prompts piden al modelo que responda en ese idioma. Los **nombres** de funciones, nodos, grafos, esquemas y claves (`task_maistro`, `task_mAIstro`, `Configuration`, `todo_category`, `multitask_strategy`…) se mantienen en inglés porque son identificadores técnicos. Las entradas de los notebooks (en inglés en el curso) se han traducido al español.

> 📁 **Dónde ejecutar:** los fragmentos de las lecciones asumen que los ejecutas desde la **carpeta raíz del curso** con el entorno activado; los notebooks originales se sustituyen por *scripts* de Python. El ejemplo final (`06-Modulo-6-Ejemplo-Final.py`) funciona **lanzado desde cualquier carpeta**. Guía de preparación: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> **Curso:** *Introduction to LangGraph - Python* (LangChain Academy) · **Módulo 6**
> **Qué es este documento:** reorganización *práctica* de `06-Modulo-6-Despliegue.md` (que se conserva intacto en `_archivo/transcripciones-originales/`, con las transcripciones completas y el código original en inglés).
> **Fuentes:** transcripciones oficiales, notebooks y archivos de `langchain-ai/langchain-academy` (`module-6/`) y, donde se indica con 📘, la documentación oficial o lo comprobado ejecutándolo. La Lección 1 no tiene notebook.
> **Idioma del código:** comentarios, docstrings, *prompts* y mensajes al modelo en español de España (en el curso original están en inglés).
> **Requisito previo:** [Módulo 5](../05-Modulo-5-Memoria-a-Largo-Plazo/05-Modulo-5-Memoria-a-Largo-Plazo-ESTUDIO.md) (el agente **task_mAIstro** y el *Store*), y conviene haber visto los *checkpointers* y el *time travel* del [Módulo 3](../03-Modulo-3-UX-y-Human-in-the-Loop/03-Modulo-3-UX-y-Human-in-the-Loop-ESTUDIO.md).

> ⚠️ **Nombre de la plataforma.** El curso habla de **LangGraph Platform** y de **LangGraph Cloud**. Las ediciones recientes de la documentación oficial usan otros nombres (*LangSmith Deployment*, *Agent Server*). Aquí se conserva el vocabulario del curso y se avisa donde importa.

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

> ⚠️ **De notebook a script.** Se han quitado `%pip install` y la salida «desnuda» de las celdas (`thread`, `items['items']`…, que en un script no se imprime). Los notebooks usan `await` en la celda; en un script hay que envolverlo en funciones `async` y lanzarlas con `asyncio.run(...)`. Para ello las lecciones 3–5 usan una función auxiliar, `correr(...)`, que abre **un único cliente** y ejecuta los pasos en orden. Los fragmentos de una misma lección **se acumulan** y se ejecutan **contra un servidor ya en marcha** (ver «Preparación específica»).

### Índice

| # | Lección | Qué aprenderás |
|---|---|---|
| 1 | [Conceptos de despliegue](#lección-1--conceptos-de-despliegue) | Servidor, *workers*, Redis, Postgres, clientes y opciones de despliegue |
| 2 | [Creación de un despliegue](#lección-2--creación-de-un-despliegue) | `langgraph.json`, `langgraph build` y Docker Compose |
| 3 | [Conexión a un despliegue](#lección-3--conexión-a-un-despliegue) | SDK, `RemoteGraph`, runs, hilos, *streaming*, bifurcación y Store |
| 4 | [Double texting](#lección-4--double-texting) | `reject`, `enqueue`, `interrupt` y `rollback` |
| 5 | [Assistants](#lección-5--assistants) | Versiones configurables de un mismo grafo (trabajo y personal) |
| – | [Resumen](#resumen-del-módulo-6) | Chuleta, trampas y checklist |
| – | [Ejemplo final integrador](#ejemplo-final-integrador-del-módulo-6) | Un programa con todo lo visto |

---

## 0 · Preparación específica del Módulo 6

| Necesidad | Para qué |
|---|---|
| Todo lo de los Módulos 1–5 (entorno, `.env`, `OPENAI_API_KEY`) | Base: el grafo es task_mAIstro, que usa `gpt-4o` y Trustcall |
| `langgraph-sdk` y `langgraph-cli[inmem]` (están en `requirements.txt`) | Cliente de las lecciones 3–5 y servidor de desarrollo `langgraph dev` |
| **Docker** (Docker Desktop en Windows) | Solo para `langgraph build` y `docker compose` de la Lección 2 (el curso lo usa) |
| (Opcional) `LANGSMITH_API_KEY` | Trazas y Studio |

Hay **dos formas** de tener un servidor al que conectarse:

| Servidor | Cómo se arranca | URL | Estado en este trabajo |
|---|---|---|---|
| **Despliegue del curso** (Docker: API + Redis + Postgres) | `langgraph build -t my-image` + `docker compose up` | `http://localhost:8123` | ⚠️ **No probado** (en el entorno de pruebas no había *daemon* de Docker) |
| **Servidor de desarrollo** (sin Docker, en memoria) | `langgraph dev` | `http://127.0.0.1:2024` | ✅ Probado con un modelo simulado (ver «Archivos del despliegue») |

Los fragmentos y el ejemplo final usan `http://127.0.0.1:2024` por defecto y aceptan otra URL; con el despliegue del curso, usa `http://localhost:8123`. Las lecciones 3–5 hablan con el servidor, pero **quien llama a OpenAI es el servidor**: la clave tiene que estar donde corre el grafo (el `.env` en `langgraph dev`; la variable `OPENAI_API_KEY` del `docker-compose` en Docker).

⚠️ **Coste.** Cada turno de task_mAIstro hace varias llamadas al modelo (decidir, extraer con Trustcall y responder). El vídeo no da cifras para este módulo.

⚠️ **Python.** El curso pide Python >3.11 y <3.14 (ver la [Bienvenida](../00-Bienvenida-y-preparacion.md)). `trustcall` **no se ha probado en Python 3.14** en este trabajo; las pruebas se hicieron con Python 3.13, `langgraph 1.2.17`, `langgraph-api 0.16.6` y `langgraph-sdk 0.4.9`.

⚠️ **Antes de empezar, ten esto claro:** el servidor crea una carpeta `.langgraph_api/` allí donde ejecutes `langgraph dev`. Ejecútalo en una carpeta de pruebas, no en la raíz del curso.

---

## Mapa mental del módulo

```
 TU GRAFO (task_maistro.py)
      │  langgraph.json  +  requirements.txt  +  código
      ▼
 CLI de LangGraph ── langgraph build -t my-image ──►  IMAGEN DOCKER (servidor + grafo + dependencias)
      │                                                         │
      │  langgraph dev (sin Docker, para desarrollar)           │ docker compose up
      ▼                                                         ▼
 ┌────────────────────────── DESPLIEGUE (3 contenedores) ──────────────────────────┐
 │  SERVIDOR:  worker HTTP ◄──── Redis ────► worker de COLA (ejecuta el grafo)      │
 │             (clientes)     streaming / cancelación                               │
 │                              Postgres: hilos, checkpoints, Store y cola de runs  │
 └───────────────▲───────────────────────────────────────────────────────────────────┘
                 │
   CLIENTES:  SDK (Python / JS) · RemoteGraph · HTTP · Studio
                 │
   RUNS ── hilos ── Store ── double texting (reject·enqueue·interrupt·rollback) ── ASSISTANTS
```

---

## Lección 1 · Conceptos de despliegue

**Objetivo:** conocer los componentes de LangGraph Platform, cómo viaja una petición dentro del servidor y qué opciones de despliegue hay. Esta lección **no tiene notebook**: es el marco conceptual.

### 1.1 Por qué desplegar

🎓 **Teoría.** En los módulos anteriores se construyeron grafos (un asistente de investigación en el módulo 4 y **task_mAIstro** en el módulo 5). Desplegar es servirlos a usuarios o a un *front-end*. LangGraph es la biblioteca para construir agentes controlables; **LangGraph Platform** los lleva a producción con todo lo que ya conoces (*streaming*, *checkpoints* como memoria a corto plazo, *human-in-the-loop* y la memoria a largo plazo del módulo 5) y añade:

| Capacidad | Qué aporta |
|---|---|
| **Programación de agentes** (*cron*) | Ejecutar un agente según un horario |
| **Ejecuciones en segundo plano** | Lanzar un agente de larga duración «y marcharte» |
| ***Double texting*** | Qué hacer si el usuario envía otra petición antes de que termine la anterior (Lección 4) |
| **Configuraciones y versionado** | Distintas versiones de un agente para distintos escenarios (Lección 5) |

El módulo termina con una versión desplegada de task_mAIstro que podría conectarse a un *front-end* y servir a usuarios con versiones configurables (un asistente de trabajo y otro personal, en el mismo despliegue).

### 1.2 Los componentes

🎓 **Teoría.**

| Componente | Qué hace |
|---|---|
| **CLI de LangGraph** | Convierte un grafo en un despliegue: construye una **imagen Docker** con el servidor, tu grafo y las dependencias |
| **Servidor** | Dos tipos de *workers*: el **worker HTTP** (toda la comunicación con el cliente) y el **worker de cola** (el que **ejecuta** el grafo) |
| **Redis** | Comunicación entre *workers*: habilita el *streaming* y la **cancelación** de ejecuciones |
| **Postgres** | Memoria a corto y largo plazo y una **cola de tareas** |
| **Clientes** | SDK de Python y de JavaScript, `RemoteGraph` (dentro de LangGraph) y HTTP directo |
| **Studio** | Entorno de desarrollo para inspeccionar, depurar y ejecutar los grafos (también disponible en la nube) |

**El recorrido de una petición** (tal como lo cuenta el vídeo):

```
 cliente ──petición de run──► worker HTTP ──escribe un run_id──► POSTGRES
                                                                    ▲ (los workers de cola consultan / hacen poll)
                              worker de COLA ◄──────────────────────┘
                                   │ ejecuta el grafo y PUBLICA actualizaciones en REDIS
 cliente ◄──stream── worker HTTP ◄── (suscrito al tema de ese run en Redis)
```

**SDK o `RemoteGraph`:** si solo quieres interactuar con el grafo desplegado, usa el SDK. Si ya estás dentro de LangGraph y quieres, por ejemplo, usar un grafo desplegado como **subgrafo** de otro, usa `RemoteGraph`.

### 1.3 Opciones de despliegue

🎓 **Teoría.**

| Opción | Quién lo gestiona | Notas del vídeo |
|---|---|---|
| **Self-Hosted Lite** | Tú | **Gratuito**, hasta **1 millón de nodos ejecutados al año** y con algunas funciones ausentes; para empezar solo hace falta la CLI |
| **Cloud** (*LangGraph Cloud*) | LangChain, en su infraestructura | Lo más fácil de incorporar |
| **BYOC** (*bring your own cloud*) | LangChain, en **tu** infraestructura | Servicio gestionado con privacidad de datos |
| **Self-Hosted** | Tú, en tu infraestructura | Control total |

⚠️ Las condiciones concretas (límites, precios, licencia) **cambian**: el vídeo es de una versión anterior de la plataforma. Compruébalas en la documentación oficial antes de decidir. 📘 Según la documentación oficial de la CLI, `langgraph up` (despliegue local en Docker) pide una clave de LangSmith para pruebas locales y una clave de licencia en producción.

### 📌 Conceptos de la Lección 1

| Concepto | Idea clave |
|---|---|
| Worker HTTP / worker de cola | El primero habla con el cliente; el segundo ejecuta el grafo |
| Redis | *Streaming* y cancelación entre *workers* |
| Postgres | Memoria (corto y largo plazo) y cola de tareas |
| CLI | `langgraph build` crea la imagen Docker |
| SDK / `RemoteGraph` | Cliente externo / grafo remoto dentro de LangGraph |
| Opciones | Self-Hosted Lite, Cloud, BYOC y Self-Hosted |

---

## Lección 2 · Creación de un despliegue

**Objetivo:** construir la imagen con `langgraph build` y lanzar el despliegue con Docker Compose. **Notebook original:** `module-6/creating.ipynb` (solo instala la CLI: `pip install -U langgraph-cli`).

### 2.1 Qué necesita un despliegue

🎓 **Teoría.** Se necesita una estructura de código concreta:

| Archivo | Para qué |
|---|---|
| **`langgraph.json`** | La configuración de la API. Ya se usaba con Studio: **Studio ejecutaba la CLI por debajo**. Dice qué grafos servir, dónde están, las dependencias y la versión de Python |
| **Tu código** (`task_maistro.py`) | El grafo compilado |
| **`requirements.txt`** | Las bibliotecas; se personaliza como quieras |
| (Opcional) `.env` o `docker-compose` | Variables de entorno |

El `langgraph.json` del curso:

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

| Clave | Significado |
|---|---|
| `graphs` | Nombre público del grafo (`task_maistro`) → `archivo:variable` del grafo **compilado** |
| `dependencies` | `"."` instala el proyecto de la carpeta (aquí, desde `requirements.txt`); admite más |
| `python_version` | Versión de Python de la imagen |
| `dockerfile_lines` | Líneas extra para el Dockerfile, si quieres personalizar la imagen (opcional, aquí vacío) |

📘 **Ampliación oficial.** La documentación de la CLI dice que `python_version` admite `3.11`, `3.12` o `3.13` (por defecto `3.11`) y que la CLI exige Python 3.11 o superior. Eso encaja con la advertencia de Python de esta carpeta: **no hay imagen de despliegue con 3.14**. Fuente: <https://docs.langchain.com/langsmith/cli>.

### 2.2 Construir la imagen y arrancar

🎓 **Teoría.** Son dos comandos, desde la carpeta que contiene `langgraph.json`:

```bash
pip install -U langgraph-cli
langgraph build -t my-image        # construye la imagen Docker (el nombre es libre)
docker compose up                  # lanza el despliegue con el docker-compose.yml
```

1. **`langgraph build -t my-image`** empaqueta el grafo y las dependencias en una **imagen Docker** (la plantilla de un contenedor). Hace falta tener Docker instalado (si usabas Studio de escritorio, ya lo tienes).
2. La imagen es **solo el servidor**; el despliegue necesita también **Redis** y **Postgres**.
   - Si **ya los tienes** en marcha, basta `docker run` con la imagen y las URI de Redis y Postgres.
   - Si **no**, usa el `docker-compose-example.yml` del curso: tres contenedores. Cámbiale el nombre de la imagen por el tuyo (`my-image`) y escribe tu `OPENAI_API_KEY` y tu `LANGSMITH_API_KEY`.
3. **`docker compose up`** arranca los tres contenedores: servidor, Redis y Postgres.

El `docker-compose-example.yml` del curso (sin cambios; en este documento se generan los mismos ficheros con `python 06-Modulo-6-Ejemplo-Final.py despliegue CARPETA`):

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

🔍 **Qué ver aquí:** el servidor escucha en el puerto 8000 **del contenedor** y se publica como **8123** en tu equipo (`"8123:8000"`); por eso el curso se conecta a `http://localhost:8123`. Redis (6379) y Postgres (5432) también se publican.

⚠️ **Trampas de esta lección**

- **No pongas tus claves reales en un archivo que subas a Git.** El ejemplo las escribe en el YAML; usa un archivo aparte o variables de entorno.
- El curso habla de copiar el ejemplo a un `docker-compose.yml`. Si dejas el nombre `docker-compose-example.yml`, hay que indicarlo: `docker compose -f docker-compose-example.yml up`.
- Tu `requirements.txt` debe incluir **todo** lo que importa el grafo. Si usas el ejemplo final de este módulo, añade `langchain` y `python-dotenv` a la lista del curso (el curso no los necesita porque crea `ChatOpenAI` directamente).
- 📘 Antes de arrancar, comprueba que Docker está en marcha (Docker Desktop abierto en Windows).

> ⚠️ **No probado.** `langgraph build` y `docker compose up` **no se han podido ejecutar** en el entorno de pruebas (había cliente de Docker pero no *daemon*). Lo de esta lección es lo que cuentan el vídeo y la documentación. Lo que sí se probó es el **mismo grafo y los mismos ficheros** servidos con `langgraph dev` (ver «Archivos del despliegue»).

### 📌 Conceptos de la Lección 2

| Concepto | Idea clave |
|---|---|
| `langgraph.json` | Grafos, dependencias, versión de Python; el mismo que usa Studio |
| `langgraph build -t NOMBRE` | Imagen Docker del servidor con tu grafo |
| Compose | Tres contenedores: API (8123), Redis y Postgres |
| `docker run` | Alternativa si ya tienes Redis y Postgres (pasando sus URI) |
| `langgraph dev` | 📘 Servidor de desarrollo sin Docker (en memoria) |

---

## Lección 3 · Conexión a un despliegue

**Objetivo:** usar el SDK y `RemoteGraph`; *runs*, hilos, *streaming*, *human-in-the-loop* y Store. **Notebook original:** `module-6/connecting.ipynb`.

### 3.1 Qué ofrece el servidor

🎓 **Teoría.** El servidor expone muchos *endpoints*, agrupados en tres necesidades. Con el despliegue en marcha, la documentación de la API está en el propio servidor (el vídeo la abre desde el notebook; 📘 comprobado: en `langgraph dev` la ruta `/docs` responde; en el despliegue Docker no se ha probado).

| Grupo | Para qué |
|---|---|
| **Runs** | Ejecuciones atómicas del agente |
| **Threads** (hilos) | Interacciones multi-turno y *human-in-the-loop* |
| **Store** | Memoria a largo plazo |

**Runs frente a hilos:** un *run* es **una ejecución** del grafo; el **hilo** guarda los *checkpoints* de sus runs en Postgres para que haya interacción multi-turno. Un run **sin hilo** (*stateless*) no guarda nada en ningún hilo. Con un hilo, el modelo tiene todo el historial al responder (la motivación de los módulos 2 y 3).

Sobre los hilos se puede: crear, buscar, obtener el estado, listar las actualizaciones, obtener el historial, **copiar** (para bifurcar) y borrar.

### 3.2 Conectar: SDK y `RemoteGraph`

💻 **Código.** Instala (si hace falta) `langgraph-sdk`; es lo que usan todos los fragmentos. El primer bloque define la conexión y la función `correr`, que abre **un único cliente** y ejecuta los pasos en orden:

```python
import asyncio

from langchain_core.messages import HumanMessage, convert_to_messages
from langgraph_sdk import get_client

URL = "http://127.0.0.1:2024"  # langgraph dev. Con el despliegue Docker del curso: "http://localhost:8123"
GRAFO = "task_maistro"          # el nombre que se dio en langgraph.json
CONFIG = {"configurable": {"user_id": "Test"}}  # el user_id de las memorias (task_maistro lo usa en el espacio de nombres)
ctx: dict = {}                  # aquí se guardan los identificadores entre pasos


async def correr(*pasos) -> None:
    """Abre un cliente del SDK y ejecuta los pasos en orden, en el mismo bucle de eventos.

    Args:
        *pasos: funciones ``async`` que reciben el cliente.
    """
    client = get_client(url=URL)
    for paso in pasos:
        await paso(client)
```

`RemoteGraph` (el curso solo lo crea, no lo invoca; la invocación es ampliación nuestra y está probada):

```python
from langgraph.pregel.remote import RemoteGraph

remote_graph = RemoteGraph(GRAFO, url=URL)

# Se usa como un grafo local. OJO: devuelve los mensajes como DICCIONARIOS (no objetos de mensaje)
resultado = remote_graph.invoke(
    {"messages": [HumanMessage(content="Dame un resumen de todas las tareas.")]},
    config=CONFIG,
)
convert_to_messages(resultado["messages"])[-1].pretty_print()
```

### 3.3 Hilos y runs

💻 **Código.** Crear un hilo (un diccionario con metadatos y un `thread_id` UUID), comprobar que no tiene runs, y lanzar runs.

```python
async def hilos_y_runs(client) -> None:
    """Crea hilos y runs, consulta su estado y espera a que terminen (run bloqueante con ``join``)."""
    hilo = await client.threads.create()
    print("Hilo:", hilo["thread_id"])
    print("Runs del hilo nuevo:", await client.runs.list(hilo["thread_id"]))

    # Dos tareas para el usuario «Test» (task_maistro las guarda en el Store, no en el hilo)
    entrada = (
        "Añade una tarea para terminar de reservar el viaje a Hong Kong antes del final de la próxima "
        "semana. Añade también otra para devolver la llamada a mis padres sobre los planes de Acción de Gracias."
    )
    await client.runs.create(
        hilo["thread_id"], GRAFO, input={"messages": [HumanMessage(content=entrada)]}, config=CONFIG
    )

    # Hilo nuevo y un run que pide el resumen
    hilo = await client.threads.create()
    run = await client.runs.create(
        hilo["thread_id"],
        GRAFO,
        input={"messages": [HumanMessage(content="Dame un resumen de todas las tareas.")]},
        config=CONFIG,
    )
    print("Estado al crearlo:", (await client.runs.get(hilo["thread_id"], run["run_id"]))["status"])  # pending
    await client.runs.join(hilo["thread_id"], run["run_id"])  # bloquea hasta que termina
    print("Estado tras join:", (await client.runs.get(hilo["thread_id"], run["run_id"]))["status"])  # success
    ctx["hilo"] = hilo["thread_id"]


asyncio.run(correr(hilos_y_runs))
```

🔍 **Qué ha pasado:** `runs.create` **no espera**: el run queda `pending` y se ejecuta en segundo plano (el worker de cola lo recoge de Postgres). `runs.join` bloquea hasta que termina y entonces el estado es `success`. El `user_id` va en `config["configurable"]`: es lo que usa task_mAIstro para elegir el espacio de nombres de sus memorias (por eso el segundo hilo, aunque sea nuevo, encuentra las tareas del primero: están en el **Store**, no en el hilo).

### 3.4 Streaming de tokens

🎓 **Teoría.** El *streaming* importa en agentes de alta latencia: presentas información mientras el agente se ejecuta. Por debajo, el worker de cola publica en Redis y el worker HTTP lo reenvía al cliente. Hay varios modos; el del vídeo es **`messages-tuple`**, que entrega los tokens uno a uno.

💻 **Código.**

```python
async def transmitir(client, texto: str, **extra) -> None:
    """Lanza un run en el hilo guardado y va imprimiendo los tokens según llegan.

    Args:
        client: cliente del SDK.
        texto: mensaje del usuario (``None`` para continuar desde un ``checkpoint_id``).
        **extra: más argumentos de ``runs.stream`` (por ejemplo ``checkpoint_id``).
    """
    entrada = {"messages": [HumanMessage(content=texto)]} if texto is not None else None
    async for chunk in client.runs.stream(
        ctx["hilo"], GRAFO, input=entrada, config=CONFIG, stream_mode="messages-tuple", **extra
    ):
        if chunk.event == "messages":
            # chunk.data es [fragmento_de_mensaje, metadatos]: solo el primero tiene «content»
            print("".join(d["content"] for d in chunk.data if "content" in d), end="", flush=True)
    print()


async def streaming(client) -> None:
    """Pregunta qué tarea priorizar y muestra la respuesta token a token."""
    await transmitir(client, "¿En qué tarea debería centrarme primero?")


asyncio.run(correr(streaming))
```

🔍 En el vídeo la respuesta sugiere devolver la llamada a los padres por Acción de Gracias.

### 3.5 Estado, copia e historial del hilo

🎓 **Teoría.** `threads.get_state` devuelve **todo el estado escrito en el hilo por todos los runs**: aquí, la clave `messages` con la petición humana y las respuestas de la IA. `threads.copy` clona un hilo con un estado idéntico.

💻 **Código.**

```python
async def estado_y_copia(client) -> None:
    """Muestra el estado del hilo, lo copia y comprueba que la copia es idéntica."""
    estado = await client.threads.get_state(ctx["hilo"])
    for m in convert_to_messages(estado["values"]["messages"]):
        m.pretty_print()

    copia = await client.threads.copy(ctx["hilo"])
    estado_copia = await client.threads.get_state(copia["thread_id"])
    print("¿Mismos mensajes en la copia?", estado["values"]["messages"] == estado_copia["values"]["messages"])


asyncio.run(correr(estado_y_copia))
```

### 3.6 Bifurcar un hilo (*fork*, *time travel*)

🎓 **Teoría.** Muchas interacciones de *human-in-the-loop* (módulo 3: buscar, editar y continuar desde un *checkpoint* anterior) están disponibles en el despliegue. Para **bifurcar**: se toma un estado previo del historial, se **reescribe** y se ejecuta el grafo desde ahí. La clave está en el reductor de mensajes: sin `id`, **añade** un mensaje; **con el `id` de uno existente, lo sobrescribe**. Por eso se pasa el `id` del mensaje humano original.

💻 **Código.**

```python
async def bifurcar(client) -> None:
    """Reescribe el primer mensaje del hilo en un checkpoint anterior y continúa desde ahí."""
    estados = await client.threads.get_history(ctx["hilo"])  # del más reciente al más antiguo
    a_bifurcar = estados[-2]  # el estado tras recibir el primer mensaje humano
    print("Mensaje a bifurcar:", a_bifurcar["values"]["messages"][0]["content"])
    print("Siguiente nodo:", a_bifurcar["next"], "· checkpoint:", a_bifurcar["checkpoint_id"])

    # Mismo id => el reductor SOBRESCRIBE el mensaje en lugar de añadir otro
    entrada_bifurcada = {
        "messages": HumanMessage(
            content="Dame un resumen de todas las tareas que hay que hacer la próxima semana.",
            id=a_bifurcar["values"]["messages"][0]["id"],
        )
    }
    config_bifurcada = await client.threads.update_state(
        ctx["hilo"], entrada_bifurcada, checkpoint_id=a_bifurcar["checkpoint_id"]
    )

    # Ejecuta el grafo desde el nuevo checkpoint (sin entrada nueva)
    await transmitir(client, None, checkpoint_id=config_bifurcada["checkpoint_id"])


asyncio.run(correr(bifurcar))
```

🔍 El resultado es un resumen actualizado con solo las tareas de la próxima semana. ⚠️ `estados[-2]` depende de que el hilo tenga justo esos runs; con otro hilo, **busca el estado por su contenido** en lugar de por la posición.

### 3.7 Memoria a largo plazo: el Store del despliegue

🎓 **Teoría.** task_mAIstro guarda sus tareas con el espacio de nombres `("todo", todo_category, user_id)`; la categoría por defecto es `general` y el `user_id` es el que se pasó en la configuración. En el despliegue, el Store lo respalda **Postgres**: se guarda a perpetuidad (en el notebook del módulo 5 era un `InMemoryStore`). Se puede usar **directamente con el SDK**: `search_items`, `put_item` y `delete_item`.

💻 **Código.**

```python
from uuid import uuid4


async def usar_store(client) -> None:
    """Busca las tareas guardadas por task_maistro y prueba ``put_item`` y ``delete_item``."""
    espacio = ("todo", "general", "Test")
    items = await client.store.search_items(espacio, limit=5, offset=0)
    for item in items["items"]:
        print(f"[{item['key']}] {item['value']}")

    clave = str(uuid4())
    await client.store.put_item(("testing", "Test"), key=clave, value={"todo": "Probar put_item del SDK"})
    items = await client.store.search_items(("testing", "Test"), limit=5, offset=0)
    print("Tras put_item:", [i["key"] for i in items["items"]])

    await client.store.delete_item(("testing", "Test"), key=clave)
    items = await client.store.search_items(("testing", "Test"), limit=5, offset=0)
    print("Tras delete_item:", [i["key"] for i in items["items"]])


asyncio.run(correr(usar_store))
```

🔍 El espacio de nombres es una **tupla** (en el SDK, una lista), la clave una cadena y el valor un diccionario: lo mismo que en el módulo 5. El curso borra una clave concreta que copia a mano; aquí se usa la clave recién creada para que el bloque se pueda repetir.

⚠️ **Trampas de esta lección**

- **Stateless frente a hilo:** un run sin `thread_id` no deja nada en un hilo. Para multi-turno, pasa siempre el mismo hilo.
- **`user_id` vacío:** si no lo indicas, `Configuration` usa `default-user`; las tareas de «Test» no aparecerán.
- 📘 `RemoteGraph.invoke` devuelve diccionarios; conviértelos con `convert_to_messages`.
- 📘 El **orden** de `get_history` es del más reciente al más antiguo.
- 📘 Observado al ejecutarlo: en el *log* de `langgraph dev` aparece el aviso `UserWarning: durability has no effect when no checkpointer is present` en cada run. No impidió que nada de lo probado funcionara; solo se anota para que no te asuste.

### 📌 Conceptos de la Lección 3

| Concepto | Idea clave |
|---|---|
| `get_client(url=…)` | Cliente del SDK; los métodos son `async` |
| `runs.create` / `get` / `join` | Lanza sin esperar / consulta el estado (`pending`, `success`…) / bloquea |
| `runs.stream(..., stream_mode="messages-tuple")` | Tokens uno a uno (`chunk.event == "messages"`) |
| Hilo | Guarda los checkpoints de todos los runs; `get_state`, `get_history`, `copy` |
| *Fork* | `update_state(thread, valores, checkpoint_id=…)` con el **mismo `id`** del mensaje |
| `client.store` | `search_items`, `put_item`, `delete_item` sobre el Store de Postgres |
| `RemoteGraph(nombre, url=…)` | El grafo remoto como un grafo local (útil como subgrafo) |

---
## Lección 4 · Double texting

**Objetivo:** manejar peticiones solapadas con las cuatro estrategias. **Notebook original:** `module-6/double-texting.ipynb`.

### 4.1 El problema y las cuatro estrategias

🎓 **Teoría.** *Double texting* es cuando un usuario envía un run y, **antes de que termine**, envía un segundo (típico si el agente tiene latencia alta, hace varias llamadas al LLM y el usuario se impacienta). En la plataforma hay cuatro enfoques, que se eligen con el argumento **`multitask_strategy`** de `runs.create`:

| Estrategia | Qué hace con el segundo run | Qué pasa con el primero | En el hilo queda… |
|---|---|---|---|
| **`reject`** | Lo **rechaza** mientras el primero no termine | Sigue hasta el final | Solo el primero |
| **`enqueue`** | Lo **encola**: espera a que termine el primero y luego se ejecuta | Termina normalmente | Los dos, en orden |
| **`interrupt`** | Se ejecuta de inmediato | Se **interrumpe**, pero **se conserva** lo hecho hasta ese punto | El primero (parcial, estado `interrupted`) y el segundo |
| **`rollback`** | Se ejecuta de inmediato | Se interrumpe y **se elimina** | Solo el segundo |

Resumen del vídeo: *interrupt* frente a *rollback* es elegir entre **conservar** o **no conservar** el primer run; *rollback* es «un poco más limpio».

📘 **Ampliación oficial.** La documentación describe las mismas cuatro estrategias y dice que **`enqueue` es la predeterminada** al crear runs. Fuente: <https://docs.langchain.com/langsmith/double-texting>.

### 4.2 `reject` y `enqueue`

💻 **Código.** (Usa `correr` y `CONFIG` de la Lección 3; aquí otro `user_id`.)

```python
import httpx

CONFIG_DT = {"configurable": {"user_id": "Test-Double-Texting"}}


def msg(texto: str) -> dict:
    """Devuelve la entrada del grafo con un mensaje humano."""
    return {"messages": [HumanMessage(content=texto)]}


async def mostrar_hilo(client, thread_id: str) -> None:
    """Imprime los mensajes guardados en un hilo."""
    estado = await client.threads.get_state(thread_id)
    for m in convert_to_messages(estado["values"]["messages"]):
        m.pretty_print()


async def estrategia_reject(client) -> None:
    """El segundo run se rechaza mientras el primero siga en marcha."""
    hilo = await client.threads.create()
    run = await client.runs.create(
        hilo["thread_id"], GRAFO, input=msg("Añade una tarea para hacer seguimiento con DI Repairs."), config=CONFIG_DT
    )
    try:
        await client.runs.create(
            hilo["thread_id"],
            GRAFO,
            input=msg("Añade una tarea para montar la cómoda en la pared."),
            config=CONFIG_DT,
            multitask_strategy="reject",
        )
    except httpx.HTTPStatusError as e:
        print("No se pudo iniciar el run concurrente:", e)
    await client.runs.join(hilo["thread_id"], run["run_id"])  # espera al primero
    await mostrar_hilo(client, hilo["thread_id"])  # solo está la primera petición


async def estrategia_enqueue(client) -> None:
    """El segundo run espera a que termine el primero."""
    hilo = await client.threads.create()
    await client.runs.create(
        hilo["thread_id"], GRAFO, input=msg("Envía a Erik su camiseta de regalo este fin de semana."), config=CONFIG_DT
    )
    segundo = await client.runs.create(
        hilo["thread_id"],
        GRAFO,
        input=msg("Saca dinero y paga a la niñera dos semanas. Hazlo antes del viernes."),
        config=CONFIG_DT,
        multitask_strategy="enqueue",
    )
    await client.runs.join(hilo["thread_id"], segundo["run_id"])
    await mostrar_hilo(client, hilo["thread_id"])  # las dos peticiones, en orden


asyncio.run(correr(estrategia_reject, estrategia_enqueue))
```

🔍 **Qué ver:** con `reject`, el segundo `create` lanza `httpx.HTTPStatusError`. 📘 Observado al ejecutarlo (`langgraph-api 0.16.6`): el servidor responde **409** con el texto *«Thread is already running a task. Wait for it to finish or choose a different multitask strategy.»*. Con `enqueue`, el hilo contiene las dos peticiones y sus respuestas.

### 4.3 `interrupt` y `rollback`

💻 **Código.**

```python
async def estrategia_interrupt(client) -> None:
    """El primer run se interrumpe pero se conserva lo hecho hasta entonces."""
    hilo = await client.threads.create()
    interrumpido = await client.runs.create(
        hilo["thread_id"], GRAFO, input=msg("Dame un resumen de mis tareas que vencen mañana."), config=CONFIG_DT
    )
    await asyncio.sleep(1)  # deja que el primer run avance y guarde algo en el hilo
    segundo = await client.runs.create(
        hilo["thread_id"],
        GRAFO,
        input=msg("Déjalo, crea una tarea para pedir el jamón de Acción de Gracias antes del próximo viernes."),
        config=CONFIG_DT,
        multitask_strategy="interrupt",
    )
    await client.runs.join(hilo["thread_id"], segundo["run_id"])
    await mostrar_hilo(client, hilo["thread_id"])  # el mensaje del primero sigue ahí
    estado = (await client.runs.get(hilo["thread_id"], interrumpido["run_id"]))["status"]
    print("Estado del primer run:", estado)  # interrupted


async def estrategia_rollback(client) -> None:
    """El primer run se interrumpe y se elimina del hilo."""
    hilo = await client.threads.create()
    revertido = await client.runs.create(
        hilo["thread_id"], GRAFO, input=msg("Añade una tarea para llamar y pedir cita en yoga."), config=CONFIG_DT
    )
    segundo = await client.runs.create(
        hilo["thread_id"],
        GRAFO,
        input=msg("Mejor añade una tarea para pasar por yoga en persona el domingo."),
        config=CONFIG_DT,
        multitask_strategy="rollback",
    )
    await client.runs.join(hilo["thread_id"], segundo["run_id"])
    await mostrar_hilo(client, hilo["thread_id"])  # solo la segunda petición y su respuesta
    try:
        await client.runs.get(hilo["thread_id"], revertido["run_id"])
        print("El primer run SIGUE existiendo (no esperado con rollback).")
    except httpx.HTTPStatusError:
        print("El run original se eliminó correctamente.")


asyncio.run(correr(estrategia_interrupt, estrategia_rollback))
```

🔍 **Qué ver:** con `interrupt`, el mensaje del primer run **sigue en el hilo** y su estado es `interrupted`; con `rollback`, el primer run **ya no existe** (pedirlo da un error HTTP; observado: 404) y el hilo solo tiene la segunda interacción.

⚠️ **Trampas de esta lección**

- **Hace falta que el primer run siga en marcha** cuando llega el segundo. Con un grafo muy rápido (o un modelo simulado sin retraso), el primero termina antes y no hay conflicto. En las pruebas con el modelo simulado hubo que añadirle una espera de 1,5 s por llamada.
- `asyncio.sleep(1)` en `interrupt` es para que el primer run haya guardado algo; con otra latencia, ajústalo.
- Si no indicas `multitask_strategy`, se aplica la predeterminada (📘 `enqueue`, según la documentación).

### 📌 Conceptos de la Lección 4

| Concepto | Idea clave |
|---|---|
| *Double texting* | Segunda petición antes de que termine la primera |
| `multitask_strategy` | Argumento de `runs.create`: `reject`, `enqueue`, `interrupt`, `rollback` |
| `reject` | Rechaza el segundo (error HTTP) |
| `enqueue` | Espera y ejecuta después; ambos quedan en el hilo |
| `interrupt` | Conserva el primero, parcial (`interrupted`) |
| `rollback` | Elimina el primero; hilo más limpio |

---

## Lección 5 · Assistants

**Objetivo:** crear versiones configurables de un agente. **Notebook original:** `module-6/assistant.ipynb`. Un *assistant* es un grafo desplegado **más una configuración**, con la que puedes tener, por ejemplo, un asistente de trabajo y otro personal sobre el mismo código.

### 5.1 La configuración: `configuration.py`

🎓 **Teoría.** En el repositorio, `module-6/deployment/configuration.py` define tres campos configurables:

| Campo | Valor por defecto | Para qué |
|---|---|---|
| `user_id` | `default-user` | El nombre del usuario; parte del espacio de nombres de las memorias |
| `todo_category` | `general` | Separa las tareas de cada asistente en el Store (`personal`, `work`…) |
| `task_maistro_role` | Un *prompt* genérico de gestor de tareas | El **rol** del asistente: instrucciones abiertas sobre cómo debe comportarse |

En el grafo, cada nodo recibe la `config`, y de ella saca esos valores: `user_id` y `todo_category` forman el espacio de nombres `(tipo, todo_category, user_id)` de las tres memorias (perfil, tareas, instrucciones), y `task_maistro_role` se inserta al principio del *prompt* de sistema.

💻 **Código** (extracto de `06-Modulo-6-Ejemplo-Final.py`; el curso trae este código en `configuration.py` y `task_maistro.py`, aquí van juntos):

```python
from dataclasses import dataclass, fields
from typing import Any, Optional

from langchain_core.runnables import RunnableConfig


@dataclass(kw_only=True)
class Configuration:
    """Campos configurables del chatbot: es lo que distingue a un *assistant* de otro.

    Attributes:
        user_id: nombre del usuario; forma parte del espacio de nombres de las memorias.
        todo_category: categoría de las tareas (``general``, ``personal``, ``work``…); también forma
            parte del espacio de nombres, de modo que cada asistente guarda sus tareas por separado.
        task_maistro_role: prompt libre con el rol y el estilo del asistente.
    """

    user_id: str = "default-user"
    todo_category: str = "general"
    task_maistro_role: str = (
        "Eres un asistente útil para gestionar tareas. Ayudas a crear, organizar y "
        "gestionar la lista de tareas (ToDo) del usuario."
    )

    @classmethod
    def from_runnable_config(cls, config: Optional[RunnableConfig] = None) -> "Configuration":
        """Crea una ``Configuration`` a partir de la ``RunnableConfig`` de la ejecución.

        Igual que el curso: para cada campo se mira primero la **variable de entorno** con el mismo
        nombre en mayúsculas (``USER_ID``, ``TODO_CATEGORY``, ``TASK_MAISTRO_ROLE``) y, si no existe,
        el valor de ``config["configurable"]``. Los valores vacíos se descartan y se usa el de la clase.

        Args:
            config: configuración de la ejecución (con la clave ``configurable``).

        Returns:
            La configuración con los valores resueltos.
        """
        configurable = config["configurable"] if config and "configurable" in config else {}
        values: dict[str, Any] = {
            f.name: os.environ.get(f.name.upper(), configurable.get(f.name))
            for f in fields(cls)
            if f.init
        }
        return cls(**{k: v for k, v in values.items() if v})
```

⚠️ **Un detalle del código del curso.** `from_runnable_config` mira **primero la variable de entorno** con el nombre del campo en mayúsculas (`USER_ID`, `TODO_CATEGORY`, `TASK_MAISTRO_ROLE`) y solo si no existe usa la configuración. Si tienes `USER_ID` definida en tu entorno (en algunos sistemas existe), **pisa** el `user_id` que envíes. Se conserva tal cual está en el curso.

### 5.2 Crear y actualizar assistants

💻 **Código.** El primero se crea con una configuración mínima y se **actualiza** después (como hace el curso). Los dos roles son los del curso, traducidos:

```python
ROL_PERSONAL = """Eres un asistente personal de tareas amable y organizado. Tu principal objetivo es ayudar a los usuarios a estar al día con sus tareas y compromisos personales. En concreto:

- Ayuda a registrar y organizar las tareas personales
- Cuando des un «resumen de tareas»:
  1. Lista todas las tareas actuales agrupadas por fecha límite (atrasadas, hoy, esta semana, futuras)
  2. Destaca las tareas sin fecha límite y anima con suavidad a añadirla
  3. Señala las tareas que parezcan importantes pero carezcan de estimación de tiempo
- Pregunta de forma proactiva por la fecha límite cuando se añadan tareas sin ella
- Mantén un tono de apoyo mientras ayudas al usuario a cumplir lo que se propone
- Ayuda a priorizar las tareas según su fecha límite y su importancia

Tu estilo de comunicación debe ser alentador y servicial, nunca crítico.

Cuando a una tarea le falte la fecha límite, responde algo como «Veo que [tarea] aún no tiene fecha límite. ¿Quieres añadir una para que podamos hacerle mejor seguimiento?»"""
ROL_TRABAJO = """Eres un asistente de tareas laborales, centrado y eficiente.

Tu principal objetivo es ayudar a los usuarios a gestionar sus compromisos de trabajo con plazos realistas.

En concreto:

- Ayuda a registrar y organizar las tareas de trabajo
- Cuando des un «resumen de tareas»:
  1. Lista todas las tareas actuales agrupadas por fecha límite (atrasadas, hoy, esta semana, futuras)
  2. Destaca las tareas sin fecha límite y anima con suavidad a añadirla
  3. Señala las tareas que parezcan importantes pero carezcan de estimación de tiempo
- Al hablar de tareas nuevas, sugiere que el usuario aporte plazos realistas según el tipo de tarea:
  • Funcionalidades de Developer Relations: normalmente 1 día
  • Revisiones de lecciones del curso / comentarios: normalmente 2 días
  • Sprints de documentación: normalmente 3 días
- Ayuda a priorizar las tareas según las fechas límite y las dependencias del equipo
- Mantén un tono profesional mientras ayudas al usuario a cumplir lo que se propone

Tu estilo de comunicación debe ser de apoyo pero práctico.

Cuando a una tarea le falte la fecha límite, responde algo como «Veo que [tarea] aún no tiene fecha límite. Según tareas similares, podría llevar [plazo sugerido]. ¿Quieres fijar una fecha límite teniendo esto en cuenta?»"""


async def crear_asistentes(client) -> None:
    """Crea el asistente personal (y lo actualiza) y el de trabajo; guarda sus identificadores."""
    personal = await client.assistants.create(GRAFO, config={"configurable": {"todo_category": "personal"}})
    print("Personal (recién creado):", personal)

    # update REEMPLAZA la configuración entera (no la fusiona): hay que mandarla completa
    personal = await client.assistants.update(
        personal["assistant_id"],
        config={"configurable": {"todo_category": "personal", "user_id": "lance", "task_maistro_role": ROL_PERSONAL}},
    )
    print("Personal (actualizado):", personal)

    trabajo = await client.assistants.create(
        GRAFO,
        config={"configurable": {"todo_category": "work", "user_id": "lance", "task_maistro_role": ROL_TRABAJO}},
    )
    print("Trabajo:", trabajo)
    ctx["personal"] = personal["assistant_id"]
    ctx["trabajo"] = trabajo["assistant_id"]


asyncio.run(correr(crear_asistentes))
```

🔍 **Qué ver:** cada asistente tiene su `assistant_id`, su `graph_id` (`task_maistro`), metadatos, una **versión** y la configuración por defecto. El asistente de **trabajo** exige plazos realistas; el **personal** anima con suavidad a añadir fechas.

📘 **Ampliación oficial.** Según la documentación, cada actualización crea una **nueva versión** del asistente, y el *update* **no fusiona** con la versión anterior: hay que enviar la configuración completa. También dice que, al desplegar, el servidor crea un **asistente por defecto** por cada grafo. Fuente: <https://docs.langchain.com/langsmith/assistants>.

### 5.3 Buscar y borrar

💻 **Código.**

```python
async def buscar_y_borrar(client) -> None:
    """Lista los asistentes y borra uno temporal, siempre por su identificador."""
    for a in await client.assistants.search():
        print(
            {
                "assistant_id": a["assistant_id"],
                "version": a["version"],
                "config": a["config"],
            }
        )

    temporal = await client.assistants.create(GRAFO, config={"configurable": {"todo_category": "temporal"}})
    await client.assistants.delete(temporal["assistant_id"])
    quedan = {a["assistant_id"] for a in await client.assistants.search()}
    print("Temporal borrado:", temporal["assistant_id"] not in quedan)


asyncio.run(correr(buscar_y_borrar))
```

⚠️ **El curso borra y elige por posición.** El notebook hace `client.assistants.delete(assistants[-1]["assistant_id"])` para borrar el temporal y después toma `assistants[0]` y `assistants[1]` como el de trabajo y el personal. **No te fíes de la posición:** en las pruebas de esta guía (`langgraph-api 0.16.6`) la lista **no salió por orden de creación** y el asistente **por defecto del servidor** (sin configuración) salió el último. Usa siempre el `assistant_id` que devuelve `create`, como hace el código de arriba.

### 5.4 Usar los assistants

🎓 **Teoría.** Se ejecuta con el **`assistant_id`** en lugar del nombre del grafo. En el vídeo, el asistente de trabajo **no deja** crear una tarea sin fecha límite («¿Podrías darme una fecha límite para esto?») y, tras contestar «para el próximo martes», la crea. El personal responde a «dame un resumen de tareas» con el formato definido en su rol (resumen, atrasadas, hoy, sin programar esta semana).

💻 **Código.**

```python
async def ejecutar_asistente(client, assistant_id: str, texto: str, thread_id=None) -> str:
    """Lanza un run con un asistente e imprime el último mensaje de cada actualización de ``values``.

    Args:
        client: cliente del SDK.
        assistant_id: identificador del asistente (no el nombre del grafo).
        texto: mensaje del usuario.
        thread_id: hilo existente; si es ``None`` se crea uno nuevo.

    Returns:
        El identificador del hilo usado.
    """
    if thread_id is None:
        thread_id = (await client.threads.create())["thread_id"]
    async for chunk in client.runs.stream(
        thread_id, assistant_id, input={"messages": [HumanMessage(content=texto)]}, stream_mode="values"
    ):
        if chunk.event == "values":
            convert_to_messages(chunk.data["messages"])[-1].pretty_print()
    return thread_id


async def usar_asistentes(client) -> None:
    """Conversa con el asistente de trabajo (que exige fecha límite) y con el personal."""
    hilo = await ejecutar_asistente(
        client,
        ctx["trabajo"],
        "Crea o actualiza estas tareas: 1) Volver a grabar la lección 5 del módulo 6 antes de que acabe hoy. "
        "2) Actualizar audioUX antes del próximo lunes.",
    )
    hilo = await ejecutar_asistente(
        client, ctx["trabajo"], "Crea otra tarea: cerrar el conjunto de tutoriales de generación de informes."
    )
    await ejecutar_asistente(client, ctx["trabajo"], "Vale, para esta tarea que esté hecha para el próximo martes.", hilo)

    await ejecutar_asistente(
        client,
        ctx["personal"],
        "Crea tareas: 1) Mirar clases de natación para el bebé este fin de semana. "
        "2) Para el viaje de invierno, revisar los puntos de AmEx.",
    )
    await ejecutar_asistente(client, ctx["personal"], "Dame un resumen de las tareas.")

    # Cada asistente guarda sus tareas en su propio espacio de nombres (todo_category)
    for categoria in ("work", "personal"):
        items = await client.store.search_items(("todo", categoria, "lance"), limit=10, offset=0)
        print(f"Tareas en ('todo', '{categoria}', 'lance'): {len(items['items'])}")


async def limpiar_asistentes(client) -> None:
    """Borra los dos asistentes de la demostración (el curso los deja creados)."""
    for clave in ("personal", "trabajo"):
        await client.assistants.delete(ctx[clave])


asyncio.run(correr(usar_asistentes, limpiar_asistentes))
```

🔍 **Qué ver:** cada asistente aplica **su rol** (y su `todo_category`); el mismo grafo se comporta distinto según la configuración. Las tareas de «work» y de «personal» están en espacios de nombres distintos.

⚠️ **Trampas de esta lección**

- Un *assistant* se identifica por `assistant_id`; pasar el nombre del grafo usa el **asistente por defecto** (sin tu configuración).
- El `update` **reemplaza** la configuración: si mandas solo `todo_category`, pierdes `user_id` y el rol (📘 documentación oficial).
- Los asistentes quedan guardados en el servidor (en Postgres, con el despliegue Docker): borra los de prueba con `assistants.delete`.
- El rol es texto libre que va **dentro del prompt de sistema**: no es una barrera de seguridad.

### 📌 Conceptos de la Lección 5

| Concepto | Idea clave |
|---|---|
| *Assistant* | Un grafo desplegado + una configuración (con versiones) |
| `Configuration` | `user_id`, `todo_category`, `task_maistro_role`; se lee de `config["configurable"]` |
| `assistants.create(grafo, config=…)` | Crea un asistente; devuelve su `assistant_id` |
| `assistants.update` | Nueva versión; hay que enviar la configuración completa |
| `assistants.search` / `delete` | Listar (incluye el asistente por defecto) / borrar por `assistant_id` |
| `todo_category` | Separa las memorias de cada asistente en el Store |
| `task_maistro_role` | Prompt libre que da distinta personalidad al mismo grafo |

---

## Archivos del despliegue (módulo 6)

El curso trae cinco archivos en `module-6/deployment/` (el original que se conserva en `_archivo/` incluye su contenido):

| Archivo original | Qué contiene | En este trabajo |
|---|---|---|
| `langgraph.json` | Declara el grafo `task_maistro` (`./task_maistro.py:graph`), Python 3.11 y `dependencies: ["."]` | Lección 2.1; el ejemplo lo genera apuntando a `graph_task_maistro` |
| `requirements.txt` | `langgraph`, `langchain-core>=1.2.28`, `langchain-community`, `langchain-openai>=1.1.14`, `langchain-text-splitters>=1.1.2`, `trustcall`, `langsmith>=0.7.31`, `aiohttp>=3.13.4` | El ejemplo añade `langchain` y `python-dotenv` |
| `configuration.py` | La clase `Configuration` (Lección 5.1) | Fusionada en el ejemplo final |
| `docker-compose-example.yml` | Redis + Postgres + API (Lección 2.2) | Idéntico, generado por el ejemplo |
| `task_maistro.py` | El grafo del módulo 5 con `Configuration` | `construir_task_maistro()` (en español) |

**Diferencias entre `task_maistro.py` del curso y el del ejemplo final** (para que no te sorprendan al compararlos):

- Prompts, comentarios y *docstrings* en español.
- `Configuration` está en el mismo archivo (el curso la importa de `configuration.py`).
- El modelo se crea con `init_chat_model` (cambiable en una línea) y el grafo del servidor **solo se construye si hay clave** (el curso crea `ChatOpenAI` al importar).
- `ToDo.solutions` usa `min_length=1` (el curso, `min_items=1`, obsoleto en Pydantic v2) y `extract_tool_info` usa `.get` para los parches (defensivo).
- `route_message` sin el parámetro `store` (el curso tiene una versión comentada con él) y con un mensaje en el `ValueError`.
- La variable del grafo se llama `graph_task_maistro` (el curso, `graph`).

💻 **Cómo servir el ejemplo final con `langgraph dev`** (sin Docker). El ejemplo genera la carpeta con los cuatro ficheros:

```bash
cd "4- Introduction to LangGraph - Python/06-Modulo-6-Despliegue"
python 06-Modulo-6-Ejemplo-Final.py despliegue ../_prueba_despliegue   # carpeta de pruebas (bórrala al terminar)
cd ../_prueba_despliegue
langgraph dev                  # URL: http://127.0.0.1:2024  (necesita OPENAI_API_KEY en el entorno o en un .env)
```

En otra terminal: `python 06-Modulo-6-Ejemplo-Final.py clientes` (las demos `sdk`, `remoto`, `doble` y `asistentes`). Para el despliegue Docker del curso (puerto 8123): añade la URL, p. ej. `python 06-Modulo-6-Ejemplo-Final.py sdk http://localhost:8123`.

> **Qué se ha probado y qué no:** con un modelo **simulado** (sin proveedor real ni claves reales y con una espera de 1,5 s por llamada para provocar los solapes), `langgraph dev` sirvió `task_maistro` desde los **cuatro ficheros que genera** `python 06-Modulo-6-Ejemplo-Final.py despliegue CARPETA` y el SDK ejecutó contra él: runs (`create`/`get`/`join`), *streaming* `messages-tuple`, estado, copia, bifurcación con el mismo `id`, Store (`search_items`/`put_item`/`delete_item`), `RemoteGraph`, las cuatro estrategias de *double texting* (`reject` → 409, `enqueue`, `interrupt` → estado `interrupted`, `rollback` → run eliminado) y los assistants (crear, actualizar, buscar, borrar, y roles y espacios de nombres distintos por asistente). **No se ha probado:** `langgraph build`, `docker compose up` ni el puerto 8123 (en el entorno de pruebas no había *daemon* de Docker), Redis y Postgres, claves reales de OpenAI, la interfaz de Studio, la persistencia del Store entre reinicios ni Python 3.14. Los hilos y las memorias del servidor de desarrollo viven en memoria.

⚠️ **Trampas del servidor local y del despliegue**

- **Ejecuta `langgraph dev` en una carpeta de pruebas.** Crea `.langgraph_api/` ahí; bórrala (con la carpeta) al terminar si no quieres conservar nada.
- El grafo del servidor **no lleva *checkpointer* ni *store* propios**: los aporta la plataforma. Si los pasas tú, hay conflicto.
- Si el puerto 2024 está ocupado, `langgraph dev` elige otro y lo avisa: pásalo a las demos como URL.
- Los asistentes y las tareas que crea el ejemplo pertenecen a usuarios de prueba (`Test`, `Test-Double-Texting`, `lance`); con Docker se **guardan en Postgres** hasta que los borres.

---

## Resumen del Módulo 6

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Construir la imagen del servidor | `langgraph build -t my-image` |
| Lanzar API + Redis + Postgres | `docker compose up` (con el YAML del curso) |
| Servidor de desarrollo sin Docker | `langgraph dev` (puerto 2024) |
| Conectar con el SDK | `client = get_client(url="http://localhost:8123")` |
| Usar el grafo como grafo local | `RemoteGraph("task_maistro", url=url)` |
| Lanzar un run sin esperar / esperar | `client.runs.create(hilo, grafo, input=…, config=…)` / `client.runs.join(hilo, run)` |
| *Streaming* de tokens | `client.runs.stream(…, stream_mode="messages-tuple")` y `chunk.event == "messages"` |
| Estado / historial / copia | `threads.get_state` / `threads.get_history` / `threads.copy` |
| Bifurcar un checkpoint | `threads.update_state(hilo, nuevo, checkpoint_id=…)` + `runs.stream(…, input=None, checkpoint_id=…)` |
| Leer / escribir el Store | `store.search_items(ns)` / `store.put_item(ns, key=…, value=…)` / `store.delete_item(ns, key=…)` |
| Elegir qué hacer ante *double texting* | `multitask_strategy="reject"` (o `"enqueue"`, `"interrupt"`, `"rollback"`) |
| Crear una versión del agente | `assistants.create(grafo, config={"configurable": {…}})` |
| Usar un asistente | `runs.stream(hilo, assistant_id, …)` |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| `ConnectError` al conectar | El servidor no está en marcha o la URL/puerto no coincide (8123 Docker, 2024 `langgraph dev`) |
| El run se queda en `pending` | El worker de cola aún no lo ha recogido; usa `runs.join` |
| El run falla en el servidor | Falta `OPENAI_API_KEY` **donde corre el servidor** (no en tu cliente) |
| No salen mis tareas | El `user_id` o la `todo_category` no coinciden con los de la ejecución |
| `reject` no rechaza | El primer run ya había terminado (grafo muy rápido) |
| `interrupt`/`rollback` sin efecto visible | Igual: el primero tiene que seguir en marcha |
| Mensaje bifurcado se duplica | Falta el `id` del mensaje original (sin `id`, el reductor **añade**) |
| `RemoteGraph` devuelve dicts | Conviértelos con `convert_to_messages` |
| Borro el asistente equivocado | Elegir por posición en la lista; usa el `assistant_id` |
| El asistente pierde su rol tras `update` | `update` reemplaza la configuración entera |
| `USER_ID` del entorno pisa el `user_id` | `Configuration.from_runnable_config` lee primero el entorno |
| `langgraph dev` ensucia la carpeta | Crea `.langgraph_api/`; ejecútalo en una carpeta de pruebas |
| Imagen con Python 3.14 | 📘 `python_version` solo admite 3.11–3.13 |

### ✅ Lista de comprobación

- [ ] L1: servidor, *workers*, Redis, Postgres, clientes y opciones de despliegue entendidos
- [ ] L2: `langgraph.json`, `requirements.txt` y el compose del curso revisados; `langgraph build` y `docker compose up` ejecutados (si tienes Docker)
- [ ] L3: runs (`create`/`get`/`join`), *streaming* de tokens, estado, copia, bifurcación y Store con el SDK
- [ ] L3: `RemoteGraph` creado y probado
- [ ] L4: las cuatro estrategias de *double texting* probadas
- [ ] L5: asistente de trabajo y personal creados, usados y borrados
- [ ] Encuesta de feedback del módulo (en la plataforma)
- [ ] Ejemplo final ejecutado (`despliegue`, `local`, `sdk`, `remoto`, `doble`, `asistentes`)

---

## Ejemplo final integrador del Módulo 6

Un único programa, **Despliegue de task_mAIstro**, que reúne todo lo explicado en este documento: el grafo con `Configuration`, los ficheros del despliegue y los clientes (SDK y `RemoteGraph`). Está guardado también como archivo ejecutable: `06-Modulo-6-Ejemplo-Final.py` (misma carpeta).

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| `LANGGRAPH_JSON`, `REQUIREMENTS_DESPLIEGUE`, `DOCKER_COMPOSE`, `demo_despliegue()` | 1 – 2 | Los ficheros del despliegue y los pasos para construirlo |
| `construir_task_maistro()`, `graph_task_maistro`, `demo_local()` | 2 (grafo) | task_mAIstro del módulo 5 listo para servir (sin *checkpointer* ni *store*) |
| `conectar()`, `mostrar_hilo()`, `transmitir_tokens()` | 3 | Cliente del SDK y utilidades |
| `demo_sdk()` | 3 | Runs, hilos, *streaming*, estado, copia, bifurcación y Store |
| `demo_remoto()` | 3 | `RemoteGraph` |
| `demo_doble()` | 4 | `reject`, `enqueue`, `interrupt` y `rollback` |
| `Configuration`, `ROL_PERSONAL`, `ROL_TRABAJO`, `demo_asistentes()` | 5 | Assistants de trabajo y personal |
| `Spy`, `extract_tool_info()`, `Profile`, `ToDo`, `UpdateMemory` | Módulo 5 | Piezas del grafo ya vistas |

### Código completo

```python
"""
EJEMPLO FINAL DEL MÓDULO 6 · Despliegue de task_mAIstro (LangGraph Platform)
============================================================================

Un único programa que reúne TODO lo explicado en el Módulo 6 de «Introduction to LangGraph -
Python»: el grafo **task_maistro** preparado para desplegarse (con ``Configuration``), los ficheros
del despliegue y los clientes que hablan con el servidor (SDK y ``RemoteGraph``): runs, hilos,
streaming, bifurcación, Store, *double texting* y *assistants*.

    Lección 1 · Conceptos de despliegue .......... teoría (servidor, Redis, Postgres, clientes).
    Lección 2 · Creación de un despliegue ........ ``demo_despliegue``: genera ``langgraph.json``,
                                                    ``requirements.txt`` y ``docker-compose-example.yml``.
    Lección 3 · Conexión a un despliegue ......... ``demo_sdk`` (runs, hilos, streaming, estado, copia,
                                                    bifurcación y Store) y ``demo_remoto`` (RemoteGraph).
    Lección 4 · Double texting ................... ``demo_doble`` (reject, enqueue, interrupt, rollback).
    Lección 5 · Assistants ....................... ``demo_asistentes`` (crear, actualizar, buscar, borrar).
    Grafo desplegado (módulo 5 + Configuration) .. ``construir_task_maistro`` y ``graph_task_maistro``.

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY``: la necesita el **servidor**
  (y la demo ``local``). Las demos de cliente (``sdk``, ``remoto``, ``doble``, ``asistentes``) no llaman
  al modelo desde este programa: lo hace el servidor que ejecuta el grafo.
* Paquetes: langgraph, langchain, langchain-openai, trustcall, python-dotenv, langgraph-sdk
  (y ``langgraph-cli[inmem]`` para ``langgraph dev``).
* Un servidor en marcha para las demos de cliente: ``langgraph dev`` (URL por defecto
  ``http://127.0.0.1:2024``) o el despliegue con Docker del curso (``http://localhost:8123``).

Uso
---
    python 06-Modulo-6-Ejemplo-Final.py                       # solo ``despliegue`` (sin modelo ni servidor)
    python 06-Modulo-6-Ejemplo-Final.py despliegue CARPETA    # escribe los ficheros del despliegue en CARPETA
    python 06-Modulo-6-Ejemplo-Final.py local                 # el grafo en el propio proceso (necesita clave)
    python 06-Modulo-6-Ejemplo-Final.py sdk [URL]             # con un servidor en marcha
    python 06-Modulo-6-Ejemplo-Final.py remoto [URL]
    python 06-Modulo-6-Ejemplo-Final.py doble [URL]
    python 06-Modulo-6-Ejemplo-Final.py asistentes [URL]
    python 06-Modulo-6-Ejemplo-Final.py clientes [URL]        # sdk + remoto + doble + asistentes
"""

import asyncio
import os
import shutil
import sys
import uuid
from dataclasses import dataclass, fields
from datetime import datetime
from pathlib import Path
from typing import Any, Literal, Optional

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import (
    HumanMessage,
    SystemMessage,
    convert_to_messages,
    merge_message_runs,
)
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.store.base import BaseStore
from langgraph.store.memory import InMemoryStore
from pydantic import BaseModel, Field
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
# Límites: no está probado con DeepSeek; el grafo usa llamada a herramientas y salida estructurada
# (Trustcall), cuyo soporte depende del proveedor, y ``parallel_tool_calls=False`` es de OpenAI.
MODELO = "openai:gpt-4o"

URL_LOCAL = "http://127.0.0.1:2024"   # ``langgraph dev``
URL_DOCKER = "http://localhost:8123"  # despliegue con Docker Compose del curso (puerto 8123)
NOMBRE_GRAFO = "task_maistro"         # nombre del grafo en ``langgraph.json``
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


# =============================================================================
# CONFIGURACIÓN (lo que cada asistente puede cambiar) · Lección 5
# =============================================================================
@dataclass(kw_only=True)
class Configuration:
    """Campos configurables del chatbot: es lo que distingue a un *assistant* de otro.

    Attributes:
        user_id: nombre del usuario; forma parte del espacio de nombres de las memorias.
        todo_category: categoría de las tareas (``general``, ``personal``, ``work``…); también forma
            parte del espacio de nombres, de modo que cada asistente guarda sus tareas por separado.
        task_maistro_role: prompt libre con el rol y el estilo del asistente.
    """

    user_id: str = "default-user"
    todo_category: str = "general"
    task_maistro_role: str = (
        "Eres un asistente útil para gestionar tareas. Ayudas a crear, organizar y "
        "gestionar la lista de tareas (ToDo) del usuario."
    )

    @classmethod
    def from_runnable_config(cls, config: Optional[RunnableConfig] = None) -> "Configuration":
        """Crea una ``Configuration`` a partir de la ``RunnableConfig`` de la ejecución.

        Igual que el curso: para cada campo se mira primero la **variable de entorno** con el mismo
        nombre en mayúsculas (``USER_ID``, ``TODO_CATEGORY``, ``TASK_MAISTRO_ROLE``) y, si no existe,
        el valor de ``config["configurable"]``. Los valores vacíos se descartan y se usa el de la clase.

        Args:
            config: configuración de la ejecución (con la clave ``configurable``).

        Returns:
            La configuración con los valores resueltos.
        """
        configurable = config["configurable"] if config and "configurable" in config else {}
        values: dict[str, Any] = {
            f.name: os.environ.get(f.name.upper(), configurable.get(f.name))
            for f in fields(cls)
            if f.init
        }
        return cls(**{k: v for k, v in values.items() if v})


# =============================================================================
# UTILIDADES, ESQUEMAS Y PROMPTS del grafo (los del módulo 5, ya traducidos)
# =============================================================================
class Spy:
    """Escucha las ejecuciones de Trustcall y guarda las llamadas a herramientas del modelo.

    Se usa con ``extractor.with_listeners(on_end=spy)``.

    Attributes:
        called_tools: lista (una entrada por llamada al modelo) con las llamadas a herramientas.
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
        schema_name: nombre de la herramienta del esquema (por ejemplo ``"ToDo"``).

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


# ``{task_maistro_role}`` es lo único nuevo respecto al módulo 5: el rol llega desde la configuración.
MODEL_SYSTEM_MESSAGE = """{task_maistro_role}
""" + IDIOMA + """

Tienes una memoria a largo plazo que registra tres cosas:
1. El perfil del usuario (información general sobre él)
2. La lista de tareas (ToDo) del usuario
3. Instrucciones generales para actualizar la lista de tareas

Este es el perfil actual del usuario (puede estar vacío si aún no se ha recogido información):
<user_profile>
{user_profile}
</user_profile>

Esta es la lista de tareas actual (puede estar vacía si aún no se ha añadido ninguna):
<todo>
{todo}
</todo>

Estas son las preferencias actuales indicadas por el usuario para actualizar la lista de tareas (pueden estar vacías si aún no se ha indicado ninguna):
<instructions>
{instructions}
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

TRUSTCALL_INSTRUCTION = """Reflexiona sobre la siguiente interacción.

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


# =============================================================================
# EL GRAFO DESPLEGADO · task_maistro (módulo 5 + Configuration)
# =============================================================================
def construir_task_maistro(llm, checkpointer=None, store=None):
    """Construye el grafo ``task_maistro`` que se despliega en la Lección 2.

    Es el agente del módulo 5 con dos cambios: lee ``user_id``, ``todo_category`` y
    ``task_maistro_role`` de ``Configuration`` y el espacio de nombres de cada memoria es
    ``(tipo, todo_category, user_id)``.

    Cuando el grafo se sirve con ``langgraph dev``/Docker NO se le pasa ``checkpointer`` ni ``store``:
    los aporta la plataforma (Postgres en el despliegue).

    Args:
        llm: modelo de chat con soporte de llamada a herramientas.
        checkpointer: memoria a corto plazo (solo para ejecutarlo fuera del servidor).
        store: memoria a largo plazo (solo para ejecutarlo fuera del servidor).

    Returns:
        El grafo compilado.
    """
    profile_extractor = create_extractor(llm, tools=[Profile], tool_choice="Profile")

    def task_mAIstro(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Carga las memorias del Store y las usa para personalizar la respuesta."""
        configurable = Configuration.from_runnable_config(config)
        user_id = configurable.user_id
        todo_category = configurable.todo_category
        task_maistro_role = configurable.task_maistro_role

        memories = store.search(("profile", todo_category, user_id))
        user_profile = memories[0].value if memories else None

        memories = store.search(("todo", todo_category, user_id))
        todo = "\n".join(f"{mem.value}" for mem in memories)

        memories = store.search(("instructions", todo_category, user_id))
        instructions = memories[0].value if memories else ""

        system_msg = MODEL_SYSTEM_MESSAGE.format(
            task_maistro_role=task_maistro_role,
            user_profile=user_profile,
            todo=todo,
            instructions=instructions,
        )
        response = llm.bind_tools([UpdateMemory], parallel_tool_calls=False).invoke(
            [SystemMessage(content=system_msg)] + state["messages"]
        )
        return {"messages": [response]}

    def update_profile(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Reflexiona sobre el historial del chat y actualiza el perfil."""
        configurable = Configuration.from_runnable_config(config)
        namespace = ("profile", configurable.todo_category, configurable.user_id)

        existing_items = store.search(namespace)
        tool_name = "Profile"
        existing_memories = (
            [(item.key, tool_name, item.value) for item in existing_items] if existing_items else None
        )

        # [:-1] quita la llamada a herramienta del agente, que aún no tiene su ToolMessage
        instruccion = TRUSTCALL_INSTRUCTION.format(time=datetime.now().isoformat())
        updated_messages = list(
            merge_message_runs(messages=[SystemMessage(content=instruccion)] + state["messages"][:-1])
        )
        result = profile_extractor.invoke({"messages": updated_messages, "existing": existing_memories})

        for r, rmeta in zip(result["responses"], result["response_metadata"]):
            store.put(namespace, rmeta.get("json_doc_id", str(uuid.uuid4())), r.model_dump(mode="json"))

        tool_calls = state["messages"][-1].tool_calls
        return {"messages": [{"role": "tool", "content": "perfil actualizado", "tool_call_id": tool_calls[0]["id"]}]}

    def update_todos(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Reflexiona sobre el historial del chat y actualiza la lista de tareas."""
        configurable = Configuration.from_runnable_config(config)
        namespace = ("todo", configurable.todo_category, configurable.user_id)

        existing_items = store.search(namespace)
        tool_name = "ToDo"
        existing_memories = (
            [(item.key, tool_name, item.value) for item in existing_items] if existing_items else None
        )

        instruccion = TRUSTCALL_INSTRUCTION.format(time=datetime.now().isoformat())
        updated_messages = list(
            merge_message_runs(messages=[SystemMessage(content=instruccion)] + state["messages"][:-1])
        )

        spy = Spy()
        todo_extractor = create_extractor(
            llm, tools=[ToDo], tool_choice=tool_name, enable_inserts=True
        ).with_listeners(on_end=spy)
        result = todo_extractor.invoke({"messages": updated_messages, "existing": existing_memories})

        for r, rmeta in zip(result["responses"], result["response_metadata"]):
            store.put(namespace, rmeta.get("json_doc_id", str(uuid.uuid4())), r.model_dump(mode="json"))

        tool_calls = state["messages"][-1].tool_calls
        todo_update_msg = extract_tool_info(spy.called_tools, tool_name)
        return {"messages": [{"role": "tool", "content": todo_update_msg, "tool_call_id": tool_calls[0]["id"]}]}

    def update_instructions(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Reflexiona sobre el historial del chat y actualiza las instrucciones."""
        configurable = Configuration.from_runnable_config(config)
        namespace = ("instructions", configurable.todo_category, configurable.user_id)

        existing_memory = store.get(namespace, "user_instructions")
        system_msg = CREATE_INSTRUCTIONS.format(
            current_instructions=existing_memory.value if existing_memory else None
        )
        new_memory = llm.invoke(
            [SystemMessage(content=system_msg)]
            + state["messages"][:-1]
            + [HumanMessage(content="Por favor, actualiza las instrucciones según la conversación")]
        )
        store.put(namespace, "user_instructions", {"memory": new_memory.content})
        tool_calls = state["messages"][-1].tool_calls
        return {
            "messages": [{"role": "tool", "content": "instrucciones actualizadas", "tool_call_id": tool_calls[0]["id"]}]
        }

    def route_message(
        state: MessagesState, config: RunnableConfig
    ) -> Literal["__end__", "update_todos", "update_instructions", "update_profile"]:
        """Arista condicional: decide si hay que actualizar la memoria y cuál."""
        message = state["messages"][-1]
        if len(message.tool_calls) == 0:
            return END
        tipo = message.tool_calls[0]["args"]["update_type"]
        if tipo == "user":
            return "update_profile"
        elif tipo == "todo":
            return "update_todos"
        elif tipo == "instructions":
            return "update_instructions"
        raise ValueError(f"Tipo de memoria desconocido: {tipo}")

    # ``config_schema`` publica los campos configurables (Studio y la API de assistants los usan). Es lo que
    # usa el curso; en LangGraph 1.x está obsoleto (avisa) a favor de ``context_schema`` (no probado aquí).
    builder = StateGraph(MessagesState, config_schema=Configuration)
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


# Grafo para el servidor (``langgraph.json`` apunta a ``...:graph_task_maistro``). Sin checkpointer ni
# store: la plataforma los aporta. Solo se construye si hay clave, para poder importar el fichero sin ella.
graph_task_maistro = construir_task_maistro(obtener_modelo()) if hay_clave() else None


# =============================================================================
# LECCIÓN 2 · FICHEROS DEL DESPLIEGUE
# =============================================================================
# Con ``langgraph.json`` + el código + ``requirements.txt`` ya se puede construir la imagen.
# Aquí se generan los mismos ficheros que el curso (carpeta ``module-6/deployment``), adaptados para que el
# grafo salga de ESTE programa copiado como ``task_maistro.py`` (el curso trae ``task_maistro.py`` y
# ``configuration.py`` por separado; aquí van juntos).
LANGGRAPH_JSON = """{
    "dockerfile_lines": [],
    "graphs": {
      "task_maistro": "./task_maistro.py:graph_task_maistro"
    },
    "python_version": "3.11",
    "dependencies": [
      "."
    ]
  }
"""

# Las del curso, más las dos que importa este programa y el curso no necesita (``langchain`` para
# ``init_chat_model`` y ``python-dotenv`` para ``load_dotenv``).
REQUIREMENTS_DESPLIEGUE = """langgraph
langchain
langchain-core>=1.2.28
langchain-community
langchain-openai>=1.1.14
langchain-text-splitters>=1.1.2
trustcall
langsmith>=0.7.31
aiohttp>=3.13.4
python-dotenv
"""

# Idéntico al del curso: tres contenedores (API, Redis y Postgres). ``my-image`` es el nombre que se da con
# ``langgraph build -t my-image``. Sustituye las claves de ejemplo por las tuyas (¡no las subas a Git!).
DOCKER_COMPOSE = """volumes:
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
"""


def demo_despliegue(carpeta: Optional[str] = None) -> None:
    """Lecciones 1-2: muestra los ficheros del despliegue y, si se indica una carpeta, los escribe.

    No usa modelo ni servidor. Sin ``carpeta`` solo imprime; **no escribe nada**.

    Args:
        carpeta: carpeta de destino (se crea si no existe). Recibe ``langgraph.json``,
            ``requirements.txt``, ``docker-compose-example.yml`` y ``task_maistro.py`` (copia de este
            programa).
    """
    print("\n===== Lecciones 1-2 · Ficheros del despliegue =====")
    ficheros = {
        "langgraph.json": LANGGRAPH_JSON,
        "requirements.txt": REQUIREMENTS_DESPLIEGUE,
        "docker-compose-example.yml": DOCKER_COMPOSE,
    }
    if carpeta is None:
        for nombre, contenido in ficheros.items():
            print(f"\n--- {nombre} ---\n{contenido}")
        print("(no se ha escrito nada; pasa una carpeta: ``despliegue CARPETA``)")
    else:
        destino = Path(carpeta)
        destino.mkdir(parents=True, exist_ok=True)
        for nombre, contenido in ficheros.items():
            (destino / nombre).write_text(contenido, encoding="utf-8")
        shutil.copyfile(Path(__file__), destino / "task_maistro.py")
        print(f"Escritos en {destino.resolve()}:")
        for nombre in [*ficheros, "task_maistro.py"]:
            print(f"  - {nombre}")

    print(
        "\nSiguientes pasos (desde la carpeta del despliegue; requieren Docker en marcha, NO probados aquí):\n"
        "  1. pip install -U langgraph-cli\n"
        "  2. langgraph build -t my-image            # construye la imagen\n"
        "  3. docker compose -f docker-compose-example.yml up   # arranca API + Redis + Postgres\n"
        "  4. API en http://localhost:8123 (documentación en /docs) · Studio con la URL del despliegue\n"
        "Alternativa sin Docker para desarrollar: ``langgraph dev`` (URL http://127.0.0.1:2024)."
    )


# =============================================================================
# DEMO LOCAL · el mismo grafo en el propio proceso (necesita clave)
# =============================================================================
def demo_local() -> None:
    """Ejecuta ``task_maistro`` sin servidor, con ``MemorySaver`` e ``InMemoryStore`` (como en el módulo 5).

    Sirve para comprobar el grafo antes de desplegarlo. Todo se pierde al terminar el programa.
    """
    print("\n===== Grafo en el propio proceso (sin servidor) =====")
    grafo = construir_task_maistro(obtener_modelo(), checkpointer=MemorySaver(), store=InMemoryStore())
    config = {"configurable": {"thread_id": "1", "user_id": "Test"}}
    entrada = (
        "Añade una tarea para terminar de reservar el viaje a Hong Kong antes del final de la próxima "
        "semana. Añade también otra para devolver la llamada a mis padres sobre los planes de Acción de Gracias."
    )
    for chunk in grafo.stream({"messages": [HumanMessage(content=entrada)]}, config, stream_mode="values"):
        chunk["messages"][-1].pretty_print()


# =============================================================================
# CLIENTES · utilidades comunes
# =============================================================================
async def conectar(url: str):
    """Crea el cliente del SDK y comprueba que el servidor responde y sirve ``task_maistro``.

    Args:
        url: dirección del servidor (``URL_LOCAL`` o ``URL_DOCKER``).

    Returns:
        El cliente (``langgraph_sdk.get_client``) o ``None`` si no se puede usar (se explica el motivo).
    """
    try:
        from langgraph_sdk import get_client
    except ImportError:
        print("Se omite: falta el paquete langgraph-sdk (pip install langgraph-sdk).")
        return None

    client = get_client(url=url)
    try:
        asistentes = await client.assistants.search()
    except Exception as error:  # servidor apagado, URL errónea…
        print(f"Se omite: no hay servidor en {url} ({type(error).__name__}). Lanza antes «langgraph dev» o el Docker del curso.")
        return None
    grafos = sorted({a["graph_id"] for a in asistentes})
    if NOMBRE_GRAFO not in grafos:
        print(f"Se omite: el servidor sirve {grafos}, no «{NOMBRE_GRAFO}» (ver la guía, ``langgraph.json``).")
        return None
    return client


async def mostrar_hilo(client, thread_id: str) -> None:
    """Imprime los mensajes guardados en un hilo (``threads.get_state``).

    Args:
        client: cliente del SDK.
        thread_id: identificador del hilo.
    """
    estado = await client.threads.get_state(thread_id)
    for m in convert_to_messages(estado["values"]["messages"]):
        m.pretty_print()


async def transmitir_tokens(client, thread_id: str, graph_id: str, texto: str, config: dict, **extra) -> None:
    """Lanza un run y va imprimiendo los tokens según llegan (``stream_mode="messages-tuple"``).

    Args:
        client: cliente del SDK.
        thread_id: hilo donde se ejecuta.
        graph_id: nombre del grafo o ``assistant_id``.
        texto: mensaje del usuario (``None`` si se reanuda desde un ``checkpoint_id`` sin entrada nueva).
        config: configuración con ``user_id`` (y lo que haga falta).
        **extra: más argumentos de ``runs.stream`` (por ejemplo ``checkpoint_id``).
    """
    entrada = {"messages": [HumanMessage(content=texto)]} if texto is not None else None
    async for chunk in client.runs.stream(
        thread_id, graph_id, input=entrada, config=config, stream_mode="messages-tuple", **extra
    ):
        if chunk.event == "messages":
            # ``chunk.data`` es [fragmento_de_mensaje, metadatos]; solo el primero trae ``content``
            print("".join(d["content"] for d in chunk.data if "content" in d), end="", flush=True)
    print()


def argumentos_url(resto: list) -> str:
    """Devuelve la URL pasada tras el nombre de la demo o ``URL_LOCAL`` si no hay ninguna.

    Args:
        resto: argumentos que quedan tras el nombre de la demo.

    Returns:
        La URL indicada o ``URL_LOCAL``.
    """
    return resto[0] if resto and resto[0].startswith("http") else URL_LOCAL


# =============================================================================
# LECCIÓN 3 · CONEXIÓN A UN DESPLIEGUE (SDK)
# =============================================================================
async def demo_sdk(url: str = URL_LOCAL) -> None:
    """Lección 3: runs, hilos, streaming, estado, copia, bifurcación (*fork*) y Store con el SDK.

    Args:
        url: dirección del servidor.
    """
    print("\n===== Lección 3 · SDK: runs, hilos, bifurcación y Store =====")
    client = await conectar(url)
    if client is None:
        return
    config = {"configurable": {"user_id": "Test"}}

    # --- Hilos y runs ---
    hilo = await client.threads.create()
    print("Hilo:", hilo["thread_id"])
    print("Runs del hilo recién creado:", await client.runs.list(hilo["thread_id"]))

    entrada = (
        "Añade una tarea para terminar de reservar el viaje a Hong Kong antes del final de la próxima "
        "semana. Añade también otra para devolver la llamada a mis padres sobre los planes de Acción de Gracias."
    )
    await client.runs.create(
        hilo["thread_id"], NOMBRE_GRAFO, input={"messages": [HumanMessage(content=entrada)]}, config=config
    )

    hilo = await client.threads.create()  # hilo nuevo: el contexto de la conversación no se comparte
    run = await client.runs.create(
        hilo["thread_id"],
        NOMBRE_GRAFO,
        input={"messages": [HumanMessage(content="Dame un resumen de todas las tareas.")]},
        config=config,
    )
    print("Estado del run al crearlo:", (await client.runs.get(hilo["thread_id"], run["run_id"]))["status"])
    await client.runs.join(hilo["thread_id"], run["run_id"])  # bloquea hasta que termina
    print("Estado del run tras join:", (await client.runs.get(hilo["thread_id"], run["run_id"]))["status"])

    # --- Streaming de tokens ---
    print("\nStreaming de tokens:")
    await transmitir_tokens(client, hilo["thread_id"], NOMBRE_GRAFO, "¿En qué tarea debería centrarme primero?", config)

    # --- Estado, copia e historial del hilo ---
    print("\nEstado del hilo:")
    await mostrar_hilo(client, hilo["thread_id"])

    copia = await client.threads.copy(hilo["thread_id"])
    print("\nEstado del hilo copiado (idéntico):")
    await mostrar_hilo(client, copia["thread_id"])

    # --- Bifurcación (fork): reescribir un mensaje previo y continuar desde ese checkpoint ---
    estados = await client.threads.get_history(hilo["thread_id"])  # del más reciente al más antiguo
    a_bifurcar = estados[-2]  # el estado tras recibir el primer mensaje humano
    print("\nBifurcamos el mensaje:", a_bifurcar["values"]["messages"][0]["content"])
    print("Siguiente nodo:", a_bifurcar["next"], "· checkpoint:", a_bifurcar["checkpoint_id"])

    # Con el MISMO ``id`` el reductor de mensajes SOBRESCRIBE el mensaje en lugar de añadir uno nuevo
    entrada_bifurcada = {
        "messages": HumanMessage(
            content="Dame un resumen de todas las tareas que hay que hacer la próxima semana.",
            id=a_bifurcar["values"]["messages"][0]["id"],
        )
    }
    config_bifurcada = await client.threads.update_state(
        hilo["thread_id"], entrada_bifurcada, checkpoint_id=a_bifurcar["checkpoint_id"]
    )
    print("\nEjecución desde el checkpoint bifurcado:")
    await transmitir_tokens(
        client, hilo["thread_id"], NOMBRE_GRAFO, None, config, checkpoint_id=config_bifurcada["checkpoint_id"]
    )

    # --- Store (memoria a largo plazo) del despliegue ---
    espacio = ("todo", "general", "Test")  # (tipo, todo_category, user_id): el que usa el grafo
    items = await client.store.search_items(espacio, limit=5, offset=0)
    print(f"\nTareas guardadas en {espacio}: {len(items['items'])}")
    for item in items["items"]:
        print(f"  [{item['key']}] {item['value'].get('task')}")

    clave = str(uuid.uuid4())
    await client.store.put_item(("testing", "Test"), key=clave, value={"todo": "Probar put_item del SDK"})
    items = await client.store.search_items(("testing", "Test"), limit=5, offset=0)
    print("Tras put_item:", [i["key"] for i in items["items"]])
    await client.store.delete_item(("testing", "Test"), key=clave)
    items = await client.store.search_items(("testing", "Test"), limit=5, offset=0)
    print("Tras delete_item:", [i["key"] for i in items["items"]])


async def demo_remoto(url: str = URL_LOCAL) -> None:
    """Lección 3: usa el grafo desplegado como si fuera un grafo local con ``RemoteGraph``.

    El curso solo crea el ``RemoteGraph``; la invocación es ampliación nuestra.

    Args:
        url: dirección del servidor.
    """
    print("\n===== Lección 3 · RemoteGraph =====")
    if await conectar(url) is None:
        return
    from langgraph.pregel.remote import RemoteGraph

    grafo_remoto = RemoteGraph(NOMBRE_GRAFO, url=url)
    resultado = grafo_remoto.invoke(
        {"messages": [HumanMessage(content="Dame un resumen de todas las tareas.")]},
        config={"configurable": {"user_id": "Test"}},
    )
    # RemoteGraph devuelve los mensajes como diccionarios: se convierten para imprimirlos
    convert_to_messages(resultado["messages"])[-1].pretty_print()


# =============================================================================
# LECCIÓN 4 · DOUBLE TEXTING
# =============================================================================
async def demo_doble(url: str = URL_LOCAL) -> None:
    """Lección 4: las cuatro estrategias ante una segunda petición mientras la primera sigue en marcha.

    * ``reject``: se rechaza la segunda hasta que termine la primera.
    * ``enqueue``: la segunda espera a que termine la primera y se ejecuta después.
    * ``interrupt``: se interrumpe la primera (lo hecho hasta entonces **se conserva** en el hilo).
    * ``rollback``: se interrumpe la primera y se **elimina** del hilo.

    Args:
        url: dirección del servidor.
    """
    print("\n===== Lección 4 · Double texting =====")
    client = await conectar(url)
    if client is None:
        return
    import httpx

    config = {"configurable": {"user_id": "Test-Double-Texting"}}

    def msg(texto: str) -> dict:
        return {"messages": [HumanMessage(content=texto)]}

    # --- reject ---
    print("\n--- reject ---")
    hilo = await client.threads.create()
    run = await client.runs.create(
        hilo["thread_id"], NOMBRE_GRAFO, input=msg("Añade una tarea para hacer seguimiento con DI Repairs."), config=config
    )
    try:
        await client.runs.create(
            hilo["thread_id"],
            NOMBRE_GRAFO,
            input=msg("Añade una tarea para montar la cómoda en la pared."),
            config=config,
            multitask_strategy="reject",
        )
    except httpx.HTTPStatusError as e:
        print("No se pudo iniciar el run concurrente:", e)
    await client.runs.join(hilo["thread_id"], run["run_id"])
    await mostrar_hilo(client, hilo["thread_id"])

    # --- enqueue ---
    print("\n--- enqueue ---")
    hilo = await client.threads.create()
    await client.runs.create(
        hilo["thread_id"], NOMBRE_GRAFO, input=msg("Envía a Erik su camiseta de regalo este fin de semana."), config=config
    )
    segundo = await client.runs.create(
        hilo["thread_id"],
        NOMBRE_GRAFO,
        input=msg("Saca dinero y paga a la niñera dos semanas. Hazlo antes del viernes."),
        config=config,
        multitask_strategy="enqueue",
    )
    await client.runs.join(hilo["thread_id"], segundo["run_id"])
    await mostrar_hilo(client, hilo["thread_id"])

    # --- interrupt ---
    print("\n--- interrupt ---")
    hilo = await client.threads.create()
    interrumpido = await client.runs.create(
        hilo["thread_id"], NOMBRE_GRAFO, input=msg("Dame un resumen de mis tareas que vencen mañana."), config=config
    )
    await asyncio.sleep(1)  # deja que el primer run avance y guarde algo en el hilo
    segundo = await client.runs.create(
        hilo["thread_id"],
        NOMBRE_GRAFO,
        input=msg("Déjalo, crea una tarea para pedir el jamón de Acción de Gracias antes del próximo viernes."),
        config=config,
        multitask_strategy="interrupt",
    )
    await client.runs.join(hilo["thread_id"], segundo["run_id"])
    await mostrar_hilo(client, hilo["thread_id"])
    print("Estado del primer run:", (await client.runs.get(hilo["thread_id"], interrumpido["run_id"]))["status"])

    # --- rollback ---
    print("\n--- rollback ---")
    hilo = await client.threads.create()
    revertido = await client.runs.create(
        hilo["thread_id"], NOMBRE_GRAFO, input=msg("Añade una tarea para llamar y pedir cita en yoga."), config=config
    )
    segundo = await client.runs.create(
        hilo["thread_id"],
        NOMBRE_GRAFO,
        input=msg("Mejor añade una tarea para pasar por yoga en persona el domingo."),
        config=config,
        multitask_strategy="rollback",
    )
    await client.runs.join(hilo["thread_id"], segundo["run_id"])
    await mostrar_hilo(client, hilo["thread_id"])
    try:
        await client.runs.get(hilo["thread_id"], revertido["run_id"])
        print("El primer run SIGUE existiendo (no esperado con rollback).")
    except httpx.HTTPStatusError:
        print("El run original se eliminó correctamente.")


# =============================================================================
# LECCIÓN 5 · ASSISTANTS
# =============================================================================
ROL_PERSONAL = """Eres un asistente personal de tareas amable y organizado. Tu principal objetivo es ayudar a los usuarios a estar al día con sus tareas y compromisos personales. En concreto:

- Ayuda a registrar y organizar las tareas personales
- Cuando des un «resumen de tareas»:
  1. Lista todas las tareas actuales agrupadas por fecha límite (atrasadas, hoy, esta semana, futuras)
  2. Destaca las tareas sin fecha límite y anima con suavidad a añadirla
  3. Señala las tareas que parezcan importantes pero carezcan de estimación de tiempo
- Pregunta de forma proactiva por la fecha límite cuando se añadan tareas sin ella
- Mantén un tono de apoyo mientras ayudas al usuario a cumplir lo que se propone
- Ayuda a priorizar las tareas según su fecha límite y su importancia

Tu estilo de comunicación debe ser alentador y servicial, nunca crítico.

Cuando a una tarea le falte la fecha límite, responde algo como «Veo que [tarea] aún no tiene fecha límite. ¿Quieres añadir una para que podamos hacerle mejor seguimiento?»"""

ROL_TRABAJO = """Eres un asistente de tareas laborales, centrado y eficiente.

Tu principal objetivo es ayudar a los usuarios a gestionar sus compromisos de trabajo con plazos realistas.

En concreto:

- Ayuda a registrar y organizar las tareas de trabajo
- Cuando des un «resumen de tareas»:
  1. Lista todas las tareas actuales agrupadas por fecha límite (atrasadas, hoy, esta semana, futuras)
  2. Destaca las tareas sin fecha límite y anima con suavidad a añadirla
  3. Señala las tareas que parezcan importantes pero carezcan de estimación de tiempo
- Al hablar de tareas nuevas, sugiere que el usuario aporte plazos realistas según el tipo de tarea:
  • Funcionalidades de Developer Relations: normalmente 1 día
  • Revisiones de lecciones del curso / comentarios: normalmente 2 días
  • Sprints de documentación: normalmente 3 días
- Ayuda a priorizar las tareas según las fechas límite y las dependencias del equipo
- Mantén un tono profesional mientras ayudas al usuario a cumplir lo que se propone

Tu estilo de comunicación debe ser de apoyo pero práctico.

Cuando a una tarea le falte la fecha límite, responde algo como «Veo que [tarea] aún no tiene fecha límite. Según tareas similares, podría llevar [plazo sugerido]. ¿Quieres fijar una fecha límite teniendo esto en cuenta?»"""


async def ejecutar_asistente(client, assistant_id: str, texto: str, thread_id: Optional[str] = None) -> str:
    """Lanza un run con un asistente e imprime el último mensaje de cada actualización de ``values``.

    Args:
        client: cliente del SDK.
        assistant_id: identificador del asistente (no el nombre del grafo).
        texto: mensaje del usuario.
        thread_id: hilo existente; si es ``None`` se crea uno nuevo.

    Returns:
        El identificador del hilo usado (para seguir la conversación en él).
    """
    if thread_id is None:
        thread_id = (await client.threads.create())["thread_id"]
    async for chunk in client.runs.stream(
        thread_id,
        assistant_id,
        input={"messages": [HumanMessage(content=texto)]},
        stream_mode="values",
    ):
        if chunk.event == "values":
            convert_to_messages(chunk.data["messages"])[-1].pretty_print()
    return thread_id


async def demo_asistentes(url: str = URL_LOCAL) -> None:
    """Lección 5: crea un asistente personal y otro de trabajo del mismo grafo, los usa y los borra.

    El curso los deja creados; aquí se borran al final (ampliación nuestra) para no ensuciar el
    servidor, sobre todo el de Docker, que guarda en Postgres.

    Args:
        url: dirección del servidor.
    """
    print("\n===== Lección 5 · Assistants =====")
    client = await conectar(url)
    if client is None:
        return

    # Crear con una configuración mínima y actualizar después (como hace el curso con el personal)
    personal = await client.assistants.create(NOMBRE_GRAFO, config={"configurable": {"todo_category": "personal"}})
    print("Personal (recién creado):", personal["assistant_id"], personal["config"])
    personal = await client.assistants.update(
        personal["assistant_id"],
        config={"configurable": {"todo_category": "personal", "user_id": "lance", "task_maistro_role": ROL_PERSONAL}},
    )
    print("Personal (actualizado): versión", personal["version"])

    trabajo = await client.assistants.create(
        NOMBRE_GRAFO,
        config={"configurable": {"todo_category": "work", "user_id": "lance", "task_maistro_role": ROL_TRABAJO}},
    )

    # Buscar. OJO: la búsqueda devuelve también el asistente por defecto que crea el servidor por cada grafo
    todos = await client.assistants.search()
    print("\nAsistentes en el servidor:")
    for a in todos:
        print({"assistant_id": a["assistant_id"], "graph_id": a["graph_id"], "version": a["version"], "config": a["config"].get("configurable", {}).get("todo_category")})

    # Borrar uno temporal (por su identificador, nunca por posición en la lista)
    temporal = await client.assistants.create(NOMBRE_GRAFO, config={"configurable": {"todo_category": "temporal"}})
    await client.assistants.delete(temporal["assistant_id"])
    quedan = {a["assistant_id"] for a in await client.assistants.search()}
    print("\nTemporal borrado:", temporal["assistant_id"] not in quedan)

    # Usarlos: el asistente de trabajo debe exigir fecha límite; el personal, resumir con formato
    print("\n--- Asistente de trabajo ---")
    hilo = await ejecutar_asistente(
        client,
        trabajo["assistant_id"],
        "Crea o actualiza estas tareas: 1) Volver a grabar la lección 5 del módulo 6 antes de que acabe hoy. "
        "2) Actualizar audioUX antes del próximo lunes.",
    )
    hilo = await ejecutar_asistente(client, trabajo["assistant_id"], "Crea otra tarea: cerrar el conjunto de tutoriales de generación de informes.")
    await ejecutar_asistente(client, trabajo["assistant_id"], "Vale, para esta tarea que esté hecha para el próximo martes.", hilo)

    print("\n--- Asistente personal ---")
    await ejecutar_asistente(
        client,
        personal["assistant_id"],
        "Crea tareas: 1) Mirar clases de natación para el bebé este fin de semana. 2) Para el viaje de invierno, revisar los puntos de AmEx.",
    )
    await ejecutar_asistente(client, personal["assistant_id"], "Dame un resumen de las tareas.")

    # Las tareas de cada asistente están en espacios de nombres distintos (todo_category)
    for categoria in ("work", "personal"):
        items = await client.store.search_items(("todo", categoria, "lance"), limit=10, offset=0)
        print(f"\nTareas en ('todo', '{categoria}', 'lance'): {len(items['items'])}")

    # Limpieza (nuestra): borrar los dos asistentes y sus tareas de prueba
    for a in (personal, trabajo):
        await client.assistants.delete(a["assistant_id"])
    print("\nAsistentes de la demo borrados.")


# =============================================================================
# PROGRAMA PRINCIPAL
# =============================================================================
DEMOS_CLIENTE = {
    "sdk": demo_sdk,
    "remoto": demo_remoto,
    "doble": demo_doble,
    "asistentes": demo_asistentes,
}


def main(argumentos: list) -> None:
    """Ejecuta las demos pedidas por la línea de comandos.

    Sin argumentos, ejecuta solo ``despliegue`` (no necesita modelo ni servidor).

    Args:
        argumentos: nombres de demos: ``despliegue [CARPETA]``, ``local``, ``sdk``, ``remoto``,
            ``doble``, ``asistentes`` o ``clientes`` (las cuatro últimas), cada una con una URL opcional.
    """
    pedidas = list(argumentos) or ["despliegue"]
    i = 0
    while i < len(pedidas):
        nombre = pedidas[i]
        resto = pedidas[i + 1 :]
        if nombre == "despliegue":
            carpeta = resto[0] if resto and not resto[0].startswith("http") and resto[0] not in (*DEMOS_CLIENTE, "local", "clientes", "despliegue") else None
            demo_despliegue(carpeta)
            i += 2 if carpeta else 1
            continue
        if nombre == "local":
            if hay_clave():
                demo_local()
            else:
                print(f"\nSe omite «local»: falta la clave del modelo ({MODELO.split(':')[0].upper()}_API_KEY en el .env).")
        elif nombre in DEMOS_CLIENTE or nombre == "clientes":
            url = argumentos_url(resto)
            demos = list(DEMOS_CLIENTE.values()) if nombre == "clientes" else [DEMOS_CLIENTE[nombre]]
            for demo in demos:
                asyncio.run(demo(url))
            if resto and resto[0].startswith("http"):
                i += 1
        else:
            print(f"Demo desconocida: «{nombre}». Opciones: despliegue, local, {', '.join(DEMOS_CLIENTE)}, clientes.")
        i += 1


if __name__ == "__main__":
    main(sys.argv[1:])
```

### Cómo ejecutarlo

```bash
cd "4- Introduction to LangGraph - Python/06-Modulo-6-Despliegue"
python 06-Modulo-6-Ejemplo-Final.py                          # solo ``despliegue``: imprime los ficheros (no escribe nada)
python 06-Modulo-6-Ejemplo-Final.py despliegue CARPETA       # los escribe en CARPETA (con task_maistro.py)
python 06-Modulo-6-Ejemplo-Final.py local                    # el grafo en el propio proceso (con OPENAI_API_KEY)
python 06-Modulo-6-Ejemplo-Final.py sdk [URL]                # con un servidor en marcha
python 06-Modulo-6-Ejemplo-Final.py remoto [URL]
python 06-Modulo-6-Ejemplo-Final.py doble [URL]
python 06-Modulo-6-Ejemplo-Final.py asistentes [URL]
python 06-Modulo-6-Ejemplo-Final.py clientes [URL]           # sdk + remoto + doble + asistentes
```

🔍 **Qué verás:** sin argumentos, el contenido de `langgraph.json`, `requirements.txt` y el compose, y los pasos siguientes. Las demos de cliente se **omiten con un mensaje** si no hay servidor en la URL o si el servidor no sirve `task_maistro`. `asistentes` borra al final los dos asistentes que crea.

⚠️ Los modelos pueden variar entre ejecuciones. `doble` depende de la **latencia** del modelo (ver las trampas de la Lección 4). Para DeepSeek cambia `MODELO` (ver la cabecera del programa); no está probado y `parallel_tool_calls=False` es un parámetro de OpenAI.

---

## Fuentes

**Del curso**
- Transcripciones oficiales y notebooks de `langchain-ai/langchain-academy` (`module-6/`), recogidos en `_archivo/transcripciones-originales/06-Modulo-6-Despliegue.md`.
- Página del curso: <https://academy.langchain.com/courses/take/intro-to-langgraph>.

**Documentación oficial consultada para los apartados 📘**
- CLI de LangGraph (`build`, `up`, `dev`, versiones de Python): <https://docs.langchain.com/langsmith/cli>
- *Double texting* (las cuatro estrategias y la predeterminada): <https://docs.langchain.com/langsmith/double-texting>
- Assistants (versiones, el *update* no fusiona, asistente por defecto): <https://docs.langchain.com/langsmith/assistants>
- Lo siguiente se comprobó **ejecutándolo** con `langgraph dev` y un modelo simulado (`langgraph 1.2.17`, `langgraph-api 0.16.6`, `langgraph-sdk 0.4.9`): el estado `409` de `reject`, el `404` de un run revertido, el estado `interrupted`, el orden de `assistants.search()`, que `RemoteGraph.invoke` devuelve diccionarios y el aviso de `config_schema` obsoleto.

**Siguiente:** este es el último módulo del curso. Después: la [Bienvenida](../00-Bienvenida-y-preparacion.md) y el [Ejemplo global de los módulos 1 a 6](../07-Ejemplo-Global/Ejemplo-Global-Modulos-1-a-6.md).

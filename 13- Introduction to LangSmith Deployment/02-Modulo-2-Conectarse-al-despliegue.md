# Módulo 2 · Conectarse al despliegue (SDK, asistentes y rutas personalizadas)

> **Curso:** Introduction to LangSmith Deployment (LangChain Academy)
> **Fuentes:** lecciones oficiales en texto (páginas de `langchain-ai.github.io/lca-lessons/deployment/`, incrustadas en la plataforma) y repositorio público `langchain-ai/lca-deployment` (commit `d155358`, carpeta `python/`). Página: https://academy.langchain.com/courses/take/langsmith-deployment
> **Nota de fidelidad:** este curso se imparte con **lecciones en texto**; casi todas llevan un vídeo de Descript, cuyo enlace se indica pero **sin transcripción accesible** (no hay archivo de transcripciones), por lo que no se resumen. Tampoco hay texto en los vídeos «Welcome», introducciones de módulo, «UI Walkthrough» y «Conclusion». Aquí se traduce la **versión en texto**. Los bloques de código, comandos y prompts van **sin modificar** (solo la versión **Python**: se omite el código y las notas específicas de TypeScript, y la lección «Getting Set Up (TypeScript)»); los comentarios del código y las salidas de ejemplo se dejan en inglés. Las imágenes no se incluyen; de los diagramas interactivos se traduce el texto de cada paso. Los tests de «Check your understanding» sí se traducen. Las encuestas de feedback no se incluyen.

## Introducción

Cómo hablar con un agente desplegado mediante el SDK de LangGraph (clientes, hilos, ejecuciones, streaming), qué son los asistentes y su contexto, cómo la interfaz del Tutor usa esas llamadas y qué rutas expone un despliegue (integradas y personalizadas). Contiene 4 textos: «Connecting», «Assistants», «Connecting the UI» y «Custom Routes».

**Ideas clave**
- Un cliente del SDK apunta a la URL del despliegue con la clave de API; `runs.wait()` = `invoke`, `runs.stream()` = `astream`.
- Hilo = historial en el almacén de checkpoints; pasar `thread_id` en cada ejecución de la conversación.
- Asistente = registro de configuración (contexto) sobre un grafo desplegado; `assistants.create/update/delete`; `update` reemplaza todo el contexto.
- El contexto también puede pasarse por ejecución (solo esa ejecución).
- La interfaz del Tutor usa un servidor proxy (FastAPI) co-desplegado como ruta personalizada (`http.app`).
- `/docs` (Swagger) lista todos los endpoints, integrados y personalizados.

> Los archivos de la interfaz del Tutor (`deep_tutor/ui/*.py`) están en «Código fuente del repositorio» del Módulo 1.

---

## Conectarse a tu despliegue

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/B7L8MTK2LGM

Es posible que antes hayas desarrollado un agente en un notebook o script y lo hayas ejecutado en local — construyendo el grafo compilado en tu propio proceso y llamando directamente a `graph.invoke(...)` o `graph.astream(...)`. Ahora tu agente se ejecuta dentro de un contenedor en LangSmith. Ya no tienes el objeto grafo — hablas con él por HTTP usando el SDK de LangGraph.

Al final de esta lección podrás conectarte a tu despliegue y enviarle tu primer mensaje.

---

### Repaso: invoke y stream en local

Cuando ejecutabas el grafo en local, tres piezas intervenían en cada llamada:

* **`input`** — el estado de la conversación (mensajes, etc.)
* **`context`** — valores tipados de ejecución que coinciden con el `context_schema` del grafo (p. ej. `module_id`, `store_namespace`)
* **`config`** — configuración de ejecución de LangGraph: `recursion_limit`, más `configurable`, donde vive `thread_id`

```python
result = graph.invoke(
    {"messages": [{"role": "user", "content": "What module is this?"}]},
    context={"module_id": "module-1", "store_namespace": "jane@example_com"},
    config={"configurable": {"thread_id": "abc-123"}},
)
```

---

### La misma operación, por HTTP

El grafo compilado se ejecuta igual que antes — pero ahora vive en un contenedor. Tu cliente envía una *ejecución* (run) a la API del despliegue; un worker del lado del despliegue toma la ejecución de la cola, llama internamente a `graph.invoke(...)` y devuelve el resultado en streaming.

```text
client.runs.wait(thread_id, assistant_id, input=...)
                                            ↓ HTTP POST /runs
                                  API server enqueues a run
                                            ↓
                                  Queue worker picks it up
                                            ↓
                                  Worker calls graph.invoke(input, config) ← invoke happens HERE
                                            ↓
                                  Returns result via HTTP / SSE
```

Con esto vienen dos términos:

* **Asistente (Assistant)** — un registro de configuración sobre un grafo desplegado. Cada grafo desplegado crea automáticamente un *asistente por defecto*; es contra el que ejecutaremos en esta lección. Los asistentes con nombre y contexto personalizado se tratan en m2.2.
* **Hilo (Thread)** — guarda el historial de conversación en el almacén de checkpoints del despliegue. Pasa `thread_id` en cada ejecución de la misma conversación.

Consulta la [documentación del ciclo de vida de la ejecución](https://docs.langchain.com/langsmith/agent-server#run-execution-lifecycle) para ver el ciclo completo.

---

### Este es el flujo

Estos son los pasos para conectarte a un agente desplegado y enviar tu primer mensaje:

1. **Obtener un cliente** — un manejador del SDK que apunta a la URL del despliegue con tu clave de API. Todas las llamadas posteriores (hilos, ejecuciones) pasan por él.
2. **Obtener un hilo** — reserva un lugar para la conversación en la memoria de checkpoints. Esto permite que el estado del hilo persista entre ejecuciones, incluso cuando se despachan a contenedores distintos.
3. **Ejecutar** — llama a `runs.wait()` (o `runs.stream()`) con el `thread_id` y un `assistant_id` para enviar un mensaje. En esta lección el `assistant_id` es simplemente el nombre del grafo (`"tutor"`), que apunta al asistente por defecto.

---

### Preparación

El script de ejecución de la siguiente sección recibe como argumento de línea de comandos la URL de tu despliegue en ejecución. Puedes apuntar a tu despliegue en la nube de la lección anterior o a un servidor de desarrollo local. Si usas el servidor de desarrollo local y no lo has iniciado, tendrás que arrancarlo con este comando:

```bash
cd lca-deployment/python/deep_tutor
uv run langgraph dev
```

---

### Ejecutar la lección

Los pasos siguientes interactúan con tu despliegue mediante el SDK. Puedes ejecutarlos tú mismo así:

**Python — deployed**

```bash
cd lca-deployment/python
uv run m2/m2.1-connecting.py https://tutor-xyz.us.langgraph.app
```
**Python — local**

```bash
cd lca-deployment/python
uv run m2/m2.1-connecting.py
```

---

### Paso 1: Conectarse a tu despliegue

Crea un cliente que apunte a la URL de tu despliegue usando tu clave de API de LangSmith. La URL por defecto es `http://localhost:2024` (desarrollo local); pasa tu URL de la nube como primer argumento para apuntar a un despliegue de LangSmith.

La clave de API se lee de tu entorno — nunca debe escribirse a mano en el código.

```python
# python/m2/m2.1-connecting.py
DEPLOYMENT_URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:2024"
API_KEY = os.environ.get("LANGSMITH_API_KEY", "")

client = get_client(url=DEPLOYMENT_URL, api_key=API_KEY)
print(f"✅ Connected: {DEPLOYMENT_URL}")
```

```
✅ Connected: https://tutor-<hash>.us.langgraph.app/
```

---

### Paso 2: Crear un hilo

Un hilo guarda el historial de conversación en el servidor. Crea uno — pasarás su `thread_id` en cada ejecución de esta conversación.

```python
# python/m2/m2.1-connecting.py
thread = await client.threads.create()
print(f"✅ Thread created: {thread['thread_id']}")
```

```
✅ Thread created: 019e4b2e-16ec-7891-9a84-02cea6b5a042
```

---

### Paso 3: Ejecutar

Llama a `runs.wait()` con el id del hilo y el nombre del grafo (`"tutor"`) — es el equivalente desplegado de `graph.invoke()`. Envía el mensaje, espera la respuesta completa y devuelve el estado final.

```python
# python/m2/m2.1-connecting.py
query = "In one sentence, what is the LangGraph runtime?"
print(f"\n→ Running (wait): {query}")
result = await client.runs.wait(
    thread["thread_id"],
    "tutor",
    input={"messages": [{"role": "user", "content": query}]},
)
messages = result.get("messages", [])
if messages:
    content = messages[-1].get("content", "")
    if isinstance(content, list):
        content = "".join(
            b.get("text", "") for b in content
            if isinstance(b, dict) and b.get("type") == "text"
        )
    print(f"✅ Response: {content}")
```

```
→ Running (wait): In one sentence, what is the LangGraph runtime?
✅ Response: The **LangGraph runtime** is a low-level graph execution engine that handles durable execution, checkpointing, streaming, and human-in-the-loop interactions for your agents.
```

---

### Paso 4: Transmitir la respuesta en streaming

`runs.wait()` espera al resultado completo antes de devolver. Para interfaces interactivas quieres los tokens a medida que se producen — llama a `runs.stream()` con `stream_mode="messages-tuple"`. Es el equivalente desplegado de `graph.astream()`.

```python
# python/m2/m2.1-connecting.py
query = "In one sentence, what does the Agent Server include?"
print(f"\n→ Running (stream): {query}")
print("✅ Response: ", end="", flush=True)
async for event in client.runs.stream(
    thread["thread_id"],
    "tutor",
    input={"messages": [{"role": "user", "content": query}]},
    stream_mode="messages-tuple",
):
    if event.event != "messages":
        continue
    message_chunk, _metadata = event.data
    if message_chunk.get("type") != "AIMessageChunk":
        continue  # skip tool calls / tool results — show only the agent's reply
    content = message_chunk.get("content", "")
    if isinstance(content, list):
        content = "".join(
            b.get("text", "") for b in content
            if isinstance(b, dict) and b.get("type") == "text"
        )
    if content:
        print(content, end="", flush=True)
print()
```

```
→ Running (stream): In one sentence, what does the Agent Server include?
✅ Response: The **Agent Server** is the name for an entire deployment instance, and it includes API server containers, worker containers, Postgres, and Redis together.
```

---

### Resumen

* El grafo se ejecuta igual que antes — pero ahora vive en un contenedor. Lo llamas por HTTP mediante el SDK de LangGraph.
* `client.runs.wait(thread_id, assistant_id, input=...)` es el equivalente desplegado de `graph.invoke(input, config=...)`.
* `client.runs.stream(...)` es el equivalente desplegado de `graph.astream(...)`.
* El segundo argumento de `runs.wait`/`runs.stream` es el nombre del grafo (`"tutor"`) — todo grafo desplegado es accesible así sin ninguna configuración.
* Un **hilo** guarda el historial de conversación en el almacén de checkpoints del despliegue; pasa `thread_id` en cada ejecución.

En este ejemplo hemos omitido una función importante de los despliegues en LangSmith: los asistentes. En realidad, las ejecuciones reciben un `thread_id` y un `assistant_id`. En este ejemplo se te dio el *asistente por defecto*. Para saber más, pasa a la siguiente lección.

---

### Referencias

* [SDK de LangGraph (Python)](https://langchain-ai.github.io/langgraph/cloud/reference/sdk/python_sdk_ref/)
* [SDK de LangGraph (TypeScript)](https://langchain-ai.github.io/langgraphjs/reference/)
* [Ciclo de vida de la ejecución](https://docs.langchain.com/langsmith/agent-server#run-execution-lifecycle)
* [API del Agent Server: ejecuciones con estado](https://docs.langchain.com/langsmith/agent-server-api/thread-runs/create-run-stream-output)

---

## Asistentes y contexto

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/z5MhgJsDpDo

En la lección anterior ejecutaste contra el *asistente por defecto* — cada grafo desplegado recibe uno gratis. En esta lección crearás asistentes **con nombre** con su propio `context`, de modo que el mismo grafo pueda alimentar varias variantes personalizadas sin redesplegar.

Al final de esta lección podrás crear asistentes con nombre y contexto personalizado, ejecutarlos y ver cómo el contexto da forma al comportamiento del agente.

---

### ¿Qué son los asistentes?

*(En la lección hay aquí un diagrama interactivo; no se reproduce el dibujo, solo el texto de cada paso.)*

* **Diapositiva 1 de 8:** Con los modelos anteriores, definir el comportamiento del agente en un grafo daba resultados más predecibles. Y eso sigue siendo cierto hoy para muchos flujos de trabajo. Pero, a medida que los modelos mejoran, es posible una arquitectura más general.
* **Diapositiva 2 de 8:** El agente ReAct, donde un modelo llama a herramientas en bucle, es cada vez más fiable. Aquí, las instrucciones que antes se representaban en la organización del grafo quedan encapsuladas en las instrucciones o el prompt que se da al modelo.
  Esto tiene un efecto secundario interesante. Cuando la mayor parte del comportamiento del agente lo determinan las instrucciones dadas al modelo, un único agente base puede usarse para muchas aplicaciones.
* **Diapositiva 3 de 8:** Por ejemplo, puedes tener un agente tutor como el de este curso, cuyas instrucciones describen los esquemas del curso, el material del curso y cómo usar el servidor MCP para acceder a documentación adicional.
* **Diapositiva 4 de 8:** Ese mismo modelo base, con un conjunto alternativo de instrucciones, puede hacer el trabajo de un juez.
  Esto es especialmente importante al considerar el despliegue. En lugar de desplegar muchos agentes para cubrir todas tus necesidades, puedes desplegar un agente y personalizarlo en tiempo de ejecución dándole las instrucciones que necesita para el trabajo.
* **Diapositiva 5 de 8:** En los despliegues de LangSmith, esta información se define en el contexto.
  Primero defines un esquema para la información.
* **Diapositiva 6 de 8:** Después, proporcionas ese esquema al definir tu agente.
* **Diapositiva 7 de 8:** Luego, durante el despliegue, creas un asistente.
  Al crear un asistente, das valores para el contexto que definen el comportamiento del agente.
* **Diapositiva 8 de 8:** Cuando creas el asistente, los valores de contexto se guardan en los **registros** del despliegue — el almacén persistente de asistentes, hilos y ejecuciones.
  En cada ejecución que use ese assistant\_id, el servidor recupera el contexto y lo inyecta en el grafo.

**Resumen**

Un asistente es un registro de configuración sobre un grafo desplegado. Te permite:  
- Personalizar el comportamiento del agente en tiempo de ejecución — sin redesplegar  
- Crear varias variantes con nombre del mismo grafo, cada una con su propio contexto  
- Guardar ese contexto en el servidor — el despliegue lo inyecta automáticamente en cada ejecución

---

### Este es el flujo

Estos son los pasos para crear y ejecutar un asistente con nombre:

1. **Obtener un cliente** — igual que en m2.1, un manejador del SDK que apunta a tu despliegue.
2. **Crear un asistente con nombre** — llama a `client.assistants.create()` con el `graph_id`, un `name` y un `context`. El contexto se guarda en el servidor y se inyecta en cada ejecución que use este asistente.
3. **Obtener un hilo** — un hueco de conversación en la memoria de checkpoints, igual que en m2.1.
4. **Ejecutar** — llama a `runs.wait()` (o `runs.stream()`) con el id del hilo y el nuevo `assistant_id`. El agente lee el contexto asociado y se comporta en consecuencia.

---

### Preparación

El script de ejecución de la siguiente sección recibe como argumento de línea de comandos la URL de tu despliegue en ejecución. Puedes apuntar a tu despliegue en la nube de la lección anterior o a un servidor de desarrollo local. Si usas el servidor de desarrollo local y no lo has iniciado, tendrás que arrancarlo con este comando:

```bash
cd lca-deployment/python/deep_tutor
uv run langgraph dev
```

---

### Ejecutar la lección

Los pasos siguientes interactúan con tu despliegue mediante el SDK. Puedes ejecutarlos tú mismo así:

**Python — deployed**

```bash
cd lca-deployment/python
uv run m2/m2.2-assistants.py https://tutor-xyz.us.langgraph.app
```
**Python — local**

```bash
cd lca-deployment/python
uv run m2/m2.2-assistants.py
```

---

### Paso 1: Conectarse

La misma configuración de cliente que en m2.1 — se incluye aquí para que el script sea autónomo.

```python
# python/m2/m2.2-assistants.py
DEPLOYMENT_URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:2024"
API_KEY = os.environ.get("LANGSMITH_API_KEY", "")

client = get_client(url=DEPLOYMENT_URL, api_key=API_KEY)
print(f"✅ Connected: {DEPLOYMENT_URL}")
```

```
✅ Connected: https://tutor-<hash>.us.langgraph.app/
```

---

### Paso 2: Crear un asistente con nombre

Llama a `client.assistants.create()` con el `graph_id`, un `name` y un `context`. El contexto son valores tipados de ejecución que coinciden con el `context_schema` del grafo. Para el tutor, el agente lee `module_id` para cargar las skills de enseñanza correctas y `store_namespace` para buscar el perfil guardado del estudiante.

El contexto se guarda en el servidor, en el registro del asistente. **No** lo reenvías en cada ejecución — el servidor lo aplica automáticamente siempre que uses ese `assistant_id`.

```python
# python/m2/m2.2-assistants.py
assistant_m1 = await client.assistants.create(
    graph_id="tutor",
    name="Tutor — Module 1",
    context={
        "module_id": "module-1",
        "store_namespace": "",
    },
)
print(f"✅ Created assistant_m1: {assistant_m1['assistant_id']}  name={assistant_m1['name']}")
```

```
✅ Created assistant_m1: d4abf099-cb96-4b09-8433-f718d340e271  name=Tutor — Module 1
```

> **Consejo — actualizar el contexto:** Puedes cambiar el contexto después de crearlo con `client.assistants.update(assistant_id, context={...})`. La actualización **reemplaza** todo el objeto de contexto — pasa todos los campos que quieras conservar, no solo los que cambian.

---

### Paso 3: Crear un hilo

Un nuevo hueco de conversación para este asistente.

```python
# python/m2/m2.2-assistants.py
thread = await client.threads.create()
print(f"✅ Thread created: {thread['thread_id']}")
```

```
✅ Thread created: 019e4b29-7557-7333-9e06-2ff58d4a02a3
```

---

### Paso 4: Ejecutar

La misma llamada `runs.wait()` que en m2.1, pero pasando el id del asistente con nombre en lugar del nombre del grafo. El servidor recupera el contexto asociado y el agente responde desde la perspectiva del módulo 1.

```python
# python/m2/m2.2-assistants.py
query = "In one sentence, what module is this?"
print(f"\n→ Running (wait, assistant_m1): {query}")
result = await client.runs.wait(
    thread["thread_id"],
    assistant_m1["assistant_id"],
    input={"messages": [{"role": "user", "content": query}]},
)
messages = result.get("messages", [])
if messages:
    content = messages[-1].get("content", "")
    if isinstance(content, list):
        content = "".join(
            b.get("text", "") for b in content
            if isinstance(b, dict) and b.get("type") == "text"
        )
    print(f"✅ Response: {content}")
```

```
→ Running (wait, assistant_m1): In one sentence, what module is this?
✅ Response: This is module-1 — LangGraph Deployment Architecture.
```

---

### Paso 5: La misma pregunta, distinto contexto

Crea un segundo asistente con `module_id="module-2"`, dale su propio hilo y envía la misma pregunta — esta vez en streaming. El agente responde desde la perspectiva del módulo 2. Lo único que ha cambiado es el contexto asociado a cada asistente.

```python
# python/m2/m2.2-assistants.py
assistant_m2 = await client.assistants.create(
    graph_id="tutor",
    name="Tutor — Module 2",
    context={
        "module_id": "module-2",
        "store_namespace": "",
    },
)
print(f"\n✅ Created assistant_m2: {assistant_m2['assistant_id']}  name={assistant_m2['name']}")

thread_m2 = await client.threads.create()
print(f"✅ Thread created: {thread_m2['thread_id']}")

print(f"\n→ Running (stream, assistant_m2): {query}")
print("✅ Response: ", end="", flush=True)
async for event in client.runs.stream(
    thread_m2["thread_id"],
    assistant_m2["assistant_id"],
    input={"messages": [{"role": "user", "content": query}]},
    stream_mode="messages-tuple",
):
    if event.event != "messages":
        continue
    message_chunk, _metadata = event.data
    if message_chunk.get("type") != "AIMessageChunk":
        continue  # skip tool calls / tool results — show only the agent's reply
    content = message_chunk.get("content", "")
    if isinstance(content, list):
        content = "".join(
            b.get("text", "") for b in content
            if isinstance(b, dict) and b.get("type") == "text"
        )
    if content:
        print(content, end="", flush=True)
print()
```

```
✅ Created assistant_m2: 2a8e1b51-3f9e-4c1e-9b8d-08a3e9c5f2a1  name=Tutor — Module 2
✅ Thread created: 019e4b30-04b1-7a2c-b1aa-9d5f02a8c191

→ Running (stream, assistant_m2): In one sentence, what module is this?
✅ Response: This is module-2 — Using Your Deployment.
```

---

### Paso 6: Eliminar ambos asistentes

Eliminar un asistente libera el registro de configuración. **No** afecta a los contenedores en ejecución ni a los recursos de cómputo — los asistentes son solo configuración.

```python
# python/m2/m2.2-assistants.py
await client.assistants.delete(assistant_m1["assistant_id"])
print(f"\n✅ Deleted assistant_m1: {assistant_m1['assistant_id']}")
await client.assistants.delete(assistant_m2["assistant_id"])
print(f"✅ Deleted assistant_m2: {assistant_m2['assistant_id']}")
```

```
✅ Deleted assistant_m1: d4abf099-cb96-4b09-8433-f718d340e271
✅ Deleted assistant_m2: 2a8e1b51-3f9e-4c1e-9b8d-08a3e9c5f2a1
```

---

### Aparte: contexto por ejecución

Guardar el contexto en el asistente es el caso habitual. Para variaciones puntuales también puedes pasar `context` directamente a `runs.wait()` o `runs.stream()` — los valores se usan solo en esa ejecución y no cambian lo guardado en el asistente:

```python
result = await client.runs.wait(
    thread["thread_id"],
    assistant_m1["assistant_id"],
    input={"messages": [{"role": "user", "content": "What module is this?"}]},
    context={"module_id": "module-2", "store_namespace": ""},   # overrides for this call only
)
```

---

### Comprueba lo aprendido

**Pregunta:** ¿Qué es un asistente de LangSmith?

**A)** Un registro de configuración sobre un grafo desplegado

**B)** Un grafo desplegado aparte con su propio código

**C)** Un hilo que guarda el historial de conversación

**D)** Una instancia de modelo que se ejecuta en el despliegue

**Respuesta: A** ✅

Un asistente es un registro de configuración asociado a un grafo desplegado. Contiene valores de contexto que el grafo lee en tiempo de ejecución. El grafo (el código) se comparte; los asistentes diferencian el comportamiento mediante el contexto guardado — sin redesplegar.

**Pregunta:** ¿Dónde guarda el despliegue el contexto que defines en un asistente?

**A)** En tu proceso cliente, enviado con cada petición

**B)** En cada hilo, junto al historial de conversación

**C)** En el registro del asistente, en el servidor

**D)** En el código fuente del grafo

**Respuesta: C** ✅

El contexto se persiste en el servidor, en el registro del asistente. A cada ejecución que referencia al asistente se le inyecta el contexto automáticamente — no lo reenvías en cada llamada.

**Pregunta:** Un asistente tiene contexto con `module_id` y `store_namespace` definidos. Llamas a assistants.update() pasando un contexto nuevo solo con `module_id`. ¿Qué pasa con `store_namespace`?

**A)** Se conserva — update fusiona los campos nuevos con los existentes

**B)** Se conserva pero pasa a ser de solo lectura

**C)** La llamada falla porque falta `store_namespace` en la actualización

**D)** Se elimina — update reemplaza todo el objeto de contexto

**Respuesta: D** ✅

update() reemplaza todo el objeto de contexto — no lo fusiona. Para conservar `store_namespace` debes incluirlo en la llamada de actualización junto con `module_id`.

**Pregunta:** Un asistente tiene guardado un contexto con `module_id` = module-1. En una llamada a runs.wait() pasas contexto con `module_id` = module-2. Tras la ejecución, ¿qué contiene el contexto guardado del asistente?

**A)** `module_id` ahora es module-2 — la sustitución se persiste

**B)** `module_id` sigue siendo module-1 — la sustitución se aplicó solo a esa ejecución

**C)** `module_id` pasa a ser ambos valores en una lista

**D)** La ejecución falla porque no se puede pasar contexto en tiempo de ejecución

**Respuesta: B** ✅

Pasar contexto a runs.wait() o runs.stream() lo sustituye solo para esa ejecución. El contexto persistido del asistente no se modifica, por eso este patrón sirve para variaciones puntuales sin alterar la configuración guardada.

---

### Resumen

* Los **asistentes** son registros de configuración sobre un grafo desplegado — cada uno guarda un valor de `context` usado en tiempo de ejecución.
* `client.assistants.create(graph_id=..., name=..., context=...)` crea una variante con nombre en una sola llamada.
* El **contexto** se guarda en el servidor, en el asistente — se define una vez y se aplica automáticamente en cada ejecución.
* `client.assistants.update(...)` reemplaza todo el objeto de contexto — incluye todos los campos, no solo los que cambian.
* Dos asistentes sobre el mismo grafo se comportan de forma distinta con distinto contexto — sin cambiar código.
* Eliminar un asistente solo libera el registro de configuración — no afecta al cómputo.

---

### Referencias

* [Asistentes de LangSmith](https://docs.langchain.com/langsmith/assistants)
* [API Create Assistant](https://docs.langchain.com/langsmith/agent-server-api/assistants/create-assistant)
* [API Patch Assistant](https://docs.langchain.com/langsmith/agent-server-api/assistants/patch-assistant)
* [SDK de LangGraph (Python)](https://langchain-ai.github.io/langgraph/cloud/reference/sdk/python_sdk_ref/)
* [SDK de LangGraph (TypeScript)](https://langchain-ai.github.io/langgraphjs/reference/)

---

## La interfaz del Tutor

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/ZFYoDUQIm8I

En las lecciones anteriores te conectaste a tu agente con un cliente sencillo. En esta lección verás cómo se usan las mismas capacidades en una aplicación real.   
Recorrerás las piezas clave de código que conectan la interfaz del tutor con tu agente desplegado. La interfaz usa un patrón de proxy en servidor — un servidor FastAPI (Python) o Hono (TypeScript) usa el SDK de LangGraph para crear un cliente, gestionar hilos y transmitir respuestas, igual que hiciste en m2.1 y m2.2.

El navegador habla con el servidor; el servidor habla con LangGraph. El servidor se despliega junto con el agente como una ruta personalizada. Más sobre esto en la siguiente lección.

---

### Arquitectura

```
Browser (index.html)
      |
      | POST /chat
      v
Server (app.py / app.ts, agent_client.py / agentClient.ts)   ← custom route, co-deployed with the agent
      |
      | LangGraph SDK
      v
LangGraph Agent (agent.py / agent.ts)
      |
      | LLM provider
      v
LLM
```

El navegador envía mensajes al servidor, que usa el SDK de LangGraph para reenviar las peticiones al agente. Ambos se ejecutan dentro del mismo despliegue.

---

### Acceder a la interfaz

La interfaz se sirve directamente desde tu despliegue. Abre la URL de tu despliegue en un navegador:

```text
https://your-deployment.us.langgraph.app
```

Para desarrollo local, inicia el agente con `langgraph dev` y abre `http://localhost:2024`.

---

### La pestaña Setup

La pestaña **setup** tiene dos vistas: **register** (primera visita) y **log in** (visitas posteriores). Registrarse requiere nombre, apellidos, correo y, opcionalmente, objetivos del curso. Al registrarte se crea un asistente y un hilo por módulo y se guardan en `localStorage`. Log in restaura una sesión existente mediante el correo.

---

### Preparación: `createClient` y `createStudentSessions`

El flujo de preparación vive en `agent_client.py` / `agentClient.ts` y usa dos funciones auxiliares. `create_client` construye un cliente del SDK de LangGraph apuntando al despliegue. `create_student_sessions` crea un asistente y un hilo por módulo, cada uno configurado con el espacio de nombres del estudiante.

#### Crear un cliente

```python
# python/deep_tutor/ui/agent_client.py
def create_client(deployment_url: str) -> LangGraphClient:
    api_key = os.environ.get("DEEP_TUTOR_API_KEY", "")
    return get_client(url=deployment_url, api_key=api_key)
```

Mismo patrón que en m2.1 — la URL se deriva de la petición (mediante `deployment.py` / `deployment.ts`) y la clave de API sale del entorno. `DEEP_TUTOR_API_KEY` es el mismo valor que `LANGSMITH_API_KEY` bajo un nombre no reservado; consulta m1.2 para ver por qué hace falta el alias.

#### Crear las sesiones del estudiante

Se llama una sola vez en el registro. Crea un asistente y un hilo por módulo — cada pareja registra de forma independiente la conversación y la configuración de un estudiante para ese módulo.

```python
# python/deep_tutor/ui/agent_client.py
async def create_student_sessions(
    client: LangGraphClient,
    first_name: str = "Student",
    last_name: str = "",
    email: str = "",
    namespace: str = "",
) -> list[dict]:
    student_name = f"{first_name} {last_name}".strip()
    sessions = []
    for module in MODULES:
        assistant = await client.assistants.create(
            graph_id="tutor",
            name=f"{student_name} — {module['id']}",
            context={
                "module_id": module["id"],
                "store_namespace": namespace,
            },
        )
        thread = await client.threads.create()
        sessions.append({
            "module_id": module["id"],
            "assistant_id": assistant["assistant_id"],
            "thread_id": thread["thread_id"],
        })
    return sessions
```

El `assistant_id` y el `thread_id` de cada módulo se guardan en `localStorage` — el navegador los envía en cada petición a `/chat`, de modo que el servidor siempre encamina al asistente y al hilo de conversación correctos.

---

### Streaming: `streamResponse`

`stream_mode="messages-tuple"` entrega deltas de tokens a medida que el LLM los genera. Cada evento es una tupla `(message_chunk, metadata)` — `message_chunk` es el contenido nuevo y `metadata` contiene detalles del nodo y de la invocación.

Algunos LLM devuelven el contenido como una lista de bloques tipados en lugar de una cadena simple, así que también lo normalizamos.

```python
# python/deep_tutor/ui/agent_client.py
async def stream_response(
    client: LangGraphClient,
    thread_id: str,
    assistant_id: str,
    message: str,
) -> AsyncGenerator[str, None]:
    async for event in client.runs.stream(
        thread_id,
        assistant_id,
        input={"messages": [{"role": "user", "content": message}]},
        stream_mode="messages-tuple",
    ):
        if event.event != "messages":
            continue
        message_chunk, _metadata = event.data
        if message_chunk.get("type") != "AIMessageChunk":
            continue  # skip tool calls / tool results — show only the agent's reply
        content = message_chunk.get("content", "")
        if isinstance(content, list):
            content = "".join(
                b.get("text", "") for b in content
                if isinstance(b, dict) and b.get("type") == "text"
            )
        if content:
            yield content
```

---

### El endpoint /chat

`/chat` en `app.py` / `app.ts` es la ruta HTTP fina que expone `stream_response` / `streamResponse` al navegador. El navegador pasa `assistant_id` y `thread_id` directamente — ambos se crearon en el registro y se guardaron en `localStorage`.

```python
# python/deep_tutor/ui/app.py
@app.post("/chat")
async def chat(request: Request, req: ChatRequest):
    client = get_cached_client(get_deployment_url(request))
    return StreamingResponse(
        stream_response(client, req.thread_id, req.assistant_id, req.message),
        media_type="text/plain",
    )
```

El servidor deriva la URL del despliegue a partir de las cabeceras de la petición entrante en lugar de recibirla del navegador — la lección m2.4 explica cómo funciona.

---

### Resumen

* La interfaz usa un **patrón de proxy en servidor** — el navegador habla con un servidor FastAPI (Python) o Hono (TypeScript), que usa el SDK de LangGraph para reenviar las peticiones al agente.
* El servidor se despliega junto con el agente como ruta personalizada — no hay un servidor aparte que ejecutar. m2.4 explica cómo funciona.
* `create_client` construye un cliente del SDK (URL derivada de la petición, clave de API del entorno). `create_student_sessions` crea un asistente y un hilo por módulo, cada uno configurado con `module_id` y `store_namespace`.
* `stream_response` emite deltas de tokens mediante el modo de streaming `messages-tuple` y normaliza los bloques de contenido en formato lista para los LLM que los devuelven.
* El `assistant_id` y el `thread_id` se guardan en `localStorage` y se envían en cada petición a `/chat` — no hay estado de sesión en el servidor.
* `/chat` es un manejador de ruta fino que canaliza `stream_response` hacia una respuesta HTTP en streaming.

---

### Referencias

* [SDK de LangGraph (Python)](https://langchain-ai.github.io/langgraph/cloud/reference/sdk/python_sdk_ref/)
* [SDK de LangGraph (TypeScript)](https://langchain-ai.github.io/langgraphjs/reference/)
* [FastAPI StreamingResponse](https://fastapi.tiangolo.com/advanced/custom-response/#streamingresponse)

---

## Rutas integradas y personalizadas

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/FvA6xBlvyb5

Cada despliegue de LangSmith expone un conjunto de endpoints HTTP. La mayoría son *integrados* — la API del Agent Server, que permite a los clientes gestionar ejecuciones, hilos, asistentes y el store. También puedes ampliar el despliegue con endpoints *personalizados* — tus propias rutas montadas junto a las integradas. Así se sirve la interfaz del tutor directamente desde el despliegue, sin servidor aparte.

---

### Rutas integradas: la API del Agent Server

Cada despliegue ejecuta el runtime del Agent Server de LangSmith, que expone más de 30 endpoints agrupados aproximadamente así:

| Grupo de rutas | Propósito |
| --- | --- |
| `/runs/*` | Iniciar y gestionar ejecuciones |
| `/threads/*` | Gestionar hilos de conversación y checkpoints |
| `/assistants/*` | Crear, listar, actualizar y eliminar asistentes |
| `/store/*` | Leer/escribir memoria clave-valor |
| `/mcp/*` | Recursos del Model Context Protocol |
| `/ok`, `/info`, `/docs`, `/auth/*` | Salud, metadatos, Swagger y autenticación |

Ya has usado `/runs`, `/threads` y `/assistants` de forma indirecta mediante el SDK de LangGraph en m2.1 y m2.2 — esas llamadas del SDK se traducen en peticiones HTTP contra estas rutas integradas.

#### Explorar todas las rutas

Cada despliegue expone además una interfaz Swagger en `/docs` que lista todos los endpoints disponibles con sus esquemas de petición/respuesta — integrados y personalizados juntos:

```text
{deployment-url}/docs
```

Para desarrollo local:

```text
http://localhost:2024/docs
```

Para el esquema completo, consulta la [referencia de la API del Agent Server](https://docs.langchain.com/langsmith/server-api-ref). Para Python, la [referencia del SDK de LangGraph](https://langchain-ai.github.io/langgraph/cloud/reference/sdk/python_sdk_ref/) documenta directamente las clases del cliente.

---

### Rutas personalizadas

El campo `http.app` de `langgraph.json` apunta a un objeto de aplicación web. LangSmith lo monta junto a las rutas integradas, de modo que tus endpoints viven en la misma URL que la API del agente.

```json
{
  "dependencies": ["."],
  "graphs": {
    "tutor": "./agent/agent.py:graph"
  },
  "http": {
    "app": "./ui/app.py:app"
  },
  "env": "../.env"
}
```

La documentación lo describe como «una aplicación Starlette en Python o una aplicación Hono en JavaScript». El servidor del tutor usa FastAPI (Python) y Hono (TypeScript).

---

#### Las rutas personalizadas del tutor

El servidor del tutor añade varios endpoints sobre la API integrada del Agent Server:

| Ruta | Método | Propósito |
| --- | --- | --- |
| `/` | GET | Sirve `index.html` |
| `/modules` | GET | Devuelve la lista de módulos |
| `/register` | POST | Crea el perfil del estudiante, los asistentes y los hilos |
| `/login` | POST | Busca a un estudiante existente por correo |
| `/chat` | POST | Transmite una respuesta del agente |
| `/resources` | GET | Devuelve todos los asistentes e hilos (para depuración) |

Estos aparecen en `/docs` junto a las rutas integradas.

---

**Llamar de vuelta al despliegue**

El servidor usa el SDK de LangGraph para reenviar las peticiones al agente — lo que significa que necesita saber cómo hablar con el agente. La implementación del tutor deriva la URL del despliegue de la petición HTTP entrante. Esto permite usar más adelante el servidor en el curso como servidor independiente en lugar de co-desplegado. No es necesariamente un enfoque recomendado en el caso general. El cliente interno de loopback, que no requiere la URL, es un enfoque alternativo.

---

### Comprueba lo aprendido

**Pregunta:** Cuando llamas a client.runs.wait(...) con el SDK de LangGraph, ¿qué ocurre realmente en la red?

**A)** El SDK ejecuta el grafo en local e ignora el despliegue

**B)** El SDK abre una conexión WebSocket con el agente

**C)** El SDK envía una petición HTTP al endpoint integrado /runs del despliegue

**D)** El SDK llama a una ruta personalizada que has definido

**Respuesta: C** ✅

Cada llamada del SDK es HTTP por debajo. client.runs.wait envía un POST al endpoint /runs del despliegue; client.threads.create llama a /threads, y así sucesivamente. El SDK es una envoltura fina sobre la API del Agent Server.

**Pregunta:** ¿Qué campo de langgraph.json registra una aplicación web personalizada junto a la API integrada del Agent Server?

**A)** http.app

**B)** graphs

**C)** routes

**D)** custom\_endpoints

**Respuesta: A** ✅

http.app es el campo de langgraph.json que monta una aplicación web personalizada junto a las rutas integradas. El valor apunta a una aplicación Starlette en Python o a una aplicación Hono en JavaScript.

**Pregunta:** ¿Dónde puedes ver una lista de todos los endpoints HTTP que expone tu despliegue — integrados y personalizados?

**A)** {deployment-url}/

**B)** {deployment-url}/health

**C)** El archivo langgraph.json

**D)** {deployment-url}/docs

**Respuesta: D** ✅

Cada despliegue expone una interfaz Swagger en /docs que lista todos los endpoints disponibles — integrados y personalizados juntos — con sus esquemas de petición/respuesta.

---

### Resumen

* Cada despliegue ejecuta la API del Agent Server — endpoints HTTP integrados para ejecuciones, hilos, asistentes, store y más. Visita `{deployment-url}/docs` para ver la lista completa.
* `http.app` en `langgraph.json` registra una aplicación web como rutas **personalizadas** junto a las integradas.
* El servidor del tutor añade `/`, `/modules`, `/register`, `/login`, `/chat` y `/resources`.
* Las rutas personalizadas que llaman de vuelta al mismo despliegue necesitan saber cómo hablar con el agente. El tutor deriva la URL del despliegue de las cabeceras de la petición entrante; un cliente interno de loopback es un enfoque alternativo que no requiere la URL.

---

### Referencias

* [LangSmith: cómo añadir rutas personalizadas](https://docs.langchain.com/langsmith/custom-routes)
* [Referencia de la API del Agent Server](https://docs.langchain.com/langsmith/server-api-ref)
* [SDK de LangGraph (Python)](https://langchain-ai.github.io/langgraph/cloud/reference/sdk/python_sdk_ref/)
* [FastAPI](https://fastapi.tiangolo.com/)
* [Hono](https://hono.dev/)

---

## Código fuente del repositorio

<details>
<summary><code>m2/m2.1-connecting.py</code></summary>

**`m2/m2.1-connecting.py`**

```python
"""
m2.1 — Connecting to your deployment

Demonstrates the basic connect → thread → run flow against a deployed agent.
Uses the default assistant (graph name "tutor") — no named assistant required.

Steps:
  1. Connect to your deployment
  2. Create a thread
  3. Run (wait) against the default assistant
  4. Stream the response

Documentation:
  LangGraph SDK (Python): https://langchain-ai.github.io/langgraph/cloud/reference/sdk/python_sdk_ref/
  Run execution lifecycle: https://docs.langchain.com/langsmith/agent-server#run-execution-lifecycle
"""

import asyncio
import os
import sys

import httpx
from dotenv import load_dotenv
from langgraph_sdk import get_client

load_dotenv(override=True)  # prefer .env file

_url_provided = len(sys.argv) > 1
DEPLOYMENT_URL = sys.argv[1] if _url_provided else "http://localhost:2024"
API_KEY = os.environ.get("LANGSMITH_API_KEY", "")

CHECK = "✅"
ARROW = "→"


async def check_connection() -> None:
    try:
        async with httpx.AsyncClient() as http:
            r = await http.get(f"{DEPLOYMENT_URL}/ok", timeout=5)
            r.raise_for_status()
    except Exception as e:
        if _url_provided:
            sys.exit(f"Cannot reach deployment at {DEPLOYMENT_URL}\nCheck the URL and try again.\n{e}")
        else:
            sys.exit(f"Cannot reach local dev server at {DEPLOYMENT_URL}\nIs `langgraph dev` running?\n{e}")


async def main():
    await check_connection()

    # ---------------------------------------------------------------------------
    # Step 1: Connect to your deployment
    # ---------------------------------------------------------------------------

    client = get_client(url=DEPLOYMENT_URL, api_key=API_KEY)
    print(f"{CHECK} Connected: {DEPLOYMENT_URL}")

    # ---------------------------------------------------------------------------
    # Step 2: Create a thread
    # ---------------------------------------------------------------------------

    thread = await client.threads.create()
    print(f"{CHECK} Thread created: {thread['thread_id']}")

    # ---------------------------------------------------------------------------
    # Step 3: Run against the default assistant
    #
    # "tutor" is the graph name — it doubles as the assistant_id of the default
    # assistant that the deployment created for that graph.
    # ---------------------------------------------------------------------------

    query = "In one sentence, what is the LangGraph runtime?"
    print(f"\n{ARROW} Running (wait): {query}")
    result = await client.runs.wait(
        thread["thread_id"],
        "tutor",
        input={"messages": [{"role": "user", "content": query}]},
    )
    messages = result.get("messages", [])
    if messages:
        content = messages[-1].get("content", "")
        if isinstance(content, list):
            content = "".join(
                b.get("text", "") for b in content
                if isinstance(b, dict) and b.get("type") == "text"
            )
        print(f"{CHECK} Response: {content}")

    # ---------------------------------------------------------------------------
    # Step 4: Stream the response
    # ---------------------------------------------------------------------------

    query = "In one sentence, what does the Agent Server include?"
    print(f"\n{ARROW} Running (stream): {query}")
    print(f"{CHECK} Response: ", end="", flush=True)
    async for event in client.runs.stream(
        thread["thread_id"],
        "tutor",
        input={"messages": [{"role": "user", "content": query}]},
        stream_mode="messages-tuple",
    ):
        if event.event != "messages":
            continue
        message_chunk, _metadata = event.data
        if message_chunk.get("type") != "AIMessageChunk":
            continue  # skip tool calls / tool results — show only the agent's reply
        content = message_chunk.get("content", "")
        if isinstance(content, list):
            content = "".join(
                b.get("text", "") for b in content
                if isinstance(b, dict) and b.get("type") == "text"
            )
        if content:
            print(content, end="", flush=True)
    print()


if __name__ == "__main__":
    asyncio.run(main())
```

</details>

<details>
<summary><code>m2/m2.2-assistants.py</code></summary>

**`m2/m2.2-assistants.py`**

```python
"""
m2.2 — Assistants and Context

Demonstrates creating named assistants with custom context, and how two
assistants on the same graph behave differently based on the context bound
to each.

Steps:
  1. Connect to your deployment
  2. Create a named assistant (assistant_m1) with module-1 context
  3. Create a thread
  4. Run (wait) — module-1 response
  5. Create a second named assistant (assistant_m2) with module-2 context +
     a new thread + a streamed run — module-2 response
  6. Delete both assistants

Documentation:
  LangSmith Assistants:    https://docs.langchain.com/langsmith/assistants
  Create Assistant API:    https://docs.langchain.com/langsmith/agent-server-api/assistants/create-assistant
  Patch Assistant API:     https://docs.langchain.com/langsmith/agent-server-api/assistants/patch-assistant
  LangGraph SDK (Python):  https://langchain-ai.github.io/langgraph/cloud/reference/sdk/python_sdk_ref/
"""

import asyncio
import os
import sys

import httpx
from dotenv import load_dotenv
from langgraph_sdk import get_client

load_dotenv(override=True)  # prefer .env file

_url_provided = len(sys.argv) > 1
DEPLOYMENT_URL = sys.argv[1] if _url_provided else "http://localhost:2024"
API_KEY = os.environ.get("LANGSMITH_API_KEY", "")

CHECK = "✅"
ARROW = "→"


async def check_connection() -> None:
    try:
        async with httpx.AsyncClient() as http:
            r = await http.get(f"{DEPLOYMENT_URL}/ok", timeout=5)
            r.raise_for_status()
    except Exception as e:
        if _url_provided:
            sys.exit(f"Cannot reach deployment at {DEPLOYMENT_URL}\nCheck the URL and try again.\n{e}")
        else:
            sys.exit(f"Cannot reach local dev server at {DEPLOYMENT_URL}\nIs `langgraph dev` running?\n{e}")


async def main():
    await check_connection()

    # ---------------------------------------------------------------------------
    # Step 1: Connect to your deployment
    # ---------------------------------------------------------------------------

    client = get_client(url=DEPLOYMENT_URL, api_key=API_KEY)
    print(f"{CHECK} Connected: {DEPLOYMENT_URL}")

    # ---------------------------------------------------------------------------
    # Step 2: Create a named assistant for module 1
    #
    # Context is stored server-side on the assistant. Every run that uses this
    # assistant_id gets module_id and store_namespace injected automatically.
    # ---------------------------------------------------------------------------

    assistant_m1 = await client.assistants.create(
        graph_id="tutor",
        name="Tutor — Module 1",
        context={
            "module_id": "module-1",
            "store_namespace": "",
        },
    )
    print(f"{CHECK} Created assistant_m1: {assistant_m1['assistant_id']}  name={assistant_m1['name']}")

    # ---------------------------------------------------------------------------
    # Step 3: Create a thread
    # ---------------------------------------------------------------------------

    thread = await client.threads.create()
    print(f"{CHECK} Thread created: {thread['thread_id']}")

    # ---------------------------------------------------------------------------
    # Step 4: Run against the named assistant
    # ---------------------------------------------------------------------------

    query = "In one sentence, what module is this?"
    print(f"\n{ARROW} Running (wait, assistant_m1): {query}")
    result = await client.runs.wait(
        thread["thread_id"],
        assistant_m1["assistant_id"],
        input={"messages": [{"role": "user", "content": query}]},
    )
    messages = result.get("messages", [])
    if messages:
        content = messages[-1].get("content", "")
        if isinstance(content, list):
            content = "".join(
                b.get("text", "") for b in content
                if isinstance(b, dict) and b.get("type") == "text"
            )
        print(f"{CHECK} Response: {content}")

    # ---------------------------------------------------------------------------
    # Step 5: Second assistant with module-2 context — streaming
    #
    # Same graph, same question. Different context => different answer.
    # ---------------------------------------------------------------------------

    assistant_m2 = await client.assistants.create(
        graph_id="tutor",
        name="Tutor — Module 2",
        context={
            "module_id": "module-2",
            "store_namespace": "",
        },
    )
    print(f"\n{CHECK} Created assistant_m2: {assistant_m2['assistant_id']}  name={assistant_m2['name']}")

    thread_m2 = await client.threads.create()
    print(f"{CHECK} Thread created: {thread_m2['thread_id']}")

    print(f"\n{ARROW} Running (stream, assistant_m2): {query}")
    print(f"{CHECK} Response: ", end="", flush=True)
    async for event in client.runs.stream(
        thread_m2["thread_id"],
        assistant_m2["assistant_id"],
        input={"messages": [{"role": "user", "content": query}]},
        stream_mode="messages-tuple",
    ):
        if event.event != "messages":
            continue
        message_chunk, _metadata = event.data
        if message_chunk.get("type") != "AIMessageChunk":
            continue  # skip tool calls / tool results — show only the agent's reply
        content = message_chunk.get("content", "")
        if isinstance(content, list):
            content = "".join(
                b.get("text", "") for b in content
                if isinstance(b, dict) and b.get("type") == "text"
            )
        if content:
            print(content, end="", flush=True)
    print()

    # ---------------------------------------------------------------------------
    # Step 6: Delete both assistants
    #
    # Frees the configuration records. Does not affect compute or running
    # containers — assistants are config only.
    # ---------------------------------------------------------------------------

    await client.assistants.delete(assistant_m1["assistant_id"])
    print(f"\n{CHECK} Deleted assistant_m1: {assistant_m1['assistant_id']}")
    await client.assistants.delete(assistant_m2["assistant_id"])
    print(f"{CHECK} Deleted assistant_m2: {assistant_m2['assistant_id']}")


if __name__ == "__main__":
    asyncio.run(main())
```

</details>

---

## Checklist

- [ ] Un cliente del SDK apunta a la URL del despliegue con la clave de API; `runs.wait()` = `invoke`, `runs.stream()` = `astream`.
- [ ] Hilo = historial en el almacén de checkpoints; pasar `thread_id` en cada ejecución de la conversación.
- [ ] Asistente = registro de configuración (contexto) sobre un grafo desplegado; `assistants.create/update/delete`; `update` reemplaza todo el contexto.
- [ ] El contexto también puede pasarse por ejecución (solo esa ejecución).
- [ ] La interfaz del Tutor usa un servidor proxy (FastAPI) co-desplegado como ruta personalizada (`http.app`).
- [ ] `/docs` (Swagger) lista todos los endpoints, integrados y personalizados.


## Siguiente

Módulo 3 · Recorrido por la interfaz (solo vídeo).

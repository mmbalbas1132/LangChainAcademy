# Módulo 4 · Memoria y almacenamiento en los despliegues

> **Curso:** Introduction to LangSmith Deployment (LangChain Academy)
> **Fuentes:** lecciones oficiales en texto (páginas de `langchain-ai.github.io/lca-lessons/deployment/`, incrustadas en la plataforma) y repositorio público `langchain-ai/lca-deployment` (commit `d155358`, carpeta `python/`). Página: https://academy.langchain.com/courses/take/langsmith-deployment
> **Nota de fidelidad:** este curso se imparte con **lecciones en texto**; casi todas llevan un vídeo de Descript, cuyo enlace se indica pero **sin transcripción accesible** (no hay archivo de transcripciones), por lo que no se resumen. Tampoco hay texto en los vídeos «Welcome», introducciones de módulo, «UI Walkthrough» y «Conclusion». Aquí se traduce la **versión en texto**. Los bloques de código, comandos y prompts van **sin modificar** (solo la versión **Python**: se omite el código y las notas específicas de TypeScript, y la lección «Getting Set Up (TypeScript)»); los comentarios del código y las salidas de ejemplo se dejan en inglés. Las imágenes no se incluyen; de los diagramas interactivos se traduce el texto de cada paso. Los tests de «Check your understanding» sí se traducen. Las encuestas de feedback no se incluyen.

## Introducción

Los tres tipos de almacenamiento de un despliegue (checkpointer, Store y sistema de archivos local), su alcance, duración y comportamiento ante fallos y redespliegues; cómo acceder a ellos con el SDK y cómo los usa el Tutor con deepagents. Contiene 3 textos: «Memory in LangGraph Deployments», «Accessing Storage» y «Memory in Deep Agents».

**Ideas clave**
- Checkpointer: estado por hilo, de todo el despliegue, sobrevive a redespliegues; permite reanudar en otro contenedor.
- Store: memoria clave-valor a largo plazo (namespace + clave), sobrevive a redespliegues; las escrituras sobreviven a fallos → diseño idempotente.
- Sistema de archivos local: local al contenedor y atado a la imagen; las escrituras en ejecución se pierden.
- El SDK accede a Store y checkpointer por HTTP (con autenticación); desde un nodo se inyectan directamente.
- deepagents abstrae el almacenamiento con `BackendProtocol` (`FilesystemBackend`, `StoreBackend`, `StateBackend`).
- El Tutor lee el perfil del Store en cada llamada al modelo (prompt dinámico); el namespace es el correo con `.` → `_`.

---

## Memoria en los despliegues de LangGraph

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/N2WMiR8xg2M

LangGraph distingue memoria a corto y a largo plazo. LangGraph usa la memoria a corto plazo para guardar el estado de un hilo después de cada superpaso (superstep). Se la denomina memoria de checkpoints. La memoria a largo plazo puede ser leída y escrita por todos los hilos y se denomina store. Cuando se despliega, hay disponible un tercer tipo de almacenamiento — el sistema de archivos local del contenedor. Los sandboxes, que suelen implementarse como máquinas virtuales, también podrían ofrecer almacenamiento, pero no se tratan aquí.

Esta lección describe estas opciones. Destacará aspectos relacionados con el despliegue como:  
- **Alcance del almacenamiento:** si es accesible entre ejecuciones y contenedores o local al contenedor  
- **Duración:** si los objetos guardados persisten más allá de la duración de una ejecución, un hilo o el despliegue  
- **En una nueva revisión:** qué ocurre cuando el despliegue se actualiza con una nueva imagen — si el almacenamiento se sobrescribe o se conservan las entradas  
- **En caso de fallo:** qué ocurre cuando un contenedor falla o se apaga

Una nota de terminología: *En una nueva revisión* significa subir una imagen nueva a un despliegue existente, no borrar y volver a crear el despliegue. La base de datos del despliegue persiste entre redespliegues de imagen — solo desaparece si se elimina el despliegue.

---

### Las tres opciones de almacenamiento

| Almacenamiento | Alcance | Duración | En caso de fallo | En una nueva revisión |
| --- | --- | --- | --- | --- |
| **Checkpointer** | Todo el despliegue | Hilo / Despliegue | Las escrituras se revierten; el paso se reintenta desde el último checkpoint | Se conserva — la BD tiene el alcance del despliegue y sobrevive a las actualizaciones de imagen |
| **Store de LangGraph** | Todo el despliegue | Despliegue | Las escrituras sobreviven; el reintento puede escribir de nuevo — se requiere idempotencia | Se conserva — la BD tiene el alcance del despliegue y sobrevive a las actualizaciones de imagen |
| **Sistema de archivos local** | Local al contenedor | Imagen | Las escrituras se pierden | Se reemplaza — la nueva imagen trae archivos nuevos; las escrituras en tiempo de ejecución se pierden |

#### Checkpointer

Después de cada superpaso, LangGraph escribe el estado actual en la base de datos de checkpoints.

El alcance del almacenamiento del checkpointer es todo el despliegue. Todos los contenedores del despliegue acceden al mismo checkpointer.

Un hilo solo ve sus propios checkpoints. Acumula el historial completo de mensajes y el estado de ese hilo. Esos checkpoints persisten mientras el hilo exista en ese despliegue. Un hilo nuevo empieza de cero.

Puedes configurar un TTL para limpiar datos antiguos de checkpoints. Consulta [Configuración del TTL de hilos y checkpoints](https://docs.langchain.com/langsmith/configure-ttl).

El checkpointer proporciona cómputo duradero. Si la ejecución fallara — por ejemplo, si falla un contenedor — se puede usar el checkpointer para restaurar el hilo en otro contenedor y reanudar la ejecución al inicio del último nodo.

Al redesplegar, el checkpointer se conserva, de modo que los hilos existentes mantienen su estado.

#### Store

El Store es memoria a largo plazo que persiste entre hilos. Es un almacén clave-valor donde cada elemento se identifica con una tupla de espacio de nombres (namespace) y una clave. Mientras que al checkpointer se accede por `thread_id`, al Store se accede por espacio de nombres — cualquier llamante con permiso para leer ese espacio de nombres ve los mismos datos, independientemente de en qué hilo esté (o de que no esté en ninguno). El acceso está sujeto a las reglas de autenticación del despliegue, que se tratan con más detalle en el módulo de autenticación.

El alcance del store es todo el despliegue. Todos los contenedores del despliegue acceden al mismo store.

En caso de fallo, las escrituras completadas persisten y están disponibles cuando se restaura el grafo. Como los nodos reinician la ejecución desde el principio del nodo que falló, cualquier escritura hecha antes del fallo se repetirá, por lo que es importante un diseño idempotente.

El Store sobrevive al redespliegue. Vive en la misma base de datos Postgres que el resto del despliegue, con el alcance del nombre del despliegue.

Puedes escribir en el Store desde fuera del agente (mediante el SDK) o desde dentro de un nodo del grafo.

#### Sistema de archivos local

Cada despliegue se ejecuta en un contenedor Docker. El contenedor tiene un sistema de archivos local — los archivos incluidos en la imagen están disponibles en las rutas esperadas. El agente puede leerlos con E/S de archivos normal.

Los datos incluidos en la imagen pueden ser leídos por todos los agentes de ese contenedor. Escribir es más arriesgado: las ejecuciones pueden moverse entre contenedores (cuando un contenedor se apaga, falla o se sustituye en un redespliegue), y los archivos escritos en tiempo de ejecución no las siguen. Varios agentes que se ejecutan en el mismo contenedor también comparten el mismo sistema de archivos — una escritura de una ejecución es visible para todas las demás ejecuciones de ese contenedor.

Los archivos incluidos en la imagen se reemplazan por archivos nuevos al redesplegar, ya que la nueva imagen trae su propia copia. Los archivos pueden ser idénticos. Pero cualquier escritura que haga el agente en tiempo de ejecución — archivos creados o modificados durante una ejecución — se pierde cuando se sustituye el contenedor.

Actualizar el contenido del sistema de archivos requiere construir y desplegar una nueva imagen.

---

### Acceso al almacenamiento

Hay dos patrones de acceso: desde fuera del despliegue mediante el cliente del SDK, y desde dentro de un nodo del grafo.

| Almacenamiento | Cliente del SDK | Nodo del grafo |
| --- | --- | --- |
| **Checkpointer** | Leer + actualizar el estado y el historial del hilo (`threads.get_state` / `getState`, `threads.get_history` / `getHistory`, `threads.update_state` / `updateState`) | Automático — el estado actual se pasa al nodo; los valores que devuelve el nodo se convierten en el siguiente checkpoint mediante reducers. Sin llamadas directas. |
| **Store** | Leer + escribir (`store.put_item` / `putItem`, `store.get_item` / `getItem`, `store.search_items` / `searchItems`) | Leer + escribir (`store.put`, `store.get`, `store.search`) |
| **Sistema de archivos local** | No accesible | Leer + escribir — E/S de archivos |

El cliente del SDK se conecta por HTTP y requiere autenticación (una clave de API de LangSmith o un token de usuario cuando la autenticación está habilitada).

Dentro de un nodo del grafo, el store se inyecta directamente como un objeto de Python — sin HTTP ni autenticación. El nodo ya está dentro del límite de confianza del despliegue.

---

### Resumen

* Los despliegues de LangGraph exponen tres tipos de almacenamiento: el **checkpointer** (estado por hilo), el **Store** (memoria clave-valor a largo plazo compartida entre hilos) y el **sistema de archivos local** (archivos locales al contenedor incluidos en la imagen).
* El checkpointer y el Store son **de todo el despliegue** y sobreviven al redespliegue. El sistema de archivos local es **local al contenedor** y se reemplaza en cada redespliegue — las escrituras en tiempo de ejecución se pierden.
* El SDK llega al Store y al checkpointer por HTTP con autenticación, pero no puede llegar al sistema de archivos local. Dentro de un nodo del grafo, los tres son accesibles directamente — el nodo está dentro del límite de confianza del despliegue.

---

### Comprueba lo aprendido

**Pregunta:** Escribes un valor en el Store dentro de un nodo del grafo. El nodo falla después. ¿Qué ocurre con la escritura?

**A)** Se revierte — el Store vuelve al valor anterior

**B)** Depende de si el despliegue usa Postgres o Redis

**C)** Se pierde con el contenedor

**D)** Sobrevive — la escritura ya está en Postgres

**Respuesta: D** ✅

Las escrituras en el Store son inmediatas y no son transaccionales respecto a la ejecución del nodo. La escritura sobrevive al fallo. En el reintento, el nodo reinicia la ejecución desde su inicio y por tanto puede escribir de nuevo — por eso importa el diseño idempotente.

**Pregunta:** Un estudiante está a mitad de conversación en el hilo A. Despliegas una nueva imagen. ¿Qué ocurre con el estado de su hilo?

**A)** Se pierde — el checkpointer está ligado a la imagen

**B)** Se conserva — la base de datos del checkpointer sobrevive al redespliegue

**C)** Se conserva, pero solo si el estudiante envía antes un mensaje nuevo

**D)** Depende de si cambió el esquema del grafo

**Respuesta: B** ✅

La base de datos del checkpointer sobrevive al redespliegue, así que el estado guardado de los hilos persiste. LangGraph tolera cambios aditivos de estado y topología, por lo que la mayoría de los redespliegues son seguros — aunque renombrar claves de estado o hacer cambios de tipo incompatibles puede romper hilos en curso. Los detalles importan — consulta la documentación de migraciones de grafos en https://docs.langchain.com/oss/python/langgraph/graph-api#graph-migrations (Python) o https://docs.langchain.com/oss/javascript/langgraph/graph-api#graph-migrations (TypeScript).

**Pregunta:** ¿Qué tipo de almacenamiento NO es accesible desde el cliente del SDK que se ejecuta fuera del despliegue?

**A)** Sistema de archivos local

**B)** Checkpointer

**C)** Store

**D)** Los tres son accesibles

**Respuesta: A** ✅

El sistema de archivos local está dentro del contenedor. El cliente del SDK se conecta por HTTP y no tiene camino hacia él. El Store y el Checkpointer son ambos accesibles mediante el SDK.

**Pregunta:** Escribes un valor en el Store mediante el SDK. ¿Cuándo pasa ese valor a ser visible para los agentes que se ejecutan en el despliegue?

**A)** En el siguiente redespliegue

**B)** Solo después de que el agente se reinicie

**C)** Inmediatamente — la siguiente lectura devuelve el valor nuevo

**D)** Después de la siguiente escritura de checkpoint

**Respuesta: C** ✅

Las escrituras en el Store son inmediatas. El Store se comparte entre todos los contenedores e hilos del despliegue, así que cualquier agente que lea del Store después de la escritura ve el valor nuevo.

---

## Acceder al almacenamiento

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/lNXN4Fadp37

En esta lección usarás el SDK de LangGraph para acceder a dos de los tres tipos de almacenamiento de la lección anterior: leer y escribir en el **Store**, y luego leer el estado de un hilo desde el **Checkpointer**. Usarás el despliegue `deep_tutor` que ya tienes en marcha. (El tercer tipo — el sistema de archivos local del contenedor — no es accesible desde el SDK. Se actualiza desplegando una nueva imagen.)

Acceder al almacenamiento desde fuera del despliegue es útil para precargar contenido del Store (datos semilla, configuración), construir herramientas de administración que lean o editen datos sin invocar al agente, o inspeccionar el Checkpointer para depurar o auditar conversaciones. En `deep_tutor`, las rutas `/register` y `/login` de la interfaz usan el Store para guardar y consultar perfiles de estudiantes; el Checkpointer guarda el historial de conversación que permite a los estudiantes retomar hilos entre sesiones del navegador.

Al final habrás:  
- Escrito un perfil de estudiante en el Store y vuelto a leerlo  
- Enviado un mensaje al agente y leído el estado resultante del hilo desde el Checkpointer

---

### Preparación

Estos scripts se ejecutan contra tu despliegue `deep_tutor` — por defecto el servidor de desarrollo local, o la nube si pasas una URL.

Para usar un servidor de desarrollo local, inícialo si no está ya en marcha:

```bash
cd lca-deployment/python/deep_tutor
uv run langgraph dev
```

En una segunda terminal ejecutarás los scripts del ejercicio. Las dependencias y el `.env` ya se configuraron en la preparación de m0 — Python usa `python/.env`, TypeScript usa `typescript/.env`. Ambos se cargan automáticamente al ejecutar un script.

---

### Parte 1: El Store

**Python — deployed**

```bash
cd lca-deployment/python
uv run m4/l2/store.py https://tutor-xyz.us.langgraph.app
```
**Python — local**

```bash
cd lca-deployment/python
uv run m4/l2/store.py
```

#### Leer/escribir en el Store

El Store es un almacén clave-valor. Cada elemento se identifica con un **namespace** (una tupla de cadenas) más una **clave** (una cadena). El namespace acota los datos a una entidad lógica — por ejemplo, un namespace por usuario.

El SDK expone tres operaciones básicas:

* `put_item` / `putItem` — escribir o hacer upsert de un elemento
* `get_item` / `getItem` — leer un único elemento
* `search_items` / `searchItems` — listar todos los elementos bajo un prefijo de namespace

#### Escribir un perfil

En `deep_tutor`, los datos de cada estudiante se guardan bajo su propio namespace. La interfaz construye el namespace a partir del correo del estudiante sustituyendo `.` por `_` (p. ej. `jane@example.com` → `("jane@example_com",)`). El script siguiente usa un namespace fijo `("john_doe",)` como sustituto.

```python
# python/m4/l2/store.py
NAMESPACE = ("john_doe",)

await client.store.put_item(NAMESPACE, key="profile", value={
    "first_name": "John",
    "last_name": "Doe",
    "email": "john@example.com",
    "goals": "Understand how LangGraph deployments work end to end.",
})
print(f"Wrote profile to Store under namespace {NAMESPACE!r}")
```

```text
Wrote profile to Store under namespace ('john_doe',)
```

`put_item` / `putItem` es un upsert — escribir de nuevo el mismo namespace + clave sobrescribe el valor anterior.

#### Volver a leerlo

```python
# python/m4/l2/store.py
item = await client.store.get_item(NAMESPACE, key="profile")
for k, v in item["value"].items():
    print(f"  {k}: {v}")
```

```text
email: john@example.com
goals: Understand how LangGraph deployments work end to end.
last_name: Doe
first_name: John
```

#### Listar todos los elementos de un namespace

```python
# python/m4/l2/store.py
result = await client.store.search_items(NAMESPACE)
for entry in result["items"]:
    print(f"  key={entry['key']}  value={entry['value']}")
```

```text
key=profile  value={'email': 'john@example.com', 'goals': 'Understand how LangGraph deployments work end to end.', 'last_name': 'Doe', 'first_name': 'John'}
```

`search_items` / `searchItems` devuelve todos los elementos guardados bajo el prefijo del namespace — útil para listar todos los datos de un estudiante.

---

### Parte 2: El Checkpointer

El checkpointer registra el estado al final de cada superpaso. El código siguiente muestra cómo acceder al checkpointer.

**Python — deployed**

```bash
cd lca-deployment/python
uv run m4/l2/checkpointer.py https://tutor-xyz.us.langgraph.app
```
**Python — local**

```bash
cd lca-deployment/python
uv run m4/l2/checkpointer.py
```

#### Leer el estado del hilo

Cuando termina la ejecución, `get_state` / `getState` devuelve el último checkpoint — el estado completo tal como quedó tras el último nodo, incluido el historial completo de mensajes.

```python
# python/m4/l2/checkpointer.py
state = await client.threads.get_state(thread["thread_id"])
messages = state["values"].get("messages", [])
print(f"Checkpointer — thread has {len(messages)} messages:")
for msg in messages:
    role = msg.get("type", msg.get("role", "?"))
    content = msg.get("content", "")
    print(f"  [{role}]: {str(content)[:80]}")
```

```text
Checkpointer — thread has 6 messages:
  [human]: What is the checkpointer in LangGraph?
  [ai]: 
  [tool]:      1  ---
               2  name: module-1
               3  description: Teaching instructions for M
  [ai]: 
  [tool]:      1  # Module 1 — Reference Material
               2
               3  ## The Three Layers
  [ai]: A checkpointer in LangGraph is a persistence layer that saves graph state
```

#### Leer el historial del hilo

`get_history` / `getHistory` devuelve todos los checkpoints guardados durante la ejecución — uno por superpaso. Así se ve cómo evolucionó el estado paso a paso a través del grafo.

```python
# python/m4/l2/checkpointer.py
history = await client.threads.get_history(thread["thread_id"])
print(f"Checkpointer history — {len(history)} checkpoints saved for this thread")
```

```text
Checkpointer history — 10 checkpoints saved for this thread
```

Un único intercambio de mensajes con `deep_tutor` guarda alrededor de 10 checkpoints — uno por superpaso, que cubren el paso del LLM del agente, cada ejecución de herramienta y la respuesta final.

---

### Resumen

* El Store es un almacén indexado por namespace + clave. `put_item` / `get_item` / `search_items` cubren las operaciones básicas de lectura/escritura/listado desde fuera del despliegue.
* El Checkpointer se puede leer y escribir desde el SDK. `threads.get_state` devuelve el último checkpoint; `threads.get_history` devuelve todos los checkpoints guardados del hilo; `threads.update_state` escribe un checkpoint nuevo directamente — el mecanismo detrás de las ediciones de estado con humano en el bucle. LangGraph también lo escribe automáticamente durante las ejecuciones.
* Ambos son accesibles desde fuera del despliegue mediante el SDK, sujetos a las reglas de autenticación del despliegue.

---

## Memoria en Deep Agents

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/tOP7xraN7LG

Ahora que has usado el SDK para acceder a la memoria, veamos cómo usan la memoria el tutor y la librería deepagents.

El tutor usa los tres tipos de memoria que se han tratado:

| Almacenamiento | Qué contiene | Quién lo escribe | Quién lo lee |
| --- | --- | --- | --- |
| **Checkpointer** | Estado de la conversación por hilo | LangGraph automáticamente | LangGraph automáticamente |
| **Store** | Perfil del estudiante (nombre, correo, objetivos) | La interfaz al registrarse/iniciar sesión | El agente en cada llamada al modelo |
| **Sistema de archivos local** | Contenido de las lecciones (skills) | La construcción de la imagen | El agente, mediante el backend de deepagents |

Esta lección cubre con más detalle el Store y el sistema de archivos. El checkpointer funciona automáticamente — no hay nada que configurar.

---

### El Store: perfil del estudiante

El store ofrece acceso de lectura/escritura a una base de datos que persiste en el tiempo y entre contenedores distintos. Esto permite a los usuarios cerrar e iniciar sesión y conservar la información del estado de su cuenta.

#### Escribir el perfil

Cuando un estudiante se registra, la interfaz llama a `POST /register`. El servidor escribe el perfil en el Store antes de crear ninguna sesión.

```python
# python/deep_tutor/ui/app.py
@app.post("/register")
async def register(request: Request, req: RegisterRequest):
    namespace = email_to_namespace(req.email)

    await client.store.put_item(
        (namespace,),
        key="profile",
        value={
            "first_name": req.first_name,
            "last_name": req.last_name,
            "email": req.email,
            "goals": req.goals,
        },
    )
    sessions = await create_student_sessions(client, ..., namespace=namespace)
    await client.store.put_item(
        (namespace,),
        key="sessions",
        value={"sessions": sessions},
    )
    return {"sessions": sessions, "profile": ...}
```

Una **sesión** en `deep_tutor` es un registro `{module_id, assistant_id, thread_id}`. `create_student_sessions` construye una sesión por módulo — seis módulos significan seis sesiones por estudiante. Cada sesión empareja al estudiante con un asistente dedicado (uno asociado al contexto de ese módulo) y un hilo (el historial de conversación de ese módulo).

El namespace es el correo del estudiante con `.` sustituido por `_` — por ejemplo, `jane@example.com` pasa a ser `("jane@example_com",)`. El SDK de LangGraph usa `.` internamente como separador de namespace, así que no se permiten puntos en las etiquetas.

Persistir las sesiones en el Store bajo el namespace del estudiante permite a la interfaz restaurarlas al iniciar sesión — el servidor vuelve a leer `profile` y `sessions` y los devuelve a la interfaz, de modo que cada módulo retoma el mismo hilo donde el estudiante lo dejó. Sin esto, cada inicio de sesión crearía asistentes e hilos nuevos y se perdería el progreso del estudiante.

#### Leer el perfil en el agente

El agente lee el perfil del Store al comienzo de cada llamada al modelo, dentro del prompt dinámico. Así se garantiza que el agente siempre tiene los datos más recientes — incluso si el estudiante actualizó sus objetivos desde su última sesión.

```python
# python/deep_tutor/agent/agent.py
@dynamic_prompt
def tutor_prompt(request: ModelRequest) -> str:
    module_id = request.runtime.context.module_id
    store_namespace = request.runtime.context.store_namespace
    student_name = "Student"
    goals = ""

    if store_namespace and request.runtime.store:
        item = request.runtime.store.get((store_namespace,), key="profile")
        if item is not None:
            profile = item.value
            student_name = f"{profile.get('first_name', '')} {profile.get('last_name', '')}".strip() or "Student"
            goals = profile.get("goals", "")

    goals_line = f"\n\nThe student's goals: {goals}" if goals else ""
    return (
        f"Your student's name is {student_name}. "
        f"They are working on {module_id}.{goals_line}\n\n"
        f"On your first response, read /skills/{module_id}/SKILL.md. "
        f"That file contains your teaching instructions — follow them. "
        f"When you need to answer a factual question, read /skills/{module_id}/information.md."
    )
```

`store_namespace` es el único campo que debe venir del contexto — es la clave necesaria para encontrar los datos del estudiante. Todo lo demás (nombre, objetivos) viene del Store.

El Store se inyecta directamente en el grafo en tiempo de ejecución — mediante `request.runtime.store` en Python y `getStore()` en TypeScript. Sin HTTP ni autenticación. El agente ya está dentro del límite de confianza del despliegue.

Observa cómo se usan las skills para reunir información sobre un módulo concreto. Las skills son una función integrada en la librería deepagents. Se basan en archivos.

---

### El sistema de archivos: contenido de las lecciones

El contenido de las lecciones se guarda como skills — directorios de archivos markdown incluidos en la imagen Docker en `deep_tutor/skills/`. El agente los lee mediante la abstracción de backend de deepagents.

#### La abstracción de backend

deepagents define un `BackendProtocol` — una interfaz tipo sistema de archivos (`ls`, `read`, `write`, `download_files`, etc.) que implementa cada backend. Estos son tres backends que vienen con deepagents:

| Backend | Primitiva de LangGraph | Alcance | Sobrevive al redespliegue |
| --- | --- | --- | --- |
| `FilesystemBackend` | Sistema de archivos local | Contenedor | No — incluido en la imagen |
| `StoreBackend` | Store de LangGraph | Todo el despliegue | Sí |
| `StateBackend` | Checkpointer / estado del agente | Hilo | Sí (dentro del hilo) |

El resto del framework llama a los métodos del backend sin saber cuál se está usando. Cambiar de backend cambia dónde se guardan los datos — no cómo accede a ellos el framework.

Es importante fijarse en el alcance y en el comportamiento ante el redespliegue. El sistema de archivos es un lugar cómodo para guardar datos, pero un hilo puede existir en varios contenedores durante su vida, así que usar el sistema de archivos local para escribir es problemático. Los datos de solo lectura disponibles cuando se crea la imagen funcionan bien. Ten en cuenta que pueden cambiar durante un redespliegue cuando se suben imágenes nuevas, si el redespliegue actualiza archivos.

#### Cómo carga deep\_tutor AGENTS.md y las skills

`create_deep_agent` (Python) / `createDeepAgent` (TypeScript) configura internamente dos componentes de middleware de carga de archivos.

**AGENTS.md (`memory=`):** `MemoryMiddleware` lee el contenido del archivo y lo incluye en cada prompt del sistema enviado al modelo. Así llegan a cada llamada al modelo la personalidad del tutor y sus pautas de enseñanza (definidas una sola vez en `AGENTS.md`). El contenido se carga una vez por hilo y se reutiliza en cada turno posterior.

**Skills (`skills=`):** `SkillsMiddleware` llama a `backend.ls()` para listar los directorios de skills y luego a `backend.download_files()` para obtener cada `SKILL.md`. En el prompt del sistema solo se inyectan los nombres y descripciones de las skills — el contenido completo de la skill lo lee el agente bajo demanda mediante la herramienta `read_file`. Esta «divulgación progresiva» permite al modelo saber que existen skills sin pagar por adelantado el coste en tokens.

**Dirigir al agente a un módulo concreto:** `tutor_prompt` / `tutorPrompt` indica al agente que lea `/skills/{module_id}/SKILL.md` en su primer turno. El agente llama a `read_file`, el contenido de SKILL.md pasa al contexto de la conversación y el agente sigue las instrucciones de enseñanza que contiene. `information.md` funciona igual — se lee bajo demanda cuando el agente necesita contenido factual.

`deep_tutor` usa `FilesystemBackend` apuntando a la raíz del proyecto, con `/AGENTS.md` y `/skills/` configurados:

```python
# python/deep_tutor/agent/agent.py
backend = FilesystemBackend(
    root_dir=Path(__file__).parent.parent,
    virtual_mode=True,
)

graph = create_deep_agent(
    model=model,
    tools=[*mcp_tools],
    middleware=[tutor_prompt],
    backend=backend,
    memory=["/AGENTS.md"],
    skills=["/skills/"],
    permissions=[
        FilesystemPermission(operations=["write"], paths=["/skills/**"], mode="deny"),
    ],
    context_schema=ContextSchema,
)
```

`virtual_mode=True` / `virtualMode: true` ancla todas las rutas a `root_dir` / `rootDir`, de modo que `/skills/` se corresponde con `deep_tutor/skills/` en disco. La entrada de permisos deniega las escrituras — el agente puede leer las skills pero no puede modificarlas en tiempo de ejecución.

Encontrarás más detalles sobre el sistema de archivos de deepagents en la documentación de [Python](https://docs.langchain.com/oss/python/deepagents/backends) o [TypeScript](https://docs.langchain.com/oss/javascript/deepagents/backends).

---

### Resumen

* `deep_tutor` usa los tres tipos de almacenamiento de LangGraph: el checkpointer para el estado de la conversación, el Store para el perfil del estudiante y el sistema de archivos local para las skills de las lecciones.
* El agente lee el perfil del Store dentro de `tutor_prompt` en **cada llamada al modelo**, así que las actualizaciones aparecen sin reiniciar. `store_namespace` es el único campo que debe venir del contexto — el nombre y los objetivos vienen del Store una vez conocido el namespace.
* El `BackendProtocol` de deepagents abstrae el almacenamiento tras operaciones tipo sistema de archivos (`ls`, `read`, `write`, `download_files`). Cambiar entre `FilesystemBackend`, `StoreBackend` y `StateBackend` cambia dónde viven los datos — no cómo accede a ellos el middleware.

---

### Comprueba lo aprendido

**Pregunta:** El agente lee los objetivos del estudiante del Store en cada llamada al modelo. ¿Cuál es la información mínima que debe venir del contexto?

**A)** El store\_namespace — necesario para saber qué entrada del Store pertenece a este estudiante

**B)** Nada — el agente podría encontrar a cualquier estudiante buscando en el Store

**C)** El student\_name — se usa como respaldo si falla la lectura del Store

**D)** El module\_id — determina qué skills cargar

**Respuesta: A** ✅

store\_namespace es la clave de los datos del estudiante. Sin él, el agente no tiene forma de buscar el perfil correcto. Todo lo demás — nombre, objetivos — puede venir del Store una vez conocido el namespace.

**Pregunta:** Un estudiante actualiza sus objetivos y vuelve a iniciar sesión. El agente lee el perfil del Store. ¿Ve los objetivos actualizados?

**A)** No — el contexto del asistente se fijó en el registro y no se actualiza

**B)** Solo si el estudiante inicia un hilo nuevo

**C)** Sí — la lectura del Store ocurre al construir el prompt y siempre devuelve el último valor

**D)** Depende de si el Store se escribió antes o después de crear la sesión

**Respuesta: C** ✅

El prompt dinámico lee del Store en cada llamada al modelo. El Store siempre devuelve el valor actual — no cachea el valor de cuando se creó la sesión.

**Pregunta:** Se reconfigura SkillsMiddleware para usar StoreBackend en lugar de FilesystemBackend. ¿Qué llamadas a métodos cambian?

**A)** ls() y download\_files() se sustituyen por llamadas específicas del store

**B)** El middleware se salta el backend y lee del Store directamente

**C)** Hay que actualizar las rutas de sources= para usar namespaces del store

**D)** Ninguna — SkillsMiddleware llama a los mismos métodos de BackendProtocol sea cual sea el backend

**Respuesta: D** ✅

SkillsMiddleware solo llama a ls() y download\_files() de BackendProtocol. Cambiar el backend modifica adónde van esas llamadas — no cómo funciona el middleware.

---

## Código fuente del repositorio

<details>
<summary><code>m4/l2/store.py</code></summary>

**`m4/l2/store.py`**

```python
"""
m4 L2 — Part 1: The Store

Writes a student profile to the LangGraph Store and reads it back.

The Store is cross-thread, deployment-wide persistent storage. Anything written
here is immediately visible to all threads and survives redeployment.

Steps:
  1. Connect to your deployment
  2. Write a profile to the Store
  3. Read it back
  4. List all items in the namespace

Run against a local deployment (default) or pass a cloud URL:
  uv run python store.py
  uv run python store.py https://tutor-xyz.us.langgraph.app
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

# Each student's data is stored under their own namespace.
# The deep_tutor UI builds the namespace from the student's email by replacing
# `.` with `_` (e.g. jane@example.com -> "jane@example_com"). Here we use a
# hardcoded "john_doe" namespace as a stand-in.
NAMESPACE = ("john_doe",)

PROFILE = {
    "first_name": "John",
    "last_name": "Doe",
    "email": "john@example.com",
    "goals": "Understand how LangGraph deployments work end to end.",
}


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


async def main() -> None:
    await check_connection()

    # ---------------------------------------------------------------------------
    # Step 1: Connect to your deployment
    # ---------------------------------------------------------------------------

    client = get_client(url=DEPLOYMENT_URL, api_key=API_KEY)
    print(f"{CHECK} Connected: {DEPLOYMENT_URL}")

    # ---------------------------------------------------------------------------
    # Step 2: Write the profile to the Store
    #
    # put_item is an upsert — writing the same namespace + key again overwrites.
    # The write is immediately visible to all threads in the deployment.
    # ---------------------------------------------------------------------------

    await client.store.put_item(NAMESPACE, key="profile", value=PROFILE)
    print(f"{CHECK} Wrote profile to Store under namespace {NAMESPACE!r}")

    # ---------------------------------------------------------------------------
    # Step 3: Read it back
    #
    # get_item fetches a single item by namespace + key.
    # ---------------------------------------------------------------------------

    item = await client.store.get_item(NAMESPACE, key="profile")
    print(f"\n{ARROW} Read back:")
    for k, v in item["value"].items():
        print(f"  {k}: {v}")

    # ---------------------------------------------------------------------------
    # Step 4: Search all items in the namespace
    #
    # search_items returns everything stored under a namespace prefix.
    # Useful for listing all data for a student.
    # ---------------------------------------------------------------------------

    print(f"\n{ARROW} All items in namespace {NAMESPACE!r}:")
    result = await client.store.search_items(NAMESPACE)
    for entry in result["items"]:
        print(f"  key={entry['key']}  value={entry['value']}")


if __name__ == "__main__":
    asyncio.run(main())
```

</details>

<details>
<summary><code>m4/l2/checkpointer.py</code></summary>

**`m4/l2/checkpointer.py`**

```python
"""
m4 L2 — Part 2: The Checkpointer

Sends a message to the deep_tutor agent and reads the thread state from
the checkpointer after the run completes.

The checkpointer is LangGraph's execution log. After every superstep, LangGraph
writes the current state (including all messages) to Postgres. From the SDK
client, the checkpointer is read-only — LangGraph manages all writes.

Steps:
  1. Connect to your deployment
  2. Create an assistant and thread
  3. Send a message and wait for the response
  4. Read thread state from the checkpointer
  5. Read thread history
  6. Clean up

Run against a local deployment (default) or pass a cloud URL:
  uv run python checkpointer.py
  uv run python checkpointer.py https://tutor-xyz.us.langgraph.app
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


async def main() -> None:
    await check_connection()

    # ---------------------------------------------------------------------------
    # Step 1: Connect to your deployment
    # ---------------------------------------------------------------------------

    client = get_client(url=DEPLOYMENT_URL, api_key=API_KEY)
    print(f"{CHECK} Connected: {DEPLOYMENT_URL}")

    # ---------------------------------------------------------------------------
    # Step 2: Create an assistant and thread
    #
    # An assistant is a named configuration on top of a graph.
    # A thread is a conversation — the checkpointer saves state per thread.
    # ---------------------------------------------------------------------------

    assistant = await client.assistants.create(
        graph_id="tutor",
        name="checkpointer-exercise",
        context={
            "module_id": "module-1",
            "student_name": "Jane Doe",
            "store_namespace": "jane_doe",
        },
    )
    thread = await client.threads.create()
    print(f"{CHECK} Assistant: {assistant['assistant_id']}")
    print(f"{CHECK} Thread:    {thread['thread_id']}")

    # ---------------------------------------------------------------------------
    # Step 3: Send a message and wait for the response
    # ---------------------------------------------------------------------------

    query = "What is the checkpointer in LangGraph?"
    print(f"\n{ARROW} Running (wait): {query}")
    result = await client.runs.wait(
        thread["thread_id"],
        assistant["assistant_id"],
        input={"messages": [{"role": "user", "content": query}]},
    )

    messages = result.get("messages", [])
    if messages:
        last = messages[-1]
        content = last.get("content", "")
        if isinstance(content, list):
            content = "".join(
                b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"
            )
        print(f"{CHECK} Response (truncated): {str(content)[:300]}...")

    # ---------------------------------------------------------------------------
    # Step 4: Read thread state from the checkpointer
    #
    # get_state returns the last checkpoint — the full state after the final node.
    # values["messages"] contains the complete message history for this thread.
    # ---------------------------------------------------------------------------

    state = await client.threads.get_state(thread["thread_id"])
    messages = state["values"].get("messages", [])
    print(f"\n{CHECK} Checkpointer — thread has {len(messages)} messages:")
    for msg in messages:
        role = msg.get("type", msg.get("role", "?"))
        content = msg.get("content", "")
        if isinstance(content, list):
            content = content[0].get("text", "") if content else ""
        print(f"  [{role}]: {str(content)[:80]}")

    # ---------------------------------------------------------------------------
    # Step 5: Read thread history
    #
    # get_history returns all checkpoints ever saved for this thread —
    # one per node execution. Shows how state evolved step by step.
    # ---------------------------------------------------------------------------

    history = await client.threads.get_history(thread["thread_id"])
    print(f"\n{CHECK} Checkpointer history — {len(history)} checkpoints saved for this thread")

    # ---------------------------------------------------------------------------
    # Step 6: Clean up
    # ---------------------------------------------------------------------------

    await client.assistants.delete(assistant["assistant_id"])
    print(f"\n{CHECK} Deleted assistant {assistant['assistant_id']}")


if __name__ == "__main__":
    asyncio.run(main())
```

</details>

---

## Checklist

- [ ] Checkpointer: estado por hilo, de todo el despliegue, sobrevive a redespliegues; permite reanudar en otro contenedor.
- [ ] Store: memoria clave-valor a largo plazo (namespace + clave), sobrevive a redespliegues; las escrituras sobreviven a fallos → diseño idempotente.
- [ ] Sistema de archivos local: local al contenedor y atado a la imagen; las escrituras en ejecución se pierden.
- [ ] El SDK accede a Store y checkpointer por HTTP (con autenticación); desde un nodo se inyectan directamente.
- [ ] deepagents abstrae el almacenamiento con `BackendProtocol` (`FilesystemBackend`, `StoreBackend`, `StateBackend`).
- [ ] El Tutor lee el perfil del Store en cada llamada al modelo (prompt dinámico); el namespace es el correo con `.` → `_`.


## Siguiente

Módulo 5 · Autenticación y autorización.

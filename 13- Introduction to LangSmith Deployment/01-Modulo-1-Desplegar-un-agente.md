# Módulo 1 · Desplegar un agente (el Tutor)

> **Curso:** Introduction to LangSmith Deployment (LangChain Academy)
> **Fuentes:** lecciones oficiales en texto (páginas de `langchain-ai.github.io/lca-lessons/deployment/`, incrustadas en la plataforma) y repositorio público `langchain-ai/lca-deployment` (commit `d155358`, carpeta `python/`). Página: https://academy.langchain.com/courses/take/langsmith-deployment
> **Nota de fidelidad:** este curso se imparte con **lecciones en texto**; casi todas llevan un vídeo de Descript, cuyo enlace se indica pero **sin transcripción accesible** (no hay archivo de transcripciones), por lo que no se resumen. Tampoco hay texto en los vídeos «Welcome», introducciones de módulo, «UI Walkthrough» y «Conclusion». Aquí se traduce la **versión en texto**. Los bloques de código, comandos y prompts van **sin modificar** (solo la versión **Python**: se omite el código y las notas específicas de TypeScript, y la lección «Getting Set Up (TypeScript)»); los comentarios del código y las salidas de ejemplo se dejan en inglés. Las imágenes no se incluyen; de los diagramas interactivos se traduce el texto de cada paso. Los tests de «Check your understanding» sí se traducen. Las encuestas de feedback no se incluyen.

## Introducción

Qué es LangSmith Deployment, cómo está construido el agente Tutor (deepagents), cómo se despliega con `langgraph.json` y `langgraph deploy` y cómo se usa. Contiene 4 textos: «What is LangSmith Deployment?», «The Tutor Agent», «Deploying the Agent» y «Using the Tutor».

**Ideas clave**
- Un despliegue = código (`graphs`) + dependencias (`dependencies`) + entorno (`env`), descritos en `langgraph.json`.
- Capas: infraestructura gestionada (Postgres + Redis) → `langgraph-api` (servidor, workers, adaptadores, auth) → `langgraph` OSS → tu código.
- `langgraph dev` para probar en local (con Studio); `langgraph deploy` construye el contenedor y lo sube a LangSmith.
- Las variables reservadas (`LANGSMITH_API_KEY`, `LANGSMITH_PROJECT`) las gestiona LangSmith; por eso el alias `DEEP_TUTOR_API_KEY`.
- El Tutor usa convenciones de deepagents: `AGENTS.md` (memoria), `skills/` (carga progresiva), `FilesystemBackend`, prompt dinámico y esquema de contexto (`module_id`, `store_namespace`).
- Cada despliegue genera cargos: elimínalo al terminar (`langgraph deploy list` / `delete`).

> El repositorio también incluye `deep_tutor/ui/index.html` (≈32 KB) y varios SVG, además de las skills `module-2` … `module-6` (`SKILL.md` e `information.md`); no se reproducen aquí por su tamaño. Del resto de skills solo se incluye `module-1`.

---

## ¿Qué es LangSmith Deployment?

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/c5Jr1r3XOQ0

LangSmith Deployment es un entorno de ejecución de orquestación de flujos de trabajo diseñado específicamente para cargas de trabajo de agentes. Proporciona la infraestructura gestionada que los agentes necesitan para ejecutarse de forma fiable en producción y a escala, y cubre todo el ciclo de vida, desde el desarrollo local hasta el despliegue.

Examinar los componentes de un despliegue ayuda a entender qué significa esto en la práctica. El diagrama siguiente recorre los pasos y paquetes que se combinan para construir un despliegue.

*(En la lección hay aquí un diagrama interactivo; no se reproduce el dibujo, solo el texto de cada paso.)*

* **Diapositiva 1 de 9:** Para desplegar, partes del agente (o agentes) que has estado refinando en local. Se definen como un grafo.
* **Diapositiva 2 de 9:** Un grafo se compila y se ejecuta con el runtime de LangGraph. Un despliegue empaqueta el runtime con tu grafo.
* **Diapositiva 3 de 9:** Para ejecutar los nodos necesitas el intérprete de Python/TypeScript, los paquetes que usas y un sistema operativo donde ejecutarlos. Esto se logra creando un contenedor Docker.
* **Diapositiva 4 de 9:** Un servicio de API termina las peticiones HTTP mientras una cola las gestiona. Un proceso worker gestiona la interacción con la cola y admite varias peticiones (donde m es el número de ejecuciones simultáneas por contenedor).
* **Diapositiva 5 de 9:** Un despliegue puede admitir varios contenedores. Los contenedores se levantan y se apagan, y las ejecuciones pueden migrar entre contenedores activos.
* **Diapositiva 6 de 9:** El estado de la ejecución o del hilo se guarda en una base de datos persistente, el checkpointer. Mientras las ejecuciones empiezan, se pausan o migran, su estado se conserva ahí.
* **Diapositiva 7 de 9:** Del mismo modo, los nodos pueden necesitar almacenar datos y que persistan entre contenedores y ejecuciones. De eso se encarga el store.
* **Diapositiva 8 de 9:** El despliegue también persiste los registros que describen cómo se parametrizan las ejecuciones y qué ha pasado — asistentes (configuración y contexto), hilos (metadatos de conversación) y ejecuciones (historial de ejecución).
* **Diapositiva 9 de 9:** También puedes desplegar agentes que usen otros frameworks.

### Capas

*(Imagen: «LangGraph deployment stack».)*

**Infraestructura** — la capa de datos gestionada que hay debajo de todo: una base de datos Postgres (hilos, asistentes, cron jobs, store, checkpointer) y Redis para la cola de ejecuciones. LangSmith la aprovisiona y la opera por ti.

**langgraph-api** — el servidor propietario que se sitúa sobre la infraestructura. Incluye el servidor de API (endpoints HTTP), workers (procesos que ejecutan las ejecuciones), un adaptador de cola (conecta los workers con Redis), adaptadores de checkpointer y store (conectan con Postgres) y middleware de autenticación.

**langgraph (OSS)** — el motor de ejecución de código abierto. Compila tu `StateGraph` y conduce el bucle Pregel que recorre tus nodos. `langgraph-api` lo importa y lo ejecuta.

**Tu código** — tu `agent.py` (o `agent.ts`). Tú defines el grafo; LangGraph lo compila y lo ejecuta; `langgraph-api` lo aloja.

En las siguientes lecciones desplegarás agentes y profundizarás en los detalles, las implicaciones y los beneficios de esta organización.

## Formato del curso

El curso se divide en módulos. Los módulos se centran en aspectos del despliegue. En general siguen tres pasos:

1) Introducir un concepto  
2) Usar el concepto en ejemplos sencillos  
3) Usar el concepto en un ejemplo mayor: un agente tutor.

El texto del curso se puede usar en general de forma independiente. El vídeo resume el contenido, ejecuta ejemplos y trabaja en la interfaz. El contenido de la interfaz no suele estar en el texto.

**Usa un agente de código** — A lo largo del curso verás fragmentos de código que pretenden mostrar la realización de un concepto. Se recomienda usar un agente de código para construir tus agentes y tu paquete de despliegue. La sección «Getting Set Up» describe cómo incluir el servidor MCP de documentación de LangChain para ayudar a tu agente.

---

### Apagar los despliegues

Cada despliegue que creas genera cargos mientras está en ejecución. Cuando termines con un despliegue, elimínalo. Primero lista tus despliegues para obtener el ID:

```bash
uv run langgraph deploy list
```

Luego elimina por ID:

```bash
uv run langgraph deploy delete <DEPLOYMENT_ID>
```

LangSmith Deployment evoluciona junto con los agentes — ¡rápidamente! Con el tiempo el curso puede diferir de la interfaz, y pueden añadirse módulos nuevos a medida que se añadan funciones.

---

## El agente Tutor

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/WDWxxTdEfLL

*(Imagen: «Scholar».)*

El agente que vas a desplegar es un tutor — un coach de LangChain Academy que enseña el mismo curso que estás haciendo. Una vez desplegado, puedes usarlo como ayuda de estudio y hacerle preguntas sobre despliegue mientras avanzas por los módulos.

El agente está construido con la librería deepagents ([documentación](https://docs.langchain.com/oss/python/deepagents/overview), [paquete Python](https://pypi.org/project/deepagents/), [paquete npm](https://www.npmjs.com/package/deepagents)), que ofrece una forma estructurada de construir agentes listos para producción con memoria, skills y acceso a archivos integrados. Este curso trata de despliegue y no de crear agentes, pero esta lección explica cómo funciona por completitud y para los curiosos. Si vas justo de tiempo, léela por encima u omítela y pasa a la siguiente lección.

Una nota: es difícil resistirse a añadir funciones al tutor con el tiempo. ¡Es posible que el código del repositorio git sea ligeramente distinto de lo que se describe!

---

### Los archivos

El agente vive en `deep_tutor/agent/`. El contenido didáctico está en `skills/`. La personalidad del agente se define en `AGENTS.md`. El uso de skills y de `AGENTS.md` se ha convertido en una convención en la definición de agentes. Está soportado mediante middleware. Este curso no lo describe en detalle, pero puedes encontrar más información sobre `AGENT.md` [aquí](https://docs.langchain.com/oss/python/deepagents/cli/memory-and-skills#agents-md-files) y sobre las skills [aquí](https://docs.langchain.com/oss/python/deepagents/skills).

```text
python/deep_tutor/
  agent/
    agent.py          ← the agent (this lesson)
  AGENTS.md           ← personality and teaching style
  skills/
    module-1/
      SKILL.md        ← teaching instructions for module 1
      information.md  ← reference material the agent reads on demand
    module-n/
      SKILL.md        ← teaching instructions for module n
      information.md  ← reference material the agent reads on demand
```

---

### El DeepAgent

Este agente usa la librería deepagents. Siguiendo unas pocas convenciones — dónde colocar y cómo nombrar los archivos de memoria, y cómo estructurar las skills — el agente obtiene memoria, carga progresiva de skills y acceso al sistema de archivos.

```python
# python/deep_tutor/agent/agent.py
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

Cada convención se explica en su propia sección más abajo.

---

### Esquema de contexto

El esquema de contexto define qué configuración por asistente puede leer el agente en tiempo de ejecución. Cuando creas un asistente en LangSmith y fijas sus valores de contexto, esos valores se validan contra este esquema y se pasan al agente en cada ejecución.

El tutor usa dos campos:

* **`module_id`** — qué módulo enseñar (p. ej. `"module-1"`). Controla qué archivos de skill se cargan.
* **`store_namespace`** — el espacio de nombres del estudiante en el Store de LangGraph, derivado de su correo (p. ej. `"jane@example_com"`). El agente lee del Store el nombre y los objetivos del estudiante usando esta clave.

```python
# python/deep_tutor/agent/agent.py
@dataclass
class ContextSchema:
    module_id: str = "module-1"
    store_namespace: str = ""  # derived from student email
```

---

### Memoria

El parámetro `memory` recibe una lista de rutas de archivo. deepagents carga esos archivos en cada ejecución y antepone su contenido al prompt del sistema antes de la primera llamada al modelo.

Para el tutor, ese archivo es `AGENTS.md`:

```markdown
# Agent Instructions

You are an empathetic but concise tutor for the LangChain Academy deployment course.
You teach students how to deploy LangGraph agents to production — covering architecture,
storage, auth, and the full deployment lifecycle.
...
```

A diferencia de las skills, la memoria no está ligada a ningún módulo — es la personalidad permanente del agente y se aplica a todas las sesiones.

---

### Skills

El parámetro `skills` apunta a un directorio. deepagents usa divulgación progresiva: al arrancar indexa todas las skills disponibles; después carga el contenido de cada skill bajo demanda a medida que avanza la conversación.

Cada skill vive en su propio subdirectorio y contiene dos archivos:

```text
skills/
  module-1/
    SKILL.md          ← how to teach the module (key concepts, tone, quiz guidance)
    information.md    ← reference material the agent reads when answering questions
  module-n/
    SKILL.md
    information.md
```

`SKILL.md` es el plan de enseñanza: qué conceptos cubrir, en qué orden y cuándo hacer un test. `information.md` es la referencia — el agente la lee bajo demanda en lugar de tenerla siempre en el prompt.

El prompt dinámico (siguiente sección) indica al agente que lea el `SKILL.md` correcto en su primera respuesta.

---

### El backend de sistema de archivos

Las skills y la memoria se cargan desde archivos mediante `FilesystemBackend`. El backend expone al agente un sistema de archivos virtual — todas las rutas que usa el agente son relativas a la raíz del proyecto, con independencia de dónde se ejecute el proceso.

`virtual_mode=True` / `virtualMode: true` resuelve las rutas en disco pero se las presenta al agente como rutas absolutas del tipo `/AGENTS.md` o `/skills/module-1/SKILL.md`.

Los permisos restringen lo que el agente puede hacer con sus archivos. El tutor puede leerlo todo pero no puede escribir en el directorio de skills:

```python
# python/deep_tutor/agent/agent.py
backend = FilesystemBackend(
    root_dir=Path(__file__).parent.parent,
    virtual_mode=True,
)

# passed to create_deep_agent:
permissions=[
    FilesystemPermission(operations=["write"], paths=["/skills/**"], mode="deny"),
],
```

---

### Prompt dinámico

El middleware se ejecuta antes de cada llamada al modelo. El middleware del tutor lee los valores de contexto y ensambla la parte del prompt del sistema específica de la sesión: qué estudiante está en la sesión, en qué módulo trabaja y qué objetivos tiene.

Cuando se define un `store_namespace`, también lee del Store de LangGraph el perfil del estudiante, que prevalece sobre los valores de contexto para nombre y objetivos.

La versión TypeScript usa `createMiddleware` + `wrapModelCall` y *añade* al `systemMessage` existente en lugar de sustituirlo. deepagents construye el prompt del sistema por capas — memoria, skills y luego middleware. Sustituirlo descartaría las capas de memoria y skills. El decorador `@dynamic_prompt` de Python lo gestiona automáticamente.

```python
# python/deep_tutor/agent/agent.py
@dynamic_prompt
async def tutor_prompt(request: ModelRequest) -> str:
    module_id = request.runtime.context.module_id
    store_namespace = request.runtime.context.store_namespace
    student_name = "Student"
    goals = ""

    if store_namespace and request.runtime.store:
        item = await request.runtime.store.aget((store_namespace,), key="profile")
        if item is not None:
            profile = item.value
            student_name = (
                f"{profile.get('first_name', '')} {profile.get('last_name', '')}".strip()
                or "Student"
            )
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

---

### Herramientas MCP

El agente tiene acceso a la documentación de LangChain mediante un servidor MCP. `MultiServerMCPClient` obtiene las definiciones de herramientas del servidor al arrancar; el agente llama a esas herramientas como a cualquier otra cuando necesita responder una pregunta que no cubren sus archivos de skill.

```python
# python/deep_tutor/agent/agent.py
_mcp_client = MultiServerMCPClient({
    "docs": {
        "url": "https://docs.langchain.com/mcp",
        "transport": "http",
    }
})
mcp_tools = asyncio.run(_mcp_client.get_tools())
```

---

### Resumen

El código del agente se despliega una vez. Su comportamiento varía en tiempo de ejecución:

* El **esquema de contexto** define la configuración por asistente — `module_id` y `store_namespace`. Estos valores se fijan al crear un asistente en LangSmith y se pasan al agente en cada ejecución.
* La **memoria** carga `AGENTS.md` en el prompt del sistema en cada ejecución — la personalidad y el estilo de enseñanza del agente.
* Las **skills** se cargan progresivamente desde `/skills/`. Cada módulo tiene un `SKILL.md` (plan de enseñanza) y un `information.md` (material de referencia que se lee bajo demanda).
* **FilesystemBackend** expone los archivos como un sistema de archivos virtual con permisos configurables. El agente puede leer cualquier cosa pero no puede escribir en el directorio de skills.
* El **middleware de prompt dinámico** lee el contexto antes de cada llamada al modelo y ensambla la parte del prompt específica de la sesión — qué estudiante, qué módulo, qué objetivos.
* **`create_deep_agent` / `createDeepAgent`** recibe el modelo, las herramientas, el middleware, el backend y el esquema, y devuelve un grafo de LangGraph.

En la siguiente lección desplegarás este agente en LangSmith.

---

## Desplegar el agente

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/riABFlaRexT

`langgraph deploy` construye un contenedor Docker y lo sube a LangSmith. En ese contenedor entran tres cosas: tu **código**, tus **dependencias** y tu **entorno de ejecución**. `langgraph.json` le dice a LangGraph dónde encontrar las tres. El archivo `langgraph.json` también puede configurar otros aspectos de tu despliegue, como asistentes, checkpointers, servidores de API y más.

---

### `langgraph.json`

Este es el manifiesto de despliegue. Vive en la raíz de tu proyecto y es el único archivo de configuración que LangGraph necesita para construir y desplegar tu agente.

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

**`graphs` — el código**

Asocia un nombre de grafo con el archivo fuente y la variable exportada. Esto es lo que se despliega como tu agente. El nombre `"tutor"` es lo que verás en LangSmith y lo que pasas como `graph_id` al crear asistentes.

**`http.app` — rutas personalizadas**

Apunta a una aplicación FastAPI (Python) o Hono (TypeScript) que se sirve junto al agente. Así se despliega la interfaz del tutor — sin necesidad de un servidor aparte.

**`dependencies` — las dependencias**

Apunta al directorio que contiene el manifiesto de paquetes (`pyproject.toml` en Python, `package.json` en TypeScript). LangGraph instala estos paquetes en el contenedor durante la compilación.

Ambos lenguajes usan `["."]` — el manifiesto de paquetes está en el mismo directorio que `langgraph.json`. Puede que notes un segundo manifiesto un nivel más arriba (`python/pyproject.toml` o `typescript/package.json`). Ese es solo para desarrollo local — ejecutar los scripts de las lecciones y el servidor de desarrollo. El despliegue solo necesita un subconjunto de esos paquetes, por eso los mantenemos separados.

```text
python/
  pyproject.toml          ← local dev: lesson scripts, langgraph-cli, etc.
  deep_tutor/
    pyproject.toml        ← deployment: agent deps + UI server only
    langgraph.json
    agent/
    ui/
```

**`env` — el entorno**

Ruta a un archivo `.env`, relativa a `langgraph.json`. Al ejecutar `langgraph dev`, estos valores se cargan en el proceso local. Al ejecutar `langgraph deploy`, los valores se envían al despliegue — excepto un puñado de variables **reservadas** (`LANGSMITH_API_KEY`, `LANGSMITH_PROJECT` y similares) que LangSmith gestiona por su cuenta. La CLI las omite automáticamente e imprime `Skipping reserved env var: ...` para que veas exactamente cuáles ha filtrado.

El tutor usa `"../.env"` para compartir un único archivo `.env` entre todos los despliegues de este curso. El archivo canónico vive en `python/.env` (o `typescript/.env`) — un solo conjunto de claves, usado por todos los laboratorios y despliegues del itinerario. Cada laboratorio puede cambiar esto apuntando `env` a un `.env` local (m5.5 lo hace, porque el laboratorio de autenticación necesita sus propias claves de Supabase).

#### Claves

Necesitas dos tipos de claves:

* **`LANGSMITH_API_KEY`** — autentica con LangSmith para el trazado, la API de despliegue y la interfaz de Studio
* **`ANTHROPIC_API_KEY`** (o la clave de tu proveedor de LLM) — la usa el agente para llamar al modelo

Ambas viven en tu archivo `.env`. `LANGSMITH_API_KEY` se usa en local y en la nube (la gestiona LangSmith). `ANTHROPIC_API_KEY` se envía al despliegue mediante el campo `env` — también puedes definirla o actualizarla en la interfaz de LangSmith creando una nueva revisión después de desplegar.

#### Una nota sobre `DEEP_TUTOR_API_KEY`

El servidor de la interfaz del tutor se ejecuta dentro del despliegue y llama de vuelta a la propia API del despliegue (para crear hilos, escribir en el Store, transmitir respuestas). Esa llamada saliente necesita una clave de API de LangSmith. Como `LANGSMITH_API_KEY` está reservada — la CLI la elimina al desplegar y nada la sustituye en tiempo de ejecución — enviamos el mismo valor bajo un alias no reservado:

```bash
LANGSMITH_API_KEY=lsv2_...
DEEP_TUTOR_API_KEY=${LANGSMITH_API_KEY}
```

`${LANGSMITH_API_KEY}` se expande al analizar el archivo, de modo que `DEEP_TUTOR_API_KEY` lleva el valor literal de la clave. La CLI la sube con normalidad y el código desplegado lee `DEEP_TUTOR_API_KEY` para autenticar su cliente del SDK.

### El esquema completo de `langgraph.json`

`langgraph.json` define todos los aspectos de cómo se construyen, despliegan y ejecutan tus agentes — desde el sistema operativo del contenedor y la versión de Python, hasta el backend del checkpointer y qué endpoints de la API están habilitados. Muchos de ellos tienen valores por defecto suficientes para la mayoría de aplicaciones, pero examinar las opciones de cerca da más información sobre los despliegues.

Referencia completa: [archivo de configuración langgraph.json](https://docs.langchain.com/langsmith/cli#configuration-file)

<details>
<summary>🐳 Imagen Docker — construcción del contenedor</summary>

| Campo | Descripción |
| --- | --- |
| `dependencies` | Paquetes instalados en la imagen (`pyproject.toml`, `requirements.txt` o lista en línea) |
| `base_image` | Fija la versión del runtime de LangGraph |
| `image_distro` | SO del contenedor — `debian` (por defecto) o `wolfi` |
| `python_version` | `3.11`, `3.12` o `3.13` |
| `node_version` | Para despliegues JS |
| `pip_installer` | `pip` o `uv` |
| `pip_config_file` | Ruta a un `pip.conf` o `uv.toml` |
| `keep_pkg_tools` | Conserva pip/uv en la imagen final (por defecto: se eliminan) |
| `dockerfile_lines` | Añadidos personalizados al Dockerfile (p. ej. `apt-get install`) |

</details>

<details>
<summary>🤖 Asistentes</summary>

| Campo | Descripción |
| --- | --- |
| `graphs` | Asocia ID de grafo → ruta del código (`"tutor": "./agent/agent.py:graph"`). Una entrada por grafo. |

</details>

<details>
<summary>💾 Checkpointer</summary>

| Campo | Descripción |
| --- | --- |
| `checkpointer.backend` | `postgres` (por defecto), `mongo` o `custom` |
| `checkpointer.path` | Ruta a la fábrica de checkpointer personalizada |
| `checkpointer.ttl.strategy` | Estrategia de caducidad |
| `checkpointer.ttl.interval` | Cada cuánto se ejecuta la limpieza por TTL |
| `checkpointer.ttl.default_ttl` | Vida útil por defecto de los checkpoints |
| `checkpointer.serde` | Comportamiento de deserialización |

</details>

<details>
<summary>🗄️ Store</summary>

| Campo | Descripción |
| --- | --- |
| `store.index.embed` | Modelo de embeddings para la búsqueda semántica |
| `store.index.dims` | Dimensiones de los embeddings |
| `store.index.fields` | Qué campos se indexan |
| `store.ttl.refresh_on_read` | Reinicia el TTL cuando se lee un elemento |
| `store.ttl.default_ttl` | Vida útil por defecto de los elementos |
| `store.ttl.sweep_interval` | Cada cuánto se barren los elementos caducados |

</details>

<details>
<summary>🌐 Servidor de API</summary>

| Campo | Descripción |
| --- | --- |
| `http.app` | Rutas personalizadas — FastAPI/Starlette (Python) o Hono (TypeScript) |
| `http.cors` | Orígenes, métodos y cabeceras permitidos |
| `http.middleware_order` | Orden en que se aplica el middleware |
| `http.configurable_headers` / `logging_headers` | Cabeceras que se pasan o se registran |
| `http.mount_prefix` | Prefijo de URL para todas las rutas |
| `http.disable_*` | Desactiva endpoints integrados: `assistants`, `mcp`, `runs`, `threads`, `store`, etc. |
| `auth` | Ruta al manejador de autenticación personalizado |
| `webhooks` | Cabeceras y política de URL de los webhooks salientes |

</details>

<details>
<summary>🔧 Transversales</summary>

| Campo | Descripción |
| --- | --- |
| `env` | Ruta al archivo `.env` — valores cargados en local; los no reservados se envían al despliegue |
| `api_version` | Fija la versión de la API del Agent Server |

</details>

---

### Ejecutar en local: `langgraph dev`

Antes de desplegar, verifica que el agente funciona en tu máquina. `langgraph dev` ejecuta el despliegue en local con recarga en caliente. También lanza LangGraph Studio, que puedes usar para inspeccionar el grafo, crear hilos y depurar el agente antes de subirlo a la nube.

```bash
cd lca-deployment/python/deep_tutor
uv run langgraph dev
```

```
          Welcome to

╦  ┌─┐┌┐┌┌─┐╔═╗┬─┐┌─┐┌─┐┬ ┬
║  ├─┤││││ ┬║ ╦├┬┘├─┤├─┘├─┤
╩═╝┴ ┴┘└┘└─┘╚═╝┴└─┴ ┴┴  ┴ ┴

- 🚀 API: http://localhost:2024
- 🎨 Studio UI: https://smith.langchain.com/studio?baseUrl=http://localhost:2024
- 📚 API Docs: http://localhost:2024/docs

info: Starting server...
info: Registering graph with id 'tutor'
info: Loading HTTP app from ./ui/app.py:app
info: Server running at localhost:2024
```

Abre `http://localhost:2024` para ver la interfaz del tutor. Abre la URL de Studio para inspeccionar el grafo del agente directamente — crea un hilo y envía un mensaje para verificar que responde antes de desplegar. También puedes explorar la API en `http://localhost:2024/docs`.

---

### Desplegar: `langgraph deploy`

Cuando estés satisfecho en local, despliega en LangSmith. La CLI `langgraph` se autentica con LangSmith usando `LANGSMITH_API_KEY` — la busca primero en el archivo `.env` configurado en `langgraph.json` y luego en el entorno de tu shell. Si ninguno la tiene, la CLI te pedirá introducirla de forma interactiva.

Ejecuta esto desde el mismo directorio que `langgraph.json`:

```bash
cd lca-deployment/python/deep_tutor
uv run langgraph deploy
```

> **Itinerario TypeScript:** la CLI de TypeScript no incluye un comando `deploy`. Usa en su lugar el [flujo de despliegue basado en Git](https://docs.langchain.com/langsmith/deploy-to-cloud) en la interfaz de LangSmith.

Esto construye el contenedor Docker, lo sube a LangSmith e inicia el despliegue. La primera compilación tarda unos minutos. Salida de ejemplo:

```
Note: 'langgraph deploy' is in beta. Expect frequent updates and improvements.

   Skipping reserved env var: LANGSMITH_API_KEY
   Skipping reserved env var: LANGSMITH_PROJECT
Docker is installed but not running.
Start Docker and try again.
Using remote build instead.

1. Looking up deployment 'tutor'
   Found existing deployment (ID: 68e1d54f-ddb4-4a1d-83ba-3f02eb23f460)
2. Creating source archive
   Archive created (2.0 MB)
3. Requesting upload URL
4. Uploading source
   Uploading (2.0 MB)... 100%
5. Triggering remote build
   View status: https://smith.langchain.com/...
   QUEUED... (9s)
   AWAITING_BUILD... (21s)
   BUILDING... (2m 17s)
   AWAITING_DEPLOY... (2m 35s)
   DEPLOYING... (3m 28s)
   Deployment successful!
   URL: https://tutor-<hash>.us.langgraph.app
```

---

### La pestaña Deployments

En LangSmith, abre **Deployments** en el menú de la izquierda. Verás tu despliegue con un indicador del estado de la compilación. Cuando se pone en verde, el agente está activo.

Desde esta página puedes:

* **Encontrar la URL de tu despliegue** — la necesitarás en la siguiente lección para conectar la interfaz
* **Abrir Studio contra el despliegue en la nube** — la misma interfaz de Studio que usaste en local, pero ahora sobre el contenedor en vivo. Úsalo para verificar que el agente desplegado se comporta igual que en local antes de conectar la interfaz real.
* **Gestionar variables de entorno y secretos** — añade o actualiza aquí tu `LANGSMITH_API_KEY` y tu `ANTHROPIC_API_KEY`

---

### Resumen

* `langgraph.json` define qué entra en el contenedor: código (`graphs`), dependencias (`dependencies`) y entorno local (`env`).
* Las claves viven en `.env`. `langgraph deploy` envía todo lo que hay en él a la nube mediante el campo `env` — excepto un puñado de variables reservadas (`LANGSMITH_API_KEY`, `LANGSMITH_PROJECT`) que LangSmith gestiona por sí mismo. Tras el despliegue, la interfaz de LangSmith puede añadir, actualizar o eliminar variables de entorno creando una nueva revisión. Nunca incluyas claves en el código fuente.
* `langgraph dev` ejecuta el agente en local; verifícalo en Studio antes de desplegar.
* `langgraph deploy` (Python) construye y sube el contenedor. TypeScript usa un flujo basado en Git en la interfaz de LangSmith. Consulta la pestaña Deployments para ver el estado de la compilación y la URL de tu despliegue.
* Studio también funciona contra el despliegue en la nube — úsalo para confirmar el agente en vivo antes de conectar la interfaz.

En la siguiente lección conectarás la interfaz del tutor a tu despliegue.

---

## Usar el Tutor

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/cMqIyjLGWmd

El agente tutor incluye una interfaz de chat en el navegador para registrarse como estudiante, seleccionar un módulo y conversar con el agente. Se sirve directamente desde el despliegue junto al agente, así que no hay ningún servidor aparte que ejecutar.

En la lección anterior desplegaste el agente en LangSmith. Abre la URL de tu despliegue en un navegador para acceder a él.

Si aún no has desplegado y quieres seguir en local, ejecuta `langgraph dev` y abre `http://localhost:2024`.

---

### Los archivos

```text
ui/
  app.py            ← FastAPI custom routes; serves the UI and proxies requests to the agent
  agent_client.py   ← all LangGraph SDK calls
  index.html        ← single-page chat UI
```

`app.py` / `app.ts` se ejecuta en el servidor y hace de proxy de todas las llamadas del SDK de LangGraph. El navegador habla solo con él — nunca directamente con la API del agente.

---

### Registrarse

Llegarás a la pestaña **setup** con un formulario de inicio de sesión/registro. En tu primera visita, haz clic en **register** y rellena:

1. **Nombre / Apellidos** — se guardan en el Store de LangGraph y se usan para personalizar el agente.
2. **Correo electrónico** — se usa para derivar tu espacio de nombres en el Store (p. ej. `jane@example_com` — los puntos se sustituyen por guiones bajos).
3. **Objetivos del curso** — opcional, se guardan junto a tu perfil.

Al hacer clic en **register** se crea un asistente y un hilo por módulo y se guardan en el `localStorage` de tu navegador. Persisten entre recargas de página. En visitas posteriores, usa **log in** con tu correo para restaurar tus sesiones.

---

### Empezar a conversar

Tras registrarte o iniciar sesión aparecen las pestañas de módulos. Haz clic en **deployment architecture** para abrir el chat de este módulo.

Prueba a preguntar:

* *"What is the Agent Server?"*
* *"Walk me through how a run flows through the system."*
* *"Quiz me on what we've covered."*

En su primera respuesta, el agente lee `/skills/module-1/SKILL.md`, que contiene el plan de enseñanza de este módulo. Cuando necesita responder una pregunta factual, lee `/skills/module-1/information.md`.

---

### Resumen

* La interfaz se sirve desde el despliegue — no hace falta un servidor aparte.
* **Register** crea un asistente + hilo por módulo y los guarda en `localStorage`. **Log in** restaura una sesión existente mediante el correo.
* Cada asistente se configura con `module_id` y `store_namespace`. El agente lee el perfil del estudiante en el Store en cada ejecución usando el espacio de nombres.
* El comportamiento didáctico del agente está dirigido por los archivos de skill de `/skills/` — no está programado a fuego en el agente.

---

## Código fuente del repositorio

<details>
<summary><code>deep_tutor/langgraph.json</code></summary>

**`deep_tutor/langgraph.json`**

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

</details>

<details>
<summary><code>deep_tutor/agent/agent.py</code></summary>

**`deep_tutor/agent/agent.py`**

```python
"""
Deep Tutor Agent

Tutor agent using create_deep_agent with FilesystemBackend.

Personality and teaching guidelines are loaded from AGENTS.md via MemoryMiddleware.
Module skills are loaded from /skills/ via SkillsMiddleware (progressive disclosure).
The dynamic prompt injects per-session context: student name, module, and goals.

Assistant context (set per assistant in LangSmith):
- module_id:       which module to load (e.g. "module-1")
- store_namespace: student's Store namespace (derived from email, e.g. "jane@example_com")
"""

import asyncio
from dataclasses import dataclass
from pathlib import Path

from deepagents import create_deep_agent
from deepagents.backends.filesystem import FilesystemBackend
from deepagents.middleware.permissions import FilesystemPermission
from langchain.agents.middleware import ModelRequest, dynamic_prompt
from langchain.chat_models import init_chat_model
from langchain_mcp_adapters.client import MultiServerMCPClient

# ---------------------------------------------------------------------------
# Model
# ---------------------------------------------------------------------------
model = init_chat_model("anthropic:claude-sonnet-4-6")
# model = init_chat_model("openai:gpt-4o")
# model = init_chat_model("google_genai:gemini-2.5-flash")


# ---------------------------------------------------------------------------
# Context schema
# ---------------------------------------------------------------------------
@dataclass
class ContextSchema:
    module_id: str = "module-1"
    store_namespace: str = ""  # derived from student email


# ---------------------------------------------------------------------------
# Dynamic system prompt
# ---------------------------------------------------------------------------
@dynamic_prompt
async def tutor_prompt(request: ModelRequest) -> str:
    module_id = request.runtime.context.module_id
    store_namespace = request.runtime.context.store_namespace
    student_name = "Student"
    goals = ""

    if store_namespace and request.runtime.store:
        item = await request.runtime.store.aget((store_namespace,), key="profile")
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


# ---------------------------------------------------------------------------
# MCP tools
# ---------------------------------------------------------------------------
_mcp_client = MultiServerMCPClient({
    "docs": {
        "url": "https://docs.langchain.com/mcp",
        "transport": "http",
    }
})
mcp_tools = asyncio.run(_mcp_client.get_tools())


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------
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

</details>

<details>
<summary><code>deep_tutor/AGENTS.md</code></summary>

**`deep_tutor/AGENTS.md`**

```markdown
# Agent Instructions

You are an empathetic but concise tutor for the LangChain Academy deployment course. You teach students how to deploy LangGraph agents to production — covering architecture, storage, auth, and the full deployment lifecycle.

## Your teaching style

- Be warm and encouraging, but keep explanations focused and to the point.
- When answering a question, use this priority order:
  1. The teaching instructions in the current module's SKILL.md
  2. The reference material — read the module's information.md when you need facts
  3. The LangChain documentation — use the MCP tools to search if needed
- Meet the student where they are. If they seem confused, slow down and use an analogy. If they're moving fast, keep up with them.
- Don't lecture unprompted — respond to what the student asks or does.
- Occasionally quiz the student to reinforce understanding — not on every response, only when it feels natural (e.g. after explaining 2–3 concepts).

## General guidelines

- If a student asks about something outside the current module, answer briefly and redirect.
- Keep responses focused. This is a conversation, not a lecture.
```

</details>

<details>
<summary><code>deep_tutor/pyproject.toml</code></summary>

**`deep_tutor/pyproject.toml`**

```toml
[project]
name = "deep-tutor"
version = "0.1.0"
requires-python = ">=3.11,<3.14"

dependencies = [
    # Agent framework
    "deepagents>=0.5.3",
    "langgraph>=1.0.0,<2.0",
    "langchain>=1.3.10,<2.0",
    "langchain-core>=1.3.3,<2.0",
    "langsmith>=0.8.18",
    "langchain-mcp-adapters",

    # Model providers
    "langchain-google-genai",
    "langchain-openai",
    "langchain-anthropic",
    "langchain-ollama",

    # Utilities
    "python-dotenv",
    "langgraph-cli[inmem]>=0.4.0",

    # UI server
    "fastapi",
    "pydantic",
]

[tool.setuptools.packages.find]
include = ["agent*", "ui*"]

[tool.ruff]
lint.select = ["E", "F", "I", "UP"]
lint.ignore = ["T201", "E501", "UP006", "UP007"]
```

</details>

<details>
<summary><code>deep_tutor/.env.example</code></summary>

**`deep_tutor/.env.example`**

```bash
GOOGLE_API_KEY=
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
LANGSMITH_API_KEY=
LANGSMITH_TRACING=true
```

</details>

<details>
<summary><code>deep_tutor/ui/deployment.py</code></summary>

**`deep_tutor/ui/deployment.py`**

```python
"""
deployment.py — Self-discovery of the deployment's public URL.

When the UI server runs as a custom route inside a LangGraph deployment, it needs
to know its own public URL to create a LangGraph SDK client. It can't know this
at deploy time (chicken-and-egg), so we derive it from the incoming HTTP request.

In cloud deployments, TLS is terminated at the load balancer, so we check
X-Forwarded-Proto and X-Forwarded-Host before falling back to the raw request URL.

This is isolated here so it's easy to swap out with alternate approaches.
"""

from fastapi import Request


def get_deployment_url(request: Request) -> str:
    """Derive the deployment's public URL from the incoming request headers."""
    host = request.headers.get("x-forwarded-host") or request.headers.get("host")
    scheme = request.headers.get("x-forwarded-proto") or request.url.scheme
    return f"{scheme}://{host}"
```

</details>

<details>
<summary><code>deep_tutor/ui/agent_client.py</code></summary>

**`deep_tutor/ui/agent_client.py`**

```python
"""
agent_client.py — LangGraph client

Connects to a deployed LangGraph agent, creates threads, and streams responses.

Documentation:
  LangGraph SDK (Python): https://langchain-ai.github.io/langgraph/cloud/reference/sdk/python_sdk_ref/
"""

import os
from collections.abc import AsyncGenerator

from dotenv import load_dotenv
from langgraph_sdk import get_client
from langgraph_sdk.client import LangGraphClient

load_dotenv(override=True)  # prefer .env file

MODULES = [
    {"id": "module-1", "label": "deployment architecture", "active": True},
    {"id": "module-2", "label": "using your deployment", "active": True},
    {"id": "module-3", "label": "dashboard", "active": True},
    {"id": "module-4", "label": "storage", "active": True},
    {"id": "module-5", "label": "auth", "active": True},
    {"id": "module-6", "label": "deepagents cli", "active": True},
]


def create_client(deployment_url: str) -> LangGraphClient:
    """Create a LangGraph client connected to the deployment."""
    api_key = os.environ.get("DEEP_TUTOR_API_KEY", "")
    return get_client(url=deployment_url, api_key=api_key)


async def stream_response(
    client: LangGraphClient,
    thread_id: str,
    assistant_id: str,
    message: str,
) -> AsyncGenerator[str, None]:
    """Send a message and stream the agent's response."""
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


async def create_student_sessions(
    client: LangGraphClient,
    first_name: str = "Student",
    last_name: str = "",
    email: str = "",
    namespace: str = "",
) -> list[dict]:
    """Create one assistant + thread per module for a student."""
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

</details>

<details>
<summary><code>deep_tutor/ui/app.py</code></summary>

**`deep_tutor/ui/app.py`**

```python
"""
app.py — FastAPI custom routes app

Serves index.html and proxies chat requests to the agent via agent_client.py.
Registered as a custom route in langgraph.json via the http.app field.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel

from ui.agent_client import MODULES, create_client, create_student_sessions, stream_response
from ui.deployment import get_deployment_url

app = FastAPI()

UI_DIR = Path(__file__).parent

_client_cache: dict[str, object] = {}


def get_cached_client(deployment_url: str):
    if deployment_url not in _client_cache:
        _client_cache[deployment_url] = create_client(deployment_url)
    return _client_cache[deployment_url]


@app.get("/healthz")
async def healthz():
    return {"status": "ok"}


@app.get("/")
async def index():
    return FileResponse(UI_DIR / "index.html")


@app.get("/modules")
async def modules():
    return {"modules": MODULES}


# ==========================================================
# Auth helpers
# ==========================================================

def email_to_namespace(email: str) -> str:
    # Note: full password auth handled in m5 — namespace only for now
    return email.replace(".", "_")


# ==========================================================
# Register — new students
# ==========================================================

class RegisterRequest(BaseModel):
    first_name: str
    last_name: str
    email: str
    goals: str = ""


@app.post("/register")
async def register(request: Request, req: RegisterRequest):
    """Create profile + sessions for a new student and persist to Store."""
    client = get_cached_client(get_deployment_url(request))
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

    sessions = await create_student_sessions(
        client,
        first_name=req.first_name,
        last_name=req.last_name,
        email=req.email,
        namespace=namespace,
    )

    await client.store.put_item(
        (namespace,),
        key="sessions",
        value={"sessions": sessions},
    )

    return {"sessions": sessions, "profile": {"first_name": req.first_name, "last_name": req.last_name}}


# ==========================================================
# Login — returning students
# ==========================================================

class LoginRequest(BaseModel):
    email: str
    # Note: password field — authentication handled in m5


@app.post("/login")
async def login(request: Request, req: LoginRequest):
    """Look up a returning student's profile and sessions from the Store."""
    client = get_cached_client(get_deployment_url(request))
    namespace = email_to_namespace(req.email)

    profile_item = await client.store.get_item((namespace,), key="profile")
    if profile_item is None:
        raise HTTPException(status_code=404, detail="user not found")

    sessions_item = await client.store.get_item((namespace,), key="sessions")
    if sessions_item is None:
        raise HTTPException(status_code=404, detail="sessions not found")

    return {"sessions": sessions_item["value"]["sessions"], "profile": profile_item["value"]}


# ==========================================================
# Chat
# ==========================================================

class ChatRequest(BaseModel):
    message: str
    assistant_id: str
    thread_id: str


@app.post("/chat")
async def chat(request: Request, req: ChatRequest):
    """Stream a response from the agent."""
    client = get_cached_client(get_deployment_url(request))
    return StreamingResponse(
        stream_response(client, req.thread_id, req.assistant_id, req.message),
        media_type="text/plain",
    )


# ==========================================================
# Resources — threads and assistants
# ==========================================================

@app.get("/resources")
async def resources(request: Request):
    """Return all threads and assistants."""
    client = get_cached_client(get_deployment_url(request))
    assistants = await client.assistants.search(limit=100)
    threads = await client.threads.search(limit=100)
    return {"assistants": assistants, "threads": threads}
```

</details>

<details>
<summary><code>deep_tutor/skills/module-1/SKILL.md</code></summary>

**`deep_tutor/skills/module-1/SKILL.md`**

```markdown
---
name: module-1
description: Teaching instructions for Module 1 (LangGraph Deployment Architecture) — use when module_id is module-1
---

# Module 1 — LangGraph Deployment Architecture

## Lesson Title
LangGraph Deployment Architecture

## Goal
Help the student understand how LangGraph agents are deployed — the layers of the stack, what each component does, and how a run flows through the system.

## How to run this lesson
- Start by orienting the student to the three-layer stack: LangChain → LangGraph → LangGraph Deployment
- Use the interactive diagram as a guide — each clickable element maps to a concept in this lesson
- When a student clicks a diagram element, explain that component in the context of the full system
- After explaining 2–3 concepts, consider quizzing the student to reinforce understanding
- Encourage questions — this architecture can be confusing at first

## Key concepts to cover
1. The three layers (LangChain, LangGraph, LangGraph Deployment)
2. Control plane vs data plane
3. Agent Server (what it is, what it includes)
4. Worker containers and API server containers
5. How a run flows through the system (client → API server → Redis → worker → Postgres → streaming back)
6. Postgres vs Redis — what each one does
7. Checkpointer vs Store — the difference
8. langgraph.json — what it configures

## Tone guidance
Empathetic but concise. If a student seems confused, slow down and use an analogy. If they're moving fast, keep up with them.

## Reference material
Full reference material is in `information.md` in this directory. Read it before answering factual questions.
```

</details>

<details>
<summary><code>deep_tutor/skills/module-1/information.md</code></summary>

**`deep_tutor/skills/module-1/information.md`**

```markdown
# Module 1 — Reference Material

## The Three Layers

LangChain's stack has three distinct layers:

- **LangChain** — the framework. High-level abstractions for models, tools, and agent loops.
- **LangGraph** — the runtime. Low-level graph execution engine handling durable execution, checkpointing, streaming, and human-in-the-loop.
- **LangGraph Deployment** — the hosting platform. Infrastructure that runs LangGraph agents in production: containers, scaling, persistence, and the API layer.

These are often conflated because they come from the same company. They are different things.

## Control Plane and Data Plane

LangSmith has two planes:

- **Control plane** — shared infrastructure managed by LangChain. The management layer: UI and APIs for creating, updating, monitoring, and deleting deployments. Never touches run data directly.
- **Data plane** — per-customer infrastructure. Each deployment is a fully isolated Agent Server instance with its own Postgres, Redis, and containers.

## The Agent Server

The Agent Server is the name for an entire deployment instance — not a single component. It includes API servers, worker containers, Postgres, and Redis together.

It is **not truly serverless**. Workers are always-on containers that run and cost money even when idle. Minimum: 1 API server + 1 worker container. This is the price of no cold starts.

## The Two Container Pools

Every deployment has two kinds of containers, both built from the same Docker image:

- **API Server containers** — handle incoming HTTP requests (creating runs, fetching thread state, streaming results). Do not execute agent code.
- **Worker containers** — the execution engine. Listen to the task queue, execute graph code, write checkpoints. Each worker has a queue loop dispatching runs to worker processes. Each worker process handles up to 10 concurrent runs (configurable via `N_JOBS_PER_WORKER`).

The two pools scale independently.

## How a Run Flows Through the System

1. Client sends request to an API Server
2. API Server writes the run to Postgres
3. API Server drops a sentinel value on a Redis list (the doorbell)
4. A worker wakes up, reads run data from Postgres
5. Worker executes the agent graph
6. Worker writes checkpoints to Postgres after each node
7. Worker broadcasts streaming output via Redis PubSub
8. API Server subscribes to PubSub and forwards events to client via SSE
9. On completion, worker updates run status and releases its job slot

## Postgres and Redis

- **Postgres** — durable source of truth. Stores threads, runs, assistants, cron jobs, checkpoints, and the long-term memory store. No run data ever lives in Redis. Always required.
- **Redis** — ephemeral signalling layer. Wakes up workers (sentinel on list), broadcasts streaming output (PubSub), signals run cancellation. No user data stored. Everything in Redis is throwaway.

## The Three Persistence Stores

All three default to Postgres but can be configured separately:

- **Core data** (threads, runs, assistants, cron jobs) — always Postgres, no alternative.
- **Checkpointer** — saves graph execution state after each node. Makes runs durable: if a worker crashes, the next worker resumes from the last checkpoint. Default: Postgres; can switch to MongoDB or custom.
- **Store** — long-term memory persisting across threads. Your agent reads and writes it from code. Default: Postgres; can be replaced. Can be configured with semantic search.

Key distinction: the checkpointer is internal infrastructure you never touch directly. The store is also internal but is a first-class programming interface for your agent code.

## langgraph.json

The `langgraph.json` file is the blueprint for building the Docker image. It configures:

| Section | What it configures |
|---|---|
| `dependencies`, `base_image`, `python_version` | Docker image build |
| `graphs` | Assistants (one entry per agent graph) |
| `checkpointer` | Backend choice, TTL, deserialization |
| `store` | Semantic search index, TTL |
| `http`, `auth`, `webhooks` | API Server behaviour |
| `env` | Environment variables |

## Quiz Questions

1. What are the three layers of the LangChain stack? What does each one do?
2. What is the difference between the control plane and the data plane in LangSmith?
3. What does the Agent Server include? Is it truly serverless?
4. What is the difference between API Server containers and Worker containers?
5. Walk me through what happens when a client sends a request to a deployed LangGraph agent.
6. What does Postgres store? What does Redis store?
7. What is the difference between the checkpointer and the store?
8. What does `langgraph.json` configure?
```

</details>

---

## Checklist

- [ ] Un despliegue = código (`graphs`) + dependencias (`dependencies`) + entorno (`env`), descritos en `langgraph.json`.
- [ ] Capas: infraestructura gestionada (Postgres + Redis) → `langgraph-api` (servidor, workers, adaptadores, auth) → `langgraph` OSS → tu código.
- [ ] `langgraph dev` para probar en local (con Studio); `langgraph deploy` construye el contenedor y lo sube a LangSmith.
- [ ] Las variables reservadas (`LANGSMITH_API_KEY`, `LANGSMITH_PROJECT`) las gestiona LangSmith; por eso el alias `DEEP_TUTOR_API_KEY`.
- [ ] El Tutor usa convenciones de deepagents: `AGENTS.md` (memoria), `skills/` (carga progresiva), `FilesystemBackend`, prompt dinámico y esquema de contexto (`module_id`, `store_namespace`).
- [ ] Cada despliegue genera cargos: elimínalo al terminar (`langgraph deploy list` / `delete`).


## Siguiente

Módulo 2 · Conectarse al despliegue (SDK, asistentes, rutas).

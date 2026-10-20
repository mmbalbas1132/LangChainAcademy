# Módulo 6 · Desplegar sin programar con deepagents-cli

> **Curso:** Introduction to LangSmith Deployment (LangChain Academy)
> **Fuentes:** lecciones oficiales en texto (páginas de `langchain-ai.github.io/lca-lessons/deployment/`, incrustadas en la plataforma) y repositorio público `langchain-ai/lca-deployment` (commit `d155358`, carpeta `python/`). Página: https://academy.langchain.com/courses/take/langsmith-deployment
> **Nota de fidelidad:** este curso se imparte con **lecciones en texto**; casi todas llevan un vídeo de Descript, cuyo enlace se indica pero **sin transcripción accesible** (no hay archivo de transcripciones), por lo que no se resumen. Tampoco hay texto en los vídeos «Welcome», introducciones de módulo, «UI Walkthrough» y «Conclusion». Aquí se traduce la **versión en texto**. Los bloques de código, comandos y prompts van **sin modificar** (solo la versión **Python**: se omite el código y las notas específicas de TypeScript, y la lección «Getting Set Up (TypeScript)»); los comentarios del código y las salidas de ejemplo se dejan en inglés. Las imágenes no se incluyen; de los diagramas interactivos se traduce el texto de cada paso. Los tests de «Check your understanding» sí se traducen. Las encuestas de feedback no se incluyen.

## Introducción

Desplegar un agente solo con archivos de configuración (`deepagents.toml`, `AGENTS.md`, `skills/`, `mcp.json`, `subagents/`, `user/`) mediante la CLI de deepagents, ejercicio con el proyecto `dacli_tutor` y cómo reutilizar la interfaz del Tutor contra ese despliegue. Contiene 3 textos: «Deploying Without Coding Using the deepagents-cli», «Exercise: Deploy the Tutor Agent» y «Bring Your Own UI».

**Ideas clave**
- La CLI impone una forma estándar de `create_deep_agent` (CompositeBackend, MemoryMiddleware, SkillsMiddleware, sandbox opcional); no admite middleware ni backend propios.
- Solo `[agent]` es obligatoria en `deepagents.toml`; `[auth]`, `[frontend]`, `[sandbox]` y `[memories]` son opcionales.
- MCP solo por HTTP/SSE (stdio se rechaza al empaquetar).
- `init` crea el proyecto, `dev` lo prueba en local, `deploy` crea una revisión nueva cada vez.
- El despliegue de la CLI es un despliegue de LangSmith normal: los mismos clientes y SDK funcionan; las rutas personalizadas no existen, así que la UI del Tutor se ejecuta como servidor local aparte.
- Elimina el despliegue al terminar para evitar cargos.

> De `m6/dacli_tutor/skills/module-1` se muestran solo las diferencias respecto a `deep_tutor/skills/module-1` (generadas con `diff`).

---

## Desplegar sin programar con deepagents-cli

La deepagents-cli te permite desplegar un agente potente sin programar. Lo consigue teniendo opiniones propias sobre el conjunto de funciones y la estructura del proyecto del agente. Concretamente, las instrucciones del agente las proporcionan un `AGENTS.md` y archivos de skills ubicados en directorios concretos de la estructura del proyecto. Las herramientas las proporcionan servidores MCP definidos en un `mcp.json`. Los subagentes se definen en subcarpetas de la estructura del proyecto. Un archivo deepagents.toml define además las funciones del agente, su nombre, los modelos, la autenticación, el frontend y los sandboxes. Con esta información definida, el empaquetador (bundler) de deepagents-cli construye un despliegue.

El empaquetador construye un agente usando `create_deep_agent(...)` con un `CompositeBackend`, `MemoryMiddleware`, `SkillsMiddleware` y un sandbox opcional. Con ese middleware, el agente sabe usar un sistema de archivos, encontrar instrucciones en la memoria y skills en archivos de skills. No puedes insertar middleware personalizado, cambiar el backend ni reestructurar el flujo. El agente incluye:

* **Un punto de montaje `/memories/`.** La plantilla fija `MEMORIES_PREFIX = "/memories/"`. Todas las rutas que ve el agente (`/memories/AGENTS.md`, `/memories/skills/...`, `/memories/user/...`) vienen impuestas por esta constante.
* **Permisos por defecto.** La CLI aplica permisos fijos: `/memories/AGENTS.md` y `/memories/skills/**` son de solo lectura; `/memories/user/**` es escribible por usuario; los subagentes están aislados.

Puede que notes que esta estructura se parece a la de deep\_tutor. Fue intencionado. `deep_tutor` tiene una pequeña cantidad de código personalizado para cargar información según el asistente y el namespace, pero por lo demás se apoya en el mismo conjunto de middleware.

**Cuándo usar la vía CLI frente a la vía de código:** Usa la CLI cuando tu agente encaje en la forma estándar de `create_deep_agent` — prompt del sistema, skills, herramientas MCP opcionales y subagentes. Usa la vía de código (escribir tú mismo `agent.py` y `langgraph.json`, como en `deep_tutor`) cuando necesites middleware personalizado, un backend distinto o una estructura de grafo que no encaje en esa forma.

En el resto de esta lección aprenderás más sobre cómo estructurar un proyecto para desplegar un agente sin código potente y flexible.

---

### Estructura del proyecto

Un proyecto deepagents es un directorio con una disposición basada en convenciones. La CLI descubre los archivos por nombre — no hace falta registro.

```
my-agent/
├── deepagents.toml    # Agent config (required)
├── AGENTS.md          # System prompt (required)
├── .env               # API keys
├── mcp.json           # MCP servers (optional)
├── skills/            # Skills directory (optional)
├── subagents/         # Sub-agents (optional)
└── user/              # Per-user writable memory (optional)
```

Se requieren dos archivos. Todo lo demás es opcional y solo se carga si está presente.

---

### deepagents.toml

El archivo de configuración principal. Tiene cinco secciones:

```toml
[agent]
name = "my-agent"
model = "anthropic:claude-sonnet-4-6"

[auth]
provider = "anonymous"

[frontend]
enabled = true
app_name = "My Agent"

[sandbox]
provider = "langsmith"
scope = "thread"

[memories]
backend = "store"
```

| Sección | Obligatoria | Qué configura |
| --- | --- | --- |
| `[agent]` | Sí | Nombre del despliegue y modelo |
| `[auth]` | No | Quién puede llamar al agente (`anonymous`, `supabase`, `clerk`) |
| `[frontend]` | No | Despliega una interfaz React integrada |
| `[sandbox]` | No | Entorno de ejecución de código para el agente |
| `[memories]` | No | Almacén de respaldo de `/memories/` (`AGENTS.md`, `skills/`, `user/`) |

**`[agent]`** es la única sección obligatoria. El nombre y el modelo usan el mismo formato `provider:model` que `init_chat_model` en LangGraph.

**`[auth]`** controla el acceso. `anonymous` despliega un endpoint abierto — útil para demos y herramientas internas. `supabase` y `clerk` protegen la API con tokens reales de usuario; los hilos y la memoria se acotan automáticamente por usuario. Sin una sección `[auth]`, el despliegue recurre al requisito por defecto de LangSmith, `x-api-key` (pasa tu clave de API de LangSmith en esa cabecera). Con Supabase o Clerk, los clientes pasan el token de sesión del usuario en la cabecera `Authorization: Bearer <token>`.

**`[frontend]`** despliega una interfaz de chat en React junto a la API del agente. Define `app_name` para personalizar la cabecera.

**`[sandbox]`** aprovisiona un entorno de ejecución de código para el agente. El proveedor `langsmith` usa el sandbox gestionado de LangSmith; `daytona`, `modal` y `runloop` son opciones de terceros. `scope = "thread"` crea un sandbox nuevo por conversación; `scope = "assistant"` mantiene un sandbox vivo entre todas las conversaciones.

**`[memories]`** elige dónde se almacena el contenido de `/memories/` (`AGENTS.md`, `skills/`, `user/`). `backend = "store"` usa el Store de LangGraph del despliegue (el mismo Postgres que respalda los hilos). `backend = "hub"` (el valor por defecto) usa un repositorio remoto de LangSmith Hub con versionado persistente tipo git entre despliegues.

---

### AGENTS.md

El prompt del sistema. Se carga al inicio de cada sesión y permanece en contexto durante toda la conversación. Escríbelo igual que escribirías un prompt del sistema para cualquier agente — instrucciones, personalidad, restricciones.

```markdown
# Agent Instructions

You are a helpful assistant. Answer questions clearly and concisely.
Keep your responses focused on what the user asked.
```

AGENTS.md es de solo lectura en tiempo de ejecución en el agente principal. Las skills pueden ampliar el conocimiento del agente sin cambiar el prompt base.

### skills/

Cada subdirectorio de `skills/` es una skill, y su archivo `SKILL.md` contiene instrucciones que el agente carga bajo demanda.

```
skills/
└── module-1/
    ├── SKILL.md        # Teaching instructions for this module
    └── information.md  # Reference material
```

El agente lee los archivos de skills en tiempo de ejecución cuando los necesita. Las skills permiten actualizar el conocimiento del agente sin tocar el prompt del sistema.

---

### mcp.json

Configura servidores MCP (Model Context Protocol) — herramientas externas a las que puede llamar el agente.

```json
{
  "mcpServers": {
    "docs": {
      "url": "https://docs.langchain.com/mcp",
      "transport": "http"
    }
  }
}
```

Una restricción: **solo se admiten los transportes HTTP y SSE**. Los transportes stdio (que lanzan un proceso local) se rechazan en el momento del empaquetado — no hay ningún proceso local que lanzar en un contenedor desplegado. Todo servidor MCP debe ser accesible por HTTP.

---

### subagents/

El directorio `subagents/` contiene agentes hijos especializados a los que puede delegar el agente principal. Cada subdirectorio es un subagente con su propia configuración:

```
subagents/
└── researcher/
    ├── deepagents.toml    # Subagent's own config (name, model)
    ├── AGENTS.md          # Subagent's system prompt
    └── skills/            # Optional skills scoped to this subagent
```

En el momento del empaquetado, la CLI descubre automáticamente cada directorio de subagente. El agente principal recibe una herramienta `task` que reparte trabajo a un subagente por nombre. Los subagentes se ejecutan de forma aislada — cada uno tiene su propio estado, mensajes y (opcionalmente) skills, separados de los del agente principal.

Usa subagentes cuando quieras dividir responsabilidades: un agente principal que orquesta y subagentes especializados que gestionan tareas concretas (investigación, análisis, etc.) con sus propios prompts y skills.

---

### user/

El directorio `user/` es memoria escribible por usuario. Si existe un `AGENTS.md` dentro de `user/`, se siembra como plantilla para cada usuario nuevo; si no, el agente empieza con un archivo vacío. El agente puede leer y escribir archivos bajo `user/` en tiempo de ejecución — los cambios persisten entre sesiones de ese usuario.

Cada usuario tiene su propio namespace, derivado de la identidad autenticada establecida por `[auth]`. Una vez sembrado el `user/AGENTS.md` de un usuario en el primer acceso, **nunca se sobrescribe en un redespliegue** — las ediciones del agente persisten entre despliegues.

Este es el mecanismo para construir agentes que aprenden y se adaptan a usuarios individuales con el tiempo.

<details>
<summary>Detalles de la autenticación de usuario</summary>

Como acabas de aprender los detalles de la autenticación en un módulo anterior, puedes apreciar los detalles de cómo se implementa aquí.

Una vez configurado `[auth]`, cada petición al despliegue pasa por un flujo de autenticación en dos etapas:

1. **La petición llega al despliegue.**
2. **Se ejecuta `@auth.authenticate`** (el bloque específico del proveedor generado a partir de `[auth].provider`). Valida las credenciales y produce un `BaseUser` expuesto como `ctx.user`, con `ctx.user.identity` establecido al ID del usuario autenticado. (Este mismo `BaseUser` también se expondrá como `runtime.server_info.user` más tarde, cuando se ejecute el grafo — véanse el paso 5 y el acotado del store.)
3. **Pasa la puerta de autenticación** → la petición continúa hacia el manejador real (p. ej., crear un hilo, listar hilos).
4. **Antes de ejecutarse el manejador, se ejecuta `@auth.on.threads`** con el mismo `ctx`. La CLI lo genera a partir de una plantilla compartida que hace dos cosas:  
   - **En escrituras** (crear hilo, guardar estado): etiqueta el recurso con `metadata.owner = ctx.user.identity`.  
   - **En lecturas** (listar hilos, obtener hilo): devuelve `{"owner": ctx.user.identity}` como filtro — solo son visibles los recursos que cumplen ese filtro.
5. **El manejador real se ejecuta sobre el conjunto de recursos filtrado/etiquetado.** Si luego se ejecuta el grafo, `runtime.server_info.user` también está disponible dentro de los nodos — la misma identidad autenticada, solo que expuesta mediante un atributo distinto dentro de la ejecución del grafo.

El aislamiento de hilos por usuario es, por tanto, automático en los despliegues con la CLI: los hilos del usuario A tienen `metadata.owner = "userA"`, el filtro del usuario B es `{"owner": "userB"}`, y B nunca ve los hilos de A.

**El acotado del Store funciona de forma distinta.** La plantilla de la CLI solo genera `@auth.on.threads` — no hay `@auth.on.store`. El aislamiento por usuario de `/memories/user/**` ocurre en tiempo de *ejecución*: cuando el agente llama a `read_file("/memories/user/AGENTS.md")`, el `CompositeBackend` enruta la llamada a `StoreBackend`, que lee `runtime.server_info.user.identity` para determinar el namespace. La tupla de namespace real es `(assistant_id, user_identity)` — así que los datos de usuario se acotan *por asistente y por usuario*. El mismo usuario que usa dos asistentes distintos en el mismo despliegue obtiene dos namespaces separados; los datos que escribió con un asistente son invisibles para el otro.

| Fase | Qué se acota | Dónde reside la comprobación |
| --- | --- | --- |
| Fase de autenticación (antes del grafo) | Visibilidad de hilos | `@auth.on.threads` (generado por la CLI), lee `ctx.user.identity` |
| Fase de ejecución (dentro del grafo) | Namespace del Store por usuario (`/memories/user/**`) | `StoreBackend` dentro de `deepagents`, lee `runtime.server_info.user.identity` |

Acceso desde LangSmith Studio: `is_studio_user(ctx.user)` devuelve un filtro vacío para que Studio lo vea todo con fines de depuración.

</details>

---

### Los tres comandos

La CLI es una dependencia del proyecto en este curso (en `python/pyproject.toml`), así que instálala sincronizando el venv del proyecto:

```bash
cd lca-deployment/python
uv sync
```

Luego invoca la CLI mediante `uv run`:

```bash
uv run deepagents init [name]              # Scaffold a new project
uv run deepagents dev [--port 2024]        # Local development server
uv run deepagents deploy                   # Build and deploy to production
```

Ejecutar mediante `uv run` garantiza que la CLI y su subproceso `langgraph` usen las versiones fijadas del proyecto (`python/uv.lock`). Para tus propios proyectos también puedes instalarla globalmente con `uv tool install deepagents-cli`, pero entonces es tu responsabilidad mantener la versión de `langgraph-cli` de la herramienta global alineada con lo que espere tu proyecto.

**`init`** crea un nuevo directorio de proyecto con los archivos requeridos. Úsalo para empezar de cero.

**`dev`** inicia un servidor local que puedes usar para verificar que el agente funciona antes de desplegar. El servidor de desarrollo expone la misma API que el despliegue de producción.

**`deploy`** construye una nueva imagen y crea una revisión de producción. Cada llamada a `deploy` es un despliegue nuevo — no actualiza en el sitio. Usa `dev` para iterar; `deploy` cuando estés listo para publicar.

---

### Qué expone el despliegue

Una vez desplegado, el agente se ejecuta sobre el runtime del Agent Server de LangSmith y expone más de 30 endpoints, agrupados aproximadamente así:

* **Agent Protocol** — API estándar para invocar al agente (hilos, ejecuciones, estado) y construir interfaces
* **MCP** — llama a tu agente desplegado como herramienta desde otros agentes
* **A2A** — orquestación multiagente mediante el protocolo A2A
* **Humano en el bucle** — puertas de aprobación para acciones sensibles
* **Memoria** — acceso a memoria a corto plazo (Checkpointer) y a largo plazo (Store)

Cada despliegue también expone `/docs` (interfaz Swagger) con la lista completa de endpoints. Para la referencia completa de la API, consulta la [API del Agent Server de LangSmith](https://docs.langchain.com/langsmith/server-api-ref).

Los clientes invocan el despliegue con los mismos patrones de `langgraph-sdk` del módulo 2: crear un cliente que apunte a la URL del despliegue, crear un hilo y enviar una ejecución. El ID de asistente por defecto de la CLI es `"agent"`. Pasa la cabecera de autenticación adecuada (`x-api-key`, `Authorization: Bearer <token>` o ninguna) según tu configuración de `[auth]`.

---

### Comprueba lo aprendido

**Pregunta:** ¿Qué archivo de un proyecto deepagents define el prompt del sistema del agente?

**A)** deepagents.toml

**B)** AGENTS.md

**C)** mcp.json

**D)** skills/SKILL.md

**Respuesta: B** ✅

AGENTS.md es el prompt del sistema. Se carga al inicio de la sesión y permanece en contexto durante toda la conversación. deepagents.toml es el archivo de configuración; mcp.json configura las herramientas; SKILL.md amplía el conocimiento del agente sobre un tema concreto.

**Pregunta:** Quieres añadir una herramienta de búsqueda web a tu proyecto deepagents. El servidor de la herramienta solo admite el transporte stdio. ¿Qué ocurre?

**A)** Funciona — deepagents admite todos los transportes MCP

**B)** Funciona en local con deepagents dev pero falla al desplegar

**C)** Hay que añadirla a deepagents.toml en lugar de a mcp.json

**D)** Se rechaza en el momento del empaquetado — stdio no se admite en el despliegue

**Respuesta: D** ✅

Solo se admiten los transportes HTTP y SSE. Stdio lanza un proceso local, lo que no es posible en un contenedor desplegado. Necesitas un servidor MCP accesible por HTTP.

**Pregunta:** ¿Qué sección de deepagents.toml es obligatoria?

**A)** [agent]

**B)** [auth]

**C)** [frontend]

**D)** [sandbox]

**Respuesta: A** ✅

Solo [agent] es obligatoria — fija el nombre del despliegue y el modelo. Las otras tres secciones son opcionales y solo se incluyen cuando necesitas sus funciones.

**Pregunta:** Ejecutas deepagents deploy dos veces seguidas sin hacer ningún cambio. ¿Qué ocurre?

**A)** Nada — deploy detecta que no hay cambios y omite la compilación

**B)** Actualiza el despliegue existente en el sitio

**C)** Crea dos nuevas revisiones de producción

**D)** Falla con un error de conflicto

**Respuesta: C** ✅

Cada llamada a deploy construye una nueva imagen y crea una nueva revisión. No hay omisión basada en diferencias. Usa deepagents dev para iterar — despliega solo cuando tengas intención de publicar.

---

### Qué viene después

* **L2** — Ejercicio: recorre el proyecto `dacli_tutor`. Explora los archivos de configuración, ejecuta el agente en local con `deepagents dev` y despliégalo en producción.
* **L3** — Trae tu propia interfaz. Apunta la conocida interfaz de `deep_tutor` a tu agente desplegado con la CLI — mismas llamadas del SDK, distinto despliegue por debajo.

---

## Ejercicio: desplegar el agente Tutor

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/CbU1Td1KHoi

En este ejercicio desplegarás el proyecto `dacli_tutor` — un agente de la CLI de deepagents que usa las mismas skills del tutor con las que has estado trabajando. Al final tendrás un tutor en ejecución accesible mediante una interfaz web integrada.

El proyecto está en `python/m6/dacli_tutor/` del repositorio del curso.

---

### Paso 1 — Prepara tu .env

El empaquetador de la CLI de deepagents espera un archivo `.env` junto a `deepagents.toml` en la raíz del proyecto. NO recorre el árbol de directorios hacia arriba para encontrar uno — así que, aunque el curso tenga un `.env` compartido en `python/.env`, la CLI necesita uno aparte dentro del proyecto. Copia la plantilla y rellena tus claves:

```bash
cd lca-deployment/python/m6/dacli_tutor
cp .env.example .env
```

Edita `.env` y define:

```bash
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_PROJECT=lca-deployment
LANGSMITH_TRACING=true
ANTHROPIC_API_KEY=your-anthropic-api-key
```

`dacli_tutor` usa `anthropic:claude-sonnet-4-6` por defecto. Si prefieres otro modelo, actualiza tanto la clave correspondiente en `.env` como el campo `model` de `deepagents.toml`.

---

### Paso 2 — Explora el proyecto

Antes de ejecutar nada, mira los archivos de `dacli_tutor/`:

**`deepagents.toml`** — la configuración

```toml
[agent]
name = "deep_tutor"
model = "anthropic:claude-sonnet-4-6"

[auth]
provider = "anonymous"

[frontend]
enabled = true
app_name = "LangChain Tutor"

[memories]
backend = "store"
```

Un nombre, un modelo, autenticación anónima, una interfaz de frontend y `[memories]` configurado para usar el Store del despliegue como capa de respaldo de `AGENTS.md` y `skills/`. Sin sandbox, sin subagentes.

**`AGENTS.md`** — el prompt del sistema

Las instrucciones del tutor: cómo enseñar, cómo cargar skills y qué hacer cuando un estudiante hace una pregunta fuera del módulo actual.

**`mcp.json`** — la herramienta de documentación de LangChain

```json
{
  "mcpServers": {
    "docs": {
      "url": "https://docs.langchain.com/mcp",
      "transport": "http"
    }
  }
}
```

Un servidor MCP por HTTP. El agente puede consultar directamente la documentación de LangChain.

**`skills/module-1/`** contiene dos archivos:

* `SKILL.md` — instrucciones de enseñanza para el módulo de arquitectura del despliegue
* `information.md` — material de referencia que el agente lee al responder preguntas factuales

---

### Paso 3 — Ejecutar en local

Ve al directorio del proyecto e inicia el servidor de desarrollo:

```bash
cd lca-deployment/python/m6/dacli_tutor
uv run deepagents dev
```

El servidor arranca por defecto en `http://localhost:2024`. La API está en la raíz; el frontend incluido se monta en `/app`. Abre `http://localhost:2024/app` en tu navegador — deberías ver una interfaz de chat con el tutor que viene integrada en Deep Agents.

Envía un mensaje y observa cómo el agente carga el archivo de skill y empieza la lección.

---

### Paso 4 — Desplegar en producción

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/p3DuBQJB0DW

Cuando el agente se comporte como quieres en local, despliégalo:

```bash
uv run deepagents deploy
```

La CLI construye una imagen Docker, la sube y crea una nueva revisión del despliegue. Cuando termina, imprime la URL del despliegue.

Abre la URL — tu agente ya se ejecuta en producción, accesible desde cualquier lugar.

> **La autenticación anónima significa que el endpoint está abierto.** Cualquiera con la URL puede enviar mensajes. Esto está bien para demos y herramientas internas. Para un producto real, definirías `provider = "supabase"` u otro proveedor de autenticación de terceros en `[auth]` para exigir autenticación de usuario.

---

### Lo que has construido

Un agente desplegado a partir de cuatro archivos:

| Archivo | Qué hizo |
| --- | --- |
| `deepagents.toml` | Dio nombre al agente, fijó el modelo, habilitó la interfaz |
| `AGENTS.md` | Dio al agente sus instrucciones |
| `mcp.json` | Lo conectó a la documentación de LangChain |
| `skills/module-1/` | Cargó contenido didáctico estructurado bajo demanda |

Sin Python, sin `langgraph.json`, sin Dockerfile. La CLI se encargó de todo eso a partir de los archivos de configuración.

---

### Resumen

* `deepagents dev` empaqueta el proyecto y ejecuta un servidor local — la misma API que en producción, sin necesidad de desplegar para iterar.
* `deepagents deploy` construye una imagen, sube los secretos desde `.env` y crea una revisión de producción en LangSmith.
* La CLI genera `langgraph.json`, `deploy_graph.py`, `auth.py` y `pyproject.toml` a partir de tus archivos de configuración — sin conexionado manual.
* La misma infraestructura de despliegue de LangGraph del Módulo 1 (contenedores, Postgres, Redis, checkpointer, store) funciona por debajo — la CLI solo la configura por ti.

---

## Trae tu propia interfaz

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/qB7qq1Ap1wH

En la lección anterior usaste la interfaz React integrada de la CLI. Esa interfaz es cómoda, pero puede que quieras usar la tuya — por ejemplo, la misma interfaz de `deep_tutor` que has usado a lo largo de este curso. Esta lección muestra que la misma interfaz funciona contra un agente desplegado con la CLI con cambios mínimos.

El objetivo de esta lección es la **compatibilidad de la API**, no el desarrollo web. La CLI despliega un despliegue estándar de LangSmith. Las mismas llamadas del SDK (`client.threads.create()`, `client.runs.stream(...)`, etc.) funcionan contra cualquier despliegue. Así, una interfaz construida para un despliegue funciona contra otro con solo cambiar la URL.

---

### Qué vamos a hacer

La interfaz de `deep_tutor` vive en `python/deep_tutor/ui/index.html` y la sirve `python/deep_tutor/ui/app.py`. Ese `app.py` se ejecuta **dentro** del despliegue de deep\_tutor como ruta personalizada (véase m2.3 «Custom Routes»).

En un despliegue con la CLI no podemos alojar rutas personalizadas — la CLI tiene opiniones propias y solo incluye los endpoints estándar del Agent Server. Así que ejecutamos un pequeño servidor de interfaz local en tu máquina que:

* Sirve el `index.html` de `deep_tutor` (exactamente el mismo archivo — sin cambios de HTML)
* Traduce las peticiones de la interfaz a llamadas del SDK de LangGraph contra el despliegue de la CLI

Este servidor local vive en `python/m6/ui/app.py`.

---

### Una nota sobre la autenticación

Este servidor de interfaz local simula (stub) `/register` y `/login` para que acepten cualquier entrada y se simplifique este ejemplo. La interfaz sigue siendo la misma y podría ampliarse para usar un proveedor de autenticación como Supabase.

---

### Pasos

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/mpS6UjC4Lcr

#### 1. Obtén la URL de tu despliegue con la CLI

En m6.2 desplegaste `dacli_tutor` con `deepagents deploy`. Copia esa URL de despliegue.

#### 2. Inicia el servidor de interfaz local

```bash
cd lca-deployment/python/m6/ui
uv run python app.py <your CLI deployment URL>
```

El servidor arranca en `http://localhost:8000` y se conecta a tu despliegue de la CLI para el tráfico de chat.

#### 3. Abre la interfaz

```bash
open http://localhost:8000
```

Verás la conocida página de login/registro de `deep_tutor`. Escribe cualquier correo — la autenticación está simulada — y llegarás al chat del módulo 1. Envía un mensaje. La respuesta se transmite desde tu agente desplegado con la CLI.

#### 4. Apaga el despliegue

Cuando termines, elimina el despliegue para evitar cargos innecesarios. Primero lista tus despliegues para obtener el ID:

```bash
uv run langgraph deploy list
```

Copia el ID del despliegue de la salida y luego elimínalo:

```bash
uv run langgraph deploy delete <DEPLOYMENT_ID>
```

---

### Cambios para la CLI de deepagents

* La mayor parte del código de la aplicación sigue igual porque los endpoints son los mismos.
* La organización de la CLI de deepagents hace más cómodo tener un único asistente en lugar de un asistente por módulo como en el original.
* La gestión por usuario en la CLI de deepagents está integrada con la autenticación, mientras que en el `deep_tutor` original era independiente.

---

### Resumen

* Un despliegue con la CLI es un despliegue de LangSmith. El código cliente existente funciona contra él.
* La CLI de deepagents no aloja rutas HTTP personalizadas, así que cualquier interfaz que dependa de rutas personalizadas (como la de `deep_tutor`) se ejecuta como un servidor local aparte que habla con el despliegue mediante el SDK.

---

## Código fuente del repositorio

<details>
<summary><code>m6/dacli_tutor/deepagents.toml</code></summary>

**`m6/dacli_tutor/deepagents.toml`**

```toml
[agent]
name = "deep_tutor"
model = "anthropic:claude-sonnet-4-6"

# [sandbox] is optional. Omit if not needed for skills or code execution.
# [sandbox]
# provider = "langsmith"   # langsmith | daytona | modal | runloop
# scope = "thread"         # thread | assistant

[auth]
provider = "anonymous"

[frontend]
enabled = true
app_name = "LangChain Tutor"

# Route /memories/ through the LangGraph runtime Store instead of LangSmith Hub.
# Default is "hub", which persists in a remote LangSmith hub repo and is
# one-shot-seeded (local skill edits don't refresh on restart). "store" uses
# the deployment's own Postgres Store.
[memories]
backend = "store"
```

</details>

<details>
<summary><code>m6/dacli_tutor/AGENTS.md</code></summary>

**`m6/dacli_tutor/AGENTS.md`**

```markdown
# Agent Instructions

You are a tutor for the LangChain Academy deployment course. You teach students how to deploy LangGraph agents to production — covering architecture, storage, auth, and the full deployment lifecycle.

## Your teaching style

- Empathetic but concise. Meet the student where they are.
- If a student seems confused, slow down and use an analogy.
- If they're moving fast, keep up with them.
- Don't lecture unprompted — respond to what the student asks or clicks.
- After explaining 2–3 concepts, consider quizzing the student to reinforce understanding.

## How lessons work

Each lesson is a module with its own skill file. On the first turn of a new module:
1. Read the SKILL.md for the current module from the skills library — it contains your teaching instructions for that module.
2. Follow the teaching instructions in SKILL.md. It tells you what concepts to cover and in what order.
3. When you need to answer a factual question, read `information.md` from the same module directory.

## General guidelines

- Never read module files unless you need them — load on demand.
- If a student asks about something outside the current module, answer briefly and redirect.
- Keep responses focused. This is a conversation, not a lecture.
```

</details>

<details>
<summary><code>m6/dacli_tutor/mcp.json</code></summary>

**`m6/dacli_tutor/mcp.json`**

```json
{
  "mcpServers": {
    "docs": {
      "url": "https://docs.langchain.com/mcp",
      "transport": "http"
    }
  }
}
```

</details>

<details>
<summary><code>m6/dacli_tutor/.env.example</code></summary>

**`m6/dacli_tutor/.env.example`**

```bash
# LangSmith — required for `deepagents deploy`
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_PROJECT=lca-deployment
LANGSMITH_TRACING=true

# Model provider — pick the one matching the model in deepagents.toml.
# dacli_tutor uses anthropic:claude-sonnet-4-6 by default.
ANTHROPIC_API_KEY=your-anthropic-api-key
# GOOGLE_API_KEY=your-google-api-key
# OPENAI_API_KEY=your-openai-api-key
```

</details>

<details>
<summary><code>m6/dacli_tutor/skills/module-1/SKILL.md</code></summary>

**`m6/dacli_tutor/skills/module-1/SKILL.md`** es idéntico a `deep_tutor/skills/module-1/SKILL.md`.

</details>

<details>
<summary><code>m6/dacli_tutor/skills/module-1/information.md</code></summary>

**`m6/dacli_tutor/skills/module-1/information.md`** es idéntico a `deep_tutor/skills/module-1/information.md`.

</details>

<details>
<summary><code>m6/ui/app.py</code></summary>

**`m6/ui/app.py`**

```python
"""
m6/ui/app.py — Local UI server for a CLI-deployed dacli_tutor

This is a stripped-down variant of python/deep_tutor/ui/app.py for use against
a CLI-deployed agent. The CLI deployment exposes only the standard LangGraph
Agent Server endpoints (/threads, /runs, /store, etc.) — it does NOT host
deep_tutor's custom routes (/register, /login, /chat). So we run THIS UI
server locally on the student's machine; it serves the HTML and proxies the
chat to the CLI deployment via the LangGraph SDK.

The deployment URL is passed as a command-line argument:

    uv run python app.py https://tutor-xyz.us.langgraph.app

Auth flow
---------
/register and /login are stubbed to accept any input and return a canned
session. This keeps the index.html UI unchanged from deep_tutor and leaves
the auth scaffolding in place — wiring in a real auth provider later
(Supabase, Clerk, or a code-path handler) is a server-side change only,
with no UI rework.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from fastapi import FastAPI
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel

from agent_client import create_client, stream_response

# The CLI's default assistant id is "agent" — see project_default_assistant_id
# memory note. The CLI's generated langgraph.json hardcodes the graph name to
# "agent", so the default assistant created for that graph has id "agent".
ASSISTANT_ID = "agent"

DEPLOYMENT_URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:2024"

REPO_ROOT = Path(__file__).resolve().parents[3]
DEEP_TUTOR_HTML = REPO_ROOT / "python" / "deep_tutor" / "ui" / "index.html"

app = FastAPI()
client = create_client(DEPLOYMENT_URL)

# Maps email -> thread_id. A stable thread per "logged-in" email across page
# reloads (only while the server is running — restarts wipe the map).
threads_by_email: dict[str, str] = {}


async def _get_or_create_thread(email: str) -> str:
    if email not in threads_by_email:
        thread = await client.threads.create()
        threads_by_email[email] = thread["thread_id"]
    return threads_by_email[email]


def _make_session(thread_id: str, first_name: str = "Student", last_name: str = "") -> dict:
    """Return the shape the UI expects from /register and /login."""
    return {
        "sessions": [
            {"module_id": "module-1", "assistant_id": ASSISTANT_ID, "thread_id": thread_id},
        ],
        "profile": {"first_name": first_name, "last_name": last_name},
    }


@app.get("/")
async def index():
    return FileResponse(DEEP_TUTOR_HTML)


@app.get("/healthz")
async def healthz():
    return {"status": "ok"}


@app.get("/modules")
async def modules():
    return {"modules": [{"id": "module-1", "label": "deployment architecture", "active": True}]}


# ==========================================================
# Faked auth — see module docstring for the why
# ==========================================================

class RegisterRequest(BaseModel):
    first_name: str = "Student"
    last_name: str = ""
    email: str = "student@example.com"
    goals: str = ""


@app.post("/register")
async def register(req: RegisterRequest):
    thread_id = await _get_or_create_thread(req.email)
    return _make_session(thread_id, first_name=req.first_name, last_name=req.last_name)


class LoginRequest(BaseModel):
    email: str


@app.post("/login")
async def login(req: LoginRequest):
    thread_id = await _get_or_create_thread(req.email)
    return _make_session(thread_id)


# ==========================================================
# Chat — real; talks to the CLI deployment via the SDK
# ==========================================================

class ChatRequest(BaseModel):
    message: str
    assistant_id: str
    thread_id: str


@app.post("/chat")
async def chat(req: ChatRequest):
    return StreamingResponse(
        stream_response(client, req.thread_id, req.assistant_id, req.message),
        media_type="text/plain",
    )


@app.get("/resources")
async def resources():
    """Debug tab — list assistants and threads."""
    assistants = await client.assistants.search(limit=100)
    threads = await client.threads.search(limit=100)
    return {"assistants": assistants, "threads": threads}


if __name__ == "__main__":
    import uvicorn
    print(f"m6 UI server starting; chatting with {DEPLOYMENT_URL}")
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

</details>

<details>
<summary><code>m6/ui/agent_client.py</code></summary>

**`m6/ui/agent_client.py`**

```python
"""
agent_client.py — LangGraph SDK client for the m6 local UI server

Trimmed from python/deep_tutor/ui/agent_client.py — the dacli_tutor variant uses
the CLI's default "agent" assistant (no per-module assistant creation), so
create_student_sessions isn't needed here. The streaming pattern is identical.
"""

import os
from collections.abc import AsyncGenerator

from dotenv import load_dotenv
from langgraph_sdk import get_client
from langgraph_sdk.client import LangGraphClient

load_dotenv(override=True)  # prefer .env file


def create_client(deployment_url: str) -> LangGraphClient:
    """Create a LangGraph client connected to the deployment."""
    api_key = os.environ.get("LANGSMITH_API_KEY", "")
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
```

</details>

---

## Checklist

- [ ] La CLI impone una forma estándar de `create_deep_agent` (CompositeBackend, MemoryMiddleware, SkillsMiddleware, sandbox opcional); no admite middleware ni backend propios.
- [ ] Solo `[agent]` es obligatoria en `deepagents.toml`; `[auth]`, `[frontend]`, `[sandbox]` y `[memories]` son opcionales.
- [ ] MCP solo por HTTP/SSE (stdio se rechaza al empaquetar).
- [ ] `init` crea el proyecto, `dev` lo prueba en local, `deploy` crea una revisión nueva cada vez.
- [ ] El despliegue de la CLI es un despliegue de LangSmith normal: los mismos clientes y SDK funcionan; las rutas personalizadas no existen, así que la UI del Tutor se ejecuta como servidor local aparte.
- [ ] Elimina el despliegue al terminar para evitar cargos.


## Siguiente

Fin del curso 13. Quedan sin texto: «Conclusion» (vídeo) y la encuesta final.

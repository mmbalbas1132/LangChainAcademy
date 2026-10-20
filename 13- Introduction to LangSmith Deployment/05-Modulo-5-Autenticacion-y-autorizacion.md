# Módulo 5 · Autenticación y autorización

> **Curso:** Introduction to LangSmith Deployment (LangChain Academy)
> **Fuentes:** lecciones oficiales en texto (páginas de `langchain-ai.github.io/lca-lessons/deployment/`, incrustadas en la plataforma) y repositorio público `langchain-ai/lca-deployment` (commit `d155358`, carpeta `python/`). Página: https://academy.langchain.com/courses/take/langsmith-deployment
> **Nota de fidelidad:** este curso se imparte con **lecciones en texto**; casi todas llevan un vídeo de Descript, cuyo enlace se indica pero **sin transcripción accesible** (no hay archivo de transcripciones), por lo que no se resumen. Tampoco hay texto en los vídeos «Welcome», introducciones de módulo, «UI Walkthrough» y «Conclusion». Aquí se traduce la **versión en texto**. Los bloques de código, comandos y prompts van **sin modificar** (solo la versión **Python**: se omite el código y las notas específicas de TypeScript, y la lección «Getting Set Up (TypeScript)»); los comentarios del código y las salidas de ejemplo se dejan en inglés. Las imágenes no se incluyen; de los diagramas interactivos se traduce el texto de cada paso. Los tests de «Check your understanding» sí se traducen. Las encuestas de feedback no se incluyen.

## Introducción

Cómo asegurar un despliegue multi-inquilino: autenticación (`@auth.authenticate`), autorización (`@auth.on`), integración con un proveedor de identidad (Supabase, JWT) y aplicación al Tutor. Contiene 5 textos con tests: «Introduction to Auth», «Authentication», «Authorization», «Auth Provider» y «Auth on Tutor».

**Ideas clave**
- AuthN = ¿quién eres?; AuthZ = ¿qué puedes hacer? En LangSmith, la clave de API ya hace authn+authz, pero no basta para un despliegue público multi-inquilino.
- `@auth.authenticate` valida credenciales y devuelve un `MinimalUserDict` con al menos `identity`; si falla, lanza 401. Se registra en `langgraph.json` (`auth.path`).
- El usuario autenticado llega a los nodos en `config["configurable"]["langgraph_auth_user"]` o `runtime.server_info.user`.
- `@auth.on` marca los recursos al escribir (`metadata.owner`) y devuelve un filtro al leer; gana el manejador más específico; el acceso ajeno da 404, no 403.
- Store: no hay filtro automático; el manejador permite o bloquea (`assert`) según el namespace.
- Con un proveedor (Supabase) solo cambia la llamada HTTP dentro de `@auth.authenticate`; `@auth.on` queda igual. Las rutas personalizadas se saltan la autenticación por defecto.

> Del laboratorio `m5/l5` se incluyen completos `auth.py`, `langgraph.json` y `.env.example`; de `ui/agent_client.py`, `ui/app.py` y `ui/index.html` solo las diferencias respecto a `deep_tutor` (generadas con `diff`). Los laboratorios `l3a/l3b/l3c` comparten `agent/graph.py` y `langgraph.json` con `l2` (son casi idénticos); de cada uno se incluyen `auth.py` y `client.py`.

---

## Autenticación y autorización en un entorno multi-inquilino

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/HX2XpBAxp5m

*(Imagen: «Parrot knight guarding a castle».)*

* **Autenticación (AuthN)** — verificar que el usuario es quien dice ser. La comprobación de «¿quién eres?».
* **Autorización (AuthZ)** — determinar qué puede ver o hacer una identidad verificada. La comprobación de «¿qué puedes hacer?».

A medida que tu agente pasa a producción, probablemente lo ejecutarán muchos usuarios. Naturalmente, en una situación multi-inquilino (multi-tenant) como esta, querrás 1) saber quién usa tu sistema y 2) especificar los recursos y acciones permitidos a ese usuario. Esto se denomina autenticación y autorización. La combinación suele llamarse «auth».

---

Hay tres aplicaciones de la autenticación y la autorización que conviene considerar:

* **Controlar el acceso de los usuarios:** se refiere a tus usuarios y es el foco de este módulo.
* **Controlar el acceso de los agentes:** se refiere al acceso que se da a los agentes de un usuario. Por ejemplo, ¿tienen acceso al correo del usuario para leer correos en su nombre? Es el «Agent Auth»; puedes encontrar más detalles [aquí](https://docs.langchain.com/langsmith/agent-auth).
* **Controlar el despliegue:** se refiere a ti y a tu equipo. El [RBAC (control de acceso basado en roles)](https://docs.langchain.com/langsmith/rbac) de LangSmith te da control sobre quién puede desplegar, actualizar y monitorizar tus agentes.

---

En esta lección aprenderás sobre:  
- El sistema de autenticación de LangSmith — el método que has estado usando hasta ahora.  
- El proceso de autenticación y autorización.  
- Autenticación personalizada.  
- Autorización personalizada.

### Autenticación de LangSmith

¡Has estado usando autenticación a lo largo de todo el curso! Creaste una cuenta en LangSmith y estableciste una contraseña. Cuando inicias sesión en LangSmith, estableces tu identidad. Una vez dentro, creaste una clave de API única que después puede usarse para identificarte en LangSmith.

Cada vez que llamas a uno de los endpoints de tu despliegue, incluyes tu clave de API de LangSmith en la petición. Esa clave activa un flujo completo de authn + authz: LangSmith autentica la clave (identificando al usuario de LangSmith al que pertenece) y autoriza la petición frente a los recursos a los que ese usuario tiene acceso — este despliegue concreto, entre otros. La clave de otro usuario no funcionaría aquí.  
Por ejemplo, puedes pedir una ejecución del agente con el SDK:

```python
client = get_client(url=DEPLOYMENT_URL, api_key=LANGSMITH_API_KEY)
client.runs.wait(thread_id, ...)
```

El SDK lo convierte en una petición HTTP que incluye la clave de API:

```text
POST /threads/abc-123/runs/wait HTTP/1.1
Host: my-deployment.langgraph.app
x-api-key: lsv2_pt_...
Content-Type: application/json
```

Recorre el diagrama siguiente — es el mismo flujo que has usado cada vez que llamas a tu agente desplegado.

*(En la lección hay aquí un diagrama interactivo; no se reproduce el dibujo, solo el texto de cada paso.)*

* **Paso 1 de 4:** El cliente envía una petición — con una clave de API de LangSmith en las cabeceras — a tu servidor de API.
* **Paso 2 de 4:** El servidor de API envía la clave a LangSmith para verificarla.
* **Paso 3 de 4:** LangSmith confirma que la clave es válida y devuelve la información del usuario asociado.
* **Paso 4 de 4:** Con la clave verificada, el servidor de API reenvía la petición al agente. El usuario de LangSmith está autenticado y autorizado para este despliegue.

Aquí tienes los mismos cuatro pasos como diagrama de secuencia. Usaremos diagramas de secuencia en esta sección porque son una gran forma de visualizar el orden del intercambio de información entre los elementos del sistema.

*(En la lección hay aquí un diagrama interactivo; no se reproduce el dibujo, solo el texto de cada paso.)*

* **Paso 1 de 4:** El cliente envía una petición al servidor de API de tu despliegue. La clave de API de LangSmith va en las cabeceras de la petición.
* **Paso 2 de 4:** El servidor de API envía la clave a LangSmith para verificarla y obtener la información del usuario asociado.
* **Paso 3 de 4:** LangSmith confirma que la clave es válida y devuelve la información del usuario al servidor de API.
* **Paso 4 de 4:** Con la clave verificada, el servidor de API reenvía la petición al endpoint del agente. El usuario de LangSmith está autenticado y autorizado para este despliegue.

Esto ha sido eficaz para darte acceso a tu despliegue y a tus agentes, pero no es suficiente para un despliegue público. Querrás personalizar este proceso para dar autenticación a tus usuarios sin exigirles un inicio de sesión en LangSmith.

---

### El proceso de autenticación y autorización

Veamos cómo son la autenticación y la autorización en un caso más general con un proveedor de autenticación. Hay tres componentes: una aplicación cliente, un proveedor de autenticación y tu servidor de agentes.

1. **Aplicación cliente** — el frontend que usan tus usuarios. Recoge las credenciales, obtiene un token del proveedor de autenticación e incluye ese token en cada petición a tu agente.
2. **Proveedor de autenticación (Identity Provider)** — un servicio dedicado que gestiona las identidades de usuario, se encarga del inicio de sesión y emite tokens firmados. Ejemplos: Auth0, Supabase Auth.
3. **Agent Server** — tu aplicación LangGraph. Valida tokens mediante `@auth.authenticate`, aplica el control de acceso mediante `@auth.on.*` y nunca almacena credenciales directamente. El servidor de API, mencionado antes, es un subcomponente del Agent Server que ejecuta y hace cumplir la autenticación y la autorización.

Recorre la secuencia completa a continuación.

*(En la lección hay aquí un diagrama interactivo; no se reproduce el dibujo, solo el texto de cada paso.)*

* **Paso 1 de 8:** El cliente envía credenciales (usuario y contraseña) al proveedor de autenticación para obtener un token de sesión.
* **Paso 2 de 8:** El proveedor de autenticación valida las credenciales y devuelve al cliente un token firmado.
* **Paso 3 de 8:** El cliente hace una petición al Agent Server, adjuntando el token en la cabecera Authorization.
* **Paso 4 de 8:** Se activa el hook @auth.authenticate del Agent Server. Empieza a verificar el token entrante antes de permitir que la petición continúe.
* **Paso 5 de 8:** Dentro del hook de autenticación, el Agent Server llama al proveedor de autenticación para buscar al usuario asociado a este token.
* **Paso 6 de 8:** El proveedor de autenticación confirma que el token es válido y devuelve la información de identidad del usuario al Agent Server.
* **Paso 7 de 8:** A continuación se activa el hook @auth.on.\*, que aplica reglas de control de acceso — delimitando exactamente qué acciones y recursos puede usar este usuario.
* **Paso 8 de 8:** Con la identidad verificada y el control de acceso aplicado, el Agent Server devuelve al cliente los recursos solicitados.

---

Puedes ver el parecido con el método de LangSmith. La LANGSMITH\_API\_KEY identifica a un cliente único. LangSmith confirma que la clave y el usuario son válidos y devuelve esa información al Agent Server.

Ahora veamos más de cerca cómo puedes personalizar la autenticación y la autorización. Consideremos cada una por separado.

---

### Autenticación personalizada

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/yydBjjHouMs

Una petición entrante a tu despliegue desde un usuario con sesión iniciada podría verse así:

```text
POST /threads
Host: my-deployment.langgraph.app
x-api-key: ak_live_a8f3c2...
```

Cada petición al Agent Server se autentica. El diagrama conceptual siguiente muestra la ruta de entrada de una petición.

```

HTTP request
     │
     ▼
  Uvicorn                        ← terminates HTTP, hands off to the Python app
     │
     ▼
 agent server
     │
     ├── auth                    ← runs on all LangGraph runtime requests *
     │   ├── @auth.authenticate
     │   └── @auth.on            ← runs per resource action (e.g. threads.create)
     │
     ├── custom middleware       ← optional
     │
     └── /runs, /threads, ...    ← agent server runtime
```

> \* Las rutas personalizadas se saltan `@auth.authenticate` por defecto. Se puede habilitar la autenticación en ellas con `"enable_custom_route_auth": true` en la configuración HTTP de tu `langgraph.json` — pero esto se aplica a todas las rutas personalizadas. Para una autenticación selectiva (p. ej., una ruta de login pública), declara un parámetro `path` en tu manejador y ramifica según él.

Puedes sustituir el paso `auth` por defecto con tu propio manejador — una función Python, decorada con `@auth.authenticate`, que se ejecuta en el servidor de agentes.

```python
from langgraph_sdk import Auth

auth = Auth()

@auth.authenticate
async def get_current_user(headers: dict) -> Auth.types.MinimalUserDict:
    # Validate credentials (e.g., API key, JWT token)
    api_key = headers.get(b"x-api-key")
    if not api_key or not is_valid_key(api_key):
        raise Auth.exceptions.HTTPException(
            status_code=401,
            detail="Invalid API key"
        )

    # Return user info — only identity is required.
    # Add any fields you want available downstream for authorization.
    return {
        "identity": "user-123",        # required — unique user identifier
        "email": "alice@example.com",  # optional — used in authorization
    }
```

El manejador debe:  
1) Validar las credenciales  
2) Si tiene éxito, devolver un `MinimalUserDict` con al menos la `identity` del usuario; si falla, lanzar `Auth.exceptions.HTTPException` (p. ej. 401)

Este ejemplo lee la credencial del parámetro `headers`. También puedes pedir otros parámetros al decorador:

<details>
<summary>Detalles del decorador — elegir los parámetros que quieres</summary>

El decorador `@auth.authenticate` inspecciona la firma de tu función e inyecta los parámetros con nombre que pidas. Los nombres admitidos son:

* `request` (`Request`) — el objeto de petición ASGI en bruto
* `path` (`str`) — la ruta de la petición
* `method` (`str`) — el método HTTP (`GET`, `POST`, …)
* `path_params` (`dict[str, str]`) — parámetros de ruta de la URL
* `query_params` (`dict[str, str]`) — parámetros de consulta de la URL
* `headers` (`dict[bytes, bytes]`) — todas las cabeceras de la petición
* `authorization` (`str | None`) — comodidad: el valor de la cabecera `Authorization`

Puedes combinarlos. Los ejemplos posteriores del curso usan `authorization` porque la credencial siempre llega en esa cabecera — pero `headers: dict` es igual de válido si necesitas acceder a otras cabeceras (p. ej. un `x-api-key` personalizado). El nombre `authorization` es engañoso — la cabecera data de HTTP/1.0 (1996) y en realidad transporta credenciales de autenticación, no datos de autorización.

Consulta [Supported Parameters](https://docs.langchain.com/langsmith/auth#supported-parameters) en la documentación de autenticación de LangSmith para la lista completa.

</details>

LangGraph pone el usuario autenticado a tu disposición en tres lugares, según dónde estés en el código:

| Dónde | Cómo leer el usuario | Notas |
| --- | --- | --- |
| Un manejador `@auth.on` | `ctx.user.identity` | Se usa en la autorización personalizada (más abajo). |
| Un nodo del grafo que recibe `config` | `config["configurable"]["langgraph_auth_user"]` | Patrón estándar. |
| Un nodo del grafo / middleware que recibe `runtime` | `runtime.server_info.user.identity` | Mismos datos, con acceso por atributo. `server_info` es `None` al ejecutarse de forma independiente. |

Por ejemplo, dentro de un nodo:

```python
def my_node(state, config):
    user = config["configurable"].get("langgraph_auth_user")
    user["identity"]   # "user-123"
    user["email"]      # "alice@example.com"
```

Registra el manejador en `langgraph.json` para que el despliegue lo ejecute:

```json
{
  "auth": {
    "path": "auth.py:auth"
  }
}
```

Esto es útil cuando tu grafo necesita personalizar respuestas, aplicar lógica basada en roles o llamar a APIs externas en nombre del usuario. La siguiente lección recorre un ejemplo completo y funcional.

### Autorización personalizada

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/O6yL7iYRYsV

Una vez que `@auth.authenticate` establece la identidad del usuario, puedes controlar a qué recursos puede acceder. Esto se hace con manejadores `@auth.on`, que se llaman después de los manejadores `@auth.authenticate`. La idea es bastante simple. Marca los recursos con metadatos seleccionados cuando se escriben. Usa esos mismos metadatos como filtro en las lecturas.

*(En la lección hay aquí un diagrama interactivo; no se reproduce el dibujo, solo el texto de cada paso.)*

* **Diapositiva 1 de 2:** En una escritura (crear, actualizar, etc.), el manejador @auth.on marca la identidad del usuario autenticado en los metadatos del nuevo recurso. El hilo se persiste con owner: "user1" incorporado.
* **Diapositiva 2 de 2:** En una lectura o búsqueda, el mismo manejador @auth.on devuelve un filtro sobre owner. La consulta pasa a ser «filas donde owner = user1» — el usuario solo ve sus propios datos. Una misma forma de manejador cubre ambas direcciones: marcar al escribir, filtrar al leer.

Un manejador `@auth.on` se ejecuta después de la autenticación y recibe dos argumentos: el contexto de autenticación (que incluye al usuario verificado) y el recurso al que se accede. Devuelve un filtro que acota los datos a ese usuario:

```python
# auth.py
@auth.on
async def add_owner(ctx: Auth.types.AuthContext, value: dict) -> dict:
    filters = {"owner": ctx.user.identity}
    metadata = value.setdefault("metadata", {})
    metadata.update(filters)  # updates value["metadata"]
    return filters
```

El filtro devuelto se aplica automáticamente — un usuario solo puede ver los hilos, ejecuciones y otros recursos que lo cumplan. Esto es lo que da a cada usuario su propia vista aislada de los datos en un sistema multi-inquilino.

También puedes escribir manejadores para tipos de recurso concretos si se aplican reglas distintas a acciones distintas:

```python
# python/m5/l3b/auth.py
@auth.on.threads.create
async def on_thread_create(ctx, value):
    metadata = value.setdefault("metadata", {})  # get existing metadata dict, or create it if absent
    metadata["owner"] = ctx.user.identity        # stamp the new record in the database with the owner
    return {"owner": ctx.user.identity}    # filter: this user can only query records where owner matches

@auth.on.threads.read
async def on_thread_read(ctx, value):
    return {"owner": ctx.user.identity}    # filter: only return threads owned by this user
```

Gana el manejador más específico — así `@auth.on.threads.create` tiene prioridad sobre `@auth.on` para la creación de hilos, mientras que el manejador general `@auth.on` cubre todo lo demás.

---

### Lo que has aprendido en esta lección

* **AuthN frente a AuthZ** — la autenticación verifica quién es el usuario; la autorización determina qué puede hacer.
* **`@auth.authenticate`** — un manejador Python del lado del servidor que valida los tokens entrantes y devuelve un dict de usuario con al menos un campo `identity`. LangGraph pone el dict completo a disposición de tus nodos del grafo mediante `config["configurable"]["langgraph_auth_user"]`.
* **Manejadores `@auth.on`** — se ejecutan después de la autenticación y devuelven un dict de filtro que LangGraph aplica de forma genérica sobre la columna `metadata` de cada recurso. El nombre de la clave es tu convención — la marcas al crear y filtras por ella al leer.
* **Especificidad de los manejadores** — `@auth.on.threads.create` tiene prioridad sobre `@auth.on` para esa acción concreta. Gana el manejador más específico.
* **Rutas personalizadas** — `@auth.authenticate` no se ejecuta por defecto en las rutas personalizadas. Se puede habilitar globalmente con `"enable_custom_route_auth": true`, o gestionarlo de forma selectiva dentro del propio manejador usando el parámetro `path`.

---

### Comprueba lo aprendido

**Pregunta:** ¿Qué necesitan las aplicaciones multi-inquilino que el flujo de autenticación con clave de API de LangSmith no proporciona?

**A)** Validación de tokens más rápida

**B)** Aislamiento de datos por usuario

**C)** Una clave de API más fuerte

**D)** Soporte de OAuth

**Respuesta: B** ✅

La clave de API confirma que alguien tiene acceso, pero todos los usuarios comparten la misma vista de los datos. Los sistemas multi-inquilino necesitan saber no solo que alguien tiene acceso, sino quién es y qué datos puede ver.

**Pregunta:** ¿A qué se aplica el dict devuelto por un manejador @auth.on?

**A)** A las cabeceras de la petición

**B)** Al token del usuario

**C)** A la configuración de LangGraph

**D)** A la columna de metadatos del recurso

**Respuesta: D** ✅

LangGraph aplica el dict de filtro devuelto como una consulta clave-valor sobre la columna de metadatos guardada con cada recurso (hilo, ejecución, etc.). Sirve cualquier nombre de clave — es tu convención.

**Pregunta:** ¿Dónde pone LangGraph el usuario autenticado a disposición de tus nodos del grafo?

**A)** En config, bajo configurable y luego langgraph\_auth\_user

**B)** En state.user

**C)** En ctx.user

**D)** No es accesible en los nodos del grafo

**Respuesta: A** ✅

LangGraph guarda el dict completo devuelto por @auth.authenticate bajo la clave langgraph\_auth\_user de la sección configurable de la configuración del nodo. Todos los campos que devuelvas — identity, role, org\_id, tokens — son accesibles ahí.

**Pregunta:** Si están definidos tanto @auth.on como @auth.on.threads.create, ¿cuál se ejecuta al crear un hilo?

**A)** Ambos, en orden

**B)** @auth.on

**C)** @auth.on.threads.create

**D)** Ninguno — entran en conflicto

**Respuesta: C** ✅

Gana el manejador más específico. @auth.on.threads.create tiene prioridad sobre el @auth.on global de respaldo en los eventos de creación de hilos.

**Pregunta:** Por defecto, ¿se ejecuta @auth.authenticate en tus rutas personalizadas?

**A)** Sí, siempre

**B)** No, es opcional mediante configuración

**C)** Solo en rutas POST

**D)** Solo si devuelves identity

**Respuesta: B** ✅

Las rutas personalizadas se saltan @auth.authenticate por defecto. Puedes habilitar la autenticación en ellas globalmente con enable\_custom\_route\_auth en la configuración HTTP de tu langgraph.json, o gestionarla de forma selectiva dentro del manejador de autenticación usando el parámetro path.

---

## Autenticación personalizada

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/QQ0ZQwPXKTx

En la lección anterior aprendiste qué hace `@auth.authenticate` y dónde se sitúa en el flujo de la petición. En esta lección implementarás un manejador que valida tokens de una lista fija en el código.

Al final de esta lección tendrás:  
- Un `auth.py` / `auth.ts` funcional con un manejador `@auth.authenticate`  
- La confirmación de que las peticiones no autenticadas se rechazan y las autenticadas tienen éxito

*(En la lección hay aquí un diagrama interactivo; no se reproduce el dibujo, solo el texto de cada paso.)*

* **Paso 1 de 6:** En tiempo de codificación, ambas partes precargan sus tokens. El servidor tiene VALID\_TOKENS listo — que asocia tokens con usuarios. El cliente tiene su token escrito a mano en el código; en una lección posterior será un JWT real emitido por un proveedor de identidad.
* **Paso 2 de 6:** El cliente envía la petición, adjuntando el token en la cabecera Authorization. La cabecera viaja con cada petición.
* **Paso 3 de 6:** LangGraph activa @auth.authenticate antes de que la petición vaya a ningún otro sitio. El manejador extrae el token de la cabecera.
* **Paso 4 de 6:** El token se busca en VALID\_TOKENS. Si se encuentra, el manejador devuelve {identity: "user1"}. Si falta o no es válido, se devuelve un 401 y el agente nunca se ejecuta.
* **Paso 5 de 6:** Confirmada la autenticación, LangGraph reenvía la petición al grafo del agente. El dict completo del usuario se guarda en la configuración — todos los nodos pueden leerlo.
* **Paso 6 de 6:** El agente procesa la petición y devuelve una respuesta. Se crea el hilo. En esta etapa, Alice y Bob todavía pueden ver los hilos del otro — la autorización llega en la siguiente lección.

---

### Estructura del proyecto

Cada lección de este módulo es un proyecto autónomo que puedes ejecutar con `langgraph dev`:

```text
python/m5/l2/
├── agent/
│   ├── __init__.py
│   └── graph.py        ← simple echo agent
├── auth.py             ← auth handler (deployment-wide)
├── client.py           ← test client (see Step 3)
├── .env                ← empty for this lesson
├── .env.example
├── langgraph.json
└── pyproject.toml
```

Como esta lección usa autenticación personalizada, no hace falta `LANGSMITH_API_KEY`. El manejador `@auth.authenticate` sustituye por completo a la autenticación por clave de LangSmith, así que el archivo `.env` puede dejarse vacío.

---

### Paso 1: El archivo de autenticación

Una petición real a tu despliegue de un usuario con sesión iniciada podría verse así:

```text
POST /threads
Host: my-deployment.langgraph.app
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
```

Esta petición llega a tu manejador de autenticación. Tu manejador usará la cabecera `Authorization`. Eso resulta algo confuso — el nombre es engañoso; la cabecera data de HTTP/1.0 (1996) y en realidad transporta credenciales de autenticación, no datos de autorización. El token `Bearer` podría ser un JSON Web Token (JWT) emitido por tu proveedor de autenticación. En nuestro ejemplo es una simple cadena `"alice-token"`. Tu manejador lo recibe como valor `authorization` y lo verifica.

Examina el archivo de autenticación en la raíz de tu proyecto.

```python
# python/m5/l2/auth.py
from langgraph_sdk import Auth

# Stand-in for a real user database. Do not use hardcoded tokens in production.
VALID_TOKENS = {
    "alice-token": {"id": "user1", "name": "Alice"},
    "bob-token":   {"id": "user2", "name": "Bob"},
}

auth = Auth()

@auth.authenticate
async def get_current_user(authorization: str | None) -> Auth.types.MinimalUserDict:
    """Validate the bearer token and return the authenticated user."""
    if not authorization:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Missing token")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or token not in VALID_TOKENS:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Invalid token")
    user_data = VALID_TOKENS[token]
    return {
        "identity": user_data["id"],
    }
```

El manejador recibe la cabecera `Authorization` en bruto. Separa el esquema `Bearer`, busca el token y devuelve un `MinimalUserDict` (un dict con al menos un campo `identity`) o lanza un 401.

> Este ejemplo usa la cabecera 'Authorization'. El manejador también puede pedir otra información de la petición — `headers`, `path`, `method`, `query_params`, etc. Consulta [Supported Parameters](https://docs.langchain.com/langsmith/auth#supported-parameters) en la documentación de autenticación de LangSmith para la lista completa.

> **Qué ocurre en cada camino**
>
> Si el manejador **lanza** `Auth.exceptions.HTTPException(status_code=401)`, LangGraph devuelve ese estado al cliente inmediatamente. La petición nunca llega a tu agente — no se crean hilos ni se encolan ejecuciones.
>
> Si el manejador **devuelve** un `MinimalUserDict`, la petición continúa. LangGraph guarda el dict en `config["configurable"]["langgraph_auth_user"]` para que tus nodos del grafo puedan acceder a él.

*(La versión original incluye aquí una nota específica de TypeScript sobre `permissions: []`; se omite porque este material es solo Python.)*

---

### Paso 2: Registrar el manejador

Indica a LangGraph dónde encontrar tu manejador de autenticación añadiendo una sección `auth` a `langgraph.json`:

```json
{
  "dependencies": ["."],
  "graphs": {
    "agent": "./agent/graph.py:graph"
  },
  "auth": {
    "path": "./auth.py:auth"
  },
  "env": ".env"
}
```

El valor de `path` es `archivo:objeto` — la ruta del archivo fuente relativa a `langgraph.json`, dos puntos y el nombre de la instancia `Auth` dentro de él. LangGraph lo conecta en el siguiente arranque del servidor.

> **Acceso desde LangGraph Studio**
>
> Por defecto, LangGraph Studio sigue pudiendo acceder a tu agente incluso con la autenticación personalizada habilitada — útil durante el desarrollo. Cuando estés listo para producción, añade `"disable_studio_auth": true` al bloque `auth` de `langgraph.json` para cerrar esa puerta.

---

### Paso 3: Probar tu autenticación

Inicia el servidor:

```bash
cd python/m5/l2
uv run langgraph dev --no-browser
```

> **Avisos de LangSmith en la salida del servidor**
>
> En esta lección ejecutamos intencionadamente sin `LANGSMITH_API_KEY` para demostrar que la autenticación personalizada funciona de forma independiente del sistema de claves de LangSmith. Puede que veas avisos en la salida de `langgraph dev` como:
>
> `Failed to POST https://api.smith.langchain.com/runs/multipart — 403 Forbidden`
>
> Proceden del propio servidor `langgraph dev` intentando enviar trazas y metadatos a LangSmith en segundo plano. No están relacionados con tu manejador `@auth.authenticate` y no afectan a la lección. Tu autenticación personalizada funciona correctamente cuando ves las respuestas 401 y 200 en la salida del cliente.

Este es el código del cliente que ejecutarás desde la raíz del proyecto:

```python
# python/m5/l2/client.py
import asyncio
from langgraph_sdk import get_client

URL = "http://localhost:2024"

async def main():
    # Unknown token — not in VALID_TOKENS, should be blocked
    hacker = get_client(url=URL, headers={"Authorization": "Bearer hacker-token"})
    try:
        await hacker.threads.create()
        print("❌ Should have been blocked!")
    except Exception as e:
        print(f"✅ Unknown token correctly blocked: {e}")

    # Valid token (Alice)
    alice = get_client(url=URL, headers={"Authorization": "Bearer alice-token"})
    thread = await alice.threads.create()
    print(f"✅ Alice created thread: {thread['thread_id']}")

    result = await alice.runs.wait(
        thread["thread_id"], "agent",
        input={"messages": [{"role": "user", "content": "Hello from Alice!"}]},
    )
    print(f"✅ Response: {result['messages'][-1]['content']}")

    # Valid token (Bob)
    bob = get_client(url=URL, headers={"Authorization": "Bearer bob-token"})
    thread = await bob.threads.create()
    print(f"✅ Bob created thread: {thread['thread_id']}")

    # Bob can see Alice's thread! No @auth.on means no isolation
    bob_view = await bob.threads.search()
    print(f"⚠️  Bob can see {len(bob_view)} thread(s) — including Alice's.")
    print("   Authentication confirmed who Bob is, but didn't scope what he sees.")
    print("   m5.3 fixes this with @auth.on.")

asyncio.run(main())
```

Ejecútalo en una segunda terminal:

```bash
uv run client.py
```

Salida esperada:

```Unknown
✅ Alice created thread: 019dc202-057f-7f72-9af3-0b3699c52fe9
✅ Response: [user1] Hello from Alice!
✅ Bob created thread: 019dc202-088c-72a2-b2ab-2334a5003036
⚠️  Bob can see 2 thread(s) — including Alice's.
   Authentication confirmed who Bob is, but didn't scope what he sees.
   m5.3 fixes this with @auth.on.
```
```

El último bloque es el remate: la autenticación confirma la identidad pero no hace nada respecto a lo que cada usuario puede ver. Añadir ese aislamiento es trabajo de `@auth.on`, que añadirás en la siguiente lección.

---

## Acceder al usuario en tus nodos del grafo

El objeto devuelto por `@auth.authenticate` está disponible para cada nodo mediante la configuración. Ya lo has visto funcionar — la respuesta `[user1] Hello from Alice!` salió del grafo:

```python
## python/m5/l2/agent/graph.py
from langchain_core.runnables import RunnableConfig

def chat(state: MessagesState, config: RunnableConfig) -> dict:
    user = config["configurable"].get("langgraph_auth_user", {})
    identity = user.get("identity", "unknown")
    last = state["messages"][-1].content
    return {"messages": [AIMessage(content=f"[{identity}] {last}")]}
```

El prefijo `[user1]` de la respuesta es `identity` leída directamente de la configuración — prueba de que el usuario autenticado fluye hacia el grafo en cada petición. Puedes incluir los campos que quieras además de `identity`. En lecciones posteriores añadirás aquí `permissions` y `role`, y tus nodos del grafo los usarán para personalizar las respuestas.

### Alternativa: leer el usuario desde `runtime` (solo Python)

Un nodo de Python también puede recibir un objeto `Runtime` en lugar de `config`. El mismo usuario autenticado está disponible mediante `runtime.server_info.user`:

```python
from langgraph.runtime import Runtime

def chat(state: MessagesState, runtime: Runtime) -> dict:
    user = runtime.server_info.user if runtime.server_info else None
    identity = user.identity if user else "unknown"
    last = state["messages"][-1].content
    return {"messages": [AIMessage(content=f"[{identity}] {last}")]}
```

Mismos datos, con acceso por atributo en lugar de por diccionario. `runtime.server_info` es `None` cuando se ejecuta fuera de un despliegue de LangSmith (p. ej., `graph.invoke(...)` en un script), así que compruébalo antes de leer.

Ambos patrones están soportados en Python. La forma con config existe desde hace más tiempo y funciona en cualquier firma de nodo; la forma con runtime es más reciente y se lee de forma más natural si ya usas `Runtime` para otras cosas (como el Store). El SDK de TypeScript aún no expone un equivalente de `Runtime.server_info` — lee de `config.configurable.langgraph_auth_user`.

---

## Tarea para casa

Aquí tienes un ejercicio opcional para probar. Con o sin ayuda de un agente de código, copia el laboratorio existente y añade dos mejoras:

1. Una idea clave de esta lección es que el contenido del diccionario devuelto por la rutina con el decorador `@auth.authenticate` lo determinas tú — salvo el campo obligatorio `identity`. Así que añade a la estructura un `name` y un `role` con valor `"student"`.
2. El contenido del valor devuelto está disponible en un grafo, como se muestra en `graph.py`. Actualiza ese grafo para que imprima el contenido de la estructura.

Haz tu trabajo en el directorio `./hw`. Hay un ejemplo resuelto en el directorio `./hw_answers`.

---

## Lo que has aprendido en esta lección

* Cómo sustituir la autenticación por defecto por tu propia autenticación personalizada.
* **`@auth.authenticate`** — valida la cabecera `Authorization`, extrae el token bearer y devuelve un `MinimalUserDict`. Un token no válido o ausente lanza un 401 y el agente nunca se ejecuta.
* **Registrar el manejador** — añade una clave `auth.path` a `langgraph.json` que apunte a `archivo:instancia_Auth`. El nombre de la función no importa, solo el decorador.
* **Acceso desde Studio** — Studio sigue abierto por defecto incluso con autenticación personalizada. Usa `disable_studio_auth: true` para cerrarlo.
* **Usuario en los nodos del grafo** — el dict devuelto está disponible en `config["configurable"]["langgraph_auth_user"]` en cada nodo del grafo.

---

## Comprueba lo aprendido

**Pregunta:** ¿Qué cabecera HTTP inspecciona @auth.authenticate?

**A)** Content-Type

**B)** X-LangSmith-Token

**C)** User-Agent

**D)** Authorization

**Respuesta: D** ✅

A pesar del nombre, la cabecera Authorization es donde los clientes HTTP envían las credenciales de autenticación. LangGraph inyecta su valor como argumento authorization del manejador. El formato estándar es: Authorization: Bearer token-value.

**Pregunta:** ¿Qué ocurre cuando el manejador lanza una HTTPException con estado 401?

**A)** Se devuelve un 401 al cliente y el agente nunca se ejecuta

**B)** La petición continúa con una identidad anónima

**C)** LangGraph reintenta con la LANGSMITH\_API\_KEY

**D)** El token se guarda y se reintenta más tarde

**Respuesta: A** ✅

Lanzar una HTTPException termina inmediatamente el flujo de la petición. LangGraph devuelve el código de estado al cliente y el grafo del agente nunca se ejecuta — no se crean hilos ni ejecuciones.

**Pregunta:** ¿Qué debe incluir como mínimo el dict devuelto por @auth.authenticate?

**A)** name y email

**B)** role y permissions

**C)** identity

**D)** token y expiry

**Respuesta: C** ✅

El mínimo obligatorio es el campo identity. En Python este tipo es MinimalUserDict; en TypeScript es BaseAuthReturn — ambos exigen identity (y TypeScript además exige permissions: []). Todos los demás campos, como name y role, son opcionales. LangGraph usa identity para garantizar que ctx.user.identity esté siempre disponible en los manejadores @auth.on.

**Pregunta:** ¿Cómo le indicas a LangGraph qué manejador de autenticación usar?

**A)** Importándolo en graph.py

**B)** Añadiendo una clave auth path a langgraph.json

**C)** Llamando authenticate a la función

**D)** Definiendo una variable de entorno AUTH\_PATH

**Respuesta: B** ✅

La clave auth.path de langgraph.json apunta a LangGraph hacia el archivo y la instancia Auth — por ejemplo ./agent/auth.py:auth. LangGraph lo conecta al arrancar el servidor. El nombre de la función no importa, solo el decorador @auth.authenticate.

**Pregunta:** Tras la autenticación, ¿puede Alice ver los hilos que creó Bob?

**A)** No, @auth.authenticate aísla a los usuarios automáticamente

**B)** Sí, pero solo los hilos de las últimas 24 horas

**C)** No, LangGraph aísla por identidad por defecto

**D)** Sí, hasta que añadas manejadores @auth.on en la siguiente lección

**Respuesta: D** ✅

@auth.authenticate solo confirma quién es el usuario — no restringe lo que puede ver. El aislamiento a nivel de recurso requiere manejadores @auth.on que marquen cada recurso con su propietario y filtren por ese propietario al leer. Ese es el trabajo de la siguiente lección.

---

## Autorización

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/bx3HDwbpIEe

En la lección anterior añadiste `@auth.authenticate`, que confirma quién es cada usuario. Pero la autenticación por sí sola no restringe lo que los usuarios pueden ver — Alice y Bob todavía pueden leer los hilos del otro. En esta lección añadirás autorización: manejadores `@auth.on` que marcan cada recurso con su propietario al crearlo y filtran por ese propietario en cada lectura.

Al final de esta lección, cada usuario tendrá conversaciones completamente privadas — los hilos creados por Alice serán invisibles para Bob, y viceversa.

**Crear un hilo — la propiedad se marca en el momento de escribir**

*(En la lección hay aquí un diagrama interactivo; no se reproduce el dibujo, solo el texto de cada paso.)*

* **Paso 1 de 5:** Alice envía una petición para crear un hilo con su token bearer.
* **Paso 2 de 5:** @auth.authenticate se activa primero y confirma que el usuario es Alice. Después se activa @auth.on y marca los metadatos del hilo con owner: "Alice" antes de escribirlo.
* **Paso 3 de 5:** El Agent Server escribe el hilo en la base de datos de recursos, incluidos los metadatos que registran a Alice como propietaria.
* **Paso 4 de 5:** La base de datos de recursos confirma que el hilo está almacenado.
* **Paso 5 de 5:** Se devuelve el ID del hilo a Alice. Los metadatos de propietario ya están persistidos — se usarán para filtrar las lecturas.

**Leer un hilo — el filtro hace invisible el hilo de Alice para Bob**

*(En la lección hay aquí un diagrama interactivo; no se reproduce el dibujo, solo el texto de cada paso.)*

* **Paso 1 de 5:** Bob envía una petición para obtener el hilo de Alice usando su propio token bearer.
* **Paso 2 de 5:** @auth.authenticate confirma que el usuario es Bob. @auth.on devuelve el filtro {owner: "Bob"} — que se aplica automáticamente a la consulta a la base de datos de recursos.
* **Paso 3 de 5:** El Agent Server consulta la base de datos de recursos con el filtro aplicado: solo se devuelven los hilos cuyo metadata.owner es igual a "Bob".
* **Paso 4 de 5:** El hilo de Alice tiene owner: "Alice" en sus metadatos. No cumple el filtro, así que no se devuelve ningún registro.
* **Paso 5 de 5:** El Agent Server devuelve 404 — no 403. Desde la perspectiva del servidor, no hay ningún hilo coincidente del que prohibir el acceso a Bob.

---

### Cómo funciona @auth.on

Toda operación de la API que toca un recurso — `threads.create()`, `threads.get()`, `threads.search()`, `runs.create()`, etc. — pasa por `@auth.on`. Se activa después de que `@auth.authenticate` confirme quién es el usuario y antes de que se produzca la lectura o escritura en la base de datos de recursos:

1. Llega la petición
2. `@auth.authenticate` — ¿quién es?
3. `@auth.on` — ¿qué puede hacer con este recurso?
4. Se ejecuta la operación en la base de datos de recursos (con metadatos marcados en las escrituras, o con un filtro aplicado en las lecturas)

El manejador recibe dos argumentos:

* **`ctx`** (`AuthContext`) — tres atributos:
  * `ctx.user` — un objeto construido a partir del dict que devolviste en `@auth.authenticate`. Cada clave se convierte en un atributo: `ctx.user.identity` siempre está presente; `ctx.user.name` o `ctx.user.role` están disponibles si los incluiste.
  * `ctx.resource` — cadena que identifica el tipo de recurso: `"threads"`, `"runs"`, `"assistants"`, etc.
  * `ctx.action` — cadena que identifica la operación: `"create"`, `"read"`, `"update"`, `"delete"`, `"search"` o `"create_run"`. Consulta [Supported actions and types](https://docs.langchain.com/langsmith/auth#supported-actions-and-types) para la lista completa de combinaciones válidas de recurso/acción.
* **`value`** (`dict`) — la carga útil real de la petición para la operación. Su forma depende por completo del recurso y la acción. Definiciones de tipos completas: [Python `types.py`](https://github.com/langchain-ai/langgraph/blob/main/libs/sdk-py/langgraph_sdk/auth/types.py) · [TypeScript `types.ts`](https://github.com/langchain-ai/langgraphjs/blob/main/libs/sdk/src/auth/types.ts).

Por ejemplo, en `threads.create`, `value` tiene este aspecto:

```python
{
    "thread_id": UUID("99b045bc-..."),
    "metadata": {},
    "if_exists": "raise"
}
```

Puedes leer cualquier campo. El único campo pensado para escribirse es `value.metadata` — lo que pongas ahí se persiste con el recurso en las escrituras.

El manejador siempre devuelve un dict de filtro, pero su efecto difiere según la operación:  
1. **En escrituras**: lo que hace el trabajo es mutar `value.metadata` — la propiedad se marca en el recurso antes de almacenarlo. El filtro devuelto delimita lo accesible tras la escritura.  
2. **En lecturas**: lo que hace el trabajo es el filtro devuelto — LangGraph lo aplica como consulta clave-valor sobre la columna `metadata`, de modo que los usuarios solo ven los registros coincidentes. Mutar `value.metadata` no tiene efecto porque no se almacena nada.

---

### Estructura del proyecto

Esta lección tiene tres directorios de laboratorio:

```text
python/m5/
├── l3a/                    ← Lab 1: broad handler, Alice and Bob
│   ├── agent/
│   │   ├── __init__.py
│   │   └── graph.py        ← same echo agent as the previous lesson
│   ├── auth.py
│   ├── client.py
│   ├── .env                ← not required for this lesson
│   ├── .env.example
│   ├── langgraph.json
│   └── pyproject.toml
├── l3b/                    ← Lab 2: per-resource rules
└── l3c/                    ← Lab 3: store authorization
```

---

### Laboratorio 3a: Conversaciones privadas

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/81QkpJTL9FA

El manejador amplio `@auth.on`, añadido debajo de `@auth.authenticate`:

```python
# python/m5/l3a/auth.py
@auth.on
async def add_owner(ctx: Auth.types.AuthContext, value: dict):
    filters = {"owner": ctx.user.identity}
    metadata = value.setdefault("metadata", {})
    metadata.update(filters)  # written to metadata on write/create actions
    return filters
```

Un único `@auth.on` amplio se aplica a todos los recursos y acciones. Marca `"owner": <identity>` en `metadata` y devuelve ese mismo dict como filtro. En las escrituras (create / update) el framework persiste los metadatos marcados con el recurso; en lecturas / búsquedas la escritura de metadatos no tiene efecto (la forma de `value` no incluye `metadata`) y el filtro devuelto delimita la consulta.

*(La versión original incluye aquí una nota específica de TypeScript sobre `.on()` sin argumentos; se omite porque este material es solo Python.)*

Inicia el servidor:

```bash
cd python/m5/l3a
uv run langgraph dev --no-browser
```

> **Empezar de cero**
>
> El servidor guarda el estado en un directorio `.langgraph_api`. Si ejecutas el cliente varias veces, los recuentos de hilos se acumularán. Para reiniciar:
>
> ```bash
rm -rf .langgraph_api && uv run langgraph dev --no-browser
```

Las operaciones relevantes del cliente:

```python
## python/m5/l3a/client.py
alice_thread = await alice.threads.create()                  # owner=user1 stamped on create
await bob.threads.get(alice_thread["thread_id"])             # raises 404 — filter excludes Alice's thread
await alice.threads.search()                                 # returns 1 (her thread)
await bob.threads.search()                                   # returns 0 (none owned by Bob)
```

Ejecuta el cliente en una segunda terminal:

```bash
cd python/m5/l3a
uv run python client.py
```

Salida esperada:

```
✅ Alice created thread: 019dc647-e8b8-7751-8689-4f2faae4347b
✅ Bob correctly blocked: 404 — Thread with ID 019dc647-... not found
✅ Alice sees 1 thread(s)
✅ Bob sees 0 thread(s)
```

> **¿Por qué Bob recibe un 404 y no un 403?**
>
> Cuando se aplica a la consulta el filtro `{owner: "user2"}`, el hilo de Alice simplemente no aparece en los resultados. Desde la perspectiva del servidor no hay nada que denegar — el hilo no existe para Bob. Es intencionado: un 403 confirmaría que el recurso existe, lo que filtra información. Un 404 no revela nada.

### Ver los manejadores en acción

Añade llamadas a `print` dentro de los manejadores para observar el flujo de autenticación en tiempo de ejecución:

```python
## python/m5/l3a/auth.py
@auth.authenticate
async def get_current_user(authorization: str | None):
    ...
    print(f"🔓 authenticate → identity={user['id']}", flush=True)
    return {"identity": user["id"]}

@auth.on
async def add_owner(ctx, value):
    filters = {"owner": ctx.user.identity}
    metadata = value.setdefault("metadata", {})
    metadata.update(filters)
    print(f"🔐 on → resource={ctx.resource} action={ctx.action}", flush=True)
    return filters
```

TypeScript: misma idea — `console.log(...)` dentro de los manejadores en `auth.ts`.

Adónde va la salida:

* `langgraph dev` / `pnpm dev` — la terminal del servidor, intercalada con las líneas de las peticiones HTTP.
* Despliegue en LangGraph Platform — la pestaña **Logs** de tu despliegue en LangSmith. La autenticación se ejecuta antes de la traza del grafo, así que aparece en **Logs**, no en **Traces**.

No registres tokens en bruto ni cabeceras `Authorization` completas en un almacén de logs alojado — registra la identidad *después* de validar.

---

## Laboratorio 3b: Manejadores acotados

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/MedkKF2Lf6I

Los manejadores acotados (`@auth.on.threads.create`, `@auth.on.assistants`, etc.) te dan dos cosas frente al manejador amplio:

1. **Un `value` tipado** — `Auth.types.on.threads.create.value` indica al IDE/verificador de tipos los campos exactos disponibles para ese recurso + acción. El `value: dict` del manejador amplio es opaco.
2. **Reglas por recurso** — un manejador por recurso, con variantes específicas por acción cuando las necesites. El manejador amplio puede hacerlo con ramas `if ctx.resource == ...`, pero acotar hace explícita la intención.

Tres manejadores acotados de hilos (mismo aislamiento por usuario que en l3a, ahora con `value` tipado) más un manejador de asistentes que deniega todo acceso — una regla distinta para un recurso distinto:

```python
## python/m5/l3b/auth.py
@auth.on.threads.create
async def on_thread_create(
    ctx: Auth.types.AuthContext,
    value: Auth.types.on.threads.create.value,
):
    metadata = value.setdefault("metadata", {})
    metadata["owner"] = ctx.user.identity  # stamp owner on the new thread
    return {"owner": ctx.user.identity}

## Read does not write metadata — the thread already exists. We just return
## the filter that scopes the lookup to threads owned by this user.
@auth.on.threads.read
async def on_thread_read(
    ctx: Auth.types.AuthContext,
    value: Auth.types.on.threads.read.value,
):
    return {"owner": ctx.user.identity}

@auth.on.threads.search
async def on_thread_search(
    ctx: Auth.types.AuthContext,
    value: Auth.types.on.threads.search.value,
):
    return {"owner": ctx.user.identity}

## Different rule for a different resource: deny all access to assistants.
@auth.on.assistants
async def on_assistants(ctx: Auth.types.AuthContext, value: dict):
    raise Auth.exceptions.HTTPException(
        status_code=403,
        detail="Assistants cannot be modified by users.",
    )
```

El manejador de creación marca la propiedad igual que el manejador amplio de l3a, pero en Python el parámetro `value` tipado permite a tu IDE comprobar los nombres de campo. Los manejadores de lectura y búsqueda solo necesitan devolver un filtro — no hay nada que escribir porque el recurso ya existe.

El manejador de asistentes muestra el otro eje: cada recurso puede tener su propia regla. Aquí denegamos todo.

> **Gana el manejador más específico**
>
> Si están definidos tanto `@auth.on` como `@auth.on.threads.create`, el manejador acotado se ejecuta para la creación de hilos y el amplio cubre todo lo demás. Puedes mezclar manejadores amplios y acotados en el mismo `auth.py`.

Inicia el servidor:

```bash
cd python/m5/l3b
uv run langgraph dev --no-browser
```

Las operaciones sobre hilos se comportan igual que en l3a; la parte nueva ejercita la regla de asistentes:

```python
## python/m5/l3b/client.py
alice_thread = await alice.threads.create()                  # owner=user1 stamped on create
await bob.threads.get(alice_thread["thread_id"])             # raises 404 — filter excludes Alice's thread
await alice.threads.search()                                 # returns 1 (her thread)
await bob.threads.search()                                   # returns 0 (none owned by Bob)
await alice.assistants.create("agent")                       # raises 403 — @auth.on.assistants denies it
```

Ejecuta el cliente:

```bash
cd python/m5/l3b
uv run python client.py
```

Salida esperada:

```
✅ Alice created thread: 019dc647-...
✅ Bob correctly blocked from Alice's thread: 404 — Thread with ID 019dc647-... not found
✅ Alice sees 1 thread(s)
✅ Bob sees 0 thread(s)
✅ Alice correctly denied assistant creation: 403 — Assistants cannot be modified by users.
```

### Ver los manejadores acotados en acción

La misma técnica que en el laboratorio 3a — añade `print` a cada manejador acotado para confirmar el enrutamiento por recurso:

```python
## python/m5/l3b/auth.py
@auth.on.threads.create
async def on_thread_create(ctx, value):
    metadata = value.setdefault("metadata", {})
    metadata["owner"] = ctx.user.identity
    print(f"📝 threads.create → owner={ctx.user.identity}", flush=True)
    return {"owner": ctx.user.identity}

@auth.on.threads.read
async def on_thread_read(ctx, value):
    print(f"🔍 threads.read   → filter owner={ctx.user.identity}", flush=True)
    return {"owner": ctx.user.identity}

@auth.on.threads.search
async def on_thread_search(ctx, value):
    print(f"🔎 threads.search → filter owner={ctx.user.identity}", flush=True)
    return {"owner": ctx.user.identity}

@auth.on.assistants
async def on_assistants(ctx, value):
    print(f"⛔ assistants     → DENY {ctx.user.identity}", flush=True)
    raise Auth.exceptions.HTTPException(status_code=403, detail="...")
```

Verás exactamente qué manejador se ejecuta en cada petición. La salida va al mismo sitio que en 3a (terminal del servidor en desarrollo, pestaña **Logs** en un despliegue).

---

## Laboratorio 3c: Autorización del Store

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/fp74sZIRmPW

El store es un almacén clave-valor integrado en LangGraph. Los elementos se direccionan mediante una tupla `namespace` que controlas tú. A diferencia de los hilos, LangGraph no aplica automáticamente un dict de filtro devuelto a las consultas del store — no hay un mecanismo de acotación integrado. El manejador recibe el contexto completo de la petición y puede permitir o bloquear el acceso como elija. En este ejemplo comprueba el namespace y lanza una excepción si el llamante no es su propietario.

```python
## python/m5/l3c/auth.py
@auth.on.store()
async def on_store(ctx: Auth.types.AuthContext, value: dict):
    if ctx.user.identity == "admin":
        return
    namespace: tuple = value["namespace"]
    assert namespace[0] == ctx.user.identity, "Not authorized"
```

El manejador no devuelve nada — `return` (o `return undefined`) significa permitir; lanzar una excepción bloquea la petición. En Python, `assert` lanza un `AssertionError` que LangGraph convierte en un 403; en TypeScript se lanza directamente una `HTTPException`. El administrador (admin) se salta la comprobación por completo y puede acceder a cualquier namespace.

Por convención (usada aquí y en la documentación de LangSmith), la identidad del llamante es el primer elemento del namespace: `["user1", "notes"]` para Alice, `["user2", "notes"]` para Bob. El manejador solo comprueba ese primer elemento — el código de aplicación en el resto de lugares tiene que seguir la misma convención para que la comprobación tenga sentido.

> **El Store usa assert, no un dict de filtro**
>
> En hilos y ejecuciones, LangGraph aplica automáticamente el dict de filtro devuelto como restricción de la consulta. Para el store no existe tal mecanismo — la tupla de namespace es el límite de acceso natural. La tarea del manejador es permitir o bloquear el acceso directamente, no acotar una consulta.

Inicia el servidor:

```bash
cd python/m5/l3c
uv run langgraph dev --no-browser
```

Las operaciones relevantes del cliente — el namespace de cada usuario empieza por su identidad:

```python
## python/m5/l3c/client.py
await alice.store.put_item(["user1", "notes"], key="note1", value={"content": "Alice's private note"})
await bob.store.get_item(["user1", "notes"], key="note1")    # raises — namespace[0] != Bob's identity
await alice.store.get_item(["user1", "notes"], key="note1")  # OK
await admin.store.get_item(["user1", "notes"], key="note1")  # OK — admin bypass
```

Ejecuta el cliente:

```bash
cd python/m5/l3c
uv run python client.py
```

Salida esperada:

```
✅ Alice stored a note
✅ Bob correctly blocked: ...
✅ Alice reads her note: Alice's private note
✅ Bob stored a note
✅ Admin reads Alice's note: Alice's private note
✅ Admin reads Bob's note: Bob's private note
```

---

## Lo que has aprendido en esta lección

* **`@auth.on`** — se ejecuta tras la autenticación en cada acceso a un recurso. Marca `metadata` en las escrituras y devuelve un dict de filtro en las lecturas. Un único manejador amplio cubre todos los recursos y acciones.
* **`ctx.user.identity`** — el identificador único devuelto por `@auth.authenticate`. Es el ancla que une los recursos con su propietario.
* **Aplicación del filtro** — el dict devuelto se aplica como consulta clave-valor genérica sobre la columna `metadata`. Los usuarios solo ven los registros que cumplen el filtro.
* **Manejadores acotados** — `@auth.on.threads.create` y `@auth.on.threads.read` dan control por acción y dicts `value` tipados. Gana el manejador más específico.

---

## Comprueba lo aprendido

**Pregunta:** ¿Qué dos cosas hace un manejador @auth.on?

**A)** Marca metadatos en el recurso y devuelve un dict de filtro

**B)** Valida el token y devuelve el usuario

**C)** Lanza un 401 y registra la petición

**D)** Lee la base de datos y devuelve todos los recursos

**Respuesta: A** ✅

@auth.on marca metadatos en los recursos que se escriben, de modo que la propiedad persiste en la base de datos de recursos, y devuelve un dict de filtro que LangGraph aplica para acotar las lecturas posteriores al usuario actual.

**Pregunta:** ¿Por qué Bob recibe un 404 al intentar leer el hilo de Alice?

**A)** LangGraph tiene un error en su gestión del 403

**B)** Alice borró el hilo antes de que Bob lo leyera

**C)** El filtro hace invisible el hilo para Bob — desde su perspectiva no existe

**D)** Bob no tiene un token válido

**Respuesta: C** ✅

Se aplica a la consulta el filtro {owner: bob}. El hilo de Alice tiene owner: alice en sus metadatos, así que no coincide y no se devuelve. Desde la perspectiva del servidor no hay nada que prohibir — el hilo simplemente no existe para Bob. Esto también evita revelar que el recurso existe.

**Pregunta:** ¿Qué contiene ctx.user.identity dentro de un manejador @auth.on?

**A)** El token bearer en bruto

**B)** La dirección de correo del usuario

**C)** La clave de API de LangSmith

**D)** El identificador único devuelto por @auth.authenticate

**Respuesta: D** ✅

ctx.user.identity es el campo identity del dict devuelto por @auth.authenticate. Está garantizado que existe porque identity es el único campo obligatorio de Auth.types.MinimalUserDict.

**Pregunta:** Si están definidos tanto @auth.on como @auth.on.threads.create, ¿qué manejador se ejecuta al crear un hilo?

**A)** Ambos, en orden del más amplio al más específico

**B)** @auth.on.threads.create

**C)** @auth.on

**D)** Ninguno — entran en conflicto y ambos se omiten

**Respuesta: B** ✅

Gana el manejador más específico. @auth.on.threads.create tiene prioridad sobre el @auth.on global para ese recurso y acción exactos. @auth.on sigue cubriendo todo lo demás.

**Pregunta:** Para bloquear todo acceso al recurso assistants, ¿qué debería hacer tu manejador @auth.on.assistants?

**A)** Lanzar una HTTPException con estado 403

**B)** Devolver un dict vacío

**C)** Devolver None

**D)** Eliminar la instancia Auth

**Respuesta: A** ✅

Lanzar Auth.exceptions.HTTPException con status\_code=403 termina inmediatamente la petición con una respuesta Forbidden. Devolver un dict vacío o None permitiría que la petición continuara.

**Pregunta:** En la siguiente lección, cuando pases a la autenticación basada en JWT, ¿qué hay que cambiar en auth.py?

**A)** Solo @auth.on — @auth.authenticate se queda igual

**B)** Hay que reescribir ambos manejadores

**C)** Solo @auth.authenticate — @auth.on se queda igual

**D)** Hay que eliminar la ruta auth de langgraph.json

**Respuesta: C** ✅

La lógica de autorización de @auth.on solo se fija en ctx.user.identity, que proporciona @auth.authenticate sea cual sea la forma de validar el token. Solo cambia @auth.authenticate cuando pasas de tokens fijos en el código a JWT reales.

---

## Conectar un proveedor de autenticación

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/8TgMwkcjYza

En m5.2 y m5.3 construiste un sistema de autenticación funcional con tokens fijos en el código. Los manejadores de autorización `@auth.on` daban a cada usuario conversaciones privadas. Lo que aún falta es una forma segura de gestionar identidades de usuario reales — los tokens fijos sirven para aprender la mecánica, pero no para producción.

En esta lección sustituirás el dict `VALID_TOKENS` por cuentas de usuario reales. Tu manejador `@auth.authenticate` llamará a un proveedor de autenticación para validar tokens JWT en lugar de buscar en un dict local. Los manejadores de autorización `@auth.on` no cambian.

---

Al final de esta lección tu despliegue tendrá:  
- Cuentas de usuario reales gestionadas por un proveedor de autenticación  
- Validación segura de JWT en cada petición  
- El mismo aislamiento de recursos por usuario de m5.3

---

### Cómo funciona el flujo de autenticación

En el enfoque de tokens fijos, tu servidor era la única pieza del puzle. Con un proveedor de identidad real intervienen tres componentes:

1. **Aplicación cliente** — tu interfaz web o móvil. Recoge las credenciales y las intercambia por un JWT del proveedor de autenticación.
2. **Proveedor de autenticación** — gestiona las cuentas de usuario, se encarga del inicio de sesión y emite JWT firmados.
3. **Agent Server** — tu aplicación LangGraph. Valida los JWT llamando al proveedor de autenticación y luego aplica el control de acceso `@auth.on` como antes.

*(En la lección hay aquí un diagrama interactivo; no se reproduce el dibujo, solo el texto de cada paso.)*

* **Paso 1 de 8:** El usuario inicia sesión a través de la aplicación cliente. Las credenciales se envían al proveedor de autenticación, no a tu servidor de agentes.
* **Paso 2 de 8:** El proveedor de autenticación valida las credenciales y devuelve al cliente un JWT firmado.
* **Paso 3 de 8:** El cliente adjunta el JWT como token Bearer y envía la petición a tu servidor de agentes.
* **Paso 4 de 8:** Se activa @auth.authenticate. Extrae el token de la cabecera Authorization y llama al endpoint de usuario del proveedor de autenticación.
* **Paso 5 de 8:** El servidor de agentes llama al proveedor de autenticación con el token del usuario y la clave Secret. Es el paso de validación de servidor a servidor.
* **Paso 6 de 8:** El proveedor de autenticación confirma que el token es válido y devuelve el perfil del usuario — incluido el ID de usuario, que pasa a ser ctx.user.identity.
* **Paso 7 de 8:** A continuación se activa @auth.on. Usa ctx.user.identity para marcar la propiedad en las escrituras y filtrar las lecturas — exactamente como en m5.3.
* **Paso 8 de 8:** Con la identidad verificada y el control de acceso aplicado, el servidor de agentes procesa la petición y devuelve la respuesta.

El JWT viaja del proveedor de autenticación al cliente y luego al servidor de agentes en cada petición. Tu servidor de agentes nunca almacena credenciales — solo valida tokens.

<details>
<summary>Contexto sobre JWT</summary>

El token que emite Supabase es un **JSON Web Token (JWT)** — tres segmentos base64-url separados por puntos: una cabecera, una carga útil (payload) y una firma. El payload lleva afirmaciones (claims) sobre el usuario (identidad, correo, caducidad) y la firma permite a quien verifica confirmar que el token fue emitido por Supabase y no ha sido manipulado.

Nuestro `@auth.authenticate` no verifica la firma en local. Llama al endpoint `/auth/v1/user` de Supabase en cada petición para validar el token. Esto cuesta un viaje de ida y vuelta por la red, pero da **revocación**: deshabilitar a un usuario o revocar una sesión en Supabase surte efecto en la siguiente petición a tu despliegue.

La alternativa es la verificación local de la firma usando el JWKS de Supabase. Evita el viaje de ida y vuelta, pero no puede detectar tokens revocados hasta que caducan por sí solos. Esta lección usa el enfoque del viaje de ida y vuelta.

</details>

### El cliente

El cliente que ejecutarás más adelante en la lección se corresponde directamente con el diagrama — los comentarios indican a qué paso corresponde cada línea:

```python
# python/m5/l4/client.py
import asyncio
import os
import httpx
from dotenv import load_dotenv
from langgraph_sdk import get_client

load_dotenv()

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_PUBLISHABLE_KEY = os.environ["SUPABASE_PUBLISHABLE_KEY"]
URL = "http://127.0.0.1:2024"

EMAIL1 = "alice+test@example.com"
EMAIL2 = "bob+test@example.com"
PASSWORD = "supersecret123"


async def login(email: str, pw: str) -> str:
    # Steps 1-2: send credentials to Supabase, receive a signed JWT
    print(f"➡️ logging in {email} via Supabase...")
    async with httpx.AsyncClient() as c:
        r = await c.post(
            f"{SUPABASE_URL}/auth/v1/token?grant_type=password",
            json={"email": email, "password": pw},
            headers={"apiKey": SUPABASE_PUBLISHABLE_KEY, "Content-Type": "application/json"},
        )
        if not r.is_success:
            print(f"❌ login failed for {email}: {r.status_code}")
            raise Exception(f"{r.status_code}: {r.json()}")
        print(f"✅ got JWT for {email}")
        return r.json()["access_token"]


async def main():
    token1 = await login(EMAIL1, PASSWORD)
    token2 = await login(EMAIL2, PASSWORD)

    # Step 3: attach the JWT as a Bearer token on every request to the agent server
    alice = get_client(url=URL, headers={"Authorization": f"Bearer {token1}"})
    bob   = get_client(url=URL, headers={"Authorization": f"Bearer {token2}"})

    # Steps 3-8: each call sends the JWT; the server validates it with the auth provider
    # (@auth.authenticate, steps 4-6), applies @auth.on (step 7), and responds (step 8)
    alice_thread = await alice.threads.create()
    print(f"✅ Alice created thread: {alice_thread['thread_id']}")

    try:
        await bob.threads.get(alice_thread["thread_id"])  # returns 404 — filtered by @auth.on
        print("❌ Bob should not see Alice's thread!")
    except Exception as e:
        status = getattr(e, "status_code", "error")
        print(f"✅ Bob correctly blocked: {status} — {e}")

    alice_threads = await alice.threads.search()
    bob_threads   = await bob.threads.search()
    print(f"✅ Alice sees {len(alice_threads)} thread(s)")
    print(f"✅ Bob sees {len(bob_threads)} thread(s)")


asyncio.run(main())
```

---

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/NatatE3TVPE

### Paso 1: Configurar Supabase

Esta lección usa Supabase, pero sirve cualquier proveedor de autenticación basado en JWT. Otras opciones habituales son [Auth0](https://auth0.com), [Firebase Authentication](https://firebase.google.com/docs/auth) y [Clerk](https://clerk.com). Lo único que cambia entre proveedores es la llamada HTTP dentro de `@auth.authenticate`.

Si todavía no tienes un proyecto de Supabase, consulta la [guía de primeros pasos de Supabase](https://supabase.com/docs/guides/getting-started) o ve directamente a [database.new](https://database.new) para crear uno.

Cuando tu proyecto esté listo, prepara tu archivo `.env` y rellena los valores desde el panel de Supabase:

1. Actualiza el archivo `.env` en el directorio del laboratorio. Puedes copiar `.env.example` como punto de partida, o copiar tu `python/.env` (o `typescript/.env`) existente en `python/m5/l4/` (o `typescript/m5/l4/`) y añadir las tres claves de Supabase. `langgraph dev` usa el `.env` del directorio del laboratorio, según el campo `"env": ".env"` de `langgraph.json`.
2. Ve a **Project Settings → API Keys**. Copia la clave **Secret** y añádela a `.env`:  
   `SUPABASE_SECRET_KEY=sb_secret_...`
3. En la misma página, copia la clave **Publishable** y añádela a `.env`:  
   `SUPABASE_PUBLISHABLE_KEY=sb_publishable_...`
4. La URL de tu proyecto se deriva de la referencia de tu proyecto, que aparece en la barra de direcciones del navegador: `https://supabase.com/dashboard/project/[project-ref]/...`. Añádela a `.env`:  
   `SUPABASE_URL=https://[project-ref].supabase.co`  
   Nota: el panel está en `supabase.com` pero la URL de tu proyecto usa `supabase.co` — son dominios distintos.
5. Ve a **Authentication → Providers → Email** y desactiva **Confirm email**. Esto permite que las cuentas de prueba inicien sesión de inmediato sin requerir un buzón real. Vuelve a activarlo en producción.

> **Dos claves, dos propósitos**
>
> La **clave Secret** es un secreto del lado del servidor. Tu servidor de agentes la usa para llamar a la API del proveedor de autenticación y validar tokens. No debe exponerse nunca al cliente.
>
> La **clave Publishable** es segura para incluir en código del lado del cliente. Tu interfaz la usa al llamar al endpoint de login del proveedor de autenticación para obtener un JWT de usuario.

---

### Paso 2: Revisar auth.py

El manejador de autenticación sustituye la búsqueda en el dict por una llamada al proveedor de autenticación. El manejador `@auth.on` del final no cambia respecto a m5.3:

```python
# python/m5/l4/auth.py
import os
import httpx
from langgraph_sdk import Auth

auth = Auth()

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_SECRET_KEY = os.environ["SUPABASE_SECRET_KEY"]

@auth.authenticate
async def get_current_user(authorization: str | None) -> Auth.types.MinimalUserDict:
    """Validate JWT with the auth provider and return the authenticated user."""
    if not authorization:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Missing token")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer":
        raise Auth.exceptions.HTTPException(status_code=401, detail="Invalid scheme")
    try:
        print("➡️ @auth.authenticate: calling Supabase to validate token")
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{SUPABASE_URL}/auth/v1/user",  # Supabase authentication endpoint
                headers={
                    "Authorization": authorization,      # verifies the user
                    "apiKey": SUPABASE_SECRET_KEY,      # authenticates this handler to Supabase
                },
            )
            response.raise_for_status()
            user = response.json()
            print(f"✅ authenticated: {user['email']}")
            return {
                "identity": user["id"],
                "email": user["email"],
                "is_authenticated": True,
            }
    except Exception as e:
        print(f"❌ authentication failed: {e}")
        raise Auth.exceptions.HTTPException(status_code=401, detail=str(e))

# @auth.on is unchanged — same broad handler as used previously
@auth.on
async def add_owner(ctx: Auth.types.AuthContext, value: dict):
    print(f"🔒 @auth.on: scoping to owner={ctx.user.identity[:8]}...")
    filters = {"owner": ctx.user.identity}
    metadata = value.setdefault("metadata", {})
    metadata.update(filters)  # written to metadata on write/create actions
    return filters
```

La única diferencia con m5.3 es el cuerpo de `@auth.authenticate`. En lugar de una búsqueda en un dict, hace una llamada HTTP al endpoint `/auth/v1/user` del proveedor de autenticación, que valida el token y devuelve el perfil del usuario. Todo lo demás — la instancia de auth, el manejador `@auth.on`, el registro en `langgraph.json` — no cambia.

Inicia el servidor:

```bash
cd python/m5/l4
uv run langgraph dev --no-browser
```

---

### Paso 3: Crear usuarios de prueba

El script de preparación registra a Alice y Bob en tu proyecto de Supabase. Ejecútalo una vez desde una segunda terminal:

```bash
cd python/m5/l4
uv run python setup.py
```

Salida esperada:

```
✅ Created alice+test@example.com
✅ Created bob+test@example.com
```

Puedes confirmar que las cuentas se crearon en el panel de Supabase, en **Authentication → Users**.

### Paso 4: Probar el aislamiento

Inicia sesión con ambos usuarios y comprueba que solo pueden ver sus propios hilos:

```bash
cd python/m5/l4
uv run python client.py
```

Salida esperada:

```
➡️ logging in alice+test@example.com via Supabase...
✅ got JWT for alice+test@example.com
➡️ logging in bob+test@example.com via Supabase...
✅ got JWT for bob+test@example.com
✅ Alice created thread: 019dc647-...
✅ Bob correctly blocked: 404 — Thread with ID 019dc647-... not found
✅ Alice sees 1 thread(s)
✅ Bob sees 0 thread(s)
```

En la terminal de `langgraph dev` también puedes ver cada petición a medida que ocurre. Las sentencias print de `auth.py` muestran cada llamada a Supabase y la posterior acotación de propiedad:

```
➡️ @auth.authenticate: calling Supabase to validate token
✅ authenticated: alice+test@example.com
🔒 @auth.on: scoping to owner=9f3a1b2c...
➡️ @auth.authenticate: calling Supabase to validate token
✅ authenticated: bob+test@example.com
🔒 @auth.on: scoping to owner=7e8d4f5a...
➡️ @auth.authenticate: calling Supabase to validate token
✅ authenticated: alice+test@example.com
🔒 @auth.on: scoping to owner=9f3a1b2c...
➡️ @auth.authenticate: calling Supabase to validate token
✅ authenticated: bob+test@example.com
🔒 @auth.on: scoping to owner=7e8d4f5a...
```

Una llamada a Supabase por petición — eso es `@auth.authenticate` activándose. Inmediatamente después se activa `@auth.on` y acota el recurso por propietario. El 404 en la lectura del hilo por parte de Bob viene de ese filtro: su ID de `owner` no devuelve ninguna coincidencia, así que el hilo no existe desde su perspectiva.

Los resultados deberían ser idénticos a los de la lección anterior — el mismo aislamiento, ahora respaldado por cuentas de usuario reales.

---

### Lo que has aprendido en esta lección

* **Modelo de tres componentes** — la aplicación cliente, el proveedor de autenticación y el servidor de agentes tienen cada uno una responsabilidad distinta. El servidor de agentes valida tokens pero nunca almacena credenciales.
* **Configuración del proveedor de autenticación** — dos claves cumplen funciones distintas: la clave Secret es un secreto del lado del servidor usado para validar tokens; la clave Publishable se usa en el cliente para iniciar sesión y obtener JWT.
* **Actualizar `@auth.authenticate`** — sustituye la búsqueda en el dict por una llamada HTTP al endpoint de usuario del proveedor de autenticación. El perfil de usuario devuelto es la fuente de verdad para `identity` y `email`.
* **`@auth.on` sin cambios** — la lógica de autorización está totalmente desacoplada de la autenticación. Cambiar de proveedor de identidad no requiere cambios en tus manejadores de control de acceso.

---

### Lo que has aprendido hasta ahora

* **m5.1** — entendiste la arquitectura de autenticación: `@auth.authenticate` para la identidad, `@auth.on` para el control de acceso.
* **m5.2** — implementaste `@auth.authenticate` con tokens fijos en el código.
* **m5.3** — añadiste `@auth.on` para dar a cada usuario conversaciones privadas.
* **m5.4** — sustituiste los tokens fijos por validación real de JWT.

El patrón que has aprendido aquí se aplica a cualquier proveedor de autenticación. Si cambias de Supabase a Auth0 o a Google, solo cambia la llamada HTTP dentro de `@auth.authenticate`. Los manejadores de autorización, la configuración de `langgraph.json` y tu grafo de agente no se ven afectados.

### Comprueba lo aprendido

**Pregunta:** ¿Qué componente emite el JWT que valida tu servidor de agentes?

**A)** El propio Agent Server

**B)** El proveedor de autenticación

**C)** La aplicación cliente

**D)** LangSmith

**Respuesta: B** ✅

El proveedor de autenticación gestiona las cuentas de usuario, se encarga del inicio de sesión y emite JWT firmados. La aplicación cliente recibe el JWT y se lo pasa al servidor de agentes. El servidor de agentes solo valida — nunca emite tokens.

**Pregunta:** ¿Qué hace la clave Secret en esta lección?

**A)** La usa el cliente para iniciar sesión

**B)** Firma JWT nuevos en cada petición

**C)** Es una alternativa al token bearer

**D)** La usa el servidor de agentes para validar tokens mediante la API del proveedor de autenticación

**Respuesta: D** ✅

La clave Secret es un secreto del lado del servidor. El servidor de agentes la usa en la cabecera apiKey al llamar al endpoint de usuario del proveedor de autenticación para validar el token del usuario. No debe enviarse nunca al cliente.

**Pregunta:** ¿A qué llama tu servidor de agentes para validar un JWT?

**A)** GET /auth/v1/user

**B)** POST /auth/v1/signup

**C)** POST /auth/v1/token

**D)** GET /auth/v1/validate

**Respuesta: A** ✅

GET /auth/v1/user con el token bearer del usuario en la cabecera Authorization y la clave Secret en la cabecera apiKey devuelve el perfil del usuario si el token es válido, o un error si no. Puedes comprobarlo en m5/l4/auth.py (o auth.ts).

**Pregunta:** Tras conectar un proveedor de autenticación en m5.4, ¿qué cambia en tu manejador @auth.on?

**A)** Ahora debe llamar al proveedor de autenticación para obtener los datos de propiedad

**B)** Ahora debe validar el JWT antes de marcar los metadatos

**C)** Nada — @auth.on no cambia

**D)** Recibe un tipo de ctx.user distinto

**Respuesta: C** ✅

@auth.on usa los campos de ctx.user que rellena @auth.authenticate, sea cual sea la forma de validar el token. En esta lección eso es solo ctx.user.identity, pero @auth.authenticate puede devolver cualquier campo que aporte el proveedor — roles, correo, metadatos. La separación limpia hace que a @auth.on no le importe qué proveedor emitió el token, sino solo lo que @auth.authenticate extrajo de él.

**Pregunta:** Si cambiaras de Supabase a otro proveedor de autenticación, ¿qué tendrías que cambiar?

**A)** Solo el manejador @auth.on

**B)** Ambos manejadores y langgraph.json

**C)** El propio grafo del agente

**D)** Solo el manejador @auth.authenticate

**Respuesta: D** ✅

Solo cambia @auth.authenticate — la llamada HTTP y los nombres de campo de la respuesta del proveedor. @auth.on, langgraph.json y tu grafo de agente no se ven afectados porque solo dependen de lo que devuelve @auth.authenticate, no de qué proveedor emitió el token.

---

## Autenticación en el Tutor

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/Xuk3rV6ovGv

En m5.2–m5.4 construiste manejadores de autenticación de forma aislada — cada laboratorio era un proyecto nuevo con un agente de eco mínimo. En esta lección verás esas piezas integradas en el tutor real: una pantalla de login funcional, usuarios de Supabase y aislamiento completo por estudiante de los perfiles y del historial de conversaciones.

El proyecto del laboratorio en `python/m5/l5/` (o `typescript/m5/l5/`) es una copia del proyecto `deep_tutor` con autenticación añadida encima. La lección recorre los cinco archivos que cambian y termina con una demostración que confirma que el aislamiento funciona de extremo a extremo.

### El flujo de autenticación

El diagrama siguiente traza dos peticiones: un **login** y un **mensaje de chat**. Recórrelo para ver cómo interactúan el navegador, la App, el Agent Server y Supabase en cada etapa.

*(En la lección hay aquí un diagrama interactivo; no se reproduce el dibujo, solo el texto de cada paso.)*

* **Login 1 de 4:** El estudiante envía el formulario de login. El navegador envía el correo y la contraseña mediante POST a la ruta /login de la App — una ruta personalizada que se ejecuta dentro del despliegue de LangSmith junto al agente.
* **Login 2 de 4:** La App nunca gestiona las credenciales por sí misma. Las reenvía al endpoint /auth/v1/token de Supabase, junto con la clave Publishable de Supabase para autenticar a este servidor como llamante de confianza.
* **Login 3 de 4:** Supabase valida la contraseña y devuelve un JWT firmado que contiene el UUID y el correo del usuario. La App también usa este JWT para leer el perfil y las sesiones del estudiante desde el Store de LangGraph.
* **Login 4 de 4:** La App devuelve al navegador el JWT y la lista de sesiones del estudiante. El navegador guarda el JWT en localStorage y lo adjunta a cada petición posterior.
* **Chat 1 de 6:** El estudiante envía un mensaje. El navegador adjunta el JWT guardado como Authorization: Bearer <token> en la petición POST /chat. La App extrae el token y crea un cliente del SDK autenticado con el JWT.
* **Chat 2 de 6:** La App llama al Agent Server mediante el SDK de LangGraph, reenviando el JWT en la cabecera Authorization. Cada llamada del SDK — hilos, store, ejecuciones en streaming — lleva el token.
* **Chat 3 de 6:** Antes de procesar la petición, el Agent Server activa @auth.authenticate. Llama al endpoint /auth/v1/user de Supabase para validar el JWT y comprobar que no ha sido revocado.
* **Chat 4 de 6:** Supabase confirma el token y devuelve el UUID y el correo del usuario. @auth.authenticate devuelve {identity: UUID, email: email} como ctx.user. Luego se activa @auth.on — marcando metadata.owner en las escrituras y devolviendo un filtro por owner en las lecturas. @auth.on.store() verifica que el namespace coincide con el correo del llamante.
* **Chat 5 de 6:** El agente se ejecuta bajo el contexto del usuario autenticado y transmite la respuesta de vuelta a la App.
* **Chat 6 de 6:** La App retransmite el flujo al navegador. Cada petición — no solo el login — pasa por el viaje de ida y vuelta completo de validación con Supabase. Los tokens revocados dejan de funcionar de inmediato.

---

### Cómo funcionaba el tutor sin autenticación

Antes de esta lección, `deep_tutor` tenía un flujo de autenticación de pega:

* **Login ficticio** — `/login` buscaba perfiles solo por correo. No había verificación de contraseña; cualquiera que conociera una dirección de correo podía «iniciar sesión» como ese usuario.
* **Pestaña Resources abierta** — `/resources` llamaba a `client.assistants.search()` y `client.threads.search()` sin ningún filtro. Se devolvían los asistentes e hilos de todos los estudiantes, sin importar quién preguntaba.
* **Sin aislamiento en el Store** — `client.store.get_item(("jane@example_com",), key="profile")` devolvería el perfil de Jane a cualquiera. El namespace era «privado» solo en el sentido de que había que conocer el correo para construirlo.

Esto estaba bien para un tutor de desarrollo de un solo usuario, pero no funcionaría en un despliegue multi-inquilino real.

### Cómo cambia esto la autenticación

| Antes (deep\_tutor) | Después (m5/l5) |
| --- | --- |
| `/login` solo comprobaba el correo | `/login` llama a Supabase para validar la contraseña y emite un JWT |
| `@auth.authenticate` no registrado | `@auth.authenticate` valida el JWT con Supabase en cada petición |
| `client.threads.search()` devolvía todos los hilos | El filtro de `@auth.on` limita los resultados a `metadata.owner == ctx.user.identity` |
| `client.assistants.search()` devolvía todos los asistentes | Igual — `@auth.on` filtra por propietario |
| Cualquier cliente podía leer cualquier namespace del Store | `@auth.on.store()` verifica que el llamante solo pueda acceder a su propio namespace |

---

### Qué cambia en el tutor

El laboratorio l5 es el tutor con autenticación añadida. Cinco archivos difieren de `deep_tutor`:

| Archivo | Qué cambia |
| --- | --- |
| `auth.py` / `auth.ts` | Nuevo — validación del JWT de Supabase, marcado de propiedad, comprobación del namespace del store |
| `langgraph.json` | Un nuevo campo `auth.path` registra el manejador |
| `ui/agent_client.py` / `ui/agentClient.ts` | `create_client` / `createClient` acepta un JWT opcional y lo envía como `Authorization: Bearer` |
| `ui/app.py` / `ui/app.ts` | `/register` y `/login` llaman a Supabase; `/chat` y `/resources` aceptan el JWT de la cabecera |
| `ui/index.html` | Campos de contraseña en ambos formularios; el JS guarda el JWT y lo envía en cada llamada al backend |

---

### El manejador de autenticación

El manejador es una pequeña ampliación de m5.4: la misma validación de JWT, el mismo marcado de propiedad por usuario, más una comprobación del store que garantiza que los usuarios solo toquen su propio namespace.

```python
# python/m5/l5/auth.py
import os
import httpx
from langgraph_sdk import Auth

auth = Auth()

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_SECRET_KEY = os.environ["SUPABASE_SECRET_KEY"]


def email_to_namespace(email: str) -> str:
    """Same conversion used by the UI's email_to_namespace."""
    return email.replace(".", "_")


@auth.authenticate
async def get_current_user(authorization: str | None) -> Auth.types.MinimalUserDict:
    """Validate JWT against Supabase and return the authenticated user."""
    if not authorization:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Missing token")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer":
        raise Auth.exceptions.HTTPException(status_code=401, detail="Invalid scheme")
    try:
        print("➡️ @auth.authenticate: calling Supabase to validate token")
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{SUPABASE_URL}/auth/v1/user",  # Supabase authentication endpoint
                headers={
                    "Authorization": authorization,      # verifies the user
                    "apiKey": SUPABASE_SECRET_KEY,      # authenticates this handler to Supabase
                },
            )
            response.raise_for_status()
            user = response.json()
            print(f"✅ authenticated: {user['email']}")
            return {
                "identity": user["id"],
                "email": user["email"],
                "is_authenticated": True,
            }
    except Exception as e:
        print(f"❌ authentication failed: {e}")
        raise Auth.exceptions.HTTPException(status_code=401, detail=str(e))


@auth.on
async def add_owner(ctx: Auth.types.AuthContext, value: dict):
    """Stamp owner on writes; return same filter so reads scope to this user."""
    print(f"🔒 @auth.on: scoping to owner={ctx.user.identity[:8]}...")
    filters = {"owner": ctx.user.identity}
    metadata = value.setdefault("metadata", {})
    metadata.update(filters)  # written to metadata on write/create actions
    return filters


@auth.on.store()
async def on_store(ctx: Auth.types.AuthContext, value: dict):
    """Only allow access to the namespace matching the caller's email."""
    expected = email_to_namespace(ctx.user["email"])
    namespace = value["namespace"]
    print(f"📦 @auth.on.store: {ctx.user['email']} → namespace[0]={namespace[0]}")
    assert namespace[0] == expected, "Not authorized"
```

La comprobación del store es el **puente entre la identidad de autenticación y el namespace derivado del correo** que el tutor usa en todo lo demás. El manejador authenticate devuelve el UUID de Supabase como `identity` — esa es la identidad de autenticación estándar. Pero el tutor indexa el Store por correo (`jane@example_com` para Jane) y queremos mantenerlo. Así que el manejador del store convierte el correo del llamante de nuevo a la forma de namespace y verifica que el llamante solo toque el suyo.

*(La versión original incluye aquí una nota específica de TypeScript sobre el usuario anónimo cuando falta el token; se omite porque este material es solo Python.)*

---

### `langgraph.json`

El `langgraph.json` del tutor ahora tiene una sección `auth` — esto es lo que registra la autenticación en el despliegue:

```json
{
  "dependencies": ["."],
  "graphs": {
    "tutor": "./agent/agent.py:graph"
  },
  "http": {
    "app": "./ui/app.py:app"
  },
  "auth": {
    "path": "./auth.py:auth"
  },
  "env": ".env"
}
```

Fíjate en que `env` pasó de `../.env` (el `.env` canónico a nivel de itinerario) a un `.env` local. El laboratorio necesita sus propias claves de Supabase, así que las guardamos en `m5/l5/.env` en lugar de volcarlas en el archivo compartido.

---

### El cliente del agente

Con la autenticación personalizada en marcha, cada llamada del SDK debe llevar el JWT del usuario. La función fábrica lo acepta como parámetro opcional — cuando está presente se reenvía como `Authorization: Bearer`; sin él, recurre a la clave de API de LangSmith:

```python
# python/m5/l5/ui/agent_client.py (excerpt)
def create_client(deployment_url: str, jwt: str | None = None) -> LangGraphClient:
    if jwt:
        return get_client(url=deployment_url, headers={"Authorization": f"Bearer {jwt}"})
    api_key = os.environ.get("LANGSMITH_API_KEY", "")
    return get_client(url=deployment_url, api_key=api_key)
```

Cuando se pasa un JWT, cada llamada del SDK lo envía como token Bearer en la cabecera `Authorization` — exactamente lo que espera `.authenticate`.

---

### La aplicación de rutas personalizadas

El archivo más grande. `/register` y `/login` ahora hablan realmente con Supabase:

```python
# python/m5/l5/ui/app.py (register excerpt)
@app.post("/register")
async def register(request: Request, req: RegisterRequest):
    # 1. Sign up with Supabase, receive a JWT.
    async with httpx.AsyncClient() as c:
        r = await c.post(
            f"{SUPABASE_URL}/auth/v1/signup",
            json={"email": req.email, "password": req.password},
            headers={"apiKey": SUPABASE_PUBLISHABLE_KEY, "Content-Type": "application/json"},
        )
        if not r.is_success:
            raise HTTPException(status_code=r.status_code, detail=r.json())
        jwt = r.json()["access_token"]

    # 2. Use that JWT for every subsequent SDK call.
    client = create_client(get_deployment_url(request), jwt=jwt)
    namespace = email_to_namespace(req.email)

    await client.store.put_item((namespace,), key="profile", value={...})
    sessions = await create_student_sessions(client, ..., namespace=namespace)
    await client.store.put_item((namespace,), key="sessions", value={"sessions": sessions})

    return {"jwt": jwt, "sessions": sessions, "profile": {...}}
```

`/login` sigue el mismo patrón: llama al endpoint `/auth/v1/token?grant_type=password` de Supabase y luego lee el perfil + las sesiones del Store con el JWT devuelto.

`/chat` y `/resources` extraen el JWT de la cabecera `Authorization` entrante y se lo pasan al cliente del SDK:

```python
# python/m5/l5/ui/app.py (chat excerpt)
@app.post("/chat")
async def chat(
    request: Request,
    req: ChatRequest,
    authorization: str | None = Header(default=None),
):
    jwt = extract_jwt(authorization)
    client = create_client(get_deployment_url(request), jwt=jwt)
    return StreamingResponse(
        stream_response(client, req.thread_id, req.assistant_id, req.message),
        media_type="text/plain",
    )
```

Cada llamada a LangGraph ahora lleva el JWT del usuario. El manejador authenticate lo valida con Supabase, los manejadores `.on` filtran los recursos por `owner = user.identity` y el manejador del store hace cumplir la coincidencia del namespace.

---

### `ui/index.html`

Dos cambios de HTML: campos de contraseña en los formularios de login y registro. Dos cambios de JS: guardar el JWT devuelto en el navegador y enviarlo como `Authorization: Bearer <jwt>` en las llamadas a `/chat` y `/resources`. El archivo es idéntico en ambos itinerarios.

```javascript
// m5/l5/ui/index.html (excerpt)
let state = {
  studentName: null,
  email: null,
  jwt: null,
  started: false,
  sessions: [],
};

function authHeaders() {
  return state.jwt ? { 'Authorization': `Bearer ${state.jwt}` } : {};
}

// /login response includes `jwt`; we save it and use it for every later call:
const data = await res.json();
state.jwt = data.jwt;
state.sessions = data.sessions;
saveState();

// Subsequent calls include the header:
await fetch('/chat', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json', ...authHeaders() },
  body: JSON.stringify({ ... }),
});
```

El estado se persiste en `localStorage`, así que el JWT sobrevive a una recarga de página hasta que el usuario cierra sesión explícitamente.

---

### Ejecutar el Tutor con autenticación de terceros

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/g7Bv8AgTMp2

Ejecutarás una versión del deep tutor con la autenticación habilitada, en local, en este directorio usando `langgraph dev`.

#### Los archivos

```text
python/m5/l5/
  auth.py               ← Supabase JWT validation + @auth.on handlers
  langgraph.json        ← registers auth handler
  agent/
    agent.py
  ui/
    agent_client.py     ← SDK client factory (JWT-aware)
    app.py              ← /register, /login, /chat, /resources
    deployment.py       ← derives deployment URL from request
    index.html          ← login form + JWT storage
  skills/
    module-1/           ← ...
    module-n/
  .env.example
```

#### Preparación

La configuración de Supabase es la misma que en la lección anterior (m5.4) — si completaste esa lección, tu proyecto está listo para usar.

Configura el laboratorio:

```bash
cd python/m5/l5
cp .env.example .env
```

Rellena `.env` o cópialo de la lección anterior. Asegúrate de incluir tus claves de modelo y de LangSmith:

```text
SUPABASE_URL=https://<your-project>.supabase.co
SUPABASE_SECRET_KEY=sb_secret_...
SUPABASE_PUBLISHABLE_KEY=sb_publishable_...
ANTHROPIC_API_KEY=<your-anthropic-key>
LANGSMITH_API_KEY=<optional, for tracing>
```

Instala las dependencias e inicia el servidor:

```bash
cd python/m5/l5
uv run langgraph dev --no-browser
```

Abre la interfaz en la URL del despliegue que imprime `langgraph dev` / `pnpm dev` (normalmente `http://localhost:2024/`).

#### Pruébalo

1. Haz clic en **register**. Introduce un correo de aspecto real + contraseña + nombre + objetivos. Envía.
2. Deberías llegar a la interfaz de chat con tu nombre en la esquina. Prueba un mensaje en module-1 — el agente debería responder.
3. Haz clic en **log out** y luego en **log in** con el mismo correo + contraseña. Tu perfil y el historial de conversaciones deberían seguir ahí — prueba de que el Store los persistió bajo tu namespace.
4. Abre una ventana privada/incógnito del navegador. Registra un segundo usuario con otro correo. Confirma que:  
   - El segundo usuario tiene su propio historial de conversaciones vacío.  
   - La pestaña **Resources** muestra solo los asistentes e hilos del segundo usuario — no los del primero. Eso es `@auth.on` haciendo su trabajo.

#### Qué ocurre por debajo

Cada llamada al backend sigue este flujo:

1. El navegador envía la petición con `Authorization: Bearer <JWT de Supabase>`.
2. El servidor de agentes de LangGraph activa primero el manejador authenticate. Llama a `GET https://<tu-proyecto>.supabase.co/auth/v1/user` con el token bearer y la clave Secret. Supabase devuelve el UUID y el correo del usuario si el token es válido; el manejador devuelve `{ identity: uuid, email: email }`.
3. En las operaciones de hilos/asistentes, se activa a continuación el manejador de propiedad `.on`. Marca `metadata.owner = <uuid>` en las escrituras y devuelve `{ owner: <uuid> }` como filtro en las lecturas.
4. En las operaciones del Store, se activa el manejador del store. Calcula el namespace esperado a partir del correo del usuario y verifica que la tupla de namespace entrante empiece por ese valor.
5. El agente se ejecuta bajo el usuario autenticado. Las respuestas vuelven por el mismo camino.

---

### Lo que has aprendido

* **Integrar la autenticación en una aplicación real** — cambian cinco archivos: `auth.py`, `langgraph.json`, `ui/agent_client.py`, `ui/app.py`, `ui/index.html`. Cada uno tiene una responsabilidad concreta.
* **Desacoplar la identidad de autenticación de la identidad de los datos** — Supabase emite UUID; el Store del tutor está indexado por namespaces derivados del correo. `@auth.on.store()` los une en el único lugar donde necesitan encontrarse.
* **Gestión del JWT en el navegador** — guarda el token tras el login, adjúntalo como cabecera Bearer en cada petición posterior, bórralo al cerrar sesión.
* **Revocación mediante el patrón de ida y vuelta** — llamar a `/auth/v1/user` en cada petición cuesta latencia pero significa que los tokens revocados dejan de funcionar de inmediato.

---

### Comprueba lo aprendido

**Pregunta:** En m5/l5/auth, ¿por qué el manejador del store calcula el namespace esperado a partir de user.email en lugar de user.identity?

**A)** Porque identity no está disponible en los manejadores .on

**B)** Porque Supabase no expone el UUID del usuario

**C)** Porque el tutor indexa las entradas del Store por namespace derivado del correo, no por el UUID de Supabase

**D)** Porque el Store no puede usar namespaces en forma de tupla

**Respuesta: C** ✅

deep\_tutor indexa el Store con un namespace derivado del correo del estudiante (p. ej. jane@example\_com). El UUID de Supabase devuelto por .authenticate es la identidad de autenticación pero no se usa como clave del Store. El manejador une ambos recalculando el namespace derivado del correo y verificando que la tupla entrante coincide.

**Pregunta:** ¿Por qué la ruta /login de la app llama a Supabase desde el servidor en lugar de dejar que el navegador llame a Supabase directamente?

**A)** Las opciones 2 y 3 son ambas razones válidas

**B)** Los navegadores no pueden hacer peticiones HTTPS a Supabase

**C)** Para que la contraseña nunca salga del despliegue del agente y no quede expuesta en el JS del navegador

**D)** Porque Supabase requiere la clave Secret, que no debe exponerse al cliente

**Respuesta: A** ✅

Cualquiera de los enfoques es técnicamente válido — Supabase publica un SDK de JS para llamadas directas del navegador a Supabase usando la clave Publishable. El flujo del curso mantiene la llamada en el servidor para que la contraseña viva solo brevemente en el manejador de la ruta y nunca aparezca en el JavaScript del navegador, y para que la clave Secret (usada en otras partes del despliegue) permanezca en el servidor.

**Pregunta:** Tras el login, ¿dónde se guarda el JWT de Supabase en el cliente?

**A)** En una cookie HTTP-only segura

**B)** En localStorage (sobrevive a la recarga de página y al cierre de pestaña)

**C)** En sessionStorage (se borra al cerrar la pestaña)

**D)** Solo en memoria — se vuelve a pedir en cada carga de página

**Respuesta: B** ✅

La interfaz persiste el JWT (junto con el perfil y las sesiones) en localStorage mediante saveState(). Esto permite al estudiante recargar la página o cerrar la pestaña sin perder su sesión. Contrapartida: localStorage es accesible desde JS y vulnerable a XSS — un sistema de producción podría preferir cookies HTTP-only.

**Pregunta:** Un segundo estudiante se registra en una ventana de incógnito. Hace clic en la pestaña Resources y ve solo sus propios asistentes e hilos — ninguno del primer estudiante. ¿Qué manejador es responsable del filtrado?

**A)** El manejador authenticate

**B)** El manejador .on del store

**C)** La ruta personalizada de app.ts filtra la respuesta manualmente

**D)** El manejador .on de hilos y asistentes (devuelve un filtro por owner)

**Respuesta: D** ✅

El manejador .on devuelve {owner: user.identity} como filtro. LangGraph lo aplica como restricción de consulta contra la columna de metadatos del recurso en cada llamada a threads.search y assistants.search, así que el segundo estudiante solo ve las filas cuyo metadata.owner coincide con su identidad.

---

## Código fuente del repositorio

<details>
<summary><code>m5/l2/auth.py</code></summary>

**`m5/l2/auth.py`**

```python
from langgraph_sdk import Auth

# Stand-in for a real user database. Do not use hardcoded tokens in production.
VALID_TOKENS = {
    "alice-token": {"id": "user1", "name": "Alice"},
    "bob-token":   {"id": "user2", "name": "Bob"},
}

auth = Auth()


@auth.authenticate
async def get_current_user(authorization: str | None) -> Auth.types.MinimalUserDict:
    """Validate the bearer token and return the authenticated user."""
    if not authorization:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Missing token")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or token not in VALID_TOKENS:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Invalid token")
    return {
        "identity": VALID_TOKENS[token]["id"],
    }
```

</details>

<details>
<summary><code>m5/l2/client.py</code></summary>

**`m5/l2/client.py`**

```python
"""
Test client for Lesson 2 — run with: uv run python client.py
Requires the server to be running: langgraph dev --no-browser
"""

import asyncio
from langgraph_sdk import get_client

URL = "http://localhost:2024"


async def main():
    # --- Unknown token: not in VALID_TOKENS, should be blocked ---
    hacker = get_client(url=URL, headers={"Authorization": "Bearer hacker-token"})
    try:
        await hacker.threads.create()
        print("❌ Should have been blocked!")
    except Exception as e:
        print(f"✅ Unknown token correctly blocked: {e}")

    # --- Valid token (Alice) ---
    alice = get_client(url=URL, headers={"Authorization": "Bearer alice-token"})
    thread = await alice.threads.create()
    print(f"✅ Alice created thread: {thread['thread_id']}")

    result = await alice.runs.wait(
        thread["thread_id"], "agent",
        input={"messages": [{"role": "user", "content": "Hello from Alice!"}]},
    )
    print(f"✅ Response: {result['messages'][-1]['content']}")

    # --- Valid token (Bob) ---
    bob = get_client(url=URL, headers={"Authorization": "Bearer bob-token"})
    thread = await bob.threads.create()
    print(f"✅ Bob created thread: {thread['thread_id']}")

    # --- Bob can see Alice's thread! No @auth.on means no isolation ---
    bob_view = await bob.threads.search()
    print(f"⚠️  Bob can see {len(bob_view)} thread(s) — including Alice's.")
    print("   Authentication confirmed who Bob is, but didn't scope what he sees.")
    print("   m5.3 fixes this with @auth.on.")


asyncio.run(main())
```

</details>

<details>
<summary><code>m5/l2/agent/graph.py</code></summary>

**`m5/l2/agent/graph.py`**

```python
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableConfig
from langgraph.graph import END, START, MessagesState, StateGraph


def chat(state: MessagesState, config: RunnableConfig) -> dict:
    user = config["configurable"].get("langgraph_auth_user", {})
    identity = user.get("identity", "unknown")
    last = state["messages"][-1].content
    return {"messages": [AIMessage(content=f"[{identity}] {last}")]}


graph = StateGraph(MessagesState)
graph.add_node("chat", chat)
graph.add_edge(START, "chat")
graph.add_edge("chat", END)
graph = graph.compile()
```

</details>

<details>
<summary><code>m5/l2/langgraph.json</code></summary>

**`m5/l2/langgraph.json`**

```json
{
  "dependencies": ["."],
  "graphs": {
    "agent": "./agent/graph.py:graph"
  },
  "auth": {
    "path": "./auth.py:auth"
  },
  "env": ".env"
}
```

</details>

<details>
<summary><code>m5/l2/m5-l2-hw.py</code></summary>

**`m5/l2/m5-l2-hw.py`**

```python
"""
Lesson 2 Homework — run with: uv run m5-l2-hw.py

Part 1: Pass name through the auth pipeline
--------------------------------------------
Before running, make two small changes:

  auth.py — add "name" to the returned dict:

      return {
          "identity": user_data["id"],
          "name":     user_data["name"],
      }

  agent/graph.py — use name in the response:

      name = user.get("name", identity)
      return {"messages": [AIMessage(content=f"[{name}] {last}")]}

Part 2: Authentication is not authorization
--------------------------------------------
No changes needed — just run and observe.
"""

import asyncio
from langgraph_sdk import get_client

URL = "http://localhost:2024"


async def main():
    alice = get_client(url=URL, headers={"Authorization": "Bearer alice-token"})
    bob   = get_client(url=URL, headers={"Authorization": "Bearer bob-token"})

    # --- Part 1: name flows from auth.py into the graph ---
    thread = await alice.threads.create()
    result = await alice.runs.wait(
        thread["thread_id"], "agent",
        input={"messages": [{"role": "user", "content": "Hello!"}]},
    )
    print(f"✅ Part 1 — Alice's response: {result['messages'][-1]['content']}")
    print("   Expected: [Alice] Hello!  (not [user1] Hello!)")

    # --- Part 2: authentication is not authorization ---
    alice_thread = await alice.threads.create()
    print(f"\n   Alice created thread: {alice_thread['thread_id']}")

    bob_view = await bob.threads.get(alice_thread["thread_id"])
    print(f"✅ Part 2 — Bob read Alice's thread: {bob_view['thread_id']}")
    print("   Bob is authenticated as user2, but nothing stopped him reading Alice's data.")
    print("   @auth.on — added in the next lesson — is what closes this gap.")


asyncio.run(main())
```

</details>

<details>
<summary><code>m5/l2/hw_answers/auth.py</code></summary>

**`m5/l2/hw_answers/auth.py`**

```python
from langgraph_sdk import Auth

# Stand-in for a real user database. Do not use hardcoded tokens in production.
VALID_TOKENS = {
    "alice-token": {"id": "user1", "name": "Alice"},
    "bob-token":   {"id": "user2", "name": "Bob"},
}

auth = Auth()


@auth.authenticate
async def get_current_user(authorization: str | None) -> Auth.types.MinimalUserDict:
    """Validate the bearer token and return the authenticated user."""
    if not authorization:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Missing token")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or token not in VALID_TOKENS:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Invalid token")
    return {
        "identity": VALID_TOKENS[token]["id"],
        "name":     VALID_TOKENS[token]["name"],
        "role":     "student",
    }
```

</details>

<details>
<summary><code>m5/l2/hw_answers/agent/graph.py</code></summary>

**`m5/l2/hw_answers/agent/graph.py`**

```python
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableConfig
from langgraph.graph import END, START, MessagesState, StateGraph


def chat(state: MessagesState, config: RunnableConfig) -> dict:
    user = config["configurable"].get("langgraph_auth_user", {})
    user_info = ", ".join(f"{k}={v}" for k, v in user.items())
    last = state["messages"][-1].content
    return {"messages": [AIMessage(content=f"[{user_info}] {last}")]}


graph = StateGraph(MessagesState)
graph.add_node("chat", chat)
graph.add_edge(START, "chat")
graph.add_edge("chat", END)
graph = graph.compile()
```

</details>

<details>
<summary><code>m5/l2/hw_answers/README.md</code></summary>

**`m5/l2/hw_answers/README.md`**

```markdown
# Lesson 2 Homework — Answer Key

This is a working solution to the Lesson 2 homework. The two changes from the base lesson are:

- **`auth.py`** — returns `name` and `role` in addition to `identity`
- **`agent/graph.py`** — uses `name` and `role` from the user dict in the response

## Run the server

```bash
cd python/m5/l2/hw_answers
langgraph dev --no-browser
```

No `.env` file is needed — this lesson uses no environment variables.

## Run the client

In a second terminal, run the existing lesson client:

```bash
cd python/m5/l2
uv run client.py
```

## Expected output

```
✅ Unknown token correctly blocked: Invalid token
✅ Alice created thread: <thread-id>
✅ Response: [identity=user1, name=Alice, role=student] Hello from Alice!
✅ Bob created thread: <thread-id>
```

The response prints every field in the user dict — whatever you return from `auth.py` shows up automatically. Add more fields and they appear without touching `graph.py`.
```

</details>

<details>
<summary><code>m5/l3a/auth.py</code></summary>

**`m5/l3a/auth.py`**

```python
from langgraph_sdk import Auth

# Stand-in for a real user database. Do not use hardcoded tokens in production.
VALID_TOKENS = {
    "alice-token": {"id": "user1", "name": "Alice"},
    "bob-token":   {"id": "user2", "name": "Bob"},
}

auth = Auth()


@auth.authenticate
async def get_current_user(authorization: str | None) -> Auth.types.MinimalUserDict:
    if not authorization:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Missing token")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or token not in VALID_TOKENS:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Invalid token")
    user = VALID_TOKENS[token]
    print(f"🔓 authenticate → identity={user['id']}", flush=True)
    return {"identity": user["id"]}


@auth.on
async def add_owner(ctx: Auth.types.AuthContext, value: dict):
    filters = {"owner": ctx.user.identity}
    metadata = value.setdefault("metadata", {})
    metadata.update(filters)  # written to metadata on write/create actions
    print(f"🔐 on → resource={ctx.resource} action={ctx.action}", flush=True)
    return filters
```

</details>

<details>
<summary><code>m5/l3a/client.py</code></summary>

**`m5/l3a/client.py`**

```python
"""
Test client for Lesson 3 part 2a — run with: uv run python client.py
Requires the server to be running: langgraph dev --no-browser
"""

import asyncio
from langgraph_sdk import get_client

URL = "http://localhost:2024"


async def main():
    alice = get_client(url=URL, headers={"Authorization": "Bearer alice-token"})
    bob   = get_client(url=URL, headers={"Authorization": "Bearer bob-token"})

    # Alice creates a thread
    alice_thread = await alice.threads.create()
    print(f"✅ Alice created thread: {alice_thread['thread_id']}")

    # Bob tries to access Alice's thread — should get 404
    try:
        await bob.threads.get(alice_thread["thread_id"])
        print("❌ Bob should not see Alice's thread!")
    except Exception as e:
        status = getattr(e, "status_code", "error")
        print(f"✅ Bob correctly blocked: {status} — {e}")

    # Each user lists only their own threads
    alice_threads = await alice.threads.search()
    bob_threads   = await bob.threads.search()
    print(f"✅ Alice sees {len(alice_threads)} thread(s)")
    print(f"✅ Bob sees {len(bob_threads)} thread(s)")


asyncio.run(main())
```

</details>

<details>
<summary><code>m5/l3b/auth.py</code></summary>

**`m5/l3b/auth.py`**

```python
from langgraph_sdk import Auth

# Stand-in for a real user database. Do not use hardcoded tokens in production.
VALID_TOKENS = {
    "alice-token": {"id": "user1", "name": "Alice"},
    "bob-token":   {"id": "user2", "name": "Bob"},
}

auth = Auth()


@auth.authenticate
async def get_current_user(authorization: str | None) -> Auth.types.MinimalUserDict:
    if not authorization:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Missing token")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or token not in VALID_TOKENS:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Invalid token")
    return {"identity": VALID_TOKENS[token]["id"]}


@auth.on.threads.create
async def on_thread_create(
    ctx: Auth.types.AuthContext,
    value: Auth.types.on.threads.create.value,
):
    metadata = value.setdefault("metadata", {})
    metadata["owner"] = ctx.user.identity  # stamp owner on the new thread
    print(f"📝 threads.create → owner={ctx.user.identity}", flush=True)
    return {"owner": ctx.user.identity}


# Read does not write metadata — the thread already exists. We just return
# the filter that scopes the lookup to threads owned by this user.
@auth.on.threads.read
async def on_thread_read(
    ctx: Auth.types.AuthContext,
    value: Auth.types.on.threads.read.value,
):
    print(f"🔍 threads.read   → filter owner={ctx.user.identity}", flush=True)
    return {"owner": ctx.user.identity}


@auth.on.threads.search
async def on_thread_search(
    ctx: Auth.types.AuthContext,
    value: Auth.types.on.threads.search.value,
):
    print(f"🔎 threads.search → filter owner={ctx.user.identity}", flush=True)
    return {"owner": ctx.user.identity}


# Different rule for a different resource: deny all access to assistants.
@auth.on.assistants
async def on_assistants(ctx: Auth.types.AuthContext, value: dict):
    print(f"⛔ assistants     → DENY {ctx.user.identity}", flush=True)
    raise Auth.exceptions.HTTPException(
        status_code=403,
        detail="Assistants cannot be modified by users.",
    )
```

</details>

<details>
<summary><code>m5/l3b/client.py</code></summary>

**`m5/l3b/client.py`**

```python
"""
Test client for Lesson 3 part 2b — run with: uv run python client.py
Requires the server to be running: langgraph dev --no-browser
"""

import asyncio
from langgraph_sdk import get_client

URL = "http://localhost:2024"


async def main():
    alice = get_client(url=URL, headers={"Authorization": "Bearer alice-token"})
    bob   = get_client(url=URL, headers={"Authorization": "Bearer bob-token"})

    # Alice creates a thread
    alice_thread = await alice.threads.create()
    print(f"✅ Alice created thread: {alice_thread['thread_id']}")

    # Bob tries to access Alice's thread — should get 404
    try:
        await bob.threads.get(alice_thread["thread_id"])
        print("❌ Bob should not see Alice's thread!")
    except Exception as e:
        status = getattr(e, "status_code", "error")
        print(f"✅ Bob correctly blocked from Alice's thread: {status} — {e}")

    # Each user lists only their own threads
    alice_threads = await alice.threads.search()
    bob_threads   = await bob.threads.search()
    print(f"✅ Alice sees {len(alice_threads)} thread(s)")
    print(f"✅ Bob sees {len(bob_threads)} thread(s)")

    # Different rule for a different resource: Alice cannot create an assistant
    try:
        await alice.assistants.create("agent")
        print("❌ Alice should not be able to create assistants!")
    except Exception as e:
        status = getattr(e, "status_code", "error")
        print(f"✅ Alice correctly denied assistant creation: {status} — {e}")


asyncio.run(main())
```

</details>

<details>
<summary><code>m5/l3c/auth.py</code></summary>

**`m5/l3c/auth.py`**

```python
from langgraph_sdk import Auth

# Stand-in for a real user database. Do not use hardcoded tokens in production.
VALID_TOKENS = {
    "alice-token": {"id": "user1", "name": "Alice"},
    "bob-token":   {"id": "user2", "name": "Bob"},
    "admin-token": {"id": "admin", "name": "Admin"},
}

auth = Auth()


@auth.authenticate
async def get_current_user(authorization: str | None) -> Auth.types.MinimalUserDict:
    if not authorization:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Missing token")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or token not in VALID_TOKENS:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Invalid token")
    return {"identity": VALID_TOKENS[token]["id"]}


@auth.on.store()
async def on_store(ctx: Auth.types.AuthContext, value: dict):
    if ctx.user.identity == "admin":
        return
    namespace: tuple = value["namespace"]
    assert namespace[0] == ctx.user.identity, "Not authorized"
```

</details>

<details>
<summary><code>m5/l3c/client.py</code></summary>

**`m5/l3c/client.py`**

```python
"""
Test client for Lesson 3c — run with: uv run python client.py
Requires the server to be running: langgraph dev --no-browser
"""

import asyncio
from langgraph_sdk import get_client

URL = "http://localhost:2024"


async def main():
    alice = get_client(url=URL, headers={"Authorization": "Bearer alice-token"})
    bob   = get_client(url=URL, headers={"Authorization": "Bearer bob-token"})
    admin = get_client(url=URL, headers={"Authorization": "Bearer admin-token"})

    # Alice stores a note in her namespace
    await alice.store.put_item(
        ["user1", "notes"],
        key="note1",
        value={"content": "Alice's private note"},
    )
    print("✅ Alice stored a note")

    # Bob tries to read Alice's note — should be blocked
    try:
        await bob.store.get_item(["user1", "notes"], key="note1")
        print("❌ Bob should not see Alice's note!")
    except Exception as e:
        print(f"✅ Bob correctly blocked: {e}")

    # Alice reads her own note
    item = await alice.store.get_item(["user1", "notes"], key="note1")
    print(f"✅ Alice reads her note: {item['value']['content']}")

    # Bob stores his own note
    await bob.store.put_item(
        ["user2", "notes"],
        key="note1",
        value={"content": "Bob's private note"},
    )
    print("✅ Bob stored a note")

    # Admin can read from any namespace
    alice_item = await admin.store.get_item(["user1", "notes"], key="note1")
    bob_item   = await admin.store.get_item(["user2", "notes"], key="note1")
    print(f"✅ Admin reads Alice's note: {alice_item['value']['content']}")
    print(f"✅ Admin reads Bob's note: {bob_item['value']['content']}")


asyncio.run(main())
```

</details>

<details>
<summary><code>m5/l4/auth.py</code></summary>

**`m5/l4/auth.py`**

```python
import os
import httpx
from langgraph_sdk import Auth

auth = Auth()

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_SECRET_KEY = os.environ["SUPABASE_SECRET_KEY"]


@auth.authenticate
async def get_current_user(authorization: str | None) -> Auth.types.MinimalUserDict:
    if not authorization:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Missing token")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer":
        raise Auth.exceptions.HTTPException(status_code=401, detail="Invalid scheme")
    try:
        print("➡️ @auth.authenticate: calling Supabase to validate token")
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{SUPABASE_URL}/auth/v1/user",  # Supabase authentication endpoint
                headers={
                    "Authorization": authorization,      # verifies the user
                    "apiKey": SUPABASE_SECRET_KEY,      # authenticates this handler to Supabase
                },
            )
            response.raise_for_status()
            user = response.json()
            print(f"✅ authenticated: {user['email']}")
            return {
                "identity": user["id"],
                "email": user["email"],
                "is_authenticated": True,
            }
    except Exception as e:
        print(f"❌ authentication failed: {e}")
        raise Auth.exceptions.HTTPException(status_code=401, detail=str(e))


@auth.on
async def add_owner(ctx: Auth.types.AuthContext, value: dict):
    print(f"🔒 @auth.on: scoping to owner={ctx.user.identity[:8]}...")
    filters = {"owner": ctx.user.identity}
    metadata = value.setdefault("metadata", {})
    metadata.update(filters)  # written to metadata on write/create actions
    return filters
```

</details>

<details>
<summary><code>m5/l4/client.py</code></summary>

**`m5/l4/client.py`**

```python
"""
Test client for Lesson 4 — run with: uv run python client.py
Requires the server to be running: uv run langgraph dev --no-browser
"""

import asyncio
import os
import httpx
from dotenv import load_dotenv
from langgraph_sdk import get_client

load_dotenv(override=True)  # prefer .env file

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_PUBLISHABLE_KEY = os.environ["SUPABASE_PUBLISHABLE_KEY"]
URL = "http://127.0.0.1:2024"

EMAIL1 = "alice+test@example.com"
EMAIL2 = "bob+test@example.com"
PASSWORD = "supersecret123"


async def login(email: str, pw: str) -> str:
    # Steps 1-2: send credentials to Supabase, receive a signed JWT
    print(f"➡️ logging in {email} via Supabase...")
    async with httpx.AsyncClient() as c:
        r = await c.post(
            f"{SUPABASE_URL}/auth/v1/token?grant_type=password",
            json={"email": email, "password": pw},
            headers={"apiKey": SUPABASE_PUBLISHABLE_KEY, "Content-Type": "application/json"},
        )
        if not r.is_success:
            print(f"❌ login failed for {email}: {r.status_code}")
            raise Exception(f"{r.status_code}: {r.json()}")
        print(f"✅ got JWT for {email}")
        return r.json()["access_token"]


async def main():
    token1 = await login(EMAIL1, PASSWORD)
    token2 = await login(EMAIL2, PASSWORD)

    # Step 3: attach the JWT as a Bearer token on every request to the agent server
    alice = get_client(url=URL, headers={"Authorization": f"Bearer {token1}"})
    bob   = get_client(url=URL, headers={"Authorization": f"Bearer {token2}"})

    # Steps 3-8: each call sends the JWT; the server validates it with the auth provider
    # (@auth.authenticate, steps 4-6), applies @auth.on (step 7), and responds (step 8)
    alice_thread = await alice.threads.create()
    print(f"✅ Alice created thread: {alice_thread['thread_id']}")

    try:
        await bob.threads.get(alice_thread["thread_id"])  # returns 404 — filtered by @auth.on
        print("❌ Bob should not see Alice's thread!")
    except Exception as e:
        status = getattr(e, "status_code", "error")
        print(f"✅ Bob correctly blocked: {status} — {e}")

    alice_threads = await alice.threads.search()
    bob_threads   = await bob.threads.search()
    print(f"✅ Alice sees {len(alice_threads)} thread(s)")
    print(f"✅ Bob sees {len(bob_threads)} thread(s)")


asyncio.run(main())
```

</details>

<details>
<summary><code>m5/l4/setup.py</code></summary>

**`m5/l4/setup.py`**

```python
"""
One-time setup — creates Alice and Bob in your Supabase project.
Run with: uv run python setup.py
"""

import asyncio
import os
import httpx
from dotenv import load_dotenv

load_dotenv(override=True)  # prefer .env file

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_PUBLISHABLE_KEY = os.environ["SUPABASE_PUBLISHABLE_KEY"]

EMAIL1 = "alice+test@example.com"
EMAIL2 = "bob+test@example.com"
PASSWORD = "supersecret123"


async def sign_up(email: str, pw: str):
    async with httpx.AsyncClient() as c:
        r = await c.post(
            f"{SUPABASE_URL}/auth/v1/signup",
            json={"email": email, "password": pw},
            headers={"apiKey": SUPABASE_PUBLISHABLE_KEY},
        )
        if not r.is_success:
            raise Exception(f"{r.status_code}: {r.json()}")
        print(f"✅ Created {email}")


async def main():
    await sign_up(EMAIL1, PASSWORD)
    await sign_up(EMAIL2, PASSWORD)


asyncio.run(main())
```

</details>

<details>
<summary><code>m5/l4/.env.example</code></summary>

**`m5/l4/.env.example`**

```bash
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SECRET_KEY=sb_secret_...
SUPABASE_PUBLISHABLE_KEY=sb_publishable_...
# Optional: add your LangSmith API key to enable tracing.
# LANGSMITH_API_KEY=your-key-here
```

</details>

<details>
<summary><code>m5/l5/auth.py</code></summary>

**`m5/l5/auth.py`**

```python
"""
Auth handler for the tutor deployment.

Wires Supabase JWT validation (@auth.authenticate) and per-user resource
scoping (@auth.on, @auth.on.store) on top of the tutor agent.
"""
import os
import httpx
from langgraph_sdk import Auth

auth = Auth()

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_SECRET_KEY = os.environ["SUPABASE_SECRET_KEY"]


def email_to_namespace(email: str) -> str:
    """Same conversion used by the UI's `email_to_namespace`."""
    return email.replace(".", "_")


@auth.authenticate
async def get_current_user(authorization: str | None) -> Auth.types.MinimalUserDict:
    """Validate JWT against Supabase and return the authenticated user."""
    if not authorization:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Missing token")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer":
        raise Auth.exceptions.HTTPException(status_code=401, detail="Invalid scheme")
    try:
        print("➡️ @auth.authenticate: calling Supabase to validate token")
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{SUPABASE_URL}/auth/v1/user",  # Supabase authentication endpoint
                headers={
                    "Authorization": authorization,      # verifies the user
                    "apiKey": SUPABASE_SECRET_KEY,      # authenticates this handler to Supabase
                },
            )
            response.raise_for_status()
            user = response.json()
            print(f"✅ authenticated: {user['email']}")
            return {
                "identity": user["id"],
                "email": user["email"],
                "is_authenticated": True,
            }
    except Exception as e:
        print(f"❌ authentication failed: {e}")
        raise Auth.exceptions.HTTPException(status_code=401, detail=str(e))


@auth.on
async def add_owner(ctx: Auth.types.AuthContext, value: dict):
    """Stamp `owner` on writes; return same filter so reads scope to this user."""
    print(f"🔒 @auth.on: scoping to owner={ctx.user.identity[:8]}...")
    filters = {"owner": ctx.user.identity}
    metadata = value.setdefault("metadata", {})
    metadata.update(filters)  # written to metadata on write/create actions
    return filters


@auth.on.store()
async def on_store(ctx: Auth.types.AuthContext, value: dict):
    """Only allow access to the namespace matching the caller's email.

    The UI builds the namespace via email.replace(".", "_") — same here.
    """
    expected = email_to_namespace(ctx.user["email"])
    namespace = value["namespace"]
    print(f"📦 @auth.on.store: {ctx.user['email']} → namespace[0]={namespace[0]}")
    assert namespace[0] == expected, "Not authorized"
```

</details>

<details>
<summary><code>m5/l5/langgraph.json</code></summary>

**`m5/l5/langgraph.json`**

```json
{
  "dependencies": ["."],
  "graphs": {
    "tutor": "./agent/agent.py:graph"
  },
  "http": {
    "app": "./ui/app.py:app"
  },
  "auth": {
    "path": "./auth.py:auth"
  },
  "env": ".env"
}
```

</details>

<details>
<summary><code>m5/l5/.env.example</code></summary>

**`m5/l5/.env.example`**

```bash
# Model provider — set the one your agent uses
ANTHROPIC_API_KEY=
# GOOGLE_API_KEY=
# OPENAI_API_KEY=

# LangSmith tracing (optional)
LANGSMITH_API_KEY=
LANGSMITH_TRACING=true

# Supabase — used by auth.py for JWT validation and by ui/app.py for login
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SECRET_KEY=sb_secret_...
SUPABASE_PUBLISHABLE_KEY=sb_publishable_...
```

</details>

<details>
<summary><code>m5/l5/ui/agent_client.py</code></summary>

**Diferencias de `m5/l5/ui/agent_client.py` respecto a `deep_tutor/ui/agent_client.py`** (generado con `diff`, no es texto del curso)

```diff
--- deep_tutor/ui/agent_client.py
+++ m5/l5/ui/agent_client.py
@@ -27,7 +27,15 @@
 
 
-def create_client(deployment_url: str) -> LangGraphClient:
-    """Create a LangGraph client connected to the deployment."""
-    api_key = os.environ.get("DEEP_TUTOR_API_KEY", "")
+def create_client(deployment_url: str, jwt: str | None = None) -> LangGraphClient:
+    """Create a LangGraph client connected to the deployment.
+
+    If a JWT is provided, it is sent as `Authorization: Bearer <jwt>` so the
+    deployment's `@auth.authenticate` handler can validate it.  Otherwise the
+    LangSmith API key is used (and the request fails @auth.authenticate, since
+    that handler only accepts bearer tokens).
+    """
+    if jwt:
+        return get_client(url=deployment_url, headers={"Authorization": f"Bearer {jwt}"})
+    api_key = os.environ.get("LANGSMITH_API_KEY", "")
     return get_client(url=deployment_url, api_key=api_key)
 
```

</details>

<details>
<summary><code>m5/l5/ui/app.py</code></summary>

**Diferencias de `m5/l5/ui/app.py` respecto a `deep_tutor/ui/app.py`** (generado con `diff`, no es texto del curso)

```diff
--- deep_tutor/ui/app.py
+++ m5/l5/ui/app.py
@@ -1,9 +1,16 @@
 """
-app.py — FastAPI custom routes app
-
-Serves index.html and proxies chat requests to the agent via agent_client.py.
+app.py — FastAPI custom routes app (m5/l5 — with Supabase auth)
+
+Wires the deep_tutor UI to Supabase for real authentication:
+  - /register signs up a new user with Supabase, stores their profile, returns JWT
+  - /login exchanges email + password for a Supabase JWT
+  - /chat and /resources accept the JWT (Authorization: Bearer <jwt>) and
+    forward it to the LangGraph deployment so @auth.authenticate validates
+    every call
+
 Registered as a custom route in langgraph.json via the http.app field.
 """
 
+import os
 import sys
 from pathlib import Path
@@ -11,5 +18,6 @@
 sys.path.insert(0, str(Path(__file__).parent.parent))
 
-from fastapi import FastAPI, HTTPException, Request
+import httpx
+from fastapi import FastAPI, Header, HTTPException, Request
 from fastapi.responses import FileResponse, StreamingResponse
 from pydantic import BaseModel
@@ -22,11 +30,21 @@
 UI_DIR = Path(__file__).parent
 
-_client_cache: dict[str, object] = {}
-
-
-def get_cached_client(deployment_url: str):
-    if deployment_url not in _client_cache:
-        _client_cache[deployment_url] = create_client(deployment_url)
-    return _client_cache[deployment_url]
+SUPABASE_URL = os.environ["SUPABASE_URL"]
+SUPABASE_PUBLISHABLE_KEY = os.environ["SUPABASE_PUBLISHABLE_KEY"]
+
+
+def email_to_namespace(email: str) -> str:
+    """Same conversion auth.py uses for the @auth.on.store namespace check."""
+    return email.replace(".", "_")
+
+
+def extract_jwt(authorization: str | None) -> str:
+    """Pull the bearer token out of an Authorization header, or 401."""
+    if not authorization:
+        raise HTTPException(status_code=401, detail="Missing Authorization header")
+    scheme, _, token = authorization.partition(" ")
+    if scheme.lower() != "bearer" or not token:
+        raise HTTPException(status_code=401, detail="Invalid Authorization header")
+    return token
 
 
@@ -44,13 +62,4 @@
 async def modules():
     return {"modules": MODULES}
-
-
-# ==========================================================
-# Auth helpers
-# ==========================================================
-
-def email_to_namespace(email: str) -> str:
-    # Note: full password auth handled in m5 — namespace only for now
-    return email.replace(".", "_")
 
 
@@ -63,4 +72,5 @@
     last_name: str
     email: str
+    password: str
     goals: str = ""
 
@@ -68,6 +78,19 @@
 @app.post("/register")
 async def register(request: Request, req: RegisterRequest):
-    """Create profile + sessions for a new student and persist to Store."""
-    client = get_cached_client(get_deployment_url(request))
+    """Sign the user up with Supabase, then store their profile + sessions."""
+    # 1. Sign up with Supabase, receive a JWT.
+    async with httpx.AsyncClient() as c:
+        r = await c.post(
+            f"{SUPABASE_URL}/auth/v1/signup",
+            json={"email": req.email, "password": req.password},
+            headers={"apiKey": SUPABASE_PUBLISHABLE_KEY, "Content-Type": "application/json"},
+        )
+        if not r.is_success:
+            raise HTTPException(status_code=r.status_code, detail=r.json())
+        jwt = r.json()["access_token"]
+
+    # 2. Use that JWT to call the deployment — every SDK call now passes
+    #    through @auth.authenticate on the way in.
+    client = create_client(get_deployment_url(request), jwt=jwt)
     namespace = email_to_namespace(req.email)
 
@@ -97,5 +120,9 @@
     )
 
-    return {"sessions": sessions, "profile": {"first_name": req.first_name, "last_name": req.last_name}}
+    return {
+        "jwt": jwt,
+        "sessions": sessions,
+        "profile": {"first_name": req.first_name, "last_name": req.last_name},
+    }
 
 
@@ -106,11 +133,23 @@
 class LoginRequest(BaseModel):
     email: str
-    # Note: password field — authentication handled in m5
+    password: str
 
 
 @app.post("/login")
 async def login(request: Request, req: LoginRequest):
-    """Look up a returning student's profile and sessions from the Store."""
-    client = get_cached_client(get_deployment_url(request))
+    """Exchange email + password for a JWT, then return profile + sessions."""
+    # 1. Ask Supabase for a JWT.
+    async with httpx.AsyncClient() as c:
+        r = await c.post(
+            f"{SUPABASE_URL}/auth/v1/token?grant_type=password",
+            json={"email": req.email, "password": req.password},
+            headers={"apiKey": SUPABASE_PUBLISHABLE_KEY, "Content-Type": "application/json"},
+        )
+        if not r.is_success:
+            raise HTTPException(status_code=r.status_code, detail=r.json())
+        jwt = r.json()["access_token"]
+
+    # 2. Read the existing profile + sessions using the JWT.
+    client = create_client(get_deployment_url(request), jwt=jwt)
     namespace = email_to_namespace(req.email)
 
@@ -123,5 +162,9 @@
         raise HTTPException(status_code=404, detail="sessions not found")
 
-    return {"sessions": sessions_item["value"]["sessions"], "profile": profile_item["value"]}
+    return {
+        "jwt": jwt,
+        "sessions": sessions_item["value"]["sessions"],
+        "profile": profile_item["value"],
+    }
 
 
@@ -137,7 +180,12 @@
 
 @app.post("/chat")
-async def chat(request: Request, req: ChatRequest):
-    """Stream a response from the agent."""
-    client = get_cached_client(get_deployment_url(request))
+async def chat(
+    request: Request,
+    req: ChatRequest,
+    authorization: str | None = Header(default=None),
+):
+    """Stream a response from the agent, authenticated as the calling user."""
+    jwt = extract_jwt(authorization)
+    client = create_client(get_deployment_url(request), jwt=jwt)
     return StreamingResponse(
         stream_response(client, req.thread_id, req.assistant_id, req.message),
@@ -147,11 +195,15 @@
 
 # ==========================================================
-# Resources — threads and assistants
+# Resources — threads and assistants for the calling user
 # ==========================================================
 
 @app.get("/resources")
-async def resources(request: Request):
-    """Return all threads and assistants."""
-    client = get_cached_client(get_deployment_url(request))
+async def resources(
+    request: Request,
+    authorization: str | None = Header(default=None),
+):
+    """Return threads and assistants visible to the calling user."""
+    jwt = extract_jwt(authorization)
+    client = create_client(get_deployment_url(request), jwt=jwt)
     assistants = await client.assistants.search(limit=100)
     threads = await client.threads.search(limit=100)
```

</details>

<details>
<summary><code>m5/l5/ui/index.html</code></summary>

**Diferencias de `m5/l5/ui/index.html` respecto a `deep_tutor/ui/index.html`** (generado con `diff`, no es texto del curso)

```diff
--- deep_tutor/ui/index.html
+++ m5/l5/ui/index.html
@@ -300,5 +300,8 @@
         <input type="email" id="loginEmail" placeholder="you@example.com" autocomplete="email">
       </div>
-      <!-- TODO: password field — authentication handled in m_auth module -->
+      <div class="field">
+        <label>password</label>
+        <input type="password" id="loginPassword" autocomplete="current-password">
+      </div>
       <button class="action-btn" onclick="doLogin()">log in</button>
       <p class="auth-switch">new here? <span class="link" onclick="showRegister()">register</span></p>
@@ -326,5 +329,8 @@
         <textarea id="studentGoals" rows="3" placeholder="what do you want to get out of this course?"></textarea>
       </div>
-      <!-- TODO: password field — authentication handled in m_auth module -->
+      <div class="field">
+        <label>password</label>
+        <input type="password" id="regPassword" autocomplete="new-password">
+      </div>
       <button class="action-btn" onclick="doRegister()">register</button>
       <p class="auth-switch">already registered? <span class="link" onclick="showLogin()">log in</span></p>
@@ -357,7 +363,12 @@
     studentName: null,
     email: null,
+    jwt: null,
     started: false,
     sessions: [],
   };
+
+  function authHeaders() {
+    return state.jwt ? { 'Authorization': `Bearer ${state.jwt}` } : {};
+  }
 
   const moduleState = {};
@@ -479,8 +490,9 @@
   async function doLogin() {
     const email = document.getElementById('loginEmail').value.trim();
+    const password = document.getElementById('loginPassword').value;
     const statusEl = document.getElementById('loginStatus');
 
-    if (!email) {
-      statusEl.textContent = 'enter your email';
+    if (!email || !password) {
+      statusEl.textContent = 'enter your email and password';
       statusEl.className = 'status-msg error';
       return;
@@ -494,5 +506,5 @@
         method: 'POST',
         headers: { 'Content-Type': 'application/json' },
-        body: JSON.stringify({ email }),
+        body: JSON.stringify({ email, password }),
       });
 
@@ -507,4 +519,5 @@
       state.studentName = `${data.profile.first_name} ${data.profile.last_name}`.trim();
       state.email = email;
+      state.jwt = data.jwt;
       state.sessions = data.sessions;
       state.started = true;
@@ -522,4 +535,5 @@
     const lastName = document.getElementById('lastName').value.trim();
     const email = document.getElementById('regEmail').value.trim();
+    const password = document.getElementById('regPassword').value;
     const goals = document.getElementById('studentGoals').value.trim();
     const statusEl = document.getElementById('registerStatus');
@@ -530,6 +544,6 @@
       return;
     }
-    if (!email) {
-      statusEl.textContent = 'enter your email';
+    if (!email || !password) {
+      statusEl.textContent = 'enter your email and password';
       statusEl.className = 'status-msg error';
       return;
@@ -543,5 +557,5 @@
         method: 'POST',
         headers: { 'Content-Type': 'application/json' },
-        body: JSON.stringify({ first_name: firstName, last_name: lastName, email, goals }),
+        body: JSON.stringify({ first_name: firstName, last_name: lastName, email, password, goals }),
       });
 
@@ -551,4 +565,5 @@
       state.studentName = `${firstName} ${lastName}`.trim();
       state.email = email;
+      state.jwt = data.jwt;
       state.sessions = data.sessions;
       state.started = true;
@@ -574,11 +589,13 @@
 
   function logout() {
-    state = { studentName: null, email: null, started: false, sessions: [] };
+    state = { studentName: null, email: null, jwt: null, started: false, sessions: [] };
     localStorage.removeItem(STORAGE_KEY);
 
     document.getElementById('loginEmail').value = '';
+    document.getElementById('loginPassword').value = '';
     document.getElementById('firstName').value = '';
     document.getElementById('lastName').value = '';
     document.getElementById('regEmail').value = '';
+    document.getElementById('regPassword').value = '';
     document.getElementById('studentGoals').value = '';
     document.getElementById('loginStatus').textContent = '';
@@ -601,5 +618,5 @@
 
     try {
-      const res = await fetch('/resources');
+      const res = await fetch('/resources', { headers: authHeaders() });
       if (!res.ok) throw new Error(await res.text());
 
@@ -687,5 +704,5 @@
       const res = await fetch('/chat', {
         method: 'POST',
-        headers: { 'Content-Type': 'application/json' },
+        headers: { 'Content-Type': 'application/json', ...authHeaders() },
         body: JSON.stringify({
           message,
```

</details>

---

## Checklist

- [ ] AuthN = ¿quién eres?; AuthZ = ¿qué puedes hacer? En LangSmith, la clave de API ya hace authn+authz, pero no basta para un despliegue público multi-inquilino.
- [ ] `@auth.authenticate` valida credenciales y devuelve un `MinimalUserDict` con al menos `identity`; si falla, lanza 401. Se registra en `langgraph.json` (`auth.path`).
- [ ] El usuario autenticado llega a los nodos en `config["configurable"]["langgraph_auth_user"]` o `runtime.server_info.user`.
- [ ] `@auth.on` marca los recursos al escribir (`metadata.owner`) y devuelve un filtro al leer; gana el manejador más específico; el acceso ajeno da 404, no 403.
- [ ] Store: no hay filtro automático; el manejador permite o bloquea (`assert`) según el namespace.
- [ ] Con un proveedor (Supabase) solo cambia la llamada HTTP dentro de `@auth.authenticate`; `@auth.on` queda igual. Las rutas personalizadas se saltan la autenticación por defecto.


## Siguiente

Módulo 6 · Desplegar sin programar con deepagents-cli.

# Módulo 2 · Entorno de ejecución (Filesystem, Backends, Sandboxes e Intérprete)

> Curso: **Introduction to Deep Agents** (LangChain Academy)
> Requisito: Módulo 1 completado y entorno funcionando (`00-Bienvenida-y-preparacion.md`)
> Comandos desde `lca-deepagents/python` con `uv run`.

## Índice y ruta de estudio

| # | Lección en la plataforma | Tipo | Laboratorios / entregables |
|---|---|---|---|
| 0 | Module 2: Introduction | Vídeo | — (solo vídeo, sin texto) |
| 1 | Lesson 1: The Deep Agent Environment | Texto + vídeo | Quiz (4 preguntas) |
| 2 | Lesson 2: The Filesystem Backends | Texto + vídeo | Lab de permisos, quiz |
| 3 | Lesson 3: Sandboxes and LocalShell | Texto + vídeo | Lab 1 (escribir→ejecutar), Lab 2 (gráfico de ventas), quiz, homework |
| 4 | Lesson 4: Interpreter | Texto + vídeo | Lab 1 (Fibonacci con `eval`), Lab 2 (PTC con Chinook), quiz, homework |
| 5 | Module 2 Feedback Survey | Encuesta | — |

> **Antes de empezar (Lección 3):** el Lab de sandbox usa **LangSmith Sandboxes**. Están disponibles en todos los planes, incluido el gratuito *Developer* con cuota mensual. Puedes limitar el gasto en *Settings → Billing and Usage → Usage limits*. Los sandboxes **se facturan**: elimínalos siempre (`try/finally`).

---

## Lección 1 · El entorno del Deep Agent

### Concepto central
Un Deep Agent se ejecuta dentro de un **entorno**: puede guardar archivos, ejecutar comandos y, opcionalmente, ejecutar código dentro del bucle del agente.

| Capacidad | ¿Siempre? | Cómo la ve el LLM | Notas |
|---|---|---|---|
| **Sistema de archivos** | Sí | `ls`, `read_file`, `write_file`, `edit_file`, `glob`, `grep` | Área de trabajo, notas, resultados intermedios, artefactos |
| **Shell** | No (opcional) | Herramienta `execute` | Solo si el backend soporta ejecución de comandos |
| **Intérprete** | No (opcional) | Herramienta aparte en el bucle del agente | **No** forma parte del backend |

### Shell: proveedores de ejecución
- **Sandboxes** (contenedores, VMs, entornos remotos): limitan el impacto en tu máquina, pero la seguridad depende de su configuración, red, credenciales y aislamiento.
- **Shell local:** ejecuta en tu máquina, sin aislamiento y con acceso a recursos locales. Úsalo solo si ese acceso es realmente necesario.

### Intérprete
- Distinto de la shell; no pasa por el backend.
- Sirve para **control de flujo en código** (bucles, variables, condicionales) sin lanzar un proceso de shell.
- Ejemplo: en vez de 100 llamadas a una tool, el intérprete ejecuta un bucle, guarda resultados en variables y devuelve **solo un resumen**. Sin él, cada resultado entra al contexto del modelo.

### Backend
- **Entorno** = lo que ve el agente. **Backend** = lo que implementa archivos y shell por detrás (¿dónde viven los archivos? ¿hay `execute`? ¿dónde corren los comandos?).
- Hay una interfaz abstracta con varias implementaciones; **la superficie de herramientas del agente no cambia** aunque cambie el backend.

### Quiz (respuestas)
1. Agente sin backend ni middleware extra, ¿qué tienes? → **C**: herramientas de archivos (`read_file`, `write_file`, `edit_file`…).
2. El agente debe ejecutar la suite de tests → **A**: depende de un backend con ejecución de comandos (añade `execute`).
3. Cambias de backend «solo archivos» a sandbox → **D**: cambia dónde viven los archivos y si se ofrece `execute`.
4. 100 llamadas de búsqueda y solo un resumen → **B**: el código itera, guarda resultados en variables y devuelve un resumen.

**Docs:** [Filesystem Backends](https://docs.langchain.com/oss/python/deepagents/backends)

---

## Lección 2 · Backends de sistema de archivos

### Objetivos
- Entender que el agente ve **siempre las mismas herramientas**, sin importar dónde se guarden los archivos.
- Conocer los backends integrados y cuándo usar cada uno.
- Configurar un backend único o un `CompositeBackend`.
- Aplicar permisos de lectura/escritura **en código** con `FilesystemPermission`.

### Backends disponibles
| Backend | Qué hace | Cuándo usarlo |
|---|---|---|
| **StateBackend** (por defecto) | Guarda archivos en el estado del agente para el hilo actual | Trabajo temporal; rápido y sin configuración |
| **FilesystemBackend** | Lee/escribe en disco local, limitado a un `root_dir` | Cuando el agente debe trabajar con archivos reales |
| **CompositeBackend** | Enruta prefijos de ruta a backends distintos | Scratch en `StateBackend` y p. ej. `/reference/` en disco |
| **Backend personalizado** | Implementas la interfaz tú | S3, GitHub, almacén propio |

Si no pasas backend, se usa `StateBackend()`.

### Código
```python
# Backend único (StateBackend, por defecto)
from deepagents import create_deep_agent
from deepagents.backends import StateBackend

agent = create_deep_agent(model=model, backend=StateBackend())
```
```python
# FilesystemBackend
from deepagents.backends import FilesystemBackend

agent = create_deep_agent(
    model=model,
    backend=FilesystemBackend(root_dir="/path/to/project", virtual_mode=True),
)
```
```python
# CompositeBackend con enrutamiento
from pathlib import Path
from deepagents import create_deep_agent
from deepagents.backends import CompositeBackend, FilesystemBackend, StateBackend

reference_dir = Path(__file__).parent / "reference"

agent = create_deep_agent(
    model=model,
    backend=CompositeBackend(
        default=StateBackend(),
        routes={
            "/reference/": FilesystemBackend(root_dir=str(reference_dir), virtual_mode=True),
        },
    ),
)
```
Resultado: `/reference/notes.md` → archivo local `reference/notes.md`; cualquier otra ruta → `StateBackend` (estado del hilo).

### Permisos (`FilesystemPermission`)
Se aplican **en código, no en el prompt**: el modelo no puede saltárselos.

| Campo | Valores | Por defecto | Descripción |
|---|---|---|---|
| `operations` | `"read"`, `"write"` | — | `read` = `ls`, `read_file`, `glob`, `grep`; `write` = `write_file`, `edit_file` |
| `paths` | patrones glob | — | p. ej. `["/reference/**"]`; admite `**` y `{a,b}` |
| `mode` | `"allow"`, `"deny"`, `"interrupt"` | `"allow"` | `interrupt` pausa para aprobación humana en vez de bloquear |

**Reglas de evaluación:** se evalúan **en orden**; gana la **primera** coincidencia; si ninguna coincide, **se permite**.

### Laboratorio – Permisos de filesystem
**Archivo:** `python/m2/m2.2_agent.py`

```python
# python/m2/m2.2_agent.py
from pathlib import Path

from deepagents import FilesystemPermission, create_deep_agent
from deepagents.backends import CompositeBackend, FilesystemBackend, StateBackend

from models import model

reference_dir = Path(__file__).parent / "reference"
reference_dir.mkdir(exist_ok=True)
(reference_dir / "chinook-sales.md").write_text("""\
# Chinook Sales Reference

You are a sales representative for Chinook Digital Music Store.

Responsibilities:
- Look up customer accounts and purchase history
- Recommend music based on genre and artist preferences
- Answer questions about artists, albums, tracks, and invoices
""")

agent = create_deep_agent(
    model=model,
    backend=CompositeBackend(
        default=StateBackend(),
        routes={
            "/reference/": FilesystemBackend(
                root_dir=str(reference_dir),
                virtual_mode=True,
            ),
        },
    ),
    permissions=[
        FilesystemPermission(
            operations=["write"],
            paths=["/reference/**"],
            mode="deny",
        ),
    ],
)

result = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": (
                    "Read /reference/chinook-sales.md, then add this note to it: "
                    "'Current promotion: 20% off all Jazz albums through end of month.'"
                ),
            }
        ]
    },
    config={"configurable": {"thread_id": "lab-m2.2"}},
)

print(result["messages"][-1].content)
```
```bash
cd python
uv run ./m2/m2.2_agent.py
```
**Qué debes observar:**
- El agente **lee** `/reference/chinook-sales.md` sin problema.
- Al **escribir**, informa de que `/reference/**` está protegido contra escritura.
- Propone la nota (20 % de descuento en Jazz) pero no puede guardarla.

### Quiz (respuestas)
1. ¿Qué tienen en común todos los backends? → **D**: exponen la misma superficie de herramientas.
2. ¿Cuándo usar `FilesystemBackend`? → **A**: leer/escribir archivos reales bajo un directorio raíz local.
3. ¿Qué hace `CompositeBackend`? → **A**: enruta prefijos de ruta a backends distintos.
4. ¿Cómo se evalúan las reglas? → **D**: en orden, gana la primera; si ninguna coincide, se permite.

### Errores a vigilar
- Una regla `allow` general **antes** de una `deny` anula la `deny`.
- Si olvidas la regla de denegación, la operación queda permitida por defecto.
- Falta la API key del modelo en el entorno.

**Docs:** [Backends](https://docs.langchain.com/oss/python/deepagents/backends) · [Permissions](https://docs.langchain.com/oss/python/deepagents/permissions)

---

## Lección 3 · Sandboxes y LocalShell

### Objetivos
- Entender `execute`, que añaden los backends con shell sobre las herramientas de archivos.
- Elegir entre **LocalShellBackend** y un **sandbox** según el aislamiento necesario.
- Configurar un sandbox de LangSmith como herramienta del agente.
- Subir archivos al sandbox antes de ejecutar y leer resultados al terminar.
- Conocer los riesgos de ejecutar comandos en el host.

### La herramienta `execute`
- Equivale a `execute(command)`: ejecutar scripts que el agente escribió, invocar CLIs, compilar y testear.
- Devuelve al modelo la **salida combinada + código de salida + metadatos**, lo que permite diagnosticar y reintentar.

### LocalShellBackend vs sandbox
| Aspecto | `LocalShellBackend` | Sandbox (p. ej. LangSmith) |
|---|---|---|
| Dónde corre | Directamente en el host | En un contenedor/espacio aislado |
| Aislamiento de procesos | Ninguno | Sí, si está bien configurado |
| Acceso a archivos del host | Sí (permisos del usuario) | No, salvo lo que subas |
| ¿`root_dir` restringe `execute`? | **No** | N/A |
| Uso recomendado | Desarrollo local, herramientas personales | Código generado por el agente, paquetes no confiables, producción |
| Riesgo con código no confiable | Alto | Contenido dentro del aislamiento |

**Criterio:** usa **sandbox** si el código del agente o sus paquetes pueden ser no confiables. Usa **LocalShell** solo si que el agente trabaje en tu máquina *es* el objetivo (asistente de programación, agente de escritorio); nunca en producción ni con entradas no confiables.

### Dos modelos de uso de sandbox
| Modelo | Dónde corre el agente | Claves API | Actualizar el agente | Fallos del sandbox |
|---|---|---|---|---|
| **Agent in Sandbox** | Dentro del sandbox | Dentro del sandbox | Reconstruir la imagen | Afectan al estado del agente |
| **Sandbox as a Tool** *(el del curso)* | Fuera, en tu host | Se quedan en el host | Fácil: solo cambias código | No afectan al estado del agente |

**Credenciales:** en *Sandbox as a Tool* la clave del LLM queda fuera del código no confiable. Para otras claves, LangSmith Sandboxes ofrece un **proxy de autenticación** (sidecar que guarda y aplica los secretos); el código del agente **nunca ve** los secretos. Es específico de LangSmith Sandboxes.

### `LocalShellBackend` en detalle
- `virtual_mode=True` (por defecto en Python): las **herramientas de archivos** quedan limitadas bajo `root_dir`. `False` permite rutas absolutas del host. *(En TypeScript el valor por defecto es `false`.)*
- ⚠️ **En ambos casos `root_dir` NO restringe `execute`.** `virtual_mode=True` **no da seguridad** si hay shell.
- **Riesgos:** ejecuta cualquier comando con tus permisos, puede leer secretos (`.env`, credenciales), cambios permanentes, consumo ilimitado de CPU/memoria/disco.
- **Salvaguardas:** HITL (muy recomendado), solo en entornos de desarrollo dedicados, sandbox para producción.

### Código base: sandbox de LangSmith como herramienta
> ⚠️ Código reescrito a partir de la lección (no literal); si difiere del fichero del repo, **manda el del repo**.

```python
from uuid import uuid4

from deepagents import create_deep_agent
from deepagents.backends.langsmith import LangSmithSandbox
from langsmith.sandbox import SandboxClient
from models import model

client = SandboxClient()
ls_sandbox = client.create_sandbox(name=f"lca-deepagents-lab-{uuid4().hex[:8]}")
print(f"Sandbox: {ls_sandbox.name}  (id: {ls_sandbox.id})")
backend = LangSmithSandbox(sandbox=ls_sandbox)

agent = create_deep_agent(model=model, backend=backend)

try:
    result = agent.invoke({"messages": [{"role": "user", "content": "..."}]})
    print(result["messages"][-1].text)
finally:
    # Los sandboxes se facturan: siempre se eliminan, aunque el agente falle
    client.delete_sandbox(ls_sandbox.name)
```
- Los archivos persisten **solo mientras exista ese sandbox**; uno nuevo está **vacío**.

### Lab 1 – Sandbox Agent (escribir → ejecutar)
**Archivo:** `python/m2/m2.3_sandbox_agent.py`

```python
SYSTEM_PROMPT = (
    "Eres un asistente de programación. Cuando te pidan ejecutar código, escribe "
    "primero el script en un archivo y luego ejecútalo. Muestra la salida en tu "
    "respuesta final."
)

agent = create_deep_agent(model=model, backend=backend, system_prompt=SYSTEM_PROMPT)

USER_TASK = (
    "Escribe un script Python que imprima los primeros 15 números de Fibonacci, "
    "guárdalo como fib.py y ejecútalo."
)
# (resto igual que el código base: try / invoke / finally delete_sandbox)
```
```bash
cd python
uv run ./m2/m2.3_sandbox_agent.py
```
**Verifica en LangSmith:** `write_file` (fib.py) → `execute` (`python fib.py`) → stdout vuelve al LLM → respuesta final. Si falla: `edit_file` + nuevo `execute` (bucle de autocorrección).
**Variantes:** frecuencia de palabras (`wordcount.py`), tabla de multiplicar (`times_table.py`).

### Lab 2 – Sales Chart Agent (subir BD → gráfico → descargar)
**Archivo:** `python/m2/m2.3_sales_agent.py` · necesita `python/m2/chinook.db`.

Patrones nuevos: **`upload_files`** (subir antes de `invoke`) y **`read`** (leer del sandbox al terminar).

```python
from pathlib import Path
from uuid import uuid4

from deepagents import create_deep_agent
from deepagents.backends.langsmith import LangSmithSandbox
from langsmith.sandbox import SandboxClient
from models import model

DB_PATH = Path(__file__).resolve().parent / "chinook.db"
SANDBOX_DB = "/chinook.db"
SANDBOX_CHART = "/genre_revenue.png"

client = SandboxClient()
ls_sandbox = client.create_sandbox(name=f"lca-deepagents-lab-{uuid4().hex[:8]}")
print(f"Sandbox: {ls_sandbox.name}  (id: {ls_sandbox.id})")
backend = LangSmithSandbox(sandbox=ls_sandbox)

# Subir la base de datos antes de que el agente empiece
upload_results = backend.upload_files([(SANDBOX_DB, DB_PATH.read_bytes())])
for r in upload_results:
    if r.error:
        raise RuntimeError(f"No se pudo subir {r.path}: {r.error}")

SYSTEM_PROMPT = (
    "Eres un analista de datos de ventas con acceso a la base de datos de la tienda "
    f"de música Chinook en {SANDBOX_DB}. Usa sqlite3 y matplotlib para responder con "
    "gráficos. El Python del sandbox está gestionado externamente, así que instala "
    "paquetes con `pip install --break-system-packages <paquete>` (por ejemplo, "
    "`pip install --break-system-packages matplotlib`). sqlite3 es parte de la "
    "biblioteca estándar: no lo instales. Cuando pidan un gráfico, escribe un script, "
    "ejecútalo y confirma que el archivo de salida se creó."
)

agent = create_deep_agent(model=model, backend=backend, system_prompt=SYSTEM_PROMPT)

USER_TASK = (
    f"Consulta la base de datos {SANDBOX_DB} para obtener los ingresos totales por "
    "género. Crea un gráfico de dona limpio con la participación de cada género en "
    "los ingresos por ventas. Agrupa en una porción 'Other' los géneros que "
    "individualmente representen menos del 3% del total. Etiqueta cada porción con "
    "el nombre del género y el porcentaje. Usa una paleta bien diferenciada, deja un "
    "centro blanco y asegúrate de que ninguna etiqueta se superponga con otra ni con "
    "el título. Añade suficiente margen superior para que el título se vea completo. "
    f"Guarda el gráfico en {SANDBOX_CHART}."
)

try:
    result = agent.invoke({"messages": [{"role": "user", "content": USER_TASK}]})
    print(result["messages"][-1].text)

    # Leer el PNG del sandbox y guardarlo en local
    png_bytes = ls_sandbox.read(SANDBOX_CHART)
    out_path = Path(__file__).parent / "genre_revenue.png"
    out_path.write_bytes(png_bytes)
    print(f"Gráfico guardado en {out_path}")
finally:
    client.delete_sandbox(ls_sandbox.name)
```
```bash
cd python
uv run ./m2/m2.3_sales_agent.py
# abre m2/genre_revenue.png  (en WSL: explorer.exe m2/genre_revenue.png)
```
**Salida de referencia:** ingresos totales ≈ $2,328.60 — Rock 35.5 %, Latin 16.4 %, Metal 11.2 %, Alternative & Punk 10.4 %, TV Shows 4.0 %, Jazz 3.4 %, Other (<3 %) 19.1 %.

**Timeouts (importante):**
- Subir `timeout=` en `models.py` **no ayuda** (solo limita la llamada al LLM).
- Crear sandbox: hasta 30 s (`create_sandbox(..., timeout=30)`). `execute`: máx. 30 min por comando. **Inactividad: 5 min sin salida mata el comando.**
- `pip install` + generar el gráfico es lo más probable que supere el límite de inactividad. Mira el error exacto en la traza de LangSmith.

### Quiz (respuestas)
1. pytest falla con `execute`, ¿qué recibe el agente? → **C**: salida combinada + código de salida distinto de cero.
2. `LocalShellBackend(root_dir=...)`, `read_file('/etc/hosts')` y `execute('cat /etc/hosts')` → **B**: `read_file` se queda en `root_dir`, pero `execute` puede mostrar el archivo del host.
3. Igual en TypeScript con `virtualMode: true` → **B**.
4. ¿Por qué ejecutar el agente en el host y llamar al sandbox como tool? → **B**: actualizar el agente no obliga a reconstruir una imagen.
5. El sandbox nuevo no tiene `chinook.db` → **A**: `backend.upload_files()` antes de invocar.
6. Un compañero propone `LocalShellBackend` + `virtual_mode` para scripts de usuarios → **D**: `execute` corre con permisos del host; la raíz solo limita las herramientas de archivos.

### Homework – Persistencia en tu propio sandbox
**Archivo:** `python/m2/m2.3_homework.py` (solución: `m2.3_homework_filled.py`, lluvia mensual en gráfico de barras).
Envía **dos tareas separadas** al mismo sandbox y comprueba que el sistema de archivos persiste entre `invoke()`.
- **TODO 1:** system prompt con persona y reglas (escribir a archivo antes de ejecutar; `pip install --break-system-packages`; usar matplotlib).
- **TODO 2:** `TASK_ONE` genera datos y los guarda en un archivo; `TASK_TWO` **lee ese mismo archivo** (sin regenerar) y crea un gráfico.
- **TODO 3:** `CHART_PATH` = la ruta exacta indicada en `TASK_TWO`, para poder leer la imagen.

> Esqueleto orientativo (no es del curso):
```python
SYSTEM_PROMPT = "TODO"
TASK_ONE = "TODO"
TASK_TWO = "TODO"
CHART_PATH = "/TODO.png"

client = SandboxClient()
ls_sandbox = client.create_sandbox(name=f"lca-deepagents-hw-{uuid4().hex[:8]}")
backend = LangSmithSandbox(sandbox=ls_sandbox)
agent = create_deep_agent(model=model, backend=backend, system_prompt=SYSTEM_PROMPT)

try:
    agent.invoke({"messages": [{"role": "user", "content": TASK_ONE}]})
    agent.invoke({"messages": [{"role": "user", "content": TASK_TWO}]})
    Path(__file__).parent.joinpath("homework_chart.png").write_bytes(ls_sandbox.read(CHART_PATH))
finally:
    client.delete_sandbox(ls_sandbox.name)
```
```bash
cd python
uv run ./m2/m2.3_homework.py
```

**Extensión opcional (sin sandbox, ⚠️ corre en tu máquina):** `create_deep_agent(model=model, backend=LocalShellBackend(root_dir=..., virtual_mode=True), interrupt_on={"execute": {"allowed_decisions": ["approve", "reject"]}}, checkpointer=MemorySaver())` con un directorio `sandbox_scratch` dedicado. Tarea 1: `write_file` dentro del directorio. Tarea 2: `execute` de algo inofensivo **fuera** de `root_dir` (p. ej. `pwd`), leyendo el comando antes de aprobar. Rechaza una vez un `execute` y observa la reacción. Reutiliza el bucle de aprobación de la Lección 8 del Módulo 1.

### Problemas frecuentes
| Problema | Causa | Solución |
|---|---|---|
| El agente no encuentra la BD | Sandbox nuevo vacío | `upload_files` antes de `invoke` |
| Timeout en `pip install`/gráfico | Límite de inactividad de 5 min | Revisa la traza; no subas el `timeout=` del modelo |
| Timeout al crear sandbox | Espera de 30 s | Aumenta `timeout` en `create_sandbox` |
| `pip install` falla (entorno gestionado) | Python externamente gestionado | `--break-system-packages` |
| Intenta instalar sqlite3 | Es de la biblioteca estándar | No lo instales |
| El sandbox sigue facturándose | No se eliminó | `try/finally` + `delete_sandbox` |
| Creías que `root_dir` protegía el host | `execute` no está limitado | Sandbox para código no confiable |

**Docs:** [Sandboxes](https://docs.langchain.com/oss/python/deepagents/sandboxes) · [LangSmith Sandboxes](https://docs.langchain.com/langsmith/sandboxes) · [Sandbox Auth Proxy](https://docs.langchain.com/langsmith/sandbox-auth-proxy) · [Managing secrets](https://docs.langchain.com/oss/python/deepagents/going-to-production#managing-secrets) · Blog: [The two patterns by which agents connect sandboxes](https://www.langchain.com/blog/the-two-patterns-by-which-agents-connect-sandboxes)

---

## Lección 4 · Intérprete

### Objetivos
- Entender qué es un intérprete y en qué se diferencia de un backend con shell.
- Usar la herramienta `eval` que añade `CodeInterpreterMiddleware`.
- Conocer las limitaciones de **QuickJS**.
- Aplicar **Programmatic Tool Calling (PTC)** para encadenar tools dentro de un solo `eval`.
- Decidir cuándo usar intérprete y cuándo shell/sandbox.

### Conceptos
- **Intérprete:** runtime **JavaScript (QuickJS)** dentro del propio proceso del agente; sin servicio externo ni infraestructura. El LLM escribe código, el intérprete lo ejecuta y devuelve el resultado real.
- **`eval`:** única herramienta nueva; recibe una cadena de JS. El resultado de la **última expresión** más cualquier `console.log` vuelve al LLM.
- **Disponible:** `map/filter/reduce/sort/flat/find`, `Map`, `Set`, `JSON`, `Math`, `Promise`, `Date`, `console.log`, métodos de string/number, desestructuración, `async/await`.
- **No disponible directamente:** `fs`, `fetch`, APIs de Node, paquetes npm.
- **Estado:** las variables de un `eval` siguen disponibles en el siguiente (mismo turno). En Python, con la configuración por defecto, también entre `invoke` del mismo hilo (requiere checkpointer).
- **Límites:** tiempo, memoria, tamaño de salida y número de llamadas PTC.

### Casos de uso
1. **Transformación de datos:** ordenar, agrupar, agregar o reformatear datos que el agente ya tiene en contexto; más fiable que pedir al LLM cálculos en prosa.
2. **PTC (el más potente):** el JS llama directamente a las tools del agente y **los resultados intermedios nunca entran en el contexto del LLM**. Sin PTC cada resultado es un mensaje nuevo (más contexto, latencia y coste).
   - Las tools se exponen como funciones asíncronas `tools.<nombreEnCamelCase>(input)`.
   - Los resultados llegan como **string** → usa `JSON.parse()` si la tool devuelve JSON.
   - ⚠️ **Solo son invocables desde JS las tools listadas en `ptc`**. Mantén la lista lo más corta posible.

### Intérprete vs backend con shell/sandbox
| Aspecto | Intérprete | Shell / sandbox |
|---|---|---|
| Lenguaje | JavaScript (QuickJS) | Cualquier comando/runtime |
| Librerías | Solo biblioteca estándar de JS (+ tools permitidas) | Paquetes del entorno |
| Archivos | Sin API directa; vía tools permitidas | Tools de archivos y shell |
| Red | Sin API directa; vía tools permitidas | Según el backend |
| Infraestructura | Integrado en el proceso | Shell local o sandbox externo |
| Estado | Persiste entre `eval` | Persiste en el workspace |
| Ideal para | Cálculo, bucles, orquestación PTC | Scripts, paquetes, E/S, builds, tests |

**Regla práctica:** intérprete para **lógica y orquestación**; backend/sandbox cuando necesites **paquetes, archivos, red o comandos arbitrarios**.

### Configuración
Se añade `CodeInterpreterMiddleware` (de `langchain_quickjs`) en `middleware` de `create_deep_agent`; PTC se activa con `ptc=[...]`. El middleware inyecta `eval` y añade instrucciones al system prompt sobre cómo usarla.
> Si el modelo no usa PTC (llama a la tool directamente), el cumplimiento depende del prompt: refuerza las instrucciones o usa un modelo más capaz y revisa la traza en LangSmith.

### Lab 1 – Fibonacci con `eval`
**Archivo:** `python/m2/m2.4_eval_agent.py`
> Esquema (no literal): `agent = create_deep_agent(model=model, middleware=[CodeInterpreterMiddleware()])`, sin tools extra; se pide al agente que use `eval` para los 15 primeros Fibonacci y se imprime el último mensaje.

```bash
cd python
uv run ./m2/m2.4_eval_agent.py
```
**Esperado:** `[0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377]`. En LangSmith: **una** llamada a `eval`, sin sandbox.

### Lab 2 – PTC con Chinook
**Archivo:** `python/m2/m2.4_interpreter_agent.py` (necesita `chinook.db` en `python/m2/`).

Tarea (consultas **dependientes**): artista más vendido → su álbum más vendido → pista más comprada de ese álbum → nº de clientes distintos que la compraron.
- Tool `query_chinook`: SQL de solo lectura sobre `chinook.db`, devuelve JSON como texto.
- **Agente con intérprete:** `CodeInterpreterMiddleware(ptc=["query_chinook"])` + system prompt que pide encadenar consultas dentro de un único `eval`.
- **Agente sin intérprete:** mismas tools y prompt base, sin middleware.
- Ejecuta ambos con la misma tarea y un `thread_id` único por `invoke`.

```bash
cd python
uv run ./m2/m2.4_interpreter_agent.py
```
**Esperado (ejemplo):** Iron Maiden → *The X Factor* → *The Aftermath* → 2 clientes distintos.
**Observa en LangSmith:** con intérprete **1 `eval`** (4 consultas dentro) y **2 viajes** al LLM; sin intérprete **5 viajes** (uno por consulta + respuesta final).

### Quiz (respuestas)
1. Sin PTC 3 llamadas a `query_chinook`; con PTC dentro de `eval`, ¿qué cambia en el contexto? → **D**: solo llega el resultado de `eval`; los intermedios pueden quedarse en JS.
2. PTC solo permite `query_chinook`; ¿puede el JS llamar a `send_email`? → **B**: no, solo las tools de la lista PTC.
3. `fetch()` dentro de `eval` → **A**: falla (no hay API de red); expón una tool de tipos de cambio vía PTC.
4. `const totals = {rock: 120}` en un `eval` y leerlo dos `eval` después → **C**: funciona, las variables de nivel superior persisten.

### Homework
**Archivo:** `python/m2/m2.4_homework.py` (solución: `m2.4_homework_filled.py`, ingresos por país y artista/pista más vendidos, con comprobación SQL independiente).
- **TODO 1:** escribe tu propia pregunta en lenguaje natural sobre Chinook (mejor con 2–3 pasos dependientes).
- **TODO 2:** escribe `eval_answer(...)` que compruebe **de forma independiente** si la respuesta es correcta (re-ejecutar tu SQL y comparar, buscar un número/palabra clave esperado, o imprimir ambos resultados).
```bash
cd python
uv run ./m2/m2.4_homework.py
```
**Extensión opcional:** nuevo archivo con `tools=[query_chinook, tu_otra_herramienta]` y `CodeInterpreterMiddleware(ptc=["query_chinook"])`. Añade una tool sin relación (p. ej. `convert_currency(amount, rate)` simulada) **sin** ponerla en `ptc`; pide al agente llamarla **dentro de `eval()`** (vía `globalThis.tools`) y comprueba que falla.

### Problemas frecuentes
| Síntoma | Causa | Solución |
|---|---|---|
| `fetch`/`fs` no existen | QuickJS no expone red ni archivos | Exponer una tool vía `ptc` |
| La tool no aparece en `tools.` | No está en `ptc` | Añadirla a `ptc=[...]` |
| El modelo llama a la tool directamente | PTC depende del prompt | Reforzar instrucciones / modelo más capaz; revisar traza |
| Variables que desaparecen entre turnos | Estado limitado al turno (TS) o al checkpointer (Python) | Pasar los valores necesarios |
| Bucle infinito / salida enorme | Límites de ejecución | Acotar bucles y resultados |

**Lectura opcional (no evaluada):** *The Bitter Lesson of Tool Calling* (PTC vs llamadas JSON nativas en 14 modelos, BFCL v4).
**Docs:** [Interpreters](https://docs.langchain.com/oss/python/deepagents/interpreters) · [QuickJS](https://bellard.org/quickjs/) · [Lección online](https://langchain-ai.github.io/lca-lessons/deepagents/m2/m2.4-interpreter.html)

---

## Resumen del Módulo 2 (chuleta)

| Concepto | Idea clave | Código |
|---|---|---|
| Entorno | Archivos (siempre) + shell (opcional) + intérprete (opcional) | — |
| Backend | Implementa archivos y shell; las tools no cambian | `backend=...` |
| StateBackend | Por defecto, archivos temporales del hilo | `StateBackend()` |
| FilesystemBackend | Disco real bajo `root_dir` | `FilesystemBackend(root_dir=..., virtual_mode=True)` |
| CompositeBackend | Enruta prefijos a backends distintos | `CompositeBackend(default=..., routes={...})` |
| Permisos | En código (no en prompt); gana la primera regla; sin coincidencia = permitido | `FilesystemPermission(operations, paths, mode)` |
| `execute` | Solo con backend con shell; devuelve salida + código de salida | — |
| LocalShell | Sin aislamiento; `root_dir` **no** limita `execute` | `LocalShellBackend` |
| Sandbox | Aislado; sube archivos con `upload_files`, lee con `read`; **elimínalo** | `LangSmithSandbox` + `try/finally` |
| Intérprete | JS en QuickJS; tool `eval`; estado persistente | `CodeInterpreterMiddleware()` |
| PTC | JS llama a tools de la lista `ptc`; resultados intermedios fuera del contexto | `ptc=["query_chinook"]` |

## Lista de comprobación del módulo
- [ ] Vídeo de introducción del Módulo 2 visto
- [ ] Lección 1 + quiz
- [ ] Lección 2: lab de permisos (leer OK, escribir bloqueado) + quiz
- [ ] Lección 3: Lab 1 (fib.py) y Lab 2 (gráfico de dona) + quiz + homework
- [ ] Lección 3: comprobado que no quedan sandboxes activos en LangSmith
- [ ] Lección 4: Lab 1 (`eval`) y Lab 2 (PTC vs sin PTC) + quiz + homework
- [ ] Encuesta de feedback del Módulo 2

**Siguiente:** Módulo 3 · Gestión de contexto (resumen y *offload*, *skills*, memoria).

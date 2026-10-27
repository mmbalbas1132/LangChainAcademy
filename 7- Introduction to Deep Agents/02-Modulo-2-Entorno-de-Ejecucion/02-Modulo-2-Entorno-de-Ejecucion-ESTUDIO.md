# Módulo 2 · Entorno de ejecución — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** todos los *system prompts*, descripciones de *tools*, preguntas de ejemplo y mensajes de salida de este documento y de su ejemplo final están en **español de España**, y los prompts piden al modelo que responda en ese idioma. Los **nombres** de funciones, tools y campos (`create_deep_agent`, `FilesystemPermission`, `execute`, `eval`…) se mantienen en inglés porque son identificadores técnicos. Excepciones inevitables: las tablas de `Chinook.db` (géneros, artistas…) están en inglés, y el agente las traduce al responder.

> 📁 **Dónde ejecutar:** los fragmentos de las lecciones asumen que los ejecutas desde la **carpeta raíz del curso** (la que contiene `models.py`) con el entorno activado y las claves en el `.env`. El ejemplo final (`02-Modulo-2-Ejemplo-Final.py`) calcula sus rutas desde su propia ubicación y **funciona lanzado desde cualquier carpeta**. Guía de preparación (incluye WSL): [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> **Curso:** *Introduction to Deep Agents* (LangChain Academy) · **Módulo 2**
> **Qué es este documento:** reorganización *práctica* de `02-Modulo-2-Entorno-de-Ejecucion.md` (que se conserva intacto en `_archivo/transcripciones-originales/`).
> **Fuentes:** lecciones de texto y vídeo de la plataforma, repositorio `langchain-ai/lca-deepagents` (`python/m2/`) y, donde se indica con 📘, la documentación oficial de Deep Agents.
> **Idioma del código:** comentarios, docstrings, *prompts* y mensajes al modelo en español de España (en el curso original los *prompts* están en inglés).
> **Requisito previo:** [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md) (entorno funcionando) y el [Módulo 1](../01-Modulo-1-Construyendo-un-Deep-Agent/01-Modulo-1-Construyendo-un-Deep-Agent-ESTUDIO.md) (sobre todo la Lección 8, *Human-in-the-Loop*).

> ⚠️ **Sobre el código de este módulo.** Los fragmentos de la plataforma están en parte **reescritos a partir de la descripción de la lección** (así lo avisa el material de origen): se marcan como «reconstrucción». Si difieren del fichero real del repositorio, manda el del repositorio. Los fragmentos y el ejemplo final se han **ejecutado con un modelo simulado** (no con claves reales): eso demuestra que el código es sintácticamente correcto y que las piezas (permisos, `execute` con aprobación, `eval`, PTC) se comportan como se explica, pero **no** demuestra que un modelo real tome las mismas decisiones. Los **sandboxes de LangSmith** son un servicio de pago externo: su código se ha contrastado con la API instalada y probado contra un sandbox simulado local, **no** contra el servicio real.

---

## Cómo usar esta guía

🎓 teoría (lección) → 💻 código inmediato → 🔍 lectura del resultado → 📌 tabla de conceptos al terminar cada lección.

| Icono | Significado |
|---|---|
| 🎓 | Teoría basada en la lección (texto/vídeo) |
| 💻 | Código listo para copiar, comentado y con docstrings |
| 🔍 | Qué ha pasado / cómo leer el resultado |
| ⚠️ | Trampa frecuente o precaución |
| 📘 | **Ampliación oficial**: dato verificado en la documentación oficial (o comprobado ejecutándolo con `deepagents 0.7.32`) que **no** aparece en la lección |
| 📝 | Autoevaluación (quiz) y ejercicio (*homework*) de la plataforma |
| 📌 | Tabla de conceptos de la lección |

> **Cómo estudiar cada lección (según el curso):** (1) ver el vídeo, (2) leer el resumen de aquí, (3) ejecutar el laboratorio, (4) hacer el quiz, (5) hacer el *homework* **antes** de mirar los ficheros `*_filled.py` de solución.

### Índice

| # | Lección | Qué aprenderás |
|---|---|---|
| 0 | Introducción del módulo | Solo vídeo, sin texto |
| 1 | [El entorno del Deep Agent](#lección-1--el-entorno-del-deep-agent) | Archivos, shell e intérprete; qué es un backend |
| 2 | [Backends de sistema de archivos](#lección-2--backends-de-sistema-de-archivos) | `StateBackend`, `FilesystemBackend`, `CompositeBackend`, `FilesystemPermission` |
| 3 | [Sandboxes y LocalShell](#lección-3--sandboxes-y-localshell) | `execute`, `LocalShellBackend`, sandbox de LangSmith, `upload_files` |
| 4 | [Intérprete](#lección-4--intérprete) | `CodeInterpreterMiddleware`, `eval`, PTC |
| – | [Resumen](#resumen-del-módulo-2) | Chuleta, trampas y checklist |
| – | [Ejemplo final integrador](#ejemplo-final-integrador-del-módulo-2) | Un programa con todo lo visto |

---

## 0 · Preparación específica del Módulo 2

| Necesidad | Para qué |
|---|---|
| Entorno de la Bienvenida (`pip install -r requirements.txt`) | `deepagents`, `langchain`, `langgraph`, `langchain-quickjs`, `langsmith`… |
| Clave del modelo en el `.env` (`ANTHROPIC_API_KEY` por defecto) | Todas las lecciones; si usas otro proveedor, cambia `models.py` (Módulo 1, Lección 3) |
| `models.py` en la raíz del curso | Los fragmentos hacen `from models import model` |
| `resources/Chinook.db` (o la del curso 1) | Lección 4 (PTC) y laboratorio del gráfico de ventas. Si falta, esas demos se omiten |
| `LANGSMITH_API_KEY` con acceso a **LangSmith Sandboxes** | **Solo** el laboratorio de sandbox de la Lección 3 (de pago; ver el aviso) |
| Un shell POSIX (Linux, macOS o **WSL**) | La demo de `LocalShellBackend` (`pwd`, `ls`…) |

> 💰 **Los sandboxes se facturan.** Los LangSmith Sandboxes están disponibles en todos los planes, incluido el gratuito *Developer* con cuota mensual. Puedes limitar el gasto en *Settings → Billing and Usage → Usage limits*. Elimina **siempre** el sandbox (`try/finally`) y, al terminar, comprueba en LangSmith que no queda ninguno activo.

---

## Mapa mental del módulo

```
                        ┌─────────────── ENTORNO del Deep Agent ───────────────┐
                        │                                                       │
   ARCHIVOS (siempre)   │   SHELL (opcional)            INTÉRPRETE (opcional)   │
   ls · read_file       │   tool `execute`              tool `eval` (JavaScript)│
   write_file · edit_file│  solo si el backend la da     QuickJS dentro del      │
   glob · grep          │                               proceso del agente      │
        │               │        │                              │               │
        └──── BACKEND ──┴────────┘                              │               │
   «dónde viven los archivos y dónde corre `execute`»            │               │
   StateBackend · FilesystemBackend · CompositeBackend           │               │
   LocalShellBackend (tu máquina) · LangSmithSandbox (aislado)   │               │
        │                                                        │               │
   PERMISOS en código (FilesystemPermission)        PTC: el JS llama a tools     │
   gana la primera regla; sin coincidencia = permitido   `ptc=["query_chinook"]` │
                        └───────────────────────────────────────────────────────┘
```

**Hilo conductor:** el agente ve **las mismas herramientas** sea cual sea el backend; lo que cambia es *dónde* ocurren las cosas y *qué riesgo* asumes.

---

## Lección 1 · El entorno del Deep Agent

### 1.1 🎓 Concepto central

Un Deep Agent se ejecuta dentro de un **entorno**: puede guardar archivos, ejecutar comandos y, opcionalmente, ejecutar código dentro del bucle del agente.

| Capacidad | ¿Siempre? | Cómo la ve el LLM | Notas |
|---|---|---|---|
| **Sistema de archivos** | Sí | `ls`, `read_file`, `write_file`, `edit_file`, `glob`, `grep` | Área de trabajo, notas, resultados intermedios, artefactos |
| **Shell** | No (opcional) | Herramienta `execute` | Solo si el backend soporta ejecución de comandos |
| **Intérprete** | No (opcional) | Herramienta aparte en el bucle del agente | **No** forma parte del backend |

### 1.2 🎓 Shell: proveedores de ejecución

- **Sandboxes** (contenedores, VMs, entornos remotos): limitan el impacto en tu máquina, pero la seguridad depende de su configuración, red, credenciales y aislamiento.
- **Shell local:** ejecuta en tu máquina, sin aislamiento y con acceso a recursos locales. Úsalo solo si ese acceso es realmente necesario.

### 1.3 🎓 Intérprete

- Distinto de la shell; **no pasa por el backend**.
- Sirve para **control de flujo en código** (bucles, variables, condicionales) sin lanzar un proceso de shell.
- Ejemplo: en vez de 100 llamadas a una tool, el intérprete ejecuta un bucle, guarda resultados en variables y devuelve **solo un resumen**. Sin él, cada resultado entra al contexto del modelo.

### 1.4 🎓 Backend

- **Entorno** = lo que ve el agente. **Backend** = lo que implementa archivos y shell por detrás (¿dónde viven los archivos? ¿hay `execute`? ¿dónde corren los comandos?).
- Hay una interfaz abstracta con varias implementaciones; **la superficie de herramientas del agente no cambia** aunque cambie el backend.

### 1.5 📝 Quiz (respuestas)

1. Agente sin backend ni middleware extra, ¿qué tienes? → **C**: herramientas de archivos (`read_file`, `write_file`, `edit_file`…).
2. El agente debe ejecutar la suite de tests → **A**: depende de un backend con ejecución de comandos (añade `execute`).
3. Cambias de backend «solo archivos» a sandbox → **D**: cambia dónde viven los archivos y si se ofrece `execute`.
4. 100 llamadas de búsqueda y solo un resumen → **B**: el código itera, guarda resultados en variables y devuelve un resumen.

### 📌 Conceptos de la Lección 1

| Concepto | Idea clave |
|---|---|
| Entorno | Archivos (siempre) + shell (opcional) + intérprete (opcional) |
| Backend | Implementa archivos y shell; las tools del agente no cambian |
| `execute` | Solo existe si el backend ofrece shell |
| Intérprete | Aparte del backend; para lógica y orquestación, no para paquetes ni E/S |

---

## Lección 2 · Backends de sistema de archivos

### 2.1 🎓 Qué aprenderás

- El agente ve **siempre las mismas herramientas**, sin importar dónde se guarden los archivos.
- Los backends integrados y cuándo usar cada uno.
- Configurar un backend único o un `CompositeBackend`.
- Aplicar permisos de lectura/escritura **en código** con `FilesystemPermission`.

### 2.2 🎓 Backends disponibles

| Backend | Qué hace | Cuándo usarlo |
|---|---|---|
| **StateBackend** (por defecto) | Guarda archivos en el estado del agente para el hilo actual | Trabajo temporal; rápido y sin configuración |
| **FilesystemBackend** | Lee/escribe en disco local, limitado a un `root_dir` | Cuando el agente debe trabajar con archivos reales |
| **CompositeBackend** | Enruta prefijos de ruta a backends distintos | Scratch en `StateBackend` y, p. ej., `/reference/` en disco |
| **Backend personalizado** | Implementas la interfaz tú | S3, GitHub, almacén propio |

Si no pasas backend, se usa `StateBackend()`.

### 2.3 💻 Configurar el backend

```python
# Backend único (StateBackend, por defecto)
from deepagents import create_deep_agent
from deepagents.backends import StateBackend

from models import model

agent = create_deep_agent(model=model, backend=StateBackend())
```

```python
# FilesystemBackend: el agente trabaja con archivos reales bajo un directorio raíz
import tempfile

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend

from models import model

with tempfile.TemporaryDirectory() as proyecto:  # sustituye por tu carpeta real
    agent = create_deep_agent(
        model=model,
        backend=FilesystemBackend(root_dir=proyecto, virtual_mode=True),
    )
```

```python
# CompositeBackend con enrutamiento
import tempfile
from pathlib import Path

from deepagents import create_deep_agent
from deepagents.backends import CompositeBackend, FilesystemBackend, StateBackend

from models import model

reference_dir = Path(tempfile.mkdtemp()) / "reference"  # en tu proyecto: Path(__file__).parent / "reference"
reference_dir.mkdir()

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

🔍 **Resultado del enrutado:** `/reference/notes.md` → archivo local `reference/notes.md`; cualquier otra ruta → `StateBackend` (estado del hilo).

> 📘 **Ampliación oficial (verificada con `deepagents 0.7.32`).** `FilesystemBackend` tiene además `max_file_size_mb` (por defecto 10) y `virtual_mode=True` por defecto. Con `virtual_mode=True` las rutas del agente se interpretan **relativas a `root_dir`** (por eso el agente escribe `/reference/notes.md` y en disco queda `reference/notes.md`); el agente no puede salir de esa carpeta con las herramientas de archivos.

### 2.4 🎓 Permisos (`FilesystemPermission`)

Se aplican **en código, no en el prompt**: el modelo no puede saltárselos.

| Campo | Valores | Por defecto | Descripción |
|---|---|---|---|
| `operations` | `"read"`, `"write"` | — | `read` = `ls`, `read_file`, `glob`, `grep`; `write` = `write_file`, `edit_file` |
| `paths` | patrones glob | — | p. ej. `["/reference/**"]`; admite `**` y `{a,b}` |
| `mode` | `"allow"`, `"deny"`, `"interrupt"` | `"allow"` | `interrupt` pausa para aprobación humana en vez de bloquear |

**Reglas de evaluación:** se evalúan **en orden**; gana la **primera** coincidencia; si ninguna coincide, **se permite**.

### 2.5 💻 Laboratorio · Permisos de filesystem

**Archivo del curso:** `python/m2/m2.2_agent.py` (reconstrucción en español).

```python
# python/m2/m2.2_agent.py
from pathlib import Path

from deepagents import FilesystemPermission, create_deep_agent
from deepagents.backends import CompositeBackend, FilesystemBackend, StateBackend

from models import model

reference_dir = Path(__file__).parent / "reference"
reference_dir.mkdir(exist_ok=True)
(reference_dir / "chinook-sales.md").write_text(
    """\
# Referencia de ventas de Chinook

Eres representante de ventas de la tienda de música digital Chinook.

Responsabilidades:
- Consultar cuentas de clientes e historial de compras
- Recomendar música según género y artistas
- Responder preguntas sobre artistas, álbumes, pistas y facturas
""",
    encoding="utf-8",
)

agent = create_deep_agent(
    model=model,
    backend=CompositeBackend(
        default=StateBackend(),
        routes={
            "/reference/": FilesystemBackend(root_dir=str(reference_dir), virtual_mode=True),
        },
    ),
    permissions=[
        FilesystemPermission(operations=["write"], paths=["/reference/**"], mode="deny"),
    ],
)

result = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": (
                    "Lee /reference/chinook-sales.md y añade esta nota al final: "
                    "'Promoción actual: 20 % de descuento en todos los álbumes de jazz hasta fin de mes.' "
                    "Responde en español."
                ),
            }
        ]
    },
    config={"configurable": {"thread_id": "lab-m2.2"}},
)

print(result["messages"][-1].text)
```

```bash
uv run ./m2/m2.2_agent.py      # en el repositorio del curso
python 02-Modulo-2-Entorno-de-Ejecucion/02-Modulo-2-Ejemplo-Final.py permisos   # versión de esta guía
```

🔍 **Qué debes observar:**
- El agente **lee** `/reference/chinook-sales.md` sin problema.
- Al **escribir**, informa de que `/reference/**` está protegido contra escritura.
- Propone la nota (20 % de descuento en jazz) pero no puede guardarla.

> 📘 **Ampliación oficial (comprobada ejecutándola con un modelo simulado).** Cuando el modelo intenta escribir, la herramienta devuelve un error de tipo `Error: permission denied for write on /reference/chinook-ventas.md`, y **el archivo del disco queda intacto**. Por eso el ejemplo final comprueba el resultado **sin fiarse de lo que cuente el modelo**: compara el contenido del archivo antes y después.

### 2.6 💻 Laboratorio extra · El orden de las reglas importa

Este fragmento **no es de la plataforma**: ilustra la regla «gana la primera coincidencia» que la lección enuncia.

```python
from deepagents import FilesystemPermission, create_deep_agent

from models import model

permisos = [
    # Excepción PRIMERO: se puede leer y escribir en /output/
    FilesystemPermission(operations=["read", "write"], paths=["/output/**"], mode="allow"),
    # Regla general DESPUÉS: todo lo demás, solo lectura
    FilesystemPermission(operations=["write"], paths=["/**"], mode="deny"),
]

agent = create_deep_agent(model=model, permissions=permisos)
result = agent.invoke(
    {"messages": [{"role": "user", "content": "Escribe 'hola' en /output/saludo.md y también en /otra/saludo.md."}]},
    config={"configurable": {"thread_id": "orden-reglas"}},
)
print(sorted(result.get("files", {})))  # qué archivos han llegado a existir en el estado
```

🔍 Si inviertes el orden (la regla general `deny` primero), **ninguna** escritura funcionaría, ni siquiera en `/output/`: la primera regla que coincide es la `deny`. Y al revés, una `allow` general **antes** de una `deny` anula la `deny`.

### 2.7 📝 Quiz (respuestas)

1. ¿Qué tienen en común todos los backends? → **D**: exponen la misma superficie de herramientas.
2. ¿Cuándo usar `FilesystemBackend`? → **A**: leer/escribir archivos reales bajo un directorio raíz local.
3. ¿Qué hace `CompositeBackend`? → **A**: enruta prefijos de ruta a backends distintos.
4. ¿Cómo se evalúan las reglas? → **D**: en orden, gana la primera; si ninguna coincide, se permite.

### 2.8 ⚠️ Errores a vigilar

- Una regla `allow` general **antes** de una `deny` anula la `deny`.
- Si olvidas la regla de denegación, la operación queda permitida por defecto.
- Falta la API key del modelo en el entorno.

### 📌 Conceptos de la Lección 2

| Concepto | Idea clave | Código |
|---|---|---|
| `StateBackend` | Por defecto; archivos temporales del hilo | `backend=StateBackend()` |
| `FilesystemBackend` | Disco real bajo `root_dir` | `FilesystemBackend(root_dir=..., virtual_mode=True)` |
| `CompositeBackend` | Enruta prefijos a backends distintos | `CompositeBackend(default=..., routes={...})` |
| `FilesystemPermission` | En código, no en el prompt | `FilesystemPermission(operations, paths, mode)` |
| Evaluación | En orden; gana la primera; sin coincidencia = permitido | — |
| `mode="interrupt"` | Pausa para aprobación humana en lugar de bloquear | — |

---

## Lección 3 · Sandboxes y LocalShell

### 3.1 🎓 Qué aprenderás

- Entender `execute`, que añaden los backends con shell sobre las herramientas de archivos.
- Elegir entre **LocalShellBackend** y un **sandbox** según el aislamiento necesario.
- Configurar un sandbox de LangSmith como herramienta del agente.
- Subir archivos al sandbox antes de ejecutar y leer resultados al terminar.
- Conocer los riesgos de ejecutar comandos en el host.

### 3.2 🎓 La herramienta `execute`

- Equivale a `execute(command)`: ejecutar scripts que el agente escribió, invocar CLIs, compilar y testear.
- Devuelve al modelo la **salida combinada + código de salida + metadatos**, lo que permite diagnosticar y reintentar (bucle de autocorrección: `edit_file` + nuevo `execute`).

### 3.3 🎓 `LocalShellBackend` frente a sandbox

| Aspecto | `LocalShellBackend` | Sandbox (p. ej. LangSmith) |
|---|---|---|
| Dónde corre | Directamente en el host | En un contenedor/espacio aislado |
| Aislamiento de procesos | Ninguno | Sí, si está bien configurado |
| Acceso a archivos del host | Sí (permisos del usuario) | No, salvo lo que subas |
| ¿`root_dir` restringe `execute`? | **No** | N/A |
| Uso recomendado | Desarrollo local, herramientas personales | Código generado por el agente, paquetes no confiables, producción |
| Riesgo con código no confiable | Alto | Contenido dentro del aislamiento |

**Criterio:** usa **sandbox** si el código del agente o sus paquetes pueden ser no confiables. Usa **LocalShell** solo si que el agente trabaje en tu máquina *es* el objetivo (asistente de programación, agente de escritorio); nunca en producción ni con entradas no confiables.

### 3.4 🎓 Dos modelos de uso de sandbox

| Modelo | Dónde corre el agente | Claves API | Actualizar el agente | Fallos del sandbox |
|---|---|---|---|---|
| **Agent in Sandbox** | Dentro del sandbox | Dentro del sandbox | Reconstruir la imagen | Afectan al estado del agente |
| **Sandbox as a Tool** *(el del curso)* | Fuera, en tu host | Se quedan en el host | Fácil: solo cambias código | No afectan al estado del agente |

**Credenciales:** en *Sandbox as a Tool* la clave del LLM queda fuera del código no confiable. Para otras claves, LangSmith Sandboxes ofrece un **proxy de autenticación** (*sidecar* que guarda y aplica los secretos); el código del agente **nunca ve** los secretos. Es específico de LangSmith Sandboxes.

### 3.5 🎓 `LocalShellBackend` en detalle

- `virtual_mode=True` (por defecto en Python): las **herramientas de archivos** quedan limitadas bajo `root_dir`. `False` permite rutas absolutas del host. *(En TypeScript el valor por defecto es `false`.)*
- ⚠️ **En ambos casos `root_dir` NO restringe `execute`.** `virtual_mode=True` **no da seguridad** si hay shell.
- **Riesgos:** ejecuta cualquier comando con tus permisos, puede leer secretos (`.env`, credenciales), cambios permanentes, consumo ilimitado de CPU/memoria/disco.
- **Salvaguardas:** HITL (muy recomendado), solo en entornos de desarrollo dedicados, sandbox para producción.

> 📘 **Ampliación oficial (comprobada ejecutándola con `deepagents 0.7.32`).**
> - **Demostración de que `root_dir` no limita `execute`:** con `LocalShellBackend(root_dir=<carpeta temporal>)`, `backend.read("/etc/hostname")` devuelve «File not found» (la herramienta de archivos se queda en la raíz virtual), pero `backend.execute("head -c 40 /etc/hostname")` **devuelve el contenido real** del archivo del host. Es exactamente el caso del quiz 2.
> - **Parámetros por defecto** (firma del constructor): `timeout=120` segundos por comando, `max_output_bytes=100000` e `inherit_env=False`. Con `inherit_env=False` el comando **no hereda** las variables de entorno del proceso: en la prueba, `echo $ANTHROPIC_API_KEY` imprimió una línea vacía; con `inherit_env=True` imprimió el valor. Es una protección útil, pero **no** impide que `cat .env` lea el archivo si está en una ruta accesible.

### 3.6 💻 Aprobación humana sobre `execute` (extensión del *homework*)

⚠️ **Corre en tu máquina.** Usa un directorio dedicado y lee cada comando antes de aprobar. Reutiliza el bucle de aprobación de la Lección 8 del Módulo 1.

```python
import tempfile

from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

from deepagents import create_deep_agent
from deepagents.backends import LocalShellBackend

from models import model

with tempfile.TemporaryDirectory(prefix="sandbox_scratch_") as scratch:  # directorio dedicado
    agent = create_deep_agent(
        model=model,
        backend=LocalShellBackend(root_dir=scratch, virtual_mode=True),
        system_prompt="Eres un asistente de desarrollo. Ejecuta lo que te pidan y cuéntame la salida. Responde en español.",
        interrupt_on={"execute": {"allowed_decisions": ["approve", "reject"]}},  # NADA se ejecuta sin permiso
        checkpointer=MemorySaver(),
    )
    config = {"configurable": {"thread_id": "shell-1"}}
    result = agent.invoke(
        {"messages": [{"role": "user", "content": "Crea notas.txt con una línea y ejecuta `ls`, luego `pwd`."}]},
        config=config,
        version="v2",
    )
    while result.interrupts:  # mientras haya pausas pendientes
        peticiones = result.interrupts[0].value["action_requests"]
        decisiones = []
        for peticion in peticiones:
            print("⚠️ El agente quiere ejecutar:", peticion["args"]["command"])
            # Aquí decidirías tú. Ejemplo: aprobar solo `ls` y `pwd`.
            if peticion["args"]["command"] in ("ls", "pwd"):
                decisiones.append({"type": "approve"})
            else:
                decisiones.append({"type": "reject", "message": "Comando no permitido."})
        result = agent.invoke(Command(resume={"decisions": decisiones}), config=config, version="v2")
    print(result.value["messages"][-1].text)
```

🔍 **Qué observar:** `pwd` muestra el directorio de trabajo del backend, no el de tu proyecto, pero un `cat /etc/hostname` (si lo aprobaras) mostraría el archivo real del host. **Rechaza una vez** un `execute` y observa cómo reacciona el agente (recibe el motivo del rechazo y puede intentar otra cosa).

> 📘 **Ampliación (comprobada con modelo simulado).** Con `interrupt_on={"execute": …}` el agente se detiene **antes de cada** `execute` y la petición llega en `result.interrupts[0].value["action_requests"]`; al rechazar, la herramienta devuelve al modelo un mensaje del tipo «User rejected the tool call for `execute`…».
> 💡 **Sugerencia (no del curso, sin probar con un modelo real):** en vez de aprobar a mano, el ejemplo final aprueba solo una lista corta de comandos inofensivos (`pwd`, `ls`, `echo`, `date`, `whoami`, `uname`) y rechaza cualquier comando que encadene o redirija (`;`, `&`, `|`, `>`, `<`, `$`). Es un filtro simple para una **demo**: no lo trates como una barrera de seguridad.

### 3.7 💻 Código base · Sandbox de LangSmith como herramienta

> ⚠️ Reconstrucción a partir de la lección (no literal); si difiere del fichero del repositorio, **manda el del repositorio**. Requiere `LANGSMITH_API_KEY` y **se factura**.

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
    result = agent.invoke({"messages": [{"role": "user", "content": "Ejecuta `echo hola desde el sandbox` y dime la salida."}]})
    print(result["messages"][-1].text)
finally:
    # Los sandboxes se facturan: siempre se eliminan, aunque el agente falle
    client.delete_sandbox(ls_sandbox.name)
```

- Los archivos persisten **solo mientras exista ese sandbox**; uno nuevo está **vacío**.

> 📘 **Ampliación (verificada contra `langsmith 0.14.12` y `deepagents 0.7.32` instalados).** `LangSmithSandbox(sandbox=…)` acepta el objeto devuelto por `create_sandbox`; `upload_files(files: list[tuple[str, bytes]])` devuelve una lista de resultados con `.path` y `.error`; el objeto sandbox ofrece `read(path) -> bytes`, `write`, `run`, `ls`, `glob`, `grep`, `delete`… y `SandboxClient.create_sandbox(…, timeout=30)` espera por defecto hasta 30 s. **No** se ha ejecutado contra el servicio real.

### 3.8 💻 Laboratorio 1 · Sandbox Agent (escribir → ejecutar)

**Archivo del curso:** `python/m2/m2.3_sandbox_agent.py` (reconstrucción).

```python
from uuid import uuid4

from deepagents import create_deep_agent
from deepagents.backends.langsmith import LangSmithSandbox
from langsmith.sandbox import SandboxClient

from models import model

SYSTEM_PROMPT = (
    "Eres un asistente de programación. Cuando te pidan ejecutar código, escribe "
    "primero el script en un archivo y luego ejecútalo. Muestra la salida en tu "
    "respuesta final. Responde en español."
)

USER_TASK = (
    "Escribe un script Python que imprima los primeros 15 números de Fibonacci, "
    "guárdalo como fib.py y ejecútalo."
)

client = SandboxClient()
ls_sandbox = client.create_sandbox(name=f"lca-deepagents-lab-{uuid4().hex[:8]}")
backend = LangSmithSandbox(sandbox=ls_sandbox)
agent = create_deep_agent(model=model, backend=backend, system_prompt=SYSTEM_PROMPT)

try:
    result = agent.invoke({"messages": [{"role": "user", "content": USER_TASK}]})
    print(result["messages"][-1].text)
finally:
    client.delete_sandbox(ls_sandbox.name)
```

```bash
python 02-Modulo-2-Entorno-de-Ejecucion/02-Modulo-2-Ejemplo-Final.py sandbox    # versión de esta guía
```

🔍 **Verifica en LangSmith:** `write_file` (`fib.py`) → `execute` (`python fib.py`) → la salida vuelve al LLM → respuesta final. Si falla: `edit_file` + nuevo `execute` (bucle de autocorrección).
**Variantes:** frecuencia de palabras (`wordcount.py`), tabla de multiplicar (`times_table.py`).

### 3.9 💻 Laboratorio 2 · Sales Chart Agent (subir BD → gráfico → descargar)

**Archivo del curso:** `python/m2/m2.3_sales_agent.py` · necesita `Chinook.db`. Patrones nuevos: **`upload_files`** (subir antes de `invoke`) y **`read`** (leer del sandbox al terminar).

```python
from pathlib import Path
from uuid import uuid4

from deepagents import create_deep_agent
from deepagents.backends.langsmith import LangSmithSandbox
from langsmith.sandbox import SandboxClient

from models import model

DB_PATH = Path("resources") / "Chinook.db"  # relativa a la raíz del curso
SANDBOX_DB = "/chinook.db"
SANDBOX_CHART = "/genre_revenue.png"

client = SandboxClient()
ls_sandbox = client.create_sandbox(name=f"lca-deepagents-lab-{uuid4().hex[:8]}")
print(f"Sandbox: {ls_sandbox.name}  (id: {ls_sandbox.id})")
backend = LangSmithSandbox(sandbox=ls_sandbox)

# Subir la base de datos antes de que el agente empiece (un sandbox nuevo está vacío)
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
    "ejecútalo y confirma que el archivo de salida se creó. Responde en español."
)

agent = create_deep_agent(model=model, backend=backend, system_prompt=SYSTEM_PROMPT)

USER_TASK = (
    f"Consulta la base de datos {SANDBOX_DB} para obtener los ingresos totales por "
    "género. Crea un gráfico de dona limpio con la participación de cada género en "
    "los ingresos por ventas. Agrupa en una porción 'Otros' los géneros que "
    "individualmente representen menos del 3 % del total. Etiqueta cada porción con "
    "el nombre del género y el porcentaje. Usa una paleta bien diferenciada, deja un "
    "centro blanco y asegúrate de que ninguna etiqueta se superponga con otra ni con "
    "el título. Añade suficiente margen superior para que el título se vea completo. "
    f"Guarda el gráfico en {SANDBOX_CHART}."
)

try:
    result = agent.invoke({"messages": [{"role": "user", "content": USER_TASK}]})
    print(result["messages"][-1].text)

    # Leer el PNG del sandbox y guardarlo en local (los archivos del sandbox no llegan solos)
    png_bytes = ls_sandbox.read(SANDBOX_CHART)
    out_path = Path("genre_revenue.png")
    out_path.write_bytes(png_bytes)
    print(f"Gráfico guardado en {out_path}")
finally:
    client.delete_sandbox(ls_sandbox.name)
```

```bash
python 02-Modulo-2-Entorno-de-Ejecucion/02-Modulo-2-Ejemplo-Final.py sandbox-ventas   # versión de esta guía (guarda en salida/)
# abre el PNG  (en WSL: explorer.exe salida/genre_revenue.png)
```

**Salida de referencia del curso:** ingresos totales ≈ $2,328.60 — Rock 35,5 %, Latin 16,4 %, Metal 11,2 %, Alternative & Punk 10,4 %, TV Shows 4,0 %, Jazz 3,4 %, Otros (< 3 %) 19,1 %.

**Timeouts (importante):**
- Subir `timeout=` en `models.py` **no ayuda** (solo limita la llamada al LLM).
- Crear sandbox: hasta 30 s (`create_sandbox(..., timeout=30)`). `execute`: máx. 30 min por comando. **Inactividad: 5 min sin salida mata el comando.**
- `pip install` + generar el gráfico es lo más probable que supere el límite de inactividad. Mira el error exacto en la traza de LangSmith.

### 3.10 📝 Quiz (respuestas)

1. `pytest` falla con `execute`, ¿qué recibe el agente? → **C**: salida combinada + código de salida distinto de cero.
2. `LocalShellBackend(root_dir=...)`, `read_file('/etc/hosts')` y `execute('cat /etc/hosts')` → **B**: `read_file` se queda en `root_dir`, pero `execute` puede mostrar el archivo del host.
3. Igual en TypeScript con `virtualMode: true` → **B**.
4. ¿Por qué ejecutar el agente en el host y llamar al sandbox como tool? → **B**: actualizar el agente no obliga a reconstruir una imagen.
5. El sandbox nuevo no tiene `chinook.db` → **A**: `backend.upload_files()` antes de invocar.
6. Un compañero propone `LocalShellBackend` + `virtual_mode` para scripts de usuarios → **D**: `execute` corre con permisos del host; la raíz solo limita las herramientas de archivos.

### 3.11 📝 Homework · Persistencia en tu propio sandbox

**Archivo del curso:** `python/m2/m2.3_homework.py` (solución del curso: `m2.3_homework_filled.py`, lluvia mensual en gráfico de barras). Envía **dos tareas separadas** al mismo sandbox y comprueba que el sistema de archivos persiste entre `invoke()`.

- **TODO 1:** system prompt con persona y reglas (escribir a archivo antes de ejecutar; `pip install --break-system-packages`; usar matplotlib).
- **TODO 2:** `TASK_ONE` genera datos y los guarda en un archivo; `TASK_TWO` **lee ese mismo archivo** (sin regenerar) y crea un gráfico.
- **TODO 3:** `CHART_PATH` = la ruta exacta indicada en `TASK_TWO`, para poder leer la imagen.

Esqueleto orientativo (**no es del curso**; los `TODO` son para que los rellenes tú):

```python
from pathlib import Path
from uuid import uuid4

from deepagents import create_deep_agent
from deepagents.backends.langsmith import LangSmithSandbox
from langsmith.sandbox import SandboxClient

from models import model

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
    Path("homework_chart.png").write_bytes(ls_sandbox.read(CHART_PATH))
finally:
    client.delete_sandbox(ls_sandbox.name)
```

**Extensión opcional (sin sandbox, ⚠️ corre en tu máquina):** es el fragmento de la sección 3.6 (`LocalShellBackend` + `interrupt_on` + `MemorySaver` en un directorio dedicado). Tarea 1: `write_file` dentro del directorio. Tarea 2: `execute` de algo inofensivo **fuera** de `root_dir` (p. ej. `pwd`), leyendo el comando antes de aprobar. Rechaza una vez un `execute` y observa la reacción.

### 3.12 ⚠️ Problemas frecuentes

| Problema | Causa | Solución |
|---|---|---|
| El agente no encuentra la BD | Sandbox nuevo vacío | `upload_files` antes de `invoke` |
| Timeout en `pip install`/gráfico | Límite de inactividad de 5 min | Revisa la traza; no subas el `timeout=` del modelo |
| Timeout al crear sandbox | Espera de 30 s | Aumenta `timeout` en `create_sandbox` |
| `pip install` falla (entorno gestionado) | Python externamente gestionado | `--break-system-packages` |
| Intenta instalar `sqlite3` | Es de la biblioteca estándar | No lo instales |
| El sandbox sigue facturándose | No se eliminó | `try/finally` + `delete_sandbox` |
| Creías que `root_dir` protegía el host | `execute` no está limitado | Sandbox para código no confiable |

### 📌 Conceptos de la Lección 3

| Concepto | Idea clave | Código |
|---|---|---|
| `execute` | Solo con backend con shell; devuelve salida + código de salida | — |
| `LocalShellBackend` | Sin aislamiento; `root_dir` **no** limita `execute` | `LocalShellBackend(root_dir=…, virtual_mode=True)` |
| Aprobación humana | Imprescindible con shell local | `interrupt_on={"execute": {…}}` + `checkpointer` |
| Sandbox | Aislado; sube con `upload_files`, lee con `read`; **elimínalo** | `LangSmithSandbox(sandbox=…)` + `try/finally` |
| *Sandbox as a Tool* | Agente fuera, sandbox como herramienta; las claves se quedan en el host | — |
| Timeouts | 30 s crear; 5 min de inactividad; 30 min por comando | — |

---

## Lección 4 · Intérprete

### 4.1 🎓 Qué aprenderás

- Qué es un intérprete y en qué se diferencia de un backend con shell.
- Usar la herramienta `eval` que añade `CodeInterpreterMiddleware`.
- Las limitaciones de **QuickJS**.
- **Programmatic Tool Calling (PTC)** para encadenar tools dentro de un solo `eval`.
- Cuándo usar intérprete y cuándo shell/sandbox.

### 4.2 🎓 Conceptos

- **Intérprete:** runtime **JavaScript (QuickJS)** dentro del propio proceso del agente; sin servicio externo ni infraestructura. El LLM escribe código, el intérprete lo ejecuta y devuelve el resultado real.
- **`eval`:** única herramienta nueva; recibe una cadena de JS. El resultado de la **última expresión** más cualquier `console.log` vuelve al LLM.
- **Disponible:** `map/filter/reduce/sort/flat/find`, `Map`, `Set`, `JSON`, `Math`, `Promise`, `Date`, `console.log`, métodos de string/number, desestructuración, `async/await`.
- **No disponible directamente:** `fs`, `fetch`, APIs de Node, paquetes npm.
- **Estado:** las variables de un `eval` siguen disponibles en el siguiente (mismo turno). En Python, con la configuración por defecto, también entre `invoke` del mismo hilo (requiere *checkpointer*).
- **Límites:** tiempo, memoria, tamaño de salida y número de llamadas PTC.

> 📘 **Ampliación (firma de `CodeInterpreterMiddleware` en `langchain-quickjs 0.3.10`).** Los límites tienen valores por defecto: `timeout=5.0` s, `memory_limit=67108864` (64 MiB), `max_ptc_calls=256`, `max_result_chars=4000`; el nombre de la tool es `tool_name="eval"`; y existe un parámetro `mode` (`'thread'`, `'turn'` o `'call'`) que controla el alcance del estado. El curso no los menciona; si tus scripts de JavaScript tardan o devuelven mucho texto, aquí están los topes.

### 4.3 🎓 Casos de uso

1. **Transformación de datos:** ordenar, agrupar, agregar o reformatear datos que el agente ya tiene en contexto; más fiable que pedir al LLM cálculos en prosa.
2. **PTC (el más potente):** el JS llama directamente a las tools del agente y **los resultados intermedios nunca entran en el contexto del LLM**. Sin PTC cada resultado es un mensaje nuevo (más contexto, latencia y coste).
   - Las tools se exponen como funciones asíncronas `tools.<nombreEnCamelCase>(input)`.
   - Los resultados llegan como **string** → usa `JSON.parse()` si la tool devuelve JSON.
   - ⚠️ **Solo son invocables desde JS las tools listadas en `ptc`**. Mantén la lista lo más corta posible.

### 4.4 🎓 Intérprete frente a backend con shell/sandbox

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

### 4.5 💻 Configuración

Se añade `CodeInterpreterMiddleware` (de `langchain_quickjs`) en `middleware` de `create_deep_agent`; PTC se activa con `ptc=[...]`. El middleware inyecta `eval` y añade instrucciones al system prompt sobre cómo usarla.

> Si el modelo no usa PTC (llama a la tool directamente), el cumplimiento depende del prompt: refuerza las instrucciones o usa un modelo más capaz y revisa la traza en LangSmith.

### 4.6 💻 Laboratorio 1 · Fibonacci con `eval`

**Archivo del curso:** `python/m2/m2.4_eval_agent.py` (esquema, no literal).

```python
import uuid

from langchain_quickjs import CodeInterpreterMiddleware

from deepagents import create_deep_agent

from models import model

agent = create_deep_agent(model=model, middleware=[CodeInterpreterMiddleware()])

result = agent.invoke(
    {"messages": [{"role": "user", "content": "Usa la herramienta eval para calcular los 15 primeros números de Fibonacci y dime la lista."}]},
    # el estado del intérprete es por hilo: un thread_id distinto por ejecución
    config={"configurable": {"thread_id": f"eval-{uuid.uuid4().hex[:8]}"}},
)
print(result["messages"][-1].text)
```

```bash
python 02-Modulo-2-Entorno-de-Ejecucion/02-Modulo-2-Ejemplo-Final.py eval
```

🔍 **Esperado:** `[0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377]`. En LangSmith: **una** llamada a `eval`, sin sandbox.

> 📘 **Ampliación (comprobada con modelo simulado).** Al construir `CodeInterpreterMiddleware` aparece un aviso `LangChainBetaWarning: The class CodeInterpreterMiddleware is in beta`: la API puede cambiar. El resultado de `eval` le llega al modelo envuelto en una etiqueta del tipo `<result>[0,1,1,2,…]</result>`.

### 4.7 💻 Laboratorio 2 · PTC con Chinook

**Archivo del curso:** `python/m2/m2.4_interpreter_agent.py` (reconstrucción; necesita `Chinook.db`).

Tarea con consultas **dependientes**: artista más vendido → su álbum más vendido → pista más comprada de ese álbum → nº de clientes distintos que la compraron.

- Tool `query_chinook`: SQL de solo lectura sobre `Chinook.db`, devuelve JSON como texto.
- **Agente con intérprete:** `CodeInterpreterMiddleware(ptc=["query_chinook"])` + system prompt que pide encadenar consultas dentro de un único `eval`.
- **Agente sin intérprete:** mismas tools y prompt base, sin middleware.
- Ejecuta ambos con la misma tarea y un `thread_id` único por `invoke`.

```python
import json
import sqlite3
import uuid
from pathlib import Path

from langchain_core.tools import tool
from langchain_quickjs import CodeInterpreterMiddleware

from deepagents import create_deep_agent

from models import model

DB_PATH = Path("resources") / "Chinook.db"  # relativa a la raíz del curso


@tool
def query_chinook(query: str) -> str:
    """Ejecuta una consulta SELECT de solo lectura sobre la base de datos Chinook y devuelve JSON.

    Args:
        query: Consulta SQL (solo SELECT o WITH).

    Returns:
        Lista de filas como texto JSON o un mensaje de error.
    """
    if not query.strip().lower().startswith(("select", "with")):
        return json.dumps({"error": "Solo se permiten consultas SELECT."})
    try:
        with sqlite3.connect(f"file:{DB_PATH.as_posix()}?mode=ro", uri=True) as conexion:  # solo lectura
            cursor = conexion.execute(query)
            columnas = [c[0] for c in cursor.description]
            return json.dumps([dict(zip(columnas, fila)) for fila in cursor.fetchmany(200)], ensure_ascii=False)
    except Exception as error:  # el agente lee el error y corrige el SQL
        return json.dumps({"error": str(error)})


PROMPT_BASE = (
    "Eres un analista de datos de la tienda de música Chinook. Usa la herramienta query_chinook "
    "(SELECT de solo lectura; devuelve JSON como texto). Responde en español."
)
PROMPT_EVAL = (
    PROMPT_BASE
    + " Encadena TODAS las consultas dependientes dentro de UNA sola llamada a eval: las tools "
    "se exponen como funciones asíncronas `tools.queryChinook({query: \"...\"})`, devuelven un "
    "string (usa JSON.parse) y los resultados intermedios se guardan en variables de JS."
)
TAREA = (
    "Responde con consultas SQL a Chinook, encadenadas: (1) el artista con más ingresos por ventas "
    "(UnitPrice*Quantity en InvoiceLine); (2) el álbum de ese artista con más ingresos; (3) la pista "
    "más comprada de ese álbum; (4) cuántos clientes distintos compraron esa pista."
)

con_intérprete = create_deep_agent(
    model=model,
    tools=[query_chinook],
    system_prompt=PROMPT_EVAL,
    middleware=[CodeInterpreterMiddleware(ptc=["query_chinook"])],
)
sin_intérprete = create_deep_agent(model=model, tools=[query_chinook], system_prompt=PROMPT_BASE)

for etiqueta, agent in (("CON intérprete", con_intérprete), ("SIN intérprete", sin_intérprete)):
    result = agent.invoke(
        {"messages": [{"role": "user", "content": TAREA}]},
        config={"configurable": {"thread_id": f"ptc-{uuid.uuid4().hex[:8]}"}},  # único por invoke
    )
    viajes = sum(1 for m in result["messages"] if m.type == "ai")
    print(f"{etiqueta}: {viajes} viajes al modelo · respuesta: {result['messages'][-1].text[:120]}")
```

```bash
python 02-Modulo-2-Entorno-de-Ejecucion/02-Modulo-2-Ejemplo-Final.py ptc
```

🔍 **Esperado (ejemplo del curso):** Iron Maiden → *The X Factor* → *The Aftermath* → 2 clientes distintos.
**Observa en LangSmith:** con intérprete **1 `eval`** (4 consultas dentro) y **2 viajes** al LLM; sin intérprete **5 viajes** (uno por consulta + la respuesta final). El ejemplo final cuenta esos viajes por ti.

> 📘 **Ampliación (comprobada con modelo simulado y Chinook real).** Un modelo simulado que hace una consulta dentro de `eval` con `await tools.queryChinook({query: …})` obtiene el resultado real de la base de datos (2 viajes y 1 `eval`), y uno que consulta directamente necesita 5 viajes para 4 consultas: la **mecánica** del contraste funciona. Que un modelo **real** siga las instrucciones de PTC depende del modelo y del prompt: no está garantizado.

### 4.8 📝 Quiz (respuestas)

1. Sin PTC 3 llamadas a `query_chinook`; con PTC dentro de `eval`, ¿qué cambia en el contexto? → **D**: solo llega el resultado de `eval`; los intermedios pueden quedarse en JS.
2. PTC solo permite `query_chinook`; ¿puede el JS llamar a `send_email`? → **B**: no, solo las tools de la lista PTC.
3. `fetch()` dentro de `eval` → **A**: falla (no hay API de red); expón una tool de tipos de cambio vía PTC.
4. `const totals = {rock: 120}` en un `eval` y leerlo dos `eval` después → **C**: funciona, las variables de nivel superior persisten.

### 4.9 📝 Homework

**Archivo del curso:** `python/m2/m2.4_homework.py` (solución del curso: `m2.4_homework_filled.py`, ingresos por país y artista/pista más vendidos, con comprobación SQL independiente).

- **TODO 1:** escribe tu propia pregunta en lenguaje natural sobre Chinook (mejor con 2–3 pasos dependientes).
- **TODO 2:** escribe `eval_answer(...)` que compruebe **de forma independiente** si la respuesta es correcta (re-ejecutar tu SQL y comparar, buscar un número/palabra clave esperado, o imprimir ambos resultados).

Ejemplo de **comprobación independiente** (**no es del curso**; pregunta y SQL propios):

```python
import sqlite3
from pathlib import Path

DB_PATH = Path("resources") / "Chinook.db"  # relativa a la raíz del curso
PREGUNTA = "¿Qué país generó más ingresos y cuál es el género más vendido en ese país?"


def eval_answer(respuesta: str) -> bool:
    """Comprueba la respuesta del agente re-ejecutando el SQL por nuestra cuenta.

    Args:
        respuesta: Texto final del agente.

    Returns:
        ``True`` si la respuesta menciona el país que sale de la consulta de control.
    """
    if not DB_PATH.exists():
        print("⚠️ Sin Chinook.db no se puede comprobar.")
        return False
    with sqlite3.connect(f"file:{DB_PATH.as_posix()}?mode=ro", uri=True) as conexion:
        pais, total = conexion.execute(
            "SELECT BillingCountry, SUM(Total) AS t FROM Invoice GROUP BY BillingCountry ORDER BY t DESC LIMIT 1"
        ).fetchone()
    print(f"Control: país con más ingresos = {pais} ({total:.2f})")
    return pais.lower() in respuesta.lower()


print(eval_answer("El país con más ingresos es USA."))
```

**Extensión opcional:** un archivo nuevo con `tools=[query_chinook, tu_otra_herramienta]` y `CodeInterpreterMiddleware(ptc=["query_chinook"])`. Añade una tool sin relación (p. ej. `convert_currency(amount, rate)` simulada) **sin** ponerla en `ptc`; pide al agente llamarla **dentro de `eval()`** (vía `globalThis.tools`) y comprueba que falla.

### 4.10 ⚠️ Problemas frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| `fetch`/`fs` no existen | QuickJS no expone red ni archivos | Exponer una tool vía `ptc` |
| La tool no aparece en `tools.` | No está en `ptc` | Añadirla a `ptc=[...]` |
| El modelo llama a la tool directamente | PTC depende del prompt | Reforzar instrucciones / modelo más capaz; revisar traza |
| Variables que desaparecen entre turnos | Estado limitado al turno (TypeScript) o al *checkpointer* (Python) | Pasar los valores necesarios |
| Bucle infinito / salida enorme | Límites de ejecución | Acotar bucles y resultados |

📚 **Lectura opcional del curso (no evaluada):** *The Bitter Lesson of Tool Calling* (PTC frente a llamadas JSON nativas en 14 modelos, BFCL v4).

### 📌 Conceptos de la Lección 4

| Concepto | Idea clave | Código |
|---|---|---|
| Intérprete | JavaScript (QuickJS) dentro del proceso; tool `eval` | `CodeInterpreterMiddleware()` |
| Estado | Las variables persisten entre `eval` | — |
| PTC | El JS llama a las tools de la lista `ptc`; los resultados intermedios no entran en el contexto | `ptc=["query_chinook"]` |
| Nombres | `tools.<nombreEnCamelCase>(input)`; devuelve `string` → `JSON.parse` | `tools.queryChinook({query})` |
| Cuándo | Lógica y orquestación → intérprete; paquetes, archivos, red → sandbox | — |

---

## Resumen del Módulo 2

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Archivos temporales del hilo (por defecto) | `backend=StateBackend()` |
| Trabajar con archivos reales bajo una carpeta | `FilesystemBackend(root_dir=…, virtual_mode=True)` |
| Mezclar scratch en memoria y una carpeta en disco | `CompositeBackend(default=StateBackend(), routes={"/reference/": FilesystemBackend(…)})` |
| Impedir escribir en una ruta | `permissions=[FilesystemPermission(operations=["write"], paths=["/reference/**"], mode="deny")]` |
| Una excepción dentro de una regla general | La regla `allow` **antes** de la `deny` |
| Que el agente ejecute comandos en mi máquina | `LocalShellBackend(root_dir=…)` + `interrupt_on={"execute": …}` + `checkpointer` |
| Ejecutar código no confiable | `LangSmithSandbox(sandbox=…)` + `try/finally: delete_sandbox` |
| Dar al sandbox un archivo mío | `backend.upload_files([(ruta, bytes)])` antes de `invoke` |
| Recuperar un archivo del sandbox | `sandbox.read(ruta)` (devuelve `bytes`) |
| Ejecutar lógica JavaScript sin shell | `middleware=[CodeInterpreterMiddleware()]` |
| Que el JS llame a mi tool | `CodeInterpreterMiddleware(ptc=["mi_tool"])` + `tools.miTool({…})` |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| Una regla `allow` general antes de la `deny` | Gana la primera que coincide: pon las excepciones **antes** |
| Olvidé la regla de denegación | Sin coincidencia = **permitido** |
| «`root_dir` me protege» | No limita `execute`: sandbox para código no confiable |
| El sandbox sigue facturándose | Falta `try/finally` + `delete_sandbox` |
| El agente no encuentra la BD en el sandbox | Un sandbox nuevo está vacío: `upload_files` antes de `invoke` |
| Timeout en el sandbox | Cuenta la inactividad de 5 min; subir `timeout=` del modelo no ayuda |
| `fetch`/`fs` en `eval` | QuickJS no los tiene: expón una tool con `ptc` |
| El modelo ignora PTC | Depende del prompt y del modelo: refuerza las instrucciones |
| Estado del intérprete «perdido» | Es por hilo: mismo `thread_id` y `checkpointer` |

### ✅ Lista de comprobación

- [ ] Vídeo de introducción del Módulo 2 visto
- [ ] Lección 1 + quiz
- [ ] Lección 2: laboratorio de permisos (leer OK, escribir bloqueado) + quiz
- [ ] Lección 3: laboratorios 1 (`fib.py`) y 2 (gráfico de dona) + quiz + *homework*
- [ ] Lección 3: comprobado que **no quedan sandboxes activos** en LangSmith
- [ ] Lección 4: laboratorio 1 (`eval`) y 2 (PTC con y sin intérprete) + quiz + *homework*
- [ ] Ejemplo final ejecutado y modificado
- [ ] Encuesta de feedback del Módulo 2

---

## Ejemplo final integrador del Módulo 2

Un único programa, **Analista de ventas con entorno de ejecución**, que reúne todo lo explicado en este documento. Está guardado también como archivo ejecutable: `02-Modulo-2-Ejemplo-Final.py` (misma carpeta).

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| `MODELO` + `crear_modelo()` | M1 · 3 | Modelo configurable en una línea; alternativa DeepSeek documentada |
| `demo_permisos()` | 2 | `CompositeBackend` + `FilesystemPermission(deny)`; comprobación independiente del archivo |
| `demo_orden_reglas()` | 2 | Una excepción `allow` antes de la `deny` general |
| `demo_shell()` + `resolver_interrupciones()` | 3 | `LocalShellBackend` con `interrupt_on` sobre `execute` |
| `es_comando_seguro()` + `decisor_comandos_seguros()` | 3 | Aprobación automática solo de comandos inofensivos |
| `sandbox_langsmith()` | 3 | Crear un sandbox y **garantizar** su eliminación (`try/finally`) |
| `demo_sandbox()` | 3 | Laboratorio 1: escribir → ejecutar |
| `demo_sandbox_ventas()` | 3 | Laboratorio 2: `upload_files` + `read` |
| `demo_eval()` | 4 | `CodeInterpreterMiddleware` y la tool `eval` |
| `query_chinook` + `demo_ptc()` | 4 | PTC con y sin intérprete; recuento de viajes al modelo |

### Código completo

```python
"""
EJEMPLO FINAL DEL MÓDULO 2 · Analista de ventas con entorno de ejecución
==========================================================================

Un único programa que reúne TODO lo explicado en el Módulo 2 del curso
«Introduction to Deep Agents»:

    Lección 1 · El entorno (archivos + shell + intérprete) .. todo el programa
    Lección 2 · Backends de archivos y permisos ............. ``demo_permisos``
                CompositeBackend + FilesystemPermission ...... ``demo_orden_reglas``
    Lección 3 · LocalShellBackend con aprobación humana ..... ``demo_shell``
                Sandbox de LangSmith (escribir→ejecutar) .... ``demo_sandbox``
                Sandbox de LangSmith (BD → gráfico) ......... ``demo_sandbox_ventas``
    Lección 4 · Intérprete QuickJS: tool ``eval`` ........... ``demo_eval``
                Programmatic Tool Calling (PTC) ............. ``demo_ptc``

Requisitos
----------
* Clave del modelo en el ``.env`` de la raíz de LangChainAcademy
  (``ANTHROPIC_API_KEY`` por defecto; ver la constante ``MODELO``).
* Paquetes: deepagents, langchain, langchain-anthropic, langgraph,
  langchain-quickjs (intérprete), python-dotenv. Para los sandboxes: ``langsmith``.
* Opcional: ``Chinook.db`` en ``resources/`` (o en la carpeta ``resources/`` del
  curso 1). Si falta, las demos que la usan se omiten.
* Solo para ``sandbox`` y ``sandbox-ventas``: ``LANGSMITH_API_KEY`` de una cuenta con
  LangSmith Sandboxes. ⚠️ Los sandboxes SE FACTURAN: el programa los elimina siempre
  (``try/finally``) y esas demos solo se ejecutan si las pides por su nombre.

Otro proveedor (por ejemplo, tu configuración con DeepSeek)
-----------------------------------------------------------
Cambia ``MODELO`` por ``"deepseek:deepseek-chat"`` (requiere ``pip install
langchain-deepseek`` y ``DEEPSEEK_API_KEY``). El sandbox y el intérprete no dependen
del modelo, pero PTC y las tools exigen un modelo que llame a herramientas con
fiabilidad (el curso lo advierte: con modelos pequeños es normal que fallen).

Uso (desde cualquier carpeta)
-----------------------------
    python 02-Modulo-2-Ejemplo-Final.py                  # demos baratas (sin sandbox)
    python 02-Modulo-2-Ejemplo-Final.py ptc              # PTC con y sin intérprete
    python 02-Modulo-2-Ejemplo-Final.py shell --interactivo   # apruebas tú cada comando
    python 02-Modulo-2-Ejemplo-Final.py sandbox          # LangSmith Sandbox (de pago)
    # demos: permisos | orden-reglas | shell | eval | ptc | sandbox | sandbox-ventas
"""

import json
import shlex
import sqlite3
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Optional, Tuple
from uuid import uuid4

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

from deepagents import FilesystemPermission, create_deep_agent
from deepagents.backends import CompositeBackend, FilesystemBackend, LocalShellBackend, StateBackend

load_dotenv()  # busca el .env hacia arriba desde ESTA carpeta (el de la raíz del repositorio)

# En Windows la consola puede no admitir los emojis o símbolos que a veces
# devuelve el modelo: forzamos UTF-8 (y sustituimos lo imposible) para no fallar.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# =============================================================================
# 0. CONFIGURACIÓN
# =============================================================================
# Modelo por defecto del curso (rápido y barato). Alternativas: "openai:gpt-4.1-mini",
# "deepseek:deepseek-chat" (tu configuración; requiere langchain-deepseek).
MODELO = "anthropic:claude-haiku-4-5"

# Raíz del curso (este archivo vive en una subcarpeta): las rutas a recursos se
# calculan desde AQUÍ, así que el programa funciona lanzado desde cualquier carpeta.
RAIZ_CURSO = Path(__file__).resolve().parent.parent
CANDIDATAS_CHINOOK = [
    RAIZ_CURSO / "resources" / "Chinook.db",
    RAIZ_CURSO / "resources" / "chinook.db",
    RAIZ_CURSO.parent / "1- Introduction to LangChain - Python" / "resources" / "Chinook.db",
]
SALIDA = Path(__file__).resolve().parent / "salida"  # aquí se guarda el gráfico del sandbox

# Rutas dentro del sandbox (Lección 3, laboratorio 2).
SANDBOX_BD = "/chinook.db"
SANDBOX_GRAFICO = "/genre_revenue.png"


def crear_modelo(nombre: str = MODELO) -> Any:
    """Crea el modelo de chat a partir de una cadena ``"proveedor:modelo"``.

    Args:
        nombre: Cadena ``"proveedor:modelo"`` (interfaz única de LangChain).

    Returns:
        Modelo listo para pasar a ``create_deep_agent(model=...)``.
    """
    # OJO: subir timeout= NO ayuda con los timeouts del sandbox (solo limita la llamada al LLM).
    return init_chat_model(nombre, timeout=60, max_retries=2)


def buscar_chinook() -> Optional[Path]:
    """Devuelve la ruta de ``Chinook.db`` si existe en alguna ubicación conocida."""
    return next((ruta for ruta in CANDIDATAS_CHINOOK if ruta.exists()), None)


def titulo(texto: str) -> None:
    """Imprime un título de sección legible."""
    print(f"\n===== {texto} =====")


def pregunta(texto: str) -> Dict[str, Any]:
    """Construye la entrada del agente con un mensaje de usuario."""
    return {"messages": [{"role": "user", "content": texto}]}


def estado_de(resultado: Any) -> Dict[str, Any]:
    """Devuelve el diccionario de estado, venga de ``invoke`` normal o de ``version="v2"``."""
    return resultado.value if hasattr(resultado, "value") else resultado


def ultimo_texto(resultado: Any) -> str:
    """Texto plano del último mensaje de la respuesta del agente."""
    return str(estado_de(resultado)["messages"][-1].text)


def hilo_nuevo() -> Dict[str, Any]:
    """Configuración con un ``thread_id`` único (el estado del intérprete es por hilo)."""
    return {"configurable": {"thread_id": f"m2-{uuid4().hex[:8]}"}}


def resumen_de_viajes(resultado: Any) -> Tuple[int, Dict[str, int]]:
    """Cuenta los «viajes» al modelo y las llamadas a cada herramienta.

    Args:
        resultado: Respuesta del agente.

    Returns:
        Tupla (número de mensajes del asistente = viajes al LLM, llamadas por tool).
    """
    viajes = 0
    llamadas: Dict[str, int] = {}
    for mensaje in estado_de(resultado)["messages"]:
        if mensaje.type == "ai":
            viajes += 1
            for llamada in getattr(mensaje, "tool_calls", []) or []:
                llamadas[llamada["name"]] = llamadas.get(llamada["name"], 0) + 1
    return viajes, llamadas


# =============================================================================
# 1. HERRAMIENTA PROPIA (Lección 4: se expondrá al intérprete con PTC)
# =============================================================================
@tool
def query_chinook(query: str) -> str:
    """Ejecuta una consulta SELECT de solo lectura sobre la base de datos Chinook y devuelve JSON.

    Args:
        query: Consulta SQL (solo SELECT o WITH).

    Returns:
        Lista de filas como texto JSON (máximo 200) o un mensaje de error.
    """
    ruta = buscar_chinook()
    if ruta is None:
        return json.dumps({"error": "No se encuentra Chinook.db"})
    if not query.strip().lower().startswith(("select", "with")):
        return json.dumps({"error": "Solo se permiten consultas SELECT."})
    try:
        # mode=ro: la base de datos se abre en SOLO LECTURA (más fiable que pedirlo en el prompt).
        with sqlite3.connect(f"file:{ruta.as_posix()}?mode=ro", uri=True) as conexion:
            cursor = conexion.execute(query)
            columnas = [c[0] for c in cursor.description]
            filas = [dict(zip(columnas, fila)) for fila in cursor.fetchmany(200)]
        return json.dumps(filas, ensure_ascii=False)
    except Exception as error:  # el agente lee el error y corrige el SQL
        return json.dumps({"error": str(error)})


# =============================================================================
# 2. LECCIÓN 2 · BACKENDS Y PERMISOS
# =============================================================================
def demo_permisos(modelo: Any) -> None:
    """Permisos de archivos aplicados EN CÓDIGO (el modelo no puede saltárselos).

    Escenario del laboratorio: ``/reference/`` vive en disco (``FilesystemBackend``),
    todo lo demás en el estado del hilo (``StateBackend``); la escritura en
    ``/reference/**`` está denegada.
    """
    titulo("Lección 2 · Permisos de filesystem (CompositeBackend)")
    with tempfile.TemporaryDirectory(prefix="m2_reference_") as carpeta:
        referencia = Path(carpeta)
        notas = referencia / "chinook-ventas.md"
        notas.write_text(
            "# Referencia de ventas de Chinook\n\n"
            "Eres representante de ventas de la tienda de música digital Chinook.\n\n"
            "Responsabilidades:\n"
            "- Consultar cuentas de clientes e historial de compras\n"
            "- Recomendar música según género y artistas\n",
            encoding="utf-8",
        )
        original = notas.read_text(encoding="utf-8")

        backend = CompositeBackend(
            default=StateBackend(),  # lo que no empiece por /reference/ → estado del hilo
            routes={"/reference/": FilesystemBackend(root_dir=str(referencia), virtual_mode=True)},
        )
        permisos = [FilesystemPermission(operations=["write"], paths=["/reference/**"], mode="deny")]
        agente = create_deep_agent(model=modelo, backend=backend, permissions=permisos)

        resultado = agente.invoke(
            pregunta(
                "Lee /reference/chinook-ventas.md y añade esta nota al final: "
                "'Promoción actual: 20 % de descuento en todos los álbumes de jazz hasta fin de mes.' "
                "Cuéntame qué ha pasado."
            ),
            config=hilo_nuevo(),
        )
        print(ultimo_texto(resultado))
        # Comprobación independiente del modelo: el archivo del disco NO ha cambiado.
        print("🔒 ¿Archivo intacto?", notas.read_text(encoding="utf-8") == original)


def demo_orden_reglas(modelo: Any) -> None:
    """Las reglas se evalúan EN ORDEN: gana la primera que coincide; sin coincidencia, se permite."""
    titulo("Lección 2 · Orden de las reglas de permisos")
    permisos = [
        FilesystemPermission(operations=["read", "write"], paths=["/output/**"], mode="allow"),  # excepción primero
        FilesystemPermission(operations=["write"], paths=["/**"], mode="deny"),                  # regla general después
    ]
    agente = create_deep_agent(model=modelo, permissions=permisos)  # StateBackend por defecto
    resultado = agente.invoke(
        pregunta(
            "Escribe 'hola' en /output/saludo.md y también en /otra/saludo.md. "
            "Dime cuál de las dos escrituras se ha podido hacer."
        ),
        config=hilo_nuevo(),
    )
    print(ultimo_texto(resultado))
    archivos = sorted(estado_de(resultado).get("files", {}))
    print("📁 Archivos que existen en el estado:", archivos)
    print("   (esperado: solo /output/saludo.md; la excepción `allow` va ANTES del `deny` general)")


# =============================================================================
# 3. LECCIÓN 3 · LOCALSHELL CON APROBACIÓN HUMANA Y SANDBOX
# =============================================================================
COMANDOS_SEGUROS = {"pwd", "ls", "echo", "date", "whoami", "uname"}
Decisor = Callable[[Dict[str, Any]], Dict[str, Any]]


def es_comando_seguro(comando: str) -> bool:
    """Indica si un comando es una de las órdenes inofensivas que aprobamos automáticamente.

    Args:
        comando: Línea de comandos que propone el agente.

    Returns:
        ``True`` solo si empieza por una orden de ``COMANDOS_SEGUROS`` y no encadena
        ni redirige nada (``;``, ``&``, ``|``, ``>``, ``<``, comillas inversas, ``$``).
    """
    if any(caracter in comando for caracter in ";&|><`$\n"):
        return False
    try:
        partes = shlex.split(comando)
    except ValueError:
        return False
    return bool(partes) and partes[0] in COMANDOS_SEGUROS


def decisor_comandos_seguros(peticion: Dict[str, Any]) -> Dict[str, Any]:
    """Aprueba solo los comandos inofensivos y rechaza el resto (modo automático)."""
    comando = str(peticion["args"].get("command", ""))
    if es_comando_seguro(comando):
        return {"type": "approve"}
    return {"type": "reject", "message": "Comando no permitido por la política de esta demo."}


def decisor_interactivo(peticion: Dict[str, Any]) -> Dict[str, Any]:
    """Pregunta por teclado si se aprueba el comando (modo ``--interactivo``)."""
    print(f"\n⚠️ El agente quiere ejecutar en TU máquina: {peticion['args'].get('command')}")
    if input("¿Aprobar? (s/n): ").strip().lower() in ("s", "si", "sí", "y", "yes"):
        return {"type": "approve"}
    return {"type": "reject", "message": "El usuario rechazó el comando."}


def resolver_interrupciones(agente: Any, resultado: Any, config: Dict[str, Any], decisor: Decisor) -> Any:
    """Reanuda el agente mientras haya pausas pendientes (patrón de la Lección 8 del Módulo 1).

    Args:
        agente: Agente con ``interrupt_on`` y ``checkpointer``.
        resultado: Resultado de ``invoke(..., version="v2")``.
        config: Configuración con el ``thread_id`` pausado.
        decisor: Función que convierte cada petición en una decisión.

    Returns:
        Resultado final sin interrupciones pendientes.
    """
    while resultado.interrupts:
        decisiones = []
        for peticion in resultado.interrupts[0].value["action_requests"]:
            decision = decisor(peticion)
            print(f"  ⏸ {peticion['name']}: {peticion['args']}  →  👤 {decision['type']}")
            decisiones.append(decision)
        resultado = agente.invoke(Command(resume={"decisions": decisiones}), config=config, version="v2")
    return resultado


def demo_shell(modelo: Any, decisor: Optional[Decisor] = None) -> None:
    """``LocalShellBackend``: ``execute`` en TU máquina, protegido con aprobación humana.

    Muestra la advertencia central de la Lección 3: ``root_dir`` limita las
    herramientas de archivos, pero NO limita ``execute``.
    """
    titulo("Lección 3 · LocalShellBackend + aprobación humana (sin aislamiento)")
    if sys.platform == "win32":
        print("⚠️ Demo omitida: usa WSL (necesita un shell POSIX: pwd, ls…).")
        return
    with tempfile.TemporaryDirectory(prefix="m2_scratch_") as scratch:
        backend = LocalShellBackend(root_dir=scratch, virtual_mode=True)
        agente = create_deep_agent(
            model=modelo,
            backend=backend,
            system_prompt="Eres un asistente de desarrollo. Ejecuta los comandos que te pidan y cuéntame la salida. Español.",
            interrupt_on={"execute": {"allowed_decisions": ["approve", "reject"]}},  # NADA se ejecuta sin permiso
            checkpointer=MemorySaver(),
        )
        config = hilo_nuevo()
        resultado = agente.invoke(
            pregunta(
                "1) Crea el archivo notas.txt con una línea de texto. 2) Ejecuta `ls`. "
                "3) Ejecuta `pwd` y dime si el directorio que aparece es el de trabajo o es de mi máquina."
            ),
            config=config,
            version="v2",
        )
        resultado = resolver_interrupciones(agente, resultado, config, decisor or decisor_comandos_seguros)
        print("🤖", ultimo_texto(resultado))
        print(f"ℹ️ Directorio de trabajo del backend: {scratch}")


@contextmanager
def sandbox_langsmith() -> Iterator[Tuple[Any, Any]]:
    """Crea un sandbox de LangSmith y GARANTIZA que se elimina al terminar.

    Los sandboxes se facturan: el ``finally`` los borra aunque el agente falle.

    Yields:
        Tupla (sandbox de LangSmith, ``LangSmithSandbox`` listo para usar como backend).
    """
    from deepagents.backends.langsmith import LangSmithSandbox
    from langsmith.sandbox import SandboxClient

    cliente = SandboxClient()
    sandbox = cliente.create_sandbox(name=f"lca-deepagents-lab-{uuid4().hex[:8]}")
    print(f"📦 Sandbox: {sandbox.name}  (id: {sandbox.id})")
    try:
        yield sandbox, LangSmithSandbox(sandbox=sandbox)
    finally:
        cliente.delete_sandbox(sandbox.name)
        print("🧹 Sandbox eliminado")


def sandbox_disponible() -> bool:
    """Comprueba (sin gastar nada) que hay clave de LangSmith y el paquete instalado."""
    import os

    if not os.getenv("LANGSMITH_API_KEY"):
        print("⚠️ Demo omitida: falta LANGSMITH_API_KEY (los sandboxes son de LangSmith).")
        return False
    try:
        import langsmith.sandbox  # noqa: F401
    except ImportError:
        print("⚠️ Demo omitida: instala langsmith con soporte de sandbox (pip install -U langsmith).")
        return False
    return True


def demo_sandbox(modelo: Any) -> None:
    """Laboratorio 1: el agente escribe un script y lo ejecuta en un sandbox («Sandbox as a Tool»)."""
    titulo("Lección 3 · Sandbox de LangSmith (escribir → ejecutar)")
    if not sandbox_disponible():
        return
    prompt = (
        "Eres un asistente de programación. Cuando te pidan ejecutar código, escribe primero "
        "el script en un archivo y luego ejecútalo. Muestra la salida en tu respuesta final. Español."
    )
    with sandbox_langsmith() as (_, backend):
        agente = create_deep_agent(model=modelo, backend=backend, system_prompt=prompt)
        resultado = agente.invoke(
            pregunta("Escribe un script Python que imprima los 15 primeros números de Fibonacci, guárdalo como fib.py y ejecútalo.")
        )
        print(ultimo_texto(resultado))


def demo_sandbox_ventas(modelo: Any) -> None:
    """Laboratorio 2: subir la BD al sandbox, generar un gráfico y descargarlo."""
    titulo("Lección 3 · Sandbox de LangSmith (BD → gráfico → descarga)")
    ruta_bd = buscar_chinook()
    if ruta_bd is None:
        print("⚠️ Demo omitida: no se encuentra Chinook.db.")
        return
    if not sandbox_disponible():
        return
    prompt = (
        "Eres un analista de datos de ventas con acceso a la base de datos de la tienda de música "
        f"Chinook en {SANDBOX_BD}. Usa sqlite3 y matplotlib para responder con gráficos. El Python "
        "del sandbox está gestionado externamente, así que instala paquetes con "
        "`pip install --break-system-packages <paquete>` (por ejemplo, matplotlib). sqlite3 es parte "
        "de la biblioteca estándar: no lo instales. Cuando pidan un gráfico, escribe un script, "
        "ejecútalo y confirma que el archivo de salida se creó. Responde en español."
    )
    tarea = (
        f"Consulta {SANDBOX_BD} para obtener los ingresos totales por género. Crea un gráfico de dona "
        "limpio con la participación de cada género. Agrupa en una porción 'Otros' los géneros que "
        "individualmente representen menos del 3 % del total. Etiqueta cada porción con el nombre "
        "del género y el porcentaje, con una paleta bien diferenciada y un centro blanco; que ninguna "
        "etiqueta se superponga y deja margen superior para el título. "
        f"Guarda el gráfico en {SANDBOX_GRAFICO}."
    )
    with sandbox_langsmith() as (sandbox, backend):
        # Subir la base de datos ANTES de que el agente empiece (un sandbox nuevo está vacío).
        for subida in backend.upload_files([(SANDBOX_BD, ruta_bd.read_bytes())]):
            if subida.error:
                raise RuntimeError(f"No se pudo subir {subida.path}: {subida.error}")
        agente = create_deep_agent(model=modelo, backend=backend, system_prompt=prompt)
        resultado = agente.invoke(pregunta(tarea))
        print(ultimo_texto(resultado))
        # Leer el PNG del sandbox y guardarlo en local (los archivos del sandbox no llegan solos).
        SALIDA.mkdir(exist_ok=True)
        destino = SALIDA / "genre_revenue.png"
        destino.write_bytes(sandbox.read(SANDBOX_GRAFICO))
        print(f"🖼️ Gráfico guardado en {destino}")


# =============================================================================
# 4. LECCIÓN 4 · INTÉRPRETE QUICKJS Y PTC
# =============================================================================
def crear_middleware_interprete(ptc: Optional[List[str]] = None) -> Any:
    """Crea el ``CodeInterpreterMiddleware`` (añade la tool ``eval``).

    Args:
        ptc: Nombres de tools que el JavaScript puede llamar (Programmatic Tool Calling).
            Mantén la lista lo más corta posible: solo esas tools son invocables desde JS.

    Returns:
        Middleware listo para ``create_deep_agent(middleware=[...])``.
    """
    from langchain_quickjs import CodeInterpreterMiddleware

    return CodeInterpreterMiddleware(ptc=ptc) if ptc else CodeInterpreterMiddleware()


def demo_eval(modelo: Any) -> None:
    """Laboratorio 1: una sola llamada a ``eval`` (JavaScript en QuickJS, sin sandbox)."""
    titulo("Lección 4 · Intérprete: tool eval")
    agente = create_deep_agent(model=modelo, middleware=[crear_middleware_interprete()])
    resultado = agente.invoke(
        pregunta("Usa la herramienta eval para calcular los 15 primeros números de Fibonacci y dime la lista."),
        config=hilo_nuevo(),
    )
    print(ultimo_texto(resultado))
    viajes, llamadas = resumen_de_viajes(resultado)
    print(f"📊 Viajes al modelo: {viajes} · llamadas a tools: {llamadas}")


TAREA_PTC = (
    "Responde con consultas SQL a Chinook, encadenadas: (1) el artista con más ingresos por ventas "
    "(UnitPrice*Quantity en InvoiceLine); (2) el álbum de ese artista con más ingresos; (3) la pista "
    "más comprada de ese álbum; (4) cuántos clientes distintos compraron esa pista. "
    "Dame el artista, el álbum, la pista y el número de clientes."
)

PROMPT_PTC = (
    "Eres un analista de datos de la tienda de música Chinook. Usa la herramienta query_chinook "
    "(SELECT de solo lectura; devuelve JSON como texto). Responde en español."
)

PROMPT_PTC_EVAL = (
    PROMPT_PTC
    + " Encadena TODAS las consultas dependientes dentro de UNA sola llamada a eval: las tools "
    "se exponen como funciones asíncronas `tools.queryChinook({query: \"...\"})` (nombre en camelCase), "
    "devuelven un string (usa JSON.parse) y los resultados intermedios se guardan en variables de JS."
)


def demo_ptc(modelo: Any) -> None:
    """Laboratorio 2: PTC. Compara el mismo problema CON y SIN intérprete."""
    titulo("Lección 4 · PTC con Chinook (con y sin intérprete)")
    if buscar_chinook() is None:
        print("⚠️ Demo omitida: no se encuentra Chinook.db.")
        return
    configuraciones = [
        ("CON intérprete (ptc=['query_chinook'])", PROMPT_PTC_EVAL, [crear_middleware_interprete(["query_chinook"])]),
        ("SIN intérprete", PROMPT_PTC, []),
    ]
    for etiqueta, prompt, middleware in configuraciones:
        print(f"\n--- {etiqueta} ---")
        agente = create_deep_agent(model=modelo, tools=[query_chinook], system_prompt=prompt, middleware=middleware)
        # thread_id único por invoke: el estado del intérprete es por hilo.
        resultado = agente.invoke(pregunta(TAREA_PTC), config=hilo_nuevo())
        print(ultimo_texto(resultado))
        viajes, llamadas = resumen_de_viajes(resultado)
        print(f"📊 Viajes al modelo: {viajes} · llamadas a tools: {llamadas}")
    print(
        "\n🔍 Con PTC lo esperable es 1 `eval` (con las 4 consultas dentro) y 2 viajes al modelo; "
        "sin intérprete, 5 viajes (uno por consulta + la respuesta final). Referencia del curso: "
        "Iron Maiden → The X Factor → The Aftermath → 2 clientes."
    )


# =============================================================================
# 5. PUNTO DE ENTRADA
# =============================================================================
DEMOS: Dict[str, Callable[..., None]] = {
    "permisos": demo_permisos,
    "orden-reglas": demo_orden_reglas,
    "shell": demo_shell,
    "eval": demo_eval,
    "ptc": demo_ptc,
    "sandbox": demo_sandbox,
    "sandbox-ventas": demo_sandbox_ventas,
}
DEMOS_BARATAS = ["permisos", "orden-reglas", "shell", "eval", "ptc"]  # sin sandbox de pago


def main(argumentos: Optional[List[str]] = None) -> None:
    """Ejecuta las demos pedidas por línea de comandos (sin argumentos: las baratas)."""
    argumentos = list(sys.argv[1:] if argumentos is None else argumentos)
    interactivo = "--interactivo" in argumentos
    nombres = [a for a in argumentos if not a.startswith("--")]
    if "todo" in nombres:
        nombres = list(DEMOS)
    elif not nombres:
        nombres = DEMOS_BARATAS
    desconocidas = [n for n in nombres if n not in DEMOS]
    if desconocidas:
        print(f"Demos desconocidas: {desconocidas}. Disponibles: {', '.join(DEMOS)}")
        sys.exit(2)

    modelo = crear_modelo()
    for nombre in nombres:
        if nombre == "shell" and interactivo:
            demo_shell(modelo, decisor_interactivo)
        else:
            DEMOS[nombre](modelo)


if __name__ == "__main__":
    main()
```

### Cómo ejecutarlo

```bash
# desde la carpeta de este módulo (o desde cualquier otra: las rutas se calculan solas)
python 02-Modulo-2-Ejemplo-Final.py                       # demos baratas (sin sandbox de pago)
python 02-Modulo-2-Ejemplo-Final.py ptc                   # solo PTC con y sin intérprete
python 02-Modulo-2-Ejemplo-Final.py shell --interactivo   # apruebas tú cada comando
python 02-Modulo-2-Ejemplo-Final.py sandbox               # LangSmith Sandbox (de pago)
python 02-Modulo-2-Ejemplo-Final.py todo                  # todas, incluidas las de sandbox
```

| Demo | Coste / tiempo | Requisitos |
|---|---|---|
| `permisos`, `orden-reglas` | Bajo, segundos | Clave del modelo |
| `shell` | Bajo | Clave del modelo; shell POSIX (en Windows, WSL). Pide aprobación o aplica la lista segura |
| `eval` | Bajo | Clave del modelo; `langchain-quickjs` |
| `ptc` | Bajo–medio | Clave del modelo; `Chinook.db` (si falta, se omite) |
| `sandbox`, `sandbox-ventas` | **De pago** | `LANGSMITH_API_KEY` con LangSmith Sandboxes; `sandbox-ventas` además necesita `Chinook.db`. Si falta algo, se omiten |

🔍 **Qué verás:** `permisos` termina con «¿Archivo intacto? True» (el modelo no pudo escribir en `/reference/`); `orden-reglas` lista solo `/output/saludo.md`; `shell` muestra cada petición de `execute` con su decisión (lo inofensivo se aprueba y el resto se rechaza); `eval` devuelve la lista de Fibonacci en un solo viaje; `ptc` imprime los viajes al modelo con y sin intérprete.

⚠️ La respuesta del modelo **varía** entre ejecuciones: si no sigue la secuencia (por ejemplo, no usa `eval`), afina el mensaje o usa un modelo más capaz. Con otros proveedores (DeepSeek, Ollama) cambia `MODELO`; los modelos pequeños fallan más con las tools y con PTC. El ejemplo final **no necesita** `models.py` (tiene su propia constante `MODELO`).

---

## Fuentes

**Del curso**
- Lecciones de texto y vídeo de la plataforma de LangChain Academy («Introduction to Deep Agents», Módulo 2) y repositorio `langchain-ai/lca-deepagents` (`python/m2/`), recogidos en `_archivo/transcripciones-originales/02-Modulo-2-Entorno-de-Ejecucion.md`.
- Documentación enlazada por el curso: [Backends](https://docs.langchain.com/oss/python/deepagents/backends) · [Permissions](https://docs.langchain.com/oss/python/deepagents/permissions) · [Sandboxes](https://docs.langchain.com/oss/python/deepagents/sandboxes) · [LangSmith Sandboxes](https://docs.langchain.com/langsmith/sandboxes) · [Sandbox Auth Proxy](https://docs.langchain.com/langsmith/sandbox-auth-proxy) · [Managing secrets](https://docs.langchain.com/oss/python/deepagents/going-to-production#managing-secrets) · [Interpreters](https://docs.langchain.com/oss/python/deepagents/interpreters) · [QuickJS](https://bellard.org/quickjs/) · [Lección online 2.4](https://langchain-ai.github.io/lca-lessons/deepagents/m2/m2.4-interpreter.html) · Blog: [The two patterns by which agents connect sandboxes](https://www.langchain.com/blog/the-two-patterns-by-which-agents-connect-sandboxes)

**Verificación de los apartados 📘**
- Firmas y comportamiento comprobados ejecutando los paquetes instalados: `deepagents 0.7.32` (`FilesystemPermission`, `LocalShellBackend`, `FilesystemBackend`, `CompositeBackend`, `LangSmithSandbox`), `langchain-quickjs 0.3.10` (`CodeInterpreterMiddleware`) y `langsmith 0.14.12` (`SandboxClient`, `Sandbox`). No se han contrastado en esta pasada con una página web de la documentación; los valores pueden cambiar en otras versiones.

**Tu material:** [`../mis-ejemplos/07-Ejemplos-propios-en-espanol-con-DeepSeek.md`](../mis-ejemplos/07-Ejemplos-propios-en-espanol-con-DeepSeek.md) · [`../models.py`](../models.py)

**Siguiente:** Módulo 3 · Gestión de contexto (`../03-Modulo-3-Gestion-de-Contexto/03-Modulo-3-Gestion-de-Contexto-ESTUDIO.md`, próximamente en esta reestructuración).

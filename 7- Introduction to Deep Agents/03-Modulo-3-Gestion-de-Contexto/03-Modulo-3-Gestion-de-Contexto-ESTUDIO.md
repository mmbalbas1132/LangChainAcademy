# Módulo 3 · Gestión de contexto — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** todos los *system prompts*, descripciones de *tools*, preguntas de ejemplo, *skills* y mensajes de salida de este documento y de su ejemplo final están en **español de España**, y los prompts piden al modelo que responda en ese idioma. Los **nombres** de funciones, tools, campos y archivos (`create_deep_agent`, `SKILL.md`, `memory=[...]`, `AGENTS.md`…) se mantienen en inglés porque son identificadores técnicos. Excepciones inevitables: los avisos y textos internos que genera la librería (por ejemplo, «Tool result too large…» o el prompt con el que se resume la conversación) están en inglés.

> 📁 **Dónde ejecutar:** los fragmentos de las lecciones asumen que los ejecutas desde la **carpeta raíz del curso** (la que contiene `models.py`) con el entorno activado y las claves en el `.env`. El ejemplo final (`03-Modulo-3-Ejemplo-Final.py`) calcula sus rutas desde su propia ubicación y **funciona lanzado desde cualquier carpeta**. Guía de preparación (incluye WSL): [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> **Curso:** *Introduction to Deep Agents* (LangChain Academy) · **Módulo 3**
> **Qué es este documento:** reorganización *práctica* de `03-Modulo-3-Gestion-de-Contexto.md` (que se conserva intacto en `_archivo/transcripciones-originales/`).
> **Fuentes:** lecciones de texto y vídeo de la plataforma, repositorio `langchain-ai/lca-deepagents` (`python/m3/`) y, donde se indica con 📘, comprobaciones hechas ejecutando `deepagents 0.7.32`.
> **Idioma del código:** comentarios, docstrings, *prompts* y mensajes al modelo en español de España (en el curso original los *prompts* y los *skills* están en inglés).
> **Requisito previo:** [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md) (entorno funcionando), el [Módulo 1](../01-Modulo-1-Construyendo-un-Deep-Agent/01-Modulo-1-Construyendo-un-Deep-Agent-ESTUDIO.md) (hilos y *checkpointer*) y el [Módulo 2](../02-Modulo-2-Entorno-de-Ejecucion/02-Modulo-2-Entorno-de-Ejecucion-ESTUDIO.md) (backends).

> ⚠️ **Sobre el código de este módulo.** El material de origen avisa de que los laboratorios de memoria **no muestran su código** en la lección (solo su estructura) y de que algunos fragmentos están adaptados; aquí se marcan como «reconstrucción». Si difieren del fichero real del repositorio, manda el del repositorio. Los fragmentos y el ejemplo final se han **ejecutado con un modelo simulado** (no con claves reales): eso demuestra que el código es correcto y que las piezas (sumarización, *offloading*, *skills*, memoria) se comportan como se explica, pero **no** demuestra que un modelo real tome las mismas decisiones ni que el resumen que escriba sea bueno.

> ⚠️ **Aviso de versión importante.** El curso fija **`deepagents 0.7.0`**. El código de esta guía se ha comprobado con **`deepagents 0.7.32`**, donde cambia el cálculo de la sumarización: el laboratorio del curso con `max_input_tokens = 700` **falla** con `ContextOverflowError`. Se explica y se corrige en la [sección 1.5](#15--laboratorio--sumarización-en-acción).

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
| 0 | Introducción y *Overview* del módulo | Solo vídeo, sin texto |
| 1 | [Sumarización y *context offloading*](#lección-1--sumarización-y-context-offloading) | `SummarizationMiddleware`, resultados grandes a archivo |
| 2 | [Skills](#lección-2--skills) | `SKILL.md`, divulgación progresiva, `skills=[...]` |
| 3 | [Memoria](#lección-3--memoria) | `memory=[...]`, `StoreBackend`, *namespace*, aislamiento |
| – | [Resumen](#resumen-del-módulo-3) | Chuleta, trampas y checklist |
| – | [Ejemplo final integrador](#ejemplo-final-integrador-del-módulo-3) | Un programa con todo lo visto |

---

## 0 · Preparación específica del Módulo 3

| Necesidad | Para qué |
|---|---|
| Entorno de la Bienvenida (`pip install -r requirements.txt`) | `deepagents`, `langchain`, `langgraph`… |
| Clave del modelo en el `.env` (`ANTHROPIC_API_KEY` por defecto) | Todas las lecciones; si usas otro proveedor, cambia `models.py` (Módulo 1, Lección 3) |
| `models.py` en la raíz del curso | Los fragmentos hacen `from models import model` |
| Cuenta de LangSmith (`LANGSMITH_TRACING=true`) | Ver *discovery* y *activation* de los skills y la inyección de `<agent_memory>`. Opcional pero muy recomendable |
| Ninguna base de datos ni servicio de pago | Los skills y la memoria semilla se crean en un directorio temporal |

---

## Mapa mental del módulo

```
                   El contexto del modelo es LIMITADO y se llena
                                     │
        ┌────────────────────────────┼────────────────────────────┐
        │                            │                            │
   COMPRIMIR                  CARGAR BAJO DEMANDA            RECORDAR ENTRE HILOS
   (Lección 1)                   (Lección 2)                     (Lección 3)
        │                            │                            │
 Sumarización                      Skills                        Memoria
 mensajes acumulados      SKILL.md: nombre+descripción      memory=["/memories/AGENTS.md"]
 → resumen (otra llamada   siempre visibles; el cuerpo      se inyecta en <agent_memory>
 LLM) + archivo histórico   se lee al activarse               y se actualiza con edit_file
        │                            │                            │
 Offloading                   discovery → activation        CompositeBackend → /memories/
 UNA entrada grande →          → execution                    → StoreBackend(namespace)
 archivo + vista previa                                       (el namespace = el ALCANCE)
```

**Hilo conductor:** los tres mecanismos reducen lo que el modelo ve *ahora* sin perder lo que podría necesitar *después* (porque está en un archivo).

---

## Lección 1 · Sumarización y *context offloading*

### 1.1 🎓 Qué aprenderás

- Cómo se llena la ventana de contexto y cuándo se dispara la sumarización.
- Qué contiene un resumen y cómo se inyecta en los mensajes que ve el modelo.
- Cómo el *offloading* guarda resultados de tools y mensajes humanos grandes en el sistema de archivos.
- Reproducir la sumarización con un umbral artificialmente bajo.

### 1.2 🎓 Sumarización (`SummarizationMiddleware`)

- Se activa cuando el total de tokens supera el **85 %** de `max_input_tokens` (por defecto; configurable con `trigger`).
- Los mensajes antiguos se parten en un **keep cutoff** y se sustituyen por un resumen.
- El resumen lo genera **otra llamada LLM** (mismo modelo del agente) con un prompt estructurado:
  - **Session intent** (qué quiere lograr el usuario) · **Key facts & decisions** · **Artifacts** (archivos creados/modificados) · **Next steps**.
- Se inyecta como **un único `HumanMessage`** al principio de los mensajes recientes conservados, con un enlace a las secciones antiguas guardadas (recuperables con `read_file`).
- Actúa en `wrap_model_call`, **antes** de que el modelo vea los mensajes.
- ⚠️ **`state["messages"]` no se reescribe**: lo que cambia es lo que se *envía* al modelo. El evento queda en la clave privada `_summarization_event`.

### 1.3 🎓 Offloading (`FilesystemMiddleware`)

Gestiona **entradas individuales grandes** (no mensajes acumulados): escribe el contenido completo en disco y deja en contexto una vista previa + una ruta.

| Tipo de dato | Umbral aprox. | Ruta | Vista que ve el modelo |
|---|---|---|---|
| Resultado de tool (`ToolMessage`) | ~20 000 tokens | `/large_tool_results/<tool_call_id>` | Primeras y últimas 5 líneas + referencia |
| Mensaje humano | ~50 000 tokens | `/conversation_history/` | Vista previa + referencia |

- Tools **excluidas** del offloading: `ls`, `glob`, `grep`, `read_file`, `edit_file`, `write_file`.
- El agente pagina el contenido con `read_file` (`offset`, `limit`).
- Escribe con el `backend=` del agente: por defecto `StateBackend` (alcance de hilo). Para compartir entre hilos, `CompositeBackend` con `default=` apuntando a disco/almacén real.
- En **deepagents 0.7.0** (versión fijada en los labs) el archivo se llama `/conversation_history/{thread_id}.md`; versiones nuevas lo nombran por ID de sesión.

> 📘 **Ampliación (comprobada con `deepagents 0.7.32`).** El archivo de historial se llama `/conversation_history/session_<identificador>.md`, tal como avisa el curso para las versiones nuevas. Y cuando una tool devuelve algo enorme, el mensaje que recibe el modelo empieza así (en inglés, es texto de la librería): «Tool result too large, the result of this tool call <id> was saved in the filesystem at this path: /large_tool_results/<id> … You can read the result from the filesystem by using the read_file tool … Here is a preview showing the head and tail of the result…». El archivo completo queda en el estado (`files`).

### 1.4 🎓 Diferencia clave

| | Sumarización | Offloading |
|---|---|---|
| Qué trata | Mensajes que **ya se acumularon** | **Una sola entrada grande** antes de que llegue al contexto |

### 1.5 💻 Laboratorio · Sumarización en acción

**Archivo del curso:** `python/m3/m3.1_summarization.py` (fragmento de la lección).

```python
# python/m3/m3.1_summarization.py  (fragmento de la lección)
from langgraph.checkpoint.memory import MemorySaver

from deepagents import create_deep_agent

from models import model

# Baja la ventana de contexto declarada para que la sumarización salte antes del umbral real.
# Hay que pasar el OBJETO model, no un string.
model.profile = {**(model.profile or {}), "max_input_tokens": 700}

agent = create_deep_agent(
    model=model,
    checkpointer=MemorySaver(),
    system_prompt="Eres un asistente útil. Responde siempre con una sola frase, en español.",
)
```

Puntos clave del curso:
- Se pasa el **objeto** `model`, no la cadena `"anthropic:claude-haiku-4-5"`: con la cadena se reinicializa el modelo y se ignora el override de `profile`.
- La demo hace varias invocaciones separadas: funciona por el patrón del Módulo 1 (**checkpointer + mismo `thread_id`**).
- Cambiar el umbral (deepagents 0.7): `trigger=("fraction", 0.5)` para el 50 %.

```bash
uv run python m3/m3.1_summarization.py      # en el repositorio del curso (deepagents 0.7.0)
python 03-Modulo-3-Gestion-de-Contexto/03-Modulo-3-Ejemplo-Final.py sumarizacion   # versión de esta guía
```

🔍 **Salida esperada del curso (resumida):** `stored` crece siempre (historial bruto sin recortar: 2, 4, 6, 8, 10 mensajes) y a partir del turno 3 aparece `model saw : summary + messages[4:]  [SUMMARIZED]`. En el turno 5, «¿qué recuerdas de mí?» → nombre (Alex), empresa (Acme Corp) y la caché distribuida de tres meses.

> ⚠️ **📘 Con `deepagents 0.7.32` el valor 700 falla.** La versión nueva comprueba que **toda** la petición (mensajes + *system prompt* + esquemas de las herramientas) cabe en el 95 % de `max_input_tokens`. El prompt base y las tools de un deep agent ocupan **unos 2 800 tokens** (medido con el contador aproximado de la librería), así que con `700` la primera llamada ya lanza `ContextOverflowError: Context remains above the input budget after compaction…`. Medido en este entorno con un modelo simulado y turnos de ~100 tokens:
>
> | `max_input_tokens` | Resultado |
> |---|---|
> | 700 | `ContextOverflowError` en el primer turno |
> | 3 000 – 3 200 | `ContextOverflowError` en el turno 2–3 |
> | **3 600** | **Sumariza desde el turno 3** (como en el curso) |
> | 4 000 | Sumariza desde el turno 5 |
> | ≥ 4 500 | No llega a sumarizar con estos mensajes |
>
> La ventana útil es estrecha y depende de la versión y del tamaño de tus mensajes: **ajusta el valor** si no salta (sube mensajes o baja la ventana) o si se desborda (sube la ventana). En un modelo real, el contador es el mismo (aproximado), así que las cifras son orientativas.

### 1.6 💻 Laboratorio adaptado a `deepagents 0.7.32`

Este fragmento hace lo mismo que el del curso con una ventana que funciona hoy, y **muestra** lo que el curso explica con texto: que el historial guardado crece, que hay un evento de sumarización y dónde queda el historial completo.

```python
from langgraph.checkpoint.memory import MemorySaver

from deepagents import create_deep_agent

from models import model

VENTANA_DEMO = 3600  # el curso usa 700 con deepagents 0.7.0; en 0.7.32 hace falta algo más

model.profile = {**(model.profile or {}), "max_input_tokens": VENTANA_DEMO}  # OBJETO, no cadena

agent = create_deep_agent(
    model=model,
    checkpointer=MemorySaver(),
    system_prompt="Eres un asistente útil. Responde cada vez con una sola frase, en español.",
)
config = {"configurable": {"thread_id": "m3-sumarizacion"}}  # MISMO hilo en todos los turnos

relleno = (
    "Estoy diseñando una caché distribuida para Acme Corp con un plazo de tres meses "
    "y necesito comparar particionado y replicación. "
)
turnos = [
    "Me llamo Alex, trabajo en Acme Corp y necesito una caché distribuida en tres meses. " + relleno * 4,
    "Dame más detalle sobre el particionado. " + relleno * 4,
    "Ahora cuéntame algo sobre la replicación. " + relleno * 4,
    "¿Y qué pasa con la consistencia entre réplicas? " + relleno * 4,
    "Una última pregunta: ¿qué recuerdas de mí y de mi proyecto?",
]

for numero, turno in enumerate(turnos, start=1):
    result = agent.invoke({"messages": [{"role": "user", "content": turno}]}, config=config)
    estado = agent.get_state(config).values
    evento = estado.get("_summarization_event")  # clave PRIVADA: puede cambiar entre versiones
    marca = f"  [SUMARIZADO: corte en el mensaje {evento['cutoff_index']}]" if evento else ""
    print(f"Turno {numero}: guardados={len(estado['messages'])} mensajes{marca}")

print("🤖", result["messages"][-1].text)
if evento:
    print("📄 Historial completo en:", evento["file_path"])
```

🔍 **Cómo leerlo:** `guardados` crece siempre (2, 4, 6, 8, 10: `state["messages"]` no se recorta); a partir del turno 3 aparece el evento y el modelo recibe «resumen + mensajes recientes». La última pregunta solo se responde bien si el resumen conservó nombre, empresa y proyecto.

> 📘 **Ampliación (comprobada con un modelo simulado).** El evento `_summarization_event` es un diccionario con las claves `cutoff_index`, `summary_message`, `file_path` y `created_at_index`. El `summary_message` empieza por «You are in the middle of a conversation that has been summarized. The full conversation history has been saved to /conversation_history/session_….md should you need to refer back…» y el archivo contiene secciones «Summarized at <fecha>» con los mensajes antiguos. Con un modelo **real** el contenido del resumen lo escribe el modelo: puede omitir detalles (ver la pregunta 6 del quiz).

### 1.7 💻 Laboratorio extra · Offloading de un resultado enorme

Este fragmento **no es de la plataforma**: muestra lo que la lección describe para los resultados de tools.

```python
from langchain_core.tools import tool

from deepagents import create_deep_agent

from models import model


@tool
def informe_ventas_largo() -> str:
    """Devuelve un informe de ventas larguísimo (una línea por cada operación del año)."""
    filas = [f"Operación {i:05d}; cliente C-{i % 97:03d}; importe {(i * 37) % 500 + 9}.99 EUR; estado cerrada" for i in range(1500)]
    return "\n".join(filas)


agent = create_deep_agent(
    model=model,
    tools=[informe_ventas_largo],
    system_prompt="Eres un analista de ventas. Responde en español y, si un resultado es largo, léelo por partes.",
)
result = agent.invoke(
    {"messages": [{"role": "user", "content": "Llama a informe_ventas_largo y dime cuántas operaciones tiene y cuál es el importe de la primera."}]},
    config={"configurable": {"thread_id": "m3-offloading"}},
)

mensaje_tool = next((m for m in result["messages"] if m.type == "tool"), None)
if mensaje_tool is not None:
    print("Lo que recibió el modelo:", len(str(mensaje_tool.content)), "caracteres")
print("Archivos en el estado:", [ruta for ruta in result.get("files", {}) if ruta.startswith("/large_tool_results/")])
```

🔍 **Qué observar:** el modelo recibe solo la vista previa (unos pocos cientos de caracteres) y, para contestar con exactitud, debe **paginar** con `read_file(offset, limit)`; el informe completo (~100 000 caracteres) queda en `/large_tool_results/<id>`. Las tools de archivos (`read_file`, etc.) están excluidas del offloading para que leer un archivo no genere otro archivo.

### 1.8 📝 Quiz (respuestas)

1. `max_input_tokens = 200 000` por defecto → **D**: ~170 000 (85 %).
2. ¿Cómo se genera el resumen? → **C**: llamada LLM separada con el mismo modelo.
3. ¿Dónde aparece el resumen? → **D**: como `HumanMessage` delante de los mensajes recientes.
4. Tras dos sumarizaciones, ¿qué hay en `state["messages"]`? → **B**: todos los mensajes originales.
5. `model.profile[...] = 700` + `create_deep_agent(model="anthropic:...")` y no se dispara → **C**: la cadena crea una instancia nueva y tu objeto editado no se usa.
6. El resumen omitió un detalle exacto → **C**: `read_file` sobre el archivo de historial que cita el resumen.

### 1.9 📝 Homework · Sumarización encadenada

**Archivo del curso:** `python/m3/m3.1_homework.py` (solución del curso: `m3.1_homework_filled.py`, planificar un huerto).

- **TODO 1:** lista de **≥ 8 turnos** de usuario sobre un tema libre: un detalle concreto en el turno 1 o 2, varios turnos más y un último turno que pida recordar ese detalle.
- **TODO 2:** elige `model.profile["max_input_tokens"]` para que la sumarización salte **al menos dos veces** antes del último turno. En el curso es un valor en **miles bajos** (la referencia usa **3000** con diez turnos). Mucho menor → resume casi cada turno y el recuerdo final falla.
- Objetivo: comprobar que el modelo recuerda el detalle inicial y que el archivo de historial acumula varias secciones «Summarized at …».

> ⚠️ **📘 Con `deepagents 0.7.32` el valor 3000 del curso tampoco sirve** (ver tabla de la sección 1.5: la ventana debe superar el prompt base de ~2 800 tokens más los mensajes). Empieza con el valor de la tabla y ajusta con tus turnos; la regla es: **ventana > prompt base + mensajes del último turno**, y **ventana × 0,85 < prompt base + mensajes acumulados** en el momento en que quieres que salte.

Nota del curso: si el agente hace `read_file` de su propio historial, puede aparecer una sección «Summarized at …» en blanco o duplicada: es comportamiento esperado.

### 1.10 ⚠️ Problemas frecuentes

| Problema | Causa | Solución |
|---|---|---|
| Nunca se dispara | Pasaste la cadena del modelo | Pasa el objeto `model` editado |
| `ContextOverflowError` en el primer turno | (0.7.32) La ventana declarada es menor que el prompt base + tools | Sube `max_input_tokens` por encima de ~3 000 |
| El historial no se acumula | Falta checkpointer o cambia el `thread_id` | `MemorySaver` + mismo `thread_id` |
| Esperabas que `state["messages"]` se recortara | Malentendido | Solo cambia lo que se envía al modelo |
| El recuerdo falla | Umbral demasiado bajo (resume casi cada turno) | Sube `max_input_tokens` |

### 📌 Conceptos de la Lección 1

| Concepto | Idea clave | Dato |
|---|---|---|
| Sumarización | Salta al 85 % de `max_input_tokens`; resumen por llamada LLM aparte | `SummarizationMiddleware`, `trigger=("fraction", 0.5)` |
| Qué cambia | Lo que se **envía** al modelo; `state["messages"]` no se reescribe | `_summarization_event` (privado) |
| Offloading | Entradas grandes → archivo + vista previa | Tool ≈ 20 000 tokens; humano ≈ 50 000 |
| Rutas | Dónde queda el contenido completo | `/large_tool_results/…`, `/conversation_history/…` |
| Demo | Pasa el **objeto** `model` y baja `profile["max_input_tokens"]` | `model.profile = {**model.profile, …}` |

---

## Lección 2 · Skills

### 2.1 🎓 Concepto

Un **skill** es un directorio con un archivo **`SKILL.md`**, siguiendo el estándar abierto *Agent Skills* (compartible entre agentes y equipos).

| Aspecto | Tool | Skill |
|---|---|---|
| Qué es | Función que el modelo invoca | Instrucciones en markdown (+ scripts opcionales) |
| Qué hace | Ejecuta una acción y devuelve un resultado | No actúa solo: el agente lo lee con `read_file` |
| Uso | El modelo la llama | Se activa cuando la tarea encaja con su `description` |

Un skill dice al agente **qué herramientas existentes usar y cómo**.

### 2.2 🎓 Anatomía de `SKILL.md`

Frontmatter YAML + cuerpo (instrucciones).

| Campo | ¿Obligatorio? | Notas |
|---|---|---|
| `name` | Sí | Minúsculas, alfanumérico y guiones; debe coincidir con el nombre del directorio |
| `description` | Sí | Cuándo usarlo; breve; siempre en contexto |
| `allowed-tools` | No | Nombres de tools separados por espacios |
| `compatibility` | No | Requisitos de entorno/versión |
| `metadata` | No | Pares clave-valor arbitrarios |

- Si el directorio y `name` no coinciden → aviso, pero el skill carga.
- Si falta `name` o `description` → el skill **se omite** con aviso.
- `SkillsMiddleware` lee los `SKILL.md` **desde código** (no por tool call del modelo) y conserva solo `name` y `description`.
- La `description` debe responder a **«¿cuándo debo usar este skill?»**, no describir cómo funciona por dentro.

> 📘 **Ampliación (comprobada con `deepagents 0.7.32`).** Con un `SKILL.md` que tiene `description` pero no `name`, el registro muestra: «Skipping /skills/roto/SKILL.md: missing required 'name' or 'description'» y el skill no aparece en el prompt; el resto de skills carga con normalidad.

### 2.3 🎓 Divulgación progresiva (3 etapas)

1. **Discovery:** antes de ejecutar el modelo, el SDK inyecta en el system prompt `name` + `description` de cada skill:
   ```text
   ## Skills System

   Available skills:
   - **qualify-lead**: Use when the user wants to qualify a sales lead or prospect.
     -> Read skills/qualify-lead/SKILL.md for full instructions.
   ```
2. **Activation:** cuando la tarea encaja, el agente hace `read_file` del `SKILL.md`; el cuerpo entra en contexto solo entonces.
3. **Execution:** sigue las instrucciones, usa las tools y los archivos que el skill referencia.

Extras: el agente puede editar sus propios skills; los skills pueden incluir `scripts/` ejecutables en un sandbox.

> 📘 **Ampliación (comprobada con `deepagents 0.7.32`).** El texto real del prompt es algo más largo que el de la lección: abre con «## Skills System», explica que hay una biblioteca de skills, indica la ruta de la fuente (`/skills`), lista «**Available Skills:**» con `- **qualify-lead**: <descripción>` seguido de `-> Read `/skills/qualify-lead/SKILL.md` for full instructions` y añade una sección «How to Use Skills (Progressive Disclosure)». El cuerpo del `SKILL.md` **no** aparece hasta que el agente lo lee.

### 2.4 💻 Cómo usar skills (3 pasos)

**1. Crear el directorio**

```text
skills/
  qualify-lead/
    SKILL.md
  draft-pitch/
    SKILL.md
```

**2. Escribir metadatos e instrucciones** (ejemplo adaptado y traducido):

```markdown
---
name: qualify-lead
description: Úsalo cuando el usuario quiera calificar un lead o prospecto de ventas.
---

# Calificar un lead

Pasos a seguir...
```

**3. Registrar en el backend** (adaptado de la lección):

```python
import tempfile

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend

from models import model

raiz = tempfile.mkdtemp()  # en tu proyecto: la carpeta que contiene skills/, p. ej. la de agent-files
backend = FilesystemBackend(root_dir=raiz, virtual_mode=True)

agent = create_deep_agent(
    model=model,
    backend=backend,
    skills=["/skills"],  # ruta dentro del backend
)
```

**Caso de estudio del curso:** el agente interno de Stripe (Kai) gestiona **> 1 000 skills**; por encima de unos cientos, elegir solo por descripción pierde precisión, y se añade un segundo filtro con la lista `allowedTools` de cada skill.

### 2.5 💻 Laboratorio · Sales Assistant con skills

**Archivos del curso, en `python/m3/`:**
- `skills/qualify-lead/SKILL.md` — `description`: calificar un lead; procedimiento **BANT** (*Budget, Authority, Need, Timeline*); clasificación final *Qualified* (presupuesto claro, decisor confirmado, necesidad definida, decisión en 90 días), *Nurture* (seguimiento en 30 días) o *Disqualify*.
- `skills/draft-pitch/SKILL.md` — `description`: redactar un pitch/mensaje de prospección; 5 pasos (investigar, gancho, propuesta de valor, prueba social, CTA de bajo esfuerzo); < 150 palabras.
- `m3.2_scratch_agent_skills.py` (equivalente adaptado).

Los dos `SKILL.md` en español (**reconstrucción**: el curso los describe, no los reproduce literalmente):

```markdown
---
name: qualify-lead
description: Úsalo cuando el usuario quiera calificar un lead o prospecto de ventas.
---

# Calificar un lead (método BANT)

1. Pregunta o extrae del mensaje: **B**udget (presupuesto), **A**uthority (quién decide),
   **N**eed (necesidad real) y **T**imeline (plazo de decisión).
2. Clasifica el lead:
   - **Qualified**: presupuesto claro, decisor confirmado, necesidad definida y decisión en 90 días.
   - **Nurture**: falta algún dato o el plazo es mayor; programa un seguimiento en 30 días.
   - **Disqualify**: sin presupuesto, sin decisor accesible o sin necesidad.
3. Responde con un resumen en tres partes: datos BANT, clasificación y siguiente paso.
```

```markdown
---
name: draft-pitch
description: Úsalo cuando el usuario quiera redactar un mensaje de prospección o un pitch de ventas.
---

# Redactar un pitch

1. Investiga qué hace la empresa y cuál puede ser su dolor.
2. Abre con un gancho específico (nunca un saludo genérico).
3. Propuesta de valor en una frase.
4. Prueba social breve (un cliente o un dato).
5. Cierra con una llamada a la acción de bajo esfuerzo.

Máximo **150 palabras**.
```

El agente (equivalente adaptado de `m3.2_scratch_agent_skills.py`). Este fragmento **crea los dos skills** en un directorio temporal para que se pueda ejecutar tal cual; en tu proyecto los tendrías como archivos junto al script:

```python
import tempfile
from pathlib import Path

from deepagents import create_deep_agent
from deepagents.backends.filesystem import FilesystemBackend

from models import model

SKILLS = {
    "qualify-lead": (
        "---\nname: qualify-lead\ndescription: Úsalo cuando el usuario quiera calificar un lead o prospecto de ventas.\n---\n\n"
        "# Calificar un lead (método BANT)\n\nExtrae Budget, Authority, Need y Timeline y clasifica: Qualified, Nurture o Disqualify.\n"
    ),
    "draft-pitch": (
        "---\nname: draft-pitch\ndescription: Úsalo cuando el usuario quiera redactar un mensaje de prospección o un pitch de ventas.\n---\n\n"
        "# Redactar un pitch\n\nGancho específico, propuesta de valor, prueba social y llamada a la acción. Máximo 150 palabras.\n"
    ),
}

m3_dir = Path(tempfile.mkdtemp(prefix="m3_skills_"))  # en tu proyecto: Path(__file__).parent
for nombre, contenido in SKILLS.items():
    (m3_dir / "skills" / nombre).mkdir(parents=True)  # el directorio debe llamarse como `name`
    (m3_dir / "skills" / nombre / "SKILL.md").write_text(contenido, encoding="utf-8")

backend = FilesystemBackend(root_dir=str(m3_dir), virtual_mode=True)

agent = create_deep_agent(
    model=model,
    name="Sales_Assistant",
    backend=backend,
    skills=["/skills"],
    system_prompt="Eres un asistente de ventas. Responde en español.",
)

peticion = (
    "Califica este lead: una empresa de logística de 200 personas; la VP de Ventas es quien decide; "
    "tienen 45 000 € de presupuesto para un CRM; su problema es la visibilidad del pipeline; "
    "quieren implantarlo en el tercer trimestre."
)
result = agent.invoke({"messages": [{"role": "user", "content": peticion}]})
print(result["messages"][-1].text)
```

Peticiones de prueba del curso: (1) calificar el lead de arriba; (2) «Escribe un mensaje de prospección en frío para una empresa de logística mediana».

```bash
uv run ./m3/m3.2_scratch_agent_skills.py     # en el repositorio del curso
python 03-Modulo-3-Gestion-de-Contexto/03-Modulo-3-Ejemplo-Final.py skills   # versión de esta guía (muestra qué skills se activan)
```

🔍 **Esperado (curso):** para la primera petición, probablemente *Qualified* (la salida varía).

**Qué revisar en LangSmith:**
1. 1.ª llamada al LLM: el system prompt muestra la sección *Skills System* con ambos nombres y descripciones, **sin** el cuerpo → **discovery**.
2. Activa **«Hidden runs»** para ver el árbol completo, incluidos los middlewares.
3. Busca `read_file` dentro de `FilesystemMiddleware` → pestaña **Output**: debe aparecer el cuerpo del skill elegido → **activation**.
4. Repite con ambas peticiones y compara qué skill se carga.

> 📘 **Ampliación (comprobada con modelo simulado).** Sin LangSmith también puedes comprobar la *activation*: recorre `result["messages"]` y busca las llamadas a `read_file` cuya ruta acabe en `SKILL.md`. Es lo que hace el ejemplo final (`herramientas_leidas`). Un modelo simulado que lee `/skills/qualify-lead/SKILL.md` recibe el cuerpo del skill como resultado de la tool: la mecánica funciona; **qué skill elige un modelo real** depende de las descripciones.

### 2.6 📝 Quiz (respuestas)

1. ¿Cómo se lee el frontmatter y cuándo hace `read_file` el modelo? → **B**: el middleware lo lee en código; el modelo llama a `read_file` cuando una tarea encaja.
2. Descripción «Scores leads using BANT, writes a three-part summary…» que casi nunca se activa → **C**: reescribirla para indicar **cuándo** usarlo.
3. ¿Por qué solo nombre y descripción en el system prompt? → **A**: contexto pequeño; el cuerpo se carga al activarse.
4. `SKILL.md` con `description` pero sin `name` → **C**: se omite y se registra un aviso.

### 2.7 📝 Homework · Skill con archivo de referencia

**Archivo del curso:** `python/m3/m3.2_homework.py` (solución del curso: `m3.2_homework_filled.py`, planificación de entrenamientos con un entrenador personal intenso).

- **TODO 1:** `SKILL.md` (con frontmatter) para un flujo propio no relacionado con ventas (entrenamientos, revisar un CV, clasificar un bug…). Debe decir al agente que lea `reference.md` para los detalles, sin repetirlos. `name` = `SKILL_NAME` exactamente.
- **TODO 2:** `reference.md` con los datos concretos (cifras, plantillas, hechos).
- **TODO 3:** system prompt y pregunta del usuario que active el skill por su descripción.
- El script comprueba si hubo `read_file` sobre `reference.md` e informa.

Esqueleto orientativo (**no es del curso**; los `TODO` son para que los rellenes tú):

```python
import tempfile
from pathlib import Path

from deepagents import create_deep_agent
from deepagents.backends.filesystem import FilesystemBackend

from models import model

SKILL_NAME = "todo-nombre-del-skill"  # minúsculas y guiones; igual que el directorio
SKILL_MD = f"""\
---
name: {SKILL_NAME}
description: TODO cuándo debe usarse este skill
---

# TODO título

Lee /skills/{SKILL_NAME}/reference.md para los detalles concretos. No los repitas aquí.
"""
REFERENCE_MD = "# TODO datos concretos: cifras, plantillas, hechos\n"
SYSTEM_PROMPT = "TODO persona y reglas. Responde en español."
PREGUNTA = "TODO una petición que active el skill por su descripción"

raiz = Path(tempfile.mkdtemp(prefix="m3_hw_"))
(raiz / "skills" / SKILL_NAME).mkdir(parents=True)
(raiz / "skills" / SKILL_NAME / "SKILL.md").write_text(SKILL_MD, encoding="utf-8")
(raiz / "skills" / SKILL_NAME / "reference.md").write_text(REFERENCE_MD, encoding="utf-8")

agent = create_deep_agent(
    model=model,
    backend=FilesystemBackend(root_dir=str(raiz), virtual_mode=True),
    skills=["/skills"],
    system_prompt=SYSTEM_PROMPT,
)
result = agent.invoke({"messages": [{"role": "user", "content": PREGUNTA}]})

leidos = [
    llamada["args"].get("file_path")
    for mensaje in result["messages"]
    for llamada in (getattr(mensaje, "tool_calls", []) or [])
    if llamada["name"] == "read_file"
]
print("¿Leyó reference.md?", any(str(ruta).endswith("reference.md") for ruta in leidos))
print(result["messages"][-1].text)
```

**Extensión opcional (curso):** `FilesystemBackend` a un directorio real; registra con `skills=[...]` o `SkillsMiddleware(backend=..., sources=[...])` en `middleware=[...]`; añade `scripts/`, referencias y configuración, referenciándolos con rutas absolutas; si hay scripts, da al agente shell/sandbox ([Módulo 2](../02-Modulo-2-Entorno-de-Ejecucion/02-Modulo-2-Entorno-de-Ejecucion-ESTUDIO.md), Lección 3); si no, indica en el `SKILL.md` que solo se lean.

```text
skills/
  your-skill/
    SKILL.md
    reference.md
    scripts/
      helper.py
```

### 2.8 ⚠️ Problemas frecuentes

| Problema | Causa | Solución |
|---|---|---|
| El skill no se activa | `description` vaga o que explica el funcionamiento | Reescríbela: cuándo usarlo, breve y específica |
| No aparece | Falta `name` o `description` | Añade ambos |
| Aviso de nombre | `name` ≠ directorio | Igualarlos |
| No encuentra `SKILL.md` | Ruta mala en `skills=[...]` o backend | Comprueba `/skills/<nombre>/SKILL.md` |
| Script que no corre | Sin tool de ejecución | Shell/sandbox, o que solo lo lea |

### 📌 Conceptos de la Lección 2

| Concepto | Idea clave | Código |
|---|---|---|
| Skill | Directorio con `SKILL.md` (estándar *Agent Skills*) | `skills/<nombre>/SKILL.md` |
| Metadatos | `name` y `description` obligatorios; la `description` dice **cuándo** | frontmatter YAML |
| Divulgación progresiva | *discovery* → *activation* → *execution* | `read_file` del `SKILL.md` |
| Registro | Ruta dentro del backend | `skills=["/skills"]` |
| Skill ≠ tool | El skill no actúa solo: guía el uso de las tools | — |

---

## Lección 3 · Memoria

### 3.1 🎓 Qué aprenderás

- Distinguir memoria **a corto plazo** (historial de un hilo) de **a largo plazo** (persiste entre hilos).
- Entender que en Deep Agents **la memoria son archivos**.
- Activar memoria con `memory=[...]` y saber cómo se inyecta en el prompt.
- Configurar un `CompositeBackend` con `/memories/` respaldada por un `StoreBackend`.
- Elegir un **alcance (*scope*)** con el *namespace* y verificar el aislamiento entre usuarios.

### 3.2 🎓 Corto frente a largo plazo

| Ámbito | Descripción |
|---|---|
| **Corto plazo** | Historial de un hilo; lo gestiona el *checkpointer*; no persiste más allá del hilo |
| **Largo plazo** | Lo aprendido que debe mantenerse entre hilos (preferencias, convenciones, hechos recurrentes); en un almacén/sistema de archivos persistente |

La distinción es de **ámbito, no de duración**: un checkpointer respaldado por BD sigue siendo corto plazo porque su historial solo existe en el hilo que lo creó. El checkpointer **carga** el historial al iniciar y lo **guarda** tras cada paso; el LLM nunca habla con él.

### 3.3 🎓 Memoria = archivos

- Convención: un markdown como `/memories/AGENTS.md`, que el agente actualiza con `edit_file`. No hay una API de BD de memoria aparte.
- Si **no** pasas `memory=[...]`, el archivo puede existir pero **no se carga** como memoria.

| | Memoria | Skills |
|---|---|---|
| Siempre visible | Contenido cargado | Nombres y descripciones |
| Cuándo se carga el contenido | Proactivamente, todo el run | Bajo demanda, al activarse |
| Uso típico | Hechos e instrucciones persistentes | Flujos y procedimientos reutilizables |

### 3.4 🎓 Inyección y actualización

`memory=[...]` crea `MemoryMiddleware`. En cada run: (1) carga los archivos del backend, (2) guarda el contenido en el estado, (3) añade la memoria al system prompt dentro de un bloque **`<agent_memory>`**.

- El middleware instruye al agente sobre cuándo persistir información («recuerda esto»).
- La ruta es **fija** (la define `memory=[...]`); lo que varía es dónde se almacena su contenido.
- La memoria se carga al **iniciar** el hilo: una actualización aparece en `<agent_memory>` en un **hilo nuevo**, no en turnos posteriores del mismo.
- ⚠️ **No guardes secretos** (API keys, credenciales, tokens, contraseñas).

> 📘 **Ampliación (comprobada con `deepagents 0.7.32` y un modelo simulado).** El bloque inyectado tiene este aspecto: `<agent_memory>` + la ruta del archivo + su contenido + `</agent_memory>`, seguido de un bloque `<memory_guidelines>` (en inglés) que explica que ese texto procede de archivos, que puede estar desfasado y que, para guardar algo nuevo, debe usarse `edit_file`. Comprobado también que `agent.invoke(..., context={...})` funciona **sin declarar** un `context_schema` y que la función de *namespace* recibe ese contexto en `runtime.context`.

### 3.5 🎓 Dónde vive la memoria

- **`CompositeBackend`:** el *router* (envía `/memories/` a un `StoreBackend`, el resto a otro).
- **`StoreBackend`:** el *adaptador* (envuelve un `store` + *namespace* y lo expone como ruta de archivo virtual).
- **`store`:** la *base de datos* (`BaseStore`, p. ej. `InMemoryStore()`; **solo desarrollo**, en producción un store y un checkpointer persistentes).

| Componente | Ámbito | ¿Persiste tras el hilo? | Uso |
|---|---|---|---|
| `StateBackend` | Un hilo | No | Archivos de trabajo temporales |
| `StoreBackend` | Namespace que defines | Sí | Memoria a largo plazo |
| `CompositeBackend` | N/A (enruta) | Según la ruta | Separar trabajo de memoria |

### 3.6 🎓 Alcance (*namespace*)

| Alcance | Namespace | Úsalo cuando… |
|---|---|---|
| Asistente compartido | `("memory", assistant_id)` | Todos comparten las mismas instrucciones |
| Usuario | `("memory", user_id)` | Las preferencias siguen al usuario entre hilos |
| Workspace | `("memory", workspace_id)` | Un equipo/proyecto comparte convenciones |
| Usuario dentro de workspace | `("memory", workspace_id, user_id)` | Preferencias privadas dentro de un workspace |
| Asistente + usuario | `("memory", assistant_id, user_id)` | Memorias distintas por asistente |

- Cada combinación es una **clave exacta distinta** (`(m, a)` y `(m, a, u)` no se solapan).
- La forma de la tupla se fija **una vez** en la función de *namespace*.
- Memorias privadas con el mismo namespace → fuga entre usuarios. Memoria de equipo demasiado acotada → no se reutilizan convenciones compartidas.

### 3.7 💻 Código de la lección

**`/memories/AGENTS.md` de ejemplo** (traducido):

```markdown
# Guías del proyecto

## Estilo de código
- Usa anotaciones de tipo
- Prefiere pathlib.Path para operar con archivos

## Flujo de trabajo
- Ejecuta los tests con: pytest
```

**Activar memoria**

```python
from deepagents import create_deep_agent

from models import model

agent = create_deep_agent(
    model=model,
    memory=["/memories/AGENTS.md"],
)
```

**Backend compuesto con store (namespace usuario + workspace) e invocación con contexto**

```python
from langgraph.store.memory import InMemoryStore

from deepagents import create_deep_agent
from deepagents.backends import CompositeBackend, StateBackend, StoreBackend

from models import model

store = InMemoryStore()  # SOLO desarrollo


def memory_namespace(runtime):
    """Namespace de la memoria: una por usuario dentro de cada workspace."""
    user_id = runtime.context["user_id"]
    workspace_id = runtime.context["workspace_id"]
    return ("memory", workspace_id, user_id)


agent = create_deep_agent(
    model=model,
    backend=CompositeBackend(
        default=StateBackend(),
        routes={"/memories/": StoreBackend(namespace=memory_namespace)},
    ),
    store=store,
    memory=["/memories/AGENTS.md"],
)

# Invocar con contexto: lo recibe la función de namespace en runtime.context
result = agent.invoke(
    {"messages": [{"role": "user", "content": "Recuerda que prefiero respuestas concisas."}]},
    context={"user_id": "u_123", "workspace_id": "acme"},
)
print(result["messages"][-1].text)
```

### 3.8 💻 Laboratorio · Coding Assistant con memoria

**Archivo del curso:** `python/m3/m3.3_memory_agent.py`. La lección **no muestra su código**; solo su estructura: `CompositeBackend` (directorio de trabajo por defecto + `/memories/` a `StoreBackend`), *namespace* derivado del contexto de ejecución, `/memories/AGENTS.md` sembrado en un store en memoria, y **dos invocaciones**: (1) responde usando la memoria, (2) dispara una escritura de memoria.

Reconstrucción propia a partir de esa descripción (no es el fichero del repositorio):

```python
from langgraph.store.memory import InMemoryStore

from deepagents import create_deep_agent
from deepagents.backends import CompositeBackend, StateBackend, StoreBackend
from deepagents.backends.utils import create_file_data

from models import model

MEMORIA_SEMILLA = """\
# Guías del proyecto

## Estilo de código
- Usa anotaciones de tipo
- Prefiere pathlib.Path para operar con archivos

## Flujo de trabajo
- Ejecuta los tests con: pytest
- Linting: flake8
"""

contexto = {"user_id": "u_alex", "workspace_id": "acme"}
namespace = ("memory", contexto["workspace_id"], contexto["user_id"])

store = InMemoryStore()
store.put(namespace, "/AGENTS.md", create_file_data(MEMORIA_SEMILLA))  # siembra la memoria


def memory_namespace(runtime):
    """Misma forma de tupla que la usada para sembrar la memoria."""
    return ("memory", runtime.context["workspace_id"], runtime.context["user_id"])


agent = create_deep_agent(
    model=model,
    backend=CompositeBackend(
        default=StateBackend(),
        routes={"/memories/": StoreBackend(namespace=memory_namespace)},
    ),
    store=store,
    memory=["/memories/AGENTS.md"],
    system_prompt="Eres un asistente de programación. Responde en español y de forma breve.",
)

# Invocación 1: la respuesta sale de <agent_memory>, sin llamar a ninguna tool.
r1 = agent.invoke(
    {"messages": [{"role": "user", "content": "¿Qué herramienta de linting usamos en este proyecto?"}]},
    config={"configurable": {"thread_id": "mem-a"}},
    context=contexto,
)
print("🤖", r1["messages"][-1].text)

# Invocación 2 (hilo nuevo): debe EDITAR el archivo de memoria.
r2 = agent.invoke(
    {"messages": [{"role": "user", "content": "Recuerda que hemos cambiado de flake8 a ruff para el linting."}]},
    config={"configurable": {"thread_id": "mem-b"}},
    context=contexto,
)
print("🤖", r2["messages"][-1].text)

guardado = store.get(namespace, "/AGENTS.md")
print(guardado.value["content"] if guardado else "(sin memoria)")
```

```bash
uv run ./m3/m3.3_memory_agent.py     # en el repositorio del curso
python 03-Modulo-3-Gestion-de-Contexto/03-Modulo-3-Ejemplo-Final.py memoria   # versión de esta guía
```

🔍 **Esperado (curso):** al final se imprime el contenido almacenado de `/memories/AGENTS.md`, **con la nota sobre `ruff` para el linting**.
**En LangSmith:** Run 1 → `<agent_memory>` en el system prompt con el contenido y respuesta directa; Run 2 → `edit_file` sobre `/memories/AGENTS.md` añadiendo la nota del cambio a `ruff`.

> 📘 **Ampliación (comprobada con `deepagents 0.7.32`).** Para **sembrar** el archivo se usa `store.put(namespace, "/AGENTS.md", create_file_data(texto))`: el almacén guarda un diccionario con `content`, `encoding`, `created_at` y `modified_at`, y la clave es la ruta **sin** el prefijo `/memories` (el *router* lo quita). `create_file_data` está en `deepagents.backends.utils`, un módulo interno que podría cambiar. Con un modelo simulado que hace `edit_file` sobre `/memories/AGENTS.md`, el texto del store cambia de «Linting: flake8» a «Linting: ruff» y un hilo nuevo ya lo ve en su `<agent_memory>`. Que un **modelo real** decida guardar la nota por sí solo depende del modelo y de la formulación de la petición.

### 3.9 📝 Quiz (respuestas)

1. Hilo A: «prefiero unidades métricas»; al día siguiente, hilo B. ¿Qué lo permite? → **B**: archivo de memoria en una ruta `StoreBackend` con el mismo namespace.
2. `/memories/AGENTS.md` existe pero no está en `memory` → **D**: ningún bloque de memoria; solo accesible con tools de archivos.
3. ¿Dónde confirmas la inyección? → **C**: bloque `<agent_memory>` del mensaje de sistema.
4. «Recuerda que prefiero respuestas cortas» → **A**: `edit_file` sobre una ruta de memoria configurada.
5. `/memories/` con namespace `("memory", assistant_id)` y preferencias personales → **B**: todos los usuarios comparten el mismo archivo; las preferencias se filtran.

### 3.10 📝 Homework · Aislamiento de memoria entre usuarios

**Archivo del curso:** `python/m3/m3.3_homework.py` (solución del curso: `m3.3_homework_filled.py`, notas de riego de plantas). El código no aparece en la lección.

Ejecuta el mismo agente con **dos contextos** (mismo workspace, distinto usuario; *namespace* `("memory", workspace_id, user_id)`).

- **TODO 1:** dos memorias semilla distintas (`CONTEXT_A` y `CONTEXT_B`), mismo tema general con datos específicos diferentes (así una fuga se nota).
- **TODO 2:** tres prompts: (a) pregunta respondible **solo** con la semilla de A; (b) «recuerda esto» que añada un hecho nuevo y distintivo bajo A; (c) **la misma pregunta** bajo B → debe responder con lo de B (o nada), nunca lo de A.
- El script imprime la memoria final de ambos contextos y señala si el aislamiento se mantuvo.

Ejemplo **propio** (no es del curso) con las tres piezas rellenas; cámbialo por tu tema:

```python
from langgraph.store.memory import InMemoryStore

from deepagents import create_deep_agent
from deepagents.backends import CompositeBackend, StateBackend, StoreBackend
from deepagents.backends.utils import create_file_data

from models import model

CONTEXT_A = {"user_id": "ana", "workspace_id": "huerto"}
CONTEXT_B = {"user_id": "bruno", "workspace_id": "huerto"}
SEMILLA_A = "# Riego\n- Los tomates de Ana se riegan cada 2 días\n"
SEMILLA_B = "# Riego\n- Las lechugas de Bruno se riegan a diario\n"

PREGUNTA = "¿Cada cuánto riego mis plantas? Contesta solo con lo que sepas de mí."
RECUERDA_A = "Recuerda que mi albahaca necesita sol directo por la mañana."


def memory_namespace(runtime):
    """Un namespace por usuario dentro de cada workspace."""
    return ("memory", runtime.context["workspace_id"], runtime.context["user_id"])


store = InMemoryStore()
for contexto, semilla in ((CONTEXT_A, SEMILLA_A), (CONTEXT_B, SEMILLA_B)):
    ns = ("memory", contexto["workspace_id"], contexto["user_id"])
    store.put(ns, "/AGENTS.md", create_file_data(semilla))

agent = create_deep_agent(
    model=model,
    backend=CompositeBackend(default=StateBackend(), routes={"/memories/": StoreBackend(namespace=memory_namespace)}),
    store=store,
    memory=["/memories/AGENTS.md"],
    system_prompt="Eres un asistente de jardinería. Responde en español y de forma breve.",
)


def preguntar(texto, contexto, hilo):
    """Invoca el agente con el contexto de un usuario y devuelve el texto de la respuesta."""
    resultado = agent.invoke(
        {"messages": [{"role": "user", "content": texto}]},
        config={"configurable": {"thread_id": hilo}},
        context=contexto,
    )
    return resultado["messages"][-1].text


print("A:", preguntar(PREGUNTA, CONTEXT_A, "hw-a1"))
preguntar(RECUERDA_A, CONTEXT_A, "hw-a2")
print("B:", preguntar(PREGUNTA, CONTEXT_B, "hw-b1"))

for etiqueta, contexto in (("A", CONTEXT_A), ("B", CONTEXT_B)):
    item = store.get(("memory", contexto["workspace_id"], contexto["user_id"]), "/AGENTS.md")
    print(f"--- Memoria final de {etiqueta} ---\n{item.value['content']}")
fuga = "albahaca" in store.get(("memory", "huerto", "bruno"), "/AGENTS.md").value["content"].lower()
print("¿Fuga hacia B?", fuga, "(debe ser False)")
```

### 3.11 💻 Extensión opcional · Memoria compartida de equipo

Lo contrario del aislamiento: todos los miembros de un workspace leen y añaden a la **misma** memoria. Archivo nuevo con `CompositeBackend` + `StateBackend` + `StoreBackend` + `memory=["/memories/AGENTS.md"]` y un namespace **solo por workspace** (reconstrucción propia, no es de la lección):

```python
from langgraph.store.memory import InMemoryStore

from deepagents import create_deep_agent
from deepagents.backends import CompositeBackend, StateBackend, StoreBackend
from deepagents.backends.utils import create_file_data

from models import model


def workspace_namespace(runtime):
    """Namespace solo por workspace: todos los usuarios comparten la memoria."""
    return ("memory", runtime.context["workspace_id"])


store = InMemoryStore()
store.put(("memory", "acme"), "/AGENTS.md", create_file_data("# Convenciones del equipo\n- Los commits se escriben en español\n"))

agent = create_deep_agent(
    model=model,
    backend=CompositeBackend(default=StateBackend(), routes={"/memories/": StoreBackend(namespace=workspace_namespace)}),
    store=store,
    memory=["/memories/AGENTS.md"],
)

alice = {"user_id": "alice", "workspace_id": "acme"}
bob = {"user_id": "bob", "workspace_id": "acme"}
agent.invoke(
    {"messages": [{"role": "user", "content": "Recuerda que las ramas se nombran feature/<ticket>."}]},
    config={"configurable": {"thread_id": "equipo-1"}},
    context=alice,
)
respuesta = agent.invoke(
    {"messages": [{"role": "user", "content": "¿Cómo se nombran las ramas en este equipo?"}]},
    config={"configurable": {"thread_id": "equipo-2"}},
    context=bob,
)
print(respuesta["messages"][-1].text)
print(store.get(("memory", "acme"), "/AGENTS.md").value["content"])
```

Ejecuta con `{"workspace_id": "acme", "user_id": "alice"}` y `{"workspace_id": "acme", "user_id": "bob"}`: Alice pide recordar un hecho, luego preguntas a Bob lo mismo y compruebas que lo ve.
⚠️ Bob **no hará ninguna llamada a tool** para ver esa memoria (ya está en el prompt): verifica el contenido del *store* o el texto de su respuesta, no busques *tool calls*.

### 3.12 ⚠️ Problemas frecuentes

| Problema | Causa / solución |
|---|---|
| El agente no ve el archivo | Falta `memory=[...]` |
| La actualización no aparece en el mismo hilo | La memoria se carga al inicio; verás el cambio en un **hilo nuevo** |
| No persiste entre hilos | La ruta apunta a `StateBackend`; usa `StoreBackend` en `/memories/` |
| Fuga entre usuarios | Namespace sin `user_id` con datos privados |
| Memoria de equipo no compartida | Namespace demasiado acotado (incluye `user_id`) |
| `InMemoryStore` en producción | Solo desarrollo; usa store y checkpointer persistentes |
| Secretos en memoria | Nunca guardes claves, tokens ni contraseñas |
| `KeyError` al leer `runtime.context[...]` | Invocaste sin `context={...}` o con claves distintas a las de tu función de namespace |

### 📌 Conceptos de la Lección 3

| Concepto | Idea clave | Código |
|---|---|---|
| Corto plazo | Historial del hilo (checkpointer) | `checkpointer=MemorySaver()` |
| Largo plazo | Archivos que persisten entre hilos | `memory=["/memories/AGENTS.md"]` |
| Inyección | La memoria entra en el prompt al iniciar el hilo | bloque `<agent_memory>` |
| Persistencia | La ruta decide dónde se guarda | `routes={"/memories/": StoreBackend(…)}` |
| Alcance | El *namespace* decide quién comparte la memoria | `StoreBackend(namespace=fn)` |
| Contexto | Datos de la invocación para el namespace | `agent.invoke(…, context={…})` |

---

## Resumen del Módulo 3

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Que se resuma la conversación al llenarse | Automático (`SummarizationMiddleware`); umbral 85 % de `max_input_tokens` |
| Probar la sumarización con pocos turnos | `model.profile = {**model.profile, "max_input_tokens": N}` y pasar el **objeto** `model` (N ≈ 3 600 en `deepagents 0.7.32`) |
| Recuperar un detalle que el resumen omitió | `read_file` sobre el archivo de historial que cita el resumen |
| Evitar que un resultado enorme llene el contexto | Automático: se guarda en `/large_tool_results/<id>` con vista previa |
| Dar un procedimiento reutilizable al agente | `skills/<nombre>/SKILL.md` + `skills=["/skills"]` + un backend que lo contenga |
| Que un skill se active a menudo | `description` = **cuándo** usarlo (no cómo funciona) |
| Que el agente recuerde entre hilos | `memory=["/memories/AGENTS.md"]` + `/memories/` → `StoreBackend` |
| Memoria por usuario | `StoreBackend(namespace=lambda rt: ("memory", ws, user))` + `context={…}` |
| Memoria compartida de equipo | namespace solo con el workspace |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| La sumarización no salta | Pasaste la cadena del modelo; edita y pasa el **objeto** |
| `ContextOverflowError` con 700 | (0.7.32) El prompt base + tools ya ocupan ~2 800 tokens: sube la ventana |
| «`state["messages"]` debería recortarse» | No se reescribe: solo cambia lo que se envía al modelo |
| El skill nunca se activa | `description` vaga o que explica el funcionamiento |
| Skill omitido sin error visible | Falta `name` o `description` (solo hay un aviso en el registro) |
| La memoria no se carga | Falta `memory=[…]` |
| La memoria actualizada no aparece | Se carga al iniciar el hilo: míralo en un hilo nuevo |
| Fuga de memoria privada | Namespace sin `user_id` |
| Se pierde la memoria al reiniciar | `InMemoryStore` es solo para desarrollo |

### ✅ Lista de comprobación

- [ ] Vídeos «Introduction» y «Overview» del Módulo 3 vistos
- [ ] Lección 1: laboratorio de sumarización (con la ventana ajustada a tu versión) + quiz + *homework* (≥ 2 sumarizaciones y recuerdo correcto)
- [ ] Lección 2: laboratorio Sales Assistant (*discovery* y *activation*) + quiz + *homework*
- [ ] Lección 3: laboratorio de memoria + quiz + *homework* (aislamiento entre usuarios comprobado)
- [ ] Ejemplo final ejecutado y modificado
- [ ] Encuesta de feedback del Módulo 3

---

## Ejemplo final integrador del Módulo 3

Un único programa, **Asistente de ventas con el contexto bajo control**, que reúne todo lo explicado en este documento. Está guardado también como archivo ejecutable: `03-Modulo-3-Ejemplo-Final.py` (misma carpeta).

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| `MODELO` + `crear_modelo()` | M1 · 3 | Modelo configurable en una línea; alternativa DeepSeek documentada |
| `VENTANA_DEMO` + `demo_sumarizacion()` | 1 | Ventana reducida sobre una **copia** del modelo; evento `_summarization_event` |
| `informe_ventas_largo` + `demo_offloading()` | 1 | Resultado enorme → `/large_tool_results/…` con vista previa |
| `SKILL_CALIFICAR`, `SKILL_PITCH`, `crear_skills()` + `demo_skills()` | 2 | Skills creados en un directorio temporal; qué `SKILL.md` se lee |
| `crear_agente_con_memoria()` + `demo_memoria()` | 3 | `memory=[…]`, `CompositeBackend`, `StoreBackend`, `edit_file` |
| `espacio_usuario()` + `demo_aislamiento()` | 3 | Namespace con `user_id`: sin fugas entre usuarios |
| `espacio_equipo()` + `demo_equipo()` | 3 | Namespace solo por workspace: memoria compartida |

### Código completo

```python
"""
EJEMPLO FINAL DEL MÓDULO 3 · Asistente de ventas con el contexto bajo control
===============================================================================

Un único programa que reúne TODO lo explicado en el Módulo 3 del curso
«Introduction to Deep Agents»:

    Lección 1 · Sumarización (SummarizationMiddleware) ..... ``demo_sumarizacion``
                Offloading de resultados grandes ............ ``demo_offloading``
    Lección 2 · Skills (SKILL.md, divulgación progresiva) ... ``demo_skills``
    Lección 3 · Memoria (memory=[...], StoreBackend) ........ ``demo_memoria``
                Aislamiento de memoria entre usuarios ....... ``demo_aislamiento``
                Memoria compartida de equipo ................ ``demo_equipo``

Requisitos
----------
* Clave del modelo en el ``.env`` de la raíz de LangChainAcademy
  (``ANTHROPIC_API_KEY`` por defecto; ver la constante ``MODELO``).
* Paquetes: deepagents, langchain, langchain-anthropic, langgraph, python-dotenv.
* No necesita ``Chinook.db`` ni servicios de pago: los skills y la memoria semilla
  se crean en un directorio temporal que se borra al terminar.

Otro proveedor (por ejemplo, tu configuración con DeepSeek)
-----------------------------------------------------------
Cambia ``MODELO`` por ``"deepseek:deepseek-chat"`` (requiere ``pip install
langchain-deepseek`` y ``DEEPSEEK_API_KEY``). La demo de sumarización edita la ventana
de contexto declarada del modelo (``profile``): con modelos de otros proveedores
comprueba que ``modelo.profile`` es un diccionario; si no lo es, el programa lo crea.

Uso (desde cualquier carpeta)
-----------------------------
    python 03-Modulo-3-Ejemplo-Final.py                    # todas las demos
    python 03-Modulo-3-Ejemplo-Final.py sumarizacion       # solo la sumarización
    python 03-Modulo-3-Ejemplo-Final.py skills memoria     # varias
    # demos: sumarizacion | offloading | skills | memoria | aislamiento | equipo
"""

import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional
from uuid import uuid4

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from langgraph.checkpoint.memory import MemorySaver
from langgraph.store.memory import InMemoryStore

from deepagents import create_deep_agent
from deepagents.backends import CompositeBackend, FilesystemBackend, StateBackend, StoreBackend
from deepagents.backends.utils import create_file_data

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

# Raíz del curso (este archivo vive en una subcarpeta). Aquí no se necesita ningún
# recurso externo, pero se deja la constante por coherencia con el resto de módulos.
RAIZ_CURSO = Path(__file__).resolve().parent.parent

# Ventana de contexto declarada para la demo de sumarización.
# El curso usa 700 (con deepagents 0.7.0). En deepagents 0.7.32 el prompt de sistema y
# las herramientas del agente ya ocupan unos 2 800 tokens (contador aproximado), así que
# con 700 se lanza ContextOverflowError. Con ~3 600 la sumarización salta en el turno 3.
# Si cambias de versión o de mensajes y no salta (o se desborda), ajusta este valor.
VENTANA_DEMO = 3600


def crear_modelo(nombre: str = MODELO) -> Any:
    """Crea el modelo de chat a partir de una cadena ``"proveedor:modelo"``.

    Args:
        nombre: Cadena ``"proveedor:modelo"`` (interfaz única de LangChain).

    Returns:
        Modelo listo para pasar a ``create_deep_agent(model=...)``.
    """
    return init_chat_model(nombre, timeout=60, max_retries=2)


def titulo(texto: str) -> None:
    """Imprime un título de sección legible."""
    print(f"\n===== {texto} =====")


def pregunta(texto: str) -> Dict[str, Any]:
    """Construye la entrada del agente con un mensaje de usuario."""
    return {"messages": [{"role": "user", "content": texto}]}


def hilo_nuevo(prefijo: str = "m3") -> Dict[str, Any]:
    """Configuración con un ``thread_id`` único."""
    return {"configurable": {"thread_id": f"{prefijo}-{uuid4().hex[:8]}"}}


def contenido_de(archivo: Dict[str, Any]) -> str:
    """Devuelve el texto de un archivo del backend (cadena o lista de líneas heredada)."""
    contenido = archivo.get("content", "")
    return "\n".join(contenido) if isinstance(contenido, list) else str(contenido)


def herramientas_leidas(resultado: Dict[str, Any], terminacion: str) -> List[str]:
    """Rutas pasadas a ``read_file`` que terminan en ``terminacion`` (p. ej. ``SKILL.md``).

    Args:
        resultado: Respuesta del agente.
        terminacion: Final de la ruta que se busca.

    Returns:
        Lista de rutas leídas, en orden y sin repetir.
    """
    rutas: List[str] = []
    for mensaje in resultado["messages"]:
        for llamada in getattr(mensaje, "tool_calls", []) or []:
            ruta = str(llamada["args"].get("file_path", ""))
            if llamada["name"] == "read_file" and ruta.endswith(terminacion) and ruta not in rutas:
                rutas.append(ruta)
    return rutas


# =============================================================================
# 1. LECCIÓN 1 · SUMARIZACIÓN Y OFFLOADING
# =============================================================================
FRASE_RELLENO = (
    "Estoy diseñando una caché distribuida para Acme Corp con un plazo de tres meses "
    "y necesito comparar particionado y replicación. "
)

TURNOS_SUMARIZACION = [
    "Me llamo Alex, trabajo en Acme Corp y necesito una caché distribuida en tres meses. " + FRASE_RELLENO * 4,
    "Dame más detalle sobre el particionado. " + FRASE_RELLENO * 4,
    "Ahora cuéntame algo sobre la replicación. " + FRASE_RELLENO * 4,
    "¿Y qué pasa con la consistencia entre réplicas? " + FRASE_RELLENO * 4,
    "Una última pregunta: ¿qué recuerdas de mí y de mi proyecto?",
]


def demo_sumarizacion(modelo: Any) -> None:
    """Sumarización en acción: ventana artificialmente pequeña y varios turnos.

    ``state["messages"]`` NO se recorta (crece siempre): lo que cambia es lo que se
    ENVÍA al modelo. El evento queda en la clave privada ``_summarization_event``.
    """
    titulo("Lección 1 · Sumarización (SummarizationMiddleware)")
    # Se pasa el OBJETO modelo (no una cadena) para que el agente use el perfil editado.
    # Trabajamos sobre una copia para no alterar la ventana del modelo de las demás demos.
    perfil = dict(getattr(modelo, "profile", None) or {})
    perfil["max_input_tokens"] = VENTANA_DEMO
    modelo_pequeno = modelo.model_copy(update={"profile": perfil})

    agente = create_deep_agent(
        model=modelo_pequeno,
        checkpointer=MemorySaver(),
        system_prompt="Eres un asistente útil. Responde cada vez con una sola frase, en español.",
    )
    config = hilo_nuevo("sumarizacion")  # el MISMO hilo en todos los turnos
    estado: Dict[str, Any] = {}
    try:
        for numero, turno in enumerate(TURNOS_SUMARIZACION, start=1):
            resultado = agente.invoke(pregunta(turno), config=config)
            estado = agente.get_state(config).values
            evento = estado.get("_summarization_event")
            marca = f"  [SUMARIZADO: corte en el mensaje {evento['cutoff_index']}]" if evento else ""
            print(f"Turno {numero}: guardados={len(estado['messages'])} mensajes{marca}")
        print("🤖", resultado["messages"][-1].text)
    except Exception as error:  # ContextOverflowError si VENTANA_DEMO es demasiado baja
        print(f"⚠️ La demo falló ({type(error).__name__}). Sube VENTANA_DEMO (ahora {VENTANA_DEMO}).")
        return

    evento = estado.get("_summarization_event")
    if evento:
        print(f"📄 Historial completo guardado en: {evento['file_path']}")
        print("📝 Resumen que ve el modelo (inicio):", str(evento["summary_message"].content)[:160].replace("\n", " "), "…")
    else:
        print("ℹ️ No saltó la sumarización: baja VENTANA_DEMO o alarga los mensajes.")


@tool
def informe_ventas_largo() -> str:
    """Devuelve un informe de ventas larguísimo (una línea por cada operación del año)."""
    filas = [f"Operación {i:05d}; cliente C-{i % 97:03d}; importe {(i * 37) % 500 + 9}.99 EUR; estado cerrada" for i in range(1500)]
    return "\n".join(filas)


def demo_offloading(modelo: Any) -> None:
    """Offloading: un resultado de tool enorme se guarda en un archivo y el contexto recibe una vista previa."""
    titulo("Lección 1 · Offloading de resultados grandes")
    agente = create_deep_agent(
        model=modelo,
        tools=[informe_ventas_largo],
        system_prompt="Eres un analista de ventas. Responde en español y, si un resultado es largo, léelo por partes.",
    )
    resultado = agente.invoke(
        pregunta("Llama a informe_ventas_largo y dime cuántas operaciones tiene y cuál es el importe de la primera."),
        config=hilo_nuevo("offloading"),
    )
    mensaje_tool = next((m for m in resultado["messages"] if m.type == "tool" and m.name == "informe_ventas_largo"), None)
    archivos = {ruta: archivo for ruta, archivo in resultado.get("files", {}).items() if ruta.startswith("/large_tool_results/")}
    if mensaje_tool is None:
        print("ℹ️ El modelo no llamó a la tool: repite la ejecución.")
        return
    print(f"📏 Lo que recibió el modelo: {len(str(mensaje_tool.content))} caracteres (vista previa + referencia)")
    for ruta, archivo in archivos.items():
        print(f"💾 Contenido completo guardado en {ruta}: {len(contenido_de(archivo))} caracteres")
    print("🤖", resultado["messages"][-1].text)


# =============================================================================
# 2. LECCIÓN 2 · SKILLS
# =============================================================================
SKILL_CALIFICAR = """\
---
name: qualify-lead
description: Úsalo cuando el usuario quiera calificar un lead o prospecto de ventas.
---

# Calificar un lead (método BANT)

1. Pregunta o extrae del mensaje: **B**udget (presupuesto), **A**uthority (quién decide),
   **N**eed (necesidad real) y **T**imeline (plazo de decisión).
2. Clasifica el lead:
   - **Qualified**: presupuesto claro, decisor confirmado, necesidad definida y decisión en 90 días.
   - **Nurture**: falta algún dato o el plazo es mayor; programa un seguimiento en 30 días.
   - **Disqualify**: sin presupuesto, sin decisor accesible o sin necesidad.
3. Responde con un resumen en tres partes: datos BANT, clasificación y siguiente paso.
"""

SKILL_PITCH = """\
---
name: draft-pitch
description: Úsalo cuando el usuario quiera redactar un mensaje de prospección o un pitch de ventas.
---

# Redactar un pitch

1. Investiga qué hace la empresa y cuál puede ser su dolor.
2. Abre con un gancho específico (nunca un saludo genérico).
3. Propuesta de valor en una frase.
4. Prueba social breve (un cliente o un dato).
5. Cierra con una llamada a la acción de bajo esfuerzo.

Máximo **150 palabras**.
"""

PETICION_CALIFICAR = (
    "Califica este lead: una empresa de logística de 200 personas; la VP de Ventas es quien decide; "
    "tienen 45 000 € de presupuesto para un CRM; su problema es la visibilidad del pipeline; "
    "quieren implantarlo en el tercer trimestre."
)
PETICION_PITCH = "Escribe un mensaje de prospección en frío para una empresa de logística mediana."


def crear_skills(raiz: Path) -> None:
    """Crea en ``raiz/skills/`` los dos skills de la demo (un directorio por skill).

    Args:
        raiz: Directorio que hará de raíz del ``FilesystemBackend``.
    """
    for nombre, contenido in (("qualify-lead", SKILL_CALIFICAR), ("draft-pitch", SKILL_PITCH)):
        carpeta = raiz / "skills" / nombre  # el nombre del directorio debe coincidir con `name`
        carpeta.mkdir(parents=True)
        (carpeta / "SKILL.md").write_text(contenido, encoding="utf-8")


def demo_skills(modelo: Any) -> None:
    """Skills: el agente ve nombre+descripción y lee el ``SKILL.md`` solo cuando la tarea encaja."""
    titulo("Lección 2 · Skills (divulgación progresiva)")
    raiz = Path(tempfile.mkdtemp(prefix="m3_skills_"))
    try:
        crear_skills(raiz)
        agente = create_deep_agent(
            model=modelo,
            name="Sales_Assistant",
            backend=FilesystemBackend(root_dir=str(raiz), virtual_mode=True),
            skills=["/skills"],  # ruta DENTRO del backend
            system_prompt="Eres un asistente de ventas. Responde en español.",
        )
        for peticion in (PETICION_CALIFICAR, PETICION_PITCH):
            resultado = agente.invoke(pregunta(peticion), config=hilo_nuevo("skills"))
            activados = herramientas_leidas(resultado, "SKILL.md")
            print(f"\n👤 {peticion[:70]}…")
            print(f"📚 Skills activados (read_file de SKILL.md): {activados or 'ninguno'}")
            print("🤖", resultado["messages"][-1].text[:400])
    finally:
        shutil.rmtree(raiz, ignore_errors=True)


# =============================================================================
# 3. LECCIÓN 3 · MEMORIA
# =============================================================================
RUTA_MEMORIA = "/memories/AGENTS.md"

MEMORIA_SEMILLA = """\
# Guías del proyecto

## Estilo de código
- Usa anotaciones de tipo
- Prefiere pathlib.Path para operar con archivos

## Flujo de trabajo
- Ejecuta los tests con: pytest
- Linting: flake8
"""


def sembrar_memoria(store: InMemoryStore, namespace: tuple, texto: str) -> None:
    """Escribe ``/AGENTS.md`` en el almacén, bajo un namespace, como lo haría ``StoreBackend``.

    Args:
        store: Almacén en memoria (SOLO desarrollo; en producción, uno persistente).
        namespace: Tupla que identifica a quién pertenece la memoria.
        texto: Contenido del archivo de memoria.
    """
    store.put(namespace, "/AGENTS.md", create_file_data(texto))


def leer_memoria(store: InMemoryStore, namespace: tuple) -> str:
    """Devuelve el contenido guardado de ``/AGENTS.md`` bajo un namespace (o cadena vacía)."""
    elemento = store.get(namespace, "/AGENTS.md")
    return contenido_de(elemento.value) if elemento else ""


def espacio_usuario(runtime: Any) -> tuple:
    """Namespace por usuario dentro de un workspace: ``("memory", workspace_id, user_id)``."""
    return ("memory", runtime.context["workspace_id"], runtime.context["user_id"])


def espacio_equipo(runtime: Any) -> tuple:
    """Namespace solo por workspace (memoria compartida): ``("memory", workspace_id)``."""
    return ("memory", runtime.context["workspace_id"])


def crear_agente_con_memoria(modelo: Any, store: InMemoryStore, namespace: Callable[[Any], tuple]) -> Any:
    """Agente con memoria a largo plazo en ``/memories/`` (respaldada por un ``StoreBackend``).

    Args:
        modelo: Modelo de chat.
        store: Almacén donde viven los archivos de memoria.
        namespace: Función que decide el alcance (usuario, workspace…).

    Returns:
        Agente que carga ``/memories/AGENTS.md`` en su prompt (bloque ``<agent_memory>``).
    """
    return create_deep_agent(
        model=modelo,
        backend=CompositeBackend(
            default=StateBackend(),  # lo demás: archivos de trabajo del hilo
            routes={"/memories/": StoreBackend(namespace=namespace)},  # /memories/ → almacén persistente
        ),
        store=store,
        memory=[RUTA_MEMORIA],  # sin esto el archivo existe pero NO se carga como memoria
        system_prompt="Eres un asistente de programación. Responde en español y de forma breve.",
    )


def demo_memoria(modelo: Any) -> None:
    """Memoria a largo plazo: se usa en un hilo y se actualiza en otro con ``edit_file``."""
    titulo("Lección 3 · Memoria (memory=[...] + StoreBackend)")
    store = InMemoryStore()
    contexto = {"user_id": "u_alex", "workspace_id": "acme"}
    namespace = ("memory", contexto["workspace_id"], contexto["user_id"])
    sembrar_memoria(store, namespace, MEMORIA_SEMILLA)
    agente = crear_agente_con_memoria(modelo, store, espacio_usuario)

    # Invocación 1 (hilo A): la respuesta sale de <agent_memory>, sin llamar a ninguna tool.
    r1 = agente.invoke(pregunta("¿Qué herramienta de linting usamos en este proyecto?"), config=hilo_nuevo("mem-a"), context=contexto)
    print("🤖 (hilo A)", r1["messages"][-1].text)

    # Invocación 2 (hilo B, nuevo): el agente debe EDITAR el archivo de memoria.
    r2 = agente.invoke(
        pregunta("Recuerda que hemos cambiado de flake8 a ruff para el linting. Guárdalo en tu memoria."),
        config=hilo_nuevo("mem-b"),
        context=contexto,
    )
    print("🤖 (hilo B)", r2["messages"][-1].text)
    guardado = leer_memoria(store, namespace)
    print("\n📄 Contenido guardado en", RUTA_MEMORIA, "→")
    print(guardado)
    print("✅ La memoria menciona ruff:", "ruff" in guardado.lower())

    # Invocación 3 (hilo C, nuevo): la actualización ya aparece en <agent_memory>.
    r3 = agente.invoke(pregunta("¿Qué herramienta de linting usamos?"), config=hilo_nuevo("mem-c"), context=contexto)
    print("🤖 (hilo C)", r3["messages"][-1].text)


def demo_aislamiento(modelo: Any) -> None:
    """Dos usuarios del mismo workspace: cada uno con SU memoria (namespace con ``user_id``)."""
    titulo("Lección 3 · Aislamiento de memoria entre usuarios")
    store = InMemoryStore()
    ctx_a = {"user_id": "ana", "workspace_id": "huerto"}
    ctx_b = {"user_id": "bruno", "workspace_id": "huerto"}
    sembrar_memoria(store, ("memory", "huerto", "ana"), "# Riego\n- Los tomates de Ana se riegan cada 2 días\n")
    sembrar_memoria(store, ("memory", "huerto", "bruno"), "# Riego\n- Las lechugas de Bruno se riegan a diario\n")
    agente = crear_agente_con_memoria(modelo, store, espacio_usuario)

    for etiqueta, contexto in (("Ana", ctx_a), ("Bruno", ctx_b)):
        resultado = agente.invoke(pregunta("¿Cada cuánto riego mis plantas? Contesta solo con lo que sepas de mí."), config=hilo_nuevo("aisl"), context=contexto)
        print(f"🤖 ({etiqueta})", resultado["messages"][-1].text)

    agente.invoke(
        pregunta("Recuerda que mi albahaca necesita sol directo por la mañana."),
        config=hilo_nuevo("aisl"),
        context=ctx_a,
    )
    memoria_a = leer_memoria(store, ("memory", "huerto", "ana"))
    memoria_b = leer_memoria(store, ("memory", "huerto", "bruno"))
    print("\n🔒 ¿La nota nueva está en la memoria de Ana?   ", "albahaca" in memoria_a.lower())
    print("🔒 ¿La nota nueva se ha filtrado a la de Bruno?", "albahaca" in memoria_b.lower(), "(debe ser False)")


def demo_equipo(modelo: Any) -> None:
    """Memoria compartida de equipo: el namespace solo lleva el ``workspace_id``."""
    titulo("Lección 3 · Memoria compartida de equipo")
    store = InMemoryStore()
    sembrar_memoria(store, ("memory", "acme"), "# Convenciones del equipo\n- Los commits se escriben en español\n")
    agente = crear_agente_con_memoria(modelo, store, espacio_equipo)

    alice = {"user_id": "alice", "workspace_id": "acme"}
    bob = {"user_id": "bob", "workspace_id": "acme"}
    agente.invoke(pregunta("Recuerda que las ramas se nombran feature/<ticket>."), config=hilo_nuevo("equipo"), context=alice)
    print("📄 Memoria del equipo tras la petición de Alice:\n" + leer_memoria(store, ("memory", "acme")))

    respuesta = agente.invoke(pregunta("¿Cómo se nombran las ramas en este equipo?"), config=hilo_nuevo("equipo"), context=bob)
    print("🤖 (Bob)", respuesta["messages"][-1].text)
    print("ℹ️ Esperado: Bob no necesita llamar a ninguna tool (la memoria ya está en su prompt, <agent_memory>); comprueba el texto de su respuesta.")


# =============================================================================
# 4. PUNTO DE ENTRADA
# =============================================================================
DEMOS: Dict[str, Callable[[Any], None]] = {
    "sumarizacion": demo_sumarizacion,
    "offloading": demo_offloading,
    "skills": demo_skills,
    "memoria": demo_memoria,
    "aislamiento": demo_aislamiento,
    "equipo": demo_equipo,
}


def main(argumentos: Optional[List[str]] = None) -> None:
    """Ejecuta las demos pedidas por línea de comandos (sin argumentos: todas)."""
    argumentos = list(sys.argv[1:] if argumentos is None else argumentos)
    nombres = [a for a in argumentos if not a.startswith("--")]
    if not nombres or "todo" in nombres:
        nombres = list(DEMOS)
    desconocidas = [n for n in nombres if n not in DEMOS]
    if desconocidas:
        print(f"Demos desconocidas: {desconocidas}. Disponibles: {', '.join(DEMOS)}")
        sys.exit(2)

    modelo = crear_modelo()
    for nombre in nombres:
        DEMOS[nombre](modelo)


if __name__ == "__main__":
    main()
```

### Cómo ejecutarlo

```bash
# desde la carpeta de este módulo (o desde cualquier otra: las rutas se calculan solas)
python 03-Modulo-3-Ejemplo-Final.py                   # todas las demos
python 03-Modulo-3-Ejemplo-Final.py sumarizacion      # solo la sumarización
python 03-Modulo-3-Ejemplo-Final.py skills memoria    # varias a la vez
```

| Demo | Coste / tiempo | Requisitos |
|---|---|---|
| `sumarizacion` | Medio (5 turnos + resúmenes) | Clave del modelo |
| `offloading` | Medio (el modelo pagina un informe largo) | Clave del modelo |
| `skills` | Bajo | Clave del modelo |
| `memoria`, `aislamiento`, `equipo` | Bajo | Clave del modelo; no necesitan servicios extra |

🔍 **Qué verás:** `sumarizacion` imprime los mensajes guardados por turno (2, 4, 6, 8, 10), marca desde qué turno se sumariza y dónde queda el historial; `offloading` muestra cuántos caracteres recibió el modelo frente a los guardados en el archivo; `skills` lista qué `SKILL.md` leyó el agente para cada petición; `memoria` muestra el archivo de memoria antes y después de pedir «recuerda que usamos ruff»; `aislamiento` termina con «¿La nota nueva se ha filtrado a la de Bruno? False»; `equipo` muestra que Bob conoce lo que dijo Alice.

⚠️ La respuesta del modelo **varía** entre ejecuciones: si no sigue la secuencia (por ejemplo, no edita la memoria), afina el mensaje. Con otros proveedores (DeepSeek, Ollama) cambia `MODELO`; los modelos pequeños fallan más con las tools. Si la sumarización no salta (o se desborda), ajusta `VENTANA_DEMO`. El ejemplo final **no necesita** `models.py` (tiene su propia constante `MODELO`).

---

## Fuentes

**Del curso**
- Lecciones de texto y vídeo de la plataforma de LangChain Academy («Introduction to Deep Agents», Módulo 3) y repositorio `langchain-ai/lca-deepagents` (`python/m3/`), recogidos en `_archivo/transcripciones-originales/03-Modulo-3-Gestion-de-Contexto.md`.
- Documentación enlazada por el curso: [Context engineering](https://docs.langchain.com/oss/python/deepagents/context-engineering) · [Skills](https://docs.langchain.com/oss/python/deepagents/skills) · [Especificación Agent Skills](https://agentskills.io/specification) · [Memory](https://docs.langchain.com/oss/python/deepagents/memory) · [Backends](https://docs.langchain.com/oss/python/deepagents/backends) · [AGENTS.md](https://agents.md/) · Casos: [Harmonic reconstruyó Scout con Deep Agents](https://www.langchain.com/blog/how-harmonic-rebuilt-scout-on-deep-agents-and-4xd-retention-with-langsmith) · [Cómo Stripe construyó su plataforma de conocimiento](https://www.langchain.com/blog/how-stripe-built-their-knowledge-ai-platform-on-deep-agents)

**Verificación de los apartados 📘**
- Comportamiento comprobado ejecutando los paquetes instalados (`deepagents 0.7.32`: `SummarizationMiddleware`, `FilesystemMiddleware`, `SkillsMiddleware`, `MemoryMiddleware`, `StoreBackend`, `CompositeBackend`) con un modelo simulado. No se han contrastado en esta pasada con una página web de la documentación; los valores y los textos internos pueden cambiar en otras versiones.

**Tu material:** [`../mis-ejemplos/07-Ejemplos-propios-en-espanol-con-DeepSeek.md`](../mis-ejemplos/07-Ejemplos-propios-en-espanol-con-DeepSeek.md) · [`../models.py`](../models.py)

**Anterior:** [Módulo 2 · Entorno de ejecución](../02-Modulo-2-Entorno-de-Ejecucion/02-Modulo-2-Entorno-de-Ejecucion-ESTUDIO.md) · **Siguiente:** Módulo 4 · Subagentes (`../04-Modulo-4-Subagentes/04-Modulo-4-Subagentes-ESTUDIO.md`, próximamente en esta reestructuración).

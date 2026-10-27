# Módulo 3 · Gestión de contexto (Resumen/Offload, Skills y Memoria)

> Curso: **Introduction to Deep Agents** (LangChain Academy)
> Requisitos: Módulos 1 y 2 completados. Comandos desde `lca-deepagents/python` con `uv run`.

## Índice y ruta de estudio

| # | Lección en la plataforma | Tipo | Laboratorios / entregables |
|---|---|---|---|
| 0 | Module 3: Introduction | Vídeo (<1 min) | — (solo vídeo) |
| 0b | Module 3: Overview | Vídeo (2 min) | — (solo vídeo) |
| 1 | Lesson 1: Summarization and Offload | Texto + vídeo | Lab de sumarización, quiz, homework |
| 2 | Lesson 2: Skills | Texto + vídeo | Lab Sales Assistant, quiz, homework |
| 3 | Lesson 3: Memory | Texto + vídeo | Lab Coding Assistant, quiz, homework |
| 4 | Module 3 Feedback Survey | Encuesta (2 preguntas) | — |

**Idea del módulo:** a medida que un agente trabaja, el contexto se llena. Este módulo enseña tres herramientas para gestionarlo: **comprimir** (resumen y offloading), **cargar bajo demanda** (skills) y **recordar entre conversaciones** (memoria).

---

## Lección 1 · Sumarización y *context offloading*

### Objetivos
- Entender cómo se llena la ventana de contexto y cuándo se dispara la sumarización.
- Saber qué contiene un resumen y cómo se inyecta en los mensajes que ve el modelo.
- Usar el *offloading* para guardar resultados de tools y mensajes humanos grandes en el sistema de archivos.
- Reproducir la sumarización con un umbral artificialmente bajo.

### Sumarización (`SummarizationMiddleware`)
- Se activa cuando el total de tokens supera el **85 %** de `max_input_tokens` (por defecto; configurable con `trigger`).
- Los mensajes antiguos se parten en un **keep cutoff** y se sustituyen por un resumen.
- El resumen lo genera **otra llamada LLM** (mismo modelo del agente) con un prompt estructurado:
  - **Session intent** (qué quiere lograr el usuario) · **Key facts & decisions** · **Artifacts** (archivos creados/modificados) · **Next steps**.
- Se inyecta como **un único `HumanMessage`** al principio de los mensajes recientes conservados, con un enlace a las secciones antiguas guardadas (recuperables con `read_file`).
- Actúa en `wrap_model_call`, **antes** de que el modelo vea los mensajes.
- ⚠️ **`state["messages"]` no se reescribe**: lo que cambia es lo que se *envía* al modelo. El evento queda en la clave privada `_summarization_event`.

### Offloading (`FilesystemMiddleware`)
Gestiona **entradas individuales grandes** (no mensajes acumulados): escribe el contenido completo en disco y deja en contexto una vista previa + una ruta.

| Tipo de dato | Umbral aprox. | Ruta | Vista que ve el modelo |
|---|---|---|---|
| Resultado de tool (`ToolMessage`) | ~20 000 tokens | `/large_tool_results/<tool_call_id>` | Primeras y últimas 5 líneas + referencia |
| Mensaje humano | ~50 000 tokens | `/conversation_history/` | Vista previa + referencia |

- Tools **excluidas** del offloading: `ls`, `glob`, `grep`, `read_file`, `edit_file`, `write_file`.
- El agente pagina el contenido con `read_file` (`offset`, `limit`).
- Escribe con el `backend=` del agente: por defecto `StateBackend` (alcance de hilo). Para compartir entre hilos, `CompositeBackend` con `default=` apuntando a disco/almacén real.
- En **deepagents 0.7.0** (versión fijada en los labs) el archivo se llama `/conversation_history/{thread_id}.md`; versiones nuevas lo nombran por ID de sesión.

### Diferencia clave
| | Sumarización | Offloading |
|---|---|---|
| Qué trata | Mensajes que **ya se acumularon** | **Una sola entrada grande** antes de que llegue al contexto |

### Laboratorio – Sumarización en acción
**Archivo:** `python/m3/m3.1_summarization.py`

```python
# python/m3/m3.1_summarization.py  (fragmento de la lección)
from deepagents import create_deep_agent             # imports inferidos: comprueba la ruta en el repo
from langgraph.checkpoint.memory import MemorySaver
from models import model

# Baja la ventana de contexto declarada para que la sumarización salte a ~595 tokens
# (85 % de 700) en lugar del umbral real. Hay que pasar el OBJETO model, no un string.
model.profile = {**model.profile, "max_input_tokens": 700}

agent = create_deep_agent(
    model=model,
    checkpointer=MemorySaver(),
    system_prompt="You are a helpful assistant. Keep every response to one sentence.",
)
```
Puntos clave:
- Se pasa el **objeto** `model`, no la cadena `"anthropic:claude-haiku-4-5"`: con la cadena se reinicializa el modelo y se ignora el override de `profile`.
- La demo hace varias `ainvoke()` separadas: funciona por el patrón del Módulo 1 (**checkpointer + mismo `thread_id`**).
- Cambiar el umbral (deepagents 0.7): `trigger=("fraction", 0.5)` para el 50 %.

```bash
cd python
uv run python m3/m3.1_summarization.py
```
**Salida esperada (resumida):** `stored` crece siempre (historial bruto sin recortar: 2, 4, 6, 8, 10 mensajes) y a partir del turno 3 aparece `model saw : summary + messages[4:]  [SUMMARIZED]`. En el turno 5, «¿qué recuerdas de mí?» → nombre (Alex), empresa (Acme Corp) y la caché distribuida de tres meses.

### Quiz (respuestas)
1. `max_input_tokens = 200 000` por defecto → **D**: ~170 000 (85 %).
2. ¿Cómo se genera el resumen? → **C**: llamada LLM separada con el mismo modelo.
3. ¿Dónde aparece el resumen? → **D**: como `HumanMessage` delante de los mensajes recientes.
4. Tras dos sumarizaciones, ¿qué hay en `state["messages"]`? → **B**: todos los mensajes originales.
5. `model.profile[...] = 700` + `create_deep_agent(model="anthropic:...")` y no se dispara → **C**: la cadena crea una instancia nueva y tu objeto editado no se usa.
6. El resumen omitió un detalle exacto → **C**: `read_file` sobre el archivo de historial que cita el resumen.

### Homework – Sumarización encadenada
**Archivo:** `python/m3/m3.1_homework.py` (solución: `m3.1_homework_filled.py`, planificar un huerto).
- **TODO 1:** lista de **≥ 8 turnos** de usuario sobre un tema libre: un detalle concreto en el turno 1 o 2, varios turnos más y un último turno que pida recordar ese detalle.
- **TODO 2:** elige `model.profile["max_input_tokens"]` para que la sumarización salte **al menos dos veces** antes del último turno. Valor en **miles bajos** (la referencia usa **3000** con diez turnos). Mucho menor → resume casi cada turno y el recuerdo final falla.
- Objetivo: comprobar que el modelo recuerda el detalle inicial y que el archivo de historial acumula varias secciones «Summarized at …».
```bash
cd python
uv run ./m3/m3.1_homework.py
```
Nota: si el agente hace `read_file` de su propio historial, puede aparecer una sección «Summarized at …» en blanco o duplicada: es comportamiento esperado.

### Problemas frecuentes
| Problema | Causa | Solución |
|---|---|---|
| Nunca se dispara | Pasaste la cadena del modelo | Pasa el objeto `model` editado |
| El historial no se acumula | Falta checkpointer o cambia el `thread_id` | `MemorySaver` + mismo `thread_id` |
| Esperabas que `state["messages"]` se recortara | Malentendido | Solo cambia lo que se envía al modelo |
| El recuerdo falla | Umbral demasiado bajo | Sube `max_input_tokens` (≈3000) |

**Docs:** [Context engineering](https://docs.langchain.com/oss/python/deepagents/context-engineering) · Caso: [Harmonic reconstruyó Scout con Deep Agents](https://www.langchain.com/blog/how-harmonic-rebuilt-scout-on-deep-agents-and-4xd-retention-with-langsmith) (offloading en disco; retención ×4 y sesiones ×10 más largas).

---

## Lección 2 · Skills

### Concepto
Un **skill** es un directorio con un archivo **`SKILL.md`**, siguiendo el estándar abierto *Agent Skills* (compartible entre agentes y equipos).

| Aspecto | Tool | Skill |
|---|---|---|
| Qué es | Función que el modelo invoca | Instrucciones en markdown (+ scripts opcionales) |
| Qué hace | Ejecuta una acción y devuelve un resultado | No actúa solo: el agente lo lee con `read_file` |
| Uso | El modelo la llama | Se activa cuando la tarea encaja con su `description` |

Un skill dice al agente **qué herramientas existentes usar y cómo**.

### Anatomía de `SKILL.md`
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

### Divulgación progresiva (3 etapas)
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

### Cómo usar skills (3 pasos)
**1. Crear el directorio**
```text
skills/
  qualify-lead/
    SKILL.md
  draft-pitch/
    SKILL.md
```
**2. Escribir metadatos e instrucciones** (ejemplo adaptado):
```markdown
---
name: qualify-lead
description: Use when the user wants to qualify a sales lead or prospect.
---

# Qualify a Lead

Pasos a seguir...
```
**3. Registrar en el backend** (adaptado de la lección):
```python
from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend

backend = FilesystemBackend(root_dir="/ruta/a/agent-files", virtual_mode=True)

agent = create_deep_agent(
    model=model,
    backend=backend,
    skills=["/skills"],   # ruta dentro del backend
)
```
**Caso de estudio:** el agente interno de Stripe (Kai) gestiona **>1 000 skills**; por encima de unos cientos, elegir solo por descripción pierde precisión, y añade un segundo filtro con la lista `allowedTools` de cada skill.

### Laboratorio – Sales Assistant con skills
**Archivos en `python/m3/`:**
- `skills/qualify-lead/SKILL.md` — `description`: calificar un lead; procedimiento **BANT** (Budget, Authority, Need, Timeline); clasificación final *Qualified* (presupuesto claro, decisor confirmado, necesidad definida, decisión en 90 días), *Nurture* (seguimiento en 30 días) o *Disqualify*.
- `skills/draft-pitch/SKILL.md` — `description`: redactar un pitch/mensaje de prospección; 5 pasos (investigar, gancho, propuesta de valor, prueba social, CTA de bajo esfuerzo); < 150 palabras.
- `m3.2_scratch_agent_skills.py` (equivalente adaptado):
```python
from pathlib import Path

from deepagents import create_deep_agent
from deepagents.backends.filesystem import FilesystemBackend

from models import model

m3_dir = Path(__file__).parent
backend = FilesystemBackend(root_dir=str(m3_dir), virtual_mode=True)

agent = create_deep_agent(
    model=model,
    name="Sales_Assistant",
    backend=backend,
    skills=["/skills"],
    system_prompt="You are a sales assistant.",
)

result = agent.invoke({"messages": [{"role": "user", "content": "TU_PETICION"}]})
print(result["messages"][-1].text)
```
Peticiones de prueba: (1) calificar un lead de una empresa de logística de 200 personas, VP de Ventas decisora, 45 000 $ de presupuesto para CRM, problema de visibilidad del pipeline, implantación en el 3.er trimestre; (2) escribir un mensaje de prospección en frío para una logística mediana.
```bash
cd python
uv run ./m3/m3.2_scratch_agent_skills.py
```
**Esperado:** para la primera petición, probablemente *Qualified* (la salida varía).

**Qué revisar en LangSmith:**
1. 1.ª llamada al LLM: el system prompt muestra la sección *Skills System* con ambos nombres y descripciones, **sin** el cuerpo → **discovery**.
2. Activa **«Hidden runs»** para ver el árbol completo, incluidos los middlewares.
3. Busca `read_file` dentro de `FilesystemMiddleware` → pestaña **Output**: debe aparecer el cuerpo del skill elegido → **activation**.
4. Repite con ambas peticiones y compara qué skill se carga.

### Quiz (respuestas)
1. ¿Cómo se lee el frontmatter y cuándo hace `read_file` el modelo? → **B**: el middleware lo lee en código; el modelo llama a `read_file` cuando una tarea encaja.
2. Descripción «Scores leads using BANT, writes a three-part summary…» que casi nunca se activa → **C**: reescribirla para indicar **cuándo** usarlo.
3. ¿Por qué solo nombre y descripción en el system prompt? → **A**: contexto pequeño; el cuerpo se carga al activarse.
4. `SKILL.md` con `description` pero sin `name` → **C**: se omite y se registra un aviso.

### Homework – Skill con archivo de referencia
**Archivo:** `python/m3/m3.2_homework.py` (solución: `m3.2_homework_filled.py`, planificación de entrenamientos con un entrenador personal intenso).
- **TODO 1:** `SKILL.md` (con frontmatter) para un flujo propio no relacionado con ventas (entrenamientos, revisar CV, clasificar un bug…). Debe decir al agente que lea `reference.md` para los detalles, sin repetirlos. `name` = `SKILL_NAME` exactamente.
- **TODO 2:** `reference.md` con los datos concretos (cifras, plantillas, hechos).
- **TODO 3:** system prompt y pregunta del usuario que active el skill por su descripción.
- El script comprueba si hubo `read_file` sobre `reference.md` e informa.
```bash
cd python
uv run ./m3/m3.2_homework.py
```
**Extensión opcional:** `FilesystemBackend` a un directorio real; registra con `skills=[...]` o `SkillsMiddleware(backend=..., sources=[...])` en `middleware=[...]`; añade `scripts/`, referencias y configuración, referenciándolos con rutas absolutas; si hay scripts, da al agente shell/sandbox (si no, indica en el `SKILL.md` que solo se lean).
```text
skills/
  your-skill/
    SKILL.md
    reference.md
    scripts/
      helper.py
```

### Problemas frecuentes
| Problema | Causa | Solución |
|---|---|---|
| El skill no se activa | `description` vaga o que explica el funcionamiento | Reescríbela: cuándo usarlo, breve y específica |
| No aparece | Falta `name` o `description` | Añade ambos |
| Aviso de nombre | `name` ≠ directorio | Igualarlos |
| No encuentra `SKILL.md` | Ruta mala en `skills=[...]` o backend | Comprueba `/skills/<nombre>/SKILL.md` |
| Script que no corre | Sin tool de ejecución | Shell/sandbox, o que solo lo lea |

**Docs:** [Skills](https://docs.langchain.com/oss/python/deepagents/skills) · [Especificación Agent Skills](https://agentskills.io/specification) · [Caso Stripe](https://www.langchain.com/blog/how-stripe-built-their-knowledge-ai-platform-on-deep-agents)

---

## Lección 3 · Memoria

### Objetivos
- Distinguir memoria **a corto plazo** (historial de un hilo) de **a largo plazo** (persiste entre hilos).
- Entender que en Deep Agents **la memoria son archivos**.
- Activar memoria con `memory=[...]` y saber cómo se inyecta en el prompt.
- Configurar `CompositeBackend` con `/memories/` respaldada por `StoreBackend`.
- Elegir un **alcance (scope)** con el namespace y verificar el aislamiento entre usuarios.

### Corto vs largo plazo
| Ámbito | Descripción |
|---|---|
| **Corto plazo** | Historial de un hilo; lo gestiona el *checkpointer*; no persiste más allá del hilo |
| **Largo plazo** | Lo aprendido que debe mantenerse entre hilos (preferencias, convenciones, hechos recurrentes); en un almacén/sistema de archivos persistente |

La distinción es de **ámbito, no de duración**: un checkpointer respaldado por BD sigue siendo corto plazo porque su historial solo existe en el hilo que lo creó. El checkpointer **carga** el historial al iniciar y lo **guarda** tras cada paso; el LLM nunca habla con él.

### Memoria = archivos
- Convención: un markdown como `/memories/AGENTS.md`, que el agente actualiza con `edit_file`. No hay una API de BD de memoria aparte.
- Si **no** pasas `memory=[...]`, el archivo puede existir pero **no se carga** como memoria.

| | Memoria | Skills |
|---|---|---|
| Siempre visible | Contenido cargado | Nombres y descripciones |
| Cuándo se carga el contenido | Proactivamente, todo el run | Bajo demanda, al activarse |
| Uso típico | Hechos e instrucciones persistentes | Flujos y procedimientos reutilizables |

### Inyección y actualización
`memory=[...]` crea `MemoryMiddleware`. En cada run: (1) carga los archivos del backend, (2) guarda el contenido en el estado, (3) añade la memoria al system prompt dentro de un bloque **`<agent_memory>`**.
- El middleware instruye al agente sobre cuándo persistir información («recuerda esto»).
- La ruta es **fija** (la define `memory=[...]`); lo que varía es dónde se almacena su contenido.
- La memoria se carga al **iniciar** el hilo: una actualización aparece en `<agent_memory>` en un **hilo nuevo**, no en turnos posteriores del mismo.
- ⚠️ **No guardes secretos** (API keys, credenciales, tokens, contraseñas).

### Dónde vive la memoria
- **`CompositeBackend`:** el *router* (envía `/memories/` a un `StoreBackend`, el resto a otro).
- **`StoreBackend`:** el *adaptador* (envuelve un `store` + namespace y lo expone como ruta de archivo virtual).
- **`store`:** la *base de datos* (`BaseStore`, p. ej. `InMemoryStore()`; **solo desarrollo**, en producción un store y checkpointer persistentes).

| Componente | Ámbito | ¿Persiste tras el hilo? | Uso |
|---|---|---|---|
| `StateBackend` | Un hilo | No | Archivos de trabajo temporales |
| `StoreBackend` | Namespace que defines | Sí | Memoria a largo plazo |
| `CompositeBackend` | N/A (enruta) | Según la ruta | Separar trabajo de memoria |

### Alcance (namespace)
| Alcance | Namespace | Úsalo cuando… |
|---|---|---|
| Asistente compartido | `("memory", assistant_id)` | Todos comparten las mismas instrucciones |
| Usuario | `("memory", user_id)` | Las preferencias siguen al usuario entre hilos |
| Workspace | `("memory", workspace_id)` | Un equipo/proyecto comparte convenciones |
| Usuario dentro de workspace | `("memory", workspace_id, user_id)` | Preferencias privadas dentro de un workspace |
| Asistente + usuario | `("memory", assistant_id, user_id)` | Memorias distintas por asistente |

- Cada combinación es una **clave exacta distinta** (`(m, a)` y `(m, a, u)` no se solapan).
- La forma de la tupla se fija **una vez** en la función de namespace.
- Memorias privadas con el mismo namespace → fuga entre usuarios. Memoria de equipo demasiado acotada → no se reutilizan convenciones compartidas.

### Código de la lección
**`/memories/AGENTS.md` de ejemplo**
```markdown
# Project Guidelines

## Code Style
- Use type annotations
- Prefer pathlib.Path for file operations

## Workflow
- Run tests with: uv run pytest
```
**Activar memoria**
```python
agent = create_deep_agent(
    model=model,
    memory=["/memories/AGENTS.md"],
)
```
**Backend compuesto con store (namespace usuario + workspace)**
```python
from deepagents.backends import CompositeBackend, StateBackend, StoreBackend
from langgraph.store.memory import InMemoryStore

store = InMemoryStore()

def memory_namespace(runtime):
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
```
**Invocar con contexto**
```python
agent.invoke(
    {"messages": [{"role": "user", "content": "Remember that I prefer concise answers."}]},
    context={"user_id": "u_123", "workspace_id": "acme"},
)
```

### Laboratorio – Coding Assistant con memoria
**Archivo:** `python/m3/m3.3_memory_agent.py` — la lección **no muestra su código**; solo su estructura: `CompositeBackend` (directorio de trabajo por defecto + `/memories/` a `StoreBackend`), namespace derivado del contexto de ejecución, `/memories/AGENTS.md` sembrado en un store en memoria, y **dos invokes**: (1) responde usando la memoria, (2) dispara una escritura de memoria.
```bash
cd python
uv run ./m3/m3.3_memory_agent.py
```
**Esperado:** al final se imprime el contenido almacenado de `/memories/AGENTS.md`, **con la nota sobre ruff para linting**.
**En LangSmith:** Run 1 → `<agent_memory>` en el system prompt con el contenido y respuesta directa; Run 2 → `edit_file` sobre `/memories/AGENTS.md` añadiendo la nota del cambio a ruff.

### Quiz (respuestas)
1. Hilo A: «prefiero unidades métricas»; al día siguiente, hilo B. ¿Qué lo permite? → **B**: archivo de memoria en una ruta `StoreBackend` con el mismo namespace.
2. `/memories/AGENTS.md` existe pero no está en `memory` → **D**: ningún bloque de memoria; solo accesible con tools de archivos.
3. ¿Dónde confirmas la inyección? → **C**: bloque `<agent_memory>` del mensaje de sistema.
4. «Recuerda que prefiero respuestas cortas» → **A**: `edit_file` sobre una ruta de memoria configurada.
5. `/memories/` con namespace `("memory", assistant_id)` y preferencias personales → **B**: todos los usuarios comparten el mismo archivo; las preferencias se filtran.

### Homework – Aislamiento de memoria entre usuarios
**Archivo:** `python/m3/m3.3_homework.py` (solución: `m3.3_homework_filled.py`, notas de riego de plantas). El código no aparece en la lección.
Ejecuta el mismo agente con **dos contextos** (mismo workspace, distinto usuario; namespace `("memory", workspace_id, user_id)`).
- **TODO 1:** dos memorias semilla distintas (`CONTEXT_A` y `CONTEXT_B`), mismo tema general con datos específicos diferentes (así una fuga se nota).
- **TODO 2:** tres prompts: (a) pregunta respondible **solo** con la semilla de A; (b) «recuerda esto» que añada un hecho nuevo y distintivo bajo A; (c) **la misma pregunta** bajo B → debe responder con lo de B (o nada), nunca lo de A.
- El script imprime la memoria final de ambos contextos y señala si el aislamiento se mantuvo.
```bash
cd python
uv run ./m3/m3.3_homework.py
```

### Extensión opcional – memoria compartida de equipo
Lo contrario del aislamiento: todos los miembros de un workspace leen y añaden a la misma memoria. Archivo nuevo en `python/m3/` con `CompositeBackend` + `StateBackend` + `StoreBackend` + `memory=["/memories/AGENTS.md"]` y un namespace **solo por workspace**:
> (Reconstrucción propia, no es de la lección)
```python
def workspace_namespace(runtime):
    workspace_id = runtime.context["workspace_id"]
    return ("memory", workspace_id)
```
Ejecuta con `{"workspace_id": "acme", "user_id": "alice"}` y `{"workspace_id": "acme", "user_id": "bob"}`: alice pide recordar un hecho, luego pregunta a bob lo mismo y comprueba que lo ve.
⚠️ Bob **no hará ninguna llamada a tool** para ver esa memoria (ya está en el prompt): verifica el contenido del store o el texto de su respuesta, no busques tool calls.

### Problemas frecuentes
| Problema | Causa / solución |
|---|---|
| El agente no ve el archivo | Falta `memory=[...]` |
| La actualización no aparece en el mismo hilo | La memoria se carga al inicio; verás el cambio en un **hilo nuevo** |
| No persiste entre hilos | La ruta apunta a `StateBackend`; usa `StoreBackend` en `/memories/` |
| Fuga entre usuarios | Namespace sin `user_id` con datos privados |
| Memoria de equipo no compartida | Namespace demasiado acotado (incluye `user_id`) |
| `InMemoryStore` en producción | Solo desarrollo; usa store y checkpointer persistentes |
| Secretos en memoria | Nunca guardes claves, tokens ni contraseñas |

**Docs:** [Memory](https://docs.langchain.com/oss/python/deepagents/memory) · [Backends](https://docs.langchain.com/oss/python/deepagents/backends) · [AGENTS.md](https://agents.md/)

---

## Resumen del Módulo 3 (chuleta)

| Concepto | Idea clave | Código / dato |
|---|---|---|
| Sumarización | Salta al 85 % de `max_input_tokens`; resumen por llamada LLM aparte; `state["messages"]` no se reescribe | `SummarizationMiddleware`, `trigger=("fraction", 0.5)` |
| Offloading | Entradas grandes → archivo + vista previa (tool ≈20k tokens, humano ≈50k) | `/large_tool_results/…`, `/conversation_history/…` |
| Demo de sumarización | Pasa el **objeto** `model` y baja `profile["max_input_tokens"]` | `model.profile = {**model.profile, "max_input_tokens": 700}` |
| Skills | `SKILL.md`; discovery → activation → execution; la `description` dice **cuándo** | `skills=["/skills"]` |
| Memoria | Memoria = archivos; se inyecta en `<agent_memory>`; persiste entre hilos | `memory=["/memories/AGENTS.md"]` |
| Persistencia vs alcance | La ruta (`/memories/` → `StoreBackend`) da persistencia; el namespace da alcance | `StoreBackend(namespace=fn)` |

## Lista de comprobación del módulo
- [ ] Vídeos «Introduction» y «Overview» del Módulo 3 vistos
- [ ] Lección 1: lab de sumarización + quiz + homework (≥ 2 sumarizaciones y recuerdo correcto)
- [ ] Lección 2: lab Sales Assistant (discovery y activation vistos en LangSmith) + quiz + homework
- [ ] Lección 3: lab de memoria + quiz + homework (aislamiento entre usuarios comprobado)
- [ ] Encuesta de feedback del Módulo 3

**Siguiente:** Módulo 4 · Subagentes (delegación, equipo de subagentes, subagentes dinámicos).

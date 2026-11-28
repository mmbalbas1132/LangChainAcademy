# Módulo 5 · Memoria — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** todos los *system prompts*, descripciones de *tools*, correos de ejemplo, perfiles de memoria iniciales y mensajes de salida de este documento y de su ejemplo final están en **español de España**, y los prompts piden al modelo que responda en ese idioma. Los **nombres** de funciones, tools, campos del estado, **claves del protocolo de Agent Inbox** (`action_request`, `config`, `type`, `args`; valores `accept`/`edit`/`response`/`ignore`), espacios de nombres del *store* (`triage_preferences`, `response_preferences`, `cal_preferences`) y las etiquetas delimitadoras del prompt de memoria (`<memory_profile>`…) se mantienen en inglés porque son identificadores técnicos. Excepciones inevitables: la documentación oficial y las interfaces de Studio y Agent Inbox están en inglés.

> 📁 **Dónde ejecutar:** los fragmentos de las lecciones se ejecutan desde la **carpeta raíz del curso** con el entorno activado (el primer fragmento carga el material de apoyo con una ruta relativa a esa carpeta). El ejemplo final (`05-Modulo-5-Ejemplo-Final.py`) calcula sus rutas desde su propia ubicación y **funciona lanzado desde cualquier carpeta**. Guía de preparación: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> **Curso:** *Project: Ambient Agents with LangGraph* (LangChain Academy) · **Módulo 5**
> **Qué es este documento:** reorganización *práctica* de `05-Modulo-5-Memoria.md` (que se conserva intacto en `_archivo/transcripciones-originales/` con la transcripción completa, el notebook y el código fuente del repositorio).
> **Fuentes:** transcripción oficial del vídeo «Memory», notebook `notebooks/memory.ipynb` y código `src/email_assistant/email_assistant_hitl_memory.py` de `langchain-ai/agents-from-scratch`, y, donde se indica con 📘, la documentación oficial.
> **Idioma del código:** comentarios, docstrings, *prompts*, correos de ejemplo y textos que ve el modelo en español de España (en el curso original están en inglés; se han traducido para que todo se ejecute en español).
> **Requisito previo:** [Módulo 4](../04-Modulo-4-Human-in-the-Loop/04-Modulo-4-Human-in-the-Loop-ESTUDIO.md) (este módulo añade memoria al asistente con *human in the loop*). Entorno: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).
> **Nota sobre el vídeo:** la plataforma tiene **un único vídeo** («Memory») además de la introducción del módulo, que no tiene transcripción. El final del vídeo (Gmail real, despliegue alojado, *cron*) se trabaja en el [Módulo 6](../06-Modulo-6-Despliegue/06-Modulo-6-Despliegue-ESTUDIO.md); aquí solo se señala. Esta guía reparte el resto en cuatro lecciones, más una de cierre.

---

## Cómo usar esta guía

🎓 teoría (vídeo) → 💻 código inmediato → 🔍 lectura del resultado → 📌 tabla de conceptos al terminar cada lección.

| Icono | Significado |
|---|---|
| 🎓 | Teoría basada en la transcripción del vídeo |
| 💻 | Código listo para copiar, comentado y con docstrings (del notebook, traducido) |
| 🔍 | Qué ha pasado / cómo leer el resultado |
| ⚠️ | Trampa frecuente o precaución |
| 📘 | **Ampliación oficial** o comprobación propia: dato que **no** aparece en el vídeo |
| 📌 | Tabla de conceptos de la lección |

### Índice

| # | Lección | Qué aprenderás |
|---|---|---|
| 1 | [Memoria de hilo y memoria entre hilos](#lección-1--memoria-de-hilo-y-memoria-entre-hilos) | `checkpointer` frente a `store`, espacios de nombres, `put`/`get`/`search` |
| 2 | [Los tres perfiles y cómo se actualizan](#lección-2--los-tres-perfiles-y-cómo-se-actualizan) | `get_memory`, `UserPreferences`, `update_memory`, el prompt de actualización |
| 3 | [Qué cambia en los nodos](#lección-3--qué-cambia-en-los-nodos) | Dónde se lee y dónde se escribe la memoria |
| 4 | [Verlo funcionar](#lección-4--verlo-funcionar) | Aceptar no aprende; editar, ignorar y responder sí; Studio y LangSmith |
| 5 | [Más allá, y lo que falta](#lección-5--más-allá-y-lo-que-falta) | Búsqueda semántica, LangMem, límites; Gmail y despliegue → Módulo 6 |
| – | [Resumen](#resumen-del-módulo-5) | Chuleta, trampas y checklist |
| – | [Ejemplo final integrador](#ejemplo-final-integrador-del-módulo-5) | Un programa con todo lo visto |

---

## 0 · Preparación específica del Módulo 5

| Necesidad | Para qué |
|---|---|
| `OPENAI_API_KEY` en el `.env` de la raíz | Todos los fragmentos con modelo usan `openai:gpt-4.1` (el del curso) |
| Entorno compartido activado + `pip install -r requirements.txt` | `langchain`, `langgraph`, `langchain-openai`, `pydantic`, `python-dotenv` |
| `langgraph-cli[inmem]` (opcional) | `langgraph dev` y la pestaña *Memory* de Studio (Lección 4.5) |
| Navegador y <https://dev.agentinbox.ai/> (opcional) | Responder desde Agent Inbox en lugar de simular al usuario |
| `LANGSMITH_API_KEY` + `LANGSMITH_TRACING=true` (opcional) | Ver la traza de la actualización de memoria (Lección 4.5) |

⚠️ **Python:** el repositorio del curso exige `>=3.11,<3.14`; tu entorno compartido usa 3.14 (ver la Bienvenida, 4.1).

⚠️ **Coste:** cada actualización de memoria es **una llamada extra al modelo** (además de la del asistente). Las demos con feedback hacen varias.

### Material de apoyo que reutilizan los fragmentos

El notebook importa prompts, esquemas y utilidades del paquete `email_assistant` **del repositorio** (`prompts`, `schemas`, `utils`, `tools.default.prompt_templates`), que no está en esta carpeta. Sus equivalentes en español están en el ejemplo final de este módulo; este primer fragmento los carga para que los demás se ejecuten tal cual.

💻 **Código** — *ejecútalo primero, desde la raíz del curso*

```python
"""Carga el material de apoyo (prompts, esquemas, utilidades) desde el ejemplo final del Módulo 5."""
import importlib.util
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Literal, Optional, Tuple

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.store.base import BaseStore
from langgraph.store.memory import InMemoryStore
from langgraph.types import Command, interrupt
from pydantic import BaseModel, Field

load_dotenv()  # OPENAI_API_KEY, LANGSMITH_*

ruta = Path("05-Modulo-5-Memoria/05-Modulo-5-Ejemplo-Final.py")
spec = importlib.util.spec_from_file_location("modulo5", ruta)  # el nombre lleva guiones: no se puede importar normal
modulo5 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(modulo5)

# Prompts (en el repositorio: email_assistant.prompts y ...tools.default.prompt_templates).
# Se conservan los nombres en MAYÚSCULAS del ejemplo final; los fragmentos de abajo son el mismo código que ejecuta el ejemplo.
TRIAGE_SYSTEM_PROMPT = modulo5.TRIAGE_SYSTEM_PROMPT
TRIAGE_USER_PROMPT = modulo5.TRIAGE_USER_PROMPT
AGENT_SYSTEM_PROMPT_HITL_MEMORY = modulo5.AGENT_SYSTEM_PROMPT_HITL_MEMORY
HITL_MEMORY_TOOLS_PROMPT = modulo5.HITL_MEMORY_TOOLS_PROMPT
MEMORY_UPDATE_INSTRUCTIONS = modulo5.MEMORY_UPDATE_INSTRUCTIONS
MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT = modulo5.MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT
DEFAULT_BACKGROUND = modulo5.DEFAULT_BACKGROUND
DEFAULT_TRIAGE_INSTRUCTIONS = modulo5.DEFAULT_TRIAGE_INSTRUCTIONS
DEFAULT_RESPONSE_PREFERENCES = modulo5.DEFAULT_RESPONSE_PREFERENCES
DEFAULT_CAL_PREFERENCES = modulo5.DEFAULT_CAL_PREFERENCES

# Esquemas, herramientas y utilidades (en el repositorio: email_assistant.schemas / utils / tools)
State, RouterSchema, StateInput = modulo5.State, modulo5.RouterSchema, modulo5.StateInput
TOOLS, TOOLS_BY_NAME, HITL_TOOLS = modulo5.TOOLS, modulo5.TOOLS_BY_NAME, modulo5.HITL_TOOLS
parse_email = modulo5.parse_email
format_for_display = modulo5.format_for_display
format_email_markdown = modulo5.format_email_markdown
crear_peticion = modulo5.crear_peticion        # arma la carga útil del interrupt (Módulo 4, Lección 1)
obtener_modelo = modulo5.obtener_modelo        # modelo de chat del curso, creado la primera vez que se usa

# Ayudantes de las demos (del ejemplo final): hacen el bucle stream/resume que el notebook repite en cada celda
avanzar, responder, aceptar_todo = modulo5.avanzar, modulo5.responder, modulo5.aceptar_todo

# Correos de ejemplo
email_input_respond = modulo5.CORREO_REUNION
email_input_notify = modulo5.CORREO_AVISO
edited_schedule_args = modulo5.ARGS_REUNION_EDITADOS
edited_email_args = modulo5.ARGS_CORREO_EDITADOS
```

🔍 **Qué ha pasado.** Importar el módulo no llama a ningún modelo (se crea de forma perezosa), así que este fragmento no necesita clave. Si lo lanzas desde otra carpeta, ajusta `ruta` o verás `FileNotFoundError`. El notebook usa además `show_graph` y `rich.Markdown` para mostrar prompts; aquí se sustituyen por `print`.

---

## Mapa mental del módulo

```
  Hasta el Módulo 4:  feedback humano → se aplica a ESTE correo y se olvida
  Módulo 5:           feedback humano → se aplica a este correo Y se convierte en preferencia

   ┌─────────────────────────── LangGraph Store (entre hilos) ───────────────────────────┐
   │  ("email_assistant","triage_preferences")    perfil de triaje      (texto)          │
   │  ("email_assistant","response_preferences")  perfil de respuesta   (texto)          │
   │  ("email_assistant","cal_preferences")       perfil de calendario  (texto)          │
   └───────────▲───────────────────────────────────────────────┬─────────────────────────┘
               │ update_memory(store, ns, mensajes)            │ get_memory(store, ns, defecto)
               │ (un LLM reescribe el perfil)                  │ (se lee al construir el prompt)
   interrupt_handler / triage_interrupt_handler          triage_router / llm_call
        edit  → perfil de respuesta o de calendario
        ignore → perfil de triaje
        response → perfil de respuesta o de calendario        accept → NO cambia nada
```

---

## Lección 1 · Memoria de hilo y memoria entre hilos

**Objetivo:** distinguir lo que ya teníamos (el *checkpointer*) de lo nuevo (el *store*) y manejar el store: `put`, `get`, `search`.

### 1.1 Dos alcances de memoria

🎓 **Teoría.** Hasta ahora el asistente triaba, usaba herramientas, estaba evaluado y tenía *human in the loop*, pero **no aprendía** del feedback. La memoria es la pieza final.

| | **Memoria de hilo** (*thread-scoped*) | **Memoria entre hilos** (*cross-thread*, a largo plazo) |
|---|---|---|
| Mecanismo | *Checkpointer* (`InMemorySaver`…) | *Store* (`InMemoryStore`…) |
| Alcance | Una interacción (un hilo), incluso con interrupciones | Muchas interacciones distintas, p. ej. con el mismo usuario |
| Para qué | Conservar el historial durante la conversación; pausar y reanudar | Conservar información del usuario de una vez a otra |
| Se activa con | `compile(checkpointer=…)` + `thread_id` | `compile(store=…)`; la organiza un *namespace* (tupla) |

📘 **Ampliación oficial** (documentación de persistencia de LangGraph, <https://docs.langchain.com/oss/python/langgraph/persistence>): el *checkpointer* «rastrea el hilo actual» y el *store* «rastrea información duradera entre hilos»; ambos se pasan al compilar: `graph = builder.compile(checkpointer=checkpointer, store=store)`.

### 1.2 Dónde vive el store

🎓 **Teoría.** El store es, simplemente, **un diccionario** integrado en LangGraph por comodidad (hay extensiones para stores personalizados). Se ejecuta de varias formas:

| Entorno | Qué es | Persiste |
|---|---|---|
| En memoria (notebook) | Un `dict` de Python (`InMemoryStore`) | ❌ Se pierde al acabar el proceso; ideal para prototipar |
| `langgraph dev` (local) | Servidor de desarrollo con un store integrado, guardado en tu máquina (el vídeo lo describe como un diccionario *pickle*) | ✅ En local; no apto para producción |
| Despliegue alojado (LangGraph Platform / LangSmith Deployment) | Producción con **Postgres** | ✅ |

El store es accesible **desde cualquier nodo** siempre que compiles el grafo con él.

### 1.3 `put`, `get` y `search`

🎓 **Teoría.** Todo lo que quieras mantener como memoria se organiza con un **espacio de nombres** en forma de tupla. `put(namespace, key, value)` añade una memoria; `search(namespace)` recupera las memorias de ese espacio; `get(namespace, key)` recupera una concreta.

💻 **Código** — `notebooks/memory.ipynb` (celdas 2–5; el valor es un diccionario, ver ⚠️)

```python
"""Lección 1.3 · El store en memoria: espacios de nombres, put, search y get."""
in_memory_store = InMemoryStore()

user_id = "1"
namespace_for_memory = (user_id, "memories")          # una tupla

memory_id = str(uuid.uuid4())
memory = {"food_preference": "Me gusta la pizza"}      # el valor es un diccionario
in_memory_store.put(namespace_for_memory, memory_id, memory)

memories = in_memory_store.search(namespace_for_memory)
print(memories[-1].dict())                             # key, value, namespace, fechas…
print(in_memory_store.get(namespace_for_memory, memory_id).value)
```

🔍 **Qué ha pasado.** `search` devuelve una lista de objetos `Item` (con `namespace`, `key`, `value`, `created_at`, `updated_at`); `.dict()` los muestra como diccionario. `get` devuelve el `Item` de esa clave (o `None`).

⚠️ **El valor de `put` debe ser un diccionario.** El código del curso guarda cadenas de texto directamente (`store.put(namespace, "user_preferences", default_content)`). 📘 **Comprobado aquí** (LangGraph 1.2.18, `InMemoryStore`): con una cadena, `put` lanza `ValueError: dictionary update sequence element #0 has length 1; 2 is required`. Por eso el ejemplo guarda cada perfil dentro de un diccionario: `{"preferencias": "texto del perfil"}`. En Postgres (despliegue alojado) no se ha probado.

### 1.4 Compilar con checkpointer y store

💻 **Código** — `notebooks/memory.ipynb` (celda 6)

```python
"""Lección 1.4 · Memoria de hilo (checkpointer) + memoria entre hilos (store)."""
# Necesario para habilitar los hilos (conversaciones)
checkpointer = InMemorySaver()
# Necesario para habilitar la memoria entre hilos
in_memory_store = InMemoryStore()
# Se compilaría así (el grafo se construye en la Lección 3):
#   graph = graph.compile(checkpointer=checkpointer, store=in_memory_store)
print(type(checkpointer).__name__, type(in_memory_store).__name__)
```

⚠️ En un grafo que se despliega con `langgraph dev` o en la plataforma **no** se pasan `checkpointer` ni `store` al compilar: los pone la plataforma (Módulo 6).

### 📌 Conceptos de la Lección 1

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Memoria de hilo | Historial de una conversación, con pausas | `compile(checkpointer=…)` + `thread_id` |
| Memoria entre hilos | Información que sobrevive a los hilos | `compile(store=…)` |
| Espacio de nombres | Tupla que organiza las memorias | `("1", "memories")` |
| `put` | Guarda un valor (diccionario) | `store.put(ns, clave, {…})` |
| `get` / `search` | Lee una clave / lista un espacio | `store.get(ns, clave)` · `store.search(ns)` |
| `InMemoryStore` | Store de prototipo, no persiste | `from langgraph.store.memory import InMemoryStore` |

---

## Lección 2 · Los tres perfiles y cómo se actualizan

**Objetivo:** decidir cómo se estructura la memoria del asistente, cómo se lee y cómo se actualiza con un LLM.

### 2.1 Estructura: tres cadenas

🎓 **Teoría.** Con la memoria hay al menos dos preguntas: **¿cómo se estructura?** y **¿cómo se actualiza?** Para mantenerlo muy simple, la estructura son **cadenas**. El nodo LLM ya recibía como cadenas las instrucciones de triaje, las preferencias de calendario y las de respuesta; ahora esas tres cadenas son **perfiles de memoria** que se van actualizando:

| Perfil | Espacio de nombres | Valor inicial | Quién lo lee |
|---|---|---|---|
| Triaje | `("email_assistant", "triage_preferences")` | `default_triage_instructions` | `triage_router` |
| Respuesta | `("email_assistant", "response_preferences")` | `default_response_preferences` | `llm_call` |
| Calendario | `("email_assistant", "cal_preferences")` | `default_cal_preferences` | `llm_call` |

### 2.2 Leer o inicializar: `get_memory`

🎓 **Teoría.** La función auxiliar recibe el store, el espacio de nombres y un contenido por defecto. Busca la memoria; si existe, devuelve su valor; si no, la **inicializa con el valor por defecto** y lo devuelve. Así, al arrancar con el store vacío, el primer uso deja los tres perfiles con sus valores por defecto, y de ahí en adelante se actualizan con el feedback.

💻 **Código** — `notebooks/memory.ipynb` (celda 11; con la comprobación de que el store guarda diccionarios)

```python
# Espacios de nombres (tuplas) de los tres perfiles. Todos usan la misma clave dentro de su espacio.
NS_TRIAGE = ("email_assistant", "triage_preferences")
NS_RESPUESTA = ("email_assistant", "response_preferences")
NS_CALENDARIO = ("email_assistant", "cal_preferences")
CLAVE_PERFIL = "user_preferences"

# El store guarda DICCIONARIOS (el valor de ``put`` debe ser un ``dict``): cada perfil de texto se guarda
# dentro de un diccionario con esta clave. (El código del curso pasa la cadena directamente; con la
# versión actual de LangGraph ``put`` falla con una cadena.)
CAMPO_TEXTO = "preferencias"


def leer_perfil(store: BaseStore, namespace: Tuple[str, ...]) -> Optional[str]:
    """Lee un perfil del store SIN inicializarlo.

    Args:
        store: Instancia de ``BaseStore`` de LangGraph.
        namespace: Espacio de nombres del perfil, p. ej. ``("email_assistant", "triage_preferences")``.

    Returns:
        El texto del perfil, o ``None`` si todavía no existe.
    """
    elemento = store.get(namespace, CLAVE_PERFIL)
    return elemento.value[CAMPO_TEXTO] if elemento else None


def get_memory(store: BaseStore, namespace: Tuple[str, ...], default_content: str) -> str:
    """Devuelve el perfil del store o, si no existe, lo inicializa con el contenido por defecto.

    Args:
        store: Instancia de ``BaseStore`` de LangGraph donde buscar la memoria.
        namespace: Espacio de nombres del perfil, p. ej. ``("email_assistant", "triage_preferences")``.
        default_content: Texto con el que inicializar el perfil si aún no existe.

    Returns:
        El texto del perfil (el guardado o el valor por defecto).
    """
    perfil = leer_perfil(store, namespace)
    if perfil is not None:
        return perfil
    store.put(namespace, CLAVE_PERFIL, {CAMPO_TEXTO: default_content})
    return default_content
```

🔍 **Qué ha pasado.** Solo se definen funciones. `leer_perfil` es un añadido del ejemplo: lee sin inicializar, lo que permite comparar «antes» y «después» sin efectos secundarios.

### 2.3 Actualizar: el prompt y `UserPreferences`

🎓 **Teoría.** ¿Cómo se actualiza la memoria? Con *prompting*: se usa un LLM para mirar el feedback y reescribir el perfil. La guía de prompting de GPT-4.1 (modelo entrenado específicamente para seguir instrucciones) aconseja instrucciones claras; aquí son intuitivas: mira el perfil existente, reflexiona sobre el feedback según el historial de mensajes y actualiza el perfil en consecuencia, con pasos de razonamiento y un ejemplo. Se pasan el perfil actual y los mensajes.

Otro truco: `with_structured_output` con un esquema simple que obliga al modelo a devolver **una cadena con el perfil actualizado junto con una justificación** de los cambios. Da mucha transparencia a la actualización.

💻 **Código** — `notebooks/memory.ipynb` (celdas 12–14, traducidas)

```python
"""Lección 2.3 · El prompt de actualización de memoria (en español) y su refuerzo."""
print(MEMORY_UPDATE_INSTRUCTIONS[:600] + "\n[…]")
print(MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT)
```

🔍 **Qué ha pasado.** Se ve el comienzo del prompt (rol, instrucciones, pasos) y el **refuerzo** corto, que se añadirá *al final* de los mensajes de feedback. Las reglas clave: **nunca sobrescribir el perfil entero**, hacer solo adiciones puntuales, actualizar solo lo que el feedback contradiga y conservar todo lo demás.

🎓 El refuerzo tiene un motivo técnico: la guía de prompting de GPT-4.1 indica que dar las instrucciones **al principio y al final** del prompt mejora el rendimiento. Es un caso delicado en el que no queremos que se pierda nada del perfil existente.

💻 **Código** — `notebooks/memory.ipynb` (celda 15)

```python
class UserPreferences(BaseModel):
    """Preferencias del usuario actualizadas a partir de su feedback."""

    chain_of_thought: str = Field(description="Razonamiento sobre qué preferencias del usuario hay que añadir o actualizar, si procede")
    user_preferences: str = Field(description="Preferencias del usuario actualizadas")


def update_memory(store: BaseStore, namespace: Tuple[str, ...], messages: List[Any]) -> str:
    """Actualiza un perfil con un LLM a partir de mensajes que contienen feedback del usuario.

    El modelo recibe el perfil actual y los mensajes, y devuelve (``with_structured_output``) el perfil
    nuevo junto con su razonamiento. Solo se guarda el perfil; el razonamiento se imprime para que el
    cambio sea transparente.

    Args:
        store: Instancia de ``BaseStore`` de LangGraph donde guardar la memoria.
        namespace: Espacio de nombres del perfil a actualizar.
        messages: Mensajes (diccionarios o mensajes de LangChain) que describen el feedback.

    Returns:
        El razonamiento del modelo sobre los cambios hechos.
    """
    perfil_actual = leer_perfil(store, namespace) or ""
    llm = obtener_modelo().with_structured_output(UserPreferences)
    resultado = llm.invoke(
        [{"role": "system", "content": MEMORY_UPDATE_INSTRUCTIONS.format(current_profile=perfil_actual, namespace=namespace)}]
        + messages
    )
    store.put(namespace, CLAVE_PERFIL, {CAMPO_TEXTO: resultado.user_preferences})
    print(f"   🧠 Memoria actualizada [{namespace[1]}] → {resultado.chain_of_thought[:150]}")
    return resultado.chain_of_thought
```

🔍 **Qué ha pasado.** `update_memory` lee el perfil actual, llama al modelo con las instrucciones (con el perfil y el espacio de nombres incrustados) más los mensajes de feedback, y **guarda** el perfil nuevo; el razonamiento (`chain_of_thought`) no se guarda, solo se imprime. La línea de impresión es un añadido del ejemplo.

### 2.4 Probar la actualización a mano

💻 **Código** — *añadido de esta guía; llama al modelo (una llamada)*

```python
"""Lección 2.4 · Actualizar un perfil a mano con un mensaje de feedback."""
tienda = InMemoryStore()
espacio = ("email_assistant", "cal_preferences")
print("Antes  :", get_memory(tienda, espacio, DEFAULT_CAL_PREFERENCES))

update_memory(tienda, espacio, [{
    "role": "user",
    "content": "El usuario ha editado la invitación: la reunión de 45 minutos pasa a 30 minutos y a las 14:00.",
}])
print("Después:", leer_perfil(tienda, espacio))
```

🔍 **Qué ha pasado.** El perfil de calendario inicial es «Se prefieren reuniones de 30 minutos, aunque también valen las de 15.». Tras la actualización, el modelo habrá reescrito el texto incorporando la preferencia. **Qué escribe exactamente depende del modelo** (con `temperature=0.0` varía poco, pero no es determinista); es un arte de *prompting* y totalmente transparente: puedes modificar el prompt en `MEMORY_UPDATE_INSTRUCTIONS`.

### 📌 Conceptos de la Lección 2

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Perfil de memoria | Una cadena por categoría (triaje, respuesta, calendario) | `{"preferencias": texto}` en el store |
| `get_memory` | Lee el perfil o lo inicializa con el valor por defecto | `get_memory(store, ns, defecto)` |
| `update_memory` | Un LLM reescribe el perfil con el feedback | `llm.with_structured_output(UserPreferences)` |
| `UserPreferences` | Salida estructurada: razonamiento + perfil nuevo | `chain_of_thought`, `user_preferences` |
| Refuerzo de instrucciones | Se repiten las reglas al final del mensaje | `MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT` |
| Regla de oro | Nunca sobrescribir el perfil entero | Solo adiciones puntuales |

---

## Lección 3 · Qué cambia en los nodos

**Objetivo:** ver dónde se **lee** la memoria (router y nodo LLM) y dónde se **escribe** (los manejadores de interrupción). Requiere muy pocos cambios sobre el Módulo 4.

🎓 **Teoría.** Resumen de los cambios:

| Nodo | Cambio respecto al Módulo 4 |
|---|---|
| `triage_router` | Lee el perfil de triaje del store (en vez del valor fijo). Resto idéntico |
| `triage_interrupt_handler` | Además de responder/terminar, **actualiza el perfil de triaje** |
| `llm_call` | Lee los perfiles de calendario y de respuesta del store |
| `interrupt_handler` | **Actualiza la memoria** según el tipo de respuesta (tabla de abajo) |
| Grafo | Igual que antes; se compila con `checkpointer` **y** `store` |

Los nodos reciben el store con un parámetro `store: BaseStore`: LangGraph lo inyecta si el grafo se compila con uno.

### 3.1 Router de triaje e interrupción tras el aviso

🎓 **Teoría.** El router es idéntico salvo que obtiene las instrucciones de triaje de la memoria. En el manejador del aviso: si el usuario da feedback (responder), se actualiza el perfil de triaje para indicar que el usuario **sí quería responder a este tipo de correo** en lugar de solo ser avisado; si ignora, también se actualiza, porque eligió explícitamente ignorar la notificación y debe quedar capturado.

💻 **Código** — `notebooks/memory.ipynb` (celdas 16–17, traducidas)

```python
def triage_router(state: State, store: BaseStore) -> Command[Literal["triage_interrupt_handler", "response_agent", "__end__"]]:
    """Analiza el correo y decide si responder, avisar al usuario o ignorar.

    Idéntico al del Módulo 4 salvo una cosa: las instrucciones de triaje se leen del store (memoria)
    en lugar de usar siempre el valor por defecto. La plataforma inyecta ``store`` si el grafo se
    compila con uno.
    """
    author, to, subject, email_thread = parse_email(state["email_input"])
    user_prompt = TRIAGE_USER_PROMPT.format(author=author, to=to, subject=subject, email_thread=email_thread)
    email_markdown = format_email_markdown(subject, author, to, email_thread)

    # ¡Nuevo! Perfil de triaje desde la memoria (se inicializa con el valor por defecto la primera vez).
    instrucciones_triaje = get_memory(store, NS_TRIAGE, DEFAULT_TRIAGE_INSTRUCTIONS)
    system_prompt = TRIAGE_SYSTEM_PROMPT.format(background=DEFAULT_BACKGROUND, triage_instructions=instrucciones_triaje)

    llm_router = obtener_modelo().with_structured_output(RouterSchema)
    resultado = llm_router.invoke(
        [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}]
    )
    clasificacion = resultado.classification

    if clasificacion == "respond":
        print("📧 Clasificación: RESPOND - este correo requiere respuesta")
        goto = "response_agent"
        update = {
            "classification_decision": clasificacion,
            "messages": [{"role": "user", "content": f"Responde al correo: {email_markdown}"}],
        }
    elif clasificacion == "ignore":
        print("🚫 Clasificación: IGNORE - este correo se puede ignorar sin problema")
        goto = END
        update = {"classification_decision": clasificacion}
    elif clasificacion == "notify":
        print("🔔 Clasificación: NOTIFY - este correo contiene información importante")
        goto = "triage_interrupt_handler"
        update = {"classification_decision": clasificacion}
    else:
        raise ValueError(f"Clasificación no válida: {clasificacion}")
    return Command(goto=goto, update=update)


def triage_interrupt_handler(state: State, store: BaseStore) -> Command[Literal["response_agent", "__end__"]]:
    """Muestra el aviso en Agent Inbox y APRENDE de la decisión del usuario.

    * ``response``: el usuario quiere responder después de todo → se actualiza el perfil de triaje y se responde.
    * ``ignore``: el usuario descarta el aviso → se actualiza el perfil de triaje y se termina.
    """
    author, to, subject, email_thread = parse_email(state["email_input"])
    email_markdown = format_email_markdown(subject, author, to, email_thread)
    mensajes = [{"role": "user", "content": f"Correo sobre el que avisar al usuario: {email_markdown}"}]

    peticion = crear_peticion(
        action=f"Asistente de correo: {state['classification_decision']}",
        args={}, description=email_markdown, ignore=True, respond=True, edit=False, accept=False,
    )
    respuesta = interrupt([peticion])[0]

    if respuesta["type"] == "response":
        mensajes.append({
            "role": "user",
            "content": f"El usuario quiere responder al correo. Usa este feedback para responder: {respuesta['args']}",
        })
        # ¡Nuevo! Aprendemos que este tipo de correo merecía respuesta.
        update_memory(store, NS_TRIAGE, [{
            "role": "user",
            "content": "El usuario ha decidido responder al correo, así que actualiza las preferencias de triaje para reflejarlo.",
        }] + mensajes)
        goto = "response_agent"
    elif respuesta["type"] == "ignore":
        mensajes.append({
            "role": "user",
            "content": "El usuario ha decidido ignorar el correo aunque se clasificó como «notify». Actualiza las preferencias de triaje para reflejarlo.",
        })
        # ¡Nuevo! Aprendemos que este tipo de correo se puede ignorar.
        update_memory(store, NS_TRIAGE, mensajes)
        goto = END
    else:
        raise ValueError(f"Respuesta no válida: {respuesta}")
    return Command(goto=goto, update={"messages": mensajes})
```

### 3.2 El nodo LLM

🎓 **Teoría.** Solo cambia que las preferencias de calendario y de respuesta se obtienen de la memoria y se conectan al *system prompt*; en lugar de usar el fondo fijo, se usa la memoria, que se actualiza de forma continua.

💻 **Código** — `notebooks/memory.ipynb` (celda 18)

```python
def llm_call(state: State, store: BaseStore) -> Dict[str, List[Any]]:
    """Nodo LLM: las preferencias de calendario y de respuesta salen de la memoria, no de valores fijos."""
    cal_preferences = get_memory(store, NS_CALENDARIO, DEFAULT_CAL_PREFERENCES)
    response_preferences = get_memory(store, NS_RESPUESTA, DEFAULT_RESPONSE_PREFERENCES)

    llm_with_tools = obtener_modelo().bind_tools(TOOLS, tool_choice="required")
    prompt_sistema = AGENT_SYSTEM_PROMPT_HITL_MEMORY.format(
        tools_prompt=HITL_MEMORY_TOOLS_PROMPT,
        today=datetime.now().strftime("%Y-%m-%d"),
        background=DEFAULT_BACKGROUND,
        response_preferences=response_preferences,
        cal_preferences=cal_preferences,
    )
    return {"messages": [llm_with_tools.invoke([{"role": "system", "content": prompt_sistema}] + state["messages"])]}
```

### 3.3 El manejador de interrupciones: qué respuesta enseña qué

🎓 **Teoría.** El resto del código es idéntico al del Módulo 4; solo cambia que cada vez que hay **feedback** se actualiza la memoria:

| Respuesta del usuario | Qué ocurre con la llamada | Perfil que se actualiza | Mensaje que recibe el LLM de memoria |
|---|---|---|---|
| **accept** | Se ejecuta con los argumentos originales | **Ninguno** | – |
| **edit** de `write_email` | Se edita la llamada y se ejecuta | Respuesta | Llamada inicial + correo editado + refuerzo |
| **edit** de `schedule_meeting` | Ídem | Calendario | Invitación inicial + invitación editada + refuerzo |
| **ignore** (cualquier herramienta) | No se ejecuta; termina | **Triaje** | Historial + «el usuario ignoró…, actualiza el triaje» + refuerzo |
| **response** a `write_email` | No se ejecuta; el agente regenera | Respuesta | Historial + feedback + refuerzo |
| **response** a `schedule_meeting` | Ídem | Calendario | Historial + feedback + refuerzo |
| **response** a `Question` | Es la respuesta a la pregunta | Ninguno | – |

Por qué *ignorar* actualiza el triaje: si el usuario no quiere ninguna de las llamadas, eso señala que ese correo en realidad no merecía respuesta.

En el curso, el código repite un bloque `if/elif` por herramienta; el ejemplo lo reorganiza con **tablas** (`_MEM_EDICION`, `_MEM_IGNORAR`, `_MEM_FEEDBACK`) con **el mismo comportamiento**, para que se vea de un vistazo qué perfil se toca en cada caso.

💻 **Código** — `notebooks/memory.ipynb` (celda 19, reorganizada)

```python
# Mensajes que se pasan a ``update_memory`` en cada caso: (espacio de nombres, texto).
# Editar: se comparan la llamada inicial y la editada. Los textos terminan con el refuerzo de instrucciones.
_MEM_EDICION = {
    "write_email": (
        NS_RESPUESTA,
        "El usuario ha editado el correo de respuesta. Este es el correo inicial generado por el asistente: {inicial}. "
        "Este es el correo editado: {editado}. Sigue todas las instrucciones anteriores y recuerda: {refuerzo}.",
    ),
    "schedule_meeting": (
        NS_CALENDARIO,
        "El usuario ha editado la invitación de calendario. Esta es la invitación inicial generada por el asistente: {inicial}. "
        "Esta es la invitación editada: {editado}. Sigue todas las instrucciones anteriores y recuerda: {refuerzo}.",
    ),
}

# Ignorar: siempre afecta al triaje (el usuario no quería ni siquiera tratar ese correo).
_MEM_IGNORAR = {
    "write_email": "El usuario ha ignorado el borrador de correo. Eso significa que no quería responder a este correo. "
                   "Actualiza las preferencias de triaje para que los correos de este tipo no se clasifiquen como «respond».",
    "schedule_meeting": "El usuario ha ignorado el borrador de reunión. Eso significa que no quería agendar una reunión para este correo. "
                        "Actualiza las preferencias de triaje para que los correos de este tipo no se clasifiquen como «respond».",
    "Question": "El usuario ha ignorado la pregunta. Eso significa que no quería contestarla ni ocuparse de este correo. "
                "Actualiza las preferencias de triaje para que los correos de este tipo no se clasifiquen como «respond».",
}

# Feedback en lenguaje natural: solo write_email y schedule_meeting actualizan memoria (Question no).
_MEM_FEEDBACK = {
    "write_email": (
        NS_RESPUESTA,
        "El usuario ha dado feedback, que podemos usar para actualizar las preferencias de respuesta.",
    ),
    "schedule_meeting": (
        NS_CALENDARIO,
        "El usuario ha dado feedback, que podemos usar para actualizar las preferencias de calendario.",
    ),
}
```

```python
# Qué acciones permite Agent Inbox para cada herramienta sensible: (ignore, respond, edit, accept)
_PERMISOS = {
    "write_email": (True, True, True, True),
    "schedule_meeting": (True, True, True, True),
    "Question": (True, True, False, False),
}

_TEXTO_IGNORAR = {
    "write_email": "El usuario ha ignorado este borrador de correo. Ignora este correo y termina el flujo.",
    "schedule_meeting": "El usuario ha ignorado este borrador de reunión. Ignora este correo y termina el flujo.",
    "Question": "El usuario ha ignorado esta pregunta. Ignora este correo y termina el flujo.",
}

_TEXTO_FEEDBACK = {
    "write_email": "El usuario ha dado feedback, que podemos incorporar al correo. Feedback: {feedback}",
    "schedule_meeting": "El usuario ha dado feedback, que podemos incorporar a la petición de reunión. Feedback: {feedback}",
    "Question": "El usuario ha respondido a la pregunta; podemos usar su respuesta en las acciones siguientes. Feedback: {feedback}",
}
```

```python
def interrupt_handler(state: State, store: BaseStore) -> Command[Literal["llm_call", "__end__"]]:
    """Revisión humana de cada llamada sensible, con memoria.

    Igual que en el Módulo 4, pero cada vez que hay FEEDBACK (editar, ignorar o responder) se llama a
    ``update_memory`` con el perfil adecuado. Aceptar NO actualiza la memoria.

    ======== ============================================== ===========================
    Respuesta  Qué hace con la llamada                       Perfil que se actualiza
    ======== ============================================== ===========================
    accept    ejecuta con los argumentos originales           (ninguno)
    edit      edita la llamada y ejecuta con la edición       respuesta o calendario
    ignore    no ejecuta y termina                            triaje
    response  no ejecuta; el agente regenera la llamada       respuesta o calendario
    ======== ============================================== ===========================
    """
    resultado: List[Any] = []
    goto = "llm_call"

    for llamada in state["messages"][-1].tool_calls:
        nombre = llamada["name"]

        if nombre not in HITL_TOOLS:
            observacion = TOOLS_BY_NAME[nombre].invoke(llamada["args"])
            resultado.append({"role": "tool", "content": observacion, "tool_call_id": llamada["id"]})
            continue

        autor, para, asunto, hilo = parse_email(state["email_input"])
        descripcion = format_email_markdown(asunto, autor, para, hilo) + format_for_display(llamada)
        ignore, respond, edit, accept = _PERMISOS[nombre]
        peticion = crear_peticion(nombre, llamada["args"], descripcion, ignore, respond, edit, accept)

        respuesta = interrupt([peticion])[0]

        if respuesta["type"] == "accept":
            observacion = TOOLS_BY_NAME[nombre].invoke(llamada["args"])
            resultado.append({"role": "tool", "content": observacion, "tool_call_id": llamada["id"]})

        elif respuesta["type"] == "edit":
            argumentos_inicial = llamada["args"]
            argumentos_editados = respuesta["args"]["args"]
            mensaje_ia = state["messages"][-1]
            id_llamada = llamada["id"]
            llamadas_nuevas = [tc for tc in mensaje_ia.tool_calls if tc["id"] != id_llamada] + [
                {"type": "tool_call", "name": nombre, "args": argumentos_editados, "id": id_llamada}
            ]
            # add_messages sobrescribe por id: la copia reemplaza al mensaje original del modelo.
            resultado.append(mensaje_ia.model_copy(update={"tool_calls": llamadas_nuevas}))
            if nombre not in _MEM_EDICION:
                raise ValueError(f"No se puede editar la herramienta: {nombre}")
            observacion = TOOLS_BY_NAME[nombre].invoke(argumentos_editados)
            resultado.append({"role": "tool", "content": observacion, "tool_call_id": id_llamada})
            # ¡Nuevo! La edición enseña una preferencia: se compara lo propuesto con lo editado.
            namespace, plantilla = _MEM_EDICION[nombre]
            update_memory(store, namespace, [{
                "role": "user",
                "content": plantilla.format(
                    inicial=argumentos_inicial, editado=argumentos_editados, refuerzo=MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT
                ),
            }])

        elif respuesta["type"] == "ignore":
            resultado.append({"role": "tool", "content": _TEXTO_IGNORAR[nombre], "tool_call_id": llamada["id"]})
            goto = END
            # ¡Nuevo! Ignorar enseña que este tipo de correo no merecía respuesta (perfil de triaje).
            update_memory(store, NS_TRIAGE, state["messages"] + resultado + [{
                "role": "user",
                "content": f"{_MEM_IGNORAR[nombre]} Sigue todas las instrucciones anteriores y recuerda: {MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT}.",
            }])

        elif respuesta["type"] == "response":
            resultado.append({
                "role": "tool", "content": _TEXTO_FEEDBACK[nombre].format(feedback=respuesta["args"]),
                "tool_call_id": llamada["id"],
            })
            # ¡Nuevo! El feedback actualiza el perfil de respuesta o el de calendario (Question no aprende).
            if nombre in _MEM_FEEDBACK:
                namespace, texto = _MEM_FEEDBACK[nombre]
                update_memory(store, namespace, state["messages"] + resultado + [{
                    "role": "user",
                    "content": f"{texto} Sigue todas las instrucciones anteriores y recuerda: {MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT}.",
                }])

        else:
            raise ValueError(f"Respuesta no válida: {respuesta}")

    return Command(goto=goto, update={"messages": resultado})
```

⚠️ **Detalle del curso.** En `ignore` y `response`, los mensajes que se pasan al LLM de memoria son `state["messages"] + resultado + [mensaje]`: el historial completo hasta ese momento más la decisión. En `edit` solo se pasa un mensaje con la comparación inicial/editada.

⚠️ **Coste y ruido.** Cada feedback hace **una llamada extra** al modelo. Un historial largo se envía entero al actualizar el triaje.

### 3.4 Montar el grafo

🎓 **Teoría.** El grafo se ve igual que antes. La diferencia está en cómo se **compila** para ejecutarlo en el cuaderno: con checkpointer (memoria de hilo) y store (memoria entre hilos).

💻 **Código** — `notebooks/memory.ipynb` (celda 20)

```python
def should_continue(state: State) -> Literal["interrupt_handler", "__end__"]:
    """Arista condicional: termina al llamar a ``Done``; si no, pasa por el gestor de interrupciones."""
    ultimo = state["messages"][-1]
    if not ultimo.tool_calls or any(llamada["name"] == "Done" for llamada in ultimo.tool_calls):
        return END
    return "interrupt_handler"


# Construimos el agente
agent_builder = StateGraph(State)
agent_builder.add_node("llm_call", llm_call)
agent_builder.add_node("interrupt_handler", interrupt_handler)
agent_builder.add_edge(START, "llm_call")
agent_builder.add_conditional_edges("llm_call", should_continue, {"interrupt_handler": "interrupt_handler", END: END})
response_agent = agent_builder.compile()

# Workflow general (input_schema: ver el Módulo 2, Lección 4.1)
overall_workflow = (
    StateGraph(State, input_schema=StateInput)
    .add_node(triage_router)
    .add_node(triage_interrupt_handler)
    .add_node("response_agent", response_agent)
    .add_edge(START, "triage_router")
)

email_assistant = overall_workflow.compile()          # sin checkpointer ni store: es el que usa `langgraph dev`
print(email_assistant.get_graph(xray=True).draw_mermaid()[:400])
```

### 📌 Conceptos de la Lección 3

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Parámetro `store` | El nodo recibe el store si el grafo se compila con uno | `def nodo(state, store: BaseStore)` |
| Leer memoria | El prompt se construye con el perfil del store | `get_memory(store, ns, defecto)` |
| Escribir memoria | Solo cuando hay feedback | `update_memory(store, ns, mensajes)` |
| `accept` | No forma memoria | – |
| `edit` | Compara lo propuesto con lo editado | Respuesta o calendario |
| `ignore` | El correo no merecía respuesta | Triaje |
| `response` | Feedback en lenguaje natural | Respuesta o calendario |
| Refuerzo | Reglas al final del mensaje | `MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT` |

---

## Lección 4 · Verlo funcionar

**Objetivo:** comprobar que aceptar no cambia la memoria y que editar, ignorar y responder sí la cambian; ver la memoria compartida entre hilos; y localizarla en Studio y LangSmith.

### 4.1 Ayudantes de las demos

🎓 **Teoría.** El notebook repite en cada celda el bucle `stream` + `Command(resume=…)` de la Lección 4 del Módulo 4 y una función `display_memory_content` que imprime los perfiles. Aquí se usan tres ayudantes del ejemplo (`avanzar`, `responder`, `aceptar_todo`, ya cargados arriba) y otros dos nuevos para ver la memoria.

💻 **Código** — *ayudantes del ejemplo final*

```python
def snapshot(store: BaseStore) -> Dict[str, Optional[str]]:
    """Foto de los tres perfiles (``None`` si aún no existen), para comparar antes y después."""
    return {
        "triaje": leer_perfil(store, NS_TRIAGE),
        "respuesta": leer_perfil(store, NS_RESPUESTA),
        "calendario": leer_perfil(store, NS_CALENDARIO),
    }


def mostrar_cambios(antes: Dict[str, Optional[str]], despues: Dict[str, Optional[str]]) -> bool:
    """Imprime las líneas NUEVAS de cada perfil que ha cambiado entre dos fotos.

    Un perfil que no existía en la primera foto y sí en la segunda no se cuenta como cambio: es la
    inicialización con el valor por defecto que hace ``get_memory`` la primera vez que se lee.

    Returns:
        ``True`` si algún perfil ya existente ha cambiado.
    """
    hubo_cambios = False
    for nombre in despues:
        if antes[nombre] is None and despues[nombre] is not None:
            print(f"   🆕 Perfil «{nombre}» inicializado con su valor por defecto (no cuenta como cambio).")
        elif antes[nombre] != despues[nombre]:
            hubo_cambios = True
            previas = set((antes[nombre] or "").splitlines())
            nuevas = [linea for linea in (despues[nombre] or "").splitlines() if linea not in previas and linea.strip()]
            print(f"   📝 Perfil «{nombre}» CAMBIADO. Líneas nuevas:")
            for linea in nuevas:
                print(f"      + {linea}")
    if not hubo_cambios:
        print("   ✅ Ningún perfil ha cambiado.")
    return hubo_cambios
```

🔍 **Qué ha pasado.** `snapshot` hace una «foto» de los tres perfiles y `mostrar_cambios` imprime solo las **líneas nuevas** de los perfiles que hayan cambiado (el notebook imprime el perfil entero con `display_memory_content`, que es más largo).

### 4.2 Aceptar: la memoria no cambia

🎓 **Teoría.** Se pasa un correo al que responder y se compila con un checkpointer y el store. Se llega a la primera interrupción (`schedule_meeting`) con los argumentos de la llamada. Se imprimen las preferencias: son el **estado inicial**, porque al ejecutar el agente se inicializa el store con los valores por defecto. Se aceptan las llamadas y se vuelve a mirar: **idéntico**. Aceptar no da ningún feedback, y la formación de memoria solo se activa cuando hay feedback específico sobre una llamada.

💻 **Código** — `notebooks/memory.ipynb` (celdas 22–25)

```python
"""Lección 4.2 · Aceptar todas las llamadas: la memoria no cambia."""
checkpointer = InMemorySaver()
store = InMemoryStore()
graph = overall_workflow.compile(checkpointer=checkpointer, store=store)
thread_config_1 = {"configurable": {"thread_id": str(uuid.uuid4())}}

pendiente = avanzar(graph, {"email_input": email_input_respond}, thread_config_1)   # → interrupción en schedule_meeting
antes = snapshot(store)                 # ya inicializado con los valores por defecto
print("Perfil de calendario inicial:", antes["calendario"])

aceptar_todo(graph, thread_config_1, pendiente)
mostrar_cambios(antes, snapshot(store))
```

🔍 **Qué ha pasado.** Verás dos interrupciones (`schedule_meeting`, `write_email`) aceptadas y al final «✅ Ningún perfil ha cambiado.». Un modelo real puede pedir más o menos revisiones; `aceptar_todo` tiene un tope de 10.

### 4.3 Editar: el LLM generaliza

🎓 **Teoría.** Se edita la reunión de 45 a 30 minutos (cambiando también la hora de inicio) y se continúa. Al llegar a `write_email`, la memoria de calendario **se ha modificado**: ahora se prefieren 30 minutos sobre duraciones más largas como 45. El modelo miró la edición e intentó **generalizar** los cambios a reglas de preferencia. También notó que cambió el título y anotó actualizar la línea de asunto. Luego se acorta el correo editándolo: la memoria de respuesta recibe un punto nuevo, generalizando lo hecho (en el vídeo: al agendar, proponer una hora concreta y pedir confirmación en lugar de ofrecer varias).

Es un poco un arte: se trata de hacer *prompting* al LLM para que actualice el perfil, pero es totalmente transparente y se puede modificar el prompt.

💻 **Código** — `notebooks/memory.ipynb` (celdas 26–32)

```python
"""Lección 4.3 · Editar la reunión y el correo: la memoria cambia, y es compartida entre hilos."""
checkpointer = InMemorySaver()
store = InMemoryStore()
graph = overall_workflow.compile(checkpointer=checkpointer, store=store)
thread_config_2 = {"configurable": {"thread_id": str(uuid.uuid4())}}

pendiente = avanzar(graph, {"email_input": email_input_respond}, thread_config_2)
antes = snapshot(store)
print("Perfil de calendario antes:", antes["calendario"])

# El usuario edita schedule_meeting (45 → 30 minutos)
pendiente = responder(graph, thread_config_2, "edit", {"args": edited_schedule_args})
despues_reunion = snapshot(store)
mostrar_cambios(antes, despues_reunion)

# El usuario edita write_email
responder(graph, thread_config_2, "edit", {"args": edited_email_args})
mostrar_cambios(despues_reunion, snapshot(store))

# Un hilo NUEVO con el mismo store: la memoria aprendida está disponible
thread_config_3 = {"configurable": {"thread_id": str(uuid.uuid4())}}
avanzar(graph, {"email_input": email_input_respond}, thread_config_3)
print("Perfil de calendario en el hilo nuevo:", leer_perfil(store, NS_CALENDARIO))
```

🔍 **Qué ha pasado.** Tras la primera edición cambia el perfil de **calendario**; tras la segunda, el de **respuesta**. Las líneas nuevas las redacta el modelo (con un modelo real, se parecerán a las del vídeo pero no serán idénticas). En el hilo nuevo (otro `thread_id`, mismo `store`) el perfil de calendario ya incluye lo aprendido: **esa es la diferencia entre memoria de hilo y memoria entre hilos**. El historial de mensajes del hilo 2 mantiene la coherencia de las llamadas editadas (Módulo 4, Lección 3.2).

⚠️ Que el nuevo hilo *use* esa memoria al proponer la reunión depende del modelo; aquí solo se comprueba que el perfil está disponible, que es lo que entra en el *system prompt* de `llm_call`.

### 4.4 Feedback e ignorar

🎓 **Teoría.** Con feedback en lenguaje natural sobre la reunión («30 minutos en lugar de 45, y prefiero reuniones por la tarde, después de las 14:00») se actualiza el perfil de **calendario**; con feedback sobre el correo («más corto y menos formal, termina con una frase de que tengo ganas de la reunión») se actualiza el de **respuesta**. Ignorar un borrador actualiza el de **triaje**.

💻 **Código** — `notebooks/memory.ipynb` (celdas 33–40)

```python
"""Lección 4.4 · Feedback (calendario y respuesta) e ignorar (triaje)."""
# --- Feedback ---
checkpointer = InMemorySaver()
store = InMemoryStore()
graph = overall_workflow.compile(checkpointer=checkpointer, store=store)
thread_config_5 = {"configurable": {"thread_id": str(uuid.uuid4())}}

avanzar(graph, {"email_input": email_input_respond}, thread_config_5)
antes = snapshot(store)
pendiente = responder(
    graph, thread_config_5, "response",
    "Agéndala a 30 minutos en lugar de 45, y prefiero reuniones por la tarde, después de las 14:00.",
)
despues_1 = snapshot(store)
mostrar_cambios(antes, despues_1)                      # cambia el perfil de calendario
pendiente = responder(graph, thread_config_5, "accept") if pendiente else None
if pendiente:
    pendiente = responder(
        graph, thread_config_5, "response",
        "Más corto y menos formal. Termina con una frase de que tengo ganas de la reunión.",
    )
    mostrar_cambios(despues_1, snapshot(store))   # cambia el perfil de respuesta
aceptar_todo(graph, thread_config_5, pendiente)

# --- Ignorar un borrador ---
checkpointer = InMemorySaver()
store = InMemoryStore()
graph = overall_workflow.compile(checkpointer=checkpointer, store=store)
thread_config_6 = {"configurable": {"thread_id": str(uuid.uuid4())}}

avanzar(graph, {"email_input": email_input_respond}, thread_config_6)
antes = snapshot(store)
responder(graph, thread_config_6, "ignore")
mostrar_cambios(antes, snapshot(store))        # cambia el perfil de triaje
```

### 4.5 Aviso del router, Studio y LangSmith

🎓 **Teoría (aviso).** En el manejador de triaje, si el usuario **ignora** un aviso, o decide **responder**, también se actualiza el perfil de triaje.

💻 **Código** — *añadido de esta guía; mismas llamadas que la demo `notificar` del ejemplo*

```python
"""Lección 4.5 · Aviso del router: ignorar o responder también enseña al triaje."""
checkpointer = InMemorySaver()
store = InMemoryStore()
graph = overall_workflow.compile(checkpointer=checkpointer, store=store)
thread_config_7 = {"configurable": {"thread_id": str(uuid.uuid4())}}

avanzar(graph, {"email_input": email_input_notify}, thread_config_7)     # → interrupción del aviso (notify)
antes = snapshot(store)
responder(graph, thread_config_7, "ignore")
mostrar_cambios(antes, snapshot(store))
```

🎓 **Teoría (Studio y LangSmith).** El vídeo muestra además cómo verlo con las herramientas:

| Dónde | Qué se ve |
|---|---|
| **Studio** → grafo `email_assistant_hitl_memory` → pestaña **Memory** | El contenido del store del despliegue local. Las memorias ya existen aunque no haya habido feedback (se inicializan al ejecutar). Tras editar en Agent Inbox, la fecha de actualización del perfil cambia y su texto incluye el punto nuevo |
| **LangSmith** (traza de la ejecución) | La llamada de actualización de memoria: el esquema `UserPreferences`, el prompt de memoria con las instrucciones y el refuerzo, y el **perfil actualizado con su justificación** (en el vídeo: «el usuario editó la respuesta… para que fuera más concisa y amistosa…») |
| **Agent Inbox** | El hilo interrumpido; al editar o aceptar se crea el `Command(resume=…)` que se envía de vuelta (Módulo 4) |

> **Sugerencia (no del curso, sin probar con Studio ni Agent Inbox): usar el ejemplo final como grafo.** En una carpeta de trabajo, un `langgraph.json` que apunte a la variable `email_assistant` del ejemplo (está a nivel de módulo y **sin** *checkpointer* ni *store*, como pide la plataforma, que los suministra):
>
> ```json
> {
>   "dependencies": ["."],
>   "graphs": { "email_assistant_hitl_memory": "./05-Modulo-5-Ejemplo-Final.py:email_assistant" },
>   "env": "../../.env"
> }
> ```
>
> `env` es relativo a este archivo: `../../.env` es el `.env` compartido de `LangChainAcademy`. Ajusta los `..` si mueves la carpeta. Luego `langgraph dev`; en Studio, la pestaña *Memory*. Lo comprobado con el servidor real está en las notas de validación del informe final.

⚠️ Como en el Módulo 4, la carpeta `.langgraph_api` se crea en el proyecto desde el que ejecutas `langgraph dev`; no la subas a ningún repositorio.

### 📌 Conceptos de la Lección 4

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Aceptar no aprende | Sin feedback no hay formación de memoria | `mostrar_cambios` → «Ningún perfil ha cambiado» |
| Editar generaliza | El LLM convierte una edición en regla de preferencia | `update_memory` con inicial + editado |
| Memoria entre hilos | Otro `thread_id`, mismo `store` | `leer_perfil(store, ns)` |
| Ignorar → triaje | Un borrador ignorado enseña qué no responder | `update_memory(store, NS_TRIAGE, …)` |
| Studio → *Memory* | Ver el store del despliegue local | `langgraph dev` |
| LangSmith | Ver el prompt, el perfil nuevo y la justificación | Traza de `UserPreferences` |

---

## Lección 5 · Más allá, y lo que falta

**Objetivo:** conocer los límites de este diseño simple y qué hay después.

### 5.1 Límites de la memoria «una cadena que se sobrescribe»

🎓 **Teoría.** El esquema de memoria es lo más simple posible, solo para introducir los conceptos: **una cadena que siempre se sobrescribe**. Una pregunta frecuente es si la memoria «explotará» con el tiempo al aprender más y más sobre el usuario. La respuesta es que **puede**. Opciones que menciona el vídeo:

| Opción | Idea |
|---|---|
| **Búsqueda semántica** sobre una colección de memorias | El store de LangGraph se puede configurar para distintas modalidades de búsqueda; la semántica busca en un gran conjunto de memorias por similitud, en vez de leer todo |
| Esquemas más ricos (colecciones, no una cadena) | Varias memorias pequeñas en lugar de un perfil que se reescribe |
| **LangMem** | Biblioteca con primitivas de gestión de memoria |

📘 **Ampliación oficial.** LangMem (<https://langchain-ai.github.io/langmem/>) ayuda a los agentes a aprender de sus interacciones y mantener memoria a largo plazo: extrae datos de las conversaciones, refina el comportamiento con optimización de prompts y se integra con el store de LangGraph; puede gestionar la memoria «en el camino caliente» (con herramientas durante la conversación) o con un gestor en segundo plano. La configuración concreta de la búsqueda semántica del store está en la documentación de *stores* de LangGraph (<https://docs.langchain.com/oss/python/langgraph/stores>); **no se ha probado** aquí.

### 5.2 Gmail real y despliegue alojado

🎓 **Teoría.** La última parte del vídeo enseña cómo conectar el asistente a un Gmail real (credenciales OAuth, `run_ingest`), desplegarlo en LangSmith (con `GMAIL_SECRET` y `GMAIL_TOKEN`), automatizar la ingesta con un *cron* (`setup_cron`, por defecto cada 10 minutos) y ver los hilos en Agent Inbox. En un despliegue alojado, **Postgres** gestiona tanto el store (las memorias) como los hilos. Todo eso se trabaja en la [Lección de Gmail del Módulo 6](../06-Modulo-6-Despliegue/06-Modulo-6-Despliegue-ESTUDIO.md).

### 5.3 Cierre del curso

🎓 **Teoría.** El vídeo termina con un repaso de todo el curso: fundamentos de LangGraph (nodos, aristas, persistencia, agentes frente a *workflows*, interrupciones, despliegue); construir el agente; probarlo con LangSmith (API *Evaluate* y pytest, pruebas unitarias y evaluaciones de extremo a extremo con un LLM como juez); *human in the loop* con Agent Inbox; y la memoria para aprender del feedback. La arquitectura se puede aplicar a otros agentes ambientales con otros disparadores sustituyendo el conjunto de herramientas: por eso existe la carpeta `tools` con las herramientas simuladas y las de Gmail.

---

## Resumen del Módulo 5

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Un store en memoria | `store = InMemoryStore()` |
| Que los nodos lo reciban | `graph.compile(checkpointer=…, store=store)` y `def nodo(state, store: BaseStore)` |
| Guardar / leer una memoria | `store.put(ns, clave, {"campo": valor})` · `store.get(ns, clave).value` |
| Listar un espacio | `store.search(ns)` |
| Inicializar un perfil | `get_memory(store, ns, defecto)` |
| Actualizar un perfil con el LLM | `update_memory(store, ns, mensajes)` |
| Salida estructurada de la actualización | `llm.with_structured_output(UserPreferences)` |
| Reforzar las reglas | Añadir `MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT` al final del mensaje |
| Qué perfil toca cada respuesta | edit/response → respuesta o calendario · ignore → triaje · accept → ninguno |
| Ver el store en local | Studio → pestaña *Memory* (`langgraph dev`) |
| Ver el razonamiento de una actualización | Traza en LangSmith |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| `ValueError: dictionary update sequence…` al guardar un perfil | `put` exige un diccionario: guarda `{"preferencias": texto}` (el código del curso pasa la cadena) |
| `ModuleNotFoundError: email_assistant` | El notebook importa prompts y esquemas del repositorio. Aquí se cargan desde el ejemplo final |
| La memoria no cambia | Probablemente aceptaste todo: solo editar, ignorar o responder forman memoria |
| El store aparece vacío antes de ejecutar | Se inicializa la primera vez que se ejecuta el router o el nodo LLM (`get_memory`) |
| Se pierde todo al reiniciar | `InMemoryStore` no persiste; con `langgraph dev` se guarda en local; en producción, Postgres |
| El perfil actualizado pierde información | El LLM puede reescribir de más: refuerzo al final del prompt, `temperature=0.0` y revisar el prompt |
| El perfil crece sin control | Diseño de una sola cadena que se sobrescribe: considera búsqueda semántica o LangMem |
| Coste inesperado | Cada feedback es una llamada extra; `ignore` envía todo el historial |
| Pasar `checkpointer`/`store` a un grafo desplegado | En `langgraph dev` y en la plataforma los pone la plataforma (Módulo 6) |
| `LangGraphDeprecatedSinceV05: input is deprecated` | Usa `input_schema=` en vez de `input=` |

### ✅ Lista de comprobación

- [ ] He visto el vídeo «Memory» (y la introducción del módulo, que no tiene transcripción)
- [ ] Sé la diferencia entre memoria de hilo (checkpointer) y entre hilos (store)
- [ ] Sé usar `put`, `get` y `search` con espacios de nombres, y por qué el valor es un diccionario
- [ ] Entiendo los tres perfiles y quién lee cada uno
- [ ] Entiendo `update_memory`: prompt, refuerzo y salida estructurada
- [ ] Sé qué respuesta del usuario actualiza qué perfil, y que aceptar no actualiza ninguno
- [ ] He comprobado que la memoria es compartida entre hilos
- [ ] He ejecutado el [ejemplo final](#ejemplo-final-integrador-del-módulo-5) (`python 05-Modulo-5-Ejemplo-Final.py`)
- [ ] (Opcional) He visto la pestaña *Memory* de Studio y la traza de la actualización en LangSmith

---

## Ejemplo final integrador del Módulo 5

Archivo: [`05-Modulo-5-Ejemplo-Final.py`](05-Modulo-5-Ejemplo-Final.py). Es el asistente del Módulo 4 con memoria a largo plazo, **autocontenido** (incluye los prompts, las utilidades y las herramientas del paquete `email_assistant` del repositorio, traducidos). Las «respuestas del usuario» las simula el propio programa, así que no necesitas Agent Inbox para ejecutarlo.

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| `MODELO`, `obtener_modelo()` | 2.3 | `init_chat_model` creado de forma perezosa |
| `MEMORY_UPDATE_INSTRUCTIONS` (+ refuerzo) | 2.3 | Prompt de actualización de memoria |
| `NS_*`, `CLAVE_PERFIL`, `CAMPO_TEXTO`, `leer_perfil`, `get_memory` | 1.3, 2.2 | Espacios de nombres; leer o inicializar un perfil |
| `UserPreferences`, `update_memory` | 2.3 | Salida estructurada; reescribir un perfil |
| `_MEM_EDICION`, `_MEM_IGNORAR`, `_MEM_FEEDBACK` | 3.3 | Qué perfil enseña cada respuesta |
| `triage_router`, `triage_interrupt_handler` | 3.1 | Leer el perfil de triaje; aprender del aviso |
| `llm_call`, `interrupt_handler` | 3.2, 3.3 | Leer calendario y respuesta; actualizar tras el feedback |
| `overall_workflow`, `email_assistant`, `nuevo_entorno` | 1.4, 3.4 | Compilar con checkpointer + store, o sin ellos para `langgraph dev` |
| `snapshot`, `mostrar_cambios`, `demo_*` | 4.1–4.5 | Comparar perfiles antes y después |

### Código completo

```python
"""
EJEMPLO FINAL DEL MÓDULO 5 · Asistente de correo con memoria a largo plazo
==========================================================================

Un único programa autocontenido que reúne TODO lo explicado en el Módulo 5 de «Project: Ambient
Agents with LangGraph». Parte del asistente con «human in the loop» del Módulo 4 y le añade MEMORIA
A LARGO PLAZO: tres perfiles de preferencias (triaje, respuesta y calendario) guardados como texto en
el ``store`` de LangGraph y actualizados por un LLM a partir del feedback humano (editar, ignorar o
responder). Aceptar una llamada NO modifica la memoria. El paquete ``email_assistant`` del
repositorio tampoco hace falta: sus prompts y utilidades están traducidos.

    Lección 1 · Memoria de hilo frente a memoria entre hilos (``demo_store``)
        ``InMemoryStore``            ``put`` / ``get`` / ``search`` con espacios de nombres (tuplas).
        ``nuevo_entorno``            Compilar con ``checkpointer`` (hilo) y ``store`` (entre hilos).
    Lección 2 · Los tres perfiles y cómo se actualizan
        ``get_memory``               Lee el perfil del store o lo inicializa con el valor por defecto.
        ``UserPreferences``          Salida estructurada: razonamiento + perfil actualizado.
        ``update_memory``            Un LLM reescribe el perfil a partir de los mensajes de feedback.
    Lección 3 · Qué cambia en los nodos
        ``triage_router`` / ``llm_call``  Leen los perfiles del store en vez de los valores fijos.
        ``triage_interrupt_handler`` / ``interrupt_handler``  Actualizan la memoria tras editar/ignorar/responder.
    Lección 4 · Verlo funcionar
        ``demo_*``                   Aceptar (sin cambios), editar, feedback, ignorar, notificar (y memoria compartida entre hilos).
        ``email_assistant``          Grafo sin checkpointer ni store (los pone la plataforma en ``langgraph dev``).

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY``. Opcional: ``LANGSMITH_*``.
* Paquetes: langchain, langchain-openai, langgraph, python-dotenv, pydantic (ver ``requirements.txt``).
* Todas las demos (salvo ``store``) llaman al modelo. Las «respuestas del usuario» las simula el propio
  programa (no hace falta Agent Inbox para ejecutarlo).

Cambiar de modelo
-----------------
El modelo se define en UNA línea (``MODELO``). El curso usa ``openai:gpt-4.1``. Alternativa DeepSeek
(requiere ``pip install langchain-deepseek`` y ``DEEPSEEK_API_KEY``)::

    init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)

Límites: este módulo depende de ``tool_choice="required"`` y de ``with_structured_output`` (router y
actualización de memoria); con DeepSeek pueden comportarse distinto y no se ha probado.

Uso
---
    python 05-Modulo-5-Ejemplo-Final.py                    # todas las demos
    python 05-Modulo-5-Ejemplo-Final.py editar ignorar     # solo esas demos
    # demos: store | aceptar | editar | feedback | ignorar | notificar
"""

import sys
import uuid
from datetime import datetime
from functools import lru_cache
from typing import Any, Callable, Dict, List, Literal, Optional, Tuple

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.store.base import BaseStore
from langgraph.store.memory import InMemoryStore
from langgraph.types import Command, interrupt
from pydantic import BaseModel, Field
from typing_extensions import TypedDict

load_dotenv()  # OPENAI_API_KEY, LANGSMITH_*… (busca el .env hacia arriba desde este archivo)

# En Windows la consola puede no admitir los emojis que imprime el router: forzamos UTF-8.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


# =============================================================================
# 0. CONFIGURACIÓN DEL MODELO (una sola línea que cambiar)
# =============================================================================
MODELO = "openai:gpt-4.1"   # el del curso; alternativa: "deepseek:deepseek-chat" (ver cabecera)


@lru_cache(maxsize=1)
def obtener_modelo():
    """Crea (una sola vez) el modelo de chat del curso.

    Se crea de forma perezosa para poder importar este archivo (por ejemplo desde
    ``langgraph dev``) sin que haga falta una clave de API hasta la primera llamada.

    Returns:
        Un modelo de chat de LangChain con temperatura 0.
    """
    return init_chat_model(MODELO, temperature=0.0)


# =============================================================================
# 1. PROMPTS (traducidos del repositorio; las llaves {…} se rellenan con .format)
# =============================================================================
TRIAGE_SYSTEM_PROMPT = """
< Rol >
Tu rol es hacer el triaje de los correos entrantes según las instrucciones y la información de contexto de abajo.
</ Rol >

< Contexto >
{background}
</ Contexto >

< Instrucciones >
Clasifica cada correo en una de estas tres categorías:
1. IGNORE - Correos que no merece la pena responder ni seguir
2. NOTIFY - Información importante que merece un aviso pero no requiere respuesta
3. RESPOND - Correos que necesitan una respuesta directa
Clasifica el correo de abajo en una de estas categorías.
</ Instrucciones >

< Reglas >
{triage_instructions}
</ Reglas >
"""

TRIAGE_USER_PROMPT = """
Determina cómo gestionar el siguiente hilo de correo:

De: {author}
Para: {to}
Asunto: {subject}
{email_thread}"""

AGENT_TOOLS_PROMPT = """
1. write_email(to, subject, content) - Envía correos a los destinatarios indicados
2. schedule_meeting(attendees, subject, duration_minutes, preferred_day, start_time) - Agenda reuniones en el calendario; preferred_day es un objeto datetime
3. check_calendar_availability(day) - Consulta los huecos libres de un día
4. Done - El correo ya se ha enviado
"""

AGENT_SYSTEM_PROMPT = """
< Rol >
Eres un asistente ejecutivo de primer nivel que quiere que su jefe rinda lo mejor posible.
</ Rol >

< Herramientas >
Tienes acceso a las siguientes herramientas para gestionar las comunicaciones y la agenda:
{tools_prompt}
</ Herramientas >

< Instrucciones >
Al gestionar correos, sigue estos pasos:
1. Analiza con cuidado el contenido y la finalidad del correo
2. IMPORTANTE --- llama siempre a una herramienta y a una sola cada vez hasta completar la tarea:
3. Para responder al correo, redacta la respuesta con la herramienta write_email
4. Para peticiones de reunión, usa la herramienta check_calendar_availability para encontrar huecos libres
5. Para agendar una reunión, usa la herramienta schedule_meeting con un objeto datetime en preferred_day
   - La fecha de hoy es {today}: úsala para agendar con exactitud
6. Si has agendado una reunión, redacta una respuesta breve con la herramienta write_email
7. Tras usar la herramienta write_email, la tarea está completa
8. Si ya has enviado el correo, usa la herramienta Done para indicar que la tarea ha terminado
Escribe siempre en español de España.
</ Instrucciones >

< Contexto >
{background}
</ Contexto >

< Preferencias de respuesta >
{response_preferences}
</ Preferencias de respuesta >

< Preferencias de calendario >
{cal_preferences}
</ Preferencias de calendario >
"""

DEFAULT_BACKGROUND = "Soy Lance, ingeniero de software en LangChain."

DEFAULT_RESPONSE_PREFERENCES = """
Usa un lenguaje profesional y conciso. Si el correo menciona una fecha límite, reconócela y haz referencia a ella de forma explícita en tu respuesta.

Al responder a preguntas técnicas que requieren investigación:
- Indica con claridad si vas a investigar tú o a quién vas a preguntar
- Da un plazo estimado para cuando tendrás más información o terminarás la tarea

Al responder a invitaciones a eventos o conferencias:
- Reconoce siempre las fechas límite mencionadas (sobre todo las de inscripción)
- Si se mencionan talleres o temas concretos, pide más detalles sobre ellos
- Si se mencionan descuentos (de grupo o por inscripción anticipada), pide información sobre ellos de forma explícita

Al responder a peticiones de colaboración o relacionadas con proyectos:
- Reconoce el trabajo o los materiales ya mencionados (borradores, diapositivas, documentos, etc.)
- Menciona de forma explícita que los revisarás antes o durante la reunión
- Al agendar reuniones, indica con claridad el día, la fecha y la hora propuestos

Al responder a peticiones de agendar reuniones:
- Si se proponen horas, comprueba la disponibilidad de todas las franjas mencionadas y comprométete con una de ellas agendando la reunión. O di que no puedes en la hora propuesta.
- Si no se proponen horas, consulta tu calendario y propón varias opciones en lugar de elegir solo una.
- Menciona la duración de la reunión en tu respuesta para confirmar que la has anotado bien.
- Haz referencia a la finalidad de la reunión en tu respuesta.
"""

DEFAULT_CAL_PREFERENCES = "Se prefieren reuniones de 30 minutos, aunque también valen las de 15."

DEFAULT_TRIAGE_INSTRUCTIONS = """
Correos que no merece la pena responder:
- Boletines de marketing y correos promocionales
- Spam o correos sospechosos
- Copias (CC) en hilos informativos sin preguntas directas

Hay otras cosas que conviene conocer pero que no requieren respuesta por correo. Para ellas debes avisar (con la respuesta `notify`). Ejemplos:
- Un compañero de baja por enfermedad o de vacaciones
- Notificaciones del sistema de compilación o de despliegues
- Actualizaciones de estado de proyectos sin acciones pendientes
- Anuncios importantes de la empresa
- Correos informativos con datos relevantes para los proyectos en curso
- Recordatorios de plazos del departamento de RR. HH.
- Avisos de estado o renovación de suscripciones
- Notificaciones de GitHub

Correos que merece la pena responder:
- Preguntas directas de compañeros que requieren tu experiencia
- Peticiones de reunión que requieren confirmación
- Informes de errores críticos relacionados con los proyectos del equipo
- Peticiones de la dirección que requieren acuse de recibo
- Consultas de clientes sobre el estado o las funcionalidades de un proyecto
- Preguntas técnicas sobre documentación, código o APIs (sobre todo sobre endpoints o funcionalidades que faltan)
- Recordatorios personales relacionados con la familia (esposa / hija)
- Recordatorios personales de autocuidado (citas médicas, etc.)
"""


# =============================================================================
# 2. UTILIDADES DE CORREO (equivalentes a email_assistant.utils del repositorio)
# =============================================================================
def parse_email(email_input: Dict[str, str]) -> Tuple[str, str, str, str]:
    """Extrae los cuatro campos de un correo.

    Args:
        email_input: Diccionario con ``author``, ``to``, ``subject`` y ``email_thread``.

    Returns:
        Tupla ``(author, to, subject, email_thread)``.
    """
    return email_input["author"], email_input["to"], email_input["subject"], email_input["email_thread"]


def format_email_markdown(subject: str, author: str, to: str, email_thread: str) -> str:
    """Da formato Markdown a un correo para mostrarlo o pasárselo al agente.

    Args:
        subject: Asunto.
        author: Remitente.
        to: Destinatario.
        email_thread: Contenido del hilo.

    Returns:
        El correo formateado.
    """
    return f"\n\n**Asunto**: {subject}\n**De**: {author}\n**Para**: {to}\n\n{email_thread}\n\n---\n"



# =============================================================================
# 3. PROMPTS DE ACTUALIZACIÓN DE MEMORIA (Lección 2; traducidos del repositorio)
# =============================================================================
# Las etiquetas XML (<memory_profile>, <user_messages>, <updated_profile>) se mantienen como en el original:
# son delimitadores del prompt, no texto para el usuario.
MEMORY_UPDATE_INSTRUCTIONS = """
# Rol y objetivo
Eres el gestor de perfiles de memoria de un asistente de correo. Actualizas de forma selectiva las preferencias del usuario a partir de los mensajes de feedback de las interacciones «human in the loop» con el asistente.

# Instrucciones
- NUNCA sobrescribas el perfil de memoria entero
- Haz SOLO adiciones puntuales de información nueva
- Actualiza SOLO los datos concretos que el feedback contradiga directamente
- CONSERVA toda la demás información del perfil
- Da al perfil el mismo estilo de formato que el original
- Genera el perfil como una cadena de texto

# Pasos de razonamiento
1. Analiza la estructura y el contenido del perfil de memoria actual
2. Revisa los mensajes de feedback de las interacciones «human in the loop»
3. Extrae de ellos las preferencias relevantes del usuario (ediciones de correos o invitaciones, feedback explícito sobre el asistente, decisiones de ignorar ciertos correos)
4. Compara la información nueva con el perfil existente
5. Identifica solo los datos concretos que haya que añadir o actualizar
6. Conserva toda la demás información existente
7. Devuelve el perfil completo actualizado

# Ejemplo
<memory_profile>
RESPONDER:
- esposa
- preguntas concretas
- avisos de administración de sistemas
NOTIFICAR:
- invitaciones a reuniones
IGNORAR:
- correos de marketing
- anuncios para toda la empresa
- mensajes dirigidos a otros equipos
</memory_profile>

<user_messages>
"El asistente no debería haber respondido a ese aviso de administración de sistemas."
</user_messages>

<updated_profile>
RESPONDER:
- esposa
- preguntas concretas
NOTIFICAR:
- invitaciones a reuniones
- avisos de administración de sistemas
IGNORAR:
- correos de marketing
- anuncios para toda la empresa
- mensajes dirigidos a otros equipos
</updated_profile>

# Procesa el perfil actual de {namespace}
<memory_profile>
{current_profile}
</memory_profile>

Piensa paso a paso qué feedback concreto se da y qué información concreta hay que añadir o actualizar en el perfil, conservando todo lo demás.

Piensa con cuidado y actualiza el perfil de memoria a partir de estos mensajes del usuario:"""

MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT = """
Recuerda:
- NUNCA sobrescribas el perfil de memoria entero
- Haz SOLO adiciones puntuales de información nueva
- Actualiza SOLO los datos concretos que el feedback contradiga directamente
- CONSERVA toda la demás información del perfil
- Da al perfil el mismo estilo de formato que el original
- Genera el perfil como una cadena de texto
"""


# =============================================================================
# 4. PROMPTS DEL AGENTE CON «HUMAN IN THE LOOP» Y MEMORIA (traducidos del repositorio)
# =============================================================================
HITL_MEMORY_TOOLS_PROMPT = """
1. write_email(to, subject, content) - Envía correos a los destinatarios indicados
2. schedule_meeting(attendees, subject, duration_minutes, preferred_day, start_time) - Agenda reuniones en el calendario; preferred_day es un objeto datetime
3. check_calendar_availability(day) - Consulta los huecos libres de un día
4. Question(content) - Hace al usuario cualquier pregunta de seguimiento
5. Done - El correo ya se ha enviado
"""

AGENT_SYSTEM_PROMPT_HITL_MEMORY = """
< Rol >
Eres un asistente ejecutivo de primer nivel que quiere que su jefe rinda lo mejor posible.
</ Rol >

< Herramientas >
Tienes acceso a las siguientes herramientas para gestionar las comunicaciones y la agenda:
{tools_prompt}
</ Herramientas >

< Instrucciones >
Al gestionar correos, sigue estos pasos:
1. Analiza con cuidado el contenido y la finalidad del correo
2. IMPORTANTE --- llama siempre a una herramienta y a una sola cada vez hasta completar la tarea:
3. Si el correo entrante hace al usuario una pregunta directa y no tienes contexto para responderla, usa la herramienta Question para preguntarle al usuario
4. Para responder al correo, redacta la respuesta con la herramienta write_email
5. Para peticiones de reunión, usa la herramienta check_calendar_availability para encontrar huecos libres
6. Para agendar una reunión, usa la herramienta schedule_meeting con un objeto datetime en preferred_day
   - La fecha de hoy es {today}: úsala para agendar con exactitud
7. Si has agendado una reunión, redacta una respuesta breve con la herramienta write_email
8. Tras usar la herramienta write_email, la tarea está completa
9. Si ya has enviado el correo, usa la herramienta Done para indicar que la tarea ha terminado
Escribe siempre en español de España.
</ Instrucciones >

< Contexto >
{background}
</ Contexto >

< Preferencias de respuesta >
{response_preferences}
</ Preferencias de respuesta >

< Preferencias de calendario >
{cal_preferences}
</ Preferencias de calendario >
"""


# =============================================================================
# 5. HERRAMIENTAS SIMULADAS (las del Módulo 4, con Question)
# =============================================================================
_DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
_MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
          "septiembre", "octubre", "noviembre", "diciembre"]


@tool
def write_email(to: str, subject: str, content: str) -> str:
    """Redacta y envía un correo electrónico.

    Args:
        to: Dirección del destinatario.
        subject: Asunto del correo.
        content: Cuerpo del correo.

    Returns:
        Un texto de confirmación (simulado: no se envía nada de verdad).
    """
    return f"Correo enviado a {to} con asunto «{subject}» y contenido: {content}"


@tool
def schedule_meeting(
    attendees: List[str], subject: str, duration_minutes: int, preferred_day: datetime, start_time: int
) -> str:
    """Agenda una reunión en el calendario.

    Args:
        attendees: Correos de los asistentes.
        subject: Título de la reunión.
        duration_minutes: Duración en minutos.
        preferred_day: Día preferido (fecha).
        start_time: Hora de inicio (0-23).

    Returns:
        Un texto de confirmación (simulado: no se toca ningún calendario).
    """
    fecha = f"{_DIAS[preferred_day.weekday()]}, {preferred_day.day} de {_MESES[preferred_day.month - 1]} de {preferred_day.year}"
    return (f"Reunión «{subject}» agendada el {fecha} a las {start_time}:00 durante {duration_minutes} minutos "
            f"con {len(attendees)} asistentes")


@tool
def check_calendar_availability(day: str) -> str:
    """Consulta la disponibilidad del calendario para un día.

    Args:
        day: Día a consultar (por ejemplo, ``2026-11-03``).

    Returns:
        Los huecos libres (simulados).
    """
    return f"Huecos libres el {day}: 9:00, 14:00, 16:00"


@tool
class Question(BaseModel):
    """Pregunta para el usuario."""  # ¡Nueva! El agente pregunta en vez de adivinar.

    content: str


@tool
class Done(BaseModel):
    """El correo ya se ha enviado."""

    done: bool


TOOLS = [write_email, schedule_meeting, check_calendar_availability, Question, Done]
TOOLS_BY_NAME = {t.name: t for t in TOOLS}

# Herramientas sensibles: antes de ejecutarlas se pide la opinión del humano. Las demás se ejecutan sin interrumpir.
HITL_TOOLS = ["write_email", "schedule_meeting", "Question"]


# =============================================================================
# 6. ESTADO Y ESQUEMA DEL ROUTER (igual que en el Módulo 2)
# =============================================================================
class RouterSchema(BaseModel):
    """Analiza el correo sin leer y enrútalo según su contenido."""

    reasoning: str = Field(description="Razonamiento paso a paso detrás de la clasificación.")
    classification: Literal["ignore", "respond", "notify"] = Field(
        description="La clasificación del correo: 'ignore' para correos irrelevantes, "
        "'notify' para información importante que no necesita respuesta, "
        "'respond' para correos que necesitan una respuesta."
    )


class StateInput(TypedDict):
    """Entrada del grafo: solo el correo."""

    email_input: dict


class State(MessagesState):
    """``MessagesState`` ampliado con el correo y la decisión de triaje."""

    email_input: dict
    classification_decision: Literal["ignore", "respond", "notify"]


# =============================================================================
# 7. PETICIÓN DE INTERRUPCIÓN Y FORMATO PARA AGENT INBOX (Módulo 4, Lección 1)
# =============================================================================
def format_for_display(tool_call: Dict[str, Any]) -> str:
    """Da formato Markdown a una llamada a herramienta para mostrarla en Agent Inbox.

    Args:
        tool_call: La llamada a herramienta (``name`` y ``args``).

    Returns:
        Texto Markdown con la llamada.
    """
    args = tool_call["args"]
    if tool_call["name"] == "write_email":
        return f"""# Borrador de correo

**Para**: {args.get("to")}
**Asunto**: {args.get("subject")}

{args.get("content")}
"""
    if tool_call["name"] == "schedule_meeting":
        return f"""# Invitación de calendario

**Reunión**: {args.get("subject")}
**Asistentes**: {', '.join(args.get("attendees") or [])}
**Duración**: {args.get("duration_minutes")} minutos
**Día**: {args.get("preferred_day")}
"""
    if tool_call["name"] == "Question":
        return f"""# Pregunta para el usuario

{args.get("content")}
"""
    return f"# Llamada a herramienta: {tool_call['name']}\n\nArgumentos:\n{args}\n"


def crear_peticion(action: str, args: dict, description: str, ignore: bool, respond: bool, edit: bool, accept: bool) -> dict:
    """Construye la carga útil que se pasa a ``interrupt`` y que Agent Inbox sabe pintar.

    Args:
        action: Título de la tarjeta (nombre de la herramienta o texto libre).
        args: Argumentos de la acción; la bandeja los muestra y, si ``edit``, permite cambiarlos.
        description: Texto detallado (admite Markdown): aquí va el correo.
        ignore: Permite «ignorar».
        respond: Permite «responder» con feedback en lenguaje natural.
        edit: Permite «editar» los argumentos.
        accept: Permite «aceptar» tal cual.

    Returns:
        Diccionario con ``action_request``, ``config`` y ``description``.
    """
    return {
        "action_request": {"action": action, "args": args},
        "config": {"allow_ignore": ignore, "allow_respond": respond, "allow_edit": edit, "allow_accept": accept},
        "description": description,
    }



# =============================================================================
# 8. MEMORIA: STORE, PERFILES Y ACTUALIZACIÓN (Lecciones 1 y 2)
# =============================================================================
# Espacios de nombres (tuplas) de los tres perfiles. Todos usan la misma clave dentro de su espacio.
NS_TRIAGE = ("email_assistant", "triage_preferences")
NS_RESPUESTA = ("email_assistant", "response_preferences")
NS_CALENDARIO = ("email_assistant", "cal_preferences")
CLAVE_PERFIL = "user_preferences"

# El store guarda DICCIONARIOS (el valor de ``put`` debe ser un ``dict``): cada perfil de texto se guarda
# dentro de un diccionario con esta clave. (El código del curso pasa la cadena directamente; con la
# versión actual de LangGraph ``put`` falla con una cadena.)
CAMPO_TEXTO = "preferencias"


class UserPreferences(BaseModel):
    """Preferencias del usuario actualizadas a partir de su feedback."""

    chain_of_thought: str = Field(description="Razonamiento sobre qué preferencias del usuario hay que añadir o actualizar, si procede")
    user_preferences: str = Field(description="Preferencias del usuario actualizadas")


def leer_perfil(store: BaseStore, namespace: Tuple[str, ...]) -> Optional[str]:
    """Lee un perfil del store SIN inicializarlo.

    Args:
        store: Instancia de ``BaseStore`` de LangGraph.
        namespace: Espacio de nombres del perfil, p. ej. ``("email_assistant", "triage_preferences")``.

    Returns:
        El texto del perfil, o ``None`` si todavía no existe.
    """
    elemento = store.get(namespace, CLAVE_PERFIL)
    return elemento.value[CAMPO_TEXTO] if elemento else None


def get_memory(store: BaseStore, namespace: Tuple[str, ...], default_content: str) -> str:
    """Devuelve el perfil del store o, si no existe, lo inicializa con el contenido por defecto.

    Args:
        store: Instancia de ``BaseStore`` de LangGraph donde buscar la memoria.
        namespace: Espacio de nombres del perfil, p. ej. ``("email_assistant", "triage_preferences")``.
        default_content: Texto con el que inicializar el perfil si aún no existe.

    Returns:
        El texto del perfil (el guardado o el valor por defecto).
    """
    perfil = leer_perfil(store, namespace)
    if perfil is not None:
        return perfil
    store.put(namespace, CLAVE_PERFIL, {CAMPO_TEXTO: default_content})
    return default_content


def update_memory(store: BaseStore, namespace: Tuple[str, ...], messages: List[Any]) -> str:
    """Actualiza un perfil con un LLM a partir de mensajes que contienen feedback del usuario.

    El modelo recibe el perfil actual y los mensajes, y devuelve (``with_structured_output``) el perfil
    nuevo junto con su razonamiento. Solo se guarda el perfil; el razonamiento se imprime para que el
    cambio sea transparente.

    Args:
        store: Instancia de ``BaseStore`` de LangGraph donde guardar la memoria.
        namespace: Espacio de nombres del perfil a actualizar.
        messages: Mensajes (diccionarios o mensajes de LangChain) que describen el feedback.

    Returns:
        El razonamiento del modelo sobre los cambios hechos.
    """
    perfil_actual = leer_perfil(store, namespace) or ""
    llm = obtener_modelo().with_structured_output(UserPreferences)
    resultado = llm.invoke(
        [{"role": "system", "content": MEMORY_UPDATE_INSTRUCTIONS.format(current_profile=perfil_actual, namespace=namespace)}]
        + messages
    )
    store.put(namespace, CLAVE_PERFIL, {CAMPO_TEXTO: resultado.user_preferences})
    print(f"   🧠 Memoria actualizada [{namespace[1]}] → {resultado.chain_of_thought[:150]}")
    return resultado.chain_of_thought


# Mensajes que se pasan a ``update_memory`` en cada caso: (espacio de nombres, texto).
# Editar: se comparan la llamada inicial y la editada. Los textos terminan con el refuerzo de instrucciones.
_MEM_EDICION = {
    "write_email": (
        NS_RESPUESTA,
        "El usuario ha editado el correo de respuesta. Este es el correo inicial generado por el asistente: {inicial}. "
        "Este es el correo editado: {editado}. Sigue todas las instrucciones anteriores y recuerda: {refuerzo}.",
    ),
    "schedule_meeting": (
        NS_CALENDARIO,
        "El usuario ha editado la invitación de calendario. Esta es la invitación inicial generada por el asistente: {inicial}. "
        "Esta es la invitación editada: {editado}. Sigue todas las instrucciones anteriores y recuerda: {refuerzo}.",
    ),
}
# Ignorar: siempre afecta al triaje (el usuario no quería ni siquiera tratar ese correo).
_MEM_IGNORAR = {
    "write_email": "El usuario ha ignorado el borrador de correo. Eso significa que no quería responder a este correo. "
                   "Actualiza las preferencias de triaje para que los correos de este tipo no se clasifiquen como «respond».",
    "schedule_meeting": "El usuario ha ignorado el borrador de reunión. Eso significa que no quería agendar una reunión para este correo. "
                        "Actualiza las preferencias de triaje para que los correos de este tipo no se clasifiquen como «respond».",
    "Question": "El usuario ha ignorado la pregunta. Eso significa que no quería contestarla ni ocuparse de este correo. "
                "Actualiza las preferencias de triaje para que los correos de este tipo no se clasifiquen como «respond».",
}
# Feedback en lenguaje natural: solo write_email y schedule_meeting actualizan memoria (Question no).
_MEM_FEEDBACK = {
    "write_email": (
        NS_RESPUESTA,
        "El usuario ha dado feedback, que podemos usar para actualizar las preferencias de respuesta.",
    ),
    "schedule_meeting": (
        NS_CALENDARIO,
        "El usuario ha dado feedback, que podemos usar para actualizar las preferencias de calendario.",
    ),
}


# =============================================================================
# 9. ROUTER DE TRIAJE E INTERRUPCIÓN TRAS EL AVISO, CON MEMORIA (Lección 3)
# =============================================================================
def triage_router(state: State, store: BaseStore) -> Command[Literal["triage_interrupt_handler", "response_agent", "__end__"]]:
    """Analiza el correo y decide si responder, avisar al usuario o ignorar.

    Idéntico al del Módulo 4 salvo una cosa: las instrucciones de triaje se leen del store (memoria)
    en lugar de usar siempre el valor por defecto. La plataforma inyecta ``store`` si el grafo se
    compila con uno.
    """
    author, to, subject, email_thread = parse_email(state["email_input"])
    user_prompt = TRIAGE_USER_PROMPT.format(author=author, to=to, subject=subject, email_thread=email_thread)
    email_markdown = format_email_markdown(subject, author, to, email_thread)

    # ¡Nuevo! Perfil de triaje desde la memoria (se inicializa con el valor por defecto la primera vez).
    instrucciones_triaje = get_memory(store, NS_TRIAGE, DEFAULT_TRIAGE_INSTRUCTIONS)
    system_prompt = TRIAGE_SYSTEM_PROMPT.format(background=DEFAULT_BACKGROUND, triage_instructions=instrucciones_triaje)

    llm_router = obtener_modelo().with_structured_output(RouterSchema)
    resultado = llm_router.invoke(
        [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}]
    )
    clasificacion = resultado.classification

    if clasificacion == "respond":
        print("📧 Clasificación: RESPOND - este correo requiere respuesta")
        goto = "response_agent"
        update = {
            "classification_decision": clasificacion,
            "messages": [{"role": "user", "content": f"Responde al correo: {email_markdown}"}],
        }
    elif clasificacion == "ignore":
        print("🚫 Clasificación: IGNORE - este correo se puede ignorar sin problema")
        goto = END
        update = {"classification_decision": clasificacion}
    elif clasificacion == "notify":
        print("🔔 Clasificación: NOTIFY - este correo contiene información importante")
        goto = "triage_interrupt_handler"
        update = {"classification_decision": clasificacion}
    else:
        raise ValueError(f"Clasificación no válida: {clasificacion}")
    return Command(goto=goto, update=update)


def triage_interrupt_handler(state: State, store: BaseStore) -> Command[Literal["response_agent", "__end__"]]:
    """Muestra el aviso en Agent Inbox y APRENDE de la decisión del usuario.

    * ``response``: el usuario quiere responder después de todo → se actualiza el perfil de triaje y se responde.
    * ``ignore``: el usuario descarta el aviso → se actualiza el perfil de triaje y se termina.
    """
    author, to, subject, email_thread = parse_email(state["email_input"])
    email_markdown = format_email_markdown(subject, author, to, email_thread)
    mensajes = [{"role": "user", "content": f"Correo sobre el que avisar al usuario: {email_markdown}"}]

    peticion = crear_peticion(
        action=f"Asistente de correo: {state['classification_decision']}",
        args={}, description=email_markdown, ignore=True, respond=True, edit=False, accept=False,
    )
    respuesta = interrupt([peticion])[0]

    if respuesta["type"] == "response":
        mensajes.append({
            "role": "user",
            "content": f"El usuario quiere responder al correo. Usa este feedback para responder: {respuesta['args']}",
        })
        # ¡Nuevo! Aprendemos que este tipo de correo merecía respuesta.
        update_memory(store, NS_TRIAGE, [{
            "role": "user",
            "content": "El usuario ha decidido responder al correo, así que actualiza las preferencias de triaje para reflejarlo.",
        }] + mensajes)
        goto = "response_agent"
    elif respuesta["type"] == "ignore":
        mensajes.append({
            "role": "user",
            "content": "El usuario ha decidido ignorar el correo aunque se clasificó como «notify». Actualiza las preferencias de triaje para reflejarlo.",
        })
        # ¡Nuevo! Aprendemos que este tipo de correo se puede ignorar.
        update_memory(store, NS_TRIAGE, mensajes)
        goto = END
    else:
        raise ValueError(f"Respuesta no válida: {respuesta}")
    return Command(goto=goto, update={"messages": mensajes})


# =============================================================================
# 10. AGENTE CON INTERRUPCIONES Y MEMORIA (Lección 3)
# =============================================================================
def llm_call(state: State, store: BaseStore) -> Dict[str, List[Any]]:
    """Nodo LLM: las preferencias de calendario y de respuesta salen de la memoria, no de valores fijos."""
    cal_preferences = get_memory(store, NS_CALENDARIO, DEFAULT_CAL_PREFERENCES)
    response_preferences = get_memory(store, NS_RESPUESTA, DEFAULT_RESPONSE_PREFERENCES)

    llm_with_tools = obtener_modelo().bind_tools(TOOLS, tool_choice="required")
    prompt_sistema = AGENT_SYSTEM_PROMPT_HITL_MEMORY.format(
        tools_prompt=HITL_MEMORY_TOOLS_PROMPT,
        today=datetime.now().strftime("%Y-%m-%d"),
        background=DEFAULT_BACKGROUND,
        response_preferences=response_preferences,
        cal_preferences=cal_preferences,
    )
    return {"messages": [llm_with_tools.invoke([{"role": "system", "content": prompt_sistema}] + state["messages"])]}


# Qué acciones permite Agent Inbox para cada herramienta sensible: (ignore, respond, edit, accept)
_PERMISOS = {
    "write_email": (True, True, True, True),
    "schedule_meeting": (True, True, True, True),
    "Question": (True, True, False, False),
}
_TEXTO_IGNORAR = {
    "write_email": "El usuario ha ignorado este borrador de correo. Ignora este correo y termina el flujo.",
    "schedule_meeting": "El usuario ha ignorado este borrador de reunión. Ignora este correo y termina el flujo.",
    "Question": "El usuario ha ignorado esta pregunta. Ignora este correo y termina el flujo.",
}
_TEXTO_FEEDBACK = {
    "write_email": "El usuario ha dado feedback, que podemos incorporar al correo. Feedback: {feedback}",
    "schedule_meeting": "El usuario ha dado feedback, que podemos incorporar a la petición de reunión. Feedback: {feedback}",
    "Question": "El usuario ha respondido a la pregunta; podemos usar su respuesta en las acciones siguientes. Feedback: {feedback}",
}


def interrupt_handler(state: State, store: BaseStore) -> Command[Literal["llm_call", "__end__"]]:
    """Revisión humana de cada llamada sensible, con memoria.

    Igual que en el Módulo 4, pero cada vez que hay FEEDBACK (editar, ignorar o responder) se llama a
    ``update_memory`` con el perfil adecuado. Aceptar NO actualiza la memoria.

    ======== ============================================== ===========================
    Respuesta  Qué hace con la llamada                       Perfil que se actualiza
    ======== ============================================== ===========================
    accept    ejecuta con los argumentos originales           (ninguno)
    edit      edita la llamada y ejecuta con la edición       respuesta o calendario
    ignore    no ejecuta y termina                            triaje
    response  no ejecuta; el agente regenera la llamada       respuesta o calendario
    ======== ============================================== ===========================
    """
    resultado: List[Any] = []
    goto = "llm_call"

    for llamada in state["messages"][-1].tool_calls:
        nombre = llamada["name"]

        if nombre not in HITL_TOOLS:
            observacion = TOOLS_BY_NAME[nombre].invoke(llamada["args"])
            resultado.append({"role": "tool", "content": observacion, "tool_call_id": llamada["id"]})
            continue

        autor, para, asunto, hilo = parse_email(state["email_input"])
        descripcion = format_email_markdown(asunto, autor, para, hilo) + format_for_display(llamada)
        ignore, respond, edit, accept = _PERMISOS[nombre]
        peticion = crear_peticion(nombre, llamada["args"], descripcion, ignore, respond, edit, accept)

        respuesta = interrupt([peticion])[0]

        if respuesta["type"] == "accept":
            observacion = TOOLS_BY_NAME[nombre].invoke(llamada["args"])
            resultado.append({"role": "tool", "content": observacion, "tool_call_id": llamada["id"]})

        elif respuesta["type"] == "edit":
            argumentos_inicial = llamada["args"]
            argumentos_editados = respuesta["args"]["args"]
            mensaje_ia = state["messages"][-1]
            id_llamada = llamada["id"]
            llamadas_nuevas = [tc for tc in mensaje_ia.tool_calls if tc["id"] != id_llamada] + [
                {"type": "tool_call", "name": nombre, "args": argumentos_editados, "id": id_llamada}
            ]
            # add_messages sobrescribe por id: la copia reemplaza al mensaje original del modelo.
            resultado.append(mensaje_ia.model_copy(update={"tool_calls": llamadas_nuevas}))
            if nombre not in _MEM_EDICION:
                raise ValueError(f"No se puede editar la herramienta: {nombre}")
            observacion = TOOLS_BY_NAME[nombre].invoke(argumentos_editados)
            resultado.append({"role": "tool", "content": observacion, "tool_call_id": id_llamada})
            # ¡Nuevo! La edición enseña una preferencia: se compara lo propuesto con lo editado.
            namespace, plantilla = _MEM_EDICION[nombre]
            update_memory(store, namespace, [{
                "role": "user",
                "content": plantilla.format(
                    inicial=argumentos_inicial, editado=argumentos_editados, refuerzo=MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT
                ),
            }])

        elif respuesta["type"] == "ignore":
            resultado.append({"role": "tool", "content": _TEXTO_IGNORAR[nombre], "tool_call_id": llamada["id"]})
            goto = END
            # ¡Nuevo! Ignorar enseña que este tipo de correo no merecía respuesta (perfil de triaje).
            update_memory(store, NS_TRIAGE, state["messages"] + resultado + [{
                "role": "user",
                "content": f"{_MEM_IGNORAR[nombre]} Sigue todas las instrucciones anteriores y recuerda: {MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT}.",
            }])

        elif respuesta["type"] == "response":
            resultado.append({
                "role": "tool", "content": _TEXTO_FEEDBACK[nombre].format(feedback=respuesta["args"]),
                "tool_call_id": llamada["id"],
            })
            # ¡Nuevo! El feedback actualiza el perfil de respuesta o el de calendario (Question no aprende).
            if nombre in _MEM_FEEDBACK:
                namespace, texto = _MEM_FEEDBACK[nombre]
                update_memory(store, namespace, state["messages"] + resultado + [{
                    "role": "user",
                    "content": f"{texto} Sigue todas las instrucciones anteriores y recuerda: {MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT}.",
                }])

        else:
            raise ValueError(f"Respuesta no válida: {respuesta}")

    return Command(goto=goto, update={"messages": resultado})


def should_continue(state: State) -> Literal["interrupt_handler", "__end__"]:
    """Arista condicional: termina al llamar a ``Done``; si no, pasa por el gestor de interrupciones."""
    ultimo = state["messages"][-1]
    if not ultimo.tool_calls or any(llamada["name"] == "Done" for llamada in ultimo.tool_calls):
        return END
    return "interrupt_handler"


def construir_agente():
    """Compila el agente: llm_call -> interrupt_handler -> (llm_call | END). Sin checkpointer ni store."""
    constructor = StateGraph(State)
    constructor.add_node("llm_call", llm_call)
    constructor.add_node("interrupt_handler", interrupt_handler)
    constructor.add_edge(START, "llm_call")
    constructor.add_conditional_edges("llm_call", should_continue, {"interrupt_handler": "interrupt_handler", END: END})
    return constructor.compile()


# =============================================================================
# 11. COMPOSICIÓN (Lecciones 1.4 y 3.4: checkpointer + store)
# =============================================================================
overall_workflow = (
    StateGraph(State, input_schema=StateInput)
    .add_node(triage_router)
    .add_node(triage_interrupt_handler)
    .add_node("response_agent", construir_agente())
    .add_edge(START, "triage_router")
)

# Grafo de nivel de módulo para ``langgraph dev``: SIN checkpointer ni store (los suministra la plataforma).
email_assistant = overall_workflow.compile()


def nuevo_entorno() -> Tuple[Any, BaseStore]:
    """Grafo con un checkpointer (memoria de HILO) y un store (memoria ENTRE hilos) nuevos."""
    store = InMemoryStore()
    grafo = overall_workflow.compile(checkpointer=InMemorySaver(), store=store)
    return grafo, store


def nuevo_hilo() -> dict:
    """Configuración de un hilo nuevo: cada hilo es una conversación distinta con su propio historial."""
    return {"configurable": {"thread_id": str(uuid.uuid4())}}


# =============================================================================
# 12. CORREOS DE EJEMPLO Y UTILIDADES DE LAS DEMOS
# =============================================================================
CORREO_REUNION = {
    "to": "Lance Martín <lance@empresa.com>",
    "author": "Gestor del cliente <gestor@cliente.com>",
    "subject": "Temporada de impuestos: programemos una llamada",
    "email_thread": (
        "Lance:\n\nOtra vez es temporada de impuestos y quería programar una llamada para hablar de tus estrategias de "
        "planificación fiscal de este año. Tengo algunas sugerencias que podrían ahorrarte dinero.\n\n"
        "¿Estás disponible la semana que viene? Me vendría mejor el martes o el jueves por la tarde, unos 45 minutos.\n\n"
        "Un saludo,\nGestor"
    ),
}

CORREO_AVISO = {
    "to": "Equipo de desarrollo <dev@empresa.com>",
    "author": "Administración de sistemas <sysadmin@empresa.com>",
    "subject": "Mantenimiento programado - caída de la base de datos",
    "email_thread": (
        "Hola, equipo:\n\nOs recordamos que esta noche, de 2:00 a 4:00 (hora peninsular), haremos el mantenimiento "
        "programado de la base de datos de producción. Durante ese tiempo todos los servicios de base de datos "
        "estarán fuera de servicio.\n\nGracias,\nEquipo de administración de sistemas"
    ),
}

ARGS_REUNION_EDITADOS = {
    "attendees": ["gestor@cliente.com", "lance@empresa.com"],
    "subject": "Conversación sobre planificación fiscal",
    "duration_minutes": 30,  # antes: 45
    "preferred_day": "2026-11-05",
    "start_time": 14,
}

ARGS_CORREO_EDITADOS = {
    "to": "gestor@cliente.com",
    "subject": "Re: Temporada de impuestos: programemos una llamada",
    "content": (
        "Hola, Gestor:\n\nGracias por escribirme sobre la planificación fiscal. He agendado una llamada de 30 minutos "
        "el jueves a las 14:00. ¿Te viene bien?\n\nUn saludo,\nLance Martín"
    ),
}


def avanzar(grafo: Any, entrada: Any, hilo: dict) -> Optional[dict]:
    """Ejecuta (o reanuda) el grafo hasta la siguiente interrupción o hasta el final.

    Args:
        grafo: Grafo compilado con checkpointer.
        entrada: Entrada inicial (``{"email_input": …}``) o ``Command(resume=[…])`` para reanudar.
        hilo: Configuración con el ``thread_id``.

    Returns:
        El ``action_request`` de la interrupción pendiente, o ``None`` si el grafo terminó.
    """
    pendiente = None
    for fragmento in grafo.stream(entrada, config=hilo):
        if "__interrupt__" in fragmento:
            pendiente = fragmento["__interrupt__"][0].value[0]["action_request"]
            print(f"   ⏸  INTERRUPCIÓN → acción: {pendiente['action']} | argumentos: {pendiente['args']}")
    return pendiente


def responder(grafo: Any, hilo: dict, tipo: str, args: Any = None) -> Optional[dict]:
    """Simula la respuesta del usuario en Agent Inbox: ``Command(resume=[{"type": …, "args": …}])``."""
    carga: Dict[str, Any] = {"type": tipo}
    if args is not None:
        carga["args"] = args
    print(f"   ▶  El usuario responde: {tipo}" + (f" → {args if tipo == 'response' else '(argumentos editados)'}" if args else ""))
    return avanzar(grafo, Command(resume=[carga]), hilo)


def aceptar_todo(grafo: Any, hilo: dict, pendiente: Optional[dict], maximo: int = 10) -> None:
    """Acepta cada interrupción pendiente hasta que el grafo termine (con un tope por seguridad)."""
    for _ in range(maximo):
        if not pendiente:
            return
        pendiente = responder(grafo, hilo, "accept")
    print(f"   ⚠️  Se alcanzó el tope de {maximo} aprobaciones: el agente sigue pidiendo revisiones.")


def mostrar_historial(grafo: Any, hilo: dict) -> List[Any]:
    """Imprime el historial de mensajes del hilo y lo devuelve."""
    mensajes = grafo.get_state(hilo).values["messages"]
    print("   --- Historial de mensajes ---")
    for mensaje in mensajes:
        mensaje.pretty_print()
    return mensajes


def llamadas_del_historial(mensajes: List[Any]) -> List[Tuple[str, dict]]:
    """Pares (nombre, argumentos) de todas las llamadas a herramientas del historial."""
    return [(c["name"], c["args"]) for m in mensajes if getattr(m, "tool_calls", None) for c in m.tool_calls]


def snapshot(store: BaseStore) -> Dict[str, Optional[str]]:
    """Foto de los tres perfiles (``None`` si aún no existen), para comparar antes y después."""
    return {
        "triaje": leer_perfil(store, NS_TRIAGE),
        "respuesta": leer_perfil(store, NS_RESPUESTA),
        "calendario": leer_perfil(store, NS_CALENDARIO),
    }


def mostrar_cambios(antes: Dict[str, Optional[str]], despues: Dict[str, Optional[str]]) -> bool:
    """Imprime las líneas NUEVAS de cada perfil que ha cambiado entre dos fotos.

    Un perfil que no existía en la primera foto y sí en la segunda no se cuenta como cambio: es la
    inicialización con el valor por defecto que hace ``get_memory`` la primera vez que se lee.

    Returns:
        ``True`` si algún perfil ya existente ha cambiado.
    """
    hubo_cambios = False
    for nombre in despues:
        if antes[nombre] is None and despues[nombre] is not None:
            print(f"   🆕 Perfil «{nombre}» inicializado con su valor por defecto (no cuenta como cambio).")
        elif antes[nombre] != despues[nombre]:
            hubo_cambios = True
            previas = set((antes[nombre] or "").splitlines())
            nuevas = [linea for linea in (despues[nombre] or "").splitlines() if linea not in previas and linea.strip()]
            print(f"   📝 Perfil «{nombre}» CAMBIADO. Líneas nuevas:")
            for linea in nuevas:
                print(f"      + {linea}")
    if not hubo_cambios:
        print("   ✅ Ningún perfil ha cambiado.")
    return hubo_cambios


# =============================================================================
# 13. DEMOS
# =============================================================================
def demo_store() -> None:
    """Lección 1: el store es un diccionario con espacios de nombres. No llama al modelo."""
    print("\n===== Lección 1 · El store (memoria entre hilos) =====")
    store = InMemoryStore()
    espacio = ("1", "memories")                    # (id de usuario, "memories"): una tupla
    id_memoria = str(uuid.uuid4())
    store.put(espacio, id_memoria, {"preferencia_comida": "Me gusta la pizza"})   # put(namespace, key, value:dict)
    print("   search →", store.search(espacio)[-1].dict())
    print("   get    →", store.get(espacio, id_memoria).value)

    print("   -- Inicialización de un perfil con get_memory --")
    print("   ¿existe el perfil de calendario?", leer_perfil(store, NS_CALENDARIO))
    print("   get_memory →", get_memory(store, NS_CALENDARIO, DEFAULT_CAL_PREFERENCES))
    print("   ¿existe ahora?", leer_perfil(store, NS_CALENDARIO) is not None)
    print("   Valor guardado en el store:", store.get(NS_CALENDARIO, CLAVE_PERFIL).value)


def demo_aceptar() -> None:
    """Lección 4: ACEPTAR todas las llamadas no forma memoria."""
    print("\n===== Lección 4 · Aceptar → la memoria NO cambia =====")
    grafo, store = nuevo_entorno()
    hilo = nuevo_hilo()
    pendiente = avanzar(grafo, {"email_input": CORREO_REUNION}, hilo)
    antes = snapshot(store)   # tras la primera ejecución los perfiles ya se han inicializado con los valores por defecto
    print("   Perfil de calendario inicial:", antes["calendario"])
    aceptar_todo(grafo, hilo, pendiente)
    mostrar_cambios(antes, snapshot(store))


def demo_editar() -> None:
    """Lecciones 3-4: EDITAR enseña preferencias; y la memoria se comparte entre hilos."""
    print("\n===== Lección 4 · Editar → el LLM generaliza la edición =====")
    grafo, store = nuevo_entorno()
    hilo = nuevo_hilo()
    pendiente = avanzar(grafo, {"email_input": CORREO_REUNION}, hilo)
    assert pendiente and pendiente["action"] == "schedule_meeting"
    antes = snapshot(store)
    print("   Perfil de calendario antes:", antes["calendario"])
    pendiente = responder(grafo, hilo, "edit", {"args": ARGS_REUNION_EDITADOS})
    despues_reunion = snapshot(store)
    mostrar_cambios(antes, despues_reunion)
    assert pendiente and pendiente["action"] == "write_email"
    responder(grafo, hilo, "edit", {"args": ARGS_CORREO_EDITADOS})
    mostrar_cambios(despues_reunion, snapshot(store))

    print("   -- Hilo NUEVO, mismo store: la memoria aprendida está disponible --")
    hilo_2 = nuevo_hilo()
    avanzar(grafo, {"email_input": CORREO_REUNION}, hilo_2)
    print("   Perfil de calendario que verá el modelo en este hilo:", leer_perfil(store, NS_CALENDARIO))


def demo_feedback() -> None:
    """Lecciones 3-4: FEEDBACK en lenguaje natural sobre la reunión y sobre el correo."""
    print("\n===== Lección 4 · Feedback → actualiza calendario y respuesta =====")
    grafo, store = nuevo_entorno()
    hilo = nuevo_hilo()
    avanzar(grafo, {"email_input": CORREO_REUNION}, hilo)
    antes = snapshot(store)
    pendiente = responder(
        grafo, hilo, "response", "Agéndala a 30 minutos en lugar de 45, y prefiero reuniones por la tarde, después de las 14:00."
    )
    despues_1 = snapshot(store)
    mostrar_cambios(antes, despues_1)
    pendiente = responder(grafo, hilo, "accept") if pendiente else None
    if pendiente:
        pendiente = responder(
            grafo, hilo, "response", "Más corto y menos formal. Termina con una frase de que tengo ganas de la reunión."
        )
        mostrar_cambios(despues_1, snapshot(store))
    aceptar_todo(grafo, hilo, pendiente)


def demo_ignorar() -> None:
    """Lecciones 3-4: IGNORAR un borrador enseña al triaje que ese correo no merecía respuesta."""
    print("\n===== Lección 4 · Ignorar un borrador → actualiza el triaje =====")
    grafo, store = nuevo_entorno()
    hilo = nuevo_hilo()
    avanzar(grafo, {"email_input": CORREO_REUNION}, hilo)
    antes = snapshot(store)
    responder(grafo, hilo, "ignore")
    mostrar_cambios(antes, snapshot(store))


def demo_notificar() -> None:
    """Lección 3: la decisión sobre un aviso del router también actualiza el perfil de triaje."""
    print("\n===== Lección 3 · Aviso del router (notify) → actualiza el triaje =====")
    print("-- Caso A: el usuario IGNORA el aviso")
    grafo, store = nuevo_entorno()
    hilo = nuevo_hilo()
    avanzar(grafo, {"email_input": CORREO_AVISO}, hilo)
    antes = snapshot(store)
    responder(grafo, hilo, "ignore")
    mostrar_cambios(antes, snapshot(store))

    print("-- Caso B: el usuario da feedback y se RESPONDE al correo")
    grafo, store = nuevo_entorno()
    hilo = nuevo_hilo()
    pendiente = avanzar(grafo, {"email_input": CORREO_AVISO}, hilo)
    antes = snapshot(store)
    pendiente = responder(grafo, hilo, "response", "Responde que ya lo sabíamos y que no hay despliegues previstos esa noche.")
    mostrar_cambios(antes, snapshot(store))
    aceptar_todo(grafo, hilo, pendiente)


# =============================================================================
# 14. PUNTO DE ENTRADA
# =============================================================================
DEMOS: Dict[str, Callable[[], None]] = {
    "store": demo_store,
    "aceptar": demo_aceptar,
    "editar": demo_editar,
    "feedback": demo_feedback,
    "ignorar": demo_ignorar,
    "notificar": demo_notificar,
}


def main() -> None:
    """Ejecuta las demos pedidas por argumento (o todas si no se pasa ninguna)."""
    elegidas = sys.argv[1:] or list(DEMOS)
    for nombre in elegidas:
        if nombre not in DEMOS:
            print(f"Demo desconocida: {nombre!r}. Disponibles: {', '.join(DEMOS)}")
            sys.exit(2)
        DEMOS[nombre]()


if __name__ == "__main__":
    main()
```

### Cómo ejecutarlo

```bash
# Desde la raíz del curso, con el entorno activado (cualquier carpeta funciona):
python "05-Modulo-5-Memoria/05-Modulo-5-Ejemplo-Final.py"                      # todas las demos
python "05-Modulo-5-Memoria/05-Modulo-5-Ejemplo-Final.py" store                # solo el store (sin modelo)
python "05-Modulo-5-Memoria/05-Modulo-5-Ejemplo-Final.py" aceptar editar
```

🔍 **Qué verás:** (1) `store`: `put`/`get`/`search` y la inicialización de un perfil (**sin llamar al modelo**); (2) `aceptar`: dos interrupciones aceptadas y «Ningún perfil ha cambiado»; (3) `editar`: el perfil de calendario cambia tras editar la reunión y el de respuesta tras editar el correo, y un hilo nuevo ve la memoria aprendida; (4) `feedback`: igual con feedback en lenguaje natural; (5) `ignorar`: cambia el perfil de triaje; (6) `notificar`: ignorar o responder a un aviso cambia el perfil de triaje.

⚠️ Con un modelo real **el flujo exacto y el texto de los perfiles cambian** (qué herramientas llama, cuántas revisiones pide, cómo reescribe el perfil). Cada actualización es una llamada extra al modelo (coste mínimo con unas pocas demos). Las memorias están en un `InMemoryStore` nuevo en cada demo: no persisten entre ejecuciones.

---

## Fuentes

**Del curso**
- Transcripción oficial del vídeo «Memory», notebook `notebooks/memory.ipynb` y código `src/email_assistant/email_assistant_hitl_memory.py`, recogidos en `_archivo/transcripciones-originales/05-Modulo-5-Memoria.md`.
- Repositorio `langchain-ai/agents-from-scratch`: <https://github.com/langchain-ai/agents-from-scratch> (`src/email_assistant/{prompts,schemas,utils}.py`, `tools/default/prompt_templates.py`).
- Página del curso: <https://academy.langchain.com/courses/take/ambient-agents>

**Documentación oficial consultada para los apartados 📘**
- Persistencia en LangGraph (checkpointer frente a store, `compile(checkpointer=…, store=…)`): <https://docs.langchain.com/oss/python/langgraph/persistence>
- LangMem: <https://langchain-ai.github.io/langmem/>
- Stores de LangGraph (búsqueda semántica; no revisada en detalle): <https://docs.langchain.com/oss/python/langgraph/stores>

**Comprobación propia (no es documentación):** el rechazo de `put` con cadenas se comprobó ejecutando `InMemoryStore` en LangGraph 1.2.18.

**Siguiente:** [Módulo 6 · Despliegue](../06-Modulo-6-Despliegue/06-Modulo-6-Despliegue-ESTUDIO.md).

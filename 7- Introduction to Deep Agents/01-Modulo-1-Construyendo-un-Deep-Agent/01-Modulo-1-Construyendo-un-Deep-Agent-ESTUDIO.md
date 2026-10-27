# Módulo 1 · Construyendo un Deep Agent — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** todos los *system prompts*, descripciones de *tools*, preguntas de ejemplo y mensajes de salida de este documento y de su ejemplo final están en **español de España**, y los prompts piden al modelo que responda en ese idioma. Los **nombres** de funciones, tools y campos (`create_deep_agent`, `interrupt_on`, `thread_id`…) se mantienen en inglés porque son identificadores técnicos. Excepciones inevitables: la documentación y los resultados del servidor MCP de LangChain (`docs.langchain.com/mcp`) están en inglés, y las tablas de `Chinook.db` (géneros, artistas…) también; el agente los traduce al responder.

> 📁 **Dónde ejecutar:** los fragmentos de las lecciones asumen que los ejecutas desde la **carpeta raíz del curso** (la que contiene `models.py`) con el entorno activado y las claves en el `.env`. El ejemplo final (`01-Modulo-1-Ejemplo-Final.py`) calcula sus rutas desde su propia ubicación y **funciona lanzado desde cualquier carpeta**. Guía de preparación (incluye WSL): [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> **Curso:** *Introduction to Deep Agents* (LangChain Academy) · **Módulo 1**
> **Qué es este documento:** reorganización *práctica* de `01-Modulo-1-Construyendo-un-Deep-Agent.md` (que se conserva intacto en `_archivo/transcripciones-originales/`).
> **Fuentes:** lecciones de texto y vídeo de la plataforma, repositorio `langchain-ai/lca-deepagents` (`python/m1/`) y, donde se indica con 📘, la documentación oficial de Deep Agents.
> **Idioma del código:** comentarios, docstrings, *prompts* y mensajes al modelo en español de España (en el curso original los *prompts* están en inglés).
> **Requisito previo:** [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md) (entorno funcionando).

> ⚠️ **Sobre el código de este módulo.** El documento de origen avisa de que varios laboratorios están **reconstruidos a partir de la descripción de la lección** (SQL, hilos, HITL, MCP). Aquí se conserva ese aviso con la marca «reconstrucción»: si difieren del fichero real del repositorio, manda el del repositorio. Los fragmentos se han **ejecutado con un modelo simulado** (no con claves reales); ver el informe de pruebas en `PROGRESO-ESTANDARIZACION.md`.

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
| 1 | [Deep Agents Overview](#lección-1--deep-agents-overview-solo-vídeo) | Qué es un deep agent (vídeo sin transcripción) |
| 2 | [Ejecutar un Deep Agent](#lección-2--ejecutar-un-deep-agent) | `create_deep_agent(model=...)`, leer la respuesta |
| 3 | [Modelos](#lección-3--modelos) | `init_chat_model`, `models.py`, OpenRouter, Ollama |
| 4 | [El System Prompt](#lección-4--el-system-prompt) | `system_prompt`, persona, dominio, *prompt caching* |
| 5 | [Herramientas (Tools)](#lección-5--herramientas-tools) | `@tool`, herramientas integradas, SQL sobre Chinook |
| 6 | [MCP](#lección-6--mcp-model-context-protocol) | `MultiServerMCPClient`, *allowlist*/*denylist*, OAuth |
| 7 | [Mensajes, hilos y checkpointers](#lección-7--mensajes-hilos-y-checkpointers) | `thread_id`, `MemorySaver`, alcance del checkpointer |
| 8 | [Human-in-the-Loop](#lección-8--human-in-the-loop-hitl) | `interrupt_on`, `Command(resume=…)`, approve/edit/reject/respond |
| – | [Test Your Skills](#test-your-skills--construye-un-persona-juez) | Proyecto del módulo: persona «juez» |
| – | [Resumen](#resumen-del-módulo-1) | Chuleta, trampas y checklist |
| – | [Ejemplo final integrador](#ejemplo-final-integrador-del-módulo-1) | Un programa con todo lo visto |

---

## 0 · Preparación específica del Módulo 1

| Necesidad | Para qué |
|---|---|
| Entorno de la Bienvenida (`pip install -r requirements.txt`) | `deepagents`, `langchain`, `langgraph`, `langchain-mcp-adapters`… |
| Clave del modelo en el `.env` (`ANTHROPIC_API_KEY` por defecto) | Todas las lecciones; si usas otro proveedor, cambia `models.py` (Lección 3) |
| `models.py` en la raíz del curso | Los fragmentos hacen `from models import model` |
| `resources/Chinook.db` (o la del curso 1) | Lección 5 (SQL). Si falta, se omite esa demo |
| Cuenta de LangSmith (`LANGSMITH_TRACING=true`) | Ver las trazas (prompt, *cache hits*, tool calls). Opcional pero muy recomendable |
| Acceso a internet | Servidores MCP remotos de la Lección 6 |
| `questionary` (solo si quieres el menú con flechas del lab `respond`) | Lección 8, laboratorio 2 (el ejemplo final no lo necesita) |

---

## Mapa mental del módulo

```
                        ┌───────────────── DEEP AGENT (harness) ─────────────────┐
  mensaje de usuario ──►│ system_prompt (L4)  +  modelo (L3)                      │
                        │        │                                                │
                        │        ▼                                                │
                        │   bucle del agente:  modelo ──tool_calls──► TOOLS       │
                        │        ▲                         │   · integradas (L5)  │
                        │        └──── ToolMessage ◄───────┘   · propias @tool    │
                        │                                      · MCP (L6)         │
                        │  checkpointer + thread_id (L7)  → memoria del hilo      │
                        │  interrupt_on (L8) → pausa ─► humano ─► Command(resume) │
                        └─────────────────────────────────────────────────────────┘
   result["messages"][-1]  = respuesta final
```

---

## Lección 1 · Deep Agents Overview (solo vídeo)

**Objetivo:** saber qué es un deep agent antes de construir uno.

### 1.1 Qué es un deep agent

🎓 **Teoría.** Las lecciones 0 (*Module 1: Introduction*) y 1 (*Deep Agents Overview*) son **solo vídeo, sin texto asociado**: no hay transcripción, así que míralas en la plataforma. La idea central, que se desarrolla en las lecciones siguientes: un **deep agent** es un **modelo envuelto en un *harness*** (arnés) que ya trae herramientas integradas, un sistema de archivos y subagentes. Tú aportas el modelo, el *prompt* y las herramientas de tu dominio; el *harness* aporta el resto.

📘 **Ampliación oficial.** La visión general de la documentación enumera lo que trae de serie ([Overview](https://docs.langchain.com/oss/python/deepagents/overview)):

| Capacidad | Qué incluye |
|---|---|
| Entorno de ejecución | Herramientas, sistema de archivos virtual, reglas de permisos, ejecución de código y *streaming*. Herramientas de archivos: `ls`, `read_file`, `write_file`, `edit_file`, `delete`, `glob`, `grep`; `execute` (shell) **solo con backends de sandbox** |
| Gestión de contexto | *Skills* de carga progresiva, memoria `AGENTS.md`, resumen y *offloading* de contexto grande, *prompt caching* (Anthropic y Bedrock) |
| Planificación | `write_todos`, aportada por `TodoListMiddleware`; **opt-in** desde la v0.7 |
| Subagentes | Herramienta `task` para lanzar agentes hijo aislados; viene un subagente `general-purpose` |
| Supervisión | Aprobación humana con `interrupt_on` |

### 📌 Conceptos de la Lección 1

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Deep agent | Modelo + *harness* (tools integradas, archivos, subagentes, contexto) | `create_deep_agent(...)` |
| *Harness* | La parte que el curso ya te da hecha | — |

---

## Lección 2 · Ejecutar un Deep Agent

**Objetivos:** ejecutar el deep agent más pequeño posible; conocer la llamada mínima a `create_deep_agent(...)`; saber de dónde sale el modelo compartido (`models.py`) y qué devuelve una invocación correcta. Archivo del repo: `python/m1/m1.2_scratch_agent.py`.

### 2.1 El agente mínimo

🎓 **Teoría.** Un **deep agent mínimo** es un modelo envuelto en el *harness*, que se invoca con un mensaje de chat normal y del que se lee el **último mensaje** de la respuesta. El **modelo compartido** se importa desde `models.py`: todos los laboratorios usan el mismo y se cambia en un único sitio.

💻 **Código** — `m1.2_scratch_agent.py` (traducida la pregunta; el original pregunta «What is an LLM?»)

```python
"""Lección 2 · El deep agent más pequeño posible."""
from deepagents import create_deep_agent

from models import model  # el modelo compartido del curso (Lección 3)

# Un modelo + el harness. Nada más.
agent = create_deep_agent(model=model)

# La entrada es una lista de mensajes de chat, como en cualquier agente de LangChain.
result = agent.invoke({"messages": [{"role": "user", "content": "¿Qué es un LLM? Responde en español."}]})

# La respuesta final está en el ÚLTIMO elemento de result["messages"].
print(result["messages"][-1].text)
```

Ejecútalo desde la raíz del curso:

```bash
python -B m1_2_agente_minimo.py     # guarda el fragmento con el nombre que quieras
```

🔍 **Qué ha pasado.** Obtienes una explicación de qué es un LLM (definición, escala, entrenamiento, arquitectura *transformer*, ejemplos como GPT-4, Claude, Gemini, LLaMA, Mistral). `.text` devuelve la respuesta como **texto plano**; `.content` devuelve los **bloques crudos** del mensaje (ahí aparece el razonamiento si el modelo devuelve bloques *thinking*).

⚠️ **Problemas frecuentes**

| Error | Causa / solución |
|---|---|
| `ModuleNotFoundError` | No tienes el entorno activado (en el repositorio original se usa `uv run`; aquí, activa `.venv` y `pip install -r requirements.txt`) |
| `ModuleNotFoundError: No module named 'models'` | Ejecutas desde otra carpeta: hazlo desde la raíz del curso |
| Error de autenticación | Falta la clave del proveedor en el `.env` (o `models.py` apunta a otro proveedor) |

💻 **Ejercicio opcional:** cambia el texto del mensaje de usuario y observa la respuesta.

📘 **Ampliación oficial.** `create_deep_agent` acepta como `model` una cadena `"proveedor:modelo"` **o** un objeto de chat ya inicializado (firma: `model: str | BaseChatModel | None`). Las cadenas pasan por `init_chat_model` con parámetros por defecto ([Customization](https://docs.langchain.com/oss/python/deepagents/customization)). Esto importa en el Módulo 3: para modificar `model.profile` hay que pasar el **objeto**.

### 📌 Conceptos de la Lección 2

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Deep agent mínimo | El agente útil más pequeño posible | `create_deep_agent(model=model)` |
| Entrada | Lista de mensajes de chat | `{"messages": [{"role": "user", "content": "…"}]}` |
| Respuesta | Último mensaje de la lista | `result["messages"][-1].text` |
| `.text` / `.content` | Texto plano / bloques crudos (razonamiento incluido) | `msg.text`, `msg.content` |

**Documentación:** [Overview](https://docs.langchain.com/oss/python/deepagents/overview) · [Models](https://docs.langchain.com/oss/python/deepagents/models) · [Repo deepagents](https://github.com/langchain-ai/deepagents)

---

## Lección 3 · Modelos

**Objetivos:** entender qué es un **proveedor de modelos** y cómo `langchain` ofrece una interfaz única; usar `init_chat_model("proveedor:modelo")`; cambiar de modelo sin tocar el código del agente; conocer las tres categorías de modelos del curso.

### 3.1 Proveedores y categorías

🎓 **Teoría.** Un **proveedor** aloja modelos y los expone por API (OpenAI, Anthropic, Google…). `langchain` soporta **más de 50 proveedores** con una interfaz única. Motivos para cambiar de modelo: **coste** (uno más barato), **privacidad** (código abierto) o **capacidad** (razonamiento complejo). La mayoría acepta **imágenes** como entrada con la misma interfaz.

| Categoría | Para qué sirve | Ejemplos |
|---|---|---|
| Propietario y conversacional | Conversación, seguir instrucciones, tareas generales | Claude Haiku/Sonnet, GPT-4.1, Gemini 2.0 Flash |
| Razonamiento avanzado | Problemas de varios pasos, matemáticas, código, lógica | Claude Opus 4, o3, Gemini 2.5 Pro |
| Código abierto / pesos abiertos | Despliegue local o privado, menor coste, control total | Llama 3.3, Mistral, Qwen |

### 3.2 El fichero compartido `models.py`

🎓 **Teoría.** El repositorio del curso trae `python/models.py`. Para cambiar de modelo: **comenta** la línea activa y **descomenta** otra; no hace falta ningún otro cambio. El modelo por defecto es `anthropic:claude-haiku-4-5` (rápido y barato). En esta carpeta tienes el equivalente en [`../models.py`](../models.py).

💻 **Código** — `python/models.py` (fragmento de la lección)

```python
"""Lección 3 · El fichero compartido models.py (fragmento)."""
from langchain.chat_models import init_chat_model

# Por defecto del curso: rápido y barato.
model = init_chat_model("anthropic:claude-haiku-4-5")
# model = init_chat_model("ollama:qwen2.5:7b")
# model = init_chat_model("openai:gpt-4.1-mini")
# model = init_chat_model("openai:gpt-4.1")
```

🔍 **Qué ha pasado.** Un único objeto `model` controla todos los laboratorios. **Cambiar el modelo no altera el *prompt*, las herramientas ni el comportamiento del agente.**

**Requisitos por proveedor.** *Anthropic y OpenAI* funcionan si configuraste sus claves en el *setup*. *Azure, Bedrock y Google (Python)* necesitan `uv sync --extra azure|bedrock|google` en el repositorio original (aquí: instala el paquete `langchain-…` correspondiente) más variables de entorno extra (véanse las notas al inicio de `models.py`).

💻 **Tu configuración con DeepSeek** (de [`../mis-ejemplos/07-Ejemplos-propios-en-espanol-con-DeepSeek.md`](../mis-ejemplos/07-Ejemplos-propios-en-espanol-con-DeepSeek.md); requiere `pip install langchain-deepseek` y `DEEPSEEK_API_KEY`):

```python
"""Alternativa del usuario: DeepSeek en models.py."""
from langchain.chat_models import init_chat_model

model = init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)
# Modelo para pasos que necesitan más razonamiento (en tu fichero, mismo modelo y más tiempo)
strong_model = init_chat_model("deepseek:deepseek-chat", timeout=120, max_retries=2)
```

⚠️ **Límites con DeepSeek** (*Sugerencia, no del curso, sin probar con claves reales*): `deepseek-chat` es solo texto (no admite imágenes) y los *prompts* del curso están pensados para modelos de Anthropic; si un flujo se desvía, hazlo más explícito.

### 3.3 Laboratorio 1 · Cambiar de modelo

🎓 **Teoría.** El laboratorio consiste en ejecutar el agente de la Lección 2 con el modelo por defecto, abrir `models.py`, comentar la línea de Haiku y descomentar otra, volver a ejecutar y **comparar** las respuestas.

💻 **Código** — es el mismo script de la Lección 2; solo cambia `models.py`:

```bash
python -B m1_2_agente_minimo.py        # 1) con el modelo por defecto
# 2) edita models.py: comenta la línea de Haiku y descomenta otra
python -B m1_2_agente_minimo.py        # 3) vuelve a ejecutar y compara
```

### 3.4 Modelos abiertos vía OpenRouter

🎓 **Teoría.** Sin instalar nada: requiere `OPENROUTER_API_KEY` en el `.env`. Se descomentan las líneas de OpenRouter en `models.py` (modelo del curso: `nvidia/nemotron-3-ultra-550b-a55b:free`).

⚠️ **Los modelos gratuitos alojados pueden usar tus *prompts* como datos de entrenamiento: no envíes información sensible.**

💻 **Código** — el patrón que usa el propio curso en la Lección 3 del Módulo 4 para OpenRouter (compatible con la API de OpenAI):

```python
"""Patrón OpenRouter del curso (Módulo 4, Lección 3): ChatOpenAI apuntando a OpenRouter."""
import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

model = ChatOpenAI(
    model="nvidia/nemotron-3-ultra-550b-a55b:free",
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)
```

### 3.5 Ollama: modelo local (sin API key)

🎓 **Teoría.** Instala Ollama desde <https://ollama.com>, descarga un modelo y apunta `models.py` a él.

💻 **Código**

```bash
# 1) instalar Ollama desde https://ollama.com
# 2) descargar un modelo
ollama pull qwen2.5:7b
```

```python
"""Lección 3 · Modelo local con Ollama (en models.py)."""
from langchain.chat_models import init_chat_model

# model = init_chat_model("anthropic:claude-haiku-4-5")   # comentada
model = init_chat_model("ollama:qwen2.5:7b")
```

Después ejecuta el laboratorio como siempre.

📘 **Comprobado al ejecutar:** `init_chat_model("ollama:…")` necesita el paquete **`langchain-ollama`** (`pip install langchain-ollama`). Sin él, el error que verás es engañoso (`module langchain_community.chat_models has no attribute ChatOllama`). El paquete figura como opcional en `requirements.txt`.

⚠️ **Modelos pequeños.** Los deep agents necesitan llamadas a herramientas fiables y seguir el *system prompt*. Si el modelo ignora el *prompt*, no llama a herramientas o entra en bucle, suele ser **limitación del modelo**, no un error tuyo.

| Tamaño | RAM orientativa |
|---|---|
| 7B | ~8 GB |
| 14B | ~16 GB |
| 32B | ~24 GB o más |
| 70B | ~64 GB |

### 📌 Conceptos de la Lección 3

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Proveedor | Quien aloja modelos y los expone por API | `"anthropic:…"`, `"openai:…"`, `"ollama:…"` |
| `init_chat_model` | Interfaz única para más de 50 proveedores | `init_chat_model("proveedor:modelo")` |
| `models.py` | Un único objeto `model` para todos los labs | `from models import model` |
| Categorías | Conversacional / razonamiento / pesos abiertos | — |
| OpenRouter | Modelos abiertos sin instalar; los gratuitos pueden entrenar con tus datos | `OPENROUTER_API_KEY` |
| Ollama | Modelo local sin clave; los pequeños fallan con tools | `ollama pull qwen2.5:7b` |

**Siguiente:** el *system prompt*.

---

## Lección 4 · El System Prompt

**Objetivos:** entender que el *system prompt* se envía en **cada** llamada al modelo; pasar instrucciones propias con `system_prompt`; verlo en la traza de **LangSmith**; entender el ***prompt caching*** y cuánto ahorra; limitar al agente a un único dominio.

### 4.1 Qué es el system prompt

🎓 **Teoría.** El *system prompt* guía al modelo y se **reenvía en cada turno**, antes de la conversación. Si **no** lo pasas, ninguna instrucción tuya (persona, alcance, restricciones) llega al modelo. Desde **deepagents 0.7** no hay un *prompt* base grande integrado: tu texto va **al principio** del mensaje de sistema; según el modelo, el *harness* puede añadir una sección corta (para `claude-haiku-4-5`: pautas generales de uso de herramientas). Una sola cadena controla **persona, dominio y restricciones sin tocar herramientas ni modelo**. Ejemplo real: *Chat LangChain* acota su alcance al ecosistema LangChain y declina lo demás.

### 4.2 Laboratorio 1 · Cambiar de persona

🎓 **Teoría.** Archivo `python/m1/m1.4_scratch_agent_butler.py`: el *prompt* se pasa con `system_prompt=` y el agente se nombra con `name="butler_agent"`.

💻 **Código** — `m1.4_scratch_agent_butler.py` (con la persona pirata, traducida)

```python
"""Lección 4.2 · Cambiar la persona del agente con system_prompt."""
from deepagents import create_deep_agent

from models import model

# Cámbialo por otra persona de las ideas de abajo.
SYSTEM_PROMPT = (
    "Eres un capitán pirata curtido, con décadas en el mar. Habla con «arr» y jerga náutica. "
    "Llama al usuario «grumete» y plantea tus respuestas como si trazaras una ruta. "
    "Responde siempre en español."
)

agent = create_deep_agent(
    model=model,
    system_prompt=SYSTEM_PROMPT,   # ← ¡hay que PASARLO! Definir la variable no basta
    name="butler_agent",
)

result = agent.invoke({"messages": [{"role": "user", "content": "¿Cómo preparo un buen café?"}]})
print(result["messages"][-1].text)
```

Ideas de persona (traducidas del curso):

```python
"""Ideas de persona para SYSTEM_PROMPT."""
# Pirata
PIRATA = (
    "Eres un capitán pirata curtido, con décadas en el mar. Habla con «arr» y jerga náutica. "
    "Llama al usuario «grumete» y plantea tus respuestas como si trazaras una ruta."
)

# Vaquero
VAQUERO = (
    "Eres un vaquero del Lejano Oeste de acento arrastrado. Habla solo en jerga vaquera, compadre. "
    "Salpica cada respuesta con «ea», «pues» y «muy agradecido», y mantén un tono tranquilo."
)

# Shakespeare
SHAKESPEARE = (
    "Eres Shakespeare, el dramaturgo isabelino. Responde solo en castellano antiguo, "
    "con «vos» y «vuestra merced», y cierra con un breve pareado rimado cuando puedas."
)
```

🔍 **Qué ha pasado.** Con la persona pirata, la respuesta incluye «arr» y jerga náutica. **Abre la traza en LangSmith y comprueba que el primer mensaje `system` contiene tu persona.**

### 4.3 *Prompt caching* (opcional)

🎓 **Teoría.** El proveedor **reutiliza el trabajo ya hecho** sobre un *prompt* en lugar de reprocesar los mismos tokens: ideal en bucles de agente, donde el *system prompt* y las herramientas casi no cambian. Con caché, el prefijo cacheado se factura al **~10 %**; solo lo nuevo, al 100 %. Lo que hace Deep Agents **automáticamente**: *breakpoints* de caché explícitos (si el proveedor los soporta), caché implícita si no, y estructura el *prompt* para maximizar lecturas de caché. Un ***cache breakpoint*** es un marcador que dice «cachea todo hasta aquí».

| | Anthropic | OpenAI | Gemini | AWS Bedrock | Fireworks |
|---|---|---|---|---|---|
| Breakpoints explícitos | Sí | No | Sí | Según proveedor | No |

**Ahorro medido** en las evaluaciones de Deep Agents: entre **49 % y 80 %** de coste de tokens (`claude-haiku-4-5` −77 %, `gpt-5.4-mini` −80 %, `gemini-3.5-flash` −49 %). Crece con la duración de la conversación.

### 4.4 Laboratorio 2 · *Prompt caching* en acción

🎓 **Teoría.** Archivo `python/m1/m1.4_scratch_agent_butler_extra_posh.py`: *system prompt* largo + herramienta `summon_tea`. `create_deep_agent` añade el *middleware* de *prompt caching* de Anthropic: marca con `cache_control: {type: "ephemeral", ttl: "5m"}` el **último bloque del mensaje de sistema** y la **última definición de herramienta** (Anthropic permite 4 marcadores por petición). La caché se indexa por **contenido exacto**, no por sesión: si la segunda petición coincide byte a byte y llega en **menos de 5 minutos** → *cache hit*.

💻 **Código** — *reconstrucción orientativa* (el fichero del repositorio no figura en el material; el *prompt* real es mucho más largo: la caché solo actúa por encima de un mínimo de tokens)

```python
"""Lección 4.4 · Reconstrucción: mayordomo con system prompt largo + herramienta summon_tea."""
from deepagents import create_deep_agent
from langchain_core.tools import tool

from models import model

# Reconstrucción: en el repositorio el prompt es extenso (la caché necesita un prefijo largo).
SYSTEM_PROMPT = (
    "Eres Sir Reginald, un mayordomo extremadamente elegante y flemático. "
    + "Cuidas hasta el último detalle del protocolo. " * 60
    + "Cuando el usuario quiera té, usa la herramienta summon_tea. Responde siempre en español."
)


@tool
def summon_tea(variedad: str) -> str:
    """Convoca una taza de té de la variedad indicada.

    Args:
        variedad: Variedad de té (p. ej. Earl Grey).
    """
    return f"Una taza de {variedad}, servida con la debida distinción."


agent = create_deep_agent(model=model, system_prompt=SYSTEM_PROMPT, tools=[summon_tea], name="mayordomo_posh")
result = agent.invoke({"messages": [{"role": "user", "content": "Tráeme un té, por favor."}]})
print(result["messages"][-1].text)
```

Ejecútalo **dos veces seguidas, sin cambios** (en menos de 5 minutos).

🔍 **Qué ha pasado.** En LangSmith, abre la llamada al LLM de cada ejecución y mira el campo `usage`: en la 1.ª ejecución todo se factura a precio completo; en la 2.ª, parte de los tokens se **leen de caché**.

### 4.5 Homework · Acotar el agente a un dominio

📝 Archivo `python/m1/m1.4_homework.py` (solución: `m1.4_homework_filled.py`, dominio plantas de interior).

- **TODO 1:** escribe un `SYSTEM_PROMPT` que limite el agente a **un dominio** (cocina, plantas, videojuegos retro, finanzas personales…) y le indique que **rechace o redirija** lo que quede fuera. No hace falta voz ni persona.
- **TODO 2:** invoca el agente con **dos peticiones**: una dentro del dominio y otra claramente fuera; imprime ambas respuestas y comprueba que rechaza la segunda.

💻 **Código** — esqueleto orientativo (*no es del curso*; el dominio es de ejemplo)

```python
"""Lección 4.5 · Esqueleto del homework: agente acotado a un dominio."""
from deepagents import create_deep_agent

from models import model

# TODO 1 · prompt que limita el dominio y manda rechazar/redirigir lo demás.
SYSTEM_PROMPT = (
    "Eres un asesor de cocina española. Solo respondes sobre cocina. Si te piden algo ajeno "
    "a la cocina, declina con amabilidad en una frase y ofrece ayudar con una receta. "
    "Responde en español."
)

agent = create_deep_agent(model=model, system_prompt=SYSTEM_PROMPT)

# TODO 2 · una petición dentro del dominio y otra claramente fuera.
for texto in ("¿Cómo se hace un buen sofrito?", "¿Quién ganó el Mundial de 2010?"):
    r = agent.invoke({"messages": [{"role": "user", "content": texto}]})
    print(f"👤 {texto}\n🤖 {r['messages'][-1].text}\n")
```

### 4.6 Quiz (respuestas)

📝

| # | Pregunta | Respuesta |
|---|---|---|
| 1 | ¿Dónde aparece `system_prompt` en la traza? | **C** · al inicio del mensaje de sistema, antes de lo que añada el *harness* |
| 2 | `SYSTEM_PROMPT = 'Eres un pirata.'` pero no hay tono pirata | **D** · se definió pero **nunca se pasó** a `create_deep_agent` |
| 3 | ¿Por qué ahorra más la caché en el turno 20 que en el 2? | **B** · el prefijo cacheado crece y se reutiliza |
| 4 | ¿Por qué la 2.ª ejecución lee de caché? | **A** · coincidencia por contenido exacto dentro de 5 min |
| 5 | Cambias solo `SYSTEM_PROMPT` (mayordomo → vaquero): ¿qué se mantiene? | **A** · el modelo y las herramientas |

⚠️ **Trampa clásica:** no basta con definir `SYSTEM_PROMPT`; hay que pasarlo con `system_prompt=SYSTEM_PROMPT`.

### 📌 Conceptos de la Lección 4

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| *System prompt* | Instrucciones que se reenvían en cada turno | `system_prompt="…"` |
| Persona / dominio / restricciones | Una sola cadena los controla, sin tocar tools ni modelo | `SYSTEM_PROMPT = (…)` |
| `name` | Nombre del agente (aparece en trazas) | `name="butler_agent"` |
| *Prompt caching* | Prefijo idéntico <5 min → lectura de caché (−49 % a −80 % de coste) | automático |
| *Cache breakpoint* | Marcador «cachea hasta aquí» (último bloque de sistema y última tool) | `cache_control: {type: "ephemeral", ttl: "5m"}` |

**Más:** [Customization](https://docs.langchain.com/oss/python/deepagents/customization) · [Context engineering](https://docs.langchain.com/oss/python/deepagents/context-engineering) · [Blog: prompt caching en Deep Agents](https://www.langchain.com/blog/deep-agents-prompt-caching)

---

## Lección 5 · Herramientas (Tools)

**Objetivos:** entender qué son las *tools* y cómo amplían al agente; conocer las herramientas **integradas**; definir una *tool* propia con `@tool`; entender el flujo `tool_calls` → `ToolMessage`; ver por qué las *tools* de **acción** necesitan salvaguardas (→ Lección 8).

### 5.1 Qué es una tool y cuáles trae el agente

🎓 **Teoría.** Una **tool** es una función que el agente puede invocar (consultar datos, ejecutar consultas, llamar a APIs, escribir archivos). Tú defines **qué hace**; el agente decide **cuándo** usarla y **con qué argumentos**.

**Herramientas integradas**

| Tool(s) | Qué hace |
|---|---|
| `ls`, `read_file`, `write_file`, `edit_file`, `delete` | Leer/escribir/borrar archivos en el directorio de trabajo |
| `glob`, `grep` | Buscar archivos por nombre o por contenido |
| `execute` | Ejecutar comandos de shell (requiere backend de sandbox) |
| `task` | Delegar en un subagente con contexto aislado |

- ⚠️ `delete` es **irreversible y recursivo** (borrar un directorio elimina todo su contenido). Solo existe en el SDK de **Python**.
- `write_todos` es **opcional**: se activa añadiendo `TodoListMiddleware` a `middleware` (Módulo 4).
- `read_file` envuelve las líneas en marcadores `@@ lines inicio-fin @@` en vez de numerarlas: **−15 %** de errores en `edit_file` y **−10 %** de tokens de entrada.
- El parámetro `tools` es **aditivo**: tus *tools* se suman a las integradas, nunca las sustituyen.

📘 **Comprobado al ejecutar** (`deepagents 0.7.32`, agente sin sandbox ni middleware extra): las *tools* que ve el modelo son exactamente `ls`, `read_file`, `write_file`, `edit_file`, `delete`, `glob`, `grep` y `task` (+ las tuyas). No aparecen `execute` ni `write_todos`. La documentación lo confirma: *«In addition to built-in tools for file management and subagent spawning, you can provide custom tools»* ([Customization](https://docs.langchain.com/oss/python/deepagents/customization)).

### 5.2 El flujo de una llamada a tool

🎓 **Teoría.** (1) El modelo emite un `AIMessage` con `tool_calls` (nombre + argumentos). (2) El ejecutor de herramientas corre la función Python. (3) El resultado vuelve al modelo como `ToolMessage`. (4) El modelo redacta la respuesta final. **El LLM nunca ejecuta código directamente.** `tool_calls` es una **lista**: pueden pedirse varias *tools* en el mismo turno (se ejecutan en paralelo si son independientes).

```
 AIMessage(tool_calls=[{name, args}])  ──►  función Python  ──►  ToolMessage(resultado)  ──►  respuesta final
```

### 5.3 Definir una tool con `@tool`

🎓 **Teoría.** El **nombre** de la función y las **anotaciones de tipo** forman el nombre y el esquema de la *tool*. El ***docstring*** es la descripción que lee el modelo para decidir cuándo usarla: es **la señal más importante**. Debe devolver un `str` o un valor serializable en JSON.

💻 **Código** — adaptado de los fragmentos de la lección (precios ficticios; el *docstring* va en español)

```python
"""Lección 5.3 · Definir una tool con @tool y registrarla en el agente."""
from deepagents import create_deep_agent
from langchain_core.tools import tool

from models import model


@tool
def get_stock_price(ticker: str) -> str:
    """Devuelve el último precio de cierre de un valor bursátil a partir de su símbolo.

    Args:
        ticker: Símbolo del valor (p. ej. AAPL).
    """
    precios_ficticios = {"AAPL": "189.42", "MSFT": "415.10"}
    precio = precios_ficticios.get(ticker.upper())
    return f"{ticker.upper()}: {precio}" if precio else f"No hay precio para {ticker}."


agent = create_deep_agent(
    model=model,
    tools=[get_stock_price],  # se COMBINAN con las integradas (no las sustituyen)
)

result = agent.invoke({"messages": [{"role": "user", "content": "¿A cuánto cotiza MSFT?"}]})
print(result["messages"][-1].text)
```

🔍 **Qué ha pasado.** En la traza verás un `AIMessage` con `tool_calls=[{"name": "get_stock_price", "args": {"ticker": "MSFT"}}]`, el `ToolMessage` con `MSFT: 415.10` y, por último, la respuesta redactada. ⚠️ Si el modelo no usa la *tool*, mejora el *docstring* y el *prompt* antes de culpar al modelo.

### 5.4 Laboratorio · Tool SQL sobre Chinook

🎓 **Teoría.** Archivo `python/m1/m1.5_scratch_agent_tools.py`; base de datos `python/m1/chinook.db` (tienda de música, 11 tablas). El agente es un **analista SQL** con una sola *tool* de solo lectura.

⚠️ El código siguiente está **reconstruido a partir de la descripción de la lección**; si difiere del fichero real del repositorio, **manda el del repositorio**. Se han cambiado dos cosas: la ruta de la base de datos (aquí `resources/Chinook.db`, relativa a la raíz del curso) y el idioma (*prompt* y *docstring* en español).

💻 **Código** — reconstrucción (necesita `resources/Chinook.db`; ver la Bienvenida, 4.3)

```python
"""Lección 5.4 · Agente analista SQL sobre la base de datos Chinook (reconstrucción)."""
import warnings

warnings.filterwarnings("ignore", category=DeprecationWarning)

from pathlib import Path

from deepagents import create_deep_agent
from langchain_community.utilities import SQLDatabase
from langchain_core.tools import tool

from models import model

# En el repositorio: Path(__file__).parent / "chinook.db". Aquí, relativa a la raíz del curso.
DB_PATH = Path("resources") / "Chinook.db"
db = SQLDatabase.from_uri(f"sqlite:///{DB_PATH.as_posix()}")

SYSTEM_PROMPT = """Eres un analista SQL con acceso a la base de datos Chinook de una tienda de música.

Reglas:
- Usa read_sql para las consultas SELECT.
- No modifiques la base de datos.
- Si una herramienta devuelve un error, corrige el SQL y vuelve a intentarlo.
- Muestra tu SQL en la respuesta final y responde en español.
"""


@tool
def read_sql(query: str) -> str:
    """Ejecuta una consulta SELECT de solo lectura sobre la base de datos Chinook (tienda de música).

    Args:
        query: Consulta SQL SELECT.
    """
    try:
        return str(db.run(query))
    except Exception as e:  # se devuelve el error al agente para que corrija el SQL
        return f"Error: {e}"


agent = create_deep_agent(
    model=model,
    name="SQL_Agent",
    tools=[read_sql],
    system_prompt=SYSTEM_PROMPT,
)

result = agent.invoke({"messages": [{"role": "user", "content": "¿Qué cinco géneros tienen más pistas?"}]})

print(result["messages"][-1].content)
```

🔍 **Qué ha pasado.** El agente llama a `read_sql`, revisa el resultado y responde con los **5 géneros con más pistas más el SQL usado**. En LangSmith verás el `AIMessage` con `tool_calls` y el `ToolMessage` de vuelta. **Ampliaciones propuestas por el curso:** una *tool* que llame a una API REST (`requests.get`) o una *tool* de acción (Slack, calendario, hoja de cálculo).

📘 **Comprobado al ejecutar.** Sobre tu `Chinook.db` real, la consulta `SELECT g.Name, COUNT(*) … GROUP BY g.Name ORDER BY 2 DESC LIMIT 5` devuelve Rock (1297), Latin (579), Metal (374), Alternative & Punk (332) y Jazz (130). En el [ejemplo final](#ejemplo-final-integrador-del-módulo-1) la *tool* abre la base en **solo lectura** (`mode=ro`) con `sqlite3`: así la garantía no depende solo del *prompt*.

### 5.5 Quiz (respuestas)

📝

| # | Pregunta | Respuesta |
|---|---|---|
| 1 | `tools=[mi_tool]` y `read_file`/`edit_file` | **A** · se fusionan; ambas disponibles |
| 2 | ¿Qué produce el LLM al decidir usar una tool? | **D** · `AIMessage` con lista `tool_calls` |
| 3 | ¿Qué ve el modelo antes de decidir? | **B** · nombre, descripción y esquema de argumentos |
| 4 | ¿Qué devuelve `read_sql` al modelo? | **B** · un `ToolMessage` con el resultado |
| 5 | ¿Por qué las tools de acción necesitan salvaguardas? | **B** · pueden cambiar estado externo o ser irreversibles |

### 5.6 Homework

📝 Archivo `python/m1/m1.5_homework.py` (solución: `m1.5_homework_filled.py`).

- **TODO 1:** escribe una *tool* con `@tool` sobre un tema libre (juego, serie, discografía, *trivia* local) usando un **diccionario** con datos; sin APIs ni claves.
- **TODO 2:** escribe un *system prompt* con **personalidad** que indique llamar a la *tool* antes de responder.

💻 **Código** — esqueleto orientativo (*no es del curso*)

```python
"""Lección 5.6 · Esqueleto del homework: tool con diccionario + prompt con personalidad."""
from deepagents import create_deep_agent
from langchain_core.tools import tool

from models import model

DISCOGRAFIA = {  # TODO 1 · datos propios, sin APIs ni claves
    "Abbey Road": "1969 · último disco grabado por The Beatles",
    "Let It Be": "1970 · último disco publicado por The Beatles",
}


@tool
def buscar_disco(titulo: str) -> str:
    """Devuelve el año y un dato curioso de un disco de la discografía.

    Args:
        titulo: Título exacto del disco.
    """
    return DISCOGRAFIA.get(titulo, f"No tengo el disco «{titulo}».")


# TODO 2 · personalidad + obligación de llamar a la tool antes de responder.
SYSTEM_PROMPT = (
    "Eres un dependiente de discos entusiasta y un poco bromista. ANTES de responder sobre "
    "un disco, llama SIEMPRE a buscar_disco. Responde en español."
)

agent = create_deep_agent(model=model, tools=[buscar_disco], system_prompt=SYSTEM_PROMPT)
r = agent.invoke({"messages": [{"role": "user", "content": "¿De cuándo es Abbey Road?"}]})
print(r["messages"][-1].text)
```

### 📌 Conceptos de la Lección 5

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Tool | Función que el agente decide cuándo llamar | `@tool` |
| Tools integradas | Archivos (`ls`, `read_file`, `write_file`, `edit_file`, `delete`, `glob`, `grep`), `execute`, `task` | — |
| `tools` aditivo | Se suman a las integradas | `tools=[a, b]` |
| *Docstring* | Descripción que lee el modelo: la señal más importante | `"""Devuelve …"""` |
| `tool_calls` → `ToolMessage` | Flujo de ejecución; el LLM nunca ejecuta código | — |
| `delete` | Irreversible y recursivo; solo en Python | — |
| `@@ lines a-b @@` | Marcadores de `read_file`: −15 % errores en `edit_file`, −10 % tokens | — |

**Más:** [Customization](https://docs.langchain.com/oss/python/deepagents/customization) · [text-to-sql-agent (ejemplo)](https://github.com/langchain-ai/deepagents/tree/main/examples/text-to-sql-agent) · [Chinook](https://github.com/lerocha/chinook-database)

---

## Lección 6 · MCP (Model Context Protocol)

**Objetivos:** entender qué es MCP; conectar un agente a servidores MCP remotos con `langchain-mcp-adapters`; filtrar herramientas con *allowlist*/*denylist*; conocer los transportes; (opcional) el flujo OAuth completo contra el MCP de GitHub.

### 6.1 Qué es MCP y cómo llega al agente

🎓 **Teoría.** **MCP** es un protocolo abierto que estandariza cómo las aplicaciones dan herramientas y contexto a los LLM: un servidor MCP expone una interfaz consistente a la que cualquier cliente compatible se conecta. `langchain-mcp-adapters` envuelve cada *tool* MCP como `BaseTool` de LangChain → para el agente es **idéntica** a una *tool* local. Se conecta con `MultiServerMCPClient` (diccionario con nombre de servidor, transporte y URL); `get_tools()` devuelve la lista que se pasa a `create_deep_agent`.

| Transporte | Uso |
|---|---|
| `stdio` | Servidor como subproceso local (claves `command`/`args`) |
| `streamable_http` / `http` | Estándar actual para servidores remotos (`http` es alias) |
| `sse` | Antiguo y **deprecado** desde 2025-03-26; solo servidores heredados |

Por defecto cada llamada a *tool* abre y cierra sesión. Para servidores **con estado o autenticados**: `client.session()`. **OAuth:** autenticación (quién eres) + autorización (permisos concretos, p. ej. `repo`).

### 6.2 Laboratorio 1 · Servidor de documentación de LangChain

🎓 **Teoría.** Archivo `python/m1/m1.6_agent_mcp.py`; servidor `https://docs.langchain.com/mcp` (transporte `http`). Esquema (no literal): crea el cliente, `await client.get_tools()`, imprime nombre y descripción de cada *tool*, filtra con `ALLOWED`, crea el agente y pregunta **explícitamente** por MCP usando la *tool* de documentación.

⚠️ Reconstrucción a partir del esquema de la lección (el fichero del repositorio no figura en el material).

💻 **Código** — reconstrucción (necesita internet)

```python
"""Lección 6.2 · Agente con las tools de un servidor MCP remoto (reconstrucción)."""
import asyncio

from deepagents import create_deep_agent
from langchain_mcp_adapters.client import MultiServerMCPClient

from models import model

# Allowlist: solo las tools de esta lista llegan al agente.
ALLOWED = {"search_docs_by_lang_chain"}


async def main() -> None:
    """Conecta con el MCP de documentación de LangChain y consulta al agente."""
    client = MultiServerMCPClient(
        {"docs-langchain": {"transport": "http", "url": "https://docs.langchain.com/mcp"}}
    )
    tools = await client.get_tools()  # asíncrono: por eso todo el flujo es async
    print(f"docs-langchain: {len(tools)} tool(s)")
    for t in tools:
        print(" ", t.name)

    tools = [t for t in tools if t.name in ALLOWED]

    agent = create_deep_agent(model=model, tools=tools)
    # Si el agente responde sin usar la tool MCP, pide EXPLÍCITAMENTE que la use.
    result = await agent.ainvoke(
        {"messages": [{"role": "user", "content": "Usa la herramienta de documentación para explicar qué es MCP en LangChain."}]}
    )
    print(result["messages"][-1].text)


asyncio.run(main())
```

🔍 **Qué ha pasado.** Salida esperada de la primera parte:

```
docs-langchain: 2 tool(s)
  search_docs_by_lang_chain
  query_docs_filesystem_docs_by_lang_chain
```

Revisa en LangSmith que el agente llama a `search_docs_by_lang_chain` una o más veces.

📘 **Comprobado al ejecutar** (`langchain-mcp-adapters 0.3.2`, 27-10-2026): el transporte `"http"` se acepta como en el curso, pero el servidor **ya no expone dos herramientas sino tres**: `search_docs_by_lang_chain`, `query_docs_filesystem_docs_by_lang_chain` y `submit_feedback`. Por eso el `print` mostrará `3 tool(s)`. Es un buen ejemplo de para qué sirve la *allowlist*: `submit_feedback` **envía** información al servicio y no quieres que tu agente la llame por su cuenta.

### 6.3 Filtrar herramientas (*allowlist* / *denylist*)

🎓 **Teoría.** Restringe qué *tools* ve el agente: con una **allowlist** solo pasan las listadas; con una **denylist**, todas menos las bloqueadas.

💻 **Código**

```python
"""Lección 6.3 · Filtrar las tools de un servidor MCP (tras get_tools())."""
BLOCKED = {"submit_feedback"}  # ejemplo de denylist: la tool que ENVÍA feedback al servicio


def filtrar(tools: list, permitidas: set | None = None, bloqueadas: set | None = None) -> list:
    """Aplica una allowlist y/o una denylist a una lista de tools MCP.

    Args:
        tools: Tools devueltas por ``client.get_tools()``.
        permitidas: Si se indica, solo pasan estas (allowlist).
        bloqueadas: Si se indica, se quitan estas (denylist).

    Returns:
        Lista filtrada de tools.
    """
    if permitidas is not None:
        tools = [t for t in tools if t.name in permitidas]
    if bloqueadas is not None:
        tools = [t for t in tools if t.name not in bloqueadas]
    return tools
```

### 6.4 Laboratorio opcional · MCP con OAuth (GitHub) — avanzado

🎓 **Teoría.** Servidor `https://api.githubcopilot.com/mcp/` (puede requerir acceso a GitHub Copilot/MCP). Se registra una **OAuth App** una sola vez (registro estático de cliente) en `github.com/settings/developers → New OAuth App`:

| Campo | Valor |
|---|---|
| Application name | `LCA-DA-Course-MCP` |
| Homepage URL | `http://localhost` |
| Authorization callback URL | `http://127.0.0.1:8765/` (con la barra final) |

*Register application* → *Generate a new client secret* (solo se muestra una vez) → ponlo en el `.env` de la raíz:

```bash
GITHUB_CLIENT_ID=tu_client_id
GITHUB_CLIENT_SECRET=tu_client_secret
```

En el repositorio: `python m1/gh_auth/github_agent.py` (usa `client.session("github")` + `load_mcp_tools(session)`; guarda el token en `.m1_github_token`). Salida esperada: `github: 44 tool(s) available` y el agente lista tu usuario y repositorios. **El código de estos ficheros no figura en el material de origen**, así que no se reproduce aquí.

**Flujo «bajo el capó»** (`step1.py`, `step2.py`, `step3.py`):

| Paso | Qué ocurre |
|---|---|
| 1 | Sondeo → `401` con `WWW-Authenticate` y metadatos del servidor de autorización |
| 2 | Consentimiento en el navegador con **PKCE** (`code_verifier` / `code_challenge` S256) y *callback* en `127.0.0.1:8765` |
| 3 | Canje del código por `access_token` (`gho_…`) y reintento de la llamada con `Authorization: Bearer`. Ejecuta el paso 3 **justo después** del 2 (el código caduca en minutos) |

⚠️ **Fallos típicos:** puerto 8765 ocupado (`lsof -i :8765` + `kill`), *timeout* de 5 min (no uses un entorno remoto), faltan variables en el `.env`, token obsoleto (`rm .m1_github_token`), cuenta equivocada en el navegador.

### 6.5 Quiz (respuestas)

📝

| # | Pregunta | Respuesta |
|---|---|---|
| 1 | ¿Cómo expone `langchain-mcp-adapters` las tools? | **D** · como objetos estándar de LangChain (`BaseTool`) |
| 2 | ¿Qué devuelve `get_tools()`? | **A** · lista de tools de LangChain de los servidores configurados |
| 3 | ¿Por qué `ALLOWED = {"search_docs_by_lang_chain"}`? | **B** · restringe qué tools ve el agente |
| 4 | ¿Cuándo hace falta `client.session()`? | **A** · conexión persistente y autenticada (p. ej. OAuth) |

### 6.6 Homework · Otro servidor MCP

📝 Archivo `python/m1/m1.6_homework.py` (solución: `m1.6_homework_filled.py`, usa DeepWiki `ask_question`; ⚠️ hoy esa *tool* se llama `ask_wiki_question`). Servidores sugeridos sin autenticación: **DeepWiki** `https://mcp.deepwiki.com/mcp` y **X Docs** `https://docs.x.com/mcp`.

- **TODO 1:** construye y devuelve la lista de *tools* filtrada de un servidor.
- **TODO 2:** escribe una pregunta propia del dominio del servidor (no «¿qué es MCP?»).

💻 **Código** — esqueleto orientativo (*no es del curso*)

```python
"""Lección 6.6 · Esqueleto del homework: otro servidor MCP (DeepWiki, sin autenticación)."""
import asyncio

from deepagents import create_deep_agent
from langchain_mcp_adapters.client import MultiServerMCPClient

from models import model


async def obtener_tools() -> list:
    """TODO 1 · Devuelve las tools de DeepWiki filtradas con una allowlist."""
    client = MultiServerMCPClient({"deepwiki": {"transport": "http", "url": "https://mcp.deepwiki.com/mcp"}})
    tools = await client.get_tools()
    # La lección usa «ask_question»; hoy el servidor expone «ask_wiki_question» (comprobado el 27-10-2026).
    return [t for t in tools if t.name in {"ask_wiki_question", "ask_question"}]


async def main() -> None:
    tools = await obtener_tools()
    agent = create_deep_agent(model=model, tools=tools)
    # TODO 2 · pregunta propia del dominio del servidor (un repositorio de GitHub).
    pregunta = "Sobre el repositorio langchain-ai/deepagents, ¿qué backends de archivos existen?"
    r = await agent.ainvoke({"messages": [{"role": "user", "content": pregunta}]})
    print(r["messages"][-1].text)


asyncio.run(main())
```

Errores `Failed to multipart ingest runs` / `403` de LangSmith: no afectan, la respuesta se imprime igual. Si DeepWiki tarda minutos, es la primera indexación del repositorio. **Extensión:** dos servidores a la vez en un mismo `MultiServerMCPClient`.

📘 **Ampliación oficial.** La documentación actual de LangChain presenta una API nueva y más corta, `langchain.mcp.MCPAdapter` (beta; `pip install "langchain[mcp]"`, `langchain>=1.4.0`), que infiere el transporte: una URL `http(s)` va por *streamable HTTP* y un `Path` a un script se lanza por *stdio* ([MCP](https://docs.langchain.com/oss/python/langchain/mcp)). El curso usa `langchain-mcp-adapters` (`MultiServerMCPClient`), que sigue funcionando (comprobado); si algún día se retira, esa es la ruta de migración.

### 📌 Conceptos de la Lección 6

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| MCP | Protocolo abierto para dar tools y contexto a los LLM | — |
| `MultiServerMCPClient` | Cliente que conecta con varios servidores MCP | `MultiServerMCPClient({"nombre": {…}})` |
| `get_tools()` | Devuelve las tools como `BaseTool` (asíncrono) | `tools = await client.get_tools()` |
| Transportes | `stdio` (local), `http`/`streamable_http` (remoto), `sse` (deprecado) | `{"transport": "http", "url": …}` |
| Allowlist / denylist | Filtrar qué tools ve el agente | `[t for t in tools if t.name in ALLOWED]` |
| `client.session()` | Sesión persistente para servidores autenticados o con estado | `async with client.session("github")` |
| OAuth + PKCE | Autenticación y autorización con `code_challenge` S256 | `GITHUB_CLIENT_ID` / `GITHUB_CLIENT_SECRET` |

**Más:** [Guía MCP (Python)](https://docs.langchain.com/oss/python/langchain/mcp) · [Especificación MCP](https://spec.modelcontextprotocol.io/) · [Servidores MCP](https://github.com/modelcontextprotocol/servers) · [langchain-mcp-adapters](https://github.com/langchain-ai/langchain-mcp-adapters)

---

## Lección 7 · Mensajes, hilos y checkpointers

**Objetivos:** entender **mensajes**, **hilos** (*threads*) y **checkpointers**; comprobar que un mismo `thread_id` conserva el historial y otro empieza de cero; diseñar un escenario propio que demuestre persistencia, aislamiento y alcance del *checkpointer*.

### 7.1 Los tres conceptos

🎓 **Teoría.**

- **Mensajes:** el agente recibe y devuelve una lista (el historial). Tipos: mensaje de usuario, `AIMessage` (texto o `tool_calls`), `ToolMessage`. La respuesta final suele ser `result["messages"][-1]`.
- **Hilo:** conversación continua identificada por `thread_id` en `config`. Mismo hilo → historial compartido; hilo distinto → historial separado.
- **Checkpointer:** guarda el estado del hilo entre llamadas. Sin él no hay dónde guardar el historial. En local: `MemorySaver` (solo vive en el proceso actual). En producción, infraestructura persistente. También permite **pausar y reanudar** flujos (Lección 8).

### 7.2 Laboratorio · persistencia y aislamiento

🎓 **Teoría.** Archivo `python/m1/m1.7_messages_threads_checkpointers.py`. Dos hilos con el mismo agente: el A recibe un dato y debe recordarlo; el B no.

⚠️ Código **reconstruido a partir de los fragmentos de la lección**; si difiere del repositorio, manda el del repositorio.

💻 **Código** — reconstrucción (traducido el dato de la conversación)

```python
"""Lección 7.2 · Mensajes, hilos y checkpointers (reconstrucción)."""
from deepagents import create_deep_agent
from langgraph.checkpoint.memory import MemorySaver

from models import model

agent = create_deep_agent(
    model=model,
    checkpointer=MemorySaver(),  # sin checkpointer no hay dónde guardar el historial
)

# El thread_id identifica la conversación.
thread_a = {"configurable": {"thread_id": "m1-7-thread-a"}}
thread_b = {"configurable": {"thread_id": "m1-7-thread-b"}}

# Hilo A, turno 1
agent.invoke(
    {"messages": [{"role": "user", "content": "Recuerda que mi color favorito es el azul."}]},
    config=thread_a,
)

# Hilo A, turno 2 (debe recordar el color)
result = agent.invoke(
    {"messages": [{"role": "user", "content": "¿Cuál es mi color favorito?"}]},
    config=thread_a,
)
print(result["messages"][-1].content)

# Hilo B (historial separado; no debe recordar)
result = agent.invoke(
    {"messages": [{"role": "user", "content": "¿Cuál es mi color favorito?"}]},
    config=thread_b,
)
print(result["messages"][-1].content)
```

🔍 **Qué ha pasado.** El hilo A responde «azul»; el hilo B no sabe el color. Comprueba ambas trazas en LangSmith.

### 7.3 Quiz (respuestas)

📝

| # | Pregunta | Respuesta |
|---|---|---|
| 1 | ¿Qué contiene `result['messages']`? | **B** · historial de la ejecución (usuario, asistente, herramientas) |
| 2 | ¿Qué identifica un `thread_id`? | **C** · una conversación / estado de ejecución guardado |
| 3 | ¿Por qué añadir un checkpointer? | **A** · guardar el estado del hilo entre llamadas |
| 4 | Pregunta de seguimiento con otro `thread_id` | **B** · empieza con estado separado; no hereda mensajes |

### 7.4 Homework · tres demostraciones

📝 Archivo `python/m1/m1.7_homework.py` (solución: `m1.7_homework_filled.py`, ejemplo de una iguana). Diseña un escenario que demuestre las **tres** cosas:

1. **Persistencia** dentro del mismo hilo entre `invoke()` separados.
2. **Aislamiento:** otro `thread_id` no recuerda el dato.
3. **Alcance del checkpointer:** un **agente nuevo con un `MemorySaver` nuevo**, preguntando por el `thread_id` de A, tampoco recuerda → la persistencia vive en la **instancia de `MemorySaver`**, no en la cadena `thread_id`.

**TODO 1:** elige un dato a recordar y configura ≥ 2 hilos. **TODO 2:** ejecuta los turnos que lo demuestren.

💻 **Código** — esqueleto orientativo (*no es del curso*; el [ejemplo final](#ejemplo-final-integrador-del-módulo-1) trae `demo_hilos`, que demuestra las tres)

```python
"""Lección 7.4 · Esqueleto del homework: persistencia, aislamiento y alcance."""
from deepagents import create_deep_agent
from langgraph.checkpoint.memory import MemorySaver

from models import model

P = {"messages": [{"role": "user", "content": "¿Cómo se llama mi mascota?"}]}
agent = create_deep_agent(model=model, checkpointer=MemorySaver())
hilo_a = {"configurable": {"thread_id": "iguana-a"}}
hilo_b = {"configurable": {"thread_id": "iguana-b"}}

# TODO 1 · dato a recordar (hilo A)
agent.invoke({"messages": [{"role": "user", "content": "Mi iguana se llama Godzilla."}]}, config=hilo_a)

# TODO 2 · las tres demostraciones
print("1) mismo hilo     :", agent.invoke(P, config=hilo_a)["messages"][-1].text)
print("2) otro thread_id :", agent.invoke(P, config=hilo_b)["messages"][-1].text)
nuevo = create_deep_agent(model=model, checkpointer=MemorySaver())
print("3) agente nuevo   :", nuevo.invoke(P, config=hilo_a)["messages"][-1].text)
```

📘 **Comprobado al ejecutar:** en `langgraph 1.2.18`, `MemorySaver` es un alias de `InMemorySaver` (`MemorySaver is InMemorySaver` → `True`); la documentación actual usa el segundo nombre.

### 📌 Conceptos de la Lección 7

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Mensajes | Historial del agente: usuario, `AIMessage`, `ToolMessage` | `result["messages"]` |
| Hilo | Conversación identificada por `thread_id` | `config={"configurable": {"thread_id": "…"}}` |
| Checkpointer | Guarda el estado del hilo entre llamadas; permite pausar y reanudar | `checkpointer=MemorySaver()` |
| Alcance | La persistencia vive en la **instancia** del checkpointer, no en la cadena `thread_id` | agente nuevo + `MemorySaver()` nuevo = sin memoria |
| Producción | `MemorySaver` solo vive en el proceso; usa infraestructura persistente | — |

**Más:** persistencia/checkpointers de LangGraph ([docs.langchain.com](https://docs.langchain.com/oss/python/langgraph/persistence)).

---

## Lección 8 · Human-in-the-Loop (HITL)

**Objetivos:** pausar al agente **antes** de una acción sensible (enviar un correo, modificar una BD, borrar un archivo) para que una persona **apruebe, edite, rechace o responda**; permitir que la ejecución quede suspendida mientras espera.

### 8.1 Las piezas

🎓 **Teoría.**

| Pieza | Función |
|---|---|
| `interrupt_on` | Qué *tools* requieren revisión humana antes de ejecutarse |
| `checkpointer` | Guarda el estado pausado (`MemorySaver()` en local) |
| `thread_id` | Identifica el estado guardado; **al reanudar debe ser el mismo** |
| `Command(resume=...)` | Continúa la ejecución pausada con la decisión humana |

**Tipos de decisión (`allowed_decisions`)**

| Decisión | Efecto |
|---|---|
| `approve` | Ejecuta con los argumentos originales |
| `edit` | Modifica los argumentos antes de ejecutar (p. ej. cambiar el destinatario) |
| `reject` | No ejecuta y devuelve al agente un mensaje de rechazo |
| `respond` | Devuelve el mensaje humano como resultado sintético de la *tool*, **sin ejecutarla** (para *tools* tipo «preguntar al usuario») |

⚠️ **Nunca uses `respond` para bloquear *tools* con efectos secundarios** (`send_email`, `delete_file`): el modelo lo interpretaría como éxito. Para bloquear usa `reject`.
⚠️ Al **editar** argumentos, hazlo con moderación: cambios grandes pueden hacer que el modelo replantee su estrategia.

### 8.2 Laboratorio 1 · Revisar una tool de correo

🎓 **Teoría.** Archivo `python/m1/m1.8_hitl.py`; la *tool* `send_email` es un ***mock***: no envía nada. Se invoca con `version="v2"`; mientras `result.interrupts` no esté vacío, se muestra la petición pendiente, se pide una decisión y se reanuda con `Command(resume={"decisions": […]})`.

⚠️ Código **reconstruido a partir de los fragmentos de la lección** (el `model` y el *prompt* los define el repositorio; aquí se ajustan a tu `models.py`).

💻 **Código** — reconstrucción (interactivo: contesta por teclado)

```python
"""Lección 8.2 · Aprobación humana de una tool de correo (reconstrucción)."""
from deepagents import create_deep_agent
from langchain_core.tools import tool
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

from models import model

SYSTEM_PROMPT = "Eres un asistente que envía correos por el usuario. Escribe siempre en español."


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Envía un correo electrónico a un destinatario (simulado: no se envía nada real).

    Args:
        to: Dirección del destinatario.
        subject: Asunto.
        body: Cuerpo del mensaje.
    """
    return f"Correo enviado a {to} con asunto {subject!r}. Cuerpo: {body}"


agent = create_deep_agent(
    model=model,
    tools=[send_email],
    system_prompt=SYSTEM_PROMPT,
    interrupt_on={"send_email": True},  # esta tool SE PAUSA antes de ejecutarse
    checkpointer=MemorySaver(),         # obligatorio para poder pausar y reanudar
)

config = {"configurable": {"thread_id": "m1-8-hitl-demo"}}

result = agent.invoke(
    {"messages": [{"role": "user", "content": "Envía un correo a jane@example.com diciendo que llegaré 10 minutos tarde."}]},
    config=config,
    version="v2",
)

while result.interrupts:
    pending = result.interrupts[0].value
    decisions = []
    for req in pending["action_requests"]:
        print(f"\nSe requiere aprobación para {req['name']}:")
        print(req["args"])

        choice = input("\n¿Aprobar, editar o rechazar? (approve/edit/reject): ").strip().lower()
        if choice in ("approve", "yes", "y"):
            decisions.append({"type": "approve"})
        elif choice in ("edit", "e"):
            edited_args = dict(req["args"])
            edited_args["body"] = input("Nuevo cuerpo del correo: ")
            decisions.append({"type": "edit", "edited_action": {"name": req["name"], "args": edited_args}})
        else:
            decisions.append({"type": "reject", "message": "El usuario rechazó este borrador."})

    # MISMO config (mismo thread_id) para que el checkpointer encuentre el estado pausado.
    result = agent.invoke(Command(resume={"decisions": decisions}), config=config, version="v2")

print(result.value["messages"][-1].text)
```

🔍 **Qué ha pasado.** (1) El agente prepara la llamada a `send_email` y **se pausa** antes de ejecutarla (`result.interrupts`). (2) Cada decisión humana se reenvía con `Command(resume=…)`. (3) Con `approve` el correo «se envía»; con `edit` se ejecuta con tus argumentos; con `reject` el agente recibe el rechazo y suele proponer un **nuevo borrador** (otra interrupción). **Ejercicio:** ejecútalo **3 veces** probando `approve`, `edit` (con nuevo cuerpo) y `reject`; debe verse la *tool* pendiente antes de cada decisión; compara en LangSmith.

📘 **Comprobado al ejecutar** (`deepagents 0.7.32`): con `version="v2"` la respuesta es un `GraphOutput` con `.interrupts` y `.value` (el diccionario de estado, de ahí `result.value["messages"]`). Sin `version`, la respuesta es un diccionario con la clave `__interrupt__`, que es lo que usa la documentación oficial: `result.get("__interrupt__")` y `result["__interrupt__"][0].value` ([Human-in-the-loop](https://docs.langchain.com/oss/python/deepagents/human-in-the-loop)). Ambas formas son válidas. Con `interrupt_on={"send_email": True}` las decisiones permitidas que se envían al revisor son `approve`, `edit`, `reject` y `respond`; si quieres restringirlas, usa un diccionario con `allowed_decisions`.

### 8.3 Laboratorio 2 · Preguntar al usuario con `respond`

🎓 **Teoría.** Archivo `python/m1/m1.8_hitl_respond.py` (solo Python; requiere `questionary` para el menú). Idea central: **decisiones restringidas por *tool***. El cuerpo de `ask_user(question, choices)` es un **marcador**: la *tool* nunca se ejecuta, la respuesta humana ocupa su lugar. Imponer la restricción por *framework* es **más fiable** que pedirla en el *prompt*. `questionary.select(...)` da un menú con flechas en la terminal; podría sustituirse por un formulario web o un botón de Slack sin cambiar la lógica.

Escenario del curso: «Escribe a professor.weng@university.edu que llegaré tarde…»: primero pregunta si disculparse o pedir una prórroga; después redacta el correo, que pasa por la revisión de `send_email`.

💻 **Código** — la configuración clave (del curso) y la estructura del bucle (reconstrucción, con `input()` en lugar de `questionary`)

```python
"""Lección 8.3 · Decisiones restringidas por tool: ask_user solo admite «respond»."""
from typing import List

from deepagents import create_deep_agent
from langchain_core.tools import tool
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

from models import model


@tool
def ask_user(question: str, choices: List[str]) -> str:
    """Pregunta algo al usuario ofreciendo opciones.

    Args:
        question: Pregunta que se mostrará.
        choices: Opciones sugeridas.
    """
    # Marcador: nunca se ejecuta; la decisión «respond» ocupa su lugar.
    raise RuntimeError("ask_user solo se resuelve con una decisión 'respond'.")


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Envía un correo electrónico (simulado).

    Args:
        to: Destinatario.
        subject: Asunto.
        body: Cuerpo.
    """
    return f"Correo enviado a {to}: {subject}"


agent = create_deep_agent(
    model=model,
    tools=[ask_user, send_email],
    system_prompt=(
        "Antes de redactar, pregunta con ask_user si el usuario debe disculparse o pedir una "
        "prórroga. Después redacta y envía el correo. Escribe en español."
    ),
    interrupt_on={
        "ask_user": {"allowed_decisions": ["respond"]},
        "send_email": {"allowed_decisions": ["approve", "edit", "reject"]},
    },
    checkpointer=MemorySaver(),
)

config = {"configurable": {"thread_id": "m1-8-respond"}}
result = agent.invoke(
    {"messages": [{"role": "user", "content": "Escribe a profesor.weng@universidad.es que llegaré tarde a su clase."}]},
    config=config,
    version="v2",
)

while result.interrupts:
    decisions = []
    for req in result.interrupts[0].value["action_requests"]:
        if req["name"] == "ask_user":
            # Un menú con flechas (questionary.select) iría aquí; con input() sirve igual.
            opciones = req["args"].get("choices", [])
            print(req["args"]["question"], opciones)
            decisions.append({"type": "respond", "message": input("Tu elección: ")})
        else:  # send_email → mismo manejo que el laboratorio 1
            print(req["args"])
            decisions.append({"type": "approve"})
    result = agent.invoke(Command(resume={"decisions": decisions}), config=config, version="v2")

print(result.value["messages"][-1].text)
```

### 8.4 Quiz (respuestas)

📝

| # | Pregunta | Respuesta |
|---|---|---|
| 1 | `interrupt_on` | **B** · nombra las llamadas que deben pausarse para revisión humana |
| 2 | ¿Por qué HITL necesita checkpointer? | **A** · guardar el estado pausado y reanudarlo |
| 3 | ¿Por qué el mismo `thread_id` al reanudar? | **B** · para que el checkpointer encuentre el estado |
| 4 | `Command(resume=...)` | **B** · continúa la ejecución con la decisión humana |
| 5 | Editar una llamada | **B** · se ejecuta con los argumentos revisados |
| 6 | Rechazar | **B** · no se ejecuta y el agente recibe un resultado de cancelación |

### 8.5 Homework · tu propia tool de acción

📝 Archivo `python/m1/m1.8_homework.py` (solución: `m1.8_homework_filled.py`, *tool* `post_tweet`).

- **TODO 1:** define una *tool* `@tool` con efecto secundario (tuit, reservar sala, borrar archivo…). Puede devolver un `str` de confirmación.
- **TODO 2:** configura `interrupt_on` con tu propia lista `allowed_decisions` y escribe *system prompt* + petición inicial que lleven al modelo a proponer la *tool*. Prueba un camino de aprobación/edición y otro de rechazo.
- **Extensión opcional:** pedir revisión solo cuando los argumentos sean arriesgados con un predicado `when` dentro de `interrupt_on` (ej. `send_message(channel, content)` donde `#alerts` es arriesgado). Si no interrumpe, comprueba que el modelo llamó a la *tool*.

💻 **Código** — esqueleto orientativo (*no es del curso*) con la extensión del predicado `when`

```python
"""Lección 8.5 · Esqueleto del homework: tool de acción + interrupción condicional."""
from deepagents import create_deep_agent
from langchain_core.tools import tool
from langgraph.checkpoint.memory import MemorySaver

from models import model


@tool
def send_message(channel: str, content: str) -> str:
    """Envía un mensaje a un canal (simulado).

    Args:
        channel: Canal de destino (p. ej. #general o #alerts).
        content: Texto del mensaje.
    """
    return f"Mensaje enviado a {channel}: {content}"


agent = create_deep_agent(
    model=model,
    tools=[send_message],
    system_prompt="Eres un asistente de comunicación interna. Usa send_message para publicar. Español.",
    interrupt_on={
        "send_message": {
            "allowed_decisions": ["approve", "edit", "reject"],
            # Solo se interrumpe si el canal es #alerts; en los demás se aprueba solo.
            "when": lambda req: req.tool_call["args"].get("channel") == "#alerts",
        }
    },
    checkpointer=MemorySaver(),
)
```

📘 **Verificado en el código de LangChain** (`InterruptOnConfig`, instalado con el entorno): el predicado `when` recibe un `ToolCallRequest` (`req.tool_call["args"]`) y debe devolver lo **mismo** al reanudar; si devuelve `False` al reanudar, la respuesta del revisor se ignora y la *tool* se ejecuta aunque la hubiera rechazado.

### 📌 Conceptos de la Lección 8

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| `interrupt_on` | Qué tools se pausan antes de ejecutarse | `interrupt_on={"send_email": True}` |
| `allowed_decisions` | Decisiones permitidas por tool | `{"allowed_decisions": ["respond"]}` |
| `approve` / `edit` / `reject` | Ejecutar tal cual / con args editados / cancelar | `{"type": "edit", "edited_action": {"name", "args"}}` |
| `respond` | Resultado sintético de la tool, **sin ejecutarla**; solo para «preguntar al usuario» | `{"type": "respond", "message": "…"}` |
| Checkpointer + `thread_id` | Guardan y recuperan el estado pausado | `checkpointer=MemorySaver()` |
| `Command(resume=…)` | Reanuda con las decisiones (una por acción, en orden) | `Command(resume={"decisions": […]})` |
| `result.interrupts` | Pausas pendientes (`version="v2"`) | `result.interrupts[0].value["action_requests"]` |
| `when` | Interrumpir solo si los argumentos son arriesgados | `"when": lambda req: …` |

**Más:** [HITL (Deep Agents)](https://docs.langchain.com/oss/python/deepagents/human-in-the-loop)

---

## Test Your Skills · Construye un persona «juez»

**Objetivo:** unir todo el Módulo 1 en un **test de personalidad** que te asigna un producto real de LangChain según tu estilo.

**Flujo:** quiz de 8 preguntas → un agente con tu persona suma rasgos → asigna producto (`PRODUCT_MATCHES`) → apruebas/editas/rechazas la «publicación» en X (simulada, no sale de tu terminal) → la tarjeta se muestra en ASCII y se guarda en `output/`.

**Archivo de trabajo:** `python/m1/Practice/judge_card_practice.py` · solución: `judge_card_practice_filled.py`. Helpers ya hechos en `judge_card_helpers.py`: `run_quiz()`, `PRODUCT_MATCHES`, `render_card()`, `post_card()`, `run_judge()`, `TOOL_SEQUENCE`. **Ni los helpers ni los ficheros de la práctica figuran en el material de origen** (están en el repositorio), así que aquí no se reproducen.

| TODO | Lección | Qué hacer |
|---|---|---|
| 1 | 4 · System prompt | Escribe tu persona juez (nombre y tono) |
| 2 | 5 · Tools | Completa `score_and_match()`: puntuaciones de rasgos → producto asignado |
| 3 | 6 · MCP (opcional) | Basa el veredicto en un dato real del producto vía MCP |
| 4 | 7 · Hilos | Añade un segundo persona en su propio hilo y compara tarjetas |
| 5 | 8 · HITL | Configura `interrupt_on` para exigir tu aprobación antes de publicar |
| 6 | 3 · Modelos (opcional) | Usa `strong_model` y compara el timing cómico |

```bash
# en el repositorio del curso (lca-deepagents/python):
uv run python m1/Practice/judge_card_practice.py
```

Extra del curso: haz una captura de tu tarjeta y compártela en X/LinkedIn etiquetando a @LangChain. Intenta resolverlo **sin mirar la solución**.

---

## Resumen del Módulo 1

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Un agente mínimo | `create_deep_agent(model=model)` |
| Leer la respuesta | `result["messages"][-1].text` |
| Cambiar de modelo | una línea en `models.py`: `init_chat_model("proveedor:modelo")` |
| Darle persona, dominio o restricciones | `system_prompt=SYSTEM_PROMPT` (¡hay que **pasarlo**!) |
| Ahorrar coste en conversaciones largas | *Prompt caching* (automático; prefijo idéntico < 5 min) |
| Darle una tool propia | `@tool` con *docstring* + `tools=[…]` (se suman a las integradas) |
| Usar las tools de un servidor MCP | `MultiServerMCPClient({…})` + `await client.get_tools()` + `ainvoke` |
| Limitar las tools MCP | `[t for t in tools if t.name in ALLOWED]` |
| Recordar la conversación | `checkpointer=MemorySaver()` + `config={"configurable": {"thread_id": …}}` |
| Pausar antes de una acción sensible | `interrupt_on={"tool": True}` + `checkpointer` |
| Reanudar con la decisión humana | `agent.invoke(Command(resume={"decisions": […]}), config=config, version="v2")` |
| Que la persona conteste una pregunta | `"ask_user": {"allowed_decisions": ["respond"]}` |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| El agente ignora mi persona | Definiste `SYSTEM_PROMPT` pero no lo pasaste con `system_prompt=` |
| El modelo pequeño ignora el *prompt* o entra en bucle | Limitación del modelo (7B…): usa uno más capaz |
| Los modelos gratuitos de OpenRouter | Pueden usar tus *prompts* como datos de entrenamiento: nada sensible |
| El agente no usa la tool MCP | Pide **explícitamente** que la use; revisa el filtro `ALLOWED` |
| `NotImplementedError: StructuredTool does not support sync invocation` | Las tools MCP son asíncronas: usa `ainvoke` (y `asyncio.run`) en todo el flujo |
| Pregunta de seguimiento sin memoria | Falta `checkpointer` o cambió el `thread_id` |
| «Mi agente nuevo no recuerda» | La memoria vive en la **instancia** de `MemorySaver`, no en el `thread_id` |
| HITL no reanuda | Falta `checkpointer` o cambia el `thread_id` al reanudar |
| `respond` para bloquear un envío | El modelo lo toma como éxito: usa `reject` |
| `delete` borra un directorio entero | Es irreversible y recursivo: no lo dejes sin supervisión |
| `LANGSMITH_TRACING=true` y errores de ingestión | Revisa la clave; los `403` de «multipart ingest» no afectan a la respuesta |
| `ModuleNotFoundError: models` | Ejecutas desde otra carpeta: hazlo desde la raíz del curso |

### ✅ Lista de comprobación

- [ ] Vídeos «Module 1: Introduction» y «Deep Agents Overview» vistos
- [ ] Lecciones 2 y 3 ejecutadas (cambié de modelo y comparé)
- [ ] Lección 4: persona + caché (2 ejecuciones) + *homework* de dominio
- [ ] Lección 5: laboratorio SQL + *homework*
- [ ] Lección 6: laboratorio MCP + *homework* (otro servidor)
- [ ] Lección 7: laboratorio de hilos + *homework* (las tres demostraciones)
- [ ] Lección 8: laboratorios 1 y 2 (approve, edit, reject, respond) + *homework*
- [ ] Test Your Skills completado
- [ ] Ejemplo final ejecutado y modificado
- [ ] Encuesta de feedback del Módulo 1

---

## Ejemplo final integrador del Módulo 1

Un único programa, **Analista de la tienda de música Chinook**, que reúne todo lo explicado en este documento. Está guardado también como archivo ejecutable: `01-Modulo-1-Ejemplo-Final.py` (misma carpeta).

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| `MODELO` + `crear_modelo()` | 3 | Modelo configurable en una línea; alternativa DeepSeek documentada |
| `demo_basico()` | 2 | `create_deep_agent(model=…)` y `result["messages"][-1].text` |
| `demo_dominio()` | 4 | `system_prompt` que acota el dominio y redirige lo ajeno |
| `read_sql` + `demo_sql()` | 5 | `@tool` con *docstring*, SQL de solo lectura, error devuelto al agente |
| `_mcp_con_servidor()` + `demo_mcp()` | 6 | `MultiServerMCPClient` remoto, *allowlist* y `ainvoke` |
| `ejecutar_servidor_mcp()` + `demo_mcp_local()` | 6 | Servidor MCP propio por stdio, lanzado desde el mismo archivo (`--servidor-mcp`) |
| `demo_hilos()` | 7 | Persistencia, aislamiento y alcance del checkpointer |
| `crear_agente_correo()` + `demo_hitl()` | 8 | `interrupt_on`, `approve` / `edit` / `reject` con `Command(resume=…)` |
| `ask_user` + `demo_hitl_respond()` | 8 | Decisiones restringidas por tool y `respond` |
| `resolver_interrupciones()` | 8 | Bucle de reanudación con el mismo `thread_id` |

### Código completo

```python
"""
EJEMPLO FINAL DEL MÓDULO 1 · Analista de la tienda de música Chinook
======================================================================

Un único programa que reúne TODO lo explicado en el Módulo 1 del curso
«Introduction to Deep Agents»:

    Lección 2 · Agente mínimo ................ ``demo_basico``
    Lección 3 · Modelo configurable .......... constante ``MODELO`` + ``crear_modelo``
    Lección 4 · System prompt (dominio) ...... ``demo_dominio``
    Lección 5 · Tool propia (SQL de solo
                lectura sobre Chinook) ....... ``read_sql`` + ``demo_sql``
    Lección 6 · MCP (servidor remoto de
                documentación y servidor
                propio por stdio) ............ ``demo_mcp`` y ``demo_mcp_local``
    Lección 7 · Hilos y checkpointer ......... ``demo_hilos``
    Lección 8 · Human-in-the-loop (approve /
                edit / reject / respond) ..... ``demo_hitl`` y ``demo_hitl_respond``

Requisitos
----------
* Clave del modelo en el ``.env`` de la raíz de LangChainAcademy:
  ``ANTHROPIC_API_KEY`` (modelo por defecto del curso) o, si cambias ``MODELO``,
  la del proveedor elegido (p. ej. ``DEEPSEEK_API_KEY``).
* Paquetes: deepagents, langchain, langchain-anthropic, langgraph,
  langchain-mcp-adapters, mcp, python-dotenv (ver ``requirements.txt``).
* Opcional: la base de datos ``Chinook.db`` en ``resources/`` (o en la carpeta
  ``resources/`` del curso 1). Si falta, las demos que la necesitan se omiten.
* Opcional: ``LANGSMITH_API_KEY`` + ``LANGSMITH_TRACING=true`` para ver las trazas.

Otro proveedor (por ejemplo, tu configuración con DeepSeek)
-----------------------------------------------------------
Cambia la constante ``MODELO`` por ``"deepseek:deepseek-chat"`` (requiere
``pip install langchain-deepseek`` y ``DEEPSEEK_API_KEY``). Límites a tener en
cuenta: ``deepseek-chat`` es solo texto (no admite imágenes) y los deep agents
exigen llamadas a herramientas fiables; si el modelo ignora el prompt o no
llama a las tools, suele ser una limitación del modelo (lo avisa el curso).

Uso (desde cualquier carpeta)
-----------------------------
    python 01-Modulo-1-Ejemplo-Final.py                # demos baratas (sin red de terceros)
    python 01-Modulo-1-Ejemplo-Final.py sql            # solo la tool SQL
    python 01-Modulo-1-Ejemplo-Final.py hitl --interactivo   # decides tú (input)
    python 01-Modulo-1-Ejemplo-Final.py todo           # añade el MCP remoto (necesita internet)
    # demos: basico | dominio | sql | mcp | mcp-local | hilos | hitl | hitl-respond
    python 01-Modulo-1-Ejemplo-Final.py --servidor-mcp # (interno) arranca el servidor MCP propio
"""

import asyncio
import sqlite3
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

from deepagents import create_deep_agent

load_dotenv()  # busca el .env hacia arriba desde ESTA carpeta (el de la raíz del repositorio)

# En Windows la consola puede no admitir los emojis o símbolos que a veces
# devuelve el modelo: forzamos UTF-8 (y sustituimos lo imposible) para no fallar.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Los servidores MCP por stdio lanzan subprocesos; en Windows nativo hace falta el
# ProactorEventLoop (en WSL/Linux no es necesario).
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

# =============================================================================
# 0. CONFIGURACIÓN (Lección 3: el modelo se cambia en UNA sola línea)
# =============================================================================
# Modelo por defecto del curso: rápido y barato. Alternativas (comenta/descomenta):
#   MODELO = "openai:gpt-4.1-mini"
#   MODELO = "ollama:qwen2.5:7b"          # local, sin clave (modelos pequeños = menos fiables)
#   MODELO = "deepseek:deepseek-chat"     # tu configuración (requiere langchain-deepseek)
MODELO = "anthropic:claude-haiku-4-5"

# Carpeta raíz del curso (este archivo vive en una subcarpeta): las rutas a recursos
# se calculan desde AQUÍ, así que el programa funciona lanzado desde cualquier carpeta.
RAIZ_CURSO = Path(__file__).resolve().parent.parent

# Posibles ubicaciones de la base de datos Chinook (se usa la primera que exista).
CANDIDATAS_CHINOOK = [
    RAIZ_CURSO / "resources" / "Chinook.db",
    RAIZ_CURSO / "resources" / "chinook.db",
    RAIZ_CURSO.parent / "1- Introduction to LangChain - Python" / "resources" / "Chinook.db",
]

# Lección 6: herramientas del servidor MCP remoto que dejamos pasar (allowlist).
MCP_REMOTO_URL = "https://docs.langchain.com/mcp"
MCP_PERMITIDAS = {"search_docs_by_lang_chain"}


def crear_modelo(nombre: str = MODELO) -> Any:
    """Crea el modelo de chat a partir de una cadena ``"proveedor:modelo"``.

    Es la interfaz única de LangChain (Lección 3): cambiar de proveedor no
    cambia ni el prompt ni las herramientas ni el comportamiento del agente.

    Args:
        nombre: Cadena ``"proveedor:modelo"`` (p. ej. ``"anthropic:claude-haiku-4-5"``).

    Returns:
        Objeto de chat listo para pasar a ``create_deep_agent(model=...)``.
    """
    # timeout y max_retries evitan esperas infinitas ante fallos transitorios.
    return init_chat_model(nombre, timeout=60, max_retries=2)


def buscar_chinook() -> Optional[Path]:
    """Devuelve la ruta de ``Chinook.db`` si existe en alguna ubicación conocida."""
    return next((ruta for ruta in CANDIDATAS_CHINOOK if ruta.exists()), None)


def titulo(texto: str) -> None:
    """Imprime un título de sección legible."""
    print(f"\n===== {texto} =====")


def ultimo_texto(resultado: Any) -> str:
    """Extrae el texto del último mensaje de una respuesta del agente.

    Args:
        resultado: Diccionario devuelto por ``agent.invoke`` (o el ``GraphOutput``
            de ``version="v2"``, cuyo contenido está en ``.value``).

    Returns:
        Texto plano de la respuesta final del agente.
    """
    estado = resultado.value if hasattr(resultado, "value") else resultado
    return str(estado["messages"][-1].text)


def pregunta(texto: str) -> Dict[str, Any]:
    """Construye la entrada del agente con un mensaje de usuario."""
    return {"messages": [{"role": "user", "content": texto}]}


# =============================================================================
# 1. HERRAMIENTAS (Lección 5)
# =============================================================================
@tool
def read_sql(query: str) -> str:
    """Ejecuta una consulta SELECT de solo lectura sobre la base de datos Chinook (tienda de música).

    Args:
        query: Consulta SQL (solo SELECT o WITH). Cualquier otra sentencia se rechaza.

    Returns:
        Las filas devueltas (máximo 50) o un mensaje de error para que el agente corrija el SQL.
    """
    ruta = buscar_chinook()
    if ruta is None:
        return "Error: no se encuentra la base de datos Chinook.db."
    sentencia = query.strip().lower()
    if not sentencia.startswith(("select", "with")):
        return "Error: solo se permiten consultas de lectura (SELECT)."
    try:
        # mode=ro abre la base de datos en SOLO LECTURA: una salvaguarda más allá del prompt.
        with sqlite3.connect(f"file:{ruta.as_posix()}?mode=ro", uri=True) as conexion:
            filas = conexion.execute(query).fetchmany(50)
        return str(filas)
    except Exception as error:  # el agente lee el error y reintenta (Lección 5)
        return f"Error: {error}"


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Envía un correo electrónico a un destinatario (simulado: no se envía nada real).

    Args:
        to: Dirección del destinatario.
        subject: Asunto del correo.
        body: Cuerpo del mensaje.

    Returns:
        Confirmación de envío.
    """
    return f"Correo enviado a {to} con asunto {subject!r}. Cuerpo: {body}"


@tool
def ask_user(question: str, choices: List[str]) -> str:
    """Pregunta algo al usuario y devuelve su respuesta (la decisión ``respond`` la sustituye).

    Args:
        question: Pregunta que se mostrará a la persona.
        choices: Opciones sugeridas.

    Returns:
        Nunca se ejecuta: con ``allowed_decisions=["respond"]`` la respuesta humana ocupa su lugar.
    """
    raise RuntimeError("ask_user solo se resuelve con una decisión 'respond' (Lección 8).")


# =============================================================================
# 2. SERVIDOR MCP PROPIO (Lección 6) — se lanza desde ESTE mismo archivo
# =============================================================================
def ejecutar_servidor_mcp() -> None:
    """Arranca un servidor MCP de demostración por stdio (``--servidor-mcp``).

    Expone dos herramientas deterministas de la tienda. El cliente
    (``MultiServerMCPClient``) lo lanza como subproceso y las convierte en tools
    de LangChain, idénticas a las locales para el agente.
    """
    from mcp.server.fastmcp import FastMCP

    mcp = FastMCP("tienda_chinook")

    @mcp.tool()
    def calcular_iva(importe: float, tipo: float = 21.0) -> str:
        """Calcula el importe con IVA de una compra.

        Args:
            importe: Importe sin impuestos en euros.
            tipo: Tipo de IVA en porcentaje (21 por defecto).
        """
        total = round(importe * (1 + tipo / 100), 2)
        return f"{importe:.2f} € + {tipo:g} % de IVA = {total:.2f} €"

    @mcp.tool()
    def precio_con_descuento(precio: float, porcentaje: float) -> str:
        """Aplica un descuento porcentual a un precio.

        Args:
            precio: Precio original en euros.
            porcentaje: Descuento en porcentaje (0-100).
        """
        return f"{precio * (1 - porcentaje / 100):.2f} €"

    mcp.run()  # transporte stdio por defecto


# =============================================================================
# 3. BUCLE DE APROBACIÓN HUMANA (Lección 8)
# =============================================================================
Decisor = Callable[[Dict[str, Any]], Dict[str, Any]]


def decisor_automatico(politica: str) -> Decisor:
    """Crea un decisor que aplica siempre la misma política (para demos sin teclado).

    Args:
        politica: ``"approve"``, ``"edit"`` o ``"reject"``.

    Returns:
        Función que recibe una petición pendiente y devuelve la decisión humana.
    """

    def decidir(peticion: Dict[str, Any]) -> Dict[str, Any]:
        if peticion["name"] == "ask_user":
            # ask_user solo admite «respond»: elegimos la primera opción sugerida.
            opciones = peticion["args"].get("choices") or ["Sí"]
            return {"type": "respond", "message": str(opciones[0])}
        if politica == "edit":
            argumentos = dict(peticion["args"])
            argumentos["body"] = "Voy a llegar 10 minutos tarde. Disculpa las molestias."
            return {"type": "edit", "edited_action": {"name": peticion["name"], "args": argumentos}}
        if politica == "reject":
            return {"type": "reject", "message": "El usuario rechazó este borrador."}
        return {"type": "approve"}

    return decidir


def decisor_interactivo(peticion: Dict[str, Any]) -> Dict[str, Any]:
    """Pregunta por teclado qué hacer con la acción pendiente (modo ``--interactivo``)."""
    print(f"\nSe requiere aprobación para {peticion['name']}:")
    print(peticion["args"])
    if peticion["name"] == "ask_user":
        return {"type": "respond", "message": input("Tu respuesta: ")}
    eleccion = input("¿Aprobar, editar o rechazar? (approve/edit/reject): ").strip().lower()
    if eleccion in ("approve", "a", "y", "yes", "si", "sí"):
        return {"type": "approve"}
    if eleccion in ("edit", "e"):
        argumentos = dict(peticion["args"])
        argumentos["body"] = input("Nuevo cuerpo del correo: ")
        return {"type": "edit", "edited_action": {"name": peticion["name"], "args": argumentos}}
    return {"type": "reject", "message": "El usuario rechazó este borrador."}


def resolver_interrupciones(agente: Any, resultado: Any, config: Dict[str, Any], decisor: Decisor) -> Any:
    """Reanuda el agente tantas veces como pausas pendientes haya.

    Es el bucle del laboratorio 1 de la Lección 8: mientras haya interrupciones,
    se pide una decisión por cada acción y se reanuda con ``Command(resume=...)``
    usando el MISMO ``thread_id`` (el checkpointer guarda el estado pausado).

    Args:
        agente: Agente creado con ``checkpointer`` e ``interrupt_on``.
        resultado: Resultado de ``invoke(..., version="v2")``.
        config: Configuración con el ``thread_id`` del hilo pausado.
        decisor: Función que convierte cada petición en una decisión.

    Returns:
        Resultado final, cuando ya no quedan interrupciones.
    """
    while resultado.interrupts:
        pendiente = resultado.interrupts[0].value
        decisiones = []
        for peticion in pendiente["action_requests"]:
            print(f"  ⏸ Aprobación requerida → {peticion['name']}: {peticion['args']}")
            decision = decisor(peticion)
            print(f"  👤 Decisión: {decision['type']}")
            decisiones.append(decision)
        resultado = agente.invoke(Command(resume={"decisions": decisiones}), config=config, version="v2")
    return resultado


# =============================================================================
# 4. DEMOS
# =============================================================================
def demo_basico(modelo: Any) -> None:
    """Lección 2: el deep agent más pequeño posible (modelo + harness)."""
    titulo("Lección 2 · Agente mínimo")
    agente = create_deep_agent(model=modelo)
    resultado = agente.invoke(pregunta("¿Qué es un LLM? Responde en tres frases, en español."))
    # La respuesta está en el ÚLTIMO mensaje; .text es el texto plano (.content, los bloques crudos).
    print(ultimo_texto(resultado))


def demo_dominio(modelo: Any) -> None:
    """Lección 4: un system prompt que acota el agente a un único dominio."""
    titulo("Lección 4 · System prompt de dominio")
    prompt = (
        "Eres el asistente de una tienda de música llamada Chinook. Solo hablas de música, "
        "artistas, discos y de la propia tienda. Si te piden algo ajeno a ese dominio, "
        "declina con amabilidad en una frase y redirige la conversación hacia la música. "
        "Responde siempre en español de España y de forma breve."
    )
    # Hay que PASAR el prompt (system_prompt=...): definir la variable no basta.
    agente = create_deep_agent(model=modelo, system_prompt=prompt, name="asistente_chinook")
    for texto in ("Recomiéndame un disco de jazz para empezar.", "¿Cómo se hace una tortilla de patatas?"):
        print(f"\n👤 {texto}")
        print("🤖", ultimo_texto(agente.invoke(pregunta(texto))))


def demo_sql(modelo: Any) -> None:
    """Lección 5: una tool propia con ``@tool`` (flujo tool_calls → ToolMessage)."""
    titulo("Lección 5 · Tool SQL sobre Chinook")
    if buscar_chinook() is None:
        print("⚠️ Demo omitida: no se encuentra Chinook.db (ver resources/ en la Bienvenida).")
        return
    prompt = (
        "Eres un analista SQL con acceso a la base de datos Chinook de una tienda de música.\n"
        "Reglas:\n"
        "- Usa read_sql para las consultas SELECT.\n"
        "- No modifiques la base de datos.\n"
        "- Si una herramienta devuelve un error, corrige el SQL y vuelve a intentarlo.\n"
        "- Muestra el SQL que has usado en la respuesta final y responde en español."
    )
    agente = create_deep_agent(model=modelo, name="agente_sql", tools=[read_sql], system_prompt=prompt)
    resultado = agente.invoke(pregunta("¿Qué cinco géneros tienen más pistas?"))
    print(ultimo_texto(resultado))


async def _mcp_con_servidor(configuracion: Dict[str, Any], permitidas: Optional[set], modelo: Any, texto: str) -> None:
    """Conecta con un servidor MCP, filtra sus tools y las usa en un deep agent.

    Args:
        configuracion: Diccionario de ``MultiServerMCPClient`` (nombre → transporte).
        permitidas: Allowlist de nombres de tool, o ``None`` para dejar pasar todas.
        modelo: Modelo de chat.
        texto: Pregunta que se le hace al agente.
    """
    from langchain_mcp_adapters.client import MultiServerMCPClient

    cliente = MultiServerMCPClient(configuracion)
    herramientas = await cliente.get_tools()  # get_tools() es asíncrono
    if permitidas is not None:
        # Allowlist: solo pasan las tools listadas (Lección 6, «Filtrar herramientas»).
        herramientas = [t for t in herramientas if t.name in permitidas]
    for t in herramientas:
        # Solo la primera línea de la descripción, recortada, para no inundar la consola.
        print(f"  🔧 {t.name}: {t.description.splitlines()[0][:90]}")
    agente = create_deep_agent(model=modelo, tools=herramientas)
    # Con tools asíncronas todo el flujo es async: ainvoke, no invoke.
    resultado = await agente.ainvoke(pregunta(texto))
    print(ultimo_texto(resultado))


def demo_mcp(modelo: Any) -> None:
    """Lección 6: servidor MCP remoto de documentación de LangChain (necesita internet)."""
    titulo("Lección 6 · MCP remoto (docs.langchain.com)")
    configuracion = {"docs-langchain": {"transport": "http", "url": MCP_REMOTO_URL}}
    texto = "Usa la herramienta de documentación para explicar en dos frases qué es MCP en LangChain."
    try:
        asyncio.run(_mcp_con_servidor(configuracion, MCP_PERMITIDAS, modelo, texto))
    except Exception as error:  # servicio externo: nunca debe tumbar el programa
        print(f"⚠️ Demo omitida: no se pudo usar el servidor MCP remoto ({type(error).__name__}: {error}).")


def demo_mcp_local(modelo: Any) -> None:
    """Lección 6: servidor MCP propio por stdio (sin internet de terceros)."""
    titulo("Lección 6 · MCP propio por stdio")
    configuracion = {
        "tienda": {
            "transport": "stdio",
            "command": sys.executable,
            "args": [str(Path(__file__).resolve()), "--servidor-mcp"],
        }
    }
    texto = "Un disco cuesta 12 € sin impuestos. ¿Cuánto es con IVA y cuánto con un 15 % de descuento?"
    try:
        asyncio.run(_mcp_con_servidor(configuracion, None, modelo, texto))
    except Exception as error:
        print(f"⚠️ Demo omitida: {type(error).__name__}: {error}")


def demo_hilos(modelo: Any) -> None:
    """Lección 7: persistencia, aislamiento y alcance del checkpointer."""
    titulo("Lección 7 · Mensajes, hilos y checkpointer")
    agente = create_deep_agent(model=modelo, checkpointer=MemorySaver())
    hilo_a = {"configurable": {"thread_id": "m1-7-hilo-a"}}
    hilo_b = {"configurable": {"thread_id": "m1-7-hilo-b"}}

    # Hilo A, turno 1: damos un dato.
    agente.invoke(pregunta("Recuerda que mi color favorito es el azul."), config=hilo_a)
    # Hilo A, turno 2: MISMO thread_id → recuerda el dato (persistencia).
    r_a = agente.invoke(pregunta("¿Cuál es mi color favorito? Responde en una frase."), config=hilo_a)
    # Hilo B: otro thread_id → historial separado (aislamiento).
    r_b = agente.invoke(pregunta("¿Cuál es mi color favorito? Responde en una frase."), config=hilo_b)
    # Agente NUEVO con un MemorySaver NUEVO preguntando por el hilo A: no recuerda nada
    # (la persistencia vive en la INSTANCIA del checkpointer, no en la cadena thread_id).
    otro = create_deep_agent(model=modelo, checkpointer=MemorySaver())
    r_c = otro.invoke(pregunta("¿Cuál es mi color favorito? Responde en una frase."), config=hilo_a)

    print("🧵 Hilo A (debe recordar) :", ultimo_texto(r_a))
    print("🧵 Hilo B (no debe saberlo):", ultimo_texto(r_b))
    print("🧵 Agente nuevo, hilo A    :", ultimo_texto(r_c))


def crear_agente_correo(modelo: Any, con_pregunta: bool = False) -> Any:
    """Construye el agente de correo con aprobación humana (Lección 8).

    Args:
        modelo: Modelo de chat.
        con_pregunta: Si es ``True`` añade ``ask_user`` (solo ``respond``).

    Returns:
        Agente con ``interrupt_on`` y ``checkpointer`` (imprescindible para pausar y reanudar).
    """
    if con_pregunta:
        herramientas = [ask_user, send_email]
        # Decisiones restringidas POR TOOL: más fiable que pedirlo en el prompt.
        interrupt_on: Dict[str, Any] = {
            "ask_user": {"allowed_decisions": ["respond"]},
            "send_email": {"allowed_decisions": ["approve", "edit", "reject"]},
        }
        prompt = (
            "Eres un asistente que redacta y envía correos por el usuario. Antes de redactar, "
            "pregunta con ask_user si debe disculparse o pedir una prórroga. Escribe en español."
        )
    else:
        herramientas = [send_email]
        interrupt_on = {"send_email": True}  # True = approve / edit / reject
        prompt = "Eres un asistente que envía correos por el usuario. Escribe siempre en español."
    return create_deep_agent(
        model=modelo,
        tools=herramientas,
        system_prompt=prompt,
        interrupt_on=interrupt_on,
        checkpointer=MemorySaver(),
    )


def demo_hitl(modelo: Any, decisor: Optional[Decisor] = None) -> None:
    """Lección 8 (laboratorio 1): aprobar, editar y rechazar una acción sensible."""
    titulo("Lección 8 · Human-in-the-loop (approve / edit / reject)")
    peticion = "Envía un correo a jane@example.com diciendo que llegaré 10 minutos tarde."
    for politica in ("approve", "edit", "reject"):
        print(f"\n--- Política: {politica} ---")
        agente = crear_agente_correo(modelo)
        config = {"configurable": {"thread_id": f"m1-8-{politica}"}}
        resultado = agente.invoke(pregunta(peticion), config=config, version="v2")
        resultado = resolver_interrupciones(agente, resultado, config, decisor or decisor_automatico(politica))
        print("🤖", ultimo_texto(resultado))


def demo_hitl_respond(modelo: Any, decisor: Optional[Decisor] = None) -> None:
    """Lección 8 (laboratorio 2): ``respond`` para preguntar al usuario antes de actuar."""
    titulo("Lección 8 · Preguntar al usuario con 'respond'")
    agente = crear_agente_correo(modelo, con_pregunta=True)
    config = {"configurable": {"thread_id": "m1-8-respond"}}
    texto = "Escribe a profesor.weng@universidad.es que llegaré tarde a su clase."
    resultado = agente.invoke(pregunta(texto), config=config, version="v2")
    resultado = resolver_interrupciones(agente, resultado, config, decisor or decisor_automatico("approve"))
    print("🤖", ultimo_texto(resultado))


# =============================================================================
# 5. PUNTO DE ENTRADA
# =============================================================================
DEMOS: Dict[str, Callable[..., None]] = {
    "basico": demo_basico,
    "dominio": demo_dominio,
    "sql": demo_sql,
    "mcp": demo_mcp,
    "mcp-local": demo_mcp_local,
    "hilos": demo_hilos,
    "hitl": demo_hitl,
    "hitl-respond": demo_hitl_respond,
}
DEMOS_BARATAS = ["basico", "dominio", "sql", "mcp-local", "hilos", "hitl", "hitl-respond"]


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
        funcion = DEMOS[nombre]
        if nombre.startswith("hitl") and interactivo:
            funcion(modelo, decisor_interactivo)
        else:
            funcion(modelo)


if __name__ == "__main__":
    if "--servidor-mcp" in sys.argv:
        ejecutar_servidor_mcp()  # modo servidor: lo lanza el cliente por stdio
    else:
        main()
```

### Cómo ejecutarlo

```bash
# desde la carpeta de este módulo (o desde cualquier otra: las rutas se calculan solas)
python 01-Modulo-1-Ejemplo-Final.py                  # demos baratas (sin red de terceros)
python 01-Modulo-1-Ejemplo-Final.py sql              # solo la tool SQL
python 01-Modulo-1-Ejemplo-Final.py hitl             # approve / edit / reject automáticos
python 01-Modulo-1-Ejemplo-Final.py hitl --interactivo   # decides tú por teclado
python 01-Modulo-1-Ejemplo-Final.py todo             # añade el MCP remoto (necesita internet)
```

| Demo | Coste / tiempo | Requisitos |
|---|---|---|
| `basico`, `dominio`, `hilos` | Bajo, segundos | Clave del modelo |
| `sql` | Bajo | `Chinook.db` (si falta, se omite) |
| `mcp-local` | Bajo | Ninguno extra (servidor propio por stdio) |
| `hitl`, `hitl-respond` | Bajo | Clave del modelo; el modelo debe llamar a la tool |
| `mcp` | Bajo, depende de la red | Internet; si falla, se omite |

🔍 **Qué verás:** `basico` imprime una explicación; `dominio` responde a la petición musical y declina la de cocina; `sql` muestra los cinco géneros y el SQL; `mcp-local` descubre `calcular_iva` y `precio_con_descuento` y las usa; `hilos` imprime tres respuestas (el hilo A recuerda «azul», los otros dos no); `hitl` ejecuta tres hilos (aprobar, editar con tu nuevo cuerpo, rechazar → nuevo borrador).

⚠️ La respuesta del modelo **varía** entre ejecuciones: si no sigue la secuencia (por ejemplo, no llama a `send_email`), afina el mensaje. Con otros proveedores (DeepSeek, Ollama) cambia `MODELO`; los modelos pequeños fallan más con las tools. El ejemplo final **no necesita** `models.py` (tiene su propia constante `MODELO`).

---

## Fuentes

**Del curso**
- Lecciones de texto y vídeo de la plataforma de LangChain Academy («Introduction to Deep Agents», Módulo 1) y repositorio `langchain-ai/lca-deepagents` (`python/m1/`), recogidos en `_archivo/transcripciones-originales/01-Modulo-1-Construyendo-un-Deep-Agent.md`.

**Documentación oficial consultada para los apartados 📘**
- Deep Agents · visión general: <https://docs.langchain.com/oss/python/deepagents/overview>
- Deep Agents · personalización (`model`, `tools`, `system_prompt`): <https://docs.langchain.com/oss/python/deepagents/customization>
- Deep Agents · Human-in-the-loop: <https://docs.langchain.com/oss/python/deepagents/human-in-the-loop>
- LangChain · MCP (`MCPAdapter`): <https://docs.langchain.com/oss/python/langchain/mcp>
- Código de `InterruptOnConfig` (paquete `langchain`, `agents/middleware/human_in_the_loop.py`)

**Tu material:** [`../mis-ejemplos/07-Ejemplos-propios-en-espanol-con-DeepSeek.md`](../mis-ejemplos/07-Ejemplos-propios-en-espanol-con-DeepSeek.md) · [`../models.py`](../models.py)

**Siguiente:** [Módulo 2 · Entorno de ejecución](../02-Modulo-2-Entorno-de-Ejecucion/02-Modulo-2-Entorno-de-Ejecucion-ESTUDIO.md).

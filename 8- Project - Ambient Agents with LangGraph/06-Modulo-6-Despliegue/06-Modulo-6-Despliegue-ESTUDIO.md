# Módulo 6 · Despliegue — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** todos los *system prompts*, descripciones de *tools*, correos de ejemplo, perfiles de memoria y mensajes de salida de este documento y de su ejemplo final están en **español de España**, y los prompts piden al modelo que responda en ese idioma. Los **nombres** de funciones, tools, campos del estado, **claves del protocolo de Agent Inbox**, claves de `langgraph.json` (`dependencies`, `graphs`, `env`), nombres de grafos (`email_assistant_hitl_memory_gmail`, `cron`) y parámetros de la línea de órdenes del repositorio (`--email`, `--minutes-since`, `--include-read`, `--skip-filters`…) se mantienen en inglés porque son identificadores técnicos. Excepciones inevitables: la documentación oficial y las interfaces de Studio, LangSmith, Google Cloud y Agent Inbox están en inglés.

> 📁 **Dónde ejecutar:** los fragmentos de las lecciones se ejecutan desde la **carpeta raíz del curso** con el entorno activado (el primer fragmento carga el material de apoyo con una ruta relativa a esa carpeta). El ejemplo final (`06-Modulo-6-Ejemplo-Final.py`) calcula sus rutas desde su propia ubicación y **funciona lanzado desde cualquier carpeta**. Guía de preparación: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> **Curso:** *Project: Ambient Agents with LangGraph* (LangChain Academy) · **Módulo 6**
> **Qué es este documento:** reorganización *práctica* de `06-Modulo-6-Despliegue.md` y de la parte final de `05-Modulo-5-Memoria.md` (Gmail real, ingesta, despliegue alojado y *cron*), que se conservan intactos en `_archivo/transcripciones-originales/` con las transcripciones completas y el código fuente del repositorio.
> **Fuentes:** transcripciones oficiales de los vídeos «Deployment» (Módulo 6) y «Memory» (final, Módulo 5), `langgraph.json` y código `src/email_assistant/{email_assistant_hitl_memory_gmail.py, cron.py, tools/gmail/*}` de `langchain-ai/agents-from-scratch`, el `README` de las herramientas de Gmail del repositorio y, donde se indica con 📘, la documentación oficial.
> **Idioma del código:** comentarios, docstrings, *prompts*, correos de ejemplo y textos que ve el modelo en español de España (en el curso original están en inglés; se han traducido).
> **Requisito previo:** [Módulo 5](../05-Modulo-5-Memoria/05-Modulo-5-Memoria-ESTUDIO.md) (este módulo despliega el asistente con *human in the loop* y memoria). Entorno: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).
> **Nota sobre el vídeo:** la plataforma tiene **un único vídeo** («Deployment») además de la introducción del módulo, que no tiene transcripción. **La segunda mitad de ese vídeo repite casi palabra por palabra el final del vídeo del Módulo 5** (Gmail, *cron*, Agent Inbox, resumen del curso); aquí se trabaja una sola vez, repartida en cinco lecciones.

> ⚠️ **Qué está probado y qué no.** Todo lo que se ejecuta en esta guía usa un **Gmail simulado** (un buzón en memoria que imita la búsqueda y los filtros de Gmail). **No se ha probado** contra una cuenta real de Gmail/Google Calendar (OAuth), ni contra un despliegue alojado en LangSmith, ni con Agent Inbox o Studio en el navegador: necesitan tus propias cuentas y credenciales. Esas partes se explican a partir de la transcripción y del `README` del repositorio y se marcan como **no probadas**. Lo que sí se ha comprobado con un servidor `langgraph dev` real está en el apartado «Comprobado en un servidor local» de la Lección 4.

---

## Cómo usar esta guía

🎓 teoría (vídeo) → 💻 código inmediato → 🔍 lectura del resultado → 📌 tabla de conceptos al terminar cada lección.

| Icono | Significado |
|---|---|
| 🎓 | Teoría basada en la transcripción del vídeo o en el `README` del repositorio |
| 💻 | Código listo para copiar, comentado y con docstrings (del repositorio, traducido) |
| 🔍 | Qué ha pasado / cómo leer el resultado |
| ⚠️ | Trampa frecuente o precaución |
| 📘 | **Ampliación oficial** o comprobación propia: dato que **no** aparece en el vídeo |
| 📌 | Tabla de conceptos de la lección |

### Índice

| # | Lección | Qué aprenderás |
|---|---|---|
| 1 | [Local frente a alojado, y la estructura de la aplicación](#lección-1--local-frente-a-alojado-y-la-estructura-de-la-aplicación) | `langgraph dev`, despliegue alojado, `langgraph.json` |
| 2 | [La plataforma pone el checkpointer y el store](#lección-2--la-plataforma-pone-el-checkpointer-y-el-store) | Por qué los scripts desplegables se compilan sin ellos |
| 3 | [Gmail: formato de entrada, buscador y filtros](#lección-3--gmail-formato-de-entrada-buscador-y-filtros) | Credenciales (no probadas), búsqueda, filtros, `mark_as_read_node` |
| 4 | [Ingesta: del correo al servidor](#lección-4--ingesta-del-correo-al-servidor) | Un hilo por hilo de Gmail, `runs.create`, `run_ingest`, Agent Inbox |
| 5 | [Despliegue alojado y cron](#lección-5--despliegue-alojado-y-cron) | LangSmith Deployment, `GMAIL_SECRET`/`GMAIL_TOKEN`, `setup_cron` |
| – | [Resumen](#resumen-del-módulo-6) | Chuleta, trampas y checklist |
| – | [Ejemplo final integrador](#ejemplo-final-integrador-del-módulo-6) | Un programa con todo lo visto |

---

## 0 · Preparación específica del Módulo 6

| Necesidad | Para qué |
|---|---|
| `OPENAI_API_KEY` en el `.env` de la raíz | Los fragmentos que ejecutan el asistente (`demo_local`) usan `openai:gpt-4.1` |
| Entorno compartido activado + `pip install -r requirements.txt` | `langchain`, `langgraph`, `langgraph-sdk`, `langchain-openai`, `pydantic`, `python-dotenv` |
| `langgraph-cli[inmem]` (opcional) | `langgraph dev`: servidor local para la ingesta (Lección 4) |
| Cuenta de Google + proyecto de Google Cloud (opcional, **no probado**) | Gmail y Calendar reales (Lección 3) |
| Cuenta de LangSmith con acceso a *Deployments* (opcional, **no probado**) | Despliegue alojado y *cron* (Lección 5) |

⚠️ **Python:** el repositorio del curso exige `>=3.11,<3.14`; tu entorno compartido usa 3.14 (ver la Bienvenida, 4.1).

⚠️ **Coste:** `demo_local` llama al modelo (router + agente + actualizaciones de memoria) por cada correo. Una tarea *cron* real lo haría **cada 10 minutos**.

### Material de apoyo que reutilizan los fragmentos

Como en los módulos anteriores, el primer fragmento carga el ejemplo final (donde viven los prompts, las herramientas y las utilidades que el repositorio tiene en el paquete `email_assistant`) y enlaza los nombres que usan los demás fragmentos.

💻 **Código** — *ejecútalo primero, desde la raíz del curso*

```python
"""Carga el material de apoyo desde el ejemplo final del Módulo 6 y los imports que usan los fragmentos."""
import asyncio
import hashlib
import importlib.util
import json
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Literal, Optional, Tuple

from dotenv import load_dotenv
from langgraph.graph import END, START, StateGraph

load_dotenv()  # OPENAI_API_KEY, LANGSMITH_*

ruta = Path("06-Modulo-6-Despliegue/06-Modulo-6-Ejemplo-Final.py")
spec = importlib.util.spec_from_file_location("modulo6", ruta)  # el nombre lleva guiones: no se puede importar normal
modulo6 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(modulo6)

# Constantes, grafos y funciones del asistente (Módulos 2-5) que los fragmentos de abajo reutilizan
MI_CORREO, URL_LOCAL, GRAPH_NAME, BUZON = modulo6.MI_CORREO, modulo6.URL_LOCAL, modulo6.GRAPH_NAME, modulo6.BUZON
State, llm_call, interrupt_handler = modulo6.State, modulo6.llm_call, modulo6.interrupt_handler
email_assistant, overall_workflow, graph = modulo6.email_assistant, modulo6.overall_workflow, modulo6.graph   # `graph` = grafo «cron» (Lección 5)
nuevo_entorno, avanzar, responder = modulo6.nuevo_entorno, modulo6.avanzar, modulo6.responder
crear_buzon = modulo6.crear_buzon
```

🔍 **Qué ha pasado.** Importar el módulo no llama a ningún modelo (se crea de forma perezosa) ni al SDK de LangGraph (se importa dentro de las funciones que lo usan), así que este fragmento no necesita clave ni servidor. Si lo lanzas desde otra carpeta, ajusta `ruta` o verás `FileNotFoundError`.

---

## Mapa mental del módulo

```
   DESARROLLO (módulos 1-5)                          PRODUCCIÓN (módulo 6)
   ┌──────────────────────────┐                      ┌───────────────────────────────────────────┐
   │ notebook / script        │                      │  Repo en GitHub                           │
   │  compile(checkpointer,   │   ──────────────►    │   ├─ grafos (.py)                         │
   │          store)          │   no pasar ni         │   ├─ langgraph.json   (dependencies,     │
   └──────────────────────────┘   checkpointer        │   │                    graphs, env)       │
   ┌──────────────────────────┐   ni store            │   └─ .env / variables del despliegue      │
   │ langgraph dev (local)    │                      │            │                              │
   │  hilos → archivos        │                      │  LangSmith Deployment (Cloud SaaS)        │
   │  store → pickle local    │                      │   hilos + store → Postgres                │
   └──────────────────────────┘                      │   ejecuciones en segundo plano · cron     │
                                                     └───────────────────────────────────────────┘
   Gmail ──► búsqueda + filtros ──► run_ingest ──► servidor LangGraph ──► (interrupción) ──► Agent Inbox
              (unread · no tuyo ·     (un hilo por      email_assistant_hitl_memory_gmail
               último del hilo)        hilo de Gmail)   └─ Done → mark_as_read_node → END
   cron (cada 10 min): graph «cron» ──► vuelve a ejecutar la ingesta
```

---

## Lección 1 · Local frente a alojado, y la estructura de la aplicación

**Objetivo:** distinguir el despliegue local del alojado y conocer los archivos que necesita una aplicación LangGraph.

### 1.1 Local frente a alojado

🎓 **Teoría.** En las lecciones anteriores se usó el **despliegue local**: `langgraph dev` levanta un servidor LangGraph local que expone los scripts del repositorio con una serie de *endpoints* de API; se conecta a **LangGraph Studio** (para interactuar con el grafo) y a **Agent Inbox**. Todos los hilos se guardaban localmente en el portátil (en el repositorio) y el *store* era un diccionario *pickle* también en el repositorio. Es ideal para prototipar, pero para un agente de producción (por ejemplo, vigilar el correo real cada día) ejecutarlo en el portátil no es un enfoque escalable. Para eso está el **despliegue alojado** (*hosted*).

| | **Local** (`langgraph dev`) | **Contenedor independiente** (*standalone*) | **Cloud SaaS** (LangGraph Platform / LangSmith Deployment) |
|---|---|---|---|
| Coste | Gratuito | Gratuito | De pago (otras opciones de despliegue para producción) |
| Hilos | Archivos locales del proyecto | – | **Postgres** |
| Store | *Pickle* local | – | **Postgres** |
| Cómo se despliega | Un comando en el repositorio | – | Se conecta un repositorio de GitHub a LangSmith |
| Para qué | Prototipar y probar | – | Producción |

El vídeo muestra el **Cloud SaaS** como opción de despliegue totalmente alojado. Menciona las otras opciones sin detallarlas; consulta la documentación de despliegue enlazada en el curso.

### 1.2 Qué aporta la plataforma

🎓 **Teoría.** Para este caso de uso, los principales beneficios de usar LangGraph Platform son:

| Beneficio | Qué significa aquí |
|---|---|
| **Checkpointing y gestión de memoria integrados** | Admiten *human in the loop* y la memoria a largo plazo (Módulos 4 y 5) |
| **Ejecuciones en segundo plano** | Se lanza una ejecución por cada correo ingerido |
| **Trabajos de larga duración** | Responder correos suele ser rápido, pero la plataforma admite trabajos más largos |
| **LangGraph Studio** | Forma rápida de inspeccionar y depurar el despliegue |

### 1.3 La estructura de la aplicación

🎓 **Teoría.** Para desplegar, el repositorio necesita: **el código de los grafos**, **las variables de entorno**, **`langgraph.json`** y **las dependencias**. Esa estructura es todo lo que hace falta. El `langgraph.json` real del repositorio enlaza con todas las implementaciones del asistente, cada una con su nombre:

💻 **Código** — `langgraph.json` del repositorio (no es Python: se muestra para leerlo)

```json
{
    "dockerfile_lines": [],
    "graphs": {
      "langgraph101": "./src/email_assistant/langgraph_101.py:app",
      "email_assistant": "./src/email_assistant/email_assistant.py:email_assistant",
      "email_assistant_hitl": "./src/email_assistant/email_assistant_hitl.py:email_assistant",
      "email_assistant_hitl_memory": "./src/email_assistant/email_assistant_hitl_memory.py:email_assistant",
      "email_assistant_hitl_memory_gmail": "./src/email_assistant/email_assistant_hitl_memory_gmail.py:email_assistant",
      "cron": "./src/email_assistant/cron.py:graph"
    },
    "python_version": "3.11",
    "env": ".env",
    "dependencies": [
      "."
    ]
}
```

🔍 **Cómo se lee.** Cada entrada de `graphs` es `"nombre": "ruta/al/archivo.py:variable"`: el **nombre** es el que verás en Studio y en Agent Inbox (y el que pasas al SDK), y la **variable** debe ser un grafo ya **compilado** (`email_assistant = overall_workflow.compile()`). `dependencies: ["."]` instala el propio proyecto (su `pyproject.toml`); `env` apunta al archivo de variables; `python_version` fija la versión.

📘 **Ampliación oficial** (documentación de LangGraph, estructura de una aplicación: <https://docs.langchain.com/oss/python/langgraph/application-structure>). Una aplicación consta de: el archivo `langgraph.json` (dependencias, grafos, variables de entorno y otros ajustes), un archivo de dependencias (`requirements.txt` o `pyproject.toml`, según el gestor), el código de los grafos y, opcionalmente, un `.env`. Cada entrada de `graphs` tiene un nombre único y una ruta a un grafo compilado (o a una función que lo construye) con el formato `archivo.py:variable`. En local, las variables de entorno pueden ir en un `.env` o en la clave `env` de `langgraph.json`; **en producción, la documentación recomienda configurarlas en el propio entorno de despliegue** (por eso el despliegue alojado lleva `OPENAI_API_KEY`, `GMAIL_SECRET` y `GMAIL_TOKEN` como variables, Lección 5).

El ejemplo final lleva un `langgraph.json` de ejemplo (`LANGGRAPH_JSON_EJEMPLO`) que apunta a **sus** dos grafos: el asistente y el `cron`. Esta demo comprueba que las rutas existen y que lo que hay detrás es un grafo compilado:

💻 **Código** — *ejemplo final · no llama al modelo*

```python
LANGGRAPH_JSON_EJEMPLO = {
    "dependencies": ["."],
    "graphs": {
        GRAPH_NAME: "./06-Modulo-6-Ejemplo-Final.py:email_assistant",
        "cron": "./06-Modulo-6-Ejemplo-Final.py:graph",
    },
    "env": "../../.env",
}


def demo_estructura() -> None:
    """Lecciones 1-2: estructura de la aplicación y quién pone el checkpointer y el store. No llama al modelo."""
    print("\n===== Lecciones 1-2 · Estructura de una aplicación LangGraph =====")
    print("   langgraph.json de ejemplo (pensado para guardarlo junto a este archivo):")
    print("   " + json.dumps(LANGGRAPH_JSON_EJEMPLO, indent=2).replace("\n", "\n   "))
    print("\n   Cada entrada de «graphs» es  «ruta/al/archivo.py:variable»  y la variable debe ser un grafo COMPILADO:")
    for nombre, destino in LANGGRAPH_JSON_EJEMPLO["graphs"].items():
        variable = destino.rsplit(":", 1)[1]
        objeto = globals()[variable]
        print(f"   · {nombre:<36} → {variable:<16} ({type(objeto).__name__})")
    print("\n   ¿Lleva el grafo desplegable un checkpointer o un store propios?")
    print(f"   · email_assistant.checkpointer = {email_assistant.checkpointer!r}   store = {email_assistant.store!r}   → los pone la plataforma")
    grafo, _ = nuevo_entorno()
    print(f"   · grafo para scripts (nuevo_entorno): checkpointer = {type(grafo.checkpointer).__name__}   store = {type(grafo.store).__name__}")


demo_estructura()
```

🔍 **Qué ha pasado.** Se imprime el `langgraph.json` del ejemplo, la lista de grafos con su tipo (`CompiledStateGraph`) y la comprobación del siguiente apartado.

### 📌 Conceptos de la Lección 1

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Despliegue local | Servidor de desarrollo; hilos en archivos y store *pickle* locales | `langgraph dev` |
| Despliegue alojado | Producción: Postgres para hilos y store; ejecuciones en segundo plano | Cloud SaaS (LangSmith) |
| Contenedor independiente | Otra opción gratuita | – |
| `langgraph.json` | Declara los grafos, el entorno y las dependencias | `"graphs": {"nombre": "ruta.py:variable"}` |
| Grafo compilado | Lo que debe haber detrás de cada entrada de `graphs` | `email_assistant = workflow.compile()` |
| Estructura mínima | Grafos + variables de entorno + `langgraph.json` + dependencias | – |

---

## Lección 2 · La plataforma pone el checkpointer y el store

**Objetivo:** entender por qué los scripts desplegables se compilan sin `checkpointer` ni `store`.

### 2.1 El punto sutil

🎓 **Teoría.** La persistencia es uno de los principales beneficios de la plataforma. En los *notebooks* se definía explícitamente el *checkpointer* (por ejemplo `InMemorySaver`) y se pasaba al compilar el grafo. Pero en los scripts del directorio del asistente (por ejemplo el de *human in the loop* con memoria) **se compila el asistente sin suministrar un checkpointer**. ¿Por qué? Porque estos scripts se van a desplegar con LangGraph Platform, que **suministra automáticamente el checkpointer y el store al grafo** al crear un despliegue.

| Dónde | Cómo se compila | Quién pone la persistencia |
|---|---|---|
| Notebook / script de prueba | `compile(checkpointer=InMemorySaver(), store=InMemoryStore())` | Tú |
| `langgraph dev` | `compile()` | La plataforma local → archivos y *pickle* |
| Despliegue alojado | `compile()` | La plataforma → Postgres |

### 2.2 Verlo en el ejemplo

💻 **Código** — *ejemplo final · no llama al modelo*

```python
"""Lección 2 · El grafo desplegable no lleva checkpointer ni store; el de pruebas, sí."""
print("Desplegable:", repr(email_assistant.checkpointer), repr(email_assistant.store))

grafo_de_pruebas, _ = nuevo_entorno()       # compile(checkpointer=InMemorySaver(), store=InMemoryStore())
print("De pruebas :", type(grafo_de_pruebas.checkpointer).__name__, type(grafo_de_pruebas.store).__name__)
```

🔍 **Qué ha pasado.** Las dos variables del módulo (`email_assistant`, que se despliega, y el grafo de `nuevo_entorno`, que se prueba en un script) salen del **mismo** `overall_workflow`; solo cambia qué se pasa a `compile`. Si desplegaras un grafo que ya lleva su propio checkpointer, la plataforma suministraría el suyo; para evitar conflictos, déjalo sin él.

⚠️ Si compilas **con** `InMemorySaver` el grafo que declaras en `langgraph.json`, `langgraph dev` rechazará o ignorará esa persistencia según la versión: no lo hagas.

### 📌 Conceptos de la Lección 2

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Persistencia suministrada | La plataforma crea el checkpointer y el store al desplegar | `graph.compile()` sin argumentos |
| Local | Hilos en archivos, memoria en *pickle* | `langgraph dev` |
| Alojado | Postgres para checkpoints, hilos y memoria a largo plazo | – |
| Misma definición, dos usos | `overall_workflow` se compila distinto para probar o desplegar | `nuevo_entorno()` frente a `email_assistant` |

---

## Lección 3 · Gmail: formato de entrada, buscador y filtros

**Objetivo:** entender cómo el asistente se conecta a un Gmail real, qué cambia en el grafo y cómo funciona la búsqueda con sus filtros.

### 3.1 Qué cambia para usar Gmail

🎓 **Teoría.** Hasta ahora se usaban herramientas por defecto, **simuladas** (no se conectan a nada), geniales para probar. El repositorio trae también una carpeta `gmail` con su propio `README` y un grafo, **`email_assistant_hitl_memory_gmail`**, ya configurado. **Los principios del agente son los mismos**; la única diferencia es que cambian las herramientas: en lugar de un envío simulado, la herramienta se conecta de verdad a la API de Gmail (envío de correo, consulta de calendario, agendar reunión…). La arquitectura es modular: sustituyendo el conjunto de herramientas, sirve para otros agentes ambientales con otros disparadores y acciones.

| Pieza | Asistente simulado (Módulos 4-5) | Asistente con Gmail (repositorio) |
|---|---|---|
| Herramientas | `write_email`, `schedule_meeting`, `check_calendar_availability` | `send_email_tool`, `schedule_meeting_tool`, `check_calendar_tool` (API de Gmail y Calendar) |
| Entrada | `author`, `to`, `subject`, `email_thread` | `from`, `to`, `subject`, `body`, `id` (`parse_gmail`) |
| Fin del flujo | `Done` → `END` | `Done` → **`mark_as_read_node`** → `END` |
| Prompt de herramientas | `HITL_MEMORY_TOOLS_PROMPT` | `GMAIL_TOOLS_PROMPT` |

El ejemplo final conserva los nombres de herramientas de los módulos anteriores (siguen siendo simuladas) para no duplicar el grafo, pero **sí** implementa el formato de entrada de Gmail y el nodo de marcar como leído.

### 3.2 Credenciales de Gmail (no probado)

🎓 **Teoría.** Para ejecutar el grafo con tu propio correo hay que obtener credenciales. Según el `README` de las herramientas de Gmail del repositorio y el vídeo:

| Paso | Qué hacer |
|---|---|
| 1 | Habilitar la **API de Gmail** y la **API de Google Calendar** en un proyecto de Google Cloud (enlaces en el `README`) |
| 2 | Crear credenciales **OAuth** de tipo **«Desktop app»** (Credentials → Create Credentials → OAuth Client ID). Con una cuenta personal (no Workspace), «Audience» = *External* y **añadirte como usuario de prueba** |
| 3 | Descargar el JSON del cliente y guardarlo como `src/email_assistant/tools/gmail/.secrets/secrets.json` |
| 4 | Ejecutar `python src/email_assistant/tools/gmail/setup_gmail.py`: abre el navegador para autenticarte y crea `.secrets/token.json` |

⚠️ **No probado aquí** (necesita tu cuenta de Google). Los archivos de `.secrets` son credenciales: **no los subas a ningún repositorio** y no los imprimas ni pegues en ninguna conversación.

### 3.3 Formato de entrada: de `parse_email` a `parse_gmail`

🎓 **Teoría.** La ingesta envía el correo con las claves `from`, `to`, `subject`, `body` e `id`. En el repositorio, `parse_gmail` devuelve cinco valores (incluye el `id`, necesario para marcar el correo como leído). El ejemplo final usa **una sola función** que acepta ambos formatos y otra que extrae el id.

💻 **Código** — *ejemplo final*

```python
def parse_email(email_input: Dict[str, str]) -> Tuple[str, str, str, str]:
    """Extrae los cuatro campos de un correo, aceptando dos formatos de entrada.

    * Formato de los módulos 2-5: ``author``, ``to``, ``subject``, ``email_thread``.
    * Formato Gmail (el que envía la ingesta): ``from``, ``to``, ``subject``, ``body`` (y ``id``).

    En el repositorio son dos funciones distintas (``parse_email`` y ``parse_gmail``, esta última devuelve
    también el id); aquí una sola acepta ambos formatos para no duplicar los nodos del grafo.

    Args:
        email_input: Diccionario con el correo.

    Returns:
        Tupla ``(author, to, subject, email_thread)``.
    """
    autor = email_input.get("author") or email_input.get("from", "")
    hilo = email_input.get("email_thread") or email_input.get("body", "")
    return autor, email_input["to"], email_input["subject"], hilo


def obtener_id_correo(email_input: Dict[str, str]) -> Optional[str]:
    """Id del mensaje de Gmail (clave ``id``), o ``None`` si el correo no viene de Gmail."""
    return email_input.get("id")


# Los dos formatos de entrada dan el mismo resultado
print(parse_email({"author": "A <a@x.com>", "to": "yo@x.com", "subject": "Hola", "email_thread": "Texto"}))
print(parse_email({"from": "A <a@x.com>", "to": "yo@x.com", "subject": "Hola", "body": "Texto", "id": "abc123"}))
print(obtener_id_correo({"from": "A", "to": "B", "subject": "S", "body": "T", "id": "abc123"}))
```

### 3.4 El buscador: consulta y filtros

🎓 **Teoría (`README`).** La ingesta funciona en tres etapas:

**1. Parámetros → consulta de búsqueda de Gmail.**

| Parámetro | Se traduce en |
|---|---|
| `--minutes-since 1440` | `after:TIMESTAMP` (últimas 24 horas) |
| `--email you@example.com` | `to:you@example.com OR from:you@example.com` (eres remitente o destinatario) |
| `--include-read` | quita el filtro `is:unread` (por defecto solo se procesan los **sin leer**) |

**2. Resultados → procesado por hilos.** Para cada mensaje encontrado: se obtiene su hilo, se descarga el **hilo completo**, se ordenan los mensajes por fecha para identificar el último y, según los filtros, se procesa el mensaje encontrado (por defecto) o **el último del hilo** (con `--skip-filters`).

**3. Filtros por defecto** (sin `--skip-filters`):

| Filtro | Qué hace | Lógica |
|---|---|---|
| Sin leer (`--include-read`) | Solo mensajes sin leer | Añade `is:unread` a la búsqueda (antes de recuperar nada) |
| Remitente | Salta los mensajes enviados por ti | `is_from_user = email_address in from_header` |
| Posición en el hilo | Solo el mensaje más reciente de cada hilo | `is_latest_in_thread = message["id"] == last_message["id"]` |

Con `--skip-filters`: `should_process = skip_filters or (not is_from_user and is_latest_in_thread)` — se saltan los filtros de remitente y de posición, y **se usa siempre el último mensaje del hilo**. **El filtro de sin leer no se salta**: para procesar leídos hace falta `--include-read`. El modo más completo es `--include-read --skip-filters`.

💻 **Código** — *ejemplo final · Gmail SIMULADO · no llama al modelo*

```python
@dataclass
class MensajeGmail:
    """Un mensaje del buzón simulado.

    Attributes:
        id: Identificador del mensaje.
        thread_id: Identificador del hilo de Gmail al que pertenece.
        remitente: Cabecera ``From``.
        destinatario: Cabecera ``To``.
        asunto: Cabecera ``Subject``.
        cuerpo: Contenido del mensaje.
        minutos: Antigüedad del mensaje en minutos.
        no_leido: ``True`` si está sin leer.
    """

    id: str
    thread_id: str
    remitente: str
    destinatario: str
    asunto: str
    cuerpo: str
    minutos: int
    no_leido: bool = True


def construir_consulta(email: str, minutes_since: int, include_read: bool) -> str:
    """Traduce los parámetros de la ingesta a una consulta de búsqueda de Gmail (como ``run_ingest.py``).

    Args:
        email: Dirección cuyos mensajes se buscan (remitente o destinatario).
        minutes_since: Solo mensajes más recientes que estos minutos (0 = sin límite).
        include_read: Si es ``False`` se añade ``is:unread``.

    Returns:
        La consulta, p. ej. ``to:yo@x.com OR from:yo@x.com after:1745432245 is:unread``.
    """
    consulta = f"to:{email} OR from:{email}"
    if minutes_since > 0:
        despues = int((datetime.now() - timedelta(minutes=minutes_since)).timestamp())
        consulta += f" after:{despues}"
    if not include_read:
        consulta += " is:unread"
    return consulta


def buscar_correos(
    email: str = MI_CORREO,
    minutes_since: int = 120,
    include_read: bool = False,
    skip_filters: bool = False,
    buzon: Optional[List[MensajeGmail]] = None,
) -> Tuple[str, List[MensajeGmail]]:
    """Simula la búsqueda y el filtrado de ``fetch_and_process_emails`` del repositorio.

    1. Búsqueda: mensajes donde ``email`` es remitente o destinatario, dentro de la ventana de tiempo y,
       salvo ``include_read``, sin leer.
    2. Para cada resultado se obtiene el hilo completo y se identifica el mensaje más reciente.
    3. Filtros por defecto (``should_process = skip_filters or (not is_from_user and is_latest_in_thread)``):
       se descartan los mensajes enviados por el propio usuario y los que no son el último del hilo.
       Con ``skip_filters`` no se aplican y se procesa SIEMPRE el último mensaje del hilo.

    Args:
        email: Dirección del usuario.
        minutes_since: Ventana de tiempo en minutos.
        include_read: Incluir mensajes ya leídos.
        skip_filters: Saltarse los filtros de remitente y de posición en el hilo.
        buzon: Buzón donde buscar (por defecto, el global ``BUZON``).

    Returns:
        Tupla ``(consulta, mensajes_a_procesar)``.
    """
    buzon = BUZON if buzon is None else buzon
    consulta = construir_consulta(email, minutes_since, include_read)
    encontrados = [
        m for m in buzon
        if (email in m.remitente or email in m.destinatario)
        and (minutes_since <= 0 or m.minutos <= minutes_since)
        and (include_read or m.no_leido)
    ]
    a_procesar: List[MensajeGmail] = []
    for m in encontrados:
        hilo = sorted((x for x in buzon if x.thread_id == m.thread_id), key=lambda x: x.minutos)
        ultimo = hilo[0]                                   # el de menor antigüedad = el más reciente
        es_del_usuario = email in m.remitente
        es_el_ultimo = m.id == ultimo.id
        if skip_filters or (not es_del_usuario and es_el_ultimo):
            a_procesar.append(ultimo if skip_filters else m)
    return consulta, a_procesar


def extraer_datos(m: MensajeGmail) -> Dict[str, str]:
    """Convierte un mensaje en el diccionario que usa la ingesta (como ``extract_email_data``)."""
    return {
        "from_email": m.remitente, "to_email": m.destinatario, "subject": m.asunto, "page_content": m.cuerpo,
        "id": m.id, "thread_id": m.thread_id, "send_time": f"hace {m.minutos} min",
    }
```

```python
"""Lección 3.4 · El buzón simulado y los filtros."""
for m in BUZON:
    print(f"{m.id:<4} hilo {m.thread_id}  hace {m.minutos:>4} min  {'sin leer' if m.no_leido else 'leído':<8} {m.asunto[:45]}")

casos = [
    ("Por defecto", dict()),
    ("--include-read", dict(include_read=True)),
    ("--skip-filters", dict(skip_filters=True)),
    ("--include-read --skip-filters --minutes-since 4000", dict(include_read=True, skip_filters=True, minutes_since=4000)),
]
for titulo, opciones in casos:
    consulta, correos = buscar_correos(**opciones)
    print(f"\n{titulo}\n  consulta: {consulta}\n  se procesarían: {[m.id for m in correos]}")
```

🔍 **Qué ha pasado.** El buzón tiene siete mensajes: `m1` (reunión), `m2` (aviso), `m3` (boletín), un **hilo de dos mensajes** `m4a`/`m4b` (el último lo escribiste tú), `m6` (ya leído) y `m5` (muy antiguo). Por defecto se procesan `m1`, `m2` y `m3`: `m4a` se descarta porque no es el último del hilo; `m4b`, porque es tuyo; `m6`, por estar leído; `m5`, por quedar fuera de la ventana. Con `--include-read` entra `m6`. Con `--skip-filters`, en vez de `m4a` se procesa el **último del hilo** (`m4b`). Con todo activado, `m4b` aparece **dos veces** (lo encuentra la búsqueda a través de `m4a` y de `m4b`): el `run_ingest.py` del repositorio no elimina duplicados; en la práctica cae en el mismo hilo de LangGraph (Lección 4).

📘 **El diccionario `extraer_datos`.** Sus claves son las del tipo `EmailData` que define el repositorio (`schemas.py`): `id`, `thread_id`, `from_email`, `subject`, `page_content`, `send_time` y `to_email`, todas de texto. En el repositorio (`run_ingest.py`) `send_time` es la cabecera `Date` del mensaje; en el buzón simulado es un texto del tipo «hace 20 min».

⚠️ **Limitaciones de la API de Gmail** (`README`): (1) no hay un «dame todos los correos de un periodo»: todo se basa en la **búsqueda** de Gmail, que puede **retrasarse** con mensajes muy recientes (retraso de indexación) y no garantiza incluir todos los que cumplen los criterios; (2) la recuperación es en **dos etapas** (buscar ids y luego traer el hilo completo), necesaria porque la búsqueda no garantiza información completa del hilo. Si faltan correos: aumenta `--minutes-since`, usa `--include-read` y/o `--skip-filters`.

### 3.5 Marcar como leído al terminar

🎓 **Teoría.** El grafo de Gmail añade un nodo: cuando el agente llama a `Done`, en lugar de terminar directamente, pasa por **`mark_as_read_node`**, que marca el correo como leído usando su `id`. En el repositorio, `should_continue` devuelve `"mark_as_read_node"` si hay un `Done`.

💻 **Código** — *ejemplo final*

```python
def marcar_como_leido(id_correo: str) -> bool:
    """Marca como leído un mensaje del buzón simulado (en Gmail real: quitar la etiqueta ``UNREAD``).

    Returns:
        ``True`` si el mensaje existía.
    """
    for m in BUZON:
        if m.id == id_correo:
            m.no_leido = False
            return True
    return False


def mark_as_read_node(state: State) -> None:
    """Último nodo del agente: marca el correo como leído cuando la tarea ha terminado (``Done``).

    Nota (se deduce del código del curso): solo se llega aquí por ``Done``. Si el usuario ignora un borrador
    (``END`` desde el gestor de interrupciones) o el router ignora el correo, NO se marca como leído.
    """
    id_correo = obtener_id_correo(state["email_input"])
    if id_correo:
        print(f"   📬 Marcando como leído: {id_correo}")
        marcar_como_leido(id_correo)


def should_continue(state: State) -> Literal["interrupt_handler", "mark_as_read_node"]:
    """Arista condicional: con ``Done`` (o sin llamadas) se marca como leído; si no, pasa por el gestor de interrupciones."""
    ultimo = state["messages"][-1]
    if not ultimo.tool_calls or any(llamada["name"] == "Done" for llamada in ultimo.tool_calls):
        return "mark_as_read_node"
    return "interrupt_handler"


def construir_agente():
    """Compila el agente: llm_call -> interrupt_handler -> (llm_call | END) y Done -> mark_as_read_node -> END."""
    constructor = StateGraph(State)
    constructor.add_node("llm_call", llm_call)
    constructor.add_node("interrupt_handler", interrupt_handler)
    constructor.add_node("mark_as_read_node", mark_as_read_node)
    constructor.add_edge(START, "llm_call")
    constructor.add_conditional_edges(
        "llm_call", should_continue,
        {"interrupt_handler": "interrupt_handler", "mark_as_read_node": "mark_as_read_node"},
    )
    constructor.add_edge("mark_as_read_node", END)
    return constructor.compile()
```

🔍 **Qué ha pasado.** Solo se definen funciones. `mark_as_read_node` no devuelve nada (no cambia el estado); su efecto es marcar el mensaje en el buzón. En Gmail real consistiría en quitar la etiqueta `UNREAD`.

⚠️ **Detalle que se deduce del código del curso (no probado con Gmail real).** Solo se llega a `mark_as_read_node` por `Done`. Si el router **ignora** el correo, o el usuario **ignora** un borrador o un aviso (el flujo acaba con `END`), el correo **no se marca como leído**. Con la ingesta por defecto (solo sin leer) y una tarea *cron* cada 10 minutos, esos correos volverían a ingerirse mientras sigan dentro de la ventana `--minutes-since`. Si no lo quieres, considera marcar como leído también en esos casos.

### 📌 Conceptos de la Lección 3

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Grafo de Gmail | Mismo agente, otras herramientas y formato de entrada | `email_assistant_hitl_memory_gmail` |
| Credenciales | API de Gmail y Calendar + OAuth «Desktop app» + `setup_gmail.py` | `.secrets/secrets.json` → `token.json` |
| Consulta de búsqueda | Los parámetros se traducen a una búsqueda de Gmail | `to:X OR from:X after:TS is:unread` |
| Filtros por defecto | Sin leer · no enviado por ti · último del hilo | `not is_from_user and is_latest_in_thread` |
| `--skip-filters` | Salta remitente y posición; usa el último del hilo | No salta el filtro de sin leer |
| `mark_as_read_node` | Marca el correo como leído al terminar con `Done` | `Done → mark_as_read_node → END` |
| Límites de Gmail | Búsqueda con retraso; recuperación en dos etapas | Subir `--minutes-since` |

---

## Lección 4 · Ingesta: del correo al servidor

**Objetivo:** enviar correos de Gmail a un servidor LangGraph como ejecuciones, y verlos en Agent Inbox.

### 4.1 Un hilo de LangGraph por hilo de Gmail

🎓 **Teoría.** El script de ingesta usa el **SDK de LangGraph** (`langgraph_sdk`) para pasar cada correo al asistente que se ejecuta en un servidor. Por debajo solo usa la API de Gmail para filtrar los correos según los parámetros. Para cada correo:

1. **Calcula un `thread_id` estable** a partir del hilo de Gmail (un UUID derivado de un hash MD5): el mismo hilo de Gmail siempre cae en el mismo hilo de LangGraph.
2. **Obtiene o crea** ese hilo en el servidor.
3. Si el hilo ya existía, **borra sus ejecuciones anteriores** para no acumular estado.
4. Guarda el **id del correo** en los metadatos del hilo.
5. Crea una **ejecución** con el correo como entrada y `multitask_strategy="rollback"` (si había una ejecución en curso en ese hilo, se revierte y se empieza de nuevo).

💻 **Código** — adaptado de `src/email_assistant/tools/gmail/run_ingest.py` (el buscador es el simulado)

```python
def id_hilo_langgraph(gmail_thread_id: str) -> str:
    """UUID estable para un hilo de Gmail: el mismo hilo de Gmail siempre cae en el mismo hilo de LangGraph."""
    return str(uuid.UUID(hex=hashlib.md5(gmail_thread_id.encode("UTF-8")).hexdigest()))


def entrada_del_grafo(datos: Dict[str, str]) -> Dict[str, Dict[str, str]]:
    """Entrada del grafo (``StateInput``) a partir de los datos de un mensaje, con el formato Gmail."""
    return {"email_input": {
        "from": datos["from_email"], "to": datos["to_email"], "subject": datos["subject"],
        "body": datos["page_content"], "id": datos["id"],
    }}


async def ingestar_correo(datos: Dict[str, str], graph_name: str, url: str = URL_LOCAL) -> Tuple[str, Any]:
    """Envía un correo a un servidor LangGraph (local con ``langgraph dev`` o alojado).

    Pasos (los del ``ingest_email_to_langgraph`` del repositorio):

    1. Calcula un ``thread_id`` estable a partir del hilo de Gmail.
    2. Obtiene ese hilo del servidor o lo crea.
    3. Si ya existía, borra sus ejecuciones anteriores para no acumular estado.
    4. Guarda el id del correo en los metadatos del hilo.
    5. Crea una ejecución con el correo como entrada y ``multitask_strategy="rollback"``.

    Args:
        datos: Diccionario de ``extraer_datos``.
        graph_name: Nombre del grafo en ``langgraph.json``.
        url: URL del servidor.

    Returns:
        Tupla ``(thread_id, ejecución)``.
    """
    from langgraph_sdk import get_client  # importación local: el resto del archivo funciona sin el SDK

    cliente = get_client(url=url)
    thread_id = id_hilo_langgraph(datos["thread_id"])
    print(f"   Hilo de Gmail {datos['thread_id']} → hilo de LangGraph {thread_id}")

    existia = False
    try:
        await cliente.threads.get(thread_id)
        existia = True
        print(f"   Hilo existente: {thread_id}")
    except Exception:
        print(f"   Creando hilo nuevo: {thread_id}")
        await cliente.threads.create(thread_id=thread_id)

    if existia:
        try:
            for ejecucion in await cliente.runs.list(thread_id):
                print(f"   Borrando ejecución anterior {ejecucion['run_id']}")
                try:
                    await cliente.runs.delete(thread_id, ejecucion["run_id"])
                except Exception as error:
                    print(f"   No se pudo borrar {ejecucion['run_id']}: {error}")
        except Exception as error:
            print(f"   Error al listar/borrar ejecuciones: {error}")

    await cliente.threads.update(thread_id, metadata={"email_id": datos["id"]})
    ejecucion = await cliente.runs.create(
        thread_id, graph_name, input=entrada_del_grafo(datos), multitask_strategy="rollback",
    )
    print(f"   Ejecución creada en el hilo {thread_id} (grafo {graph_name})")
    return thread_id, ejecucion


async def ingestar_buzon(
    email: str = MI_CORREO, minutes_since: int = 120, graph_name: str = GRAPH_NAME, url: str = URL_LOCAL,
    include_read: bool = False, skip_filters: bool = False, early: bool = False,
) -> int:
    """Busca en el buzón simulado y envía cada correo a LangGraph (equivalente a ``fetch_and_process_emails``).

    Returns:
        0 si todo fue bien, 1 si hubo un error (por ejemplo, no hay servidor en esa URL).
    """
    consulta, correos = buscar_correos(email, minutes_since, include_read, skip_filters)
    print(f"   Consulta de Gmail (simulada): {consulta}")
    if not correos:
        print("   No hay correos que cumplan los criterios")
        return 0
    print(f"   {len(correos)} correo(s) a procesar")
    try:
        for i, m in enumerate(correos):
            if early and i > 0:
                print(f"   Parada anticipada tras {i} correo(s)")
                break
            print(f"\n   Correo {i + 1}/{len(correos)}: «{m.asunto}» de {m.remitente}")
            await ingestar_correo(extraer_datos(m), graph_name, url)
        return 0
    except Exception as error:
        print(f"   ❌ Error al procesar los correos: {type(error).__name__}: {error}")
        return 1
```

🔍 **Qué ha pasado.** Solo se definen funciones. `ingestar_buzon` reúne las dos mitades: busca (aquí, en el buzón simulado) y envía cada correo con `ingestar_correo`. En el repositorio, la primera mitad llama a la API real de Gmail; el resto es lo mismo.

📘 **Dos diferencias respecto al código del repositorio** (comprobación propia con `langgraph-sdk 0.4.10`): (1) `client.runs.list(...)` devuelve diccionarios, así que el identificador de cada ejecución es `ejecucion["run_id"]`; el repositorio usa `run_info.id`, que fallaría con un diccionario (el `try/except` lo ocultaría, y las ejecuciones antiguas no se borrarían). (2) El repositorio **no** elimina duplicados ni implementa `--rerun` (hay un `TODO`); el ejemplo omite `--rerun`.

### 4.2 Ingerir sin servidor: la misma ingesta, dentro del proceso

💻 **Código** — *ejemplo final · llama al modelo · simula las respuestas del usuario*

```python
def _politica_usuario(accion: Optional[dict]) -> str:
    """Decisión simulada del usuario en Agent Inbox: ignora los avisos y acepta todo lo demás."""
    return "ignore" if accion and accion["action"].startswith("Asistente de correo:") else "accept"


def demo_local() -> None:
    """Lección 4.2: la misma ingesta pero dentro del proceso (sin servidor). Llama al modelo."""
    print("\n===== Lección 4.2 · Ingesta local (sin servidor) =====")
    grafo, _ = nuevo_entorno()
    consulta, correos = buscar_correos()
    print(f"   Consulta (simulada): {consulta}\n   Correos a procesar: {[m.id for m in correos]}")
    for m in correos:
        datos = extraer_datos(m)
        thread_id = id_hilo_langgraph(datos["thread_id"])
        hilo = {"configurable": {"thread_id": thread_id}}
        print(f"\n   --- Correo {m.id}: «{m.asunto}» (hilo de LangGraph {thread_id[:8]}…) ---")
        pendiente = avanzar(grafo, entrada_del_grafo(datos), hilo)
        for _ in range(10):                                 # el humano responde desde Agent Inbox; aquí, una política fija
            if not pendiente:
                break
            pendiente = responder(grafo, hilo, _politica_usuario(pendiente))
    sin_leer = [m.id for m in BUZON if m.no_leido]
    print(f"\n   Correos que siguen sin leer tras la ingesta: {sin_leer}")
    print("   (Solo se marcan como leídos los que terminan con la herramienta Done; los ignorados siguen sin leer.)")


demo_local()
```

🔍 **Qué ha pasado.** Para cada correo que devuelve el buscador se calcula el mismo `thread_id` que usaría la ingesta, se ejecuta el asistente hasta su primera interrupción y se responde con una **política fija** que simula a la persona en Agent Inbox: se ignoran los avisos (`notify`) y se acepta todo lo demás. Con el modelo real, el boletín (`m3`) lo ignora el router, el aviso (`m2`) pide una decisión y la reunión (`m1`) llega a `schedule_meeting` y `write_email`. Al final, solo los correos que terminaron con `Done` (`m1`) quedan marcados como leídos.

### 4.3 Ingerir con un servidor local

🎓 **Teoría (`README`).** Con la autenticación lista:

1. Arrancar el servidor: `langgraph dev`.
2. En otra terminal, ejecutar el script de ingesta:

```bash
python src/email_assistant/tools/gmail/run_ingest.py --email lance@langgraph.dev --minutes-since 1000
```

Por defecto usa la URL del despliegue local (`http://127.0.0.1:2024`), busca correos de los últimos 1000 minutos en este ejemplo, usa el SDK de LangGraph para pasar cada correo al asistente y el grafo `email_assistant_hitl_memory_gmail`.

| Parámetro | Para qué | Valor por defecto |
|---|---|---|
| `--email` | Dirección cuyos correos se buscan | (obligatorio, o la variable `EMAIL_ADDRESS`) |
| `--minutes-since` | Solo correos más recientes que estos minutos | 60 en el `README` · 120 en el código |
| `--graph-name` | Grafo que procesa los correos | `email_assistant_hitl_memory_gmail` |
| `--url` | URL del despliegue | `http://127.0.0.1:2024` |
| `--rerun` | Reprocesar correos ya procesados | falso |
| `--early` | Parar tras procesar un correo | falso |
| `--include-read` | Incluir correos ya leídos | falso (solo sin leer) |
| `--skip-filters` | No filtrar | falso |

⚠️ El `README` y el código discrepan en el valor por defecto de `--minutes-since` (60 frente a 120); el `--mock` que menciona el `README` para correos simulados no aparece en el código del script que recoge el curso.

Con el ejemplo final, el equivalente (sobre el buzón simulado, sin Gmail) es:

```bash
# Terminal 1 · desde la carpeta que contiene el langgraph.json de ejemplo (ver abajo)
langgraph dev

# Terminal 2 · desde la raíz del curso, con el entorno activado
python "06-Modulo-6-Despliegue/06-Modulo-6-Ejemplo-Final.py" ingesta --url http://127.0.0.1:2024
```

> **Sugerencia (no del curso): `langgraph.json` para el ejemplo final.** Guárdalo en `06-Modulo-6-Despliegue/langgraph.json`; apunta a las variables `email_assistant` y `graph` del ejemplo (ambas **sin** checkpointer ni store):
>
> ```json
> {
>   "dependencies": ["."],
>   "graphs": {
>     "email_assistant_hitl_memory_gmail": "./06-Modulo-6-Ejemplo-Final.py:email_assistant",
>     "cron": "./06-Modulo-6-Ejemplo-Final.py:graph"
>   },
>   "env": "../../.env"
> }
> ```
>
> `env` es relativo a este archivo: `../../.env` es el `.env` compartido de `LangChainAcademy`. Ajusta los `..` si mueves la carpeta.

### Comprobado en un servidor local

Esta ingesta se probó contra un servidor `langgraph dev` **real** (LangGraph 1.2.18, `langgraph-api` 0.16.7, `langgraph-sdk` 0.4.10), con un **modelo simulado** en lugar de OpenAI (no se gastó ninguna llamada) y con el `langgraph.json` de la sugerencia anterior. Resultado:

| Comprobación | Resultado |
|---|---|
| El servidor carga los dos grafos del `langgraph.json` (`email_assistant_hitl_memory_gmail` y `cron`), compilados sin checkpointer ni store | ✅ |
| Primera ingesta: 3 hilos de LangGraph y 3 ejecuciones | ✅ `m1` → hilo **interrumpido** (el asistente pide revisión), `m2` → **interrumpido** (aviso `notify`), `m3` (boletín) → ignorado por el router, hilo **inactivo** (`idle`) |
| Metadatos del hilo | ✅ `email_id` = id del correo |
| Segunda ingesta de los mismos correos | ✅ «Borrando ejecución anterior…» y una sola ejecución por hilo: el hilo se reutiliza |
| La plataforma suministra checkpointer y store | ✅ el hilo conserva su estado y su `next` entre llamadas sin que el grafo los declare |
| Grafo `cron`: ejecución única con `runs.wait` | ✅ devuelve `status: success` y `exit_code: 0` |
| `client.crons.create(...)` / `crons.delete(...)` contra el servidor local | ✅ respondió y se borró (solo se comprobó que la API responde; **no** se esperó a que se disparase) |

⚠️ Lo que **no** demuestra esta prueba: el comportamiento con OpenAI real, con Gmail real, con Agent Inbox ni en un despliegue alojado.

⚠️ **Puerto ocupado.** `langgraph dev` usa el 2024 por omisión; si está ocupado, **cambia de puerto por su cuenta** (lo avisa en su salida) y la ingesta recibirá un `ReadError` o un fallo de conexión. Mira la línea «🚀 API» al arrancar y pasa esa URL con `--url`.

### 4.4 Conectar Agent Inbox

🎓 **Teoría (`README`).** Tras la ingesta puedes ver todos los hilos interrumpidos en Agent Inbox (<https://dev.agentinbox.ai/>):

| Campo | Despliegue local | Despliegue alojado |
|---|---|---|
| Deployment URL | `http://127.0.0.1:2024` | `https://tu-asistente-xxx.us.langgraph.app` |
| Assistant/Graph ID | `email_assistant_hitl_memory_gmail` | `email_assistant_hitl_memory_gmail` |
| Name | un nombre cualquiera | un nombre cualquiera |
| LangSmith API Key | – | tu `LANGSMITH_API_KEY` (la pide la bandeja al añadir un despliegue alojado) |

Los hilos que ves son los de la ingesta: aceptar, editar, ignorar o dar feedback crea un `Command(resume=…)` que se envía de vuelta (Módulo 4). **No probado** con la bandeja en el navegador.

### 📌 Conceptos de la Lección 4

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Ingesta | Pasar correos al asistente que corre en un servidor | `langgraph_sdk.get_client(url=…)` |
| `thread_id` estable | Mismo hilo de Gmail → mismo hilo de LangGraph | `uuid.UUID(hex=md5(thread_id).hexdigest())` |
| Limpieza de ejecuciones | Evita acumular estado al reingerir el mismo hilo | `runs.list` + `runs.delete` |
| `rollback` | Si hay una ejecución en curso en el hilo, se revierte | `multitask_strategy="rollback"` |
| Metadatos del hilo | Guardan el id del correo | `threads.update(thread_id, metadata=…)` |
| Parámetros de `run_ingest` | `--email`, `--minutes-since`, `--include-read`, `--skip-filters`… | Tabla de 4.3 |
| Agent Inbox | URL + id de grafo (+ clave de LangSmith si es alojado) | <https://dev.agentinbox.ai/> |

---

## Lección 5 · Despliegue alojado y cron

**Objetivo:** pasar del portátil a un despliegue alojado y programar la ingesta.

> ⚠️ **Todo lo de esta lección está sin probar**: necesita una cuenta de LangSmith con acceso a *Deployments*, un repositorio en GitHub y credenciales reales de Gmail. Se explica a partir del vídeo y del `README`.

### 5.1 Crear el despliegue

🎓 **Teoría.** Con las credenciales de Gmail listas, el despliegue alojado (LangGraph Platform) es simple:

| Paso | Qué hacer |
|---|---|
| 1 | En **LangSmith** → **Deployments** → **New Deployment** |
| 2 | Conectarlo a **tu *fork*** del repositorio `agents-from-scratch` y elegir la rama |
| 3 | Darle un nombre (por ejemplo `TuNombre-Email-Assistant`) |
| 4 | Añadir las **variables de entorno**: `OPENAI_API_KEY`, `GMAIL_SECRET` (el diccionario completo de `.secrets/secrets.json`) y `GMAIL_TOKEN` (el diccionario completo de `.secrets/token.json`) |
| 5 | **Submit**: crea el despliegue |
| 6 | Copiar la **API URL** (`https://tu-asistente-xxx.us.langgraph.app`) de la página del despliegue |

En el despliegue puedes ver las trazas a lo largo del tiempo: todos los correos y las decisiones de clasificación. Con un despliegue alojado, **Postgres** gestiona la persistencia, tanto del *store* (las memorias) como de todos los hilos; Agent Inbox, conectado a la URL del despliegue, visualiza esos hilos igual que en local.

⚠️ `GMAIL_SECRET` y `GMAIL_TOKEN` son **credenciales de tu cuenta de Google**: se pegan solo en las variables del despliegue, no en el código ni en el repositorio.

### 5.2 Ingesta contra el despliegue

🎓 **Teoría (`README`).** Con el despliegue en marcha, se prueba la ingesta puntual apuntando a su URL:

```bash
python src/email_assistant/tools/gmail/run_ingest.py --email lance@langchain.dev --minutes-since 2440 --include-read --url https://tu-asistente-xxx.us.langgraph.app
```

### 5.3 El cron

🎓 **Teoría.** Para automatizar la ingesta (en un despliegue alojado) se configura una tarea programada con el script incluido. Por defecto se ejecuta **cada 10 minutos** y consulta la API de Gmail para ver si ha llegado algún correo nuevo que cumpla los criterios. Se compone de dos piezas:

| Pieza | Qué hace |
|---|---|
| `src/email_assistant/cron.py` | Define un grafo sencillo (`graph`) que llama a la misma función `fetch_and_process_emails` de la ingesta. Está envuelta en un grafo para poder ejecutarse como *cron* alojado |
| `src/email_assistant/tools/gmail/setup_cron.py` | Crea la tarea programada con `client.crons.create(...)` del SDK de LangGraph |

```bash
python src/email_assistant/tools/gmail/setup_cron.py --email lance@langchain.dev --url https://tu-asistente-xxx.us.langgraph.app
```

| Parámetro de `setup_cron` | Para qué | Valor por defecto |
|---|---|---|
| `--email` | Dirección cuyos correos se ingieren | (obligatorio) |
| `--url` | URL del despliegue | (obligatorio) |
| `--minutes-since` | Ventana de tiempo de cada ejecución | 60 |
| `--schedule` | Expresión cron | `"*/10 * * * *"` (cada 10 minutos) |
| `--graph-name` | Grafo que procesa los correos | `email_assistant_hitl_memory_gmail` |
| `--include-read` | Incluir leídos | falso |

💻 **Código** — adaptado de `cron.py` y `setup_cron.py`

```python
@dataclass(kw_only=True)
class JobKickoff:
    """Estado de entrada del grafo ``cron`` (son los parámetros de la ingesta)."""

    email: str
    minutes_since: int = 60
    graph_name: str = GRAPH_NAME
    url: str = URL_LOCAL
    include_read: bool = False
    skip_filters: bool = False
    early: bool = False
    # Campos de salida: el nodo devuelve ``status`` y ``exit_code``, así que deben existir en el estado
    # (en el ``cron.py`` del repositorio no están declarados).
    status: str = ""
    exit_code: int = 0


async def lanzar_ingesta(state: JobKickoff) -> Dict[str, Any]:
    """Nodo único del grafo ``cron``: ejecuta la ingesta con los parámetros recibidos."""
    print(f"Ingesta programada: correos de los últimos {state.minutes_since} min de {state.email} → {state.url}")
    codigo = await ingestar_buzon(
        state.email, state.minutes_since, state.graph_name, state.url, state.include_read, state.skip_filters, state.early,
    )
    return {"status": "success" if codigo == 0 else "error", "exit_code": codigo}


# Grafo «cron» de langgraph.json (en el repositorio: cron.py:graph)
_cron_builder = StateGraph(JobKickoff)
_cron_builder.add_node("ingest_emails", lanzar_ingesta)
_cron_builder.add_edge(START, "ingest_emails")
graph = _cron_builder.compile()


async def crear_cron(
    email: str, url: str, minutes_since: int = 60, schedule: str = "*/10 * * * *",
    graph_name: str = GRAPH_NAME, include_read: bool = False,
) -> Any:
    """Registra en un despliegue ALOJADO una tarea programada que ejecuta el grafo ``cron``.

    Args:
        email: Dirección cuyos correos se ingieren.
        url: URL del despliegue (``https://….us.langgraph.app``).
        minutes_since: Ventana de tiempo de cada ejecución.
        schedule: Expresión cron (por defecto, cada 10 minutos).
        graph_name: Grafo del asistente al que se envían los correos.
        include_read: Incluir correos ya leídos.

    Returns:
        La tarea programada creada.
    """
    from langgraph_sdk import get_client

    cliente = get_client(url=url)
    entrada = {
        "email": email, "minutes_since": minutes_since, "graph_name": graph_name, "url": url,
        "include_read": include_read, "skip_filters": False, "early": False,
    }
    return await cliente.crons.create("cron", schedule=schedule, input=entrada)   # «cron» = nombre del grafo
```

🔍 **Qué ha pasado.** Solo se definen el estado de entrada (`JobKickoff`: los parámetros de la ingesta), el nodo que lanza la ingesta, el grafo compilado y la función que registra la tarea en un despliegue alojado. `crear_cron` llama a `client.crons.create("cron", schedule=…, input=…)`, donde `"cron"` es el **nombre del grafo** en `langgraph.json`.

📘 **Una diferencia respecto al repositorio** (comprobación propia): el nodo del `cron.py` del repositorio devuelve `{"status": …, "exit_code": …}`, pero `JobKickoff` no declara esos campos; en LangGraph, un nodo que devuelve claves que no están en el estado provoca un error de actualización inválida tras terminar la ingesta. El ejemplo declara `status` y `exit_code` en el estado.

📘 **Ampliación oficial** (documentación de LangSmith, tareas programadas: <https://docs.langchain.com/langsmith/cron-jobs>): (1) **todas las expresiones cron se interpretan en UTC**: convierte tu hora local antes de escribir `--schedule`. (2) `client.crons.create(...)` crea una tarea **sin estado**: cada ejecución abre un **hilo nuevo** (con `create_for_thread` se asocia a un hilo concreto); en las tareas sin estado, `on_run_completed` decide si el hilo se borra al terminar (`"delete"`, por omisión) o se conserva (`"keep"`). (3) La documentación insiste en que es **muy importante borrar las tareas que ya no sirvan**, porque pueden generar cargos inesperados por llamadas al modelo. (4) La página dice que LangSmith Deployment admite tareas cron; **no precisa** si también existen en un servidor local, de modo que aquí se tratan como una función del despliegue alojado (el servidor `langgraph dev` incluye un planificador interno, pero **no se ha probado** programar nada con él).

⚠️ **Sugerencia (no del curso): un cron activo cuesta.** Cada ejecución puede lanzar llamadas al modelo por cada correo nuevo, cada 10 minutos. Si dejas de usarlo, bórralo.

### 5.4 Gestionar los crons

🎓 **Teoría (`README`).** Para ver, actualizar o borrar tareas existentes se usa el SDK de LangGraph. El `README` escribe `client.crons.list()`:

📘 **Diferencia comprobada con `langgraph-sdk 0.4.10`:** el cliente de crons **no tiene** el método `list`; sus métodos son `create`, `create_for_thread`, `search`, `count`, `update` y `delete`. Para listar se usa **`search()`**. Comprobado contra un servidor local: `create` y `delete` responden y `search()` devuelve las tareas existentes.

💻 **Código** — *no se ejecuta aquí: necesita una URL de despliegue*

```python
from langgraph_sdk import get_client


async def listar_y_borrar_crons(url: str, cron_id: Optional[str] = None) -> None:
    """Lista las tareas programadas de un despliegue y, si se indica, borra una.

    Args:
        url: URL del despliegue (``https://….us.langgraph.app``).
        cron_id: Identificador de la tarea a borrar; si es ``None`` solo se lista.
    """
    client = get_client(url=url)
    for tarea in await client.crons.search():          # el README escribe ``list()``, que ya no existe
        print(tarea["cron_id"], tarea["schedule"])
    if cron_id:
        await client.crons.delete(cron_id)


# asyncio.run(listar_y_borrar_crons("https://tu-despliegue.us.langgraph.app"))
```

🔍 **Qué ha pasado.** Solo se define la función; la llamada está comentada porque necesita un despliegue. Para una tarea ya creada, `cron_id` es el identificador que devolvió `crear_cron`.

### 📌 Conceptos de la Lección 5

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Despliegue alojado | Repositorio de GitHub conectado a LangSmith | New Deployment |
| Variables del despliegue | Claves y credenciales, no van en el código | `OPENAI_API_KEY`, `GMAIL_SECRET`, `GMAIL_TOKEN` |
| API URL | Dirección del despliegue; se usa en la ingesta y en Agent Inbox | `https://….us.langgraph.app` |
| Cron | Ingesta periódica (por defecto cada 10 minutos) | `client.crons.create("cron", schedule=…, input=…)` |
| Grafo `cron` | Envuelve la ingesta en un grafo desplegable | `StateGraph(JobKickoff)` |
| Gestión de crons | Listar y borrar con el SDK | `client.crons.search()` · `client.crons.delete(id)` |

---

## Resumen del Módulo 6

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Probar en local | `langgraph dev` (servidor en `http://127.0.0.1:2024`) |
| Declarar mis grafos | `langgraph.json`: `"graphs": {"nombre": "./archivo.py:variable"}` |
| Compilar para desplegar | `graph.compile()` — sin `checkpointer` ni `store` |
| Compilar para probar en un script | `graph.compile(checkpointer=InMemorySaver(), store=InMemoryStore())` |
| Enviar un correo al servidor | `client.runs.create(thread_id, graph_name, input=…, multitask_strategy="rollback")` |
| Hilo estable por hilo de Gmail | `uuid.UUID(hex=hashlib.md5(id.encode()).hexdigest())` |
| Procesar también los leídos | `--include-read` |
| Saltarme los filtros de remitente y posición | `--skip-filters` (no salta el de sin leer) |
| Programar la ingesta (alojado) | `client.crons.create("cron", schedule="*/10 * * * *", input={…})` |
| Listar / borrar crons | `client.crons.search()` (el README dice `list()`, que no existe) · `client.crons.delete(cron_id)` |
| Ver los hilos interrumpidos | Agent Inbox → URL del despliegue + id del grafo (+ clave de LangSmith si es alojado) |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| `ModuleNotFoundError: email_assistant` | El repositorio instala el paquete con `dependencies: ["."]`; aquí el código vive en el ejemplo final |
| Compilar con `checkpointer`/`store` el grafo desplegable | La plataforma los suministra: compila sin ellos |
| Faltan correos en la ingesta | Búsqueda de Gmail con retraso o filtros: sube `--minutes-since`, usa `--include-read` y/o `--skip-filters` |
| Los correos ignorados se reingieren | Solo `Done` marca como leído (deducido del código; no probado con Gmail real) |
| `--skip-filters` no procesa leídos | No salta el filtro de sin leer: añade `--include-read` |
| Credenciales de Google en el repositorio | `.secrets/` y los valores de `GMAIL_SECRET`/`GMAIL_TOKEN` no se suben ni se pegan en ningún sitio |
| Cuenta personal sin acceso al OAuth | «Audience» = *External* y añádete como usuario de prueba |
| El cron sigue funcionando y cuesta | Bórralo con `client.crons.delete(…)` si ya no lo usas |
| Error de «claves no declaradas» al terminar el cron | El estado del grafo `cron` debe declarar lo que devuelve el nodo (`status`, `exit_code`) |
| Las ejecuciones antiguas no se borran | `runs.list` devuelve diccionarios: usa `ejecucion["run_id"]` |

### ✅ Lista de comprobación

- [ ] He visto el vídeo «Deployment» (y la introducción del módulo, que no tiene transcripción)
- [ ] Sé la diferencia entre despliegue local, contenedor independiente y Cloud SaaS
- [ ] Sé qué archivos necesita una aplicación LangGraph y cómo se escribe `graphs` en `langgraph.json`
- [ ] Sé por qué el grafo desplegable se compila sin `checkpointer` ni `store`
- [ ] Entiendo la consulta de búsqueda de Gmail y los tres filtros por defecto
- [ ] He probado el buscador simulado con `--include-read` y `--skip-filters`
- [ ] Entiendo cómo la ingesta crea un hilo por hilo de Gmail y lanza una ejecución con `rollback`
- [ ] Sé cómo se crea un despliegue alojado y qué variables lleva
- [ ] Sé qué hace el cron y cómo se borra
- [ ] He ejecutado el [ejemplo final](#ejemplo-final-integrador-del-módulo-6) (`python 06-Modulo-6-Ejemplo-Final.py`)
- [ ] (Opcional, **no probado**) He conectado mi Gmail real y mi despliegue

---

## Ejemplo final integrador del Módulo 6

Archivo: [`06-Modulo-6-Ejemplo-Final.py`](06-Modulo-6-Ejemplo-Final.py). Es el asistente del Módulo 5 listo para desplegar, **autocontenido** y con **Gmail simulado**: no se conecta a Gmail, Google Calendar ni LangSmith. Incluye el formato de entrada de Gmail, el buscador con sus filtros, el nodo de marcar como leído, el cliente de ingesta (con `langgraph_sdk`), el grafo `cron` y un `langgraph.json` de ejemplo.

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| `LANGGRAPH_JSON_EJEMPLO`, `demo_estructura` | 1.3 | `langgraph.json` y rutas `archivo:variable` |
| `email_assistant`, `nuevo_entorno` | 2 | Compilado sin / con checkpointer y store |
| `MensajeGmail`, `crear_buzon`, `construir_consulta`, `buscar_correos` | 3.4 | Consulta tipo Gmail y filtros (simulados) |
| `parse_email`, `obtener_id_correo` | 3.3 | Formato de entrada de Gmail |
| `mark_as_read_node`, `should_continue`, `construir_agente` | 3.5 | `Done → mark_as_read_node → END` |
| `id_hilo_langgraph`, `entrada_del_grafo`, `ingestar_correo`, `ingestar_buzon` | 4.1 | Un hilo por hilo de Gmail; `runs.create` con `rollback` |
| `demo_local` | 4.2 | Ingesta sin servidor |
| `demo_ingesta` | 4.3 | Ingesta contra `langgraph dev` |
| `JobKickoff`, `lanzar_ingesta`, `graph`, `crear_cron`, `demo_cron` | 5.3 | Grafo y registro del cron |
| Resto (router, agente, memoria) | Módulos 2-5 | Sin cambios salvo lo indicado |

### Código completo

```python
"""
EJEMPLO FINAL DEL MÓDULO 6 · Asistente de correo listo para DESPLEGAR (Gmail simulado + ingesta + cron)
=======================================================================================================

Un único programa autocontenido que reúne TODO lo explicado en el Módulo 6 de «Project: Ambient
Agents with LangGraph». Parte del asistente con «human in the loop» y memoria del Módulo 5 y le añade
lo necesario para ejecutarlo como un servicio: entrada con formato Gmail, un nodo que marca el correo
como leído, un cliente de ingesta que envía correos a un servidor LangGraph, un grafo ``cron`` que
repite esa ingesta y un ``langgraph.json`` de ejemplo.

IMPORTANTE · GMAIL ESTÁ SIMULADO. Este archivo NO se conecta a Gmail ni a Google Calendar: no hay OAuth,
ni claves de Google, ni llamadas a la API. Un «buzón» en memoria imita la búsqueda de Gmail y sus filtros
(sin leer, remitente, posición en el hilo) para que se vea cómo funciona la ingesta. Las herramientas del
asistente siguen siendo simuladas. Conectar un Gmail real (credenciales, ``run_ingest`` del repositorio)
se explica en la guía, pero NO se ha probado: necesita tu propia cuenta de Google.

    Lección 1 · Local frente a alojado, y la estructura de una aplicación LangGraph
        ``demo_estructura``          ``langgraph.json`` de ejemplo y comprobación de las rutas de los grafos.
    Lección 2 · La plataforma pone el checkpointer y el store
        ``email_assistant``          Compilado SIN ellos (para ``langgraph dev``/despliegue).
        ``nuevo_entorno``            Compilado CON ellos (para probar en un script).
    Lección 3 · Gmail (simulado): formato de entrada y buscador con filtros
        ``buscar_correos``           Consulta tipo Gmail + los tres filtros por defecto y ``--skip-filters``.
        ``mark_as_read_node``        Marca el correo como leído al terminar (herramienta ``Done``).
    Lección 4 · Ingesta
        ``ingestar_correo``          Un hilo de LangGraph por hilo de Gmail + ``runs.create(...)`` con ``rollback``.
        ``demo_local``               Lo mismo, pero dentro del proceso (sin servidor).
    Lección 5 · Despliegue alojado y cron
        ``graph`` / ``crear_cron``   Grafo ``cron`` (``JobKickoff``) y registro con ``client.crons.create``.

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY``. Opcional: ``LANGSMITH_*``.
* Paquetes: langchain, langchain-openai, langgraph, langgraph-sdk, python-dotenv, pydantic (ver ``requirements.txt``).
* ``demo_ingesta`` necesita un servidor en marcha (``langgraph dev``, que requiere ``langgraph-cli[inmem]``).
  ``demo_cron`` necesita un despliegue ALOJADO (LangSmith Deployment); no se ha probado contra uno real.
* Las demos ``estructura`` y ``buscador`` no llaman al modelo. ``local`` e ``ingesta`` sí.

Cambiar de modelo
-----------------
El modelo se define en UNA línea (``MODELO``). El curso usa ``openai:gpt-4.1``. Alternativa DeepSeek
(requiere ``pip install langchain-deepseek`` y ``DEEPSEEK_API_KEY``)::

    init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)

Límites: este módulo depende de ``tool_choice="required"`` y de ``with_structured_output``; con DeepSeek
pueden comportarse distinto y no se ha probado.

Uso
---
    python 06-Modulo-6-Ejemplo-Final.py                          # estructura + buscador + local
    python 06-Modulo-6-Ejemplo-Final.py estructura buscador
    python 06-Modulo-6-Ejemplo-Final.py ingesta --url http://127.0.0.1:2024   # con `langgraph dev` en marcha
    python 06-Modulo-6-Ejemplo-Final.py cron --url https://TU-DESPLIEGUE.us.langgraph.app --email tu@correo
    # demos: estructura | buscador | local | ingesta | cron   (por defecto, solo las tres primeras)
"""

import argparse
import asyncio
import hashlib
import json
import sys
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta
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
    """Extrae los cuatro campos de un correo, aceptando dos formatos de entrada.

    * Formato de los módulos 2-5: ``author``, ``to``, ``subject``, ``email_thread``.
    * Formato Gmail (el que envía la ingesta): ``from``, ``to``, ``subject``, ``body`` (y ``id``).

    En el repositorio son dos funciones distintas (``parse_email`` y ``parse_gmail``, esta última devuelve
    también el id); aquí una sola acepta ambos formatos para no duplicar los nodos del grafo.

    Args:
        email_input: Diccionario con el correo.

    Returns:
        Tupla ``(author, to, subject, email_thread)``.
    """
    autor = email_input.get("author") or email_input.get("from", "")
    hilo = email_input.get("email_thread") or email_input.get("body", "")
    return autor, email_input["to"], email_input["subject"], hilo


def obtener_id_correo(email_input: Dict[str, str]) -> Optional[str]:
    """Id del mensaje de Gmail (clave ``id``), o ``None`` si el correo no viene de Gmail."""
    return email_input.get("id")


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
# 3. PROMPTS DE ACTUALIZACIÓN DE MEMORIA (Módulo 5; traducidos del repositorio)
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
# 8. MEMORIA: STORE, PERFILES Y ACTUALIZACIÓN (Módulo 5, Lecciones 1 y 2)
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
# 9. ROUTER DE TRIAJE E INTERRUPCIÓN TRAS EL AVISO, CON MEMORIA (Módulo 5, Lección 3)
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
# 10. AGENTE CON INTERRUPCIONES Y MEMORIA (Módulo 5, Lección 3)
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


# =============================================================================
# 11. GMAIL SIMULADO (Lección 3): un buzón en memoria con el comportamiento de la búsqueda de Gmail
# =============================================================================
# El repositorio usa la API real de Gmail (``googleapiclient``) con credenciales OAuth. Aquí NO hay nada de
# eso: este buzón imita la búsqueda y los filtros de ``run_ingest.py`` para poder estudiarlos sin cuenta de Google.
MI_CORREO = "lance@empresa.com"
URL_LOCAL = "http://127.0.0.1:2024"            # `langgraph dev` escucha aquí por defecto
GRAPH_NAME = "email_assistant_hitl_memory_gmail"   # nombre del grafo en langgraph.json (el del repositorio)


@dataclass
class MensajeGmail:
    """Un mensaje del buzón simulado.

    Attributes:
        id: Identificador del mensaje.
        thread_id: Identificador del hilo de Gmail al que pertenece.
        remitente: Cabecera ``From``.
        destinatario: Cabecera ``To``.
        asunto: Cabecera ``Subject``.
        cuerpo: Contenido del mensaje.
        minutos: Antigüedad del mensaje en minutos.
        no_leido: ``True`` si está sin leer.
    """

    id: str
    thread_id: str
    remitente: str
    destinatario: str
    asunto: str
    cuerpo: str
    minutos: int
    no_leido: bool = True


def crear_buzon() -> List[MensajeGmail]:
    """Crea un buzón de ejemplo que ejercita cada filtro de la ingesta."""
    yo = f"Lance Martín <{MI_CORREO}>"
    return [
        MensajeGmail("m1", "t1", "Gestor del cliente <gestor@cliente.com>", yo, "Temporada de impuestos: programemos una llamada",
                     "Lance:\n\nOtra vez es temporada de impuestos y quería programar una llamada para hablar de tus estrategias "
                     "de planificación fiscal de este año.\n\n¿Estás disponible la semana que viene? Me vendría mejor el martes "
                     "o el jueves por la tarde, unos 45 minutos.\n\nUn saludo,\nGestor", minutos=20),
        MensajeGmail("m2", "t2", "Administración de sistemas <sysadmin@empresa.com>", yo, "Mantenimiento programado - caída de la base de datos",
                     "Hola, equipo:\n\nEsta noche, de 2:00 a 4:00, haremos el mantenimiento programado de la base de datos "
                     "de producción. Los servicios de base de datos estarán fuera de servicio.\n\nGracias,\nEquipo de sistemas", minutos=35),
        MensajeGmail("m3", "t3", "Ofertas <marketing@promos.example>", yo, "¡Boletín de promociones de otoño!",
                     "Descuentos de hasta el 50 % solo esta semana. Pulsa aquí para ver todas las ofertas.", minutos=50),
        # Hilo de dos mensajes: el último lo ha escrito el propio usuario → el filtro de remitente y el de posición lo descartan.
        MensajeGmail("m4a", "t4", "Pareja <pareja@casa.example>", yo, "¿Cena?",
                     "Oye, ¿prefieres comida italiana o india esta noche?", minutos=90),
        MensajeGmail("m4b", "t4", yo, "Pareja <pareja@casa.example>", "Re: ¿Cena?",
                     "Italiana, que hace frío.", minutos=80, no_leido=False),
        # Mensaje ya leído (solo aparece con --include-read).
        MensajeGmail("m6", "t6", "Compañera <ana@empresa.com>", yo, "Informe de la semana pasada",
                     "Adjunto el informe. Sin prisa.", minutos=100, no_leido=False),
        # Mensaje antiguo (fuera de la ventana --minutes-since por defecto).
        MensajeGmail("m5", "t5", "Revista <info@revista.example>", yo, "Tu suscripción se renovará",
                     "Tu suscripción anual se renovará el mes que viene.", minutos=3000),
    ]


BUZON: List[MensajeGmail] = crear_buzon()


def construir_consulta(email: str, minutes_since: int, include_read: bool) -> str:
    """Traduce los parámetros de la ingesta a una consulta de búsqueda de Gmail (como ``run_ingest.py``).

    Args:
        email: Dirección cuyos mensajes se buscan (remitente o destinatario).
        minutes_since: Solo mensajes más recientes que estos minutos (0 = sin límite).
        include_read: Si es ``False`` se añade ``is:unread``.

    Returns:
        La consulta, p. ej. ``to:yo@x.com OR from:yo@x.com after:1745432245 is:unread``.
    """
    consulta = f"to:{email} OR from:{email}"
    if minutes_since > 0:
        despues = int((datetime.now() - timedelta(minutes=minutes_since)).timestamp())
        consulta += f" after:{despues}"
    if not include_read:
        consulta += " is:unread"
    return consulta


def buscar_correos(
    email: str = MI_CORREO,
    minutes_since: int = 120,
    include_read: bool = False,
    skip_filters: bool = False,
    buzon: Optional[List[MensajeGmail]] = None,
) -> Tuple[str, List[MensajeGmail]]:
    """Simula la búsqueda y el filtrado de ``fetch_and_process_emails`` del repositorio.

    1. Búsqueda: mensajes donde ``email`` es remitente o destinatario, dentro de la ventana de tiempo y,
       salvo ``include_read``, sin leer.
    2. Para cada resultado se obtiene el hilo completo y se identifica el mensaje más reciente.
    3. Filtros por defecto (``should_process = skip_filters or (not is_from_user and is_latest_in_thread)``):
       se descartan los mensajes enviados por el propio usuario y los que no son el último del hilo.
       Con ``skip_filters`` no se aplican y se procesa SIEMPRE el último mensaje del hilo.

    Args:
        email: Dirección del usuario.
        minutes_since: Ventana de tiempo en minutos.
        include_read: Incluir mensajes ya leídos.
        skip_filters: Saltarse los filtros de remitente y de posición en el hilo.
        buzon: Buzón donde buscar (por defecto, el global ``BUZON``).

    Returns:
        Tupla ``(consulta, mensajes_a_procesar)``.
    """
    buzon = BUZON if buzon is None else buzon
    consulta = construir_consulta(email, minutes_since, include_read)
    encontrados = [
        m for m in buzon
        if (email in m.remitente or email in m.destinatario)
        and (minutes_since <= 0 or m.minutos <= minutes_since)
        and (include_read or m.no_leido)
    ]
    a_procesar: List[MensajeGmail] = []
    for m in encontrados:
        hilo = sorted((x for x in buzon if x.thread_id == m.thread_id), key=lambda x: x.minutos)
        ultimo = hilo[0]                                   # el de menor antigüedad = el más reciente
        es_del_usuario = email in m.remitente
        es_el_ultimo = m.id == ultimo.id
        if skip_filters or (not es_del_usuario and es_el_ultimo):
            a_procesar.append(ultimo if skip_filters else m)
    return consulta, a_procesar


def extraer_datos(m: MensajeGmail) -> Dict[str, str]:
    """Convierte un mensaje en el diccionario que usa la ingesta (como ``extract_email_data``)."""
    return {
        "from_email": m.remitente, "to_email": m.destinatario, "subject": m.asunto, "page_content": m.cuerpo,
        "id": m.id, "thread_id": m.thread_id, "send_time": f"hace {m.minutos} min",
    }


def marcar_como_leido(id_correo: str) -> bool:
    """Marca como leído un mensaje del buzón simulado (en Gmail real: quitar la etiqueta ``UNREAD``).

    Returns:
        ``True`` si el mensaje existía.
    """
    for m in BUZON:
        if m.id == id_correo:
            m.no_leido = False
            return True
    return False


def mark_as_read_node(state: State) -> None:
    """Último nodo del agente: marca el correo como leído cuando la tarea ha terminado (``Done``).

    Nota (se deduce del código del curso): solo se llega aquí por ``Done``. Si el usuario ignora un borrador
    (``END`` desde el gestor de interrupciones) o el router ignora el correo, NO se marca como leído.
    """
    id_correo = obtener_id_correo(state["email_input"])
    if id_correo:
        print(f"   📬 Marcando como leído: {id_correo}")
        marcar_como_leido(id_correo)


def should_continue(state: State) -> Literal["interrupt_handler", "mark_as_read_node"]:
    """Arista condicional: con ``Done`` (o sin llamadas) se marca como leído; si no, pasa por el gestor de interrupciones."""
    ultimo = state["messages"][-1]
    if not ultimo.tool_calls or any(llamada["name"] == "Done" for llamada in ultimo.tool_calls):
        return "mark_as_read_node"
    return "interrupt_handler"


def construir_agente():
    """Compila el agente: llm_call -> interrupt_handler -> (llm_call | END) y Done -> mark_as_read_node -> END."""
    constructor = StateGraph(State)
    constructor.add_node("llm_call", llm_call)
    constructor.add_node("interrupt_handler", interrupt_handler)
    constructor.add_node("mark_as_read_node", mark_as_read_node)
    constructor.add_edge(START, "llm_call")
    constructor.add_conditional_edges(
        "llm_call", should_continue,
        {"interrupt_handler": "interrupt_handler", "mark_as_read_node": "mark_as_read_node"},
    )
    constructor.add_edge("mark_as_read_node", END)
    return constructor.compile()


# =============================================================================
# 12. COMPOSICIÓN (Lección 2: SIN checkpointer ni store para desplegar; CON ellos para probar en un script)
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
# 13. UTILIDADES DE LAS DEMOS (stream hasta la interrupción y reanudar)
# =============================================================================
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


# =============================================================================
# 14. INGESTA: ENVIAR CORREOS AL SERVIDOR LANGGRAPH (Lección 4; adaptado de ``run_ingest.py``)
# =============================================================================
def id_hilo_langgraph(gmail_thread_id: str) -> str:
    """UUID estable para un hilo de Gmail: el mismo hilo de Gmail siempre cae en el mismo hilo de LangGraph."""
    return str(uuid.UUID(hex=hashlib.md5(gmail_thread_id.encode("UTF-8")).hexdigest()))


def entrada_del_grafo(datos: Dict[str, str]) -> Dict[str, Dict[str, str]]:
    """Entrada del grafo (``StateInput``) a partir de los datos de un mensaje, con el formato Gmail."""
    return {"email_input": {
        "from": datos["from_email"], "to": datos["to_email"], "subject": datos["subject"],
        "body": datos["page_content"], "id": datos["id"],
    }}


async def ingestar_correo(datos: Dict[str, str], graph_name: str, url: str = URL_LOCAL) -> Tuple[str, Any]:
    """Envía un correo a un servidor LangGraph (local con ``langgraph dev`` o alojado).

    Pasos (los del ``ingest_email_to_langgraph`` del repositorio):

    1. Calcula un ``thread_id`` estable a partir del hilo de Gmail.
    2. Obtiene ese hilo del servidor o lo crea.
    3. Si ya existía, borra sus ejecuciones anteriores para no acumular estado.
    4. Guarda el id del correo en los metadatos del hilo.
    5. Crea una ejecución con el correo como entrada y ``multitask_strategy="rollback"``.

    Args:
        datos: Diccionario de ``extraer_datos``.
        graph_name: Nombre del grafo en ``langgraph.json``.
        url: URL del servidor.

    Returns:
        Tupla ``(thread_id, ejecución)``.
    """
    from langgraph_sdk import get_client  # importación local: el resto del archivo funciona sin el SDK

    cliente = get_client(url=url)
    thread_id = id_hilo_langgraph(datos["thread_id"])
    print(f"   Hilo de Gmail {datos['thread_id']} → hilo de LangGraph {thread_id}")

    existia = False
    try:
        await cliente.threads.get(thread_id)
        existia = True
        print(f"   Hilo existente: {thread_id}")
    except Exception:
        print(f"   Creando hilo nuevo: {thread_id}")
        await cliente.threads.create(thread_id=thread_id)

    if existia:
        try:
            for ejecucion in await cliente.runs.list(thread_id):
                print(f"   Borrando ejecución anterior {ejecucion['run_id']}")
                try:
                    await cliente.runs.delete(thread_id, ejecucion["run_id"])
                except Exception as error:
                    print(f"   No se pudo borrar {ejecucion['run_id']}: {error}")
        except Exception as error:
            print(f"   Error al listar/borrar ejecuciones: {error}")

    await cliente.threads.update(thread_id, metadata={"email_id": datos["id"]})
    ejecucion = await cliente.runs.create(
        thread_id, graph_name, input=entrada_del_grafo(datos), multitask_strategy="rollback",
    )
    print(f"   Ejecución creada en el hilo {thread_id} (grafo {graph_name})")
    return thread_id, ejecucion


async def ingestar_buzon(
    email: str = MI_CORREO, minutes_since: int = 120, graph_name: str = GRAPH_NAME, url: str = URL_LOCAL,
    include_read: bool = False, skip_filters: bool = False, early: bool = False,
) -> int:
    """Busca en el buzón simulado y envía cada correo a LangGraph (equivalente a ``fetch_and_process_emails``).

    Returns:
        0 si todo fue bien, 1 si hubo un error (por ejemplo, no hay servidor en esa URL).
    """
    consulta, correos = buscar_correos(email, minutes_since, include_read, skip_filters)
    print(f"   Consulta de Gmail (simulada): {consulta}")
    if not correos:
        print("   No hay correos que cumplan los criterios")
        return 0
    print(f"   {len(correos)} correo(s) a procesar")
    try:
        for i, m in enumerate(correos):
            if early and i > 0:
                print(f"   Parada anticipada tras {i} correo(s)")
                break
            print(f"\n   Correo {i + 1}/{len(correos)}: «{m.asunto}» de {m.remitente}")
            await ingestar_correo(extraer_datos(m), graph_name, url)
        return 0
    except Exception as error:
        print(f"   ❌ Error al procesar los correos: {type(error).__name__}: {error}")
        return 1


# =============================================================================
# 15. CRON: REPETIR LA INGESTA CADA N MINUTOS (Lección 5; adaptado de ``cron.py`` y ``setup_cron.py``)
# =============================================================================
@dataclass(kw_only=True)
class JobKickoff:
    """Estado de entrada del grafo ``cron`` (son los parámetros de la ingesta)."""

    email: str
    minutes_since: int = 60
    graph_name: str = GRAPH_NAME
    url: str = URL_LOCAL
    include_read: bool = False
    skip_filters: bool = False
    early: bool = False
    # Campos de salida: el nodo devuelve ``status`` y ``exit_code``, así que deben existir en el estado
    # (en el ``cron.py`` del repositorio no están declarados).
    status: str = ""
    exit_code: int = 0


async def lanzar_ingesta(state: JobKickoff) -> Dict[str, Any]:
    """Nodo único del grafo ``cron``: ejecuta la ingesta con los parámetros recibidos."""
    print(f"Ingesta programada: correos de los últimos {state.minutes_since} min de {state.email} → {state.url}")
    codigo = await ingestar_buzon(
        state.email, state.minutes_since, state.graph_name, state.url, state.include_read, state.skip_filters, state.early,
    )
    return {"status": "success" if codigo == 0 else "error", "exit_code": codigo}


_cron_builder = StateGraph(JobKickoff)
_cron_builder.add_node("ingest_emails", lanzar_ingesta)
_cron_builder.add_edge(START, "ingest_emails")
graph = _cron_builder.compile()   # grafo «cron» de langgraph.json (en el repositorio: cron.py:graph)


async def crear_cron(
    email: str, url: str, minutes_since: int = 60, schedule: str = "*/10 * * * *",
    graph_name: str = GRAPH_NAME, include_read: bool = False,
) -> Any:
    """Registra en un despliegue ALOJADO una tarea programada que ejecuta el grafo ``cron``.

    Args:
        email: Dirección cuyos correos se ingieren.
        url: URL del despliegue (``https://….us.langgraph.app``).
        minutes_since: Ventana de tiempo de cada ejecución.
        schedule: Expresión cron (por defecto, cada 10 minutos).
        graph_name: Grafo del asistente al que se envían los correos.
        include_read: Incluir correos ya leídos.

    Returns:
        La tarea programada creada.
    """
    from langgraph_sdk import get_client

    cliente = get_client(url=url)
    entrada = {
        "email": email, "minutes_since": minutes_since, "graph_name": graph_name, "url": url,
        "include_read": include_read, "skip_filters": False, "early": False,
    }
    return await cliente.crons.create("cron", schedule=schedule, input=entrada)   # «cron» = nombre del grafo


# =============================================================================
# 16. LANGGRAPH.JSON DE EJEMPLO (Lección 1)
# =============================================================================
LANGGRAPH_JSON_EJEMPLO = {
    "dependencies": ["."],
    "graphs": {
        GRAPH_NAME: "./06-Modulo-6-Ejemplo-Final.py:email_assistant",
        "cron": "./06-Modulo-6-Ejemplo-Final.py:graph",
    },
    "env": "../../.env",
}


# =============================================================================
# 17. DEMOS
# =============================================================================
def demo_estructura() -> None:
    """Lecciones 1-2: estructura de la aplicación y quién pone el checkpointer y el store. No llama al modelo."""
    print("\n===== Lecciones 1-2 · Estructura de una aplicación LangGraph =====")
    print("   langgraph.json de ejemplo (pensado para guardarlo junto a este archivo):")
    print("   " + json.dumps(LANGGRAPH_JSON_EJEMPLO, indent=2).replace("\n", "\n   "))
    print("\n   Cada entrada de «graphs» es  «ruta/al/archivo.py:variable»  y la variable debe ser un grafo COMPILADO:")
    for nombre, destino in LANGGRAPH_JSON_EJEMPLO["graphs"].items():
        variable = destino.rsplit(":", 1)[1]
        objeto = globals()[variable]
        print(f"   · {nombre:<36} → {variable:<16} ({type(objeto).__name__})")
    print("\n   ¿Lleva el grafo desplegable un checkpointer o un store propios?")
    print(f"   · email_assistant.checkpointer = {email_assistant.checkpointer!r}   store = {email_assistant.store!r}   → los pone la plataforma")
    grafo, _ = nuevo_entorno()
    print(f"   · grafo para scripts (nuevo_entorno): checkpointer = {type(grafo.checkpointer).__name__}   store = {type(grafo.store).__name__}")


def demo_buscador() -> None:
    """Lección 3: la consulta de Gmail y los tres filtros por defecto (sobre el buzón simulado). No llama al modelo."""
    print("\n===== Lección 3 · Buscador de correos y filtros (Gmail simulado) =====")
    print("   Buzón simulado:")
    for m in BUZON:
        estado = "sin leer" if m.no_leido else "leído"
        print(f"   · {m.id:<4} hilo {m.thread_id}  hace {m.minutos:>4} min  {estado:<8} {m.remitente[:34]:<34} {m.asunto[:42]}")
    casos = [
        ("Por defecto (120 min, solo sin leer, con filtros)", dict()),
        ("--include-read", dict(include_read=True)),
        ("--skip-filters", dict(skip_filters=True)),
        ("--include-read --skip-filters --minutes-since 4000", dict(include_read=True, skip_filters=True, minutes_since=4000)),
    ]
    for titulo, opciones in casos:
        consulta, correos = buscar_correos(**opciones)
        print(f"\n   {titulo}\n   consulta: {consulta}\n   se procesarían: {[m.id for m in correos]}")


def _politica_usuario(accion: Optional[dict]) -> str:
    """Decisión simulada del usuario en Agent Inbox: ignora los avisos y acepta todo lo demás."""
    return "ignore" if accion and accion["action"].startswith("Asistente de correo:") else "accept"


def demo_local() -> None:
    """Lección 4.2: la misma ingesta pero dentro del proceso (sin servidor). Llama al modelo."""
    print("\n===== Lección 4.2 · Ingesta local (sin servidor) =====")
    grafo, _ = nuevo_entorno()
    consulta, correos = buscar_correos()
    print(f"   Consulta (simulada): {consulta}\n   Correos a procesar: {[m.id for m in correos]}")
    for m in correos:
        datos = extraer_datos(m)
        thread_id = id_hilo_langgraph(datos["thread_id"])
        hilo = {"configurable": {"thread_id": thread_id}}
        print(f"\n   --- Correo {m.id}: «{m.asunto}» (hilo de LangGraph {thread_id[:8]}…) ---")
        pendiente = avanzar(grafo, entrada_del_grafo(datos), hilo)
        for _ in range(10):                                 # el humano responde desde Agent Inbox; aquí, una política fija
            if not pendiente:
                break
            pendiente = responder(grafo, hilo, _politica_usuario(pendiente))
    sin_leer = [m.id for m in BUZON if m.no_leido]
    print(f"\n   Correos que siguen sin leer tras la ingesta: {sin_leer}")
    print("   (Solo se marcan como leídos los que terminan con la herramienta Done; los ignorados siguen sin leer.)")


def demo_ingesta(args: argparse.Namespace) -> None:
    """Lección 4: envía los correos del buzón simulado a un servidor LangGraph (necesita `langgraph dev`)."""
    print(f"\n===== Lección 4 · Ingesta contra un servidor ({args.url}) =====")
    codigo = asyncio.run(ingestar_buzon(
        args.email, args.minutes_since, args.graph_name, args.url, args.include_read, args.skip_filters, args.early,
    ))
    if codigo == 0:
        print(f"\n   ✅ Hecho. Abre Agent Inbox (https://dev.agentinbox.ai/) con la URL {args.url} y el grafo {args.graph_name}.")
    else:
        print("   ¿Está el servidor en marcha? Arráncalo con `langgraph dev` desde la carpeta que contiene langgraph.json.")


def demo_cron(args: argparse.Namespace) -> None:
    """Lección 5: registra la tarea programada en un despliegue ALOJADO (requiere --url de tu despliegue)."""
    print("\n===== Lección 5 · Registrar el cron en un despliegue alojado =====")
    if args.url == URL_LOCAL:
        print("   Omitida: indica la URL de TU despliegue alojado con --url (y tu correo con --email).")
        print("   Los crons son una función del despliegue alojado; no se ha probado contra uno real.")
        return
    cron = asyncio.run(crear_cron(args.email, args.url, args.minutes_since, graph_name=args.graph_name, include_read=args.include_read))
    print(f"   ✅ Tarea programada creada: {cron}")
    print('   Para verla o borrarla: `await client.crons.search()` / `await client.crons.delete(cron_id)` con langgraph_sdk.')


# =============================================================================
# 18. PUNTO DE ENTRADA
# =============================================================================
DEMOS_BARATAS = ["estructura", "buscador", "local"]


def main() -> None:
    """Ejecuta las demos pedidas por argumento (por defecto, ``estructura``, ``buscador`` y ``local``)."""
    analizador = argparse.ArgumentParser(description="Ejemplo final del Módulo 6 (Gmail simulado).")
    analizador.add_argument("demos", nargs="*", help="estructura | buscador | local | ingesta | cron")
    analizador.add_argument("--url", default=URL_LOCAL, help="URL del servidor LangGraph (local o alojado)")
    analizador.add_argument("--email", default=MI_CORREO, help="dirección cuyos correos se buscan")
    analizador.add_argument("--minutes-since", type=int, default=120, help="ventana de tiempo en minutos")
    analizador.add_argument("--graph-name", default=GRAPH_NAME, help="nombre del grafo en langgraph.json")
    analizador.add_argument("--include-read", action="store_true", help="incluir correos ya leídos")
    analizador.add_argument("--skip-filters", action="store_true", help="saltarse los filtros de remitente y posición en el hilo")
    analizador.add_argument("--early", action="store_true", help="parar tras el primer correo")
    args = analizador.parse_args()

    demos: Dict[str, Callable[[], None]] = {
        "estructura": demo_estructura,
        "buscador": demo_buscador,
        "local": demo_local,
        "ingesta": lambda: demo_ingesta(args),
        "cron": lambda: demo_cron(args),
    }
    for nombre in args.demos or DEMOS_BARATAS:
        if nombre not in demos:
            print(f"Demo desconocida: {nombre!r}. Disponibles: {', '.join(demos)}")
            sys.exit(2)
        demos[nombre]()


if __name__ == "__main__":
    main()
```

### Cómo ejecutarlo

```bash
# Desde la raíz del curso, con el entorno activado (cualquier carpeta funciona):
python "06-Modulo-6-Despliegue/06-Modulo-6-Ejemplo-Final.py"                       # estructura + buscador + local
python "06-Modulo-6-Despliegue/06-Modulo-6-Ejemplo-Final.py" estructura buscador   # sin llamar al modelo
python "06-Modulo-6-Despliegue/06-Modulo-6-Ejemplo-Final.py" ingesta --url http://127.0.0.1:2024   # con `langgraph dev` en marcha
python "06-Modulo-6-Despliegue/06-Modulo-6-Ejemplo-Final.py" buscador --include-read --skip-filters
python "06-Modulo-6-Despliegue/06-Modulo-6-Ejemplo-Final.py" cron --url https://TU-DESPLIEGUE.us.langgraph.app --email tu@correo
```

| Demo | Qué hace | Coste / requisitos |
|---|---|---|
| `estructura` | `langgraph.json` de ejemplo y comprobación de los grafos | Gratis · sin modelo |
| `buscador` | Consulta tipo Gmail y filtros sobre el buzón simulado | Gratis · sin modelo |
| `local` | Ingesta dentro del proceso: router, agente, memoria y marcar como leído | Llama al modelo (varias llamadas por correo) |
| `ingesta` | Envía los correos al servidor y deja hilos interrumpidos para Agent Inbox | Necesita `langgraph dev` · el servidor llama al modelo |
| `cron` | Registra la tarea programada | Solo con `--url` de un despliegue **alojado** (no probado) |

🔍 **Qué verás:** (1) `estructura`: el `langgraph.json` y «checkpointer = None, store = None» para el grafo desplegable; (2) `buscador`: los cuatro casos de la Lección 3.4; (3) `local`: para `m1` dos interrupciones aceptadas y «Marcando como leído: m1»; para `m2` el aviso que el usuario ignora (se actualiza el perfil de triaje) y para `m3` la clasificación `IGNORE`; al final quedan sin leer `m2`, `m3`, `m4a` y `m5`.

⚠️ Con un modelo real **el flujo exacto cambia** (qué herramientas llama, cuántas revisiones pide). El buzón es **una lista en memoria de cada proceso**: lo que marca como leído el servidor no lo ve el cliente que lanza la ingesta, y viceversa.

---

## Fuentes

**Del curso**
- Transcripciones oficiales de los vídeos «Deployment» (Módulo 6) y «Memory» (final del Módulo 5), recogidas en `_archivo/transcripciones-originales/06-Modulo-6-Despliegue.md` y `05-Modulo-5-Memoria.md`.
- Repositorio `langchain-ai/agents-from-scratch`: <https://github.com/langchain-ai/agents-from-scratch> (`langgraph.json`, `src/email_assistant/{email_assistant_hitl_memory_gmail.py,cron.py}`, `src/email_assistant/tools/gmail/{README.md,run_ingest.py,setup_cron.py}`).
- Página del curso: <https://academy.langchain.com/courses/take/ambient-agents>

**Documentación oficial consultada para los apartados 📘**
- Estructura de una aplicación LangGraph: <https://docs.langchain.com/oss/python/langgraph/application-structure>
- Tareas programadas (*cron jobs*) en LangSmith Deployment: <https://docs.langchain.com/langsmith/cron-jobs>
- Agent Inbox (interfaz de desarrollo): <https://dev.agentinbox.ai/>

**Comprobación propia (no es documentación):** las diferencias señaladas con el código del repositorio (`run_id` en `runs.list`, campos del estado del *cron*, valores por defecto de `--minutes-since`) se comprobaron con `langgraph-sdk 0.4.10`/LangGraph 1.2.18 o leyendo el código del repositorio; el funcionamiento con un servidor `langgraph dev` se detalla en la Lección 4.

**Siguiente:** [Ejemplo global · Módulos 1 a 6](../07-Ejemplo-Global/Ejemplo-Global-Modulos-1-a-6.md).

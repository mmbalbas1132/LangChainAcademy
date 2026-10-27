# Módulo 5 · Proyecto final: el asistente de ventas de Chinook — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** todos los *system prompts*, descripciones de *tools*, preguntas de ejemplo y mensajes de salida de este documento y de su ejemplo final están en **español de España**, y los prompts piden al modelo que responda en ese idioma. Los **nombres** de funciones, tools, campos y subagentes (`create_deep_agent`, `make_graph`, `chinook-analyst`, `start_async_task`…) se mantienen en inglés porque son identificadores técnicos. Excepciones inevitables: los textos internos que genera la librería (descripciones de las tools, notificaciones de las tareas asíncronas, avisos) están en inglés, y las tablas de `Chinook.db` también.

> 📁 **Dónde ejecutar:** los fragmentos de las lecciones asumen que los ejecutas desde la **carpeta raíz del curso** (la que contiene `models.py`) con el entorno activado y las claves en el `.env`. El ejemplo final (`05-Modulo-5-Ejemplo-Final.py`) calcula sus rutas desde su propia ubicación y **funciona lanzado desde cualquier carpeta**. Guía de preparación (incluye WSL): [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> **Curso:** *Introduction to Deep Agents* (LangChain Academy) · **Módulo 5**
> **Qué es este documento:** reorganización *práctica* de `05-Modulo-5-Proyecto-Final-Asistente-de-Ventas.md` (que se conserva intacto en `_archivo/transcripciones-originales/`).
> **Fuentes:** lecciones de texto y vídeo de la plataforma, repositorio `langchain-ai/lca-deepagents` (`python/m5/`) y, donde se indica con 📘, comprobaciones hechas ejecutando `deepagents 0.7.32`, `langgraph-cli 0.4.40` (servidor `langgraph-api 0.16.7`), `langgraph-sdk 0.4.10` y `langchain-mcp-adapters 0.3.2`.
> **Idioma del código:** comentarios, docstrings, *prompts* y mensajes al modelo en español de España (en el curso original los *prompts* están en inglés).
> **Requisito previo:** [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md) (entorno funcionando) y los Módulos [1](../01-Modulo-1-Construyendo-un-Deep-Agent/01-Modulo-1-Construyendo-un-Deep-Agent-ESTUDIO.md), [2](../02-Modulo-2-Entorno-de-Ejecucion/02-Modulo-2-Entorno-de-Ejecucion-ESTUDIO.md), [3](../03-Modulo-3-Gestion-de-Contexto/03-Modulo-3-Gestion-de-Contexto-ESTUDIO.md) y [4](../04-Modulo-4-Subagentes/04-Modulo-4-Subagentes-ESTUDIO.md).

> ⚠️ **Sobre el código de este módulo.** El material de origen avisa de que `agent.py` y `subagents.py` de la Lección 3 están **reconstruidos** (la fuente usa `...` y omite imports y prompts), de que las plantillas de `call_agent_api.py` y del *homework* no aparecen en la página, y de que la Lección 5 muestra solo **fragmentos**. Aquí se marcan como «reconstrucción»; si difieren del fichero real del repositorio, manda el del repositorio. Además, el material **no incluye** la carpeta `sales_assistant/` (`AGENTS.md`, `skills/`, `tools/`, servidor de correo, `start.sh`, `data/chinook.db`): el ejemplo final **genera una versión propia equivalente** (textos, bandeja simulada y política de descuentos son **inventados para este ejemplo**, no del curso).
>
> Los fragmentos y el ejemplo final se han **ejecutado con un modelo simulado** (no con claves reales) y con servidores `langgraph dev` **reales** levantados en local: eso demuestra que el código es correcto y que las piezas (despliegue, SDK, MCP, aprobaciones por HTTP, subagentes asíncronos) se comportan como se explica, pero **no** demuestra que un modelo real tome las mismas decisiones. El **sandbox de LangSmith** y la **interfaz de chat** no se han probado con servicios reales (ver la Lección 5).

---

## Cómo usar esta guía

🎓 teoría (lección) → 💻 código inmediato → 🔍 lectura del resultado → 📌 tabla de conceptos al terminar cada lección.

| Icono | Significado |
|---|---|
| 🎓 | Teoría basada en la lección (texto/vídeo) |
| 💻 | Código listo para copiar, comentado y con docstrings |
| 🔍 | Qué ha pasado / cómo leer el resultado |
| ⚠️ | Trampa frecuente o precaución |
| 📘 | **Ampliación**: dato verificado ejecutando las versiones indicadas (o leyendo su código) que **no** aparece en la lección |
| 📝 | Autoevaluación (quiz) y ejercicio (*homework*) de la plataforma |
| 📌 | Tabla de conceptos de la lección |

> **Cómo estudiar cada lección (según el curso):** (1) ver el vídeo, (2) leer el resumen de aquí, (3) ejecutar el laboratorio, (4) hacer el quiz, (5) hacer el *homework* **antes** de mirar los ficheros `*_filled` de solución.

### Índice

| # | Lección | Qué aprenderás |
|---|---|---|
| 0 | Introducción del módulo | Solo vídeo, sin texto |
| 1 | [Visión general del proyecto](#lección-1--visión-general-del-proyecto) | Qué hace el asistente y qué piezas de los módulos 1–4 usa |
| 2 | [Despliegue local](#lección-2--despliegue-local) | `langgraph dev`, `langgraph.json`, Studio, API HTTP y SDK |
| 3 | [El asistente de ventas](#lección-3--el-asistente-de-ventas) | `AGENTS.md`, skills, subagentes, MCP, `make_graph`, aprobaciones |
| 4 | [Subagentes asíncronos](#lección-4--subagentes-asíncronos) | `AsyncSubAgent`, las cuatro tools, dos despliegues |
| 5 | [El asistente avanzado (opcional)](#lección-5--el-asistente-de-ventas-avanzado-opcional) | Sandbox por hilo y boletín asíncrono |
| – | [Resumen](#resumen-del-módulo-5) | Chuleta, trampas y checklist |
| – | [Ejemplo final integrador](#ejemplo-final-integrador-del-módulo-5) | Un programa con todo lo visto |

---

## 0 · Preparación específica del Módulo 5

| Necesidad | Para qué |
|---|---|
| Entorno de la Bienvenida (`pip install -r requirements.txt`) | `deepagents`, `langgraph-cli[inmem]`, `langgraph-sdk`, `langchain-mcp-adapters`, `mcp`, `langchain-quickjs`, `matplotlib`, `markdown`, `nh3`… |
| Clave del modelo en el `.env` (`ANTHROPIC_API_KEY` por defecto) | Todas las lecciones; si usas otro proveedor, cambia `models.py` (Módulo 1, Lección 3) |
| `models.py` en la raíz del curso | Los fragmentos hacen `from models import model, strong_model` |
| `resources/Chinook.db` (o la del curso 1) | El asistente consulta clientes y precios. El ejemplo final trabaja sobre una **copia temporal**: la original no se modifica nunca |
| `TAVILY_API_KEY` | Solo el boletín con investigación web (Lecciones 3 y 5). Sin ella, esa parte se omite |
| Cuenta de LangSmith **Plus o superior** + `LANGSMITH_API_KEY` | Solo la Lección 5 con sandbox (los sandboxes se **facturan**) |
| Puertos libres **2024** y **2025** | `langgraph dev` usa 2024 por defecto; el laboratorio asíncrono usa también 2025. Si alguno está ocupado en tu máquina, el ejemplo final acepta `M5_PUERTO_PRINCIPAL` y `M5_PUERTO_ESPECIALISTA` |
| Dos terminales | Lección 2 (homework) y Lección 4 (dos servidores a la vez) |

> 💰 **Coste:** el asistente encadena muchas llamadas (principal + varios subagentes + revisión) y el curso avisa de que cada flujo «puede tardar un par de minutos». Las demos del ejemplo final usan el modelo barato (Haiku) para los subagentes y el fuerte solo para el principal y el revisor. Sin cifras del curso para esta parte: **mide tú el coste** en LangSmith o en la consola de tu proveedor.

> 🪟 **WSL:** lanza `langgraph dev` y los scripts **dentro de WSL**. Para abrir Studio o la interfaz de chat desde el navegador de Windows en `http://localhost:2024`, el reenvío de `localhost` de WSL debería bastar. 💡 **Sugerencia (no del curso, sin probar aquí):** si no carga, prueba con la IP que devuelve `hostname -I` dentro de WSL, o con `--host 0.0.0.0` solo en una red de confianza (el valor por defecto, `127.0.0.1`, es el recomendado por la propia ayuda del comando).

---

## Mapa mental del módulo

```
                  Un asistente real = un deep agent + TEXTO (AGENTS.md y skills) + un servidor
                                              │
        ┌─────────────────────────────────────┼──────────────────────────────────────┐
        │                                     │                                      │
   SERVIR (Lección 2)                  ENSAMBLAR (Lección 3)                  AMPLIAR (Lecciones 4 y 5)
   `langgraph dev`                     create_deep_agent(...)                 subagente ASÍNCRONO
   langgraph.json → grafo              ├─ skills=["/skills"]                  AsyncSubAgent(graph_id, url)
   API HTTP + Studio + SDK             ├─ memory=["/AGENTS.md"]               start / check / update / cancel
                                       ├─ subagents (4 especialistas)         task_id en el estado `async_tasks`
                                       ├─ tools MCP (correo) ← make_graph     + SANDBOX por hilo
                                       ├─ CodeInterpreterMiddleware           (el agente escribe y ejecuta
                                       └─ interrupt_on (aprobaciones)          su propio código)
```

**Hilo conductor:** poco código, mucho texto; y un grafo que se **sirve** por HTTP en vez de invocarse desde un script.

---

## Lección 1 · Visión general del proyecto

### 1.1 🎓 Qué aprenderás

- Qué hace el **asistente de ventas de Chinook** y para quién trabaja.
- Qué piezas de los módulos 1–4 usa y para qué.
- Por qué «crear un deep agent requiere muy poco código».

### 1.2 🎓 El proyecto

Integra en un único proyecto real las piezas de los cuatro módulos anteriores: un **asistente de ventas** para **Jane Peacock**, *Sales Support Agent* de **Chinook** (distribuidora online de música).

| Qué hace | Cómo |
|---|---|
| Lee solicitudes de cotización (RFQ) | Bandeja de entrada **simulada** tipo Gmail |
| Consulta clientes y precios | Base de datos **Chinook** |
| Redacta respuestas | Jane las **aprueba antes de enviar** |
| Escribe un boletín musical semanal | Investigación en paralelo por género |
| Genera informes del rendimiento de su territorio | Métricas de la BD + gráfico |

Es **un único deep agent**, pero una aplicación completa y realista.

### 1.3 🎓 Idea clave: poco código, mucho texto

Crear un deep agent requiere **muy poco código**; gran parte del comportamiento está en **texto**:

- **`AGENTS.md`**: el manual de operaciones en texto plano.
- **`skills/`**: un *playbook* por tarea (cotización RFQ, boletín, informe de territorio).
- Un poco de código: las *tools*, los subagentes (diccionarios pequeños) y la llamada a `create_deep_agent()`.

Se despliega con **`langgraph dev`** sobre HTTP.

### 1.4 🎓 Qué funcionalidad se usa y para qué

| Funcionalidad | Uso en el asistente | Módulo |
|---|---|---|
| Subagentes | `chinook-analyst` (BD), `inbox-manager` (correo), `quote-reviewer` (revisión de cotizaciones) y, con búsqueda web, `genre-researcher` (boletín) | 4 |
| Subagentes en paralelo | El boletín lanza un `genre-researcher` por género a la vez y luego une los segmentos | 4 |
| Skills + `AGENTS.md` | Manual operativo en texto plano + un playbook por tarea | 3 |
| Sistema de archivos | Skills, `AGENTS.md`, registro de cotizaciones, HTML del boletín e informe, en un `FilesystemBackend` local | 2 |
| Intérprete | Cálculo **exacto** de cotizaciones (totales de línea y descuento por volumen, calculados y no estimados) | 2 |
| Human-in-the-loop | Aprobación al guardar un borrador de correo y al añadir un cliente nuevo | 1 |
| MCP | Correo mediante un servidor MCP **simulado** local (Gmail/OAuth real queda como extensión) | 1 |
| Lista de tareas (opcional) | `write_todos` con `TodoListMiddleware` para secuenciar el flujo RFQ | 4 |

**Siguiente:** desplegar un agente en local con `langgraph dev`.

### 📌 Conceptos de la Lección 1

| Concepto | Idea clave |
|---|---|
| Asistente de ventas | Un deep agent para Jane Peacock (cartera: clientes con `SupportRepId = 3`) |
| Poco código, mucho texto | El comportamiento vive en `AGENTS.md` y `skills/` |
| Servicio | Se despliega con `langgraph dev`, no se invoca desde un script |

---

## Lección 2 · Despliegue local

### 2.1 🎓 Qué aprenderás

- Qué es **desplegar** un agente y en qué se diferencia de `agent.invoke(...)` en un script.
- Levantar un agente como servicio local con `langgraph dev`.
- Declarar el grafo a servir con `langgraph.json`.
- Usar **Studio** y el endpoint `/docs`.
- Llamar al agente por HTTP con el **SDK de LangGraph**.

### 2.2 🎓 De script a servicio

- **Script:** ideal para tareas puntuales (`agent.invoke(...)` e imprimir).
- **Servicio:** necesario para un asistente con interfaz de chat (disponible siempre, acepta peticiones web).

`langgraph dev` (paquete `langgraph-cli`) crea en tu máquina un entorno parecido a un despliegue en la nube:

| Componente | Función |
|---|---|
| API HTTP | Expone el agente mediante endpoints |
| Persistencia | Guarda hilos y conversaciones |
| Memoria (*store*) | Almacén clave-valor a largo plazo |
| Cola de tareas | Gestiona las ejecuciones (*runs*) |
| Studio | Interfaz web de chat y depuración |

Tú escribes el agente (`create_deep_agent(...)`); el servidor lo envuelve con lo anterior.

**Studio** es la interfaz web incluida en `langgraph dev` (chat + depurador gráfico del ciclo del agente). **No** es la app de escritorio LangGraph Studio (solo macOS y requiere Docker): al ser el navegador hablando por HTTP, funciona igual en **Windows**, macOS y Linux.

### 2.3 🎓 Agent Server API

Con el servidor en marcha, la documentación interactiva está en **`http://localhost:2024/docs`**.

| Categoría | Endpoints principales |
|---|---|
| **Assistants** (grafo + configuración) | `POST /assistants` · `POST /assistants/search` · `GET /assistants/{id}/graph` · `GET /assistants/{id}/schemas` |
| **Threads** (estado de una conversación) | `POST /threads` · `GET /threads/{id}/state` · `GET /threads/{id}/history` · `POST /threads/search` |
| **Thread Runs** (una invocación) | `POST /threads/{id}/runs` · `…/runs/stream` · `…/runs/wait` · `…/runs/{run_id}/cancel` |
| **Store** (memoria a largo plazo) | `PUT /store/items` · `GET /store/items` · `POST /store/items/search` · `GET /store/namespaces` |
| Stateless runs | `POST /runs`, `/runs/stream`, `/runs/wait`, `/runs/batch` |
| Crons | `POST /runs/crons`, `POST /threads/{id}/runs/crons` |
| Streaming | `POST /threads/{id}/stream`, `/threads/{id}/stream/events` |
| A2A / MCP | `POST /a2a/{assistant_id}` · `/mcp/` (exponer el agente como agente A2A o servidor MCP) |
| Sistema | `GET /ok`, `/info`, `/metrics`, `/docs` |

⚠️ `langgraph dev` es **solo para desarrollo local**. Para producción (nube gestionada, servidor propio o autoalojado) hay consideraciones adicionales que la lección no cubre.

### 2.4 🎓 `langgraph.json`

Indica a `langgraph dev`: **qué grafo servir**, **dónde están las dependencias** y **qué archivo de entorno cargar**. No define endpoints: se generan solos.

### 2.5 💻 Laboratorio · Desplegar un agente básico

**Paso 1 · el agente** — `python/m5/hello/agent.py` del curso:

```python
# python/m5/hello/agent.py
from deepagents import create_deep_agent

from models import model

# langgraph.json apunta a esta variable: "./agent.py:graph"
graph = create_deep_agent(model=model)
```

`graph` debe ser una variable **a nivel de módulo** para que el servidor la encuentre.

**Paso 2 · la configuración** — `python/m5/hello/langgraph.json`:

```json
{
  "dependencies": ["../.."],
  "graphs": {
    "agent": "./agent.py:graph"
  },
  "env": "../../.env"
}
```

| Campo | Significado |
|---|---|
| `dependencies` | Ruta a las dependencias (`../..`) |
| `graphs.agent` | Nombre del asistente (`agent`) y referencia `./agent.py:graph` (`archivo:variable`) |
| `env` | Archivo de variables de entorno |

**Paso 3 ·** asegúrate de que la clave del modelo está en el entorno.

**Paso 4 · arrancar**

```bash
cd python/m5/hello
uv run langgraph dev
```

🔍 **Esperado (curso):** servidor en `http://localhost:2024` y Studio abierto en el navegador. En Studio: **chatear** con el agente y **recorrer la máquina de estados** (vista de grafo, avanzando nodo a nodo).

> 📘 **Ampliación (comprobada con `langgraph-cli 0.4.40` / `langgraph-api 0.16.7`).**
> - **Sin `uv`:** `python -m langgraph_cli dev` es equivalente a `langgraph dev`. Opciones útiles de la ayuda del comando: `--no-browser` (no abre el navegador), `--port`, `--host` (por defecto `127.0.0.1`), `--no-reload`, `--n-jobs-per-worker` (por defecto 10; lo usa la Lección 5) y `--allow-blocking` (solo desarrollo).
> - **Qué se crea en disco:** al arrancar, el servidor crea una carpeta oculta **`.langgraph_api/`** en el directorio desde el que lo lanzas (guarda el estado en desarrollo). Conviene ignorarla en git; el ejemplo final lanza el servidor en una carpeta temporal para no dejar rastro.
> - **Comprobación de salud:** `GET /ok` devuelve `{"ok": true, ...}`; el ejemplo final lo usa para saber cuándo el servidor está listo.
> - **El grafo puede ser una función:** `"agent": "./agent.py:graph_hola"` funciona también si `graph_hola` es una **función sin argumentos** que devuelve el grafo (así no se construye el modelo al importar el archivo). El archivo puede llamarse como quieras y estar en otra carpeta (se probó con una ruta relativa con `..`, espacios y guiones).

### 2.6 💻 Hablar con el servidor por HTTP (SDK de LangGraph)

El curso pide llamar al agente **por la API** (no desde Studio) con el SDK. La plantilla de `call_agent_api.py` no aparece en la lección (solo se citan `ASSISTANT_ID = "agent"` y `API_URL = "http://127.0.0.1:2024"`); esta es una **reconstrucción propia** equivalente:

```python
import asyncio

from langgraph_sdk import get_client

ASSISTANT_ID = "agent"  # la clave de "graphs" en langgraph.json
API_URL = "http://127.0.0.1:2024"
PREGUNTA = "Preséntate en una frase."  # TODO 3 del homework: una pregunta que provoque el uso de la tool


async def main() -> None:
    """Crea un hilo, lanza una ejecución contra el servidor y muestra la respuesta."""
    cliente = get_client(url=API_URL)
    hilo = await cliente.threads.create()  # el servidor guarda el hilo
    estado = await cliente.runs.wait(  # espera a que termine la ejecución
        hilo["thread_id"],
        ASSISTANT_ID,
        input={"messages": [{"role": "user", "content": PREGUNTA}]},
    )
    print(estado["messages"][-1]["content"])


asyncio.run(main())
```

🔍 Necesita el servidor en marcha (si no, falla la conexión HTTP). `runs.wait` devuelve el **estado final** del hilo; si el agente se pausa para pedir aprobación, ese estado incluye la clave `__interrupt__` (lo verás en la Lección 3).

### 2.7 📝 Quiz (respuestas)

1. ¿Qué significa desplegar con `langgraph dev`? → **A**: el agente corre como servicio accesible por API HTTP, no como script que invocas.
2. ¿Papel de `langgraph.json`? → **C**: qué grafo servir, dónde están las dependencias y qué `.env` cargar (los endpoints se generan solos).
3. ¿Qué es LangGraph Studio? → **B**: un cliente de la API del agente con chat y depuración gráfica por HTTP.

### 2.8 📝 Homework · Despliega tu propio agente

Dos partes: (1) desplegar un agente con tu herramienta y prompt; (2) hablar con él **por la API del servidor**, no desde Studio.

| Archivo del curso | Acción |
|---|---|
| `python/m5/homework/agent.py` | TODO 1 y TODO 2 |
| `python/m5/homework/call_agent_api.py` | TODO 3 |
| `python/m5/homework_filled/` | Solución (solo si te atascas): cazador de tormentas con récords de clima extremo |

- **TODO 1:** una tool `@tool` sobre un tema libre, consultando un diccionario de hechos (sin APIs ni claves).
- **TODO 2:** un *system prompt* con personalidad que indique **llamar a la tool antes de responder**.
- Arranca el servidor y chatea en Studio; **déjalo en ejecución** (`cd python/m5/homework && uv run langgraph dev`).
- **TODO 3:** en una **segunda terminal**, escribe en `call_agent_api.py` una pregunta que deba provocar el uso de la tool y ejecútalo (`cd python && uv run ./m5/homework/call_agent_api.py`).

Esqueleto orientativo (**no es del curso**; los `TODO` son para que los rellenes tú):

```python
from langchain_core.tools import tool

from deepagents import create_deep_agent

from models import model

HECHOS = {  # TODO 1: tu tema (aquí, un ejemplo con volcanes)
    "teide": "El Teide (Tenerife) mide 3 715 m y es el pico más alto de España.",
    "etna": "El Etna (Sicilia) es el volcán activo más alto de Europa.",
}


@tool
def buscar_hecho(tema: str) -> str:
    """Busca un hecho en el diccionario del tema.

    Args:
        tema: Palabra clave en minúsculas (por ejemplo, "teide").

    Returns:
        El hecho encontrado o un aviso si no hay datos.
    """
    return HECHOS.get(tema.lower(), "No tengo datos sobre ese tema.")


PROMPT = (  # TODO 2: dale personalidad y obliga a llamar a la tool antes de responder
    "Eres un vulcanólogo entusiasta. Antes de responder, llama SIEMPRE a buscar_hecho. Responde en español."
)

# `langgraph.json` apuntaría a esta variable: "./agent.py:graph"
graph = create_deep_agent(model=model, tools=[buscar_hecho], system_prompt=PROMPT)
```

### 2.9 ⚠️ Problemas frecuentes

- Clave del modelo no disponible → `langgraph dev` falla.
- Puerto 2024 ocupado → cierra la instancia anterior. *(Sugerencia general, no de la lección.)* En esta guía se comprobó que **también falla si otro programa usa el puerto** (en el entorno de pruebas ya lo usaba otro proceso): el ejemplo final lo detecta y lo explica.
- `call_agent_api.py` sin servidor activo → la conexión HTTP falla; deja `langgraph dev` corriendo.

**Docs:** [Servidor local](https://docs.langchain.com/oss/python/langgraph/local-server) · [Studio](https://docs.langchain.com/oss/python/langgraph/studio) · [API del Agent Server](https://docs.langchain.com/langsmith/server-api-ref) · [SDK de LangGraph](https://docs.langchain.com/langgraph-platform/sdk) · [Opciones de despliegue](https://docs.langchain.com/langsmith/deployment) · Curso: [LangSmith Deployment](https://academy.langchain.com/courses/langsmith-deployment)

### 📌 Conceptos de la Lección 2

| Concepto | Idea clave | Código / comando |
|---|---|---|
| Despliegue | El agente pasa de script a servicio HTTP con persistencia, store y cola | `langgraph dev` (puerto 2024) |
| `langgraph.json` | Grafo a servir + dependencias + `.env` | `"agent": "./agent.py:graph"` |
| Studio | Cliente web de la API (funciona en Windows) | `localhost:2024/docs` para la API |
| SDK | Cliente Python de la API | `get_client(url=…)` · `threads.create()` · `runs.wait(...)` |


---

## Lección 3 · El asistente de ventas

> ⚠️ `agent.py` y `subagents.py` del curso están **reconstruidos** (equivalentes y parciales): la fuente usa `...` y omite imports y prompts. Si difieren del repo, **manda el repo**. El ejemplo final contiene una versión **completa y ejecutable** propia de ambos.

### 3.1 🎓 Qué aprenderás

- Conocer el asistente terminado y cómo se relacionan sus piezas.
- Ver que su comportamiento está sobre todo en **texto plano** (`AGENTS.md`, `skills/`).
- Entender cómo `agent.py` ensambla el agente y por qué `langgraph.json` apunta a una **fábrica** (`make_graph`).
- Ejecutarlo localmente y probar sus tres flujos, con aprobaciones.

### 3.2 🎓 Conceptos clave

| Concepto | Descripción |
|---|---|
| Chinook Sales Assistant | Asistente para Jane Peacock (*Sales Support Agent*) |
| «Su cartera de clientes» (*book of business*) | Clientes con `Customer.SupportRepId = 3` |
| `AGENTS.md` | Manual de operaciones en texto plano (se carga con `memory=["/AGENTS.md"]`) |
| `skills/` | Un playbook por tarea: `rfq-quote`, `weekly-newsletter`, `territory-report` |
| Subagentes | `chinook-analyst`, `quote-reviewer`, `inbox-manager`, `genre-researcher` |
| MCP de correo | Servidor de correo simulado; sus tools se descubren al arrancar |
| `FilesystemBackend(virtual_mode=True)` | Limita las operaciones de archivos al directorio del proyecto |
| `CodeInterpreterMiddleware` | QuickJS para aritmética exacta y preparación de datos |
| `interrupt_on` | Pausa antes de escrituras sensibles (guardar borrador, añadir cliente) |
| `make_graph` | Función **fábrica asíncrona** que `langgraph dev` llama al arrancar |

Flujo: **Chat UI → HTTP → `langgraph dev` → asistente (`create_deep_agent(...)`)**, que lee la BD Chinook (SQL), sus playbooks (skills / `AGENTS.md`) y el correo (MCP simulado).

### 3.3 🎓 Estructura del proyecto

Estructura del curso (`python/m5/sales_assistant/`):

```text
sales_assistant/
├── agent.py          # ensambla el agente; único código de "cableado"
├── langgraph.json    # indica a langgraph dev qué grafo servir
├── start.sh          # inicia el servidor de correo + langgraph dev
├── AGENTS.md         # manual de operaciones (texto plano)
├── skills/           # un playbook por tarea (texto plano, sin código)
│   ├── rfq-quote/
│   ├── weekly-newsletter/
│   └── territory-report/
├── subagents.py      # los cuatro especialistas
├── tools/            # código de herramientas, asignado a quien las necesita
│   ├── sql.py        # → subagente chinook-analyst
│   ├── html.py       # → agente principal (entregables HTML)
│   ├── chart.py      # → agente principal (gráfico de territorio)
│   └── search.py     # → subagente genre-researcher
├── mcp/              # servidor MCP de correo; tools descubiertas al arrancar
└── data/
    └── chinook.db    # base de datos de ventas
```

Estructura que **genera el ejemplo final** (`crear-proyecto`): mismos textos, pero el código vive en un único archivo (el propio ejemplo) y `langgraph.json` apunta a sus funciones.

```text
sales_assistant/
├── langgraph.json          # "agent": "<ruta>/05-Modulo-5-Ejemplo-Final.py:make_graph"
├── AGENTS.md               # manual de operaciones (texto propio, ver 3.6)
├── skills/{rfq-quote,weekly-newsletter,territory-report}/SKILL.md
├── agents/chinook-analyst/AGENTS.md   # memoria propia del analista
├── mcp/inbox.json          # bandeja simulada que lee/escribe el servidor MCP
├── data/chinook.db         # COPIA de trabajo (la original no se toca)
└── outputs/                # entregables: boletín, informe, gráfico
```

### 3.4 💻 Laboratorio paso a paso

**Requisitos:** `.env` con la clave del modelo; `TAVILY_API_KEY` (opcional, para el boletín); **cierra el `langgraph dev` de la lección anterior** (puerto 2024).

**Paso 1 · arrancar.** En el curso: `cd python/m5/sales_assistant && ./start.sh`, que (1) arranca el servidor de correo simulado, (2) espera a que acepte conexiones y (3) inicia `langgraph dev` en `http://localhost:2024`.

Como el material no incluye esa carpeta, con el ejemplo final:

```bash
python 05-Modulo-5-Ejemplo-Final.py crear-proyecto sales_assistant
cd sales_assistant
langgraph dev          # o:  python -m langgraph_cli dev
```

⚠️ **Diferencia con el curso:** aquí no hay `start.sh`. El correo simulado es un servidor MCP por **stdio** que `make_graph` lanza como proceso hijo cuando descubre las tools, así que no hay que arrancarlo aparte ni ocupar un puerto (el curso usa `streamable-http` en el puerto 5002).

**Paso 2 · interfaz de chat.**

- **Opción A (sin instalar):** abre `agentchat.vercel.app` → **Deployment URL** = `http://localhost:2024` y **Assistant / Graph ID** = `agent`. Al guardar un borrador o añadir un cliente aparece una tarjeta **aprobar / editar / rechazar**.
- **Opción B:** autoalojar `agent-chat-ui` (Node + `pnpm`).
- Studio sirve para recorrer el grafo; para las aprobaciones es más cómodo `agent-chat-ui`.

> La interfaz de chat **no se ha probado** en esta guía (solo el servidor y el SDK). Las aprobaciones por HTTP sí: ver 3.8.

**Paso 3 · probar los tres flujos** (pueden tardar un par de minutos):

| # | Tarea | Prompt del curso | Prompt en español | Salida |
|---|---|---|---|---|
| 1 | **RFQ**: lee la bandeja, consulta cliente y precios, calcula con el intérprete, revisa con `quote-reviewer`, redacta respuesta para aprobación y la registra | `Check the inbox for any quote requests and process them.` | «Revisa la bandeja de entrada, procesa las solicitudes de cotización y déjame los borradores.» | Borrador de respuesta (requiere aprobación) |
| 2 | **Boletín semanal**: investigación en paralelo (un subagente por género) + HTML. *Requiere `TAVILY_API_KEY`* | `Write this week's "This Week in Music" newsletter.` | «Escribe el boletín «Esta semana en la música».» | HTML en `outputs/` (el curso: `outputs/newsletter-<timestamp>.html`) |
| 3 | **Informe de territorio**: métricas de la BD + gráfico | `How's my book of business looking? Give me a territory report.` | «¿Cómo va mi cartera de clientes? Dame un informe de territorio.» | Informe en Markdown + gráfico PNG (el curso: `outputs/territory_report-<date>.md` y `outputs/territory_chart.png`) |

**Paso 4 · reiniciar (opcional).** Curso: `uv run python mcp/send_to_inbox.py --reset`; si apruebas `add_customer`, se modifica `data/chinook.db` y hay que restaurarla desde git. Con el ejemplo final: vuelve a ejecutar `crear-proyecto` sobre la misma carpeta; **sobrescribe** la bandeja, la copia de la base de datos, `AGENTS.md` y las skills (¡también tus cambios en ellas!). La base original de `resources/` nunca se toca.

### 3.5 💻 Bajo el capó: `langgraph.json` y `make_graph`

En el curso, `langgraph.json` tiene dependencias `../..`, el grafo `agent` apuntando a la función **`make_graph`** de `agent.py` y `env` desde `../../.env`. A diferencia de la Lección 2, aquí se apunta a una **fábrica asíncrona**, no a un grafo ya construido: `make_graph()` se ejecuta al arrancar, lo que permite descubrir las tools MCP **antes** de crear el agente.

**`agent.py` del curso** (reconstrucción equivalente, resumida; depende de `subagents.py` y `tools/`, así que no es ejecutable por sí sola):

```python
"""Chinook Sales Assistant: FilesystemBackend, intérprete QuickJS y herramienta de gráficos."""
from __future__ import annotations

import logging
import os
from pathlib import Path

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_quickjs import CodeInterpreterMiddleware
from subagents import build_subagents
from tools.chart import render_pie_chart
from tools.html import markdown_to_html

from models import strong_model

logger = logging.getLogger(__name__)
HERE = Path(__file__).resolve().parent

SYSTEM_PROMPT = (
    "Eres un asistente de ventas para Jane Peacock, Sales Support Agent de Chinook. "
    "Sigue tu manual de operaciones (cargado desde tu memoria) y usa el playbook "
    "correspondiente de /skills/ para cada tarea."
)

MAIL_SERVER = {"transport": "streamable-http", "url": "http://127.0.0.1:5002/mcp"}

_enable_search = bool(os.environ.get("TAVILY_API_KEY"))
if not _enable_search:
    logger.info("TAVILY_API_KEY no definida: subagente de investigación de boletín desactivado.")

_backend = FilesystemBackend(root_dir=str(HERE), virtual_mode=True)


async def make_graph():
    # Descubrimiento MCP en tiempo de ejecución: las tools de correo se obtienen aquí
    client = MultiServerMCPClient({"mock-mail": MAIL_SERVER})
    mail_tools = await client.get_tools()

    return create_deep_agent(
        model=strong_model,
        tools=[markdown_to_html, render_pie_chart] + mail_tools,
        system_prompt=SYSTEM_PROMPT,
        subagents=build_subagents(_backend, enable_search=_enable_search, mail_tools=mail_tools),
        skills=["/skills"],
        memory=["/AGENTS.md"],
        backend=_backend,
        middleware=[CodeInterpreterMiddleware()],
        name="chinook-sales-assistant",
    ).with_config({"recursion_limit": 50})
```

Puntos clave: `virtual_mode=True` limita el acceso a archivos al proyecto; `await client.get_tools()` descubre las tools de correo en vivo; `create_deep_agent(...)` es la llamada de ensamblado; `recursion_limit: 50` limita los pasos del grafo.

**`subagents.py` del curso** (reconstrucción parcial; en la fuente faltan imports, prompts, `model`, `APPROVE_EDIT_REJECT` y los `permissions` del investigador):

```python
def build_subagents(backend, *, enable_search: bool, mail_tools: list) -> list[dict]:
    chinook_analyst = {
        "name": "chinook-analyst",
        "description": "Consulta la base de datos Chinook ...",
        "system_prompt": ANALYST_PROMPT,
        "tools": [query_chinook, introspect_schema, add_customer],
        "model": model,
        "middleware": [MemoryMiddleware(backend=backend, sources=["/agents/chinook-analyst/AGENTS.md"])],
        "interrupt_on": {"add_customer": APPROVE_EDIT_REJECT},          # escritura con aprobación
    }
    quote_reviewer = {
        "name": "quote-reviewer",
        "description": "Revisa una cotización redactada ...",
        "system_prompt": REVIEWER_PROMPT,
        "model": strong_model,
    }
    inbox_manager = {
        "name": "inbox-manager",
        "description": "Lee la bandeja de Jane ...",
        "system_prompt": INBOX_PROMPT,
        "tools": mail_tools,                                            # tools MCP descubiertas en make_graph
        "model": model,
        "interrupt_on": {"mail_create_draft": APPROVE_EDIT_REJECT},     # borrador con aprobación
    }
    subagents = [chinook_analyst, quote_reviewer, inbox_manager]

    if enable_search:  # solo si hay TAVILY_API_KEY
        subagents.append({
            "name": "genre-researcher",
            "description": "Investiga un género musical ...",
            "system_prompt": GENRE_PROMPT,
            "tools": [internet_search],
            "model": model,
            "permissions": [...],                                       # omitido en la fuente
        })
    return subagents
```

Puntos clave: `mail_tools` se inyecta tras el descubrimiento MCP; las escrituras sensibles se pausan con `interrupt_on`; el investigador es **condicional**.

> 📘 **Ampliación (comprobada ejecutando el ejemplo final con servidores reales).**
> - **Importa arriba del archivo, no dentro de `make_graph`:** `langgraph dev` vigila las llamadas **bloqueantes** dentro del bucle asíncrono. Importar `langchain_mcp_adapters` *dentro* de la fábrica leyó disco y el servidor abortó la ejecución con `BlockingError: Blocking call to ScandirIterator.__next__`. Es una razón práctica por la que el `agent.py` del curso importa todo al principio. También saltó con `Path.cwd()` (es `os.getcwd()`): por eso el ejemplo final calcula el directorio de arranque **al importar**. El remedio de la propia ayuda es envolver lo bloqueante en `await asyncio.to_thread(...)` (o `--allow-blocking`, solo en desarrollo).
> - **Los parámetros de una fábrica se reconocen por su tipo:** el servidor solo admite `ServerRuntime` (de `langgraph_sdk.runtime`) y/o `RunnableConfig`; con `runtime: Any` rechazó el grafo al arrancar («can only accept arguments of type ServerRuntime and/or RunnableConfig»).
> - **`.with_config({"recursion_limit": 50})`** sobre el grafo devuelto funciona con el servidor.
> - **Sin `checkpointer` propio:** con `langgraph dev` el servidor aporta la persistencia (tabla de la Lección 2). El ejemplo final solo pasa `MemorySaver` cuando ejecuta el asistente **en el mismo proceso**.

### 3.6 💻 Los textos que mandan: `AGENTS.md` y las skills

El curso no publica estos ficheros. Los siguientes son **propios de este ejemplo** (la política de descuentos es **ficticia**) y son los que escribe `crear-proyecto`.

**`AGENTS.md`**

```markdown
# Manual de operaciones · Asistente de ventas de Chinook

## Quién soy y para quién trabajo
Trabajo para **Jane Peacock**, Sales Support Agent de Chinook (distribuidora online de música).
Su cartera de clientes («book of business») son los clientes con `Customer.SupportRepId = 3`.

## Reglas
1. **Nunca envío correos**: solo creo borradores y Jane los aprueba antes de guardarse.
2. Todo importe, subtotal, descuento o total se calcula con la herramienta `eval` (intérprete),
   nunca de cabeza ni «a ojo».
3. Los datos de clientes y precios salen de la base Chinook a través del subagente
   `chinook-analyst`. No invento cifras ni clientes.
4. Dar de alta un cliente nuevo exige la aprobación de Jane (la pide el sistema).
5. Los entregables van a `/outputs/` y el registro de cotizaciones a `/quotes/registro.md`.
6. Escribo en español de España. Moneda: USD.

## Política de descuentos por volumen (ficticia: solo para este ejemplo)
| Unidades en total en la cotización | Descuento |
|---|---|
| menos de 50 | 0 % |
| de 50 a 99 | 5 % |
| 100 o más | 10 % |

## Subagentes
- `inbox-manager`: lee la bandeja y crea borradores de respuesta.
- `chinook-analyst`: consulta la base de datos (y da de alta clientes con aprobación).
- `quote-reviewer`: revisa una cotización antes de redactar la respuesta.
- `genre-researcher` (solo si hay clave de Tavily): investiga un género para el boletín.
```

**`skills/rfq-quote/SKILL.md`**

```markdown
---
name: rfq-quote
description: Procesa solicitudes de cotización (RFQ) de la bandeja de entrada de Jane, calcula el presupuesto y deja un borrador de respuesta para su aprobación.
---

# Playbook · Cotización de una RFQ

1. Pide al subagente `inbox-manager` que liste la bandeja y lea cada solicitud de cotización
   (remitente, asunto y cuerpo).
2. Por cada RFQ, pide al `chinook-analyst`: (a) si el remitente es cliente (por correo) y de
   quién es; (b) el `TrackId` y el `UnitPrice` de cada pista pedida (si hay varias con el mismo
   nombre, usa la de menor `TrackId`). Si el remitente NO es cliente, pide dar de alta a la persona.
3. Calcula con `eval`: total de línea = cantidad × precio; unidades totales; descuento según el
   manual; total final. Redondea a 2 decimales.
4. Pide al `quote-reviewer` que revise la cotización (cliente correcto, precios, descuento).
5. Pide al `inbox-manager` que cree el borrador de respuesta (en español, con tabla de líneas y total).
6. Añade una línea por cotización a `/quotes/registro.md` (cliente, total, estado «borrador»).
7. Resume a Jane qué has hecho con cada RFQ.
```

**`skills/weekly-newsletter/SKILL.md`**

```markdown
---
name: weekly-newsletter
description: Escribe el boletín semanal «Esta semana en la música» con un investigador por género en paralelo y lo guarda como HTML.
---

# Playbook · Boletín semanal

1. Si no existe el subagente `genre-researcher`, avisa a Jane de que falta la clave de búsqueda web y para.
2. Lanza **a la vez** un `genre-researcher` por género: Rock, Latin, Metal y Alternative & Punk
   (uno por llamada a `task`, indicando la carpeta `/research/<género>/`).
3. Reúne los cuatro segmentos devueltos (no investigues tú) y ensambla un Markdown: título,
   una frase de introducción y una sección `##` por género.
4. Convierte el Markdown con `markdown_to_html` y escribe el resultado en `/outputs/newsletter.html`.
5. Indica a Jane la ruta del archivo.
```

**`skills/territory-report/SKILL.md`**

```markdown
---
name: territory-report
description: Genera el informe del territorio de Jane (ingresos por país, mejores clientes y mezcla de géneros) con un gráfico.
---

# Playbook · Informe de territorio

1. Pide al `chinook-analyst`, solo para clientes con `SupportRepId = 3`: ingresos totales por país,
   los cinco clientes con más gasto y el ingreso por género (top 6).
2. Calcula con `eval` los porcentajes sobre el total.
3. Llama a `render_pie_chart` con los ingresos por país (título «Ingresos por país») para crear
   `/outputs/territory_chart.png`. Si estás en un sandbox, escribe y ejecuta tu propio código
   matplotlib en su lugar y guarda el PNG en `/outputs/`.
4. Escribe `/outputs/territory_report.md` con las tablas, los porcentajes y una referencia al gráfico.
5. Resume a Jane los tres datos más relevantes.
```

🔍 Cada skill necesita `name` y `description` en el encabezado (si faltan, se omite con un aviso; Módulo 3). El agente ve al principio solo nombre y descripción y lee el cuerpo cuando le hace falta.

### 3.7 💻 El asistente completo, ejecutable

Esta es la versión propia y completa del ensamblado (`crear_asistente`, `construir_subagentes` y `make_graph` del ejemplo final). Se muestra aquí en lo esencial; el código íntegro está al final del documento.

```python
def crear_asistente(raiz, herramientas_correo, *, backend=None, con_checkpointer=False,
                    con_grafico=True, subagentes_extra=None, con_busqueda=None):
    modelo, fuerte = crear_modelo(MODELO), crear_modelo(MODELO_FUERTE)
    if backend is None:
        backend = FilesystemBackend(root_dir=str(raiz), virtual_mode=True)  # limita las operaciones al proyecto
    herramientas = [markdown_to_html] + list(herramientas_correo)
    if con_grafico:
        herramientas.append(crear_herramienta_grafico(raiz / "outputs"))
    subagentes = construir_subagentes(backend, raiz / "data" / "chinook.db", herramientas_correo, modelo, fuerte, con_busqueda)
    agente = create_deep_agent(
        model=fuerte,
        tools=herramientas,
        system_prompt=PROMPT_PRINCIPAL,
        subagents=subagentes + list(subagentes_extra or []),
        skills=["/skills"],
        memory=["/AGENTS.md"],
        backend=backend,
        middleware=[CodeInterpreterMiddleware()],  # aritmética exacta de las cotizaciones
        checkpointer=MemorySaver() if con_checkpointer else None,
        name="chinook-sales-assistant",
    )
    return agente.with_config({"recursion_limit": 50})


async def make_graph():
    raiz = raiz_proyecto()
    herramientas_correo = await descubrir_herramientas_correo(raiz / "mcp" / "inbox.json")
    return crear_asistente(raiz, herramientas_correo)
```

> 💡 **Sugerencia (no del curso, sin probar con un modelo real):** el ejemplo final usa `claude-haiku-4-5` para los especialistas y `claude-sonnet-5-5` para el principal y el revisor, como el curso reparte `model` y `strong_model`. Con otro proveedor cambia las dos constantes `MODELO` y `MODELO_FUERTE`.

### 3.8 💻 Aprobaciones (*human-in-the-loop*) dentro y fuera del servidor

El `interrupt_on` de un subagente **pausa la ejecución completa del asistente**. La pausa llega al que llama así:

- **En el mismo proceso** (`ainvoke(..., version="v2")`): `resultado.interrupts` es una lista de interrupciones; cada una trae `id` y `value` con `action_requests` (nombre y argumentos de la acción) y se reanuda con `Command(resume={id_de_la_interrupción: {"decisions": [...]}})`.
- **Por HTTP** (`runs.wait`): el estado devuelto incluye `__interrupt__` con la misma información (`id` y `value`) y se reanuda con `command={"resume": {id: {"decisions": [...]}}}`.

Tipos de decisión: `approve`, `reject` (con `message` opcional) y `edit`. Se limitan con `allowed_decisions`, como en el Módulo 1.

```python
import asyncio

from langgraph_sdk import get_client

URL = "http://127.0.0.1:2024"


async def conversar() -> None:
    """Pide procesar una RFQ por HTTP y aprueba cada acción que el asistente deja pendiente."""
    cliente = get_client(url=URL)
    hilo = (await cliente.threads.create())["thread_id"]
    estado = await cliente.runs.wait(
        hilo,
        "agent",
        input={"messages": [{"role": "user", "content": "Revisa la bandeja y procesa solo la solicitud de Luís Gonçalves; déjame el borrador."}]},
    )
    while estado.get("__interrupt__"):  # una pausa por cada acción sensible
        respuestas = {}
        for interrupcion in estado["__interrupt__"]:
            for accion in interrupcion["value"]["action_requests"]:
                print("Se pide aprobar:", accion["name"], accion["args"])
            decisiones = [{"type": "approve"} for _ in interrupcion["value"]["action_requests"]]
            respuestas[interrupcion["id"]] = {"decisions": decisiones}
        estado = await cliente.runs.wait(hilo, "agent", command={"resume": respuestas})
    print(estado["messages"][-1]["content"])


asyncio.run(conversar())
```

> 📘 **Ampliación (comprobada con `langgraph-api 0.16.7` y modelo simulado).** Reanudar con un diccionario **indexado por el `id` de la interrupción** funcionó tanto en el mismo proceso como por HTTP. Con `add_customer` y `mail_create_draft` pausados, la ejecución se detuvo antes de escribir; al rechazar, la acción no se ejecutó (no aparece el borrador).

### 3.9 📝 Preguntas de repaso (elaboradas; la lección no tiene quiz)

1. «Su cartera de clientes» → los clientes con `Customer.SupportRepId = 3`.
2. ¿Por qué `langgraph.json` apunta a `make_graph`? → las tools MCP solo se conocen en tiempo de ejecución; la fábrica las descubre antes de crear el agente.
3. `virtual_mode=True` en `FilesystemBackend` → limita las operaciones de archivos al directorio del proyecto.
4. ¿Por qué puede no aparecer `genre-researcher`? → solo se añade si `TAVILY_API_KEY` está definida.
5. ¿Qué hace `start.sh`? → arranca el correo simulado, espera conexiones y lanza `langgraph dev`.

### 3.10 ⚠️ Puntos de atención

- El servidor de correo debe estar activo **antes** que el agente (`start.sh` lo gestiona; en el ejemplo final lo lanza `make_graph`).
- Cierra el `langgraph dev` anterior (puerto 2024).
- Sin `TAVILY_API_KEY`, el boletín no tendrá investigación web.
- Aprobar `add_customer` **modifica** `data/chinook.db` del proyecto (en el curso, la base del repositorio; en el ejemplo final, una copia).
- Con el servidor MCP por *stdio*, cada llamada a una tool del correo arranca un proceso hijo (lo notarás en la consola); con `streamable-http`, como en el curso, hay un único servidor.

**Enlaces:** [agent-chat-ui](https://github.com/langchain-ai/agent-chat-ui) · [agentchat.vercel.app](https://agentchat.vercel.app) · [Servidor local](https://docs.langchain.com/oss/python/langgraph/local-server)

### 📌 Conceptos de la Lección 3

| Concepto | Idea clave | Código |
|---|---|---|
| Comportamiento en texto | `AGENTS.md` (memoria) y `skills/` (playbooks) | `memory=["/AGENTS.md"]`, `skills=["/skills"]` |
| Cableado | Una llamada a `create_deep_agent` reúne tools, subagentes, backend e intérprete | `create_deep_agent(...)` |
| `make_graph` | Fábrica asíncrona: descubre MCP antes de crear el agente | `await client.get_tools()` |
| Aprobaciones | Pausa antes de escrituras sensibles | `interrupt_on={"add_customer": …}` |
| Sin checkpointer propio | El servidor persiste hilos | solo `MemorySaver` en el mismo proceso |

---

## Lección 4 · Subagentes asíncronos

### 4.1 🎓 Qué aprenderás

- Un **subagente asíncrono** es un agente en un **servidor remoto compatible con Agent Protocol**, accedido por el **LangGraph SDK**.
- El supervisor **lanza tareas en segundo plano que devuelven de inmediato un `task_id`** y sigue conversando.
- Consultar, actualizar (`update`) y cancelar tareas.
- Elegir entre síncrono y asíncrono.
- Desplegar dos servidores locales y comprobar su coordinación.

### 4.2 🎓 Síncrono frente a asíncrono

| Aspecto | Síncrono (Módulo 4) | Asíncrono |
|---|---|---|
| Invocación | Tool integrada `task` | Cuatro tools `*_async_task` vía LangGraph SDK |
| Ejecución | Mismo proceso | Servidor remoto (LangGraph Platform o autoalojado) |
| Agente principal | Espera el resultado | No espera; recibe un ID de tarea |
| Seguimiento | Ninguno (es una llamada a tool) | Se puede consultar cuando quiera |

Pueden convivir: con ambos tipos el principal dispone de `task` + las asíncronas.

### 4.3 💻 Configuración

Snippet del curso (que usa OpenRouter con Nemotron); aquí con el `models.py` del curso para que funcione con tu proveedor:

```python
from deepagents import AsyncSubAgent, create_deep_agent

from models import model

subagents = [
    AsyncSubAgent(
        name="researcher",
        description="Long-running research agent for deep, multi-source analysis.",
        graph_id="research_agent",
        url="https://my-deployment.langsmith.dev",
    ),
]

agent = create_deep_agent(
    model=model,
    subagents=subagents,
)
print([s["name"] for s in subagents])
```

- **`name`:** nombre con el que el principal lo invoca en `start_async_task`.
- **`description`:** criterio para decidir cuándo delegar.
- **`graph_id`:** ID del grafo en el servidor remoto (la clave de `langgraph.json`).
- **`url`:** dirección del servidor. Si se omite, se usa un grafo local por transporte ASGI. En LangGraph Platform la autenticación sale del entorno (`LANGGRAPH_API_KEY`, `LANGSMITH_API_KEY` o `LANGCHAIN_API_KEY`).
- Síncronos y asíncronos pueden ir en la **misma lista** `subagents=`. No hay middleware que cablear a mano.

> 📘 **Ampliación (leída de `AsyncSubAgent` en `deepagents 0.7.32`).** Además de los cuatro campos anteriores, la especificación admite: `headers` (cabeceras extra), `webhook` (URL a la que el servidor llama cuando termina una ejecución del subagente), `update_strategy` (`"interrupt"`, por defecto, o `"enqueue"`), `notify_parent` (por defecto `True`) y `mode` (`"isolated"` o `"fork"`). La documentación de la propia librería marca `update_strategy` y `notify_parent` como **beta**.

### 4.4 🎓 Las cuatro tools asíncronas

| Tool | Función |
|---|---|
| `start_async_task` | Lanza una ejecución en segundo plano; devuelve `task_id` de inmediato |
| `check_async_task` | Consulta el estado (y el resultado si terminó) |
| `update_async_task` | Envía nuevas instrucciones a una tarea en curso, en el mismo hilo |
| `cancel_async_task` | Detiene una tarea |

(Puede aparecer una quinta, `list_async_tasks`, que lista todas.)

> 📘 **Argumentos reales** (de los esquemas de `0.7.32`): `start_async_task(description, subagent_type)`, `check_async_task(task_id)`, `update_async_task(task_id, message)`, `cancel_async_task(task_id)` y `list_async_tasks(status_filter)`.

### 4.5 🎓 Seguimiento en el estado

Cada tarea es un `AsyncTask` en el estado del principal bajo `async_tasks` (`task_id` = ID del hilo, tipo de agente, `run_id`, `status`, fechas). Al vivir en el estado y no solo en la transcripción, **sobrevive a la compactación de contexto**.

> 📘 **Ampliación (comprobada).** Con dos `start_async_task` en paralelo, `async_tasks` contuvo **dos** entradas con estas claves: `task_id`, `agent_name`, `thread_id` (igual que `task_id`), `run_id`, `status`, `created_at`, `last_checked_at` y `last_updated_at`. Estados vistos: `pending`, `success` y `cancelled`. ⚠️ Los identificadores son UUID versión 7: los que nacen a la vez **comparten el prefijo**; si los abrevias para mostrarlos, usa los últimos caracteres (el ejemplo final muestra `t[-6:]`).

### 4.6 🎓 Comportamiento esperado del principal

- **Lanzar y parar:** tras `start_async_task`, informa del `task_id` y devuelve el control; no llama enseguida a `check_async_task`.
- **Consultar solo a petición**, no por temporizador ni en bucle.
- **No fiarse de estados antiguos:** un «running» previo puede estar obsoleto; consulta siempre con la tool.
- **`update_async_task`** no es un mensaje a un oyente: **interrumpe** la ejecución actual y arranca otra en el mismo hilo, que ve el historial completo + las nuevas instrucciones. El `task_id` no cambia.
- Desde **deepagents 0.7** ese prompt por defecto ya no se aplica solo: pásalo con `AsyncSubAgentMiddleware(system_prompt=...)`.
- La notificación automática al terminar requiere middleware adicional en el subagente (no es lo por defecto).

> 📘 **Ampliación (leída del código de `deepagents 0.7.32` y comprobada con un especialista real en otro puerto).**
> - **El principal ya recibe avisos por defecto, si se ejecuta con `ainvoke`.** La documentación del `AsyncSubAgentMiddleware` dice que, en un Agent Server, el agente es informado cuando sus tareas terminan, fallan o esperan al usuario: **antes de cada llamada al modelo** y **tras su respuesta final** mientras corre. El aviso llega como un mensaje de usuario que empieza por `[SYSTEM NOTIFICATION - NOT USER INPUT]` y trae `task-id`, `agent-name` y `status`. Con `invoke` (síncrono) solo funcionan las tools. En mi prueba, el aviso apareció en el turno siguiente cuando la tarea ya había terminado. La propia documentación avisa de que esto «puede cambiar».
> - **Un padre inactivo no se despierta si el subagente está en otra URL:** el código solo manda al subagente el hilo del padre (no su asistente) cuando se usa `url`, porque «no puede despertarlo desde otro despliegue».
> - **`update_strategy`:** por defecto `update_async_task` **detiene** la ejecución actual y lanza la nueva; con `"enqueue"` la deja en cola.
> - **El prompt:** `create_deep_agent` añade el `AsyncSubAgentMiddleware` automáticamente **sin** `system_prompt`. Para darle uno, el constructor admite `AsyncSubAgentMiddleware(async_subagents=[...], system_prompt="...")`; no se ha probado combinarlo con `subagents=[AsyncSubAgent(...)]` (podría duplicar las tools).

### 4.7 🎓 Cuándo usar cada uno

- **Asíncrono:** trabajo largo que no debe dejar inactivo al principal; varios trabajos largos en paralelo mientras el usuario interactúa; el trabajo se ejecuta mejor en un despliegue separado y especializado.
- **Síncrono:** el principal necesita el resultado antes del siguiente paso; tarea rápida que no compensa SDK + despliegue remoto.
- **Diferencia con subagentes dinámicos (Módulo 4):** síncrono/asíncrono = *cómo* se ejecuta una llamada; dinámicos = *quién decide cuántos* se lanzan (código con bucle). Se pueden combinar.

### 4.8 💻 Laboratorio · Dos despliegues, un supervisor

Dos servidores:

- **`main_agent`:** ligero, usa el entorno compartido, **sin** `pandas`.
- **`specialized_agent`:** su propio `pyproject.toml`; único sitio donde se instala `pandas`. `main_agent` lo usa como subagente asíncrono por HTTP.

Motivo: instalar `pandas` en el entorno compartido lo impondría a todos los labs; separar despliegues aísla la dependencia. El aislamiento depende de `specialized_agent/langgraph.json`, que declara `"dependencies": ["."]` en lugar de `["../.."]`:

```json
// python/m5/async_lab/specialized_agent/langgraph.json
{
  "dependencies": ["."],
  "graphs": {
    "agent": "./agent.py:graph"
  },
  "env": "../../../.env"
}
```

```toml
# python/m5/async_lab/specialized_agent/pyproject.toml
dependencies = [
    "deepagents>=0.5.9",
    "langgraph>=1.0.0,<2.0",
    "langchain-anthropic",
    "langgraph-cli[inmem]>=0.4.0",
    "pandas>=2.2.0",
]
```

**Especialista** (herramienta deliberadamente lenta; el cuerpo aparece abreviado con `...` en la fuente, aquí completado con una **reconstrucción propia**):

```python
# python/m5/async_lab/specialized_agent/agent.py  (reconstrucción; necesita pandas)
import time

import pandas as pd
from langchain_core.tools import tool

from deepagents import create_deep_agent

from models import model

SALES = pd.DataFrame(  # datos propios de esta guía (el curso usa su propio conjunto)
    [
        {"region": "Norte", "product": "Auriculares", "units_sold": 120, "revenue": 3600.0},
        {"region": "Norte", "product": "Altavoces", "units_sold": 80, "revenue": 6400.0},
        {"region": "Oeste", "product": "Auriculares", "units_sold": 150, "revenue": 4500.0},
        {"region": "Oeste", "product": "Altavoces", "units_sold": 130, "revenue": 10400.0},
    ]
)


@tool
def analyze_sales(group_by: str = "region") -> str:
    """Ejecuta un desglose completo de ventas agrupado por «region» o «product», de mayor a menor ingreso.

    Args:
        group_by: Campo de agrupación: «region» o «product».

    Returns:
        Tabla de texto con unidades vendidas e ingresos totales por grupo.
    """
    time.sleep(20)  # simula un trabajo realmente lento
    agrupado = SALES.groupby(group_by)[["units_sold", "revenue"]].sum().sort_values("revenue", ascending=False)
    return agrupado.to_string()


# langgraph.json apunta a esta variable: "./agent.py:graph"
graph = create_deep_agent(model=model, tools=[analyze_sales])
```

**Principal** (no ve la tool; solo conoce un `AsyncSubAgent` apuntando al segundo servidor):

```python
# python/m5/async_lab/main_agent/agent.py
from deepagents import AsyncSubAgent, create_deep_agent

from models import model

subagents = [
    AsyncSubAgent(
        name="analyst",
        description="Runs sales analysis grouped by region or by product, returning total revenue and units sold per group only. Slow, so it lives on its own deployment.",
        graph_id="agent",
        url="http://127.0.0.1:2025",
    ),
]

graph = create_deep_agent(model=model, subagents=subagents)
```

⚠️ La parte «returning total revenue and units sold per group only» **limita** lo que se pide al analista; sin ella el principal puede pedir cosas que `analyze_sales` no calcula y el analista inventar una respuesta plausible en vez de decir que no puede.

**Comandos (dos terminales)**

```bash
# Terminal 1 · especialista, puerto 2025
cd python/m5/async_lab/specialized_agent
uv run langgraph dev --port 2025
```

```bash
# Terminal 2 · principal, puerto 2024 (abre Studio)
cd python/m5/async_lab/main_agent
uv run langgraph dev
```

**Pasos:**

1. Pide un análisis **por región y, por separado, por producto, a la vez** → dos `start_async_task` y dos `task_id` al instante (en segundos, no en 20 s), con ambos trabajos en paralelo.
2. Sigue conversando de otra cosa (por ejemplo, qué hora es) mientras corren.
3. Pide reducir el análisis regional a la **región Oeste** → `update_async_task` con ese `task_id`; la ejecución en curso se interrumpe y se inicia otra en el mismo hilo; el `task_id` no cambia.
4. Pide **cancelar** el análisis por producto → `cancel_async_task`.
5. Pide una actualización → debe devolver el desglose solo de la región Oeste. Puede aparecer `list_async_tasks`.

En el vídeo, `time.sleep(20)` se cambió temporalmente a `300`; el código del lab sigue usando `20`.

**Versión del ejemplo final (`asincrono`).** Reproduce el mismo guion con un solo comando: levanta el **especialista** en el puerto 2025 (con datos sintéticos y sin `pandas`, para no exigir otra dependencia) y ejecuta el **supervisor en el mismo proceso** (con `MemorySaver`), en tres turnos: lanzar los dos análisis, actualizar uno y cancelar el otro, y consultar. Tras cada turno imprime `async_tasks`.

```bash
python 05-Modulo-5-Ejemplo-Final.py asincrono
```

🔍 **Qué observar:** el primer turno vuelve en una fracción de segundo con dos tareas `pending`; tras el segundo, una `cancelled`; al esperar a que el especialista termine, la otra pasa a `success`.

### 4.9 📝 Quiz (respuestas)

1. ¿Qué ocurre al llamar a `start_async_task`? → **C**: se crean un hilo y una ejecución en un servidor Agent Protocol remoto vía LangGraph SDK y se devuelve un `task_id` de inmediato.
2. Tras recibir el `task_id`, ¿qué debe hacer el principal? → **B**: informar del `task_id` y devolver el control; consultar solo cuando el usuario lo pida.
3. ¿Por qué no dar por bueno un estado anterior? → **C**: puede estar obsoleto; consulta con la tool.
4. ¿Dónde se guarda el `task_id` y por qué importa? → **B**: en el estado bajo `async_tasks`; sobrevive a la compactación de contexto.

### 4.10 ⚠️ Problemas frecuentes

- `task_id` sin resultado → consulta con `check_async_task`, no repitas estados antiguos.
- Servidor especialista detenido → el principal sigue funcionando pero no puede consultar la tarea.
- Descripción del subagente incompleta → el analista puede inventar respuestas.
- `specialized_agent` con `["../.."]` en vez de `["."]` → hereda el entorno compartido y se pierde el aislamiento.
- Con síncronos + asíncronos el agente tiene **cinco** tools (`task` + cuatro), sin contar `list_async_tasks`.
- Puerto 2025 ocupado → no arranca el especialista (en el ejemplo final, `M5_PUERTO_ESPECIALISTA`).

### 4.11 📝 Ejercicios sugeridos

Integrar un subagente asíncrono en el Sales Assistant de la lección 3 (es justo lo que hace la Lección 5); revisar subagentes dinámicos (Módulo 4) para despachar desde un bucle.

**Docs:** [Async subagents](https://docs.langchain.com/oss/python/deepagents/async-subagents) · [Subagents](https://docs.langchain.com/oss/python/deepagents/subagents) · [Agent Protocol](https://github.com/langchain-ai/agent-protocol) · Blog: [Running subagents in the background](https://www.langchain.com/blog/running-subagents-in-the-background)

### 📌 Conceptos de la Lección 4

| Concepto | Idea clave | Código |
|---|---|---|
| Subagente asíncrono | Agente en un servidor remoto; devuelve `task_id` al instante | `AsyncSubAgent(name, description, graph_id, url)` |
| Cuatro tools | start / check / update / cancel (+ list) | `start_async_task`, … |
| Seguimiento | `AsyncTask` en el estado; sobrevive a la compactación | `result["async_tasks"]` |
| `update` | Interrumpe y relanza en el mismo hilo; mismo `task_id` | `update_async_task` |
| Aislamiento de dependencias | Otro despliegue con su `pyproject.toml` | `"dependencies": ["."]` |

---

## Lección 5 · El asistente de ventas avanzado (opcional)

> ⚠️ La página del curso muestra solo **fragmentos** con `...`; el código completo (`_lookup_or_create`, `_seed_skills_and_memory`, `stop_sandboxes.py`) está en el repositorio. Esta lección es **avanzada y opcional**. **No se ha probado aquí con un sandbox real de LangSmith** (hace falta plan Plus): se ha ejecutado el mismo código contra un sandbox **simulado** en local, lo que valida el cableado pero no el comportamiento del servicio.

### 5.1 🎓 Qué aprenderás

- Sustituir la tool fija de gráficos por un **sandbox de LangSmith** donde el agente escribe y ejecuta su propio código.
- Convertir el boletín en un **subagente asíncrono** que corre en segundo plano.
- Escribir una fábrica `make_graph` con gestor de contexto (`asynccontextmanager`).

Requiere **cuenta LangSmith Plus o superior**, `TAVILY_API_KEY` y el `.env`; cierra el `langgraph dev` anterior.

### 5.2 🎓 La factoría `make_graph` avanzada

Fichero del curso: `python/m5/sales_assistant_sandbox/agent.py`.

| Aspecto | Descripción |
|---|---|
| Tipo | Factoría asíncrona con `@contextlib.asynccontextmanager` y `yield` |
| Motivo | Las tools MCP de correo y la info del sandbox solo existen en tiempo de ejecución |
| `runtime.execution_runtime` | Si es falso se omite la búsqueda de sandbox (llamadas de introspección de `langgraph dev`/Studio) |
| Tras `yield` | Espacio para limpieza (*teardown*) |

Flujo: con ejecución real se obtiene el backend del sandbox del hilo; si no, `StateBackend()`; y se crea el agente con `create_deep_agent(..., backend=backend, ...)`.

**`_sandbox_backend_for_thread`** — ciclo de vida del sandbox, independiente del grafo:

1. **Resolver** con `_lookup_or_create(f"thread-{thread_id}")` en un hilo de fondo (`asyncio.to_thread`, por las llamadas bloqueantes): reutiliza, reanuda si está detenido, espera si está en transición o crea uno nuevo.
2. **Envolverlo** en `LangSmithSandbox`.
3. **Sembrarlo solo si es nuevo** (`freshly_created`): copia `/skills` y `/AGENTS.md` desde disco con `_seed_skills_and_memory`.

Los gráficos e informes se guardan en el sandbox y se descargan desde `agent-chat-ui` (versión modificada, autoalojada, **no incluida** en este material).

### 5.3 💻 Reconstrucción propia del ciclo de vida del sandbox

El curso no muestra `_lookup_or_create` ni `_seed_skills_and_memory`. Esta es una **reconstrucción propia** con la API del paquete `langsmith` instalado (`SandboxClient.get_sandbox`, `create_sandbox`, `start_sandbox`; excepción `ResourceNotFoundError`):

```python
from pathlib import Path
from typing import Any, Tuple


def buscar_o_crear_sandbox(cliente: Any, nombre: str) -> Tuple[Any, bool]:
    """Reutiliza el sandbox de un hilo, lo reanuda si está detenido o crea uno nuevo.

    Args:
        cliente: ``SandboxClient`` de LangSmith.
        nombre: Nombre determinista del sandbox (derivado del hilo).

    Returns:
        Tupla ``(sandbox, recien_creado)``.
    """
    from langsmith.sandbox import ResourceNotFoundError

    try:
        sandbox = cliente.get_sandbox(nombre)
    except ResourceNotFoundError:
        return cliente.create_sandbox(name=nombre), True
    if str(getattr(sandbox, "status", "")).lower() == "stopped":
        sandbox = cliente.start_sandbox(nombre)
    return sandbox, False


def sembrar_sandbox(backend: Any, raiz: Path) -> None:
    """Copia ``AGENTS.md`` y ``skills/`` del disco al sandbox (solo cuando es nuevo)."""
    subidas = [("/AGENTS.md", (raiz / "AGENTS.md").read_bytes()), ("/agents/chinook-analyst/AGENTS.md", (raiz / "agents/chinook-analyst/AGENTS.md").read_bytes())]
    subidas += [(f"/skills/{p.parent.name}/SKILL.md", p.read_bytes()) for p in sorted((raiz / "skills").glob("*/SKILL.md"))]
    for subida in backend.upload_files(subidas):
        if subida.error:
            raise RuntimeError(f"No se pudo subir {subida.path}: {subida.error}")
```

> ⚠️ **No probado con el servicio real:** el estado exacto que devuelve `sandbox.status` para uno detenido, y cuánto tarda `start_sandbox`, no se han comprobado; el curso además espera si el sandbox está «en transición» (no reconstruido aquí). Las skills y `AGENTS.md` se **siembran una sola vez**, al crear el hilo: un cambio en una skill solo se aplica en una **conversación nueva**.

> 📘 **Ampliación (leída de `LangSmithSandbox` y probada con un sandbox simulado).** El cliente **asíncrono** de un `LangSmithSandbox` pertenece al bucle de eventos que lo creó; la propia documentación del paquete dice que reutilizar una instancia entre bucles no está soportado, y ofrece `await backend.aclose()` para cerrar su conexión. Por eso la fábrica de `make_graph_avanzado` lo cierra en un `finally` tras el `yield`, y la demo `sandbox` lo cierra antes de terminar. Para descargar archivos del sandbox basta `backend.download_files([...])`.

### 5.4 💻 La fábrica avanzada del ejemplo final

```python
@contextlib.asynccontextmanager
async def make_graph_avanzado(config: RunnableConfig, runtime: ServerRuntime):
    raiz = raiz_proyecto()
    herramientas_correo = await descubrir_herramientas_correo(raiz / "mcp" / "inbox.json")
    ejecucion = bool(runtime.execution_runtime)  # False en llamadas de introspección (Studio, esquemas)
    usa_sandbox = ejecucion and os.environ.get("M5_SANDBOX") == "1" and bool(os.getenv("LANGSMITH_API_KEY"))
    if usa_sandbox:
        thread_id = config.get("configurable", {}).get("thread_id", uuid4().hex)
        backend = await asyncio.to_thread(backend_sandbox_para_hilo, thread_id, raiz)
    elif ejecucion:
        backend = FilesystemBackend(root_dir=str(raiz), virtual_mode=True)
    else:
        backend = StateBackend()
    boletin = AsyncSubAgent(
        name="newsletter-agent",
        description="Escribe el boletín semanal en segundo plano (investiga cada género y devuelve el HTML).",
        graph_id="newsletter-agent",  # sin url: se sirve en ESTE mismo despliegue (transporte ASGI)
    )
    try:
        yield crear_asistente(
            raiz, herramientas_correo, backend=backend, con_grafico=not usa_sandbox, subagentes_extra=[boletin], con_busqueda=False
        )
    finally:
        if usa_sandbox:
            await backend.aclose()
```

Diferencias con el curso, todas deliberadas: el sandbox es **opcional** (`M5_SANDBOX=1` + `LANGSMITH_API_KEY`), de modo que el resto de la lección (el boletín asíncrono) se puede probar sin pagar; y sin sandbox usa la carpeta del proyecto en vez de `StateBackend`, porque con `StateBackend` el agente **no encontraría sus skills ni `AGENTS.md`** (se leen del *backend*; por eso el curso los copia al sandbox).

> 📘 **Ampliación (comprobada).** Con esta fábrica y `langgraph dev`, el servidor inyectó correctamente `config` y `runtime` por su tipo, y el grafo `newsletter-agent` servido **en el mismo despliegue** se pudo usar como `AsyncSubAgent` **sin `url`** (transporte ASGI), tanto con `StateBackend`/carpeta como con el sandbox simulado.

### 5.5 🎓 El subagente asíncrono del boletín

- **`langgraph.json`:** dos grafos en el mismo despliegue, `agent` (principal) y `newsletter-agent` (subagente), ambos con `"env": "../../.env"` y `"dependencies": ["../.."]`.
- **`newsletter_agent_graph.py`:** Deep Agent estándar con subagente `genre-researcher` (prompt y tools propios), tool `markdown_to_html`, modelo fuerte y nombre `newsletter-agent`.
- **Agente principal:** la skill `weekly-newsletter` añade cuándo lanzar y cuándo consultar; se añade `AsyncSubAgentMiddleware`, que aporta **cinco tools**: `start_async_task`, `check_async_task`, `update_async_task`, `cancel_async_task` y `list_async_tasks`.
- **Skill `weekly-newsletter` (resumen del curso):** *Paso 2*: llamar **una sola vez** a `start_async_task` con `subagent_type="newsletter-agent"` y los géneros en `description`; informar y **no sondear**. *Paso 3*: `list_async_tasks()` para el ID y luego `check_async_task(task_id)`; si no terminó, informar del progreso; si `success`, escribir el HTML en `/outputs/` e indicar la ruta.

Versión propia de esa skill (la que escribe `crear-proyecto --avanzado`):

```markdown
---
name: weekly-newsletter
description: Escribe el boletín semanal delegando en el subagente asíncrono newsletter-agent, que trabaja en segundo plano.
---

# Playbook · Boletín semanal (asíncrono)

1. Llama **una sola vez** a `start_async_task` con `subagent_type="newsletter-agent"` y los géneros
   (Rock, Latin, Metal, Alternative & Punk) en `description`. Informa a Jane del `task_id` y
   devuélvele el control. **No sondees**: no llames a `check_async_task` por tu cuenta.
2. Cuando Jane pregunte por el boletín, usa `list_async_tasks()` para recuperar el identificador y
   luego `check_async_task(task_id)`.
3. Si no ha terminado, informa del estado. Si terminó con éxito, escribe el HTML devuelto en
   `/outputs/newsletter.html` e indica la ruta.
```

### 5.6 💻 Laboratorio

**Paso 1 · arrancar.** En el curso: `cd python/m5/sales_assistant_sandbox && ./start.sh`, que levanta, en orden, el correo simulado, la interfaz de chat y `langgraph dev` con `--n-jobs-per-worker 10` (para que el subagente tenga su propio hueco). Al salir (Ctrl-C), detiene servidor, interfaz y los sandboxes creados.

Con el ejemplo final:

```bash
python 05-Modulo-5-Ejemplo-Final.py crear-proyecto sales_assistant_avanzado --avanzado
cd sales_assistant_avanzado
# sin sandbox (gratis):
langgraph dev --n-jobs-per-worker 10
# con sandbox de LangSmith (de pago):
M5_SANDBOX=1 langgraph dev --n-jobs-per-worker 10
```

**Paso 2 ·** abre `http://localhost:3000` (interfaz autoalojada del curso, con panel de archivos del sandbox e insignia de estado de tareas asíncronas; la versión alojada de la Lección 3 no los incluye). Con `langgraph dev` a secas, usa la interfaz de la Lección 3.

**Paso 3 · informe territorial:** `How's my book of business looking? Give me a territory report.` El gráfico lo genera **código matplotlib escrito por el agente y ejecutado en el sandbox** (ya no hay tool de gráficos). Informe y gráfico quedan en `/outputs/` del sandbox y se descargan con el botón del chat.

**Paso 4 · boletín semanal:** `Write this week's "This Week in Music" newsletter.` (requiere `TAVILY_API_KEY`). Responde de inmediato y el trabajo sigue en segundo plano; puedes preguntar otras cosas. La insignia indica cuándo termina; entonces vuelve a preguntar.

**Atajo con el ejemplo final:** `python 05-Modulo-5-Ejemplo-Final.py avanzado` (boletín asíncrono por HTTP, sin sandbox) y `python 05-Modulo-5-Ejemplo-Final.py sandbox` (informe de territorio en un sandbox de LangSmith, **de pago**; lo borra al terminar aunque falle).

### 5.7 🎓 Reinicio del laboratorio

- Buzón: `uv run python mcp/send_to_inbox.py --reset` (curso).
- `chinook.db`: restaurar `data/chinook.db` desde git si aprobaste un `add_customer` (curso).
- Sandboxes que sigan activos tras un cierre incorrecto (**se facturan**): `uv run python stop_sandboxes.py` (curso). Con el ejemplo final: `python 05-Modulo-5-Ejemplo-Final.py detener-sandboxes` (borra los que empiezan por `lca-m5-hilo-`).
- ⚠️ Las skills y `AGENTS.md` se **siembran una sola vez**, al crear el hilo: un cambio en una skill solo se aplica en una **conversación nueva**.

### 5.8 📝 Ejercicios («Next» del curso)

1. **Tendencia mensual:** pide los ingresos mensuales del último año y grafica la evolución.
2. **Intérprete que llama herramientas:** `CodeInterpreterMiddleware(ptc=["execute", "write_file"])` ya está activo en el curso; pide un *workflow* que cree un archivo por cliente en `/outputs/customers/` con contacto y gasto total (la palabra «workflow» lleva a orquestar desde el intérprete) y revisa el panel de archivos. *(El ejemplo final usa `CodeInterpreterMiddleware()` sin `ptc`: añádelo tú para este ejercicio; ver Módulo 2.)*
3. **Interrumpir y cancelar:** pide el boletín y, antes de que termine, di «only cover Jazz and Electronic this week» → `update_async_task` con el mismo ID; luego pide cancelar y confirma con `check_async_task`.

### 5.9 ⚠️ Problemas frecuentes

| Síntoma | Causa / solución |
|---|---|
| No se crea el sandbox | Falta cuenta LangSmith Plus o superior |
| Cambios en skills no se aplican | Siembra única por hilo → conversación nueva |
| El boletín no arranca | Falta `TAVILY_API_KEY` en el `.env` |
| Se bloquea el subagente | Pocos huecos; `start.sh` usa `--n-jobs-per-worker 10` |
| Sandboxes sobrantes | `stop_sandboxes.py` (curso) / `detener-sandboxes` (ejemplo final) |
| No aparecen los archivos | Revisa `/outputs/` en el panel del sandbox |
| No aparece el panel de archivos | Usa la interfaz autoalojada de `start.sh`, no la alojada |
| El agente no encuentra sus skills | Con `StateBackend` o un sandbox sin sembrar no hay `/skills` |

**Docs:** [Patrón de factoría de contexto](https://docs.langchain.com/langsmith/graph-rebuild#context-manager-factory)

### 📌 Conceptos de la Lección 5

| Concepto | Idea clave | Código |
|---|---|---|
| Fábrica con gestor de contexto | Prepara recursos de ejecución y limpia tras el `yield` | `@contextlib.asynccontextmanager` |
| `execution_runtime` | Distingue ejecución real de introspección | `runtime.execution_runtime` |
| Sandbox por hilo | Reutilizar, reanudar o crear; sembrar solo si es nuevo | `buscar_o_crear_sandbox` |
| Boletín asíncrono | Segundo grafo en el mismo despliegue, sin `url` | `AsyncSubAgent(graph_id="newsletter-agent")` |

---

## Resumen del Módulo 5

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Servir un agente por HTTP | `langgraph dev` (puerto 2024) con un `langgraph.json` |
| Elegir el grafo | `"graphs": {"agent": "./agent.py:graph"}` (variable o función sin argumentos) |
| Llamar al agente desde Python | `get_client(url=…)` → `threads.create()` → `runs.wait(hilo, "agent", input=…)` |
| Descubrir tools MCP al arrancar | `async def make_graph()` con `await MultiServerMCPClient(...).get_tools()` |
| Que el comportamiento viva en texto | `memory=["/AGENTS.md"]`, `skills=["/skills"]` + `FilesystemBackend(virtual_mode=True)` |
| Aprobar antes de escribir | `interrupt_on={"mail_create_draft": {"allowed_decisions": [...]}}` en el subagente |
| Reanudar una pausa por HTTP | `runs.wait(hilo, "agent", command={"resume": {id: {"decisions": […]}}})` |
| Un subagente en otro servidor | `AsyncSubAgent(name, description, graph_id, url)` |
| Consultar / cambiar / parar una tarea | `check_async_task` / `update_async_task` / `cancel_async_task` |
| Ver las tareas asíncronas | `result["async_tasks"]` |
| Aislar dependencias de un servicio | Otro `langgraph.json` con `"dependencies": ["."]` y su `pyproject.toml` |
| Ejecutar código del agente de forma segura | Backend `LangSmithSandbox` por hilo (plan Plus) |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| `BlockingError` al arrancar el grafo | Importaciones o E/S bloqueante dentro de la fábrica asíncrona: importa arriba o usa `asyncio.to_thread` |
| «can only accept arguments of type ServerRuntime…» | Anota los parámetros de la fábrica con `ServerRuntime` / `RunnableConfig` |
| Puerto 2024/2025 ocupado | Cierra el `langgraph dev` anterior (o cambia de puerto) |
| La conexión HTTP falla | El servidor no está en marcha |
| Se queda `.langgraph_api/` en la carpeta | Es normal en `langgraph dev`; ignórala en git |
| Aprobar `add_customer` cambia la base de datos | Trabaja sobre una copia |
| Nada en `/skills` | Con `StateBackend` o un sandbox vacío hay que sembrar las skills |
| Pasaste `checkpointer` y también sirves con `langgraph dev` | El servidor ya persiste; el checkpointer propio solo para el mismo proceso |
| IDs de tarea que «parecen iguales» | UUID v7 con prefijo común: compara el final |
| Sandboxes olvidados | Se facturan: bórralos (`stop_sandboxes.py` / `detener-sandboxes`) |
| Descripción del subagente asíncrono vaga | Delimita lo que puede hacer, o inventará |

### ✅ Lista de comprobación

- [ ] Vídeo «Module 5: Introduction» visto
- [ ] Lección 1: visión general leída
- [ ] Lección 2: agente `hello` desplegado, quiz y homework (llamada por API incluida)
- [ ] Lección 3: Sales Assistant ejecutado con los 3 flujos; aprobación de una acción de escritura probada
- [ ] Lección 4: dos servidores (2024 y 2025), análisis en paralelo, `update` y `cancel` probados
- [ ] Lección 5 (opcional): sandbox + boletín asíncrono; sandboxes detenidos al terminar
- [ ] Ejemplo final ejecutado y modificado
- [ ] Encuesta de feedback del Módulo 5

---

## Ejemplo final integrador del Módulo 5

Un único programa, **Asistente de ventas de Chinook: despliegue local, MCP y subagentes asíncronos**, que reúne todo lo explicado en este documento. Está guardado también como archivo ejecutable: `05-Modulo-5-Ejemplo-Final.py` (misma carpeta). Además del asistente, **el propio archivo actúa de servidor MCP del correo** (`--servidor-correo`) y de módulo de grafos para `langgraph.json`.

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| `MODELO`, `MODELO_FUERTE`, `crear_modelo()` | M1 · 3 | Modelo barato para especialistas y más capaz para quien coordina |
| `servidor_langgraph()` + `llamar_servidor()` + `graph_hola()` + `demo_servidor()` | 2 | Servir con `langgraph dev`, `/ok`, SDK de LangGraph |
| `escribir_langgraph_json()` | 2 | `langgraph.json` apuntando a funciones de este archivo |
| `AGENTS_MD`, `SKILL_*`, `crear_proyecto()` | 3 | El comportamiento en texto: manual y playbooks |
| `crear_herramientas_bd()`, `markdown_to_html`, `internet_search`, `crear_herramienta_grafico()` | 3 | Tools asignadas a quien las necesita |
| `servir_correo()` + `descubrir_herramientas_correo()` | 3 | Servidor MCP simulado y descubrimiento de tools |
| `construir_subagentes()` + `crear_asistente()` + `make_graph()` | 3 | Cuatro especialistas, `interrupt_on`, intérprete y fábrica asíncrona |
| `decisiones_para()` + `ejecutar_con_aprobaciones()` + `demo_asistente_http()` | 3 | Aprobaciones dentro y fuera del servidor |
| `analyze_sales` + `graph_especialista()` + `subagente_analista_remoto()` + `demo_asincrono()` | 4 | Dos despliegues, un supervisor; `start`/`update`/`cancel`/`check` |
| `graph_boletin()` + `make_graph_avanzado()` + `demo_avanzado()` | 5 | Boletín asíncrono en el mismo despliegue (ASGI) |
| `buscar_o_crear_sandbox()` + `backend_sandbox_para_hilo()` + `demo_sandbox()` | 5 | Sandbox por hilo, siembra y limpieza |

### Código completo

```python
"""
EJEMPLO FINAL DEL MÓDULO 5 · Asistente de ventas de Chinook (despliegue local, MCP y subagentes asíncronos)
============================================================================================================

Un único programa que reúne TODO lo explicado en el Módulo 5 del curso
«Introduction to Deep Agents»:

    Lección 2 · Despliegue local con ``langgraph dev`` + SDK ..... ``demo_servidor``
    Lección 3 · Asistente de ventas (en el mismo proceso) ........ ``demo_asistente``
                Boletín semanal con investigación web ............ ``demo_asistente_boletin``
                El mismo asistente servido por HTTP .............. ``demo_asistente_http``
    Lección 4 · Subagentes asíncronos (dos despliegues) .......... ``demo_asincrono``
    Lección 5 · Asistente avanzado: boletín asíncrono ............ ``demo_avanzado``
                Sandbox de LangSmith por hilo (de pago) .......... ``demo_sandbox``

El asistente es un ÚNICO deep agent para Jane Peacock (Sales Support Agent): lee solicitudes de
cotización de una bandeja simulada (servidor MCP local), consulta la base Chinook, calcula con el
intérprete, hace revisar la cotización, redacta borradores que Jane aprueba, escribe un boletín
semanal y genera un informe de su territorio. Su comportamiento está sobre todo en TEXTO
(``AGENTS.md`` y ``skills/``), que el programa genera en una carpeta de proyecto.

Requisitos
----------
* Clave del modelo en el ``.env`` de la raíz de LangChainAcademy
  (``ANTHROPIC_API_KEY`` por defecto; ver las constantes ``MODELO`` y ``MODELO_FUERTE``).
* Paquetes: deepagents, langchain, langgraph, langgraph-sdk, langgraph-cli[inmem],
  langchain-mcp-adapters, mcp, langchain-quickjs, langchain-anthropic, matplotlib,
  markdown, nh3, python-dotenv. Para el boletín: tavily-python. Para el sandbox: langsmith.
* Importante para ``langgraph dev``: las importaciones pesadas están al principio del archivo porque
  el servidor prohíbe las llamadas bloqueantes (importar un módulo lee disco) dentro de la fábrica asíncrona.
* ``Chinook.db`` en ``resources/`` (o en la carpeta ``resources/`` del curso 1). Si falta,
  las demos del asistente se omiten.
* ``TAVILY_API_KEY`` solo para las demos con investigación web (si falta, se omiten).
* ``LANGSMITH_API_KEY`` con plan Plus o superior solo para ``sandbox`` (se factura).
* Puertos libres 2024 y 2025 (o define ``M5_PUERTO_PRINCIPAL`` y ``M5_PUERTO_ESPECIALISTA``).

Qué escribe en disco
--------------------
Todo en una carpeta TEMPORAL que se borra al terminar (proyecto, copia de la base de datos,
bandeja de entrada simulada, entregables). La base Chinook original NUNCA se modifica: el
asistente trabaja sobre una copia. Para conservar un proyecto y lanzarlo a mano:
``python 05-Modulo-5-Ejemplo-Final.py crear-proyecto MI_CARPETA``.

Otro proveedor (por ejemplo, tu configuración con DeepSeek)
-----------------------------------------------------------
Cambia ``MODELO`` y ``MODELO_FUERTE`` por ``"deepseek:deepseek-chat"`` (requiere
``pip install langchain-deepseek`` y ``DEEPSEEK_API_KEY``). El flujo completo exige un modelo
capaz de encadenar muchas llamadas a herramientas y subagentes: con modelos pequeños es normal
que falle.

Uso (desde cualquier carpeta)
-----------------------------
    python 05-Modulo-5-Ejemplo-Final.py                       # las demos por defecto
    python 05-Modulo-5-Ejemplo-Final.py servidor asincrono    # solo estas
    python 05-Modulo-5-Ejemplo-Final.py asistente --interactivo   # tú apruebas o rechazas
    python 05-Modulo-5-Ejemplo-Final.py crear-proyecto MI_CARPETA [--avanzado]
    python 05-Modulo-5-Ejemplo-Final.py detener-sandboxes     # borra sandboxes de las demos
    # demos: servidor | asistente | asistente-boletin | asistente-http | asincrono
    #        (opt-in: avanzado | sandbox)
"""

import asyncio
import contextlib
import json
import os
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.request
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Optional, Tuple
from uuid import uuid4

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_quickjs import CodeInterpreterMiddleware
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command
from langgraph_sdk.runtime import ServerRuntime

from deepagents import AsyncSubAgent, FilesystemPermission, create_deep_agent
from deepagents.backends import FilesystemBackend, StateBackend
from deepagents.middleware import MemoryMiddleware

load_dotenv()  # busca el .env hacia arriba desde ESTA carpeta (el de la raíz del repositorio)

# En Windows la consola puede no admitir los emojis o símbolos que a veces
# devuelve el modelo: forzamos UTF-8 (y sustituimos lo imposible) para no fallar.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# =============================================================================
# 0. CONFIGURACIÓN
# =============================================================================
# Modelo barato para los subagentes. Alternativas: "openai:gpt-4.1-mini",
# "deepseek:deepseek-chat" (tu configuración; requiere langchain-deepseek).
MODELO = "anthropic:claude-haiku-4-5"
# Modelo más capaz para quien coordina y revisa. El curso usa su ``strong_model`` (Sonnet);
# aquí se usa el identificador de Sonnet 5.5 de la API.
MODELO_FUERTE = "anthropic:claude-sonnet-5-5"

# Puertos (como en el curso: 2024 y 2025). Si alguno está ocupado en tu máquina, cámbialo sin tocar
# el código con las variables de entorno M5_PUERTO_PRINCIPAL y M5_PUERTO_ESPECIALISTA.
PUERTO_PRINCIPAL = int(os.getenv("M5_PUERTO_PRINCIPAL", "2024"))  # puerto por defecto de ``langgraph dev``
PUERTO_ESPECIALISTA = int(os.getenv("M5_PUERTO_ESPECIALISTA", "2025"))  # segundo despliegue de la Lección 4
RETARDO_ANALISIS = 20  # segundos que tarda la herramienta lenta del especialista (como en el curso)
ESPERA_BOLETIN = int(os.getenv("M5_ESPERA_BOLETIN", "90"))  # segundos que espera la demo «avanzado» al boletín
ID_REPRESENTANTE = 3  # Jane Peacock: ``Customer.SupportRepId = 3``
GENEROS_BOLETIN = ["Rock", "Latin", "Metal", "Alternative & Punk"]  # nombres tal cual están en Chinook

# Raíz del curso (este archivo vive en una subcarpeta): las rutas a recursos se
# calculan desde AQUÍ, así que el programa funciona lanzado desde cualquier carpeta.
RAIZ_CURSO = Path(__file__).resolve().parent.parent
CANDIDATAS_CHINOOK = [
    RAIZ_CURSO / "resources" / "Chinook.db",
    RAIZ_CURSO / "resources" / "chinook.db",
    RAIZ_CURSO.parent / "1- Introduction to LangChain - Python" / "resources" / "Chinook.db",
]
ESTE_ARCHIVO = Path(__file__).resolve()

APROBAR_EDITAR_RECHAZAR = {"allowed_decisions": ["approve", "edit", "reject"]}


def crear_modelo(nombre: str = MODELO) -> Any:
    """Crea el modelo de chat a partir de una cadena ``"proveedor:modelo"``.

    Args:
        nombre: Cadena ``"proveedor:modelo"`` (interfaz única de LangChain).

    Returns:
        Modelo listo para pasar a ``create_deep_agent(model=...)``.
    """
    return init_chat_model(nombre, timeout=120, max_retries=2)


def buscar_chinook() -> Optional[Path]:
    """Devuelve la ruta de ``Chinook.db`` si existe en alguna ubicación conocida."""
    return next((ruta for ruta in CANDIDATAS_CHINOOK if ruta.exists()), None)


def titulo(texto: str) -> None:
    """Imprime un título de sección legible."""
    print(f"\n===== {texto} =====")


def pregunta(texto: str) -> Dict[str, Any]:
    """Construye la entrada del agente con un mensaje de usuario."""
    return {"messages": [{"role": "user", "content": texto}]}


def hilo_nuevo(prefijo: str = "m5") -> Dict[str, Any]:
    """Configuración con un ``thread_id`` único (el estado y las pausas son por hilo)."""
    return {"configurable": {"thread_id": f"{prefijo}-{uuid4().hex[:8]}"}}


def estado_de(resultado: Any) -> Dict[str, Any]:
    """Devuelve el diccionario de estado, venga de ``invoke`` normal o de ``version="v2"``."""
    return resultado.value if hasattr(resultado, "value") else resultado


def texto_de(contenido: Any) -> str:
    """Extrae el texto de un contenido de mensaje (cadena o lista de bloques)."""
    if isinstance(contenido, str):
        return contenido
    if isinstance(contenido, list):
        return " ".join(b.get("text", "") for b in contenido if isinstance(b, dict) and b.get("type") == "text")
    return str(contenido)


def ultimo_texto(estado: Dict[str, Any]) -> str:
    """Devuelve el texto del último mensaje de un estado (objeto o diccionario)."""
    ultimo = estado["messages"][-1]
    contenido = ultimo.get("content") if isinstance(ultimo, dict) else ultimo.content
    return texto_de(contenido)


def recortar(texto: Any, limite: int = 160) -> str:
    """Acorta un texto a una línea para imprimirlo."""
    plano = " ".join(str(texto).split())
    return plano if len(plano) <= limite else plano[: limite - 1] + "…"


# =============================================================================
# 1. HERRAMIENTAS (se asignan a quien las necesita, como en el curso: tools/)
# =============================================================================
def crear_herramientas_bd(ruta_db: Path) -> Tuple[Any, Any, Any]:
    """Crea las tres herramientas de base de datos del ``chinook-analyst`` sobre ``ruta_db``.

    Args:
        ruta_db: Ruta de la copia de trabajo de ``Chinook.db``.

    Returns:
        Tupla ``(query_chinook, introspect_schema, add_customer)``.
    """

    @tool
    def query_chinook(sql: str) -> str:
        """Ejecuta UNA consulta SELECT (solo lectura) sobre la base de datos Chinook.

        Args:
            sql: Consulta SQL de SQLite que empiece por SELECT o WITH.

        Returns:
            Filas en JSON (máximo 200) o un mensaje de error.
        """
        consulta = sql.strip().rstrip(";")
        if not consulta.lower().startswith(("select", "with")) or ";" in consulta:
            return "Error: solo se admite una única consulta SELECT."
        try:
            conexion = sqlite3.connect(f"file:{ruta_db}?mode=ro", uri=True)  # modo solo lectura
            try:
                cursor = conexion.execute(consulta)
                columnas = [c[0] for c in cursor.description]
                filas = [dict(zip(columnas, fila)) for fila in cursor.fetchmany(200)]
            finally:
                conexion.close()
        except sqlite3.Error as error:
            return f"Error de SQLite: {error}"
        return json.dumps(filas, ensure_ascii=False, default=str)

    @tool
    def introspect_schema() -> str:
        """Lista las tablas de Chinook con sus columnas.

        Returns:
            Texto con una línea por tabla: ``Tabla(col1, col2, ...)``.
        """
        conexion = sqlite3.connect(f"file:{ruta_db}?mode=ro", uri=True)
        try:
            tablas = [f[0] for f in conexion.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
            lineas = []
            for tabla in tablas:
                columnas = [c[1] for c in conexion.execute(f'PRAGMA table_info("{tabla}")')]
                lineas.append(f"{tabla}({', '.join(columnas)})")
        finally:
            conexion.close()
        return "\n".join(lineas)

    @tool
    def add_customer(first_name: str, last_name: str, email: str) -> str:
        """Da de alta un cliente nuevo en la cartera de Jane (ESCRIBE en la base de datos).

        Args:
            first_name: Nombre de pila.
            last_name: Apellidos.
            email: Correo electrónico del cliente.

        Returns:
            Confirmación con el identificador asignado.
        """
        conexion = sqlite3.connect(ruta_db)
        try:
            nuevo_id = conexion.execute("SELECT COALESCE(MAX(CustomerId), 0) + 1 FROM Customer").fetchone()[0]
            conexion.execute(
                "INSERT INTO Customer (CustomerId, FirstName, LastName, Email, SupportRepId) VALUES (?, ?, ?, ?, ?)",
                (nuevo_id, first_name, last_name, email, ID_REPRESENTANTE),
            )
            conexion.commit()
        finally:
            conexion.close()
        return f"Cliente creado con CustomerId={nuevo_id} y SupportRepId={ID_REPRESENTANTE}."

    return query_chinook, introspect_schema, add_customer


@tool
def markdown_to_html(markdown_text: str, title: str = "Esta semana en la música") -> str:
    """Convierte un texto en Markdown en una página HTML completa.

    Args:
        markdown_text: Contenido en Markdown.
        title: Título de la página.

    Returns:
        Documento HTML completo (el cuerpo se sanea: los scripts desaparecen).
    """
    import markdown as md
    import nh3

    cuerpo = nh3.clean(md.markdown(markdown_text, extensions=["tables", "fenced_code"]))
    return (
        f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>{title}</title></head>'
        f"<body>{cuerpo}</body></html>"
    )


@tool
def internet_search(query: str, max_results: int = 5) -> str:
    """Busca en la web con Tavily y devuelve los resultados como JSON.

    Args:
        query: Consulta de búsqueda.
        max_results: Número máximo de resultados.

    Returns:
        Resultados en JSON o un mensaje de error (por ejemplo, si falta ``TAVILY_API_KEY``).
    """
    clave = os.getenv("TAVILY_API_KEY")
    if not clave:
        return json.dumps({"error": "Falta TAVILY_API_KEY"})
    from tavily import TavilyClient

    return json.dumps(TavilyClient(api_key=clave).search(query, max_results=max_results), ensure_ascii=False)


def crear_herramienta_grafico(carpeta_salida: Path) -> Any:
    """Crea la herramienta ``render_pie_chart`` que guarda el PNG en ``carpeta_salida``.

    Args:
        carpeta_salida: Carpeta real (``outputs/`` del proyecto) donde se guardan los gráficos.

    Returns:
        Herramienta de LangChain lista para el agente principal.
    """

    @tool
    def render_pie_chart(labels: List[str], values: List[float], title: str, filename: str = "territory_chart.png") -> str:
        """Dibuja un gráfico circular y lo guarda como PNG en /outputs/.

        Args:
            labels: Etiquetas de cada porción.
            values: Valores numéricos (mismo número que etiquetas).
            title: Título del gráfico.
            filename: Nombre del archivo PNG.

        Returns:
            Ruta virtual del PNG creado o un mensaje de error.
        """
        if len(labels) != len(values) or not values:
            return "Error: labels y values deben tener la misma longitud y no estar vacíos."
        import matplotlib

        matplotlib.use("Agg")  # sin ventana: solo genera el archivo
        import matplotlib.pyplot as plt

        nombre = Path(filename).name
        carpeta_salida.mkdir(parents=True, exist_ok=True)
        figura, eje = plt.subplots(figsize=(7, 7))
        eje.pie(values, labels=labels, autopct="%1.1f%%", startangle=90)
        eje.set_title(title)
        figura.savefig(carpeta_salida / nombre, dpi=120, bbox_inches="tight")
        plt.close(figura)
        return f"/outputs/{nombre}"

    return render_pie_chart


# =============================================================================
# 2. SERVIDOR DE CORREO SIMULADO (MCP) — este mismo archivo actúa de servidor
# =============================================================================
def servir_correo(ruta_bandeja: Path) -> None:
    """Arranca un servidor MCP (transporte stdio) con una bandeja de entrada simulada.

    Las herramientas leen y escriben ``ruta_bandeja`` (JSON con ``messages`` y ``drafts``).
    NO se conecta a ningún correo real. Se lanza con ``--servidor-correo RUTA``.

    Args:
        ruta_bandeja: Archivo JSON de la bandeja simulada.
    """
    from mcp.server.fastmcp import FastMCP

    servidor = FastMCP("mock-mail", log_level="WARNING")  # sin ruido de registro en la consola

    def cargar() -> Dict[str, Any]:
        return json.loads(ruta_bandeja.read_text(encoding="utf-8"))

    @servidor.tool()
    def mail_list_messages() -> str:
        """Lista los mensajes de la bandeja de entrada (id, remitente, asunto)."""
        return json.dumps(
            [{"id": m["id"], "from": m["from"], "subject": m["subject"]} for m in cargar()["messages"]],
            ensure_ascii=False,
        )

    @servidor.tool()
    def mail_read_message(message_id: str) -> str:
        """Devuelve el contenido completo de un mensaje de la bandeja.

        Args:
            message_id: Identificador devuelto por mail_list_messages.
        """
        for mensaje in cargar()["messages"]:
            if mensaje["id"] == message_id:
                return json.dumps(mensaje, ensure_ascii=False)
        return f"No existe el mensaje {message_id}"

    @servidor.tool()
    def mail_create_draft(to: str, subject: str, body: str, in_reply_to: str = "") -> str:
        """Guarda un borrador de respuesta (NO lo envía).

        Args:
            to: Destinatario.
            subject: Asunto.
            body: Cuerpo del mensaje.
            in_reply_to: Identificador del mensaje al que responde.
        """
        datos = cargar()
        borrador = {"id": f"d{len(datos['drafts']) + 1}", "to": to, "subject": subject, "body": body, "in_reply_to": in_reply_to}
        datos["drafts"].append(borrador)
        ruta_bandeja.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
        return f"Borrador {borrador['id']} guardado (no enviado)."

    servidor.run(transport="stdio")


def config_servidor_correo(ruta_bandeja: Path) -> Dict[str, Any]:
    """Configuración de ``MultiServerMCPClient`` para el correo simulado (proceso hijo por stdio).

    El curso usa el transporte ``streamable-http`` en el puerto 5002 y ``start.sh``; aquí se usa
    ``stdio`` para no ocupar puertos ni necesitar un script aparte.

    Args:
        ruta_bandeja: Archivo JSON de la bandeja simulada.

    Returns:
        Diccionario ``{nombre: configuración}`` para ``MultiServerMCPClient``.
    """
    return {
        "mock-mail": {
            "transport": "stdio",
            "command": sys.executable,
            "args": [str(ESTE_ARCHIVO), "--servidor-correo", str(ruta_bandeja)],
        }
    }


async def descubrir_herramientas_correo(ruta_bandeja: Path) -> List[Any]:
    """Descubre en vivo las herramientas MCP del correo (el motivo de ``make_graph``).

    Args:
        ruta_bandeja: Archivo JSON de la bandeja simulada.

    Returns:
        Lista de herramientas de LangChain generadas desde el servidor MCP.
    """
    return await MultiServerMCPClient(config_servidor_correo(ruta_bandeja)).get_tools()


# =============================================================================
# 3. EL PROYECTO: comportamiento en TEXTO (AGENTS.md + skills) y configuración
# =============================================================================
AGENTS_MD = """# Manual de operaciones · Asistente de ventas de Chinook

## Quién soy y para quién trabajo
Trabajo para **Jane Peacock**, Sales Support Agent de Chinook (distribuidora online de música).
Su cartera de clientes («book of business») son los clientes con `Customer.SupportRepId = 3`.

## Reglas
1. **Nunca envío correos**: solo creo borradores y Jane los aprueba antes de guardarse.
2. Todo importe, subtotal, descuento o total se calcula con la herramienta `eval` (intérprete),
   nunca de cabeza ni «a ojo».
3. Los datos de clientes y precios salen de la base Chinook a través del subagente
   `chinook-analyst`. No invento cifras ni clientes.
4. Dar de alta un cliente nuevo exige la aprobación de Jane (la pide el sistema).
5. Los entregables van a `/outputs/` y el registro de cotizaciones a `/quotes/registro.md`.
6. Escribo en español de España. Moneda: USD.

## Política de descuentos por volumen (ficticia: solo para este ejemplo)
| Unidades en total en la cotización | Descuento |
|---|---|
| menos de 50 | 0 % |
| de 50 a 99 | 5 % |
| 100 o más | 10 % |

## Subagentes
- `inbox-manager`: lee la bandeja y crea borradores de respuesta.
- `chinook-analyst`: consulta la base de datos (y da de alta clientes con aprobación).
- `quote-reviewer`: revisa una cotización antes de redactar la respuesta.
- `genre-researcher` (solo si hay clave de Tavily): investiga un género para el boletín.
"""

SKILL_RFQ = """---
name: rfq-quote
description: Procesa solicitudes de cotización (RFQ) de la bandeja de entrada de Jane, calcula el presupuesto y deja un borrador de respuesta para su aprobación.
---

# Playbook · Cotización de una RFQ

1. Pide al subagente `inbox-manager` que liste la bandeja y lea cada solicitud de cotización
   (remitente, asunto y cuerpo).
2. Por cada RFQ, pide al `chinook-analyst`: (a) si el remitente es cliente (por correo) y de
   quién es; (b) el `TrackId` y el `UnitPrice` de cada pista pedida (si hay varias con el mismo
   nombre, usa la de menor `TrackId`). Si el remitente NO es cliente, pide dar de alta a la persona.
3. Calcula con `eval`: total de línea = cantidad × precio; unidades totales; descuento según el
   manual; total final. Redondea a 2 decimales.
4. Pide al `quote-reviewer` que revise la cotización (cliente correcto, precios, descuento).
5. Pide al `inbox-manager` que cree el borrador de respuesta (en español, con tabla de líneas y total).
6. Añade una línea por cotización a `/quotes/registro.md` (cliente, total, estado «borrador»).
7. Resume a Jane qué has hecho con cada RFQ.
"""

SKILL_BOLETIN = """---
name: weekly-newsletter
description: Escribe el boletín semanal «Esta semana en la música» con un investigador por género en paralelo y lo guarda como HTML.
---

# Playbook · Boletín semanal

1. Si no existe el subagente `genre-researcher`, avisa a Jane de que falta la clave de búsqueda web y para.
2. Lanza **a la vez** un `genre-researcher` por género: Rock, Latin, Metal y Alternative & Punk
   (uno por llamada a `task`, indicando la carpeta `/research/<género>/`).
3. Reúne los cuatro segmentos devueltos (no investigues tú) y ensambla un Markdown: título,
   una frase de introducción y una sección `##` por género.
4. Convierte el Markdown con `markdown_to_html` y escribe el resultado en `/outputs/newsletter.html`.
5. Indica a Jane la ruta del archivo.
"""

SKILL_BOLETIN_ASINCRONO = """---
name: weekly-newsletter
description: Escribe el boletín semanal delegando en el subagente asíncrono newsletter-agent, que trabaja en segundo plano.
---

# Playbook · Boletín semanal (asíncrono)

1. Llama **una sola vez** a `start_async_task` con `subagent_type="newsletter-agent"` y los géneros
   (Rock, Latin, Metal, Alternative & Punk) en `description`. Informa a Jane del `task_id` y
   devuélvele el control. **No sondees**: no llames a `check_async_task` por tu cuenta.
2. Cuando Jane pregunte por el boletín, usa `list_async_tasks()` para recuperar el identificador y
   luego `check_async_task(task_id)`.
3. Si no ha terminado, informa del estado. Si terminó con éxito, escribe el HTML devuelto en
   `/outputs/newsletter.html` e indica la ruta.
"""

SKILL_TERRITORIO = """---
name: territory-report
description: Genera el informe del territorio de Jane (ingresos por país, mejores clientes y mezcla de géneros) con un gráfico.
---

# Playbook · Informe de territorio

1. Pide al `chinook-analyst`, solo para clientes con `SupportRepId = 3`: ingresos totales por país,
   los cinco clientes con más gasto y el ingreso por género (top 6).
2. Calcula con `eval` los porcentajes sobre el total.
3. Llama a `render_pie_chart` con los ingresos por país (título «Ingresos por país») para crear
   `/outputs/territory_chart.png`. Si estás en un sandbox, escribe y ejecuta tu propio código
   matplotlib en su lugar y guarda el PNG en `/outputs/`.
4. Escribe `/outputs/territory_report.md` con las tablas, los porcentajes y una referencia al gráfico.
5. Resume a Jane los tres datos más relevantes.
"""

MEMORIA_ANALISTA = """# Notas del chinook-analyst
- Cliente → representante: `Customer.SupportRepId` (Jane Peacock = 3).
- Ingresos: `InvoiceLine.UnitPrice * InvoiceLine.Quantity`; cliente en `Invoice.CustomerId`.
- Pista → género: `Track.GenreId` → `Genre.Name`. Pista → artista: `Track` → `Album` → `Artist`.
- Varias pistas pueden compartir nombre (recopilatorios): usa la de menor `TrackId`.
"""

PROMPT_PRINCIPAL = (
    "Eres un asistente de ventas para Jane Peacock, Sales Support Agent de Chinook. "
    "Sigue tu manual de operaciones (cargado desde tu memoria) y usa el playbook correspondiente "
    "de /skills/ para cada tarea. Responde en español de España."
)
PROMPT_ANALISTA = (
    "Eres un analista de datos de la tienda Chinook. Consulta la base de datos con tus herramientas "
    "(introspect_schema para ver las tablas y query_chinook para consultar) y devuelve SOLO los "
    "datos pedidos, en tablas breves. No inventes cifras. Para dar de alta un cliente usa "
    "add_customer (el sistema pedirá aprobación). Responde en español."
)
PROMPT_REVISOR = (
    "Eres un revisor de cotizaciones. Recibes una cotización redactada y comprueba: cliente correcto, "
    "precios por pista, cantidades, descuento según la política (<50 uds 0 %, 50–99 5 %, ≥100 10 %) "
    "y total. Devuelve «APROBADA» o la lista de errores concretos. Responde en español."
)
PROMPT_BUZON = (
    "Eres el gestor de la bandeja de entrada de Jane. Con tus herramientas de correo puedes listar y "
    "leer mensajes y crear borradores (nunca enviar). Cuando te pidan leer, devuelve remitente, asunto "
    "y cuerpo completos. Cuando te pidan responder, crea el borrador (el sistema pedirá aprobación). Español."
)
PROMPT_INVESTIGADOR = (
    "Eres un periodista musical que investiga un género para el boletín semanal de un distribuidor. "
    "1. Usa internet_search (varias búsquedas). 2. Guarda la salida COMPLETA con "
    'write_file("/research/<género>/sources.md", ...). 3. Devuelve SOLO un segmento breve '
    "(## <Género>, 120-180 palabras, en español), sin resultados crudos."
)

CORREOS_SIMULADOS = {
    "messages": [
        {
            "id": "m1",
            "from": "luisg@embraer.com.br",
            "subject": "Presupuesto de licencias musicales",
            "body": (
                "Hola Jane, soy Luís Gonçalves. Necesitamos un presupuesto para 60 copias de "
                "«Enter Sandman» y 50 copias de «Master Of Puppets». Gracias."
            ),
        },
        {
            "id": "m2",
            "from": "paula.ruiz@mediaexample.com",
            "subject": "Primera cotización",
            "body": (
                "Buenos días, me llamo Paula Ruiz y aún no soy cliente. Quisiera un presupuesto para "
                "20 copias de «Black Dog». Un saludo."
            ),
        },
    ],
    "drafts": [],
}


def crear_proyecto(carpeta: Path, avanzado: bool = False) -> Path:
    """Genera la carpeta de proyecto del asistente (textos, datos, bandeja y ``langgraph.json``).

    Args:
        carpeta: Carpeta de destino (se crea si no existe).
        avanzado: Si es ``True``, usa el boletín asíncrono y declara el segundo grafo (Lección 5).

    Returns:
        La carpeta del proyecto.

    Raises:
        FileNotFoundError: Si no se encuentra ``Chinook.db``.
    """
    origen_bd = buscar_chinook()
    if origen_bd is None:
        raise FileNotFoundError("No se encuentra Chinook.db en resources/.")
    carpeta.mkdir(parents=True, exist_ok=True)
    archivos = {
        "AGENTS.md": AGENTS_MD,
        "skills/rfq-quote/SKILL.md": SKILL_RFQ,
        "skills/weekly-newsletter/SKILL.md": SKILL_BOLETIN_ASINCRONO if avanzado else SKILL_BOLETIN,
        "skills/territory-report/SKILL.md": SKILL_TERRITORIO,
        "agents/chinook-analyst/AGENTS.md": MEMORIA_ANALISTA,
        "mcp/inbox.json": json.dumps(CORREOS_SIMULADOS, ensure_ascii=False, indent=2),
    }
    for relativa, contenido in archivos.items():
        destino = carpeta / relativa
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(contenido, encoding="utf-8")
    (carpeta / "data").mkdir(exist_ok=True)
    shutil.copyfile(origen_bd, carpeta / "data" / "chinook.db")  # copia de trabajo: el original no se toca
    (carpeta / "outputs").mkdir(exist_ok=True)
    escribir_langgraph_json(carpeta, {"agent": "make_graph_avanzado" if avanzado else "make_graph"}, avanzado)
    return carpeta


def escribir_langgraph_json(carpeta: Path, grafos: Dict[str, str], avanzado: bool = False) -> Path:
    """Escribe ``langgraph.json`` apuntando a funciones de ESTE archivo.

    Args:
        carpeta: Carpeta del proyecto.
        grafos: ``{id_del_grafo: nombre_de_la_función}`` (las funciones viven en este archivo).
        avanzado: Si es ``True``, añade el grafo ``newsletter-agent`` (subagente asíncrono).

    Returns:
        Ruta del ``langgraph.json`` creado.
    """
    relativa = Path(os.path.relpath(ESTE_ARCHIVO, carpeta.resolve())).as_posix()
    configuracion: Dict[str, Any] = {
        "dependencies": ["."],
        "graphs": {id_grafo: f"{relativa}:{funcion}" for id_grafo, funcion in grafos.items()},
    }
    if avanzado:
        configuracion["graphs"]["newsletter-agent"] = f"{relativa}:graph_boletin"
    env = RAIZ_CURSO / ".env"
    if env.exists():  # el servidor carga las claves de aquí (como "env" en el curso)
        configuracion["env"] = Path(os.path.relpath(env, carpeta.resolve())).as_posix()
    ruta = carpeta / "langgraph.json"
    ruta.write_text(json.dumps(configuracion, indent=2), encoding="utf-8")
    return ruta


# Directorio desde el que se lanzó el programa. Se calcula AL IMPORTAR porque ``Path.cwd()`` es una llamada
# bloqueante que ``langgraph dev`` prohíbe dentro de la fábrica asíncrona (BlockingError).
DIRECTORIO_DE_ARRANQUE = Path.cwd().resolve()


def raiz_proyecto() -> Path:
    """Carpeta del proyecto: variable ``M5_PROYECTO`` o, si no existe, el directorio de arranque.

    ``langgraph dev`` se lanza desde la carpeta del proyecto, así que al servir a mano basta el cwd.
    """
    return Path(os.environ["M5_PROYECTO"]) if os.environ.get("M5_PROYECTO") else DIRECTORIO_DE_ARRANQUE


# =============================================================================
# 4. SUBAGENTES Y ENSAMBLADO DEL ASISTENTE (agent.py + subagents.py del curso)
# =============================================================================
def construir_subagentes(
    backend: Any,
    ruta_db: Path,
    herramientas_correo: List[Any],
    modelo: Any,
    fuerte: Any,
    con_busqueda: bool,
) -> List[Dict[str, Any]]:
    """Construye los especialistas (diccionarios ``SubAgent``).

    Args:
        backend: Backend de archivos (para la memoria propia del analista).
        ruta_db: Copia de trabajo de ``Chinook.db``.
        herramientas_correo: Herramientas MCP descubiertas por ``descubrir_herramientas_correo``.
        modelo: Modelo barato para los especialistas.
        fuerte: Modelo capaz para el revisor.
        con_busqueda: Si es ``True``, añade el investigador de géneros (requiere Tavily).

    Returns:
        Lista de subagentes para ``create_deep_agent(subagents=...)``.
    """
    query_chinook, introspect_schema, add_customer = crear_herramientas_bd(ruta_db)
    subagentes: List[Dict[str, Any]] = [
        {
            "name": "chinook-analyst",
            "description": "Consulta la base de datos Chinook (clientes, precios, ventas) y da de alta clientes.",
            "system_prompt": PROMPT_ANALISTA,
            "tools": [query_chinook, introspect_schema, add_customer],
            "model": modelo,
            "middleware": [MemoryMiddleware(backend=backend, sources=["/agents/chinook-analyst/AGENTS.md"])],
            "interrupt_on": {"add_customer": APROBAR_EDITAR_RECHAZAR},  # escritura con aprobación
        },
        {
            "name": "quote-reviewer",
            "description": "Revisa una cotización ya redactada antes de responder al cliente.",
            "system_prompt": PROMPT_REVISOR,
            "model": fuerte,
        },
        {
            "name": "inbox-manager",
            "description": "Lee la bandeja de entrada de Jane y crea borradores de respuesta.",
            "system_prompt": PROMPT_BUZON,
            "tools": herramientas_correo,  # herramientas MCP descubiertas al arrancar
            "model": modelo,
            "interrupt_on": {"mail_create_draft": APROBAR_EDITAR_RECHAZAR},  # borrador con aprobación
        },
    ]
    if con_busqueda:  # solo con TAVILY_API_KEY (como en el curso)
        subagentes.append(
            {
                "name": "genre-researcher",
                "description": "Investiga un género musical y escribe un segmento corto para el boletín.",
                "system_prompt": PROMPT_INVESTIGADOR,
                "tools": [internet_search],
                "model": modelo,
                "permissions": [
                    FilesystemPermission(operations=["read", "write"], paths=["/research/**"], mode="allow"),
                    FilesystemPermission(operations=["write"], paths=["/**"], mode="deny"),
                ],
            }
        )
    return subagentes


def crear_asistente(
    raiz: Path,
    herramientas_correo: List[Any],
    *,
    backend: Optional[Any] = None,
    con_checkpointer: bool = False,
    con_grafico: bool = True,
    subagentes_extra: Optional[List[Any]] = None,
    con_busqueda: Optional[bool] = None,
) -> Any:
    """Ensambla el asistente de ventas (la «llamada de cableado» de ``agent.py``).

    Args:
        raiz: Carpeta del proyecto (``AGENTS.md``, ``skills/``, ``data/``, ``outputs/``).
        herramientas_correo: Herramientas MCP del correo.
        backend: Backend de archivos; por defecto ``FilesystemBackend`` limitado a ``raiz``.
        con_checkpointer: ``True`` para ejecutarlo en el mismo proceso (con ``langgraph dev``
            el servidor aporta la persistencia y NO se debe pasar un checkpointer propio).
        con_grafico: Si es ``True``, el agente principal recibe la herramienta de gráficos.
        subagentes_extra: Subagentes adicionales (por ejemplo, un ``AsyncSubAgent``).
        con_busqueda: Fuerza o desactiva el investigador; por defecto, según ``TAVILY_API_KEY``.

    Returns:
        Grafo compilado del agente.
    """
    modelo, fuerte = crear_modelo(MODELO), crear_modelo(MODELO_FUERTE)
    if backend is None:
        backend = FilesystemBackend(root_dir=str(raiz), virtual_mode=True)  # limita las operaciones al proyecto
    if con_busqueda is None:
        con_busqueda = bool(os.environ.get("TAVILY_API_KEY"))
    herramientas = [markdown_to_html] + list(herramientas_correo)
    if con_grafico:
        herramientas.append(crear_herramienta_grafico(raiz / "outputs"))
    subagentes = construir_subagentes(backend, raiz / "data" / "chinook.db", herramientas_correo, modelo, fuerte, con_busqueda)
    agente = create_deep_agent(
        model=fuerte,
        tools=herramientas,
        system_prompt=PROMPT_PRINCIPAL,
        subagents=subagentes + list(subagentes_extra or []),
        skills=["/skills"],
        memory=["/AGENTS.md"],
        backend=backend,
        middleware=[CodeInterpreterMiddleware()],  # aritmética exacta de las cotizaciones
        checkpointer=MemorySaver() if con_checkpointer else None,
        name="chinook-sales-assistant",
    )
    return agente.with_config({"recursion_limit": 50})  # tope de pasos del grafo


# --- Funciones que ``langgraph.json`` referencia (fábricas) -------------------
def graph_hola() -> Any:
    """Grafo mínimo de la Lección 2 (``agent.py`` del laboratorio ``hello``)."""
    return create_deep_agent(model=crear_modelo(MODELO), system_prompt="Eres un asistente amable y breve. Español.")


async def make_graph() -> Any:
    """Fábrica asíncrona del asistente: ``langgraph dev`` la llama al arrancar.

    Se usa una fábrica y no un grafo ya construido porque las herramientas MCP del correo solo se
    conocen en tiempo de ejecución: hay que descubrirlas ANTES de crear el agente.

    Returns:
        Grafo compilado (sin checkpointer propio: lo gestiona el servidor).
    """
    raiz = raiz_proyecto()
    herramientas_correo = await descubrir_herramientas_correo(raiz / "mcp" / "inbox.json")
    return crear_asistente(raiz, herramientas_correo)


# =============================================================================
# 5. DESPLIEGUE LOCAL: ``langgraph dev`` como proceso + cliente del SDK
# =============================================================================
def puerto_ocupado(puerto: int) -> bool:
    """Indica si algo escucha ya en ``127.0.0.1:puerto``."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as conexion:
        conexion.settimeout(0.5)
        return conexion.connect_ex(("127.0.0.1", puerto)) == 0


def langgraph_disponible() -> bool:
    """Comprueba (sin gastar nada) que ``langgraph-cli`` y el SDK están instalados."""
    import importlib.util

    if importlib.util.find_spec("langgraph_cli") is None or importlib.util.find_spec("langgraph_api") is None:
        print("⚠️ Demo omitida: instala el servidor local con  pip install -U \"langgraph-cli[inmem]\"")
        return False
    return True


@contextmanager
def servidor_langgraph(
    carpeta: Path, puerto: int, entorno_extra: Optional[Dict[str, str]] = None, trabajos: int = 10
) -> Iterator[str]:
    """Arranca ``langgraph dev`` en ``carpeta`` y GARANTIZA que se detiene al salir.

    Args:
        carpeta: Carpeta con ``langgraph.json``.
        puerto: Puerto donde servir.
        entorno_extra: Variables de entorno adicionales para el servidor.
        trabajos: ``--n-jobs-per-worker``: ejecuciones simultáneas (el subagente asíncrono
            necesita su propio hueco).

    Yields:
        URL base del servidor (por ejemplo, ``http://127.0.0.1:2024``).

    Raises:
        RuntimeError: Si el puerto está ocupado o el servidor no arranca a tiempo.
    """
    if puerto_ocupado(puerto):
        raise RuntimeError(f"El puerto {puerto} ya está ocupado: cierra el langgraph dev anterior.")
    url = f"http://127.0.0.1:{puerto}"
    registro = carpeta / f"langgraph-{puerto}.log"
    entorno = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1", **(entorno_extra or {})}
    orden = [
        sys.executable, "-m", "langgraph_cli", "dev", "--no-browser", "--no-reload",
        "--host", "127.0.0.1", "--port", str(puerto), "--n-jobs-per-worker", str(trabajos),
    ]
    with registro.open("w", encoding="utf-8") as salida:
        proceso = subprocess.Popen(orden, cwd=carpeta, env=entorno, stdout=salida, stderr=subprocess.STDOUT)
        try:
            limite = time.time() + 120
            while True:
                if proceso.poll() is not None:
                    raise RuntimeError("langgraph dev terminó al arrancar:\n" + registro.read_text(encoding="utf-8")[-1500:])
                try:
                    with urllib.request.urlopen(f"{url}/ok", timeout=2):
                        break
                except OSError:
                    if time.time() > limite:
                        raise RuntimeError("langgraph dev no respondió en 120 s:\n" + registro.read_text(encoding="utf-8")[-1500:])
                    time.sleep(1)
            print(f"🚀 Servidor en {url}  (documentación de la API: {url}/docs)")
            yield url
        finally:
            proceso.terminate()
            try:
                proceso.wait(timeout=15)
            except subprocess.TimeoutExpired:
                proceso.kill()
            print(f"🛑 Servidor del puerto {puerto} detenido")


async def llamar_servidor(
    url: str, grafo: str, texto: Optional[str] = None, hilo: Optional[str] = None, reanudar: Optional[Dict[str, Any]] = None
) -> Tuple[str, Dict[str, Any]]:
    """Habla con un agente servido por HTTP usando el SDK de LangGraph.

    Args:
        url: URL base del servidor.
        grafo: Identificador del grafo/asistente (clave de ``langgraph.json``).
        texto: Mensaje del usuario (omítelo al reanudar una pausa).
        hilo: Identificador del hilo; si es ``None`` se crea uno nuevo.
        reanudar: Valor para ``Command(resume=...)`` al continuar tras una pausa.

    Returns:
        Tupla ``(thread_id, estado)``; si el agente se pausó, ``estado`` incluye ``__interrupt__``.
    """
    from langgraph_sdk import get_client

    cliente = get_client(url=url)
    if hilo is None:
        hilo = (await cliente.threads.create())["thread_id"]
    argumentos: Dict[str, Any] = {}
    if reanudar is not None:
        argumentos["command"] = {"resume": reanudar}
    else:
        argumentos["input"] = pregunta(texto or "")
    estado = await cliente.runs.wait(hilo, grafo, **argumentos)
    return hilo, estado


# =============================================================================
# 6. APROBACIONES (human-in-the-loop) — mismas reglas dentro y fuera del servidor
# =============================================================================
def decidir_automatico(peticion: Dict[str, Any]) -> Dict[str, Any]:
    """Aprueba todo (para ejecuciones sin supervisión)."""
    return {"type": "approve"}


def decidir_interactivo(peticion: Dict[str, Any]) -> Dict[str, Any]:
    """Pregunta en la consola si se aprueba o se rechaza la acción."""
    respuesta = input("   ¿Aprobar? [s/N] ").strip().lower()
    if respuesta in ("s", "si", "sí", "y", "yes"):
        return {"type": "approve"}
    return {"type": "reject", "message": "Rechazado por Jane desde la consola."}


def decisiones_para(interrupcion: Any, decidir: Callable[[Dict[str, Any]], Dict[str, Any]]) -> Tuple[str, Dict[str, Any]]:
    """Convierte una interrupción en ``(id, {"decisions": [...]})`` mostrando qué se pide aprobar.

    Args:
        interrupcion: Objeto ``Interrupt`` (en el mismo proceso) o diccionario ``{"id", "value"}`` (SDK).
        decidir: Función que decide por cada acción pedida.

    Returns:
        Identificador de la interrupción y la respuesta con una decisión por acción.
    """
    identificador = interrupcion["id"] if isinstance(interrupcion, dict) else interrupcion.id
    valor = interrupcion["value"] if isinstance(interrupcion, dict) else interrupcion.value
    decisiones = []
    for accion in valor.get("action_requests", []):
        print(f"   ⏸️ Se pide aprobar: {accion['name']}  {recortar(accion.get('args', ''), 200)}")
        decisiones.append(decidir(accion))
    return identificador, {"decisions": decisiones}


async def ejecutar_con_aprobaciones(
    agente: Any, texto: str, configuracion: Dict[str, Any], decidir: Callable[[Dict[str, Any]], Dict[str, Any]]
) -> Dict[str, Any]:
    """Ejecuta el agente en el mismo proceso resolviendo todas las pausas de aprobación.

    Args:
        agente: Grafo compilado CON ``checkpointer``.
        texto: Petición del usuario.
        configuracion: Configuración con ``thread_id``.
        decidir: Función de decisión por acción.

    Returns:
        Estado final.
    """
    resultado = await agente.ainvoke(pregunta(texto), config=configuracion, version="v2")
    while resultado.interrupts:  # una pausa por cada acción sensible
        respuestas = dict(decisiones_para(i, decidir) for i in resultado.interrupts)
        resultado = await agente.ainvoke(Command(resume=respuestas), config=configuracion, version="v2")
    return estado_de(resultado)


# =============================================================================
# 7. SUBAGENTES ASÍNCRONOS (Lección 4): especialista lento en otro despliegue
# =============================================================================
VENTAS_SINTETICAS = [  # datos propios de este ejemplo (el curso usa su propio conjunto)
    {"region": "Norte", "product": "Auriculares", "units_sold": 120, "revenue": 3600.0},
    {"region": "Norte", "product": "Altavoces", "units_sold": 80, "revenue": 6400.0},
    {"region": "Sur", "product": "Auriculares", "units_sold": 95, "revenue": 2850.0},
    {"region": "Sur", "product": "Altavoces", "units_sold": 60, "revenue": 4800.0},
    {"region": "Este", "product": "Auriculares", "units_sold": 70, "revenue": 2100.0},
    {"region": "Este", "product": "Altavoces", "units_sold": 110, "revenue": 8800.0},
    {"region": "Oeste", "product": "Auriculares", "units_sold": 150, "revenue": 4500.0},
    {"region": "Oeste", "product": "Altavoces", "units_sold": 130, "revenue": 10400.0},
]


@tool
def analyze_sales(group_by: str = "region") -> str:
    """Ejecuta un desglose completo de ventas agrupado por «region» o por «product», de mayor a menor ingreso.

    Args:
        group_by: Campo de agrupación: «region» o «product».

    Returns:
        Tabla de texto con unidades vendidas e ingresos totales por grupo.
    """
    if group_by not in ("region", "product"):
        return "Error: group_by debe ser «region» o «product»."
    time.sleep(RETARDO_ANALISIS)  # simula un trabajo realmente lento
    totales: Dict[str, List[float]] = {}
    for fila in VENTAS_SINTETICAS:
        acumulado = totales.setdefault(fila[group_by], [0, 0.0])
        acumulado[0] += fila["units_sold"]
        acumulado[1] += fila["revenue"]
    orden = sorted(totales.items(), key=lambda par: par[1][1], reverse=True)
    lineas = [f"{grupo}: unidades={int(u)}, ingresos={ing:.2f}" for grupo, (u, ing) in orden]
    return f"Ventas por {group_by}:\n" + "\n".join(lineas)


def graph_especialista() -> Any:
    """Grafo del servidor ESPECIALISTA (puerto 2025): único sitio con la herramienta lenta."""
    return create_deep_agent(
        model=crear_modelo(MODELO),
        tools=[analyze_sales],
        system_prompt=(
            "Eres un analista de ventas. Usa analyze_sales para responder. Devuelve solo ingresos totales "
            "y unidades por grupo; si te piden algo que la herramienta no calcula, dilo. Español."
        ),
    )


def subagente_analista_remoto() -> AsyncSubAgent:
    """Subagente asíncrono del laboratorio «dos despliegues, un supervisor»."""
    return AsyncSubAgent(
        name="analyst",
        description=(
            "Runs sales analysis grouped by region or by product, returning total revenue and units sold "
            "per group only. Slow, so it lives on its own deployment."
        ),
        graph_id="agent",
        url=f"http://127.0.0.1:{PUERTO_ESPECIALISTA}",
    )


def graph_boletin() -> Any:
    """Grafo ``newsletter-agent`` (Lección 5): el boletín como Deep Agent independiente."""
    modelo, fuerte = crear_modelo(MODELO), crear_modelo(MODELO_FUERTE)
    investigador = {
        "name": "genre-researcher",
        "description": "Investiga un género musical y escribe un segmento corto para el boletín.",
        "system_prompt": PROMPT_INVESTIGADOR,
        "tools": [internet_search],
        "model": modelo,
    }
    return create_deep_agent(
        model=fuerte,
        tools=[markdown_to_html],
        system_prompt=(
            "Eres el editor del boletín semanal «Esta semana en la música». Delega un género por llamada "
            "en genre-researcher (en paralelo), ensambla un Markdown con una sección ## por género, "
            "conviértelo con markdown_to_html y devuelve el HTML completo como respuesta. Español."
        ),
        subagents=[investigador],
        name="newsletter-agent",
    )


# =============================================================================
# 8. ASISTENTE AVANZADO (Lección 5): sandbox por hilo + boletín asíncrono
# =============================================================================
PREFIJO_SANDBOX = "lca-m5-hilo-"


def buscar_o_crear_sandbox(cliente: Any, nombre: str) -> Tuple[Any, bool]:
    """Reutiliza el sandbox de un hilo, lo reanuda si está detenido o crea uno nuevo.

    Args:
        cliente: ``SandboxClient`` de LangSmith.
        nombre: Nombre determinista del sandbox (derivado del hilo).

    Returns:
        Tupla ``(sandbox, recien_creado)``.
    """
    from langsmith.sandbox import ResourceNotFoundError

    try:
        sandbox = cliente.get_sandbox(nombre)
    except ResourceNotFoundError:
        return cliente.create_sandbox(name=nombre), True
    if str(getattr(sandbox, "status", "")).lower() == "stopped":
        sandbox = cliente.start_sandbox(nombre)
    return sandbox, False


def sembrar_sandbox(backend: Any, raiz: Path) -> None:
    """Copia ``AGENTS.md`` y ``skills/`` del disco al sandbox (solo cuando es nuevo).

    Args:
        backend: ``LangSmithSandbox`` donde subir los archivos.
        raiz: Carpeta del proyecto con los textos originales.
    """
    subidas = [("/AGENTS.md", (raiz / "AGENTS.md").read_bytes()), ("/agents/chinook-analyst/AGENTS.md", (raiz / "agents/chinook-analyst/AGENTS.md").read_bytes())]
    subidas += [(f"/skills/{p.parent.name}/SKILL.md", p.read_bytes()) for p in sorted((raiz / "skills").glob("*/SKILL.md"))]
    for subida in backend.upload_files(subidas):
        if subida.error:
            raise RuntimeError(f"No se pudo subir {subida.path}: {subida.error}")


def backend_sandbox_para_hilo(thread_id: str, raiz: Path) -> Any:
    """Devuelve el backend de sandbox del hilo, sembrándolo solo si es nuevo.

    Esta función es bloqueante (llamadas de red síncronas): desde código asíncrono se invoca con
    ``asyncio.to_thread``. Los cambios en las skills solo se aplican en hilos NUEVOS, porque la
    siembra se hace una única vez.

    Args:
        thread_id: Identificador del hilo.
        raiz: Carpeta del proyecto.

    Returns:
        ``LangSmithSandbox`` listo para usar como backend.
    """
    from deepagents.backends.langsmith import LangSmithSandbox
    from langsmith.sandbox import SandboxClient

    sandbox, nuevo = buscar_o_crear_sandbox(SandboxClient(), f"{PREFIJO_SANDBOX}{thread_id[:8]}")
    backend = LangSmithSandbox(sandbox=sandbox)
    if nuevo:
        sembrar_sandbox(backend, raiz)
    return backend


@contextlib.asynccontextmanager
async def make_graph_avanzado(config: RunnableConfig, runtime: ServerRuntime):
    """Fábrica asíncrona con gestor de contexto del asistente avanzado.

    Si el servidor la llama para EJECUTAR (``runtime.execution_runtime``) y hay sandbox disponible
    (``M5_SANDBOX=1`` y clave de LangSmith), usa el sandbox del hilo; si no hay sandbox, usa la
    carpeta del proyecto. Si la llama para introspección (esquemas, grafo de Studio), omite la
    búsqueda del sandbox y usa ``StateBackend``. Tras el ``yield`` hay sitio para limpieza.

    Args:
        config: Configuración de la ejecución (contiene el ``thread_id``).
        runtime: ``ServerRuntime`` del servidor (indica si es una ejecución real). Las anotaciones
            de tipo son obligatorias: el servidor decide qué pasarte por el TIPO del parámetro.

    Yields:
        Grafo compilado del asistente.
    """
    raiz = raiz_proyecto()
    herramientas_correo = await descubrir_herramientas_correo(raiz / "mcp" / "inbox.json")
    ejecucion = bool(runtime.execution_runtime)  # False en llamadas de introspección (Studio, esquemas)
    usa_sandbox = ejecucion and os.environ.get("M5_SANDBOX") == "1" and bool(os.getenv("LANGSMITH_API_KEY"))
    if usa_sandbox:
        thread_id = config.get("configurable", {}).get("thread_id", uuid4().hex)
        backend: Any = await asyncio.to_thread(backend_sandbox_para_hilo, thread_id, raiz)
    elif ejecucion:
        backend = FilesystemBackend(root_dir=str(raiz), virtual_mode=True)
    else:
        backend = StateBackend()
    boletin = AsyncSubAgent(
        name="newsletter-agent",
        description="Escribe el boletín semanal en segundo plano (investiga cada género y devuelve el HTML).",
        graph_id="newsletter-agent",  # sin url: se sirve en ESTE mismo despliegue (transporte ASGI)
    )
    try:
        yield crear_asistente(
            raiz, herramientas_correo, backend=backend, con_grafico=not usa_sandbox, subagentes_extra=[boletin], con_busqueda=False
        )
    finally:
        if usa_sandbox:  # el sandbox sigue vivo para el hilo; solo se cierra el cliente asíncrono
            await backend.aclose()


def borrar_sandbox(nombre: str) -> None:
    """Borra un sandbox concreto de LangSmith (los sandboxes se facturan mientras existan)."""
    from langsmith.sandbox import SandboxClient

    SandboxClient().delete_sandbox(nombre)
    print(f"🧹 Sandbox {nombre} eliminado")


def detener_sandboxes() -> None:
    """Borra los sandboxes de las demos (los sandboxes se facturan mientras existan)."""
    if not os.getenv("LANGSMITH_API_KEY"):
        print("⚠️ Falta LANGSMITH_API_KEY: no hay nada que detener.")
        return
    from langsmith.sandbox import SandboxClient

    cliente = SandboxClient()
    borrados = 0
    for sandbox in cliente.list_sandboxes():
        if sandbox.name.startswith(PREFIJO_SANDBOX):
            cliente.delete_sandbox(sandbox.name)
            print(f"🧹 Eliminado {sandbox.name}")
            borrados += 1
    print(f"Sandboxes eliminados: {borrados}")


# =============================================================================
# 9. DEMOS
# =============================================================================
def sin_chinook() -> bool:
    """Avisa y devuelve ``True`` si falta ``Chinook.db`` (las demos del asistente se omiten)."""
    if buscar_chinook() is None:
        print("⚠️ Demo omitida: no se encuentra Chinook.db (ponla en resources/).")
        return True
    return False


def demo_servidor() -> None:
    """Lección 2: desplegar un agente con ``langgraph dev`` y hablarle por HTTP con el SDK."""
    titulo("Lección 2 · Despliegue local con langgraph dev y llamada por HTTP")
    if not langgraph_disponible():
        return
    with tempfile.TemporaryDirectory(prefix="m5_hola_") as temporal:
        carpeta = Path(temporal)
        ruta = escribir_langgraph_json(carpeta, {"agent": "graph_hola"})
        print(f"📄 {ruta.name}: {recortar(ruta.read_text(encoding='utf-8'), 300)}")
        with servidor_langgraph(carpeta, PUERTO_PRINCIPAL) as url:
            hilo, estado = asyncio.run(llamar_servidor(url, "agent", "Preséntate en una frase."))
            print(f"🧵 Hilo creado por el servidor: {hilo}")
            print("🤖", ultimo_texto(estado))


def preparar_proyecto(temporal: str, avanzado: bool = False) -> Path:
    """Crea el proyecto en una carpeta temporal y devuelve su ruta."""
    return crear_proyecto(Path(temporal) / "sales_assistant", avanzado=avanzado)


def mostrar_resultados(raiz: Path) -> None:
    """Imprime los borradores, el registro de cotizaciones y los entregables generados."""
    datos = json.loads((raiz / "mcp" / "inbox.json").read_text(encoding="utf-8"))
    for borrador in datos["drafts"]:
        print(f"✉️ Borrador {borrador['id']} para {borrador['to']}: {recortar(borrador['subject'])}")
    registro = raiz / "quotes" / "registro.md"
    if registro.exists():
        print("📒 /quotes/registro.md:\n" + registro.read_text(encoding="utf-8").strip())
    for archivo in sorted((raiz / "outputs").glob("*")):
        print(f"📎 /outputs/{archivo.name}  ({archivo.stat().st_size} bytes)")


async def _asistente_en_proceso(raiz: Path, peticiones: List[str], decidir: Callable[[Dict[str, Any]], Dict[str, Any]]) -> None:
    """Ejecuta una lista de peticiones sobre el asistente en el mismo proceso."""
    herramientas_correo = await descubrir_herramientas_correo(raiz / "mcp" / "inbox.json")
    print(f"🔌 Herramientas MCP descubiertas: {[t.name for t in herramientas_correo]}")
    agente = crear_asistente(raiz, herramientas_correo, con_checkpointer=True)
    for texto in peticiones:
        print(f"\n👤 {texto}")
        estado = await ejecutar_con_aprobaciones(agente, texto, hilo_nuevo(), decidir)
        print("🤖", recortar(ultimo_texto(estado), 600))
    mostrar_resultados(raiz)


def demo_asistente(decidir: Callable[[Dict[str, Any]], Dict[str, Any]] = decidir_automatico) -> None:
    """Lección 3: los flujos de RFQ y de informe de territorio (con aprobaciones)."""
    titulo("Lección 3 · Asistente de ventas: RFQ y informe de territorio")
    if sin_chinook():
        return
    with tempfile.TemporaryDirectory(prefix="m5_ventas_") as temporal:
        raiz = preparar_proyecto(temporal)
        print(f"📁 Proyecto temporal: {raiz}")
        asyncio.run(
            _asistente_en_proceso(
                raiz,
                [
                    "Revisa la bandeja de entrada, procesa las solicitudes de cotización y déjame los borradores.",
                    "¿Cómo va mi cartera de clientes? Dame un informe de territorio.",
                ],
                decidir,
            )
        )


def demo_asistente_boletin() -> None:
    """Lección 3: el boletín semanal (investigación en paralelo, un subagente por género)."""
    titulo("Lección 3 · Boletín semanal con investigación web")
    if sin_chinook():
        return
    if not os.getenv("TAVILY_API_KEY"):
        print("⚠️ Demo omitida: falta TAVILY_API_KEY (sin ella el investigador de géneros no existe).")
        return
    with tempfile.TemporaryDirectory(prefix="m5_boletin_") as temporal:
        raiz = preparar_proyecto(temporal)
        asyncio.run(_asistente_en_proceso(raiz, ['Escribe el boletín «Esta semana en la música».'], decidir_automatico))


def demo_asistente_http() -> None:
    """Lección 3: el asistente servido con ``langgraph dev`` y usado por HTTP (con aprobaciones)."""
    titulo("Lección 3 · El asistente servido por HTTP (make_graph + SDK)")
    if sin_chinook() or not langgraph_disponible():
        return
    with tempfile.TemporaryDirectory(prefix="m5_http_") as temporal:
        raiz = preparar_proyecto(temporal)
        with servidor_langgraph(raiz, PUERTO_PRINCIPAL, {"M5_PROYECTO": str(raiz)}) as url:

            async def conversar() -> None:
                texto = "Revisa la bandeja y procesa solo la solicitud de Luís Gonçalves; déjame el borrador."
                print(f"\n👤 {texto}")
                hilo, estado = await llamar_servidor(url, "agent", texto)
                while estado.get("__interrupt__"):  # el servidor devuelve la pausa; se reanuda por HTTP
                    respuestas = dict(decisiones_para(i, decidir_automatico) for i in estado["__interrupt__"])
                    hilo, estado = await llamar_servidor(url, "agent", hilo=hilo, reanudar=respuestas)
                print("🤖", recortar(ultimo_texto(estado), 600))

            asyncio.run(conversar())
        mostrar_resultados(raiz)


def demo_asincrono() -> None:
    """Lección 4: dos despliegues, un supervisor (``start``, ``update``, ``cancel`` y ``check``)."""
    titulo("Lección 4 · Subagentes asíncronos: dos despliegues, un supervisor")
    if not langgraph_disponible():
        return
    with tempfile.TemporaryDirectory(prefix="m5_async_") as temporal:
        carpeta = Path(temporal) / "specialized_agent"
        carpeta.mkdir()
        escribir_langgraph_json(carpeta, {"agent": "graph_especialista"})
        with servidor_langgraph(carpeta, PUERTO_ESPECIALISTA) as _:
            supervisor = create_deep_agent(
                model=crear_modelo(MODELO_FUERTE),
                subagents=[subagente_analista_remoto()],
                checkpointer=MemorySaver(),
                system_prompt=(
                    "Eres un supervisor. Delega los análisis de ventas en el subagente asíncrono «analyst». "
                    "Tras lanzar una tarea informa de su task_id y devuelve el control; consulta el estado "
                    "solo cuando te lo pidan y siempre con check_async_task. Español."
                ),
            )
            configuracion = hilo_nuevo("m5-async")

            async def turnos() -> None:
                guion = [
                    ("Lanza a la vez dos análisis: ventas por región y, por separado, ventas por producto.", 0),
                    ("Reduce el análisis por región a la región Oeste y cancela el análisis por producto.", RETARDO_ANALISIS + 8),
                    ("Dame el estado del análisis por región.", 0),
                ]
                for texto, espera_despues in guion:
                    print(f"\n👤 {texto}")
                    inicio = time.time()
                    resultado = await supervisor.ainvoke(pregunta(texto), config=configuracion)
                    print(f"🤖 ({time.time() - inicio:.1f} s) {recortar(ultimo_texto(resultado), 500)}")
                    tareas = resultado.get("async_tasks", {})
                    print("📋 async_tasks:", {t[-6:]: v.get("status") for t, v in tareas.items()} or "(vacío)")
                    if espera_despues:
                        print(f"⏳ Espero {espera_despues} s a que el especialista termine…")
                        await asyncio.sleep(espera_despues)

            asyncio.run(turnos())


def demo_avanzado() -> None:
    """Lección 5: asistente avanzado con el boletín como subagente asíncrono (opt-in)."""
    titulo("Lección 5 · Asistente avanzado: boletín asíncrono (dos grafos, un despliegue)")
    if sin_chinook() or not langgraph_disponible():
        return
    if not os.getenv("TAVILY_API_KEY"):
        print("⚠️ Demo omitida: falta TAVILY_API_KEY.")
        return
    with tempfile.TemporaryDirectory(prefix="m5_avanzado_") as temporal:
        raiz = preparar_proyecto(temporal, avanzado=True)
        with servidor_langgraph(raiz, PUERTO_PRINCIPAL, {"M5_PROYECTO": str(raiz)}, trabajos=10) as url:

            async def conversar() -> None:
                print("\n👤 Escribe el boletín «Esta semana en la música».")
                hilo, estado = await llamar_servidor(url, "agent", "Escribe el boletín «Esta semana en la música».")
                print("🤖 (inmediato)", recortar(ultimo_texto(estado), 400))
                print(f"⏳ Espero {ESPERA_BOLETIN} s a que el subagente termine en segundo plano…")
                await asyncio.sleep(ESPERA_BOLETIN)
                hilo, estado = await llamar_servidor(url, "agent", "¿Cómo va el boletín? Si ya está, guárdalo.", hilo=hilo)
                print("🤖", recortar(ultimo_texto(estado), 600))

            asyncio.run(conversar())
        mostrar_resultados(raiz)


def demo_sandbox() -> None:
    """Lección 5: informe de territorio con el sandbox de LangSmith (opt-in, se factura)."""
    titulo("Lección 5 · Sandbox de LangSmith por hilo (de pago)")
    if sin_chinook():
        return
    if not os.getenv("LANGSMITH_API_KEY"):
        print("⚠️ Demo omitida: falta LANGSMITH_API_KEY (plan Plus o superior).")
        return
    try:
        import langsmith.sandbox  # noqa: F401
    except ImportError:
        print("⚠️ Demo omitida: instala langsmith con soporte de sandbox (pip install -U langsmith).")
        return
    with tempfile.TemporaryDirectory(prefix="m5_sandbox_") as temporal:
        raiz = preparar_proyecto(temporal, avanzado=True)
        configuracion = hilo_nuevo("m5-sbx")
        hilo = configuracion["configurable"]["thread_id"]
        backend = backend_sandbox_para_hilo(hilo, raiz)
        try:

            async def informe() -> None:
                herramientas_correo = await descubrir_herramientas_correo(raiz / "mcp" / "inbox.json")
                agente = crear_asistente(raiz, herramientas_correo, backend=backend, con_checkpointer=True, con_grafico=False)
                texto = "¿Cómo va mi cartera de clientes? Dame un informe de territorio (el gráfico, con tu propio código)."
                print(f"\n👤 {texto}")
                estado = await ejecutar_con_aprobaciones(agente, texto, configuracion, decidir_automatico)
                print("🤖", recortar(ultimo_texto(estado), 600))
                await backend.aclose()  # el cliente asíncrono pertenece al bucle de eventos que lo creó

            asyncio.run(informe())
            destino = Path(temporal) / "descargas"
            destino.mkdir()
            # Los archivos del sandbox no llegan solos al disco: se descargan explícitamente.
            for descarga in backend.download_files(["/outputs/territory_report.md", "/outputs/territory_chart.png"]):
                if descarga.error or descarga.content is None:
                    print(f"⚠️ No se pudo descargar {descarga.path}: {descarga.error}")
                else:
                    (destino / Path(descarga.path).name).write_bytes(descarga.content)
            print("📥 Descargado del sandbox:", [p.name for p in destino.glob("*")] or "(nada)")
        finally:
            borrar_sandbox(f"{PREFIJO_SANDBOX}{hilo[:8]}")  # los sandboxes se facturan: se borra siempre


# =============================================================================
# 10. PROGRAMA PRINCIPAL
# =============================================================================
DEMOS_POR_DEFECTO = ["servidor", "asistente", "asistente-boletin", "asistente-http", "asincrono"]


def main(argumentos: List[str]) -> None:
    """Punto de entrada: elige qué demos ejecutar según los argumentos.

    Args:
        argumentos: ``sys.argv[1:]``. Admite nombres de demos, ``--interactivo``,
            ``crear-proyecto CARPETA [--avanzado]``, ``detener-sandboxes`` y ``--servidor-correo RUTA``.
    """
    if argumentos[:1] == ["--servidor-correo"]:  # modo servidor MCP (lo lanza el propio programa)
        servir_correo(Path(argumentos[1]))
        return
    if argumentos[:1] == ["detener-sandboxes"]:
        detener_sandboxes()
        return
    if argumentos[:1] == ["crear-proyecto"]:
        if len(argumentos) < 2:
            print("Uso: crear-proyecto CARPETA [--avanzado]")
            return
        carpeta = crear_proyecto(Path(argumentos[1]), avanzado="--avanzado" in argumentos)
        print(f"✅ Proyecto creado en {carpeta.resolve()}")
        print(f"   Para servirlo:  cd \"{carpeta}\" && langgraph dev   (o  python -m langgraph_cli dev)")
        return
    decidir = decidir_interactivo if "--interactivo" in argumentos else decidir_automatico
    pedidas = [a for a in argumentos if not a.startswith("--")] or DEMOS_POR_DEFECTO
    demos: Dict[str, Callable[[], None]] = {
        "servidor": demo_servidor,
        "asistente": lambda: demo_asistente(decidir),
        "asistente-boletin": demo_asistente_boletin,
        "asistente-http": demo_asistente_http,
        "asincrono": demo_asincrono,
        "avanzado": demo_avanzado,
        "sandbox": demo_sandbox,
    }
    desconocidas = [d for d in pedidas if d not in demos]
    if desconocidas:
        print(f"Demos desconocidas: {desconocidas}. Disponibles: {list(demos)}")
        return
    for nombre in pedidas:
        demos[nombre]()


if __name__ == "__main__":
    main(sys.argv[1:])
```

### Cómo ejecutarlo

```bash
# desde cualquier carpeta: las rutas se calculan solas
python 05-Modulo-5-Ejemplo-Final.py                              # las demos por defecto (omite lo que falte)
python 05-Modulo-5-Ejemplo-Final.py servidor asincrono           # solo estas
python 05-Modulo-5-Ejemplo-Final.py asistente --interactivo      # tú apruebas o rechazas cada acción
python 05-Modulo-5-Ejemplo-Final.py crear-proyecto MI_CARPETA    # genera el proyecto para servirlo a mano
python 05-Modulo-5-Ejemplo-Final.py avanzado                     # opt-in: boletín asíncrono
python 05-Modulo-5-Ejemplo-Final.py sandbox                      # opt-in: sandbox de LangSmith (de pago)
python 05-Modulo-5-Ejemplo-Final.py detener-sandboxes            # limpieza
```

| Demo | Coste / tiempo | Requisitos |
|---|---|---|
| `servidor` | Bajo (una pregunta); ~10–40 s de arranque del servidor | Clave del modelo; `langgraph-cli[inmem]`; puerto 2024 libre |
| `asistente` | **Medio–alto** (RFQ y informe, con subagentes) | Clave del modelo; `Chinook.db`; `langchain-quickjs`, `matplotlib` |
| `asistente-boletin` | Medio | Lo anterior + `TAVILY_API_KEY` (si falta, se omite) |
| `asistente-http` | Medio | Como `asistente` + servidor local; puerto 2024 libre |
| `asincrono` | Bajo–medio; ~1 min (el especialista tarda 20 s por análisis) | Clave del modelo; puertos 2024/2025 |
| `avanzado` *(opt-in)* | Medio; espera 90 s (`M5_ESPERA_BOLETIN`) | Clave del modelo; `TAVILY_API_KEY`; `Chinook.db` |
| `sandbox` *(opt-in)* | **De pago** (LangSmith Plus) | `LANGSMITH_API_KEY` (si falta, se omite) |

🔍 **Qué verás:** `servidor` imprime el JSON de `langgraph.json`, la URL, el hilo creado y la respuesta; `asistente` descubre las tools MCP (`mail_list_messages`, `mail_read_message`, `mail_create_draft`), muestra cada aprobación pedida (`add_customer`, `mail_create_draft`) y termina listando borradores, el registro de cotizaciones y los entregables; `asistente-http` hace lo mismo a través del servidor; `asincrono` imprime `async_tasks` tras cada turno; `sandbox` descarga el informe y el gráfico y borra el sandbox.

⚠️ **Honestidad sobre lo probado:** el ejemplo se ha ejecutado con un **modelo simulado** y servidores `langgraph dev` **reales**; las respuestas de un modelo real **varían** y un modelo pequeño puede fallar encadenando tantas herramientas (con DeepSeek u otros, cambia `MODELO` y `MODELO_FUERTE`). La **interfaz de chat** y el **sandbox real de LangSmith** no se han probado. La base de datos Chinook original **no se modifica**: todo ocurre sobre una copia temporal que se borra al terminar. El ejemplo final **no necesita** `models.py` (tiene sus propias constantes).

---

## Fuentes

**Del curso**
- Lecciones de texto y vídeo de la plataforma de LangChain Academy («Introduction to Deep Agents», Módulo 5), recogidas en `_archivo/transcripciones-originales/05-Modulo-5-Proyecto-Final-Asistente-de-Ventas.md`, y repositorio `langchain-ai/lca-deepagents` (`python/m5/`).
- Documentación enlazada por el curso: [Servidor local](https://docs.langchain.com/oss/python/langgraph/local-server) · [Studio](https://docs.langchain.com/oss/python/langgraph/studio) · [API del Agent Server](https://docs.langchain.com/langsmith/server-api-ref) · [SDK de LangGraph](https://docs.langchain.com/langgraph-platform/sdk) · [Opciones de despliegue](https://docs.langchain.com/langsmith/deployment) · [Async subagents](https://docs.langchain.com/oss/python/deepagents/async-subagents) · [Subagents](https://docs.langchain.com/oss/python/deepagents/subagents) · [Patrón de factoría de contexto](https://docs.langchain.com/langsmith/graph-rebuild#context-manager-factory) · [Agent Protocol](https://github.com/langchain-ai/agent-protocol) · [agent-chat-ui](https://github.com/langchain-ai/agent-chat-ui) · [agentchat.vercel.app](https://agentchat.vercel.app) · Blog: [Running subagents in the background](https://www.langchain.com/blog/running-subagents-in-the-background) · Curso: [LangSmith Deployment](https://academy.langchain.com/courses/langsmith-deployment)

**Verificación de los apartados 📘**
- Comportamiento comprobado ejecutando los paquetes instalados (`deepagents 0.7.32`: `AsyncSubAgent`, `AsyncSubAgentMiddleware`, `create_deep_agent`; `langgraph-cli 0.4.40` y `langgraph-api 0.16.7`: `langgraph dev`; `langgraph-sdk 0.4.10`: cliente y `ServerRuntime`; `langchain-mcp-adapters 0.3.2`; `langsmith 0.14.12`: API de sandboxes) con un modelo simulado y servidores locales reales, y leyendo sus docstrings y código. No se han contrastado en esta pasada con una página web de la documentación; los valores y los textos internos pueden cambiar en otras versiones.

**Tu material:** [`../mis-ejemplos/07-Ejemplos-propios-en-espanol-con-DeepSeek.md`](../mis-ejemplos/07-Ejemplos-propios-en-espanol-con-DeepSeek.md) · [`../models.py`](../models.py)

**Anterior:** [Módulo 4 · Subagentes](../04-Modulo-4-Subagentes/04-Modulo-4-Subagentes-ESTUDIO.md) · **Siguiente:** Módulo 6 · Managed Deep Agents (`../06-Modulo-6-Managed-Deep-Agents/06-Modulo-6-Managed-Deep-Agents-ESTUDIO.md`, próximamente en esta reestructuración).

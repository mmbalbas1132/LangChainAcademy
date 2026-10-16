# Módulo 5 · Proyecto final: el asistente de ventas de Chinook

> Curso: **Introduction to Deep Agents** (LangChain Academy)
> Requisitos: Módulos 1–4 completados. Comandos desde `lca-deepagents/python` con `uv run`.
> Necesitas: `python/.env` del curso, `TAVILY_API_KEY` (boletín con búsqueda web) y, para la Lección 5, una cuenta **LangSmith Plus o superior** (sandboxes).

## Índice y ruta de estudio

| # | Lección en la plataforma | Tipo | Laboratorios / entregables |
|---|---|---|---|
| 0 | Module 5: Introduction | Vídeo | — (solo vídeo) |
| 1 | Lesson 1: Project Overview | Texto + vídeo | — |
| 2 | Lesson 2: Local Deployment | Texto + vídeo | Lab `langgraph dev`, quiz, homework |
| 3 | Lesson 3: The Sales Assistant | Texto + vídeo | Lab: ejecutar el asistente y probar 3 flujos |
| 4 | Lesson 4: Asynchronous Subagents | Texto + vídeo | Lab «dos despliegues, un supervisor», quiz |
| 5 | Lesson 5: The Advanced Sales Assistant | Texto + vídeo | Lab avanzado y opcional (sandbox + async) |
| 6 | Module 5 Feedback Survey | Encuesta | — |

---

## Lección 1 · Visión general del proyecto

### Objetivo
Integrar en un único proyecto real las piezas vistas en los cuatro módulos anteriores: un **asistente de ventas** para **Jane Peacock**, Sales Support Agent de **Chinook** (distribuidora online de música).

### Qué hace el asistente
- Lee solicitudes de cotización (RFQ) de una **bandeja de entrada simulada tipo Gmail**.
- Consulta clientes y precios en la **base de datos Chinook**.
- Redacta respuestas que **Jane aprueba antes de enviar**.
- Escribe un **boletín musical semanal**.
- Genera **informes del rendimiento de su territorio**.

Es **un único deep agent**, pero una aplicación completa y realista.

### Idea clave
Crear un deep agent requiere **muy poco código**; gran parte del comportamiento está en **texto**: las *skills* y el archivo `AGENTS.md`. Estructura: un poco de código (tools, subagentes como diccionarios pequeños y la llamada a `create_deep_agent()`) + archivos Markdown (`AGENTS.md` como manual operativo y `skills/` con un playbook por tarea). Se despliega con `langgraph dev` sobre HTTP.

### Qué funcionalidad se usa y para qué
| Funcionalidad | Uso en el asistente |
|---|---|
| Subagentes | `chinook-analyst` (BD), `inbox-manager` (correo), `quote-reviewer` (revisión de cotizaciones) y, con búsqueda web, `genre-researcher` (boletín) |
| Subagentes en paralelo | El boletín lanza un `genre-researcher` por género a la vez y luego une los segmentos |
| Skills + `AGENTS.md` | Manual operativo en texto plano + un playbook por tarea: cotización RFQ, boletín, informe de territorio |
| Sistema de archivos | Skills, `AGENTS.md`, registro de cotizaciones, HTML del boletín e informe, en un `FilesystemBackend` local |
| Intérprete | Cálculo **exacto** de cotizaciones (totales de línea y descuento por volumen, calculados y no estimados) |
| Human-in-the-loop | Aprobación al guardar un borrador de correo y al añadir un cliente nuevo |
| MCP | Correo mediante un servidor MCP **simulado** local (Gmail/OAuth real queda como extensión) |
| Lista de tareas (opcional) | `write_todos` con `TodoListMiddleware` para secuenciar el flujo RFQ |

**Siguiente:** desplegar un agente en local con `langgraph dev`.

---

## Lección 2 · Despliegue local

### Objetivos
- Explicar qué es **desplegar** un agente y en qué se diferencia de `agent.invoke(...)` en un script.
- Levantar un agente como servicio local con `langgraph dev`.
- Declarar el grafo a servir con `langgraph.json`.
- Usar **Studio** y el endpoint `/docs`.
- Llamar al agente por HTTP con el **SDK de LangGraph**.

### De script a servicio
- **Script:** ideal para tareas puntuales (`agent.invoke(...)` e imprimir).
- **Servicio:** necesario para un asistente con interfaz de chat (disponible siempre, acepta peticiones web).

`langgraph dev` (paquete `langgraph-cli`) crea en tu máquina un entorno parecido a un despliegue en la nube:

| Componente | Función |
|---|---|
| API HTTP | Expone el agente mediante endpoints |
| Persistencia | Guarda hilos y conversaciones |
| Memoria (store) | Almacén clave-valor a largo plazo |
| Cola de tareas | Gestiona las ejecuciones (runs) |
| Studio | Interfaz web de chat y depuración |

Tú escribes el agente (`create_deep_agent(...)`); el servidor lo envuelve con lo anterior.

**Studio** es la interfaz web incluida en `langgraph dev` (chat + depurador gráfico del ciclo del agente). **No** es la app de escritorio LangGraph Studio (solo macOS y requiere Docker): al ser el navegador hablando por HTTP, funciona igual en **Windows**, macOS y Linux.

### Agent Server API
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

### `langgraph.json`
Indica a `langgraph dev`: qué grafo servir, dónde están las dependencias y qué archivo de entorno cargar. No define endpoints: se generan solos.

### Laboratorio – Desplegar un agente básico
**Paso 1 · el agente** — `python/m5/hello/agent.py`
```python
# python/m5/hello/agent.py
from deepagents import create_deep_agent
from models import model

# langgraph.json apunta a esta variable: "./agent.py:graph"
graph = create_deep_agent(model=model)
```
`graph` debe ser una variable **a nivel de módulo** para que el servidor la encuentre.

**Paso 2 · la configuración** — `python/m5/hello/langgraph.json`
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
| `graphs.agent` | Nombre del asistente y referencia `./agent.py:graph` |
| `env` | Archivo de variables de entorno |

**Paso 3 ·** asegúrate de que la clave del modelo está en el entorno.
**Paso 4 · arrancar**
```bash
cd python/m5/hello
uv run langgraph dev
```
**Esperado:** servidor en `http://localhost:2024` y Studio abierto en el navegador. En Studio: **chatear** con el agente y **recorrer la máquina de estados** (vista de grafo, avanzando nodo a nodo).

### Quiz (respuestas)
1. ¿Qué significa desplegar con `langgraph dev`? → **A**: el agente corre como servicio accesible por API HTTP, no como script que invocas.
2. ¿Papel de `langgraph.json`? → **C**: qué grafo servir, dónde están las dependencias y qué `.env` cargar (los endpoints se generan solos).
3. ¿Qué es LangGraph Studio? → **B**: un cliente de la API del agente con chat y depuración gráfica por HTTP.

### Homework – Despliega tu propio agente
Dos partes: (1) desplegar un agente con tu herramienta y prompt; (2) hablar con él **por la API del servidor**, no desde Studio.

| Archivo | Acción |
|---|---|
| `python/m5/homework/agent.py` | TODO 1 y TODO 2 |
| `python/m5/homework/call_agent_api.py` | TODO 3 |
| `python/m5/homework_filled/` | Solución (solo si te atascas) |

- **TODO 1:** una tool `@tool` sobre un tema libre, consultando un diccionario de hechos (sin APIs ni claves).
- **TODO 2:** un system prompt con personalidad que indique **llamar a la tool antes de responder**.
- Arranca el servidor y chatea en Studio; **déjalo en ejecución**:
```bash
cd python/m5/homework
uv run langgraph dev
```
- **TODO 3:** en una **segunda terminal**, en `call_agent_api.py` escribe una pregunta que deba provocar el uso de la tool. El script crea un hilo, lanza un run contra el servidor con el SDK de LangGraph e imprime la respuesta por HTTP:
```bash
cd python
uv run ./m5/homework/call_agent_api.py
```
(El código de plantilla de estos archivos no aparece en la lección; en la lección 4 se citan `ASSISTANT_ID = "agent"` y `API_URL = "http://127.0.0.1:2024"`.)
- Solución (cazador de tormentas con récords de clima extremo): `cd python/m5/homework_filled && uv run langgraph dev` y, desde `python/`, `uv run ./m5/homework_filled/call_agent_api.py`.

### Problemas frecuentes
- Clave del modelo no disponible → `langgraph dev` falla.
- Puerto 2024 ocupado → cierra la instancia anterior. *(Sugerencia general, no de la lección.)*
- `call_agent_api.py` sin servidor activo → la conexión HTTP falla; deja `langgraph dev` corriendo.

**Docs:** [Servidor local](https://docs.langchain.com/oss/python/langgraph/local-server) · [Studio](https://docs.langchain.com/oss/python/langgraph/studio) · [API del Agent Server](https://docs.langchain.com/langsmith/server-api-ref) · [SDK de LangGraph](https://docs.langchain.com/langgraph-platform/sdk) · [Opciones de despliegue](https://docs.langchain.com/langsmith/deployment) · Curso: [LangSmith Deployment](https://academy.langchain.com/courses/langsmith-deployment)

---

## Lección 3 · El asistente de ventas

> ⚠️ `agent.py` y `subagents.py` están **reconstruidos** (equivalentes y parciales): la fuente usa `...` y omite imports y prompts. Si difieren del repo, **manda el repo**.

### Objetivos
- Conocer el asistente terminado y cómo se relacionan sus piezas.
- Ver que su comportamiento está sobre todo en **texto plano** (`AGENTS.md`, `skills/`).
- Entender cómo `agent.py` ensambla el agente.
- Ejecutarlo localmente con `start.sh` y probar sus tres flujos.

### Conceptos clave
| Concepto | Descripción |
|---|---|
| Chinook Sales Assistant | Asistente para Jane Peacock (Sales Support Agent) |
| «Su cartera de clientes» (*book of business*) | Clientes con `Customer.SupportRepId = 3` |
| `AGENTS.md` | Manual de operaciones en texto plano |
| `skills/` | Un playbook por tarea: `rfq-quote`, `weekly-newsletter`, `territory-report` |
| Subagentes | `chinook-analyst`, `quote-reviewer`, `inbox-manager`, `genre-researcher` |
| MCP de correo | Servidor de correo simulado; sus tools se descubren al arrancar |
| `FilesystemBackend(virtual_mode=True)` | Limita las operaciones de archivos al directorio del proyecto |
| `CodeInterpreterMiddleware` | QuickJS para aritmética exacta y preparación de datos |
| `interrupt_on` | Pausa antes de escrituras sensibles (guardar borrador, añadir cliente) |
| `make_graph` | Función **fábrica asíncrona** que `langgraph dev` llama al arrancar |

Flujo: **Chat UI → HTTP → `langgraph dev` → asistente (`create_deep_agent(...)`)**, que lee la BD Chinook (SQL), sus playbooks (skills / `AGENTS.md`) y el correo (MCP simulado).

### Estructura del proyecto (`python/m5/sales_assistant/`)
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

### Laboratorio paso a paso
**Requisitos:** `python/.env` del curso; `TAVILY_API_KEY` (opcional, para investigación del boletín); **cierra el `langgraph dev` de la lección anterior**.

**Paso 1 · arrancar**
```bash
cd python/m5/sales_assistant
./start.sh
```
`start.sh`: (1) arranca el servidor de correo simulado, (2) espera a que acepte conexiones, (3) inicia `langgraph dev`. Servidor en `http://localhost:2024`.

**Paso 2 · interfaz de chat**
- **Opción A (sin instalar):** abre `agentchat.vercel.app` → **Deployment URL** = `http://localhost:2024` y **Assistant / Graph ID** = `agent`. Al guardar un borrador o añadir un cliente aparece una tarjeta **aprobar / editar / rechazar**.
- **Opción B:** autoalojar `agent-chat-ui` (Node + `pnpm`).
- Studio sirve para recorrer el grafo; para las aprobaciones es más cómodo `agent-chat-ui`.

**Paso 3 · probar los tres flujos** (pueden tardar un par de minutos)
| # | Tarea | Prompt sugerido | Salida |
|---|---|---|---|
| 1 | **RFQ**: lee la bandeja, consulta cliente y precios, calcula con el intérprete, revisa con `quote-reviewer`, redacta respuesta para aprobación y la registra | `Check the inbox for any quote requests and process them.` | Borrador de respuesta (requiere aprobación) |
| 2 | **Boletín semanal**: investigación en paralelo (un subagente por género) + HTML. *Requiere `TAVILY_API_KEY`* | `Write this week's "This Week in Music" newsletter.` | `outputs/newsletter-<timestamp>.html` |
| 3 | **Informe de territorio**: métricas de la BD + gráfico | `How's my book of business looking? Give me a territory report.` | `outputs/territory_report-<date>.md` y `outputs/territory_chart.png` |

**Paso 4 · reiniciar (opcional)** — desde `python/m5/sales_assistant`:
```bash
uv run python mcp/send_to_inbox.py --reset
```
Si apruebas `add_customer`, se modifica `data/chinook.db`: restáurala desde git para volver a un punto limpio.

### Bajo el capó
**`langgraph.json`:** dependencias `../..`, grafo `agent` apuntando a la función **`make_graph`** de `agent.py`, y `env` desde `../../.env`. A diferencia de la lección 2, aquí se apunta a una **fábrica asíncrona**, no a un grafo ya construido: `make_graph()` se ejecuta al arrancar, lo que permite descubrir las tools MCP **antes** de crear el agente.

**`agent.py`** (reconstrucción equivalente, resumida):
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

**`subagents.py`** (reconstrucción parcial; en la fuente faltan imports, prompts, `model`, `APPROVE_EDIT_REJECT` y `permissions` del investigador):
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

### Preguntas de repaso (elaboradas; la lección no tiene quiz)
1. «Su cartera de clientes» → los clientes con `Customer.SupportRepId = 3`.
2. ¿Por qué `langgraph.json` apunta a `make_graph`? → las tools MCP solo se conocen en tiempo de ejecución; la fábrica las descubre antes de crear el agente.
3. `virtual_mode=True` en `FilesystemBackend` → limita las operaciones de archivos al directorio del proyecto.
4. ¿Por qué puede no aparecer `genre-researcher`? → solo se añade si `TAVILY_API_KEY` está definida.
5. ¿Qué hace `start.sh`? → arranca el correo simulado, espera conexiones y lanza `langgraph dev`.

### Puntos de atención
- El servidor de correo debe estar activo **antes** que el agente (`start.sh` lo gestiona).
- Cierra el `langgraph dev` anterior (puerto 2024).
- Sin `TAVILY_API_KEY`, el boletín no tendrá investigación web.
- Aprobar `add_customer` modifica `data/chinook.db`.

**Enlaces:** [agent-chat-ui](https://github.com/langchain-ai/agent-chat-ui) · [agentchat.vercel.app](https://agentchat.vercel.app) · [Servidor local](https://docs.langchain.com/oss/python/langgraph/local-server)

---

## Lección 4 · Subagentes asíncronos

### Objetivos
- Entender que un **subagente asíncrono** es un agente en un **servidor remoto compatible con Agent Protocol**, accedido por el **LangGraph SDK**.
- El supervisor **lanza tareas en segundo plano que devuelven de inmediato un `task_id`** y sigue conversando.
- Consultar, actualizar (`update`) y cancelar tareas.
- Elegir entre síncrono y asíncrono.
- Desplegar dos servidores locales y comprobar su coordinación.

### Síncrono vs asíncrono
| Aspecto | Síncrono (4.1 y 4.2) | Asíncrono |
|---|---|---|
| Invocación | Tool integrada `task` | Cuatro tools `*_async_task` vía LangGraph SDK |
| Ejecución | Mismo proceso | Servidor remoto (LangGraph Platform o autoalojado) |
| Agente principal | Espera el resultado | No espera; recibe un ID de tarea |
| Seguimiento | Ninguno (es una llamada a tool) | Se puede consultar cuando quiera |

Pueden convivir: con ambos tipos el principal dispone de `task` + las asíncronas.

### Configuración
```python
import os

from deepagents import AsyncSubAgent, create_deep_agent
from langchain_openai import ChatOpenAI

subagents = [
    AsyncSubAgent(
        name="researcher",
        description="Long-running research agent for deep, multi-source analysis.",
        graph_id="research_agent",
        url="https://my-deployment.langsmith.dev",
    ),
]

model = ChatOpenAI(
    model="nvidia/nemotron-3-ultra-550b-a55b:free",
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)

agent = create_deep_agent(
    model=model,
    subagents=subagents,
)
```
- **`name`:** nombre con el que el principal lo invoca en `start_async_task`.
- **`description`:** criterio para decidir cuándo delegar.
- **`graph_id`:** ID del grafo en el servidor remoto (la clave de `langgraph.json`).
- **`url`:** dirección del servidor. Si se omite, se usa un grafo local por transporte ASGI. En LangGraph Platform la autenticación sale del entorno (`LANGGRAPH_API_KEY`, `LANGSMITH_API_KEY` o `LANGCHAIN_API_KEY`).
- Síncronos y asíncronos pueden ir en la **misma lista** `subagents=`. No hay middleware que cablear a mano.

### Las cuatro tools asíncronas
| Tool | Función |
|---|---|
| `start_async_task` | Lanza una ejecución en segundo plano; devuelve `task_id` de inmediato |
| `check_async_task` | Consulta el estado (y el resultado si terminó) |
| `update_async_task` | Envía nuevas instrucciones a una tarea en curso, en el mismo hilo |
| `cancel_async_task` | Detiene una tarea |
(Puede aparecer una quinta, `list_async_tasks`, que lista todas.)

### Seguimiento en el estado
Cada tarea es un `AsyncTask` en el estado del principal bajo `async_tasks` (`task_id` = ID del hilo, tipo de agente, `run_id`, `status`, fechas). Al vivir en el estado y no solo en la transcripción, **sobrevive a la compactación de contexto**.

### Comportamiento esperado del principal
- **Lanzar y parar:** tras `start_async_task`, informa del `task_id` y devuelve el control; no llama enseguida a `check_async_task`.
- **Consultar solo a petición**, no por temporizador ni en bucle.
- **No fiarse de estados antiguos:** un «running» previo puede estar obsoleto; consulta siempre con la tool.
- **`update_async_task`** no es un mensaje a un oyente: **interrumpe** la ejecución actual y arranca otra en el mismo hilo, que ve el historial completo + las nuevas instrucciones. El `task_id` no cambia.
- Desde **deepagents 0.7** ese prompt por defecto ya no se aplica solo: pásalo con `AsyncSubAgentMiddleware(system_prompt=...)`.
- La notificación automática al terminar requiere middleware adicional en el subagente (no es lo por defecto).

### Cuándo usar cada uno
- **Asíncrono:** trabajo largo que no debe dejar inactivo al principal; varios trabajos largos en paralelo mientras el usuario interactúa; el trabajo se ejecuta mejor en un despliegue separado y especializado.
- **Síncrono:** el principal necesita el resultado antes del siguiente paso; tarea rápida que no compensa SDK + despliegue remoto.
- **Diferencia con subagentes dinámicos (Módulo 4):** síncrono/asíncrono = *cómo* se ejecuta una llamada; dinámicos = *quién decide cuántos* se lanzan (código con bucle). Se pueden combinar.

### Laboratorio – Dos despliegues, un supervisor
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
**Especialista** (herramienta deliberadamente lenta; el cuerpo aparece abreviado con `...` en la fuente):
```python
# python/m5/async_lab/specialized_agent/agent.py
@tool
def analyze_sales(group_by: str = "region") -> str:
    """Run a full sales breakdown, grouped by "region" or by "product", ranked highest revenue first."""
    time.sleep(20)  # simula un trabajo realmente lento
    grouped = SALES.groupby(group_by)[["units_sold", "revenue"]].sum().sort_values("revenue", ascending=False)
    ...

# langgraph.json apunta a esta variable: "./agent.py:graph"
graph = create_deep_agent(model=model, tools=[analyze_sales])
```
**Principal** (no ve la tool; solo conoce un `AsyncSubAgent` apuntando al segundo servidor):
```python
# python/m5/async_lab/main_agent/agent.py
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
2. Sigue conversando de otra cosa (p. ej. qué hora es) mientras corren.
3. Pide reducir el análisis regional a la **región Oeste** → `update_async_task` con ese `task_id`; la ejecución en curso se interrumpe y se inicia otra en el mismo hilo; el `task_id` no cambia.
4. Pide **cancelar** el análisis por producto → `cancel_async_task`.
5. Pide una actualización → debe devolver el desglose solo de la región Oeste. Puede aparecer `list_async_tasks`.

En el vídeo `time.sleep(20)` se cambió temporalmente a `300`; el código del lab sigue usando `20`.

### Quiz (respuestas)
1. ¿Qué ocurre al llamar a `start_async_task`? → **C**: se crean un hilo y una ejecución en un servidor Agent Protocol remoto vía LangGraph SDK y se devuelve un `task_id` de inmediato.
2. Tras recibir el `task_id`, ¿qué debe hacer el principal? → **B**: informar del `task_id` y devolver el control; consultar solo cuando el usuario lo pida.
3. ¿Por qué no dar por bueno un estado anterior? → **C**: puede estar obsoleto; consulta con la tool.
4. ¿Dónde se guarda el `task_id` y por qué importa? → **B**: en el estado bajo `async_tasks`; sobrevive a la compactación de contexto.

### Problemas frecuentes
- `task_id` sin resultado → consulta con `check_async_task`, no repitas estados antiguos.
- Servidor especialista detenido → el principal sigue funcionando pero no puede consultar la tarea.
- Descripción del subagente incompleta → el analista puede inventar respuestas.
- `specialized_agent` con `["../.."]` en vez de `["."]` → hereda el entorno compartido y se pierde el aislamiento.
- Con síncronos + asíncronos el agente tiene **cinco** tools (`task` + cuatro), sin contar `list_async_tasks`.

### Ejercicios sugeridos
Integrar un subagente asíncrono en el Sales Assistant de la lección 3; revisar subagentes dinámicos (Módulo 4) para despachar desde un bucle.

**Docs:** [Async subagents](https://docs.langchain.com/oss/python/deepagents/async-subagents) · [Subagents](https://docs.langchain.com/oss/python/deepagents/subagents) · [Agent Protocol](https://github.com/langchain-ai/agent-protocol) · Blog: [Running subagents in the background](https://www.langchain.com/blog/running-subagents-in-the-background)

---

## Lección 5 · El asistente de ventas avanzado (opcional)

> ⚠️ La página muestra solo **fragmentos** con `...`; el código completo (`_lookup_or_create`, `_seed_skills_and_memory`, `stop_sandboxes.py`) está en el repositorio. Esta lección es **avanzada y opcional**.

### Visión general
Amplía el asistente de la lección 3 con:
- **LangSmith Sandbox:** sustituye la tool fija de gráficos por un entorno donde el agente **escribe y ejecuta su propio código**.
- **Subagentes asíncronos:** el subagente del boletín corre en segundo plano.

Requiere **cuenta LangSmith Plus o superior**, `TAVILY_API_KEY` y `python/.env`; cierra el `langgraph dev` anterior.

### Conceptos clave
**Factoría `make_graph`** (`python/m5/sales_assistant_sandbox/agent.py`):
| Aspecto | Descripción |
|---|---|
| Tipo | Factoría asíncrona con `@contextlib.asynccontextmanager` y `yield` |
| Motivo | Las tools MCP de correo y la info del sandbox solo existen en tiempo de ejecución |
| `runtime.execution_runtime` | Si es falso se omite la búsqueda de sandbox (llamadas de introspección de `langgraph dev`/Studio) |
| Tras `yield` | Espacio para limpieza (teardown) |

Flujo: con ejecución real se obtiene el backend del sandbox del hilo; si no, `StateBackend()`; y se crea el agente con `create_deep_agent(..., backend=backend, ...)`.

**`_sandbox_backend_for_thread`** — ciclo de vida del sandbox, independiente del grafo:
1. **Resolver** con `_lookup_or_create(f"thread-{thread_id}")` en un hilo de fondo (`asyncio.to_thread`, por las llamadas bloqueantes): reutiliza, reanuda si está detenido, espera si está en transición o crea uno nuevo.
2. **Envolverlo** en `LangSmithSandbox`.
3. **Sembrarlo solo si es nuevo** (`freshly_created`): copia `/skills` y `/AGENTS.md` desde disco con `_seed_skills_and_memory`.

Los gráficos e informes se guardan en el sandbox y se descargan desde `agent-chat-ui` (versión modificada, autoalojada).

### Subagente asíncrono
- **`langgraph.json`:** dos grafos en el mismo despliegue, `agent` (principal) y `newsletter-agent` (subagente), ambos con `"env": "../../.env"` y `"dependencies": ["../.."]`.
- **`newsletter_agent_graph.py`:** Deep Agent estándar con subagente `genre-researcher` (prompt y tools propios), tool `markdown_to_html`, modelo fuerte y nombre `newsletter-agent`.
- **Agente principal:** la skill `weekly-newsletter` añade cuándo lanzar y cuándo consultar; se añade `AsyncSubAgentMiddleware`, que aporta **cinco tools**: `start_async_task`, `check_async_task`, `update_async_task`, `cancel_async_task` y `list_async_tasks`.
- **Skill `weekly-newsletter` (resumen):** *Paso 2*: llamar **una sola vez** a `start_async_task` con `subagent_type="newsletter-agent"` y los géneros en `description`; informar y **no sondear**. *Paso 3*: `list_async_tasks()` para el ID y luego `check_async_task(task_id)`; si no terminó, informar del progreso; si `success`, escribir el HTML en `/outputs/` e indicar la ruta.

### Laboratorio
**Paso 1 · arrancar**
```bash
cd python/m5/sales_assistant_sandbox
./start.sh
```
`start.sh` levanta, en orden: el correo simulado, la interfaz de chat y `langgraph dev` con `--n-jobs-per-worker 10` (para que el subagente tenga su propio slot). Al salir (Ctrl-C), detiene servidor, interfaz y los sandboxes creados.

**Paso 2 ·** abre `http://localhost:3000` (interfaz autoalojada, con panel de archivos del sandbox e insignia de estado de tareas asíncronas; la versión alojada de la lección 3 no los incluye).

**Paso 3 · informe territorial:** `How's my book of business looking? Give me a territory report.` El gráfico lo genera **código matplotlib escrito por el agente y ejecutado en el sandbox** (ya no hay tool de gráficos). Informe y gráfico quedan en `/outputs/` del sandbox y se descargan con el botón del chat.

**Paso 4 · boletín semanal:** `Write this week's "This Week in Music" newsletter.` (requiere `TAVILY_API_KEY`). Responde de inmediato y el trabajo sigue en segundo plano; puedes preguntar otras cosas. La insignia indica cuándo termina; entonces vuelve a preguntar.

### Reinicio del laboratorio
- Buzón: `uv run python mcp/send_to_inbox.py --reset`
- `chinook.db`: restaurar `data/chinook.db` desde git si aprobaste un `add_customer`.
- Sandboxes que sigan activos tras un cierre incorrecto (**se facturan**):
```bash
cd python/m5/sales_assistant_sandbox
uv run python stop_sandboxes.py
```
- ⚠️ Las skills y `AGENTS.md` se **siembran una sola vez**, al crear el hilo: un cambio en una skill solo se aplica en una **conversación nueva**.

### Ejercicios («Next»)
1. **Tendencia mensual:** pide los ingresos mensuales del último año y grafica la evolución.
2. **Intérprete que llama herramientas:** `CodeInterpreterMiddleware(ptc=["execute", "write_file"])` ya está activo; pide un *workflow* que cree un archivo por cliente en `/outputs/customers/` con contacto y gasto total (la palabra «workflow» lleva a orquestar desde el intérprete) y revisa el panel de archivos.
3. **Interrumpir y cancelar:** pide el boletín y, antes de que termine, di «only cover Jazz and Electronic this week» → `update_async_task` con el mismo ID; luego pide cancelar y confirma con `check_async_task`.

### Problemas frecuentes
| Síntoma | Causa / solución |
|---|---|
| No se crea el sandbox | Falta cuenta LangSmith Plus o superior |
| Cambios en skills no se aplican | Siembra única por hilo → conversación nueva |
| El boletín no arranca | Falta `TAVILY_API_KEY` en `python/.env` |
| Se bloquea el subagente | Pocos slots; `start.sh` usa `--n-jobs-per-worker 10` |
| Sandboxes sobrantes | `stop_sandboxes.py` |
| No aparecen los archivos | Revisa `/outputs/` en el panel del sandbox |
| No aparece el panel de archivos | Usa la interfaz autoalojada de `start.sh`, no la alojada |

**Docs:** [Patrón de factoría de contexto](https://docs.langchain.com/langsmith/graph-rebuild#context-manager-factory)

---

## Resumen del Módulo 5 (chuleta)

| Concepto | Idea clave | Dato / código |
|---|---|---|
| Proyecto | Un deep agent completo; el comportamiento está sobre todo en `AGENTS.md` y `skills/` | Sales Assistant de Chinook |
| Despliegue | El agente pasa de script a servicio HTTP | `uv run langgraph dev` (puerto 2024) |
| `langgraph.json` | Qué grafo servir, dependencias y `.env` | `"agent": "./agent.py:graph"` |
| Studio | Cliente web de la API (funciona en Windows) | `localhost:2024/docs` para la API |
| `make_graph` | Fábrica asíncrona: descubre tools MCP antes de crear el agente | `await client.get_tools()` |
| HITL en el proyecto | Aprobación al guardar borradores y añadir clientes | `interrupt_on` en subagentes |
| Subagente asíncrono | Agente remoto; devuelve `task_id`; consultar a petición | `AsyncSubAgent(name, description, graph_id, url)` |
| Tools async | start / check / update / cancel (+ list) | estado `async_tasks` |
| Sandbox por hilo | El agente escribe y ejecuta su propio código | `_sandbox_backend_for_thread` |

## Lista de comprobación del módulo
- [ ] Vídeo «Module 5: Introduction» visto
- [ ] Lección 1: visión general leída
- [ ] Lección 2: agente `hello` desplegado, quiz y homework (llamada por API incluida)
- [ ] Lección 3: Sales Assistant ejecutado con los 3 flujos; aprobación de una acción de escritura probada
- [ ] Lección 4: dos servidores (2024 y 2025), análisis en paralelo, `update` y `cancel` probados
- [ ] Lección 5 (opcional): sandbox + boletín asíncrono; sandboxes detenidos al terminar
- [ ] Encuesta de feedback del Módulo 5

**Siguiente:** Módulo 6 · Managed Deep Agents (MDA) y conclusión del curso.

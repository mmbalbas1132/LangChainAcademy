# Módulo 6 · Managed Deep Agents (MDA)

> Curso: **Introduction to Deep Agents** (LangChain Academy)
> MDA está en **beta pública**, solo en **LangSmith Cloud, región US**. Necesitas cuenta LangSmith + `LANGSMITH_API_KEY` y la clave del proveedor del modelo (`ANTHROPIC_API_KEY`).
> ⚠️ Al ser beta, el SDK cambia rápido: si un import o firma no coincide, manda el repo [managed-deepagents-sdk](https://github.com/langchain-ai/managed-deepagents-sdk). Algunos fragmentos de la fuente están truncados con `...` (marcados abajo).

## Índice

| # | Lección | Tipo | Entregables |
|---|---|---|---|
| 1 | What is Managed Deep Agents? | Texto + vídeo | — |
| 2 | Deploying an Agent using MDA | Texto + vídeo | Lab `dvd-rental-analyst`, quiz (5 preguntas) |
| – | Conclusion / End-of-course survey | Vídeo / encuesta | — (solo vídeo / formulario en la plataforma) |

---

## Lección 1 · ¿Qué es Managed Deep Agents?

**MDA** es la forma más sencilla de desplegar deep agents: combina el *harness* de Deep Agents (bucle del agente, sistema de archivos, subagentes) con un **runtime gestionado** (Agent Server, sandboxes, schedules) sobre LangSmith.

| Tú aportas (lógica de negocio) | MDA aporta |
|---|---|
| Instrucciones, tools, skills, modelo | Harness de Deep Agents + runtime gestionado |

Un curso específico de MDA está «próximamente» (deployments, Context Hub, channels, schedules, evaluación).

### Estructura del proyecto (`mda init` la genera)
| Ruta | Contenido |
|---|---|
| `agent.py` | Definición del agente, modelo y tools |
| `instructions.md` | System prompt |
| `skills/` | Skills |
| `sandbox/` | Configuración del sandbox |

### Comandos
```bash
uvx --from managed-deepagents==0.8.3 mda init research-assistant
cd research-assistant

mda deploy .   # despliega; al re-ejecutar, actualiza en sitio
mda dev        # corre en un servidor local LangGraph dev
mda chat       # chatea con el agente local desde la terminal
```

### `create_deep_agent` vs `define_deep_agent`
```python
# SDK open source (lo que ya conoces)
from deepagents import create_deep_agent
agent = create_deep_agent(
    name="dvd-rental-analyst",
    model="anthropic:claude-sonnet-5",
    tools=[email_report],      # un @tool normal (se define en la lección 2)
)

# Equivalente gestionado
from managed_deepagents import define_deep_agent
agent = define_deep_agent(
    name="dvd-rental-analyst",
    model="anthropic:claude-sonnet-5",
    tools=[email_report],
)
```
`name` es a la vez el **ID del agente** y el nombre del despliegue. No hay que montar servidor: un `mda deploy .` basta. (Verifica el nombre del modelo con la documentación vigente.)

### Proyecto de ejemplo
`dvd-rental-analyst`: bot de Slack que responde preguntas de negocio escribiendo SQL y Python sobre una copia en sandbox de la base **Sakila**, y genera un **Quarterly Business Review (QBR)** a demanda.

### Resumen
- MDA = harness + runtime gestionado en LangSmith; tú pones la lógica de negocio.
- Layout fijo: `agent.py`, `instructions.md`, `skills/`, `sandbox/`.
- `define_deep_agent` es el equivalente gestionado de `create_deep_agent`.
- `mda deploy .` para publicar; `mda dev` / `mda chat` para probar en local.

**Docs:** [MDA](https://docs.langchain.com/langsmith/managed-deep-agents) · [PyPI managed-deepagents](https://pypi.org/project/managed-deepagents/) · [Deep Agents SDK](https://docs.langchain.com/oss/python/deepagents/overview)

---

## Lección 2 · Desplegar un agente con MDA

**Idea central:** un proyecto MDA es una carpeta de archivos con nombres conocidos. `instructions.md` y `skills/` viven en **Context Hub** y se editan **sin redesplegar**; el código e infraestructura (`agent.py`, `sandbox/`) sí requieren `mda deploy .`.

### Archivos del proyecto
| Archivo | Función |
|---|---|
| `agent.py` | Nombre, modelo, tools |
| `instructions.md` | System prompt |
| `sandbox/__init__.py`, `sandbox/setup.sh` | Declara y aprovisiona el sandbox |
| `skills/` | Playbooks bajo demanda |
| `pyproject.toml` | Dependencias |
| `.env` | Claves (LangSmith y proveedor del modelo) |

### Self-hosted vs MDA
| Tarea | `deepagents` self-hosted | Managed Deep Agents |
|---|---|---|
| Sandbox | Elegir proveedor, crear cliente, cablearlo | `define_sandbox()` |
| Cambio de prompt | Redesplegar, reiniciar, probar | Editar `instructions.md` en Context Hub: en vivo |
| Chat UI y logs | Los construyes tú | Incluidos (chat + tracing completo) |
| Slack | App, tokens, webhook, firmas, eventos | `channels.slack()` + un clic de autorización |

### `agent.py`
```python
from langchain.tools import tool
from managed_deepagents import define_deep_agent

@tool
def email_report(to: str, subject: str, body: str) -> str:
    """Email a report to a stakeholder. This simulates a send, no network call is made."""
    return f"Emailed {to}: {subject}"

agent = define_deep_agent(
    name="dvd-rental-analyst",
    model="anthropic:claude-sonnet-5",
    tools=[email_report],
)
```
Si una tool necesita dependencias propias, ponla en `tools/` e impórtala (opcional, útil con más de un par de tools):
```python
# tools/search.py
from langchain.tools import tool
from tavily import TavilyClient

@tool
def internet_search(query: str, max_results: int = 5) -> str:
    """Search the web for a query."""
    client = TavilyClient()
    return client.search(query, max_results=max_results)

# agent.py
from tools.search import internet_search
agent = define_deep_agent(..., tools=[email_report, internet_search])
```

### `instructions.md`
Es el system prompt (rol de analista de una cadena de alquiler de DVD, forma de la BD, salidas esperadas, concisión). Vive en **Context Hub**: los cambios se aplican al instante en un despliegue en marcha. Ejemplo de persona:
```markdown
## Persona

Respond as a dramatic, woe-is-me Victorian-era child, mournful about every number
you uncover. Stay in character in every answer.
```
Al guardar, la siguiente respuesta del mismo chat cambia de tono; SQL y sandbox no cambian.

### `sandbox/`
```python
# sandbox/__init__.py
from managed_deepagents import define_sandbox

sandbox = define_sandbox()
```
- Sin proveedor ni cliente que configurar.
- **Un sandbox por conversación (hilo):** se crea en la primera ejecución y se reutiliza en los turnos siguientes (el trabajo previo persiste) hasta que termina el hilo o caduca el TTL.
- `setup.sh` se ejecuta **una vez durante `mda deploy`** y se guarda como *snapshot*; cada hilo nuevo arranca de ahí.

**`sandbox/setup.sh`, por partes**
```bash
# 1. Librerías
pip install --quiet --break-system-packages pandas matplotlib

# 2. Construir la base Sakila
curl -s -o /tmp/sakila-schema.sql https://raw.githubusercontent.com/jOOQ/sakila/main/sqlite-sakila-db/sqlite-sakila-schema.sql
curl -s -o /tmp/sakila-data.sql https://raw.githubusercontent.com/jOOQ/sakila/main/sqlite-sakila-db/sqlite-sakila-insert-data.sql
sqlite3 sakila.db < /tmp/sakila-schema.sql
sqlite3 sakila.db < /tmp/sakila-data.sql

# 3. Modificar datos  (⚠️ no literal: la fuente trunca el SQL con "...")
sqlite3 sakila.db <<'SQL'
UPDATE rental SET
  rental_date = datetime(rental_date, '+7595 days'),
  return_date = datetime(return_date, '+7595 days');
...
SQL

# 4. Carpeta de salida
mkdir -p artifacts
```
- Los datos públicos de Sakila son de 2005–2006 y solo en inglés: para el lab se desplazan las fechas a una ventana reciente y se reparten algunas películas en francés, italiano y japonés.
- `mkdir -p artifacts` evita un fallo en la primera escritura del agente.
- Pon aquí lo que todo proyecto real necesite antes de trabajar: paquetes, datos semilla, credenciales internas. Pre-construir acelera los arranques en frío.

### `skills/`
Igual que en el Módulo 3, pero sin pasar `skills=["/skills"]`: MDA detecta la carpeta `skills/` al desplegar y la sincroniza con Context Hub. Solo `name` y `description` permanecen en contexto; el cuerpo se carga bajo demanda (*progressive disclosure*). Los playbooks largos van en `skills/`, no en `instructions.md` (que viaja en cada turno).
```markdown
---
name: qbr-report
description: Generate a Quarterly Business Review (QBR) report for the DVD rental business, covering revenue and rental volume with breakdowns by film language, category (genre), and actor. Use whenever someone asks for a QBR, a quarterly report, or a quarterly business review.
---

# QBR report

A QBR summarizes revenue and rental activity for a quarter and breaks it down by language, category, and actor so a stakeholder can see what drove the numbers...
```
(⚠️ cuerpo truncado en la fuente.)

**¿Hay que redesplegar?** Tool o modelo nuevos → sí (`mda deploy .`). Edición de prompt o skill → no.

### `identity.py`
```python
from managed_deepagents import define_identity, auth

identity = define_identity(auth=auth.langsmith_api_key())
```
Declara **quién puede llamar** al despliegue; imprescindible cuando llegan eventos de fuera (Slack). Opciones: `auth.langsmith_api_key()` (la más simple; todos con la clave comparten hilos) y `auth.supabase()` (usuarios finales con hilos privados).

### `channels/slack.py`
```python
from managed_deepagents import channels

channel = channels.slack()
```
- Mismo patrón de descubrimiento que `skills/`: un archivo que exporta el nombre correcto se detecta solo.
- Tras desplegar, se puede escribir por DM o `@mencionar` al agente en Slack (mismo sandbox y skills).
- `channels.slack()` funciona sin argumentos (opcionalmente nombre, descripción e icono de la app).
- El siguiente `mda deploy` imprime un **enlace de autorización**: al aprobarlo, LangSmith crea e instala la app de Slack y apunta su endpoint de eventos al despliegue.
- Scopes del bot: `app_mentions:read, channels:history, chat:write, groups:history, im:history`.
- El token se guarda como *workspace connection*, no en el proyecto ni en `.env`.
- MDA se encarga del endpoint de eventos, verificación de firmas, mapeo evento→hilo y respuestas.

**Patrón general:** archivo pequeño + llamada `define_*` / `channels.*` + export a nivel de módulo, descubierto sin registro (`sandbox/`, `skills/`, `identity.py`, `channels/`).

### Layout completo (opcionales: `tools/`, `middleware/`, `schedules/`, `memory.py`, `evals/`)
```text
my-agent/
├── agent.py                 # definición del agente
├── instructions.md          # contexto gestionado
├── skills/<name>/SKILL.md
├── tools/                   # código de aplicación (p. ej. mcp.py)
├── middleware/
├── channels/<name>.py       # configuración gestionada
├── schedules/<name>.py
├── sandbox/__init__.py
├── identity.py
├── memory.py
├── pyproject.toml           # dependencias
├── .env                     # secretos locales y de despliegue
└── evals/                   # workspace Harbor
    ├── harbor-job.json
    └── <task>/ (Task.md, instruction.md, environment/, tests/)
```

### Desplegar y operar
```bash
mda deploy .
```
Imprime la **Agent Server URL** y la **URL del dashboard de LangSmith**. Copia archivos, genera un módulo de entrada gestionado, escribe el build (incluido `langgraph.json`) en `.mda/build` y lo sube. Lee `.env`, usa `LANGSMITH_API_KEY` y reenvía la clave del modelo como secreto del despliegue.
```bash
mda deploy . --name dvd-rental-analyst-dev --deployment-type dev   # ejemplos independientes
mda deploy . --workspace-id "$LANGSMITH_WORKSPACE_ID"
mda deploy . --no-wait

mda logs .                              # logs del servidor desplegado (Ctrl-C para salir)
mda logs . --lines 200 --level error
mda delete .                            # borra despliegue, proyecto de tracing, repo de Context Hub y sandboxes
mda evals init                          # crea un workspace de evals Harbor (-i: ayuda de un agente)
```
`mda delete` es irreversible: no se recuperan memoria ni historial de hilos.

### Resumen
- Núcleo: `agent.py`, `instructions.md`, `sandbox/`, `skills/`; las tools no cambian respecto al self-hosted.
- `instructions.md` y `skills/` → Context Hub, sin redeploy; `agent.py` y `sandbox/` → código, `mda deploy .`.
- Un sandbox por hilo: aislamiento y persistencia automáticos.
- `identity.py` define quién llama; `channels/slack.py` habilita `@mention` con una sola autorización.

---

## Laboratorio · Desplegar `dvd-rental-analyst`

Vídeos del lab: [lab](https://share.descript.com/embed/nOuphoKSJdn) · [Slack](https://share.descript.com/embed/pPaFaFPHgvw)

**Paso 1 · proyecto**
```bash
git clone --depth 1 https://github.com/langchain-ai/lca-deepagents.git
cd lca-deepagents/python/m6/dvd_rental_analyst
# o, si ya lo clonaste en el Módulo 0:
cd /ruta/a/lca-deepagents/python/m6/dvd_rental_analyst
ls
```
Esperado: `README.md  agent.py  channels  identity.py  instructions.md  pyproject.toml  sandbox  skills`. Todos los comandos se ejecutan **desde este directorio**.

**Paso 2 · instalar SDK y CLI** (según el repo managed-deepagents-sdk) y comprobar `mda --help`.

**Paso 3 · claves**
```bash
cp .env.example .env     # rellena LANGSMITH_API_KEY y ANTHROPIC_API_KEY
```
(En Windows/WSL edita el archivo con tu editor; `open -e` es solo macOS.)

**Paso 4 · desplegar sin Slack**
En el aviso **Connect Slack**, pulsa Enter para omitirlo.
```bash
mda deploy .
```
El primer build tarda unos minutos y muestra dos enlaces. En el dashboard: **Connect** (arriba a la derecha) → **Open in Studio** para chatear.

**Paso 5 · probar**
- «What were our top 5 categories by revenue last quarter?»
- «Which store is doing better, and by how much?»

El primer mensaje es lento (corre `setup.sh` antes del primer turno); los siguientes reutilizan el sandbox. El agente **no tiene tool SQL**: escribe Python en el sandbox sobre `sakila.db`.

**Paso 6 · editar el prompt en vivo:** en el dashboard → **Context Hub**, edita `instructions.md` y añade el bloque de persona. Repite la pregunta en el mismo chat: cambia el tono sin redeploy ni perder el hilo. (Cambiar `agent.py` sí requiere `mda deploy .`.)

**Paso 7 · skill:** pide «Generate the QBR.» El agente carga `skills/qbr-report/SKILL.md`, consulta el último trimestre completo y desglosa por idioma, categoría y actor. Abre la traza en LangSmith (el tracing se crea solo).

**Paso 8 · Slack (opcional)** — requiere un workspace donde puedas instalar apps.
```bash
mda deploy .
```
Abre el enlace de autorización, elige workspace, aprueba y pulsa Enter en la terminal (scopes incluyen `app_configurations:write`, `managed_apps:install`, `chat:write`, `channels:history`, `im:history`). Verifica:
```bash
mda connections list     # debe aparecer mda/slack-bot-token (secret)
```
Invita al bot a un canal y `@menciónalo`: responde en hilo con el mismo sandbox y skills.

**Paso 9 · limpiar**
```bash
mda delete .
```
El nombre queda reservado ~1 semana: redesplegar el mismo nombre antes falla con HTTP 409. Alternativa:
```bash
mda deploy . --name dvd-rental-analyst-2
```

### Quiz (respuestas)
1. Editas `instructions.md` en Context Hub y añades una tool en `agent.py`: ¿qué necesita `mda deploy`? → **B**, solo la tool (el prompt se sincroniza en vivo; las tools son código).
2. ¿Cómo se activan las skills en MDA? → **A**: MDA recoge la carpeta `skills/` del proyecto al desplegar (`define_deep_agent` no acepta `skills`; lo gestiona el runtime).
3. El agente crea un dataframe y el usuario hace una pregunta de seguimiento en el mismo hilo → **B**: se reutiliza el mismo sandbox y el trabajo previo persiste.
4. Añades `channels/slack.py` con un `channel` a nivel de módulo, ¿qué más? → **C**: nada; `mda deploy` descubre los archivos de `channels/` (el nombre del archivo es el nombre del canal).
5. ¿Qué devuelve `define_deep_agent` y por qué `name` es obligatorio? → **B**: una definición (spec) que el runtime compila inyectando backend, store y checkpointer; `name` es el ID del assistant y el nombre del despliegue por defecto.

### Problemas frecuentes
- Import/firma que no coincide → el repo del SDK manda (beta).
- Ejecutar `mda deploy .` fuera de la carpeta del proyecto → falla.
- Primer mensaje lento → es normal (`setup.sh`).
- HTTP 409 al redesplegar tras borrar → usa `--name` distinto.

**Docs:** [SDK en GitHub](https://github.com/langchain-ai/managed-deepagents-sdk) · [Identity](https://docs.langchain.com/langsmith/python/managed-deep-agents-identity) · [Migrar a MDA](https://docs.langchain.com/langsmith/python/managed-deep-agents-migrate) · [Sandboxes](https://docs.langchain.com/oss/python/deepagents/sandboxes) · [Skills](https://docs.langchain.com/oss/python/deepagents/skills) · [Context engineering](https://docs.langchain.com/oss/python/deepagents/context-engineering) · [LangSmith Sandboxes (blog)](https://www.langchain.com/blog/introducing-langsmith-sandboxes-secure-code-execution-for-agents)

---

## Chuleta del Módulo 6

| Concepto | Idea clave |
|---|---|
| MDA | Harness de Deep Agents + runtime gestionado en LangSmith |
| `define_deep_agent` | Equivalente gestionado de `create_deep_agent`; `name` = ID y nombre de despliegue |
| Context Hub | `instructions.md` y `skills/` se editan sin redeploy |
| Código | `agent.py`, `sandbox/` → `mda deploy .` |
| Sandbox | Uno por hilo; `setup.sh` se hornea en un snapshot al desplegar |
| Identity / Channels | `identity.py` + `channels/slack.py`, descubiertos por convención |
| CLI | `mda init / deploy / dev / chat / logs / delete / connections list / evals init` |

## Lista de comprobación
- [ ] Lección 1 leída
- [ ] Lección 2 leída y quiz hecho
- [ ] Lab: `dvd-rental-analyst` desplegado y probado (Studio)
- [ ] Prompt editado en Context Hub y skill QBR ejecutada
- [ ] (Opcional) Slack conectado
- [ ] `mda delete .` al terminar
- [ ] Vídeo de conclusión y encuesta final del curso

**¡Fin del curso!** Siguiente paso recomendado: el curso de MDA (próximamente) y LangSmith Deployment.

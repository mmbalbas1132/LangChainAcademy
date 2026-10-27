# Módulo 6 · Managed Deep Agents (MDA) — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** las instrucciones del agente (`instructions.md`), la skill, las descripciones de *tools* y los mensajes de salida de este documento y de su ejemplo final están en **español de España**. Los **nombres** de funciones, archivos y comandos (`define_deep_agent`, `define_sandbox`, `define_identity`, `channels.slack()`, `mda deploy`, `instructions.md`…) se mantienen en inglés porque son identificadores técnicos. Excepciones inevitables: la salida de la CLI `mda`, los mensajes de error del SDK y la base de datos de ejemplo (Sakila) están en inglés.

> 📁 **Dónde ejecutar:** los comandos `mda` se ejecutan **desde la carpeta del proyecto MDA** (la que contiene `agent.py`), no desde la raíz del curso. El ejemplo final (`06-Modulo-6-Ejemplo-Final.py`) genera esa carpeta por ti y **funciona lanzado desde cualquier carpeta**. Guía de preparación (incluye WSL): [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> **Curso:** *Introduction to Deep Agents* (LangChain Academy) · **Módulo 6**
> **Qué es este documento:** reorganización *práctica* de `06-Modulo-6-Managed-Deep-Agents.md` (que se conserva intacto en `_archivo/transcripciones-originales/`).
> **Fuentes:** lecciones de texto y vídeo de la plataforma, laboratorio `dvd-rental-analyst` del repositorio `langchain-ai/lca-deepagents` (`python/m6/`) y, donde se indica con 📘, comprobaciones hechas ejecutando `managed-deepagents 0.8.3` o leyendo la documentación oficial.
> **Requisito previo:** [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md) y los Módulos [1](../01-Modulo-1-Construyendo-un-Deep-Agent/01-Modulo-1-Construyendo-un-Deep-Agent-ESTUDIO.md) (agente básico), [2](../02-Modulo-2-Entorno-de-Ejecucion/02-Modulo-2-Entorno-de-Ejecucion-ESTUDIO.md) (sandboxes) y [3](../03-Modulo-3-Gestion-de-Contexto/03-Modulo-3-Gestion-de-Contexto-ESTUDIO.md) (skills).

> ⚠️ **Sobre este módulo (léelo).**
> 1. **MDA está en beta pública** y **solo en LangSmith Cloud, región US**. El SDK cambia rápido: si un import o una firma no coincide con lo de aquí, manda el repositorio [managed-deepagents-sdk](https://github.com/langchain-ai/managed-deepagents-sdk). Aquí se usa la versión **0.8.3**, la que fija el curso.
> 2. **Qué se ha probado y qué no.** Se ha comprobado, **sin cuenta de LangSmith ni claves**, que el proyecto generado se importa, que `mda build` lo compila (con skills y canal de Slack) y que `mda dev` levanta el servidor local con el agente. **NO se ha probado** `mda deploy`, `mda delete`, el sandbox gestionado, `setup.sh`, Slack, Context Hub, Studio ni ninguna respuesta real de un modelo: requieren cuenta y claves. Lo que se cuenta de ellos viene del curso, no de una ejecución.
> 3. **Partes recortadas en el curso.** Su página corta con «…» el paso 3 de `setup.sh` (SQL) y el cuerpo de la skill `qbr-report`. Aquí están **reconstruidos** y marcados como tales; no son los archivos del repositorio. Tampoco aparecen la carpeta `dvd_rental_analyst` ni sus archivos (`README.md`, `pyproject.toml`…): el proyecto de este documento es una **reconstrucción equivalente**.
> 4. **Identificador del modelo.** El curso escribe `anthropic:claude-sonnet-5`, que **no figura** en la lista oficial de modelos de Anthropic; el identificador de la API de Sonnet 5.5 es `claude-sonnet-5-5`, y es el que se usa aquí.

---

## Cómo usar esta guía

🎓 teoría (lección) → 💻 código inmediato → 🔍 lectura del resultado → 📌 tabla de conceptos al terminar cada lección.

| Icono | Significado |
|---|---|
| 🎓 | Teoría basada en la lección (texto/vídeo) |
| 💻 | Código o comandos listos para copiar, comentados |
| 🔍 | Qué ha pasado / cómo leer el resultado |
| ⚠️ | Trampa frecuente o precaución |
| 📘 | **Ampliación oficial o comprobada**: dato verificado en la documentación oficial o ejecutando `mda 0.8.3` que **no** aparece en la lección |
| 📝 | Autoevaluación (quiz) del curso |
| 📌 | Tabla de conceptos de la lección |

> **Cómo estudiar cada lección (según el curso):** (1) ver el vídeo, (2) leer el resumen de aquí, (3) ejecutar el laboratorio, (4) hacer el quiz.

### Índice

| # | Lección | Qué aprenderás |
|---|---|---|
| 1 | [¿Qué es Managed Deep Agents?](#lección-1--qué-es-managed-deep-agents) | MDA frente a `deepagents`, layout, comandos, `define_deep_agent` |
| 2 | [Desplegar un agente con MDA](#lección-2--desplegar-un-agente-con-mda) | `agent.py`, `instructions.md`, `sandbox/`, `skills/`, `identity.py`, `channels/`, deploy |
| – | [Laboratorio](#laboratorio--desplegar-dvd-rental-analyst) | Probar en local (sin cuenta) y, opcionalmente, desplegar |
| – | [Resumen](#resumen-del-módulo-6) | Chuleta, trampas y checklist |
| – | [Ejemplo final integrador](#ejemplo-final-integrador-del-módulo-6) | Un programa que genera y prueba el proyecto |

> La lección de **conclusión** y la **encuesta final** de la plataforma son solo vídeo/formulario: no tienen texto que resumir.

---

## 0 · Preparación específica del Módulo 6

| Necesidad | Para qué |
|---|---|
| Entorno de la Bienvenida (`pip install -r requirements.txt`) | `deepagents`, `python-dotenv`… |
| `pip install managed-deepagents==0.8.3` | El SDK (`managed_deepagents`) y el comando `mda`. Está en `requirements.txt` como opcional |
| Cuenta de LangSmith + `LANGSMITH_API_KEY` | **Solo** para `mda deploy`, `mda delete` y para `mda dev` con sandbox. El ejemplo final no la necesita |
| Clave del proveedor del modelo (`ANTHROPIC_API_KEY`) | Solo para chatear con el agente y para desplegar |
| Un workspace de Slack donde puedas instalar apps | Solo el paso opcional de Slack |
| Python 3.11 o superior | `requires-python = ">=3.11"` del proyecto generado |

> 💰 **Coste y alcance:** desplegar crea recursos en tu cuenta de LangSmith (despliegue, proyecto de trazas, repositorio de Context Hub, sandboxes). `mda delete` los borra. Revisa tu plan antes de desplegar.
>
> 🪟 **WSL:** instala `managed-deepagents` en el **entorno virtual de Linux** (no en el `.venv` de Windows) y edita el `.env` del proyecto con un editor de terminal (`nano .env`); `open -e` del curso es solo para macOS.

---

## Mapa mental del módulo

```text
Tú pones                          MDA pone
────────                          ────────
instructions.md  ─┐
skills/          ─┼─► Context Hub (se edita en vivo, sin redeploy)
agent.py         ─┐
sandbox/         ─┼─► código: mda deploy .
identity.py      ─┤
channels/        ─┘                 Harness de Deep Agents + Agent Server + sandbox por hilo
                                    + tracing en LangSmith + chat (Studio) + Slack
```

---

## Lección 1 · ¿Qué es Managed Deep Agents?

### 1.1 🎓 Idea general

**MDA** es la forma más sencilla de desplegar deep agents: combina el *harness* de Deep Agents (bucle del agente, sistema de archivos, subagentes) con un **runtime gestionado** (Agent Server, sandboxes, schedules) sobre LangSmith.

| Tú aportas (lógica de negocio) | MDA aporta |
|---|---|
| Instrucciones, tools, skills, modelo | Harness de Deep Agents + runtime gestionado |

Un curso específico de MDA está «próximamente» (deployments, Context Hub, channels, schedules, evaluación).

📘 **Estado:** la documentación oficial indica que MDA está en **beta pública en LangSmith Cloud** ([Quickstart](https://docs.langchain.com/langsmith/managed-deep-agents-quickstart)); la restricción a la región US viene del curso y no la he podido contrastar en esa página.

### 1.2 🎓 Estructura del proyecto

`mda init` genera la carpeta del proyecto. Cada pieza es un **archivo con nombre conocido**.

| Ruta | Contenido |
|---|---|
| `agent.py` | Definición del agente, modelo y tools |
| `instructions.md` | System prompt |
| `skills/` | Skills |
| `sandbox/` | Configuración del sandbox |

📘 La documentación oficial ([Overview](https://docs.langchain.com/langsmith/managed-deep-agents)) añade las piezas opcionales: `tools/` (p. ej. `tools/mcp.py`), `middleware/`, `memory.py`, `identity.py`, `channels/`, `schedules/` y `evals/` (tareas Harbor).

### 1.3 💻 Comandos

```bash
# Crear el proyecto (el curso usa uvx; también sirve el mda instalado con pip)
uvx --from managed-deepagents==0.8.3 mda init research-assistant
cd research-assistant

mda deploy .   # despliega; al re-ejecutar, actualiza en sitio
mda dev        # corre en un servidor local LangGraph dev
mda chat       # chatea con el agente local desde la terminal
```

📘 **Comprobado con `mda 0.8.3`:** `mda --version` → `mda 0.8.3`; `pip install managed-deepagents==0.8.3` deja el ejecutable `mda` junto a tu Python (en `bin/` del entorno virtual). Opciones de `mda init`: `--instructions`, `--instructions-file`, `--memory agent|none`, `--model`, `--no-sandbox`, `-c/--channel slack`. `mda build [RUTA] [--out DIR]` **compila sin desplegar** (lo usa el ejemplo final). `mda dev` admite `-p/--port`, `--hostname`, `--no-browser`, `--no-reload`, `--tunnel`.
⚠️ La *Quickstart* oficial dice que «no hay comando de chat en la CLI» y chatea desde Studio; el `mda 0.8.3` instalado sí lista `mda chat` (`--url`, `--assistant`, `-t/--thread`). Manda la versión instalada: mira `mda --help`.

### 1.4 🎓 `create_deep_agent` frente a `define_deep_agent`

```python
# SDK open source (lo que ya conoces)
from deepagents import create_deep_agent
agent = create_deep_agent(
    name="dvd-rental-analyst",
    model="anthropic:claude-sonnet-5-5",
    tools=[email_report],      # un @tool normal (se define en la lección 2)
)

# Equivalente gestionado
from managed_deepagents import define_deep_agent
agent = define_deep_agent(
    name="dvd-rental-analyst",
    model="anthropic:claude-sonnet-5-5",
    tools=[email_report],
)
```

`name` es a la vez el **ID del agente** y el nombre del despliegue. No hay que montar servidor: un `mda deploy .` basta. (El curso escribe `anthropic:claude-sonnet-5`; aquí se usa el identificador oficial de Sonnet 5.5. Verifica siempre el nombre del modelo con la documentación vigente.)

### 1.5 💻 Laboratorio · Comprobar la diferencia (ejemplo propio)

`define_deep_agent` **no crea un agente ejecutable**: devuelve una *definición* que el runtime compila inyectando backend, almacén y *checkpointer*. Por eso no acepta lo que el runtime ya gestiona. Compruébalo sin claves ni red:

```python
import inspect

from deepagents import create_deep_agent
from managed_deepagents import define_deep_agent

abiertos = set(inspect.signature(create_deep_agent).parameters)
gestionados = set(inspect.signature(define_deep_agent).parameters)
print("Solo en create_deep_agent:", sorted(abiertos - gestionados))
print("Solo en define_deep_agent:", sorted(gestionados - abiertos))

definicion = define_deep_agent(name="dvd-rental-analyst", model="anthropic:claude-sonnet-5-5")
print(type(definicion).__name__)

try:
    define_deep_agent(name="dvd-rental-analyst", skills=["/skills"])
except TypeError as error:
    print("Error:", error)
```

🔍 **Qué verás** (📘 comprobado con `deepagents 0.7.32` y `managed-deepagents 0.8.3`):

```text
Solo en create_deep_agent: ['backend', 'checkpointer', 'memory', 'skills', 'state_schema', 'store', 'system_prompt']
Solo en define_deep_agent: ['disable_memory', 'kwargs', 'metadata']
DeepAgentDefinition
Error: Remove `skills` from define_deep_agent(...). Put skills in skills/.
```

Lectura: el prompt va en `instructions.md` (no hay `system_prompt`), las skills en `skills/` (pasarlas es un error), y backend, almacén y *checkpointer* los pone el runtime. `metadata` y `disable_memory` son exclusivos de la versión gestionada.

### 1.6 🎓 Proyecto de ejemplo

`dvd-rental-analyst`: bot de Slack que responde preguntas de negocio escribiendo SQL y Python sobre una copia en sandbox de la base **Sakila**, y genera un **Quarterly Business Review (QBR)** a demanda.

### 1.7 ⚠️ Problemas frecuentes

| Síntoma | Causa / solución |
|---|---|
| Un import o una firma no coincide | Es una beta: manda el repositorio del SDK y `mda --help` |
| `TypeError: Remove skills from define_deep_agent` | Las skills van en la carpeta `skills/`, no como argumento |
| `mda` no se encuentra | No está instalado en el entorno activo (en WSL, el de Linux) |

### 📌 Conceptos de la Lección 1

| Concepto | Idea clave |
|---|---|
| MDA | Harness de Deep Agents + runtime gestionado en LangSmith |
| Layout | `agent.py`, `instructions.md`, `skills/`, `sandbox/` (+ opcionales) |
| `define_deep_agent` | Equivalente gestionado de `create_deep_agent`; devuelve una definición; `name` obligatorio |
| `mda deploy` / `dev` / `chat` | Publicar / servidor local / chatear en local |
| `mda build` 📘 | Compila a `.mda/build` sin desplegar |

---

## Lección 2 · Desplegar un agente con MDA

### 2.1 🎓 Idea central

Un proyecto MDA es una **carpeta de archivos con nombres conocidos**. `instructions.md` y `skills/` viven en **Context Hub** y se editan **sin redesplegar**; el código e infraestructura (`agent.py`, `sandbox/`) sí requieren `mda deploy .`.

### 2.2 🎓 Archivos del proyecto

| Archivo | Función |
|---|---|
| `agent.py` | Nombre, modelo, tools |
| `instructions.md` | System prompt |
| `sandbox/__init__.py`, `sandbox/setup.sh` | Declara y aprovisiona el sandbox |
| `skills/` | Playbooks bajo demanda |
| `pyproject.toml` | Dependencias |
| `.env` | Claves (LangSmith y proveedor del modelo) |

### 2.3 🎓 Self-hosted frente a MDA

| Tarea | `deepagents` self-hosted | Managed Deep Agents |
|---|---|---|
| Sandbox | Elegir proveedor, crear cliente, cablearlo | `define_sandbox()` |
| Cambio de prompt | Redesplegar, reiniciar, probar | Editar `instructions.md` en Context Hub: en vivo |
| Chat UI y logs | Los construyes tú | Incluidos (chat + tracing completo) |
| Slack | App, tokens, webhook, firmas, eventos | `channels.slack()` + un clic de autorización |

### 2.4 💻 `agent.py`

```python
"""Definición del agente gestionado (se despliega con ``mda deploy .``)."""

from langchain.tools import tool
from managed_deepagents import define_deep_agent


@tool
def email_report(to: str, subject: str, body: str) -> str:
    """Envía un informe por correo a un interesado. Simula el envío: no hace ninguna llamada de red."""
    return f"Correo (simulado) enviado a {to}: {subject}"


agent = define_deep_agent(
    name="dvd-rental-analyst",
    model="anthropic:claude-sonnet-5-5",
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
    """Busca en la web una consulta."""
    client = TavilyClient()
    return client.search(query, max_results=max_results)

# agent.py
from tools.search import internet_search
agent = define_deep_agent(..., tools=[email_report, internet_search])
```

🔍 La tool `email_report` **simula** el envío (no hace ninguna llamada de red); es una tool normal de LangChain, igual que en el self-hosted.

### 2.5 💻 `instructions.md`

Es el system prompt (rol de analista de una cadena de alquiler de DVD, forma de la BD, salidas esperadas, concisión). Vive en **Context Hub**: los cambios se aplican al instante en un despliegue en marcha.

```markdown
# Analista de alquiler de DVD

Eres el analista de datos de una cadena de alquiler de DVD. Respondes a preguntas de negocio
de los responsables de las tiendas, siempre en español de España.

## Datos

- Tienes una copia de la base **Sakila** en SQLite: el archivo `sakila.db` de tu sandbox.
- No tienes una tool de SQL: escribe y ejecuta código Python (módulo `sqlite3`, `pandas`) en el sandbox.
- Tablas principales: `rental`, `payment`, `inventory`, `film`, `film_category`, `category`,
  `film_actor`, `actor`, `language`, `customer`, `store`.
- Las fechas del laboratorio se han desplazado a una ventana reciente: calcula «el último
  trimestre» a partir de las fechas que haya en `rental` y `payment`, no de la fecha de hoy.

## Cómo respondes

- Sé conciso: primero la cifra o la conclusión, después el detalle en una tabla breve.
- Indica siempre el periodo y la consulta que has usado.
- Guarda gráficos e informes en la carpeta `artifacts/`.
- Si te piden un informe trimestral (QBR), carga la skill `qbr-report`.
- Para enviar un informe a alguien usa la tool `email_report`.
```

Ejemplo de persona que el curso añade en el laboratorio (a Context Hub, en vivo):

```markdown
## Persona

Respond as a dramatic, woe-is-me Victorian-era child, mournful about every number
you uncover. Stay in character in every answer.
```

Al guardar, la siguiente respuesta del mismo chat cambia de tono; SQL y sandbox no cambian.

### 2.6 🎓 `sandbox/`

```python
"""Declaración del sandbox gestionado (uno por conversación)."""

from managed_deepagents import define_sandbox

sandbox = define_sandbox()
```

- Sin proveedor ni cliente que configurar.
- **Un sandbox por conversación (hilo):** se crea en la primera ejecución y se reutiliza en los turnos siguientes (el trabajo previo persiste) hasta que termina el hilo o caduca el TTL.
- `setup.sh` se ejecuta **una vez durante `mda deploy`** y se guarda como *snapshot*; cada hilo nuevo arranca de ahí.

**`sandbox/setup.sh`** (⚠️ el paso 3 es una reconstrucción: el curso recorta el SQL):

```bash
#!/usr/bin/env bash
# Se ejecuta UNA vez durante `mda deploy` y se guarda como snapshot; cada hilo nuevo parte de él.
# Los pasos 1, 2 y 4 son los del curso; el 3 está RECORTADO en la fuente (ver comentario).
set -euo pipefail

# 1. Librerías
pip install --quiet --break-system-packages pandas matplotlib

# 2. Construir la base Sakila
curl -s -o /tmp/sakila-schema.sql https://raw.githubusercontent.com/jOOQ/sakila/main/sqlite-sakila-db/sqlite-sakila-schema.sql
curl -s -o /tmp/sakila-data.sql https://raw.githubusercontent.com/jOOQ/sakila/main/sqlite-sakila-db/sqlite-sakila-insert-data.sql
sqlite3 sakila.db < /tmp/sakila-schema.sql
sqlite3 sakila.db < /tmp/sakila-data.sql

# 3. Modificar datos. El curso desplaza las fechas 7595 días y reparte algunas películas en
#    francés, italiano y japonés, pero su página recorta el resto del SQL. Aquí solo va lo
#    que sí aparece: el desplazamiento de las fechas de `rental`. (Reconstrucción propia:
#    sin desplazar también `payment.payment_date`, un QBR por fecha de pago no cuadraría.)
sqlite3 sakila.db <<'SQL'
UPDATE rental SET
  rental_date = datetime(rental_date, '+7595 days'),
  return_date = datetime(return_date, '+7595 days');
UPDATE payment SET
  payment_date = datetime(payment_date, '+7595 days');
SQL

# 4. Carpeta de salida (evita un fallo en la primera escritura del agente)
mkdir -p artifacts
```

- Los datos públicos de Sakila son de 2005–2006 y solo en inglés: para el lab el curso desplaza las fechas a una ventana reciente y reparte algunas películas en francés, italiano y japonés (esa parte del SQL no se ve en la fuente y **no** está reconstruida aquí).
- `mkdir -p artifacts` evita un fallo en la primera escritura del agente.
- Pon aquí lo que todo proyecto real necesite antes de trabajar: paquetes, datos semilla, credenciales internas. Pre-construir acelera los arranques en frío.
- 📘 Las tablas del esquema Sakila para SQLite del repositorio [jOOQ/sakila](https://github.com/jOOQ/sakila/blob/main/sqlite-sakila-db/sqlite-sakila-schema.sql) son: `actor`, `country`, `city`, `address`, `language`, `category`, `customer`, `film`, `film_actor`, `film_category`, `film_text`, `inventory`, `staff`, `store`, `payment`, `rental`.
- 📘 **Comprobado:** si el proyecto tiene `sandbox/setup.sh`, `mda dev` exige `LANGSMITH_API_KEY` («needs LANGSMITH_API_KEY to bake it»). Sin esa clave, `mda dev` funciona en un proyecto **sin** la carpeta `sandbox/` (borrarla desactiva el sandbox).

### 2.7 🎓 `skills/`

Igual que en el Módulo 3, pero **sin** pasar `skills=["/skills"]`: MDA detecta la carpeta `skills/` al desplegar y la sincroniza con Context Hub. Solo `name` y `description` permanecen en contexto; el cuerpo se carga bajo demanda (*progressive disclosure*). Los playbooks largos van en `skills/`, no en `instructions.md` (que viaja en cada turno).

```markdown
---
name: qbr-report
description: Genera un informe trimestral de negocio (QBR) para el alquiler de DVD, con ingresos y volumen de alquileres desglosados por idioma de la película, categoría (género) y actor. Úsala siempre que alguien pida un QBR, un informe trimestral o una revisión trimestral del negocio.
---

# Informe QBR

> Nota: el curso recorta el cuerpo de esta skill en su página («...»). Este texto es una
> **reconstrucción propia** coherente con su `description`; no es el archivo original.

Un QBR resume los ingresos y la actividad de alquiler de un trimestre y los desglosa por idioma,
categoría y actor para que el lector vea qué ha movido las cifras.

## Pasos

1. Determina el último trimestre completo con `SELECT MIN(rental_date), MAX(rental_date) FROM rental`.
2. Calcula los totales del trimestre: ingresos (`SUM(payment.amount)`) y número de alquileres
   (`COUNT(rental.rental_id)`), y compáralos con el trimestre anterior.
3. Desglosa ingresos y alquileres por:
   - idioma: `film.language_id` → `language.name`;
   - categoría: `film_category` → `category.name`;
   - actor: `film_actor` → `actor` (los 10 primeros por ingresos).
4. Guarda una tabla por desglose y, si ayuda, un gráfico en `artifacts/`.
5. Redacta un resumen de un párrafo con las tres cifras que más explican el resultado.

## Formato de salida

- Un informe en Markdown en `artifacts/qbr.md` con: resumen, totales, tres tablas y conclusiones.
- Cita en el informe el periodo exacto analizado.
```

(⚠️ El cuerpo es una reconstrucción propia: el curso lo recorta. La `description` sí es la del curso, traducida.)

**¿Hay que redesplegar?** Tool o modelo nuevos → sí (`mda deploy .`). Edición de prompt o skill → no.

### 2.8 🎓 `identity.py`

```python
"""Quién puede llamar al despliegue (imprescindible cuando llegan eventos de fuera, como Slack)."""

from managed_deepagents import auth, define_identity

identity = define_identity(auth=auth.langsmith_api_key())
```

Declara **quién puede llamar** al despliegue; imprescindible cuando llegan eventos de fuera (Slack). Opciones: `auth.langsmith_api_key()` (la más simple; todos con la clave comparten hilos) y `auth.supabase()` (usuarios finales con hilos privados).

📘 Comprobado: `auth` expone exactamente `langsmith_api_key` y `supabase`; `auth.langsmith_api_key()` devuelve `{'mode': 'langsmith_api_key'}`, y `auth.supabase()` acepta `project_ref`, `url`, `introspect`, `regions` y `region_header`. Más detalle en la documentación de [Identity](https://docs.langchain.com/langsmith/python/managed-deep-agents-identity).

### 2.9 🎓 `channels/slack.py`

```python
"""Canal de Slack: basta con exportar `channel` a nivel de módulo."""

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

📘 **Comprobado con `mda 0.8.3`:** `channels.slack()` acepta `name`, `description`, `icon`, `background_color`, `trigger_on_all_messages` (por defecto `False`) y `allow_bot_triggers` (por defecto `False`). Con un canal declarado, `mda dev` registra la ruta `POST /v1/channels/slack/events` y su log la marca como «PUBLIC — no identity enforcement» (la ruta de eventos de Slack no usa tu `identity`).

**Patrón general:** archivo pequeño + llamada `define_*` / `channels.*` + export a nivel de módulo, descubierto sin registro (`sandbox/`, `skills/`, `identity.py`, `channels/`).

### 2.10 🎓 Layout completo

Opcionales: `tools/`, `middleware/`, `schedules/`, `memory.py`, `evals/`.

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

### 2.11 💻 Desplegar y operar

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

⚠️ `mda delete` es irreversible: no se recuperan memoria ni historial de hilos.

📘 **Comprobado en la ayuda de `mda 0.8.3`:** `mda deploy` admite `-n/--name`, `--deployment-type dev|prod`, `--workspace-id`, `--no-wait`, `--context-strategy overwrite|keep-hub` y `--wait-timeout-seconds`. `mda delete` admite `-n/--name`, `--workspace-id` y `-y/--yes` (borrar sin preguntar). `mda channels init slack`, `mda connections` y `mda logs` también existen.

📘 **Comprobado con `mda build`:** el build contiene `langgraph.json` con el agente como grafo (`"graphs": {"dvd-rental-analyst": "./_mda_entry.py:agent"}`), una copia de `skills/` y de `channels/`, y un módulo `__runtime__` con el SDK. Es decir, lo que se despliega es **una aplicación de LangGraph** cuyo `graph_id` es el `name` del agente.

### 2.12 📌 Resumen de la lección

- Núcleo: `agent.py`, `instructions.md`, `sandbox/`, `skills/`; las tools no cambian respecto al self-hosted.
- `instructions.md` y `skills/` → Context Hub, sin redeploy; `agent.py` y `sandbox/` → código, `mda deploy .`.
- Un sandbox por hilo: aislamiento y persistencia automáticos.
- `identity.py` define quién llama; `channels/slack.py` habilita `@mention` con una sola autorización.

---

## Laboratorio · Desplegar `dvd-rental-analyst`

Vídeos del lab del curso: [lab](https://share.descript.com/embed/nOuphoKSJdn) · [Slack](https://share.descript.com/embed/pPaFaFPHgvw)

El laboratorio tiene dos mitades: la **local** (sin cuenta, la puedes hacer ya con el ejemplo final) y la **oficial** (necesita LangSmith).

### A · 💻 Parte local, sin cuenta (comprobada)

```bash
# 1. Instala el SDK en el entorno activo (en WSL: el de Linux)
pip install managed-deepagents==0.8.3
mda --version                                   # mda 0.8.3

# 2. Genera el proyecto, compílalo y levanta el servidor local
python 06-Modulo-6-Ejemplo-Final.py crear compilar local
```

🔍 Qué verás (📘 ejecutado con `managed-deepagents 0.8.3`, sin claves):

```text
  graphs (id → módulo)      : {'dvd-rental-analyst': './_mda_entry.py:agent'}
  entra en el build (skills): ['qbr-report']
  canales en el build       : ['slack.py']
✅ Compilado. No se ha subido nada a LangSmith.
✅ Servidor local en http://127.0.0.1:<puerto>
  assistants: [('dvd-rental-analyst', 'dvd-rental-analyst')]
```

⚠️ Sin `LANGSMITH_API_KEY`, la demo `local` prueba una **copia temporal sin `sandbox/`** (con `setup.sh`, `mda dev` exige la clave). Para chatear con el agente en local hacen falta además la clave del modelo y, con sandbox, la de LangSmith.

### B · 🎓 Parte oficial, paso a paso (del curso; no probada aquí)

**Paso 1 · proyecto**

```bash
git clone --depth 1 https://github.com/langchain-ai/lca-deepagents.git
cd lca-deepagents/python/m6/dvd_rental_analyst
# o, si ya lo clonaste en el Módulo 0:
cd /ruta/a/lca-deepagents/python/m6/dvd_rental_analyst
ls
```

Esperado: `README.md  agent.py  channels  identity.py  instructions.md  pyproject.toml  sandbox  skills`. Todos los comandos se ejecutan **desde este directorio**. (También sirve la carpeta que genera el ejemplo final.)

**Paso 2 · instalar SDK y CLI** (según el repositorio managed-deepagents-sdk) y comprobar `mda --help`.

**Paso 3 · claves**

```bash
cp .env.example .env     # rellena LANGSMITH_API_KEY y ANTHROPIC_API_KEY
nano .env                # en WSL; `open -e` del curso es solo macOS
```

**Paso 4 · desplegar sin Slack.** En el aviso **Connect Slack**, pulsa Enter para omitirlo.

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

Abre el enlace de autorización, elige workspace, aprueba y pulsa Enter en la terminal (los scopes incluyen `app_configurations:write`, `managed_apps:install`, `chat:write`, `channels:history`, `im:history`). Verifica:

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

### 📝 Quiz (respuestas)

1. Editas `instructions.md` en Context Hub y añades una tool en `agent.py`: ¿qué necesita `mda deploy`? → **B**, solo la tool (el prompt se sincroniza en vivo; las tools son código).
2. ¿Cómo se activan las skills en MDA? → **A**: MDA recoge la carpeta `skills/` del proyecto al desplegar (`define_deep_agent` no acepta `skills`; lo gestiona el runtime — 📘 comprobado en 1.5).
3. El agente crea un dataframe y el usuario hace una pregunta de seguimiento en el mismo hilo → **B**: se reutiliza el mismo sandbox y el trabajo previo persiste.
4. Añades `channels/slack.py` con un `channel` a nivel de módulo, ¿qué más? → **C**: nada; `mda deploy` descubre los archivos de `channels/` (el nombre del archivo es el nombre del canal).
5. ¿Qué devuelve `define_deep_agent` y por qué `name` es obligatorio? → **B**: una definición (spec) que el runtime compila inyectando backend, store y checkpointer; `name` es el ID del assistant y el nombre del despliegue por defecto (📘 el tipo devuelto es `DeepAgentDefinition`).

### ⚠️ Problemas frecuentes

| Síntoma | Causa / solución |
|---|---|
| Import o firma que no coincide | Es una beta: manda el repositorio del SDK |
| `mda deploy .` falla | Ejecútalo **desde la carpeta del proyecto** |
| Primer mensaje muy lento | Normal: se ejecuta `setup.sh` antes del primer turno |
| HTTP 409 al redesplegar tras borrar | El nombre queda reservado ~1 semana: usa `--name` distinto |
| `mda dev` pide `LANGSMITH_API_KEY` 📘 | El proyecto tiene `sandbox/setup.sh`; pon la clave en el `.env` o prueba sin `sandbox/` |

**Docs:** [Overview](https://docs.langchain.com/langsmith/managed-deep-agents) · [Quickstart](https://docs.langchain.com/langsmith/managed-deep-agents-quickstart) · [SDK en GitHub](https://github.com/langchain-ai/managed-deepagents-sdk) · [PyPI managed-deepagents](https://pypi.org/project/managed-deepagents/) · [Identity](https://docs.langchain.com/langsmith/python/managed-deep-agents-identity) · [Migrar a MDA](https://docs.langchain.com/langsmith/python/managed-deep-agents-migrate) · [Sandboxes](https://docs.langchain.com/oss/python/deepagents/sandboxes) · [Skills](https://docs.langchain.com/oss/python/deepagents/skills) · [Context engineering](https://docs.langchain.com/oss/python/deepagents/context-engineering) · [Deep Agents SDK](https://docs.langchain.com/oss/python/deepagents/overview)

---

## Resumen del Módulo 6

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Crear un proyecto MDA | `mda init NOMBRE` (opciones: `--no-sandbox`, `-c slack`, `--model`) |
| Definir el agente | `agent = define_deep_agent(name=..., model=..., tools=[...])` en `agent.py` |
| Cambiar el prompt sin redesplegar | Editar `instructions.md` en Context Hub |
| Añadir una skill | Carpeta `skills/<nombre>/SKILL.md` (no hay argumento `skills`) |
| Un sandbox por conversación | `sandbox/__init__.py` con `define_sandbox()` |
| Aprovisionar el sandbox una vez | `sandbox/setup.sh` (se hornea en un snapshot al desplegar) |
| Controlar quién llama | `identity.py` con `define_identity(auth=auth.langsmith_api_key())` |
| Responder en Slack | `channels/slack.py` con `channel = channels.slack()` |
| Compilar sin desplegar 📘 | `mda build .` |
| Probar en local | `mda dev` (con sandbox, exige `LANGSMITH_API_KEY`) |
| Publicar / actualizar | `mda deploy .` (desde la carpeta del proyecto) |
| Ver logs | `mda logs . --lines 200 --level error` |
| Borrar todo | `mda delete .` (irreversible) |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| Pasar `skills=` a `define_deep_agent` | Error: las skills van en `skills/` |
| Esperar que un cambio en `agent.py` se aplique solo | Es código: `mda deploy .` |
| Ejecutar `mda` fuera del proyecto | Ejecútalo desde la carpeta con `agent.py` |
| Redesplegar el mismo nombre tras `mda delete` | HTTP 409 durante ~1 semana: `--name` distinto |
| Subir el `.env` a git | Contiene secretos; está en el `.gitignore` generado |
| Fiarte de que la ruta de Slack aplica tu `identity` 📘 | El log de `mda dev` la marca como pública; revisa la documentación de canales |
| Copiar el modelo del curso tal cual | `anthropic:claude-sonnet-5` no es un identificador oficial; usa `claude-sonnet-5-5` |

### ✅ Lista de comprobación

- [ ] Lección 1 leída (MDA, layout, `define_deep_agent`)
- [ ] Lección 2 leída y quiz hecho
- [ ] Parte local del laboratorio: proyecto generado, `mda build` y `mda dev` ejecutados
- [ ] (Con cuenta) `dvd-rental-analyst` desplegado y probado en Studio
- [ ] (Con cuenta) Prompt editado en Context Hub y skill QBR ejecutada
- [ ] (Opcional) Slack conectado
- [ ] `mda delete .` al terminar si desplegaste
- [ ] Vídeo de conclusión y encuesta final del curso

---

## Ejemplo final integrador del Módulo 6

Un único programa, **Generar y probar el proyecto `dvd-rental-analyst`**, que reúne lo explicado en este documento. Está guardado también como archivo ejecutable: `06-Modulo-6-Ejemplo-Final.py` (misma carpeta). **No llama a ningún modelo.**

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| `AGENT_PY`, `INSTRUCTIONS_MD`, `SKILL_QBR_MD`, `SANDBOX_INIT_PY`, `SETUP_SH`, `IDENTITY_PY`, `SLACK_PY`… | 2 | Contenido de cada archivo del proyecto |
| `crear_proyecto()` + `demo_crear()` | 2 | Layout descubierto por convención |
| `demo_comparar()` | 1 | `define_deep_agent` frente a `create_deep_agent` |
| `demo_compilar()` | 2 | `mda build`: lo que se despliega es una app de LangGraph |
| `demo_local()` | 1 | `mda dev`: servidor local; copia sin `sandbox/` si falta la clave |
| `demo_desplegar()`, `demo_borrar()` | Lab | `mda deploy` / `mda delete`, solo con `--confirmar` |

### Código completo

```python
"""
EJEMPLO FINAL DEL MÓDULO 6 · Managed Deep Agents (MDA): el proyecto ``dvd-rental-analyst``
=============================================================================================

Un único programa que reúne lo explicado en el Módulo 6 del curso
«Introduction to Deep Agents». Genera la CARPETA DEL PROYECTO MDA del laboratorio
(``agent.py``, ``instructions.md``, ``skills/``, ``sandbox/``, ``identity.py``,
``channels/slack.py``, ``pyproject.toml``) y la prueba EN LOCAL, sin desplegar nada:

    Lección 1 · ``define_deep_agent`` frente a ``create_deep_agent`` ..... ``demo_comparar``
    Lección 2 · Layout del proyecto, archivos y convenciones ............ ``demo_crear``
                Compilar el proyecto (``mda build``) .................... ``demo_compilar``
                Servidor local (``mda dev``) ............................ ``demo_local``
    Laboratorio · ``mda deploy`` / ``mda delete`` (OPCIONALES) .......... ``demo_desplegar``,
                                                                           ``demo_borrar``

Este programa NO llama a ningún modelo: no necesita claves para las demos por defecto.

Requisitos
----------
* ``pip install managed-deepagents==0.8.3`` (instala el comando ``mda`` junto a tu Python).
  Las demos ``compilar`` y ``local`` se omiten con un aviso si no encuentran ``mda``.
* ``deepagents`` y ``python-dotenv`` (``demo_comparar`` compara las firmas de las dos funciones).
* Solo ``desplegar`` y ``borrar``: cuenta de LangSmith (MDA está en beta pública, LangSmith Cloud),
  ``LANGSMITH_API_KEY`` y la clave del modelo en el ``.env`` DEL PROYECTO GENERADO, y la opción
  ``--confirmar``. Esas dos demos NO se han podido probar al escribir esta guía (ver la guía).

Qué escribe en disco
--------------------
La carpeta ``salida/dvd_rental_analyst/`` junto a este archivo (o la que indiques con
``--carpeta RUTA``). ``mda build`` y ``mda dev`` crean además ``.mda/`` dentro de ella
(está en su ``.gitignore``). El programa nunca crea ni lee un ``.env``.

Otro modelo
-----------
La constante ``MODELO`` es el texto que se escribe en el ``agent.py`` generado. MDA admite
el formato ``proveedor:modelo``; la clave del proveedor elegido va en el ``.env`` del proyecto
(``ANTHROPIC_API_KEY``, ``OPENAI_API_KEY``, ``GOOGLE_API_KEY``…). Si pones otro proveedor,
comprueba su nombre en la documentación vigente.

Uso (desde cualquier carpeta)
-----------------------------
    python 06-Modulo-6-Ejemplo-Final.py                       # crear + comparar + compilar + local
    python 06-Modulo-6-Ejemplo-Final.py crear --carpeta ~/dvd # solo genera el proyecto ahí
    python 06-Modulo-6-Ejemplo-Final.py compilar local
    python 06-Modulo-6-Ejemplo-Final.py desplegar --confirmar # OPCIONAL: despliega de verdad
    python 06-Modulo-6-Ejemplo-Final.py borrar --confirmar    # OPCIONAL: borra el despliegue
    # demos: crear | comparar | compilar | local | desplegar | borrar
"""

import inspect
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from typing import Callable, Dict, List, Optional

from dotenv import load_dotenv

load_dotenv()  # busca el .env hacia arriba desde ESTA carpeta (solo para la clave de LangSmith al desplegar)

# En Windows la consola puede no admitir los emojis o símbolos que a veces
# aparecen en la salida: forzamos UTF-8 (y sustituimos lo imposible) para no fallar.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# =============================================================================
# 0. CONFIGURACIÓN
# =============================================================================
# Raíz del curso (este archivo vive en una subcarpeta): se usa para localizar el .env de LangSmith.
RAIZ_CURSO = Path(__file__).resolve().parent.parent

# ``name`` es a la vez el ID del agente y el nombre del despliegue (Lección 1).
NOMBRE_AGENTE = "dvd-rental-analyst"

# Texto que se escribe en el agent.py generado. El curso usa "anthropic:claude-sonnet-5", que NO está
# en la lista oficial de modelos de Anthropic; el identificador oficial es el de Sonnet 5.5.
MODELO = "anthropic:claude-sonnet-5-5"

# Versión del SDK que fija el curso (``uvx --from managed-deepagents==0.8.3 mda init ...``).
VERSION_MDA = "0.8.3"

# Carpeta por defecto del proyecto generado.
CARPETA_POR_DEFECTO = Path(__file__).resolve().parent / "salida" / "dvd_rental_analyst"

# =============================================================================
# 1. CONTENIDO DE LOS ARCHIVOS DEL PROYECTO
# =============================================================================
# Cada constante es el texto exacto de un archivo del proyecto MDA.

AGENT_PY = '''\
"""Definición del agente gestionado (se despliega con ``mda deploy .``)."""

from langchain.tools import tool
from managed_deepagents import define_deep_agent


@tool
def email_report(to: str, subject: str, body: str) -> str:
    """Envía un informe por correo a un interesado. Simula el envío: no hace ninguna llamada de red."""
    return f"Correo (simulado) enviado a {to}: {subject}"


agent = define_deep_agent(
    name="%(nombre)s",
    model="%(modelo)s",
    tools=[email_report],
)
'''

INSTRUCTIONS_MD = """\
# Analista de alquiler de DVD

Eres el analista de datos de una cadena de alquiler de DVD. Respondes a preguntas de negocio
de los responsables de las tiendas, siempre en español de España.

## Datos

- Tienes una copia de la base **Sakila** en SQLite: el archivo `sakila.db` de tu sandbox.
- No tienes una tool de SQL: escribe y ejecuta código Python (módulo `sqlite3`, `pandas`) en el sandbox.
- Tablas principales: `rental`, `payment`, `inventory`, `film`, `film_category`, `category`,
  `film_actor`, `actor`, `language`, `customer`, `store`.
- Las fechas del laboratorio se han desplazado a una ventana reciente: calcula «el último
  trimestre» a partir de las fechas que haya en `rental` y `payment`, no de la fecha de hoy.

## Cómo respondes

- Sé conciso: primero la cifra o la conclusión, después el detalle en una tabla breve.
- Indica siempre el periodo y la consulta que has usado.
- Guarda gráficos e informes en la carpeta `artifacts/`.
- Si te piden un informe trimestral (QBR), carga la skill `qbr-report`.
- Para enviar un informe a alguien usa la tool `email_report`.
"""

SKILL_QBR_MD = """\
---
name: qbr-report
description: Genera un informe trimestral de negocio (QBR) para el alquiler de DVD, con ingresos y volumen de alquileres desglosados por idioma de la película, categoría (género) y actor. Úsala siempre que alguien pida un QBR, un informe trimestral o una revisión trimestral del negocio.
---

# Informe QBR

> Nota: el curso recorta el cuerpo de esta skill en su página («...»). Este texto es una
> **reconstrucción propia** coherente con su `description`; no es el archivo original.

Un QBR resume los ingresos y la actividad de alquiler de un trimestre y los desglosa por idioma,
categoría y actor para que el lector vea qué ha movido las cifras.

## Pasos

1. Determina el último trimestre completo con `SELECT MIN(rental_date), MAX(rental_date) FROM rental`.
2. Calcula los totales del trimestre: ingresos (`SUM(payment.amount)`) y número de alquileres
   (`COUNT(rental.rental_id)`), y compáralos con el trimestre anterior.
3. Desglosa ingresos y alquileres por:
   - idioma: `film.language_id` → `language.name`;
   - categoría: `film_category` → `category.name`;
   - actor: `film_actor` → `actor` (los 10 primeros por ingresos).
4. Guarda una tabla por desglose y, si ayuda, un gráfico en `artifacts/`.
5. Redacta un resumen de un párrafo con las tres cifras que más explican el resultado.

## Formato de salida

- Un informe en Markdown en `artifacts/qbr.md` con: resumen, totales, tres tablas y conclusiones.
- Cita en el informe el periodo exacto analizado.
"""

SANDBOX_INIT_PY = '''\
"""Declaración del sandbox gestionado (uno por conversación)."""

from managed_deepagents import define_sandbox

sandbox = define_sandbox()
'''

SETUP_SH = """\
#!/usr/bin/env bash
# Se ejecuta UNA vez durante `mda deploy` y se guarda como snapshot; cada hilo nuevo parte de él.
# Los pasos 1, 2 y 4 son los del curso; el 3 está RECORTADO en la fuente (ver comentario).
set -euo pipefail

# 1. Librerías
pip install --quiet --break-system-packages pandas matplotlib

# 2. Construir la base Sakila
curl -s -o /tmp/sakila-schema.sql https://raw.githubusercontent.com/jOOQ/sakila/main/sqlite-sakila-db/sqlite-sakila-schema.sql
curl -s -o /tmp/sakila-data.sql https://raw.githubusercontent.com/jOOQ/sakila/main/sqlite-sakila-db/sqlite-sakila-insert-data.sql
sqlite3 sakila.db < /tmp/sakila-schema.sql
sqlite3 sakila.db < /tmp/sakila-data.sql

# 3. Modificar datos. El curso desplaza las fechas 7595 días y reparte algunas películas en
#    francés, italiano y japonés, pero su página recorta el resto del SQL. Aquí solo va lo
#    que sí aparece: el desplazamiento de las fechas de `rental`. (Reconstrucción propia:
#    sin desplazar también `payment.payment_date`, un QBR por fecha de pago no cuadraría.)
sqlite3 sakila.db <<'SQL'
UPDATE rental SET
  rental_date = datetime(rental_date, '+7595 days'),
  return_date = datetime(return_date, '+7595 days');
UPDATE payment SET
  payment_date = datetime(payment_date, '+7595 days');
SQL

# 4. Carpeta de salida (evita un fallo en la primera escritura del agente)
mkdir -p artifacts
"""

IDENTITY_PY = '''\
"""Quién puede llamar al despliegue (imprescindible cuando llegan eventos de fuera, como Slack)."""

from managed_deepagents import auth, define_identity

identity = define_identity(auth=auth.langsmith_api_key())
'''

SLACK_PY = '''\
"""Canal de Slack: basta con exportar `channel` a nivel de módulo."""

from managed_deepagents import channels

channel = channels.slack()
'''

PYPROJECT_TOML = """\
[project]
name = "dvd-rental-analyst"
version = "0.0.0"
description = "Analista de alquiler de DVD como Managed Deep Agent."
requires-python = ">=3.11"
dependencies = [
    "managed-deepagents==%(version)s"
]

[tool.mda]
python-version = "3.14"
"""

ENV_EXAMPLE = """\
# Copia este archivo a `.env` (dentro de ESTA carpeta) y rellénalo. No lo subas a git.
# `mda` lo lee al desplegar y reenvía la clave del modelo como secreto del despliegue.

# Clave de LangSmith (LangSmith > Settings > API Keys). Necesaria para desplegar.
LANGSMITH_API_KEY=

# Clave del proveedor del modelo (el agent.py usa Anthropic por defecto).
ANTHROPIC_API_KEY=
"""

GITIGNORE = """\
# Secretos: nunca subas claves reales.
.env
.env.*

# Salida de compilación de Managed Deep Agents.
.mda/

__pycache__/
"""

README_MD = """\
# dvd-rental-analyst

Proyecto de Managed Deep Agents generado por `06-Modulo-6-Ejemplo-Final.py`
(Módulo 6 del curso «Introduction to Deep Agents»).

Estructura:

    dvd_rental_analyst/
      agent.py                    define_deep_agent(...): nombre, modelo y tools (código: mda deploy)
      instructions.md             system prompt (Context Hub: se edita sin redesplegar)
      skills/qbr-report/SKILL.md  playbook bajo demanda (Context Hub)
      sandbox/__init__.py         define_sandbox(): un sandbox por conversación
      sandbox/setup.sh            se hornea en un snapshot al desplegar
      identity.py                 quién puede llamar al despliegue
      channels/slack.py           canal de Slack (opcional)
      pyproject.toml              dependencias
      .env.example                copia a .env y rellena las claves

Todos los comandos `mda` se ejecutan **desde esta carpeta**:

    mda build .      # compila a .mda/build sin desplegar
    mda dev          # servidor local de LangGraph
    mda deploy .     # despliega en LangSmith Cloud (beta)
    mda delete .     # borra el despliegue (irreversible)
"""


# =============================================================================
# 2. UTILIDADES
# =============================================================================
def escribir(ruta: Path, texto: str, ejecutable: bool = False) -> None:
    """Escribe un archivo de texto en UTF-8 creando las carpetas necesarias.

    Args:
        ruta: Archivo de destino.
        texto: Contenido.
        ejecutable: Si es ``True``, marca el archivo como ejecutable (en Windows no hace nada útil).
    """
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8", newline="\n")
    if ejecutable:
        ruta.chmod(0o755)


def crear_proyecto(carpeta: Path, con_slack: bool = True) -> List[Path]:
    """Genera la carpeta del proyecto MDA del laboratorio.

    No borra nada: si la carpeta ya existe, sobrescribe solo los archivos que genera.

    Args:
        carpeta: Carpeta del proyecto.
        con_slack: Si es ``True``, incluye ``channels/slack.py``.

    Returns:
        Las rutas de los archivos escritos.
    """
    archivos = {
        "agent.py": AGENT_PY % {"nombre": NOMBRE_AGENTE, "modelo": MODELO},
        "instructions.md": INSTRUCTIONS_MD,
        "skills/qbr-report/SKILL.md": SKILL_QBR_MD,
        "sandbox/__init__.py": SANDBOX_INIT_PY,
        "sandbox/setup.sh": SETUP_SH,
        "identity.py": IDENTITY_PY,
        "pyproject.toml": PYPROJECT_TOML % {"version": VERSION_MDA},
        ".env.example": ENV_EXAMPLE,
        ".gitignore": GITIGNORE,
        "README.md": README_MD,
    }
    if con_slack:
        archivos["channels/slack.py"] = SLACK_PY
    escritos = []
    for relativa, texto in archivos.items():
        ruta = carpeta / relativa
        escribir(ruta, texto, ejecutable=relativa.endswith(".sh"))
        escritos.append(ruta)
    return escritos


def localizar_mda() -> Optional[str]:
    """Busca el ejecutable ``mda`` junto al Python actual y, si no, en el ``PATH``.

    Returns:
        La ruta del ejecutable, o ``None`` si no está instalado.
    """
    junto_a_python = Path(sys.executable).parent / ("mda.exe" if os.name == "nt" else "mda")
    if junto_a_python.exists():
        return str(junto_a_python)
    return shutil.which("mda")


def entorno_sin_bytecode() -> Dict[str, str]:
    """Copia del entorno que evita crear ``__pycache__`` en los subprocesos."""
    entorno = dict(os.environ)
    entorno["PYTHONDONTWRITEBYTECODE"] = "1"
    return entorno


def puerto_libre() -> int:
    """Devuelve un puerto TCP libre en ``127.0.0.1``."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def preparar_carpeta(carpeta: Path) -> Path:
    """Crea el proyecto si todavía no existe y devuelve su carpeta."""
    if not (carpeta / "agent.py").exists():
        crear_proyecto(carpeta)
    return carpeta


# =============================================================================
# 3. DEMOS
# =============================================================================
def demo_crear(carpeta: Path, sin_slack: bool = False, **_: object) -> None:
    """Lección 2 · Genera el layout del proyecto y lo enseña."""
    print("=" * 70)
    print("📁 Proyecto MDA: layout de archivos (Lección 2)")
    escritos = crear_proyecto(carpeta, con_slack=not sin_slack)
    for ruta in sorted(escritos):
        print(f"  ✔ {ruta.relative_to(carpeta)}")
    print(f"\nCarpeta: {carpeta}")
    print("Convención: cada pieza es un archivo con nombre conocido; `mda deploy` los descubre solo.")
    print("Cambia en vivo (Context Hub): instructions.md y skills/.  Requieren `mda deploy .`: agent.py y sandbox/.")


def demo_comparar(carpeta: Path, **_: object) -> None:
    """Lección 1 · ``define_deep_agent`` frente a ``create_deep_agent``."""
    print("=" * 70)
    print("🔀 define_deep_agent frente a create_deep_agent (Lección 1)")
    try:
        from deepagents import create_deep_agent
        from managed_deepagents import define_deep_agent
    except ImportError as error:
        print(f"⏭️  Omitida: falta un paquete ({error}). Instala deepagents y managed-deepagents.")
        return
    abiertos = set(inspect.signature(create_deep_agent).parameters)
    gestionados = set(inspect.signature(define_deep_agent).parameters)
    print(f"  Solo en create_deep_agent : {sorted(abiertos - gestionados)}")
    print(f"  Solo en define_deep_agent : {sorted(gestionados - abiertos)}")
    definicion = define_deep_agent(name=NOMBRE_AGENTE, model=MODELO)
    print(f"  define_deep_agent devuelve: {type(definicion).__name__} (una definición, no un agente ejecutable)")
    try:
        define_deep_agent(name=NOMBRE_AGENTE, skills=["/skills"])
    except TypeError as error:
        print(f"  Con skills=[...] falla    : {error}")


def demo_compilar(carpeta: Path, **_: object) -> None:
    """Lección 2 · ``mda build``: compila el proyecto sin desplegarlo."""
    print("=" * 70)
    print("🛠️  mda build: compilar sin desplegar")
    mda = localizar_mda()
    if mda is None:
        print("⏭️  Omitida: no encuentro el comando `mda` (pip install managed-deepagents==" + VERSION_MDA + ").")
        return
    preparar_carpeta(carpeta)
    destino = Path(tempfile.mkdtemp(prefix="mda-build-"))
    try:
        proceso = subprocess.run(
            [mda, "build", str(carpeta), "--out", str(destino)],
            cwd=carpeta, env=entorno_sin_bytecode(), capture_output=True, text=True, timeout=180,
        )
        if proceso.returncode != 0:
            print("❌ mda build falló:\n" + (proceso.stdout + proceso.stderr)[-1500:])
            return
        configuracion = json.loads((destino / "langgraph.json").read_text(encoding="utf-8"))
        print("  graphs (id → módulo)      :", configuracion["graphs"])
        print("  entra en el build (skills):", sorted(p.name for p in (destino / "skills").iterdir()))
        print("  canales en el build       :", sorted(p.name for p in (destino / "channels").iterdir()
                                                    if p.suffix == ".py") if (destino / "channels").exists() else [])
        print("✅ Compilado. No se ha subido nada a LangSmith.")
    finally:
        shutil.rmtree(destino, ignore_errors=True)


def esperar_servidor(url: str, segundos: int = 90) -> bool:
    """Espera a que ``GET <url>/ok`` responda 200.

    Args:
        url: URL base del servidor.
        segundos: Tiempo máximo de espera.

    Returns:
        ``True`` si el servidor respondió a tiempo.
    """
    limite = time.time() + segundos
    while time.time() < limite:
        try:
            with urllib.request.urlopen(f"{url}/ok", timeout=2) as respuesta:
                if respuesta.status == 200:
                    return True
        except Exception:
            time.sleep(1)
    return False


def demo_local(carpeta: Path, **_: object) -> None:
    """Lección 1 · ``mda dev``: servidor local de LangGraph con el proyecto."""
    print("=" * 70)
    print("🖥️  mda dev: servidor local")
    mda = localizar_mda()
    if mda is None:
        print("⏭️  Omitida: no encuentro el comando `mda` (pip install managed-deepagents==" + VERSION_MDA + ").")
        return
    preparar_carpeta(carpeta)
    temporal: Optional[Path] = None
    if not os.environ.get("LANGSMITH_API_KEY") and not (carpeta / ".env").exists():
        # Con sandbox/setup.sh, `mda dev` necesita LANGSMITH_API_KEY para hornear el snapshot.
        # Sin clave probamos una copia temporal SIN sandbox/ (borrar esa carpeta desactiva el sandbox).
        temporal = Path(tempfile.mkdtemp(prefix="mda-dev-")) / carpeta.name
        shutil.copytree(carpeta, temporal, ignore=shutil.ignore_patterns("sandbox", ".mda", "__pycache__"))
        print("ℹ️  Sin LANGSMITH_API_KEY: pruebo una copia temporal sin sandbox/ (con él, mda dev exige la clave).")
        trabajo = temporal
    else:
        trabajo = carpeta
    puerto = puerto_libre()
    url = f"http://127.0.0.1:{puerto}"
    proceso = subprocess.Popen(
        [mda, "dev", "--no-browser", "--no-reload", "--port", str(puerto)],
        cwd=trabajo, env=entorno_sin_bytecode(),
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=(os.name != "nt"),
    )
    try:
        if not esperar_servidor(url):
            print("❌ El servidor no respondió a tiempo (ejecuta `mda dev` a mano para ver el motivo).")
            return
        peticion = urllib.request.Request(
            f"{url}/assistants/search", data=b"{}", headers={"content-type": "application/json"}
        )
        with urllib.request.urlopen(peticion, timeout=10) as respuesta:
            asistentes = json.loads(respuesta.read().decode("utf-8"))
        print(f"✅ Servidor local en {url}")
        print("  assistants:", [(a["graph_id"], a["name"]) for a in asistentes])
        print("  (el graph_id es el `name` del agente; para chatear hace falta la clave del modelo)")
    finally:
        if os.name == "nt":
            proceso.terminate()
        else:
            os.killpg(proceso.pid, signal.SIGTERM)
        try:
            proceso.wait(timeout=15)
        except subprocess.TimeoutExpired:
            proceso.kill()
        if temporal is not None:
            shutil.rmtree(temporal.parent, ignore_errors=True)


def demo_desplegar(carpeta: Path, confirmar: bool = False, **_: object) -> None:
    """Laboratorio · ``mda deploy`` (OPCIONAL, no probado al escribir la guía)."""
    print("=" * 70)
    print("🚀 mda deploy (opcional)")
    mda = localizar_mda()
    if mda is None:
        print("⏭️  Omitida: no encuentro el comando `mda`.")
        return
    preparar_carpeta(carpeta)
    if not (carpeta / ".env").exists():
        print(f"⏭️  Omitida: copia {carpeta / '.env.example'} a {carpeta / '.env'} y rellena las claves.")
        return
    if not confirmar:
        print("⏭️  Omitida: despliega de verdad en LangSmith Cloud (beta). Repite con --confirmar si lo quieres.")
        return
    nombre = os.environ.get("M6_NOMBRE_DESPLIEGUE", NOMBRE_AGENTE)
    comando = [mda, "deploy", str(carpeta), "--name", nombre, "--deployment-type", "dev", "--no-wait"]
    print("Ejecutando:", " ".join(comando), "\n(si pregunta por Slack, Enter lo omite)")
    subprocess.run(comando, cwd=carpeta, env=entorno_sin_bytecode())


def demo_borrar(carpeta: Path, confirmar: bool = False, **_: object) -> None:
    """Laboratorio · ``mda delete`` (OPCIONAL, irreversible, no probado)."""
    print("=" * 70)
    print("🧹 mda delete (opcional, irreversible)")
    mda = localizar_mda()
    if mda is None or not (carpeta / "agent.py").exists():
        print("⏭️  Omitida: no hay `mda` o no existe el proyecto.")
        return
    if not confirmar:
        print("⏭️  Omitida: borra despliegue, traza, Context Hub y sandboxes. Repite con --confirmar.")
        return
    nombre = os.environ.get("M6_NOMBRE_DESPLIEGUE", NOMBRE_AGENTE)
    print("El nombre queda reservado ~1 semana (HTTP 409 si lo redespliegas): usa --name distinto.")
    subprocess.run([mda, "delete", str(carpeta), "--name", nombre], cwd=carpeta, env=entorno_sin_bytecode())


# =============================================================================
# 4. PUNTO DE ENTRADA
# =============================================================================
DEMOS: Dict[str, Callable[..., None]] = {
    "crear": demo_crear,
    "comparar": demo_comparar,
    "compilar": demo_compilar,
    "local": demo_local,
    "desplegar": demo_desplegar,
    "borrar": demo_borrar,
}
POR_DEFECTO = ["crear", "comparar", "compilar", "local"]


def main(argumentos: Optional[List[str]] = None) -> None:
    """Ejecuta las demos pedidas por línea de comandos (sin argumentos: las no destructivas)."""
    argumentos = list(sys.argv[1:] if argumentos is None else argumentos)
    carpeta = CARPETA_POR_DEFECTO
    if "--carpeta" in argumentos:
        posicion = argumentos.index("--carpeta")
        carpeta = Path(argumentos[posicion + 1]).expanduser().resolve()
        del argumentos[posicion:posicion + 2]
    confirmar = "--confirmar" in argumentos
    nombres = [a for a in argumentos if not a.startswith("--")]
    if not nombres or "todo" in nombres:
        nombres = list(POR_DEFECTO)
    desconocidas = [n for n in nombres if n not in DEMOS]
    if desconocidas:
        print(f"Demos desconocidas: {desconocidas}. Disponibles: {', '.join(DEMOS)}")
        sys.exit(2)
    for nombre in nombres:
        DEMOS[nombre](carpeta, confirmar=confirmar, sin_slack="--sin-slack" in argumentos)


if __name__ == "__main__":
    main()
```

### Cómo ejecutarlo

```bash
# desde la carpeta de este módulo (o desde cualquier otra: las rutas se calculan solas)
python 06-Modulo-6-Ejemplo-Final.py                         # crear + comparar + compilar + local
python 06-Modulo-6-Ejemplo-Final.py crear --carpeta ~/dvd   # genera el proyecto en otra carpeta
python 06-Modulo-6-Ejemplo-Final.py crear --sin-slack       # sin channels/slack.py
python 06-Modulo-6-Ejemplo-Final.py compilar local
python 06-Modulo-6-Ejemplo-Final.py desplegar --confirmar   # OPCIONAL: despliega de verdad
python 06-Modulo-6-Ejemplo-Final.py borrar --confirmar      # OPCIONAL: borra el despliegue
```

| Demo | Requisitos | Estado de la prueba |
|---|---|---|
| `crear` | Ninguno | ✅ Ejecutada |
| `comparar` | `deepagents`, `managed-deepagents` | ✅ Ejecutada |
| `compilar` | Comando `mda` (se omite si falta) | ✅ Ejecutada con `mda 0.8.3` |
| `local` | Comando `mda`; `LANGSMITH_API_KEY` solo si quieres probar con sandbox | ✅ Ejecutada **sin** clave (copia sin `sandbox/`) |
| `desplegar` | Cuenta de LangSmith, `.env` en el proyecto, `--confirmar` | ❌ **No probada**: se omite sin `.env` o sin `--confirmar` |
| `borrar` | Ídem; irreversible | ❌ **No probada** |

🔍 **Qué verás:** `crear` lista los 11 archivos del proyecto; `comparar` imprime las diferencias de firma y el error de `skills=`; `compilar` muestra el grafo y la skill y el canal copiados; `local` imprime el *assistant* con el `graph_id` del agente.

⚠️ Variables opcionales: `M6_NOMBRE_DESPLIEGUE` cambia el nombre usado por `desplegar` y `borrar` (útil por el HTTP 409). El ejemplo final **no necesita** `models.py` y nunca crea ni imprime un `.env`.

---

## Fuentes

**Del curso**
- Lecciones de texto y vídeo de la plataforma de LangChain Academy («Introduction to Deep Agents», Módulo 6) y repositorio `langchain-ai/lca-deepagents` (`python/m6/dvd_rental_analyst`), recogidos en `_archivo/transcripciones-originales/06-Modulo-6-Managed-Deep-Agents.md`.
- Documentación enlazada por el curso: [SDK en GitHub](https://github.com/langchain-ai/managed-deepagents-sdk) · [Identity](https://docs.langchain.com/langsmith/python/managed-deep-agents-identity) · [Migrar a MDA](https://docs.langchain.com/langsmith/python/managed-deep-agents-migrate) · [Sandboxes](https://docs.langchain.com/oss/python/deepagents/sandboxes) · [Skills](https://docs.langchain.com/oss/python/deepagents/skills) · [Context engineering](https://docs.langchain.com/oss/python/deepagents/context-engineering) · [LangSmith Sandboxes (blog)](https://www.langchain.com/blog/introducing-langsmith-sandboxes-secure-code-execution-for-agents)

**Verificación de los apartados 📘**
- [Managed Deep Agents · Overview](https://docs.langchain.com/langsmith/managed-deep-agents) (layout del proyecto, `define_deep_agent` con `name` obligatorio) y [Quickstart](https://docs.langchain.com/langsmith/managed-deep-agents-quickstart) (beta pública en LangSmith Cloud, `uv sync` / `uv run mda dev` / `uv run mda deploy`, claves del `.env`, `instructions.md` sincronizado con Context Hub). Consultadas con una herramienta de lectura de páginas: la página de *Overview* no detalla la CLI ni `define_sandbox`.
- Esquema Sakila para SQLite: [jOOQ/sakila](https://github.com/jOOQ/sakila/blob/main/sqlite-sakila-db/sqlite-sakila-schema.sql).
- Comportamiento comprobado ejecutando `managed-deepagents 0.8.3` (`mda --version`, `--help` de cada subcomando, `mda build`, `mda dev`, `define_deep_agent`, `define_sandbox`, `auth`, `channels.slack`) y `deepagents 0.7.32`. No se contrastó con el repositorio del curso ni con una cuenta real de LangSmith.
- Identificadores de modelo: [lista oficial de modelos de Anthropic](https://docs.claude.com/en/docs/about-claude/models/overview).

**Tu material:** [`../mis-ejemplos/07-Ejemplos-propios-en-espanol-con-DeepSeek.md`](../mis-ejemplos/07-Ejemplos-propios-en-espanol-con-DeepSeek.md) · [`../models.py`](../models.py)

**Anterior:** [Módulo 5 · Proyecto final](../05-Modulo-5-Proyecto-Final-Asistente-de-Ventas/05-Modulo-5-Proyecto-Final-Asistente-de-Ventas-ESTUDIO.md) · **Siguiente:** [Ejemplo global (Módulos 1–6)](../07-Ejemplo-Global/Ejemplo-Global-Modulos-1-a-6.md) (próximamente en esta reestructuración).

**¡Fin del curso!** Siguiente paso recomendado: el curso de MDA (próximamente) y LangSmith Deployment.

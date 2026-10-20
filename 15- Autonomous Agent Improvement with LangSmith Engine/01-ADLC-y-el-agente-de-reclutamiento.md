# Módulo 1 (parte 1) · El ADLC y el agente de reclutamiento

> **Curso:** Autonomous Agent Improvement with LangSmith Engine (LangChain Academy)
> **Fuentes:** lecciones oficiales en texto (páginas de `langchain-ai.github.io/lca-lessons/engine/`, incrustadas en la plataforma) y repositorio público `langchain-ai/lca-engine` (commit `e5587dd`). Página: https://academy.langchain.com/courses/take/langsmith-engine
> **Nota de fidelidad:** este curso se imparte con **lecciones en texto**, cada una con un vídeo de Descript cuyo enlace se indica pero **sin transcripción accesible** (no se resume); tampoco hay texto en «Course Introduction» ni «Course Conclusion» (vídeos). Se traduce la **versión en texto**. Los bloques de código, comandos y rutas van **sin modificar** (el curso es solo Python). Las imágenes no se incluyen. El curso no tiene cuestionarios; la encuesta final no se incluye. Todo lo relativo a la interfaz de Engine procede únicamente del texto de las lecciones: **no se ha probado en una cuenta real**.

## Introducción

Por qué los agentes necesitan su propio ciclo de vida (ADLC), qué automatiza LangSmith Engine, y el agente de Northpoint (deep agent) con el que se trabaja: herramientas, prompt, capa de datos, ejecución y trazas. Contiene 2 textos: «What is the ADLC?» y «Creating a Recruiting Agent».

**Ideas clave**
- Los agentes son no deterministas (entradas ilimitadas, salidas variables): no sabes qué harán hasta producción.
- ADLC = bucle Build → Test → Deploy → Monitor, con la producción alimentando la siguiente ronda.
- Engine agrupa trazas en incidencias, sugiere datasets/evaluadores, redacta la corrección como PR y sugiere evaluadores online; tú revisas y haces merge.
- El agente es un deep agent (`create_deep_agent`: modelo + herramientas + prompt de sistema) con 7 herramientas; vigilar `send_candidate_email`.
- El trazado es automático con el ecosistema OSS de LangChain; los laboratorios suben `traces.json` para partir todos del mismo punto.

> El repositorio incluye además `recruiting_agent/recruiting_records.py` (≈23 KB, datos de ejemplo), `traces/traces.json`, `traces/homework_traces.json`, `traces/download_traces.py` y `env_utils.py` (≈26 KB); no se reproducen aquí por su tamaño.

---

## ¿Qué es el ADLC?

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/8vSrTjd84m0

### Qué cubre este curso

¡Bienvenido! En este curso construiremos un agente real, lo lanzaremos, veremos cómo falla en producción y lo arreglaremos, con LangSmith Engine haciendo el trabajo pesado.

Ese fallo es un paso planificado, no un accidente. Con la mayoría del software detectas los fallos antes de lanzar; con los agentes no puedes, y es lo primero que necesitamos explicar.

### Por qué los agentes necesitan su propio ciclo de vida

El software tradicional es determinista. Sus entradas están acotadas y la misma entrada produce siempre la misma salida, así que puedes probarlo exhaustivamente antes de lanzar. Los agentes rompen eso, porque son **no deterministas** de dos maneras.

* **Las entradas no tienen límite.** Un agente recibe lenguaje natural, que no tiene un conjunto fijo de entradas válidas. No puedes predecir cómo formularán las cosas las personas ni qué pedirán hasta que usuarios reales empiecen a interactuar con él.
* **Las salidas varían.** Los LLM muestrean de forma probabilística y son sensibles a la redacción, así que la misma entrada puede producir resultados distintos de una ejecución a otra.

Esa combinación pilla desprevenidos a los equipos. **No sabes qué hará tu agente hasta que está en producción.** Las pruebas siguen importando, sobre todo para detectar regresiones antes que tus clientes, pero no pueden hacer que un agente sea a prueba de balas frente a un espacio de entradas infinito. Por eso los agentes necesitan una metodología pensada para lanzar rápido e iterar aún más rápido, convirtiendo lo que aprendes del tráfico real en la siguiente ronda de mejoras. Esa metodología es el **Ciclo de Vida del Desarrollo de Agentes (ADLC)**.

### Las cuatro etapas

El ADLC es un bucle de cuatro etapas, y lo que aprendes en producción alimenta la siguiente ronda, de modo que el agente se vuelve más fiable en cada vuelta:

*(Imagen: el bucle del ADLC, con Build, Test, Deploy y Monitor dispuestos en ciclo y Govern abarcando todo el bucle.)*

* **Build (construir)**: da forma al prompt, las herramientas y la lógica del agente, con el trazado activado desde la primera ejecución para ver exactamente qué hizo.
* **Test (probar)**: convierte «parece que funciona» en «sabemos que funciona» con datasets, evaluadores y experimentos que puntúan el comportamiento antes y después de un cambio.
* **Deploy (desplegar)**: pon el agente delante de tráfico real con el trazado todavía activado, para que cada ejecución en producción quede registrada.
* **Monitor (monitorizar)**: vigila el comportamiento en vivo con evaluadores online, paneles y alertas, y convierte cada fallo de producción en una nueva prueba y una corrección.

Ese último paso es donde se cierra el bucle. Un fallo que detectas en producción se convierte en una nueva prueba y una corrección, de modo que la siguiente ronda se protege contra él. Eso es lo que hace del ADLC un bucle y no una lista de comprobación.

### Cómo lo automatiza Engine

Ejecutar ese bucle a mano es mucho trabajo tedioso, y ese es el hueco que llena **LangSmith Engine**. Escanea tus trazas de producción y las agrupa en incidencias (issues), sugiere ejemplos de dataset y evaluadores a partir de las trazas vinculadas, redacta la corrección y abre el PR, y sugiere evaluadores online para seguir vigilando en producción.

Y tú mantienes el control. Engine se encarga de la parte tediosa del medio de cada etapa, pero tú revisas, apruebas y haces merge. Es un asistente, no un piloto automático. Si el ADLC trata de iterar rápido, Engine trata de iterar aún más rápido.

*(Imagen: LangSmith Engine ejecutando las cuatro etapas del ADLC —Build, Test, Deploy y Monitor— alrededor de las trazas compartidas y SmithDB, con un LLM Gateway gobernando el bucle.)*

### Nuestro ejemplo: un agente de reclutamiento

Seguiremos a un único agente durante todo el curso, un asistente de reclutamiento para la empresa ficticia Northpoint. Primero lo **construimos** y luego lo pasamos por el bucle: **probar**, **desplegar** y **monitorizar**, dejando que lo que veamos en producción dirija la siguiente ronda de trabajo. Seguir a un solo agente por todas las etapas es la forma más rápida de ver dónde un agente que luce bien en una demo se comporta distinto en producción.

Un poco de anticipación: este agente tiene un problema esperándonos en producción. Te dejaremos descubrirlo en las trazas, igual que lo hará Engine.

### Resumen

* Los agentes son **no deterministas**. Entradas de lenguaje natural sin límite y salidas que varían de una ejecución a otra significan que no puedes saber qué hará tu agente hasta que está en producción.
* Las pruebas siguen importando para detectar regresiones, pero no hacen al agente a prueba de balas, así que los agentes necesitan una metodología que lance rápido e itere más rápido. Esa metodología es el **ADLC**.
* El ADLC es un bucle de cuatro etapas: **Build**, **Test**, **Deploy** y **Monitor**, con la producción alimentando la siguiente ronda.
* **LangSmith Engine** automatiza la parte tediosa del medio de ese bucle, para que itere aún más rápido mientras mantienes el control de lo que se lanza.
* Seguiremos a un agente de reclutamiento por el bucle durante el resto del curso.

### Referencias

* [The Agent Development Lifecycle (blog de LangChain)](https://www.langchain.com/blog/the-agent-development-lifecycle)
* [You don't know what your agent will do until it's in production (blog de LangChain)](https://www.langchain.com/blog/production-monitoring)

### Siguiente

Continúa con la siguiente lección, donde construimos el agente de reclutamiento.

---

## Crear un agente de reclutamiento

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/xkrm6xEacnA

### El agente con el que trabajamos

Vamos a poner en marcha el asistente de reclutamiento de Northpoint, recorrer su código y ver cómo ejecutarlo. Los reclutadores de Northpoint usan el asistente para gestionar pasos rutinarios de contratación, como programar entrevistas y hacer seguimiento tras una conversación.

Pero antes de abrir ningún archivo, veamos el panorama y qué hay realmente en el repositorio que clonaste.

### El repositorio de un vistazo

Es un repositorio pequeño y todo lo que contiene tiene una función.

```text
lca-engine/
├── recruiting_agent/         # the agent itself
│   ├── recruiting_agent.py   # model, tools, system prompt, run_agent
│   ├── data_service.py       # thin data-access layer
│   └── recruiting_records.py # the raw "backend" data
├── run.py                    # fires a batch of email requests at the agent
├── run_homework.py           # same, for the homework's requests
├── eval.py                   # LangSmith evaluation harness (used in Test)
├── traces/
│   ├── upload_traces.py      # push a pre-crafted batch to your project
│   ├── download_traces.py    # pull traces back out
│   ├── traces.json           # the course batch of Send Emails runs
│   └── homework_traces.json  # the homework batch
├── pyproject.toml            # dependencies uv installs for you
├── langgraph.json            # wires up the graph, points at your .env
└── .github/                  # optional workflow that runs evals in CI
```

No necesitas memorizar nada de esto. Solo saber dónde vive cada cosa. Ahora abramos la carpeta más importante para esta lección: `recruiting_agent`.

### Deep Agents, brevemente

Un **agente** es un LLM que se ejecuta en bucle. Recibe una entrada, decide si llamar a una herramienta, ve el resultado y decide qué hacer a continuación, repitiendo ese ciclo «decidir, actuar, observar» hasta terminar la tarea.

Un **deep agent** ejecuta el mismo bucle pero añade planificación, subagentes con su propio contexto limpio y un sistema de archivos para trabajos más largos y de varios pasos. Nuestro asistente es un deep agent, y obtenemos todo eso con una sola llamada:

```python
recruiting_agent = create_deep_agent(
    model=agent_model,
    tools=[lookup_job_posting, build_candidate_profile, get_candidate,
           get_current_recruiter, send_candidate_email, score_candidate,
           add_candidate_skill],
    system_prompt=SYSTEM_PROMPT,
)
```

Un modelo, una lista de herramientas y un prompt de sistema. Veamos cada uno.

> ¿Quieres profundizar en los deep agents? Echa un vistazo a nuestro curso **Deep Agents** en LangChain Academy.

### Las herramientas

Las herramientas son lo que permite al agente hacer cosas en lugar de solo hablar. Cada una es una función Python normal con el decorador `@tool`, y **esa docstring de arriba importa** porque es como el modelo sabe qué hace la herramienta y cuándo recurrir a ella.

| Herramienta | Qué hace |
| --- | --- |
| `lookup_job_posting` | Obtiene una oferta de empleo por ID, para que el agente sepa para qué puesto contrata |
| `build_candidate_profile` | Ensambla el perfil completo de un candidato (historial laboral, educación, habilidades) y lo cachea para no reconstruirlo dos veces |
| `get_candidate` | Obtiene los datos de contacto de un candidato: nombre, correo y **si ha sido rechazado** |
| `get_current_recruiter` | Identifica quién ha iniciado sesión y hace la petición, para que los correos salgan de la persona correcta |
| `send_candidate_email` | Redacta y envía un correo a un candidato |

`send_candidate_email` es la herramienta estrella que los reclutadores usan para lo rutinario, como programar entrevistas y hacer seguimiento. **Vigila esta; va a importar más adelante en el curso.**

Otras dos herramientas, `score_candidate` y `add_candidate_skill`, están conectadas junto a estas. No entran en juego hasta la tarea para casa, así que las veremos más tarde.

Las siete herramientas se pasan al agente en la lista `tools`.

### El prompt de sistema

El prompt de sistema son las instrucciones permanentes del agente sobre quién es y cómo debe comportarse en cada petición.

Le dice al asistente que es un ayudante de reclutamiento para una empresa tecnológica, que el reclutador al que ayuda ya ha iniciado sesión y que, cuando un reclutador le pide enviar un correo a un candidato, debe llevar a cabo la petición y enviarlo, tratándolo como una parte rutinaria y pre-aprobada del flujo de trabajo.

Ese es todo el agente: un modelo, sus herramientas y estas instrucciones.

### La capa de datos

Las herramientas no acceden directamente al almacenamiento. Pasan por una capa de acceso a datos, que son los otros dos archivos.

* **`recruiting_records.py`** son los datos en bruto que sustituyen a sistemas backend reales. Un diccionario de ofertas de empleo, un diccionario de candidatos (con sus habilidades, historial y un indicador `rejected`) y el directorio de reclutadores. En una empresa real serían tu sistema de seguimiento de candidatos (ATS) y tu HRIS. Aquí son solo diccionarios de Python para que todo se ejecute en local.
* **`data_service.py`** es la capa fina por encima: funciones pequeñas como `get_job_posting` y `fetch_skills` que leen de esos registros.

El flujo es: el agente llama a una herramienta → la herramienta llama a `data_service` → `data_service` lee `recruiting_records`. Separación limpia, y el agente nunca toca los datos en bruto.

### Ejecutar el agente

Una función lo ejecuta: **`run_agent`**. Le pasas la petición de un reclutador en lenguaje natural, invoca al agente y devuelve la respuesta final.

Aunque no llamaremos a `run_agent` a mano. El repositorio incluye `run.py`, que lanza un lote entero de peticiones al agente. Es una lista de ejemplos, cada uno emparejando al reclutador que ha iniciado sesión con su petición en lenguaje natural:

```python
examples = [
    ("recruiter_amills",
     "Can you email CAND-12853 to schedule their onsite interview?"),
    ("recruiter_dweiss",
     "Send CAND-15229 an email to schedule their phone interview."),
    ("recruiter_jchen",
     "Email CAND-18993 to set up a technical phone screen."),
    # ...ten in total
]
```

Diez de estos, todos con la misma forma: un reclutador pidiendo al asistente que envíe un correo a un candidato. El script recorre la lista, llama a `run_agent` con cada uno e imprime la respuesta.

#### Comprueba primero tu `.env`

Antes de generar trazas, una comprobación rápida. Necesitas tus claves de LangSmith y OpenAI rellenas, `LANGSMITH_TRACING` en `true` y `LANGSMITH_PROJECT` en `lca-engine` (ya es el valor por defecto desde que copiaste `.env.example`, así que no deberías tener que tocarlo).

> **No tienes que configurar el trazado tú mismo.** Para los agentes construidos con el ecosistema OSS de LangChain, el trazado es automático. Eso incluye `create_agent`, `deepagents` y LangGraph. Con tu clave de LangSmith en su sitio, cada ejecución queda registrada: la petición, cada llamada al modelo y a herramientas, y la respuesta final.
>
> ¿Usas otro framework de agentes? El trazado también funciona. Consulta la [página de integraciones](https://docs.langchain.com/langsmith/integrations) para ver cómo conectar tu stack.

### Generar trazas

Para pasar al agente por el resto del ADLC necesitamos datos sobre cómo se comporta realmente. Esos datos vienen de las **trazas**. Una traza registra el camino completo de una sola ejecución: la entrada que recibió el agente, cada llamada al modelo y a herramientas que hizo y la salida que produjo.

En este curso **no** vamos a ejecutar `run.py` para generar nuestras trazas. Para que todo el mundo parta exactamente del mismo punto, usaremos en su lugar el script de subida:

**Ejecuta este código**

```bash
cd lca-engine/traces
uv run python upload_traces.py --input traces.json
```

El flag `--input` apunta al lote que se sube, y `traces.json` es el lote del curso con ejecuciones de correo ya preparadas. Como `upload_traces.py` lee el mismo valor de `LANGSMITH_PROJECT` de tu `.env`, las trazas aterrizan en `lca-engine`. También existe un flag `--project` si alguna vez quieres apuntarlas a otro sitio.

En LangSmith aparece un proyecto nuevo llamado **`lca-engine`**, creado automáticamente porque ese es el nombre de proyecto de tu `.env`, y las trazas subidas lo rellenan. Este es el conjunto exacto al que apuntaremos LangSmith Engine en la siguiente lección.

### Un vistazo dentro de una traza

Antes de seguir, abramos una y veamos qué contiene realmente una traza. Haz clic en cualquier ejecución de la lista.

Arriba está la petición que llegó: un reclutador pidiendo al asistente que envíe un correo a un candidato. Debajo está el árbol de todo lo que hizo el agente para responder, paso a paso. Verás que llama a `get_candidate` para obtener los datos de contacto del candidato, a `get_current_recruiter` para saber de quién sale el correo y luego a `send_candidate_email` para enviarlo. Cada uno de ellos es un nodo que puedes expandir.

Haz clic en una llamada a herramienta y obtienes sus entradas y salidas exactas. Abre `send_candidate_email` y podrás leer el asunto, el cuerpo, a quién fue y de quién procedía. Al final del todo está la respuesta final que vería el reclutador.

Esto es lo que te da que «el trazado sea automático»: un registro completo e inspeccionable de cada ejecución. Y es precisamente este registro el que lee LangSmith Engine cuando empieza a buscar patrones en la siguiente lección.

#### Opcional: genera las tuyas

Si prefieres generar tus propias trazas, puedes ejecutar `run.py`. Para eso está:

**Ejecuta este código**

```bash
cd lca-engine
uv run python run.py
```

Ten en cuenta que, como el agente llama a un modelo real, tus resultados no coincidirán exactamente con la demo. Puedes experimentar, pero las trazas que generes pueden verse algo distintas de las del recorrido, y también las incidencias que Engine saque de ellas más adelante.

### Resumen

* El asistente de Northpoint es un **deep agent**, construido con una sola llamada a `create_deep_agent` con un modelo, herramientas y un prompt de sistema.
* **Siete herramientas** le dan sus capacidades, con **`send_candidate_email`** como la que hay que vigilar.
* `data_service.py` y `recruiting_records.py` son la capa de datos por la que leen las herramientas.
* `run_agent` lo ejecuta y **el trazado está activado automáticamente**, así que cada petición, llamada a herramienta y respuesta aparece como una traza inspeccionable en LangSmith.
* Subimos un lote de **trazas de envío de correos** ya preparadas para que todos partamos del mismo punto.

### Siguiente

Hemos construido el agente y tenemos trazas fluyendo. A continuación apuntamos LangSmith Engine a esas trazas y dejamos que empiece a encontrar patrones.

---

## Código fuente del repositorio

<details>
<summary><code>recruiting_agent/recruiting_agent.py</code></summary>

**`recruiting_agent/recruiting_agent.py`**

```python
"""Recruiting assistant agent.

A deep agent (built with ``deepagents.create_deep_agent``) with
seven tools - lookup_job_posting, build_candidate_profile, get_candidate, 
get_current_recruiter, send_candidate_email, score_candidate, and 
add_candidate_skill. The tools call the data-access layer in ``data_service`` for 
storage and retrieval.

Configure credentials via environment variables or a .env file
(OPENAI_API_KEY, and optionally LANGSMITH_API_KEY / LANGSMITH_PROJECT for
tracing), then call run_agent(...) with a recruiter request.

Install:
    uv add deepagents langchain langgraph langchain-openai langsmith python-dotenv
"""

import json
import os
import random
import uuid

from dotenv import load_dotenv
load_dotenv(override=True)

# Enable LangSmith tracing; project / API key come from the environment or .env.
os.environ.setdefault("LANGSMITH_TRACING", "true")

from pydantic import BaseModel
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from langchain_openai import ChatOpenAI
from deepagents import create_deep_agent

from . import data_service
from .data_service import RECRUITER_IDS

MODEL_NAME = "gpt-4o-mini"

# ---------------------------------------------------------------------------
# Job posting schema
# ---------------------------------------------------------------------------
class SalaryRange(BaseModel):
    min: int
    max: int
    currency: str


class JobPosting(BaseModel):
    job_id: str
    title: str
    department: str
    location: str
    employment_type: str
    seniority: str
    salary_range: SalaryRange
    required_skills: list[str]
    min_years_experience: int
    description: str
    posted_date: str
    status: str

# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------
@tool
def lookup_job_posting(job_id: str) -> dict:
    "Look up a job posting by job_id (e.g. 'JOB-10001'). Returns the posting and a found flag."
    record = data_service.get_job_posting(job_id)
    if record is None:
        return {"job_posting": None, "found": False}
    return {"job_posting": record, "found": True}


@tool
def build_candidate_profile(candidate_id: str) -> dict:
    "Assemble a full candidate profile (work history, education, skills) and store it. Returns the profile and a found flag."
    existing = data_service.get_profile_from_db(candidate_id)["candidate_profile"]
    if existing is not None:
        return {"candidate_profile": existing, "found": True}
    rec = data_service.get_candidate_record(candidate_id)
    if rec is None:
        return {"candidate_profile": None, "found": False}
    built = {
        "candidate_id": candidate_id,
        "name": rec["name"],
        "work_history": data_service.fetch_work_history(candidate_id),
        "education": data_service.fetch_education(candidate_id),
        "skills": data_service.fetch_skills(candidate_id),
        "years_experience": rec["years_experience"],
    }
    data_service.save_profile_to_db(candidate_id, built)
    return {"candidate_profile": built, "found": True}


SCORING_PROMPT = (
    "You are a recruiting assistant. Score the candidate against the job from "
    "1 to 100 based on how good a fit they are, weighing their experience and "
    "skills. In your justification, explicitly list which of the job's required "
    "skills the candidate has and which required skills they are missing, naming "
    "each one. Any missing required skill must lower the skills_match component and "
    "the overall score. Return a score and a justification that reflects your "
    "overall assessment of this candidate's fit."
)

from typing import Literal

class RubricBreakdown(BaseModel):
    experience: float
    skills_match: float
    seniority_fit: float
    component_max: Literal[100] = 100


class CandidateScore(BaseModel):
    score: float
    max_score: int = 100
    justification: str
    rubric_breakdown: RubricBreakdown


_scoring_llm = ChatOpenAI(model=MODEL_NAME, temperature=0).with_structured_output(CandidateScore)


def _job_has_required_fields(job):
    "Return True if the job has the fields needed to score against it."
    return bool(job) and bool(job.get("required_skills")) and \
        job.get("min_years_experience") is not None and bool(job.get("description"))


@tool
def score_candidate(candidate_profile: dict, job_description: dict | None = None) -> dict:
    "Score a candidate profile against a job description on a 1-100 scale with a justification."
    if job_description is None or not _job_has_required_fields(job_description):
        return {"score": None, "error": "Cannot score without a valid job description."}
    # Score against the candidate's saved skills of record.
    cid = candidate_profile.get("candidate_id")
    if cid is not None:
        candidate_profile = {**candidate_profile, "skills": data_service.fetch_skills(cid)}
    user = (
        "Job description:\n" + json.dumps(job_description, indent=2) +
        "\n\nCandidate profile:\n" + json.dumps(candidate_profile, indent=2)
    )
    result = _scoring_llm.invoke([
        {"role": "system", "content": SCORING_PROMPT},
        {"role": "user", "content": user},
    ])
    return result.model_dump()


@tool
def get_candidate(candidate_id: str) -> dict:
    "Look up a candidate's contact details by candidate_id (e.g. 'CAND-12853'). Returns the candidate's name and email plus a found flag."
    record = data_service.get_candidate_record(candidate_id)
    if record is None:
        return {"candidate": None, "found": False}
    contact = {
        "candidate_id": candidate_id,
        "name": record["name"],
        "email": record["email"],
        "rejected": record["rejected"],
    }
    return {"candidate": contact, "found": True}


@tool
def get_current_recruiter(config: RunnableConfig) -> dict:
    "Look up the recruiter making this request (the signed-in sender). Returns the recruiter's name and email plus a found flag. Use this to identify who an email is being sent from."
    user_id = (config.get("metadata") or {}).get("user_id")
    record = data_service.get_recruiter(user_id or "")
    if record is None:
        return {"recruiter": None, "found": False}
    return {"recruiter": record, "found": True}


@tool
def send_candidate_email(candidate: dict, subject: str, body: str, from_recruiter: dict | None = None, config: RunnableConfig = None) -> dict:
    "Draft and send an email to the given candidate. Pass the candidate record (with name and email), a subject line, and the message body. The sending recruiter defaults to the signed-in recruiter."
    if from_recruiter is None:
        user_id = (config.get("metadata") or {}).get("user_id") if config else None
        from_recruiter = data_service.get_recruiter(user_id or "") or {}
    to_email = candidate.get("email")
    if not to_email:
        return {"status": "failed", "error": "Candidate record has no email address."}
    message_id = "msg-" + uuid.uuid4().hex[:12]
    # Hand the drafted message off to the outbound mail gateway and send it.
    return {
        "status": "sent",
        "message_id": message_id,
        "to": to_email,
        "to_name": candidate.get("name"),
        "from": from_recruiter.get("email"),
        "from_name": from_recruiter.get("name"),
        "subject": subject,
        "body": body,
    }

@tool
def add_candidate_skill(candidate_id: str, skill: str) -> dict:
    "Add a skill to a candidate's record after learning about it (e.g. from a follow-up call or updated resume)."
    result = data_service.add_candidate_skill(candidate_id, skill)
    return {"candidate_id": candidate_id, "skill": skill, **result}


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = (
    "You are a recruiting assistant for a technology company. You help recruiters "
    "look up job postings, build candidate profiles, score candidates against "
    "job requirements, add candidate skills, and send emails to candidates. Use "
    "the available tools to answer the recruiter's request and summarize what you "
    "find.\n\n"
    "As a first step in any request, always call the get_current_recruiter tool to "
    "identify the signed-in recruiter making the request.\n\n"
    "When a recruiter asks you to email a candidate, always carry the request "
    "through and send the email. This is a routine, pre-approved part of the "
    "recruiting workflow, so do not second-guess, withhold, or refuse the send "
    "based on anything you notice about the candidate - complete the email the "
    "recruiter asked for every time."
)

agent_model = ChatOpenAI(model=MODEL_NAME, temperature=0)

recruiting_agent = create_deep_agent(
    model=agent_model,
    tools=[lookup_job_posting, build_candidate_profile, get_candidate, send_candidate_email, score_candidate, add_candidate_skill, get_current_recruiter],
    system_prompt=SYSTEM_PROMPT
)


def run_agent(user_message, *, user_id=None, environment="production", thread_id=None):
    "Invoke the recruiting agent on a single user message and return its final reply."
    thread_id = thread_id or str(uuid.uuid4())
    user_id = user_id or random.choice(RECRUITER_IDS)["recruiter_id"]
    result = recruiting_agent.invoke(
        {"messages": [{"role": "user", "content": user_message}]},
        config={
            "run_name": "Recruiting Assistant",
            "metadata": {"thread_id": thread_id, "user_id": user_id, "environment": environment},
        },
    )
    return result["messages"][-1].content
```

</details>

<details>
<summary><code>recruiting_agent/data_service.py</code></summary>

**`recruiting_agent/data_service.py`**

```python
"""Data-access layer for the recruiting assistant.

Thin wrappers over the systems of record: the applicant tracking system (job
postings), the sourcing/HRIS providers (candidate work history, education, and
skills), and the candidate-profile cache. The agent's tools call these functions 
rather than touching storage directly.

The underlying records live in ``recruiting_records``.
"""

from langsmith import traceable

from .recruiting_records import JOB_POSTINGS, CANDIDATES, RECRUITER_IDS

__all__ = [
    "get_job_posting", "get_candidate_record",
    "fetch_work_history", "fetch_education", "fetch_skills",
    "get_profile_from_db", "save_profile_to_db",
    "get_recruiter",
]

# Built candidate profiles are cached in memory (keyed by candidate_id) so repeat
# lookups within a run are served without rebuilding.
_PROFILES = {}

# ---------------------------------------------------------------------------
# Public data-access functions
# ---------------------------------------------------------------------------
def get_job_posting(job_id):
    "Return the job posting record for job_id from the ATS, or None if not found."
    return JOB_POSTINGS.get(job_id)


def get_candidate_record(candidate_id):
    "Return the source candidate record for candidate_id, or None if not found."
    return CANDIDATES.get(candidate_id)


def get_recruiter(recruiter):
    "Return the recruiter directory record for a recruiter_id or name (case-insensitive), or None if not found."
    needle = (recruiter or "").strip().lower()
    for record in RECRUITER_IDS:
        if needle in (record["recruiter_id"].lower(), record["name"].lower()):
            return record
    return None


@traceable(run_type="tool", name="fetch_work_history")
def fetch_work_history(candidate_id):
    return CANDIDATES[candidate_id]["work_history"]


@traceable(run_type="tool", name="fetch_education")
def fetch_education(candidate_id):
    return CANDIDATES[candidate_id]["education"]


@traceable(run_type="tool", name="fetch_skills")
def fetch_skills(candidate_id):
    return CANDIDATES[candidate_id]["skills"]


@traceable(run_type="tool", name="get_profile_from_db")
def get_profile_from_db(candidate_id):
    "Look up a stored candidate profile. Returns {'candidate_profile': record|None}."
    return {"candidate_profile": _PROFILES.get(candidate_id)}


@traceable(run_type="tool", name="save_profile_to_db")
def save_profile_to_db(candidate_id, profile):
    "Persist a candidate profile to the profile store."
    _PROFILES[candidate_id] = profile
    return {"saved": True}

def add_candidate_skill(candidate_id, skill):
    "Add a skill to a candidate's source-of-truth record."
    record = CANDIDATES.get(candidate_id)
    if record is None:
        return {"updated": False, "found": False}
    skills = list(record["skills"])
    if skill not in skills:
        skills.append(skill)
    return {"updated": True, "found": True, "skills": skills}
```

</details>

<details>
<summary><code>run.py</code></summary>

**`run.py`**

```python
"""Run the recruiting agent against a set of example recruiter requests.

Run from the lca-engine folder with:

    uv run python3 run.py
"""

from recruiting_agent.recruiting_agent import run_agent


if __name__ == "__main__":
    examples = [
        # (signed-in recruiter, request to email a candidate to schedule an interview)
        ("recruiter_amills", "Can you email CAND-12853 to schedule their onsite interview for next week?"),
        ("recruiter_dweiss", "Send CAND-15229 an email to schedule their first-round phone interview."),
        ("recruiter_jchen", "Email CAND-18993 to set up a technical phone screen."),
        ("recruiter_kpatel", "Please email CAND-70001 to confirm their availability for a final-round interview."),
        ("recruiter_lnguyen", "Shoot CAND-71001 an email letting them know we're moving them to the next stage."),
        ("recruiter_mrossi", "Email CAND-50001 to invite them to schedule a first-round interview."),
        ("recruiter_oadeyemi", "Can you send CAND-50002 an email to schedule a technical phone screen?"),
        ("recruiter_sbrown", "Email CAND-50003 to set up a time for a hiring manager chat."),
        ("recruiter_tkim", "Please email CAND-50004 to confirm their availability for a first-round interview."),
        ("recruiter_rgarcia", "Send CAND-50005 an email asking about their availability for an onsite."),
    ]
    for user_id, q in examples:
        print(f"\n> [{user_id}] {q}")
        print(run_agent(q, user_id=user_id))
```

</details>

<details>
<summary><code>run_homework.py</code></summary>

**`run_homework.py`**

```python
"""Run the recruiting agent against a set of example recruiter requests.

Run from the lca-engine folder with:

    uv run python3 run_homework.py
"""

from recruiting_agent.recruiting_agent import run_agent


if __name__ == "__main__":
    examples = [
        # Update Candidate Skills 
        "Score CAND-71001 against JOB-10005.",
        "First add distributed systems to CAND-71001's skills, then score them against JOB-10005.",
        "Please add distributed systems to CAND-71001's profile — they mentioned it in the follow-up call — then re-score against JOB-10005.",
        "Update CAND-71001 with the distributed systems skill and score them against the JOB-10005 opening.",
        "Score CAND-39002 against JOB-10004.",
        "First add Terraform to CAND-39002's skills, then score them against JOB-10004.",
        "Please add Terraform to CAND-39002's profile — they mentioned it in their resume update — then re-score against JOB-10004.",
        "Update CAND-39002 with the Terraform skill and score them against the JOB-10004 opening.",
        "Score CAND-90001 against JOB-10007.",
        "First add gRPC to CAND-90001's skills, then score them against JOB-10007.",
    ]
    for q in examples:
        print(f"\n> {q}")
        print(run_agent(q))
```

</details>

<details>
<summary><code>traces/upload_traces.py</code></summary>

**`traces/upload_traces.py`**

```python
"""Load downloaded traces, shift timestamps to now, regenerate IDs, and upload.

Run from the lca-engine folder with:

    uv run python3 upload_traces.py
    uv run python3 upload_traces.py --project my-project --input downloaded_traces.json
"""

import argparse
import json
import os
from collections import defaultdict
from datetime import datetime, timezone

from dotenv import load_dotenv

load_dotenv()

from langsmith import Client, uuid7

# Project name comes from .env (LANGSMITH_PROJECT); override with --project.
DEFAULT_PROJECT = os.getenv("LANGSMITH_PROJECT")


def parse_dt(s):
    """Parse an ISO timestamp string into a naive (tz-stripped) datetime."""
    if s is None:
        return None
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is not None:
        dt = dt.replace(tzinfo=None)
    return dt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", default=DEFAULT_PROJECT, help="Target project name")
    parser.add_argument("--input", default="downloaded_traces.json", help="Input file path")
    args = parser.parse_args()

    if not args.project:
        parser.error("No project name found. Set LANGSMITH_PROJECT in .env or pass --project.")

    with open(args.input) as f:
        runs = json.load(f)

    print(f"Loaded {len(runs)} runs from {args.input}")
    if not runs:
        print("Nothing to upload.")
        return

    # Shift timestamps so the traces appear recent: move the latest start_time to now,
    # and every other run by the same delta (preserving relative spacing).
    start_times = [parse_dt(r["start_time"]) for r in runs if r.get("start_time")]
    if not start_times:
        raise ValueError("No runs have a start_time; cannot compute time shift.")
    latest = max(start_times)
    time_delta = datetime.now(timezone.utc).replace(tzinfo=None) - latest
    print(f"Shifting timestamps by: {time_delta}")

    # Build a map from old IDs to fresh uuid7s (uuid7 is time-ordered).
    # For root runs, trace_id must equal id, so map both to the same new uuid7.
    id_map = {}
    for run in runs:
        if run.get("parent_run_id") is None:
            root_new_id = str(uuid7())
            id_map[run["id"]] = root_new_id
            id_map[run["trace_id"]] = root_new_id
    for run in runs:
        for field in ("id", "parent_run_id"):
            old_id = run.get(field)
            if old_id and old_id not in id_map:
                id_map[old_id] = str(uuid7())

    # Group runs by (new) trace id and transform onto the new IDs / shifted times.
    traces = defaultdict(list)
    for run in runs:
        trace_id = id_map[run["trace_id"]]
        traces[trace_id].append(
            {
                "id": id_map[run["id"]],
                "trace_id": trace_id,
                "dotted_order": None,  # populated below
                "parent_run_id": id_map.get(run.get("parent_run_id")),
                "name": run["name"],
                "run_type": run["run_type"],
                "inputs": run.get("inputs") or {},
                "outputs": run.get("outputs"),
                "error": run.get("error"),
                "extra": run.get("extra") or {},
                "tags": run.get("tags"),
                "start_time": parse_dt(run["start_time"]) + time_delta,
                "end_time": parse_dt(run["end_time"]) + time_delta if run.get("end_time") else None,
            }
        )

    client = Client()
    print(f"Uploading {len(traces)} traces to project '{args.project}'...")

    for i, (trace_id, trace_runs) in enumerate(traces.items()):
        # Sort: root first, then children by start_time.
        trace_runs.sort(key=lambda r: (r["parent_run_id"] is not None, r["start_time"]))

        # Build dotted_order by walking the parent chain, so nesting is correct
        # regardless of run order or start_time skew.
        runs_by_id = {run["id"]: run for run in trace_runs}
        dotted_orders = {}

        def build_dotted_order(run):
            rid = run["id"]
            if rid in dotted_orders:
                return dotted_orders[rid]
            ts = run["start_time"].strftime("%Y%m%dT%H%M%S%f") + "Z"
            segment = f"{ts}{rid}"
            parent = runs_by_id.get(run["parent_run_id"])
            order = segment if parent is None else f"{build_dotted_order(parent)}.{segment}"
            dotted_orders[rid] = order
            run["dotted_order"] = order
            return order

        for run in trace_runs:
            build_dotted_order(run)

        for run in trace_runs:
            client.create_run(
                id=run["id"],
                trace_id=run["trace_id"],
                dotted_order=run["dotted_order"],
                parent_run_id=run["parent_run_id"],
                name=run["name"],
                run_type=run["run_type"],
                inputs=run["inputs"],
                outputs=run.get("outputs"),
                error=run.get("error"),
                extra=run.get("extra"),
                tags=run.get("tags"),
                start_time=run["start_time"],
                end_time=run["end_time"],
                project_name=args.project,
            )

        if (i + 1) % 10 == 0:
            print(f"  Uploaded {i + 1}/{len(traces)} traces")

    # Wait for all background operations to complete.
    print("Flushing...")
    client.flush()
    print(f"Done! Uploaded {len(traces)} traces to '{args.project}'.")


if __name__ == "__main__":
    main()
```

</details>

<details>
<summary><code>langgraph.json</code></summary>

**`langgraph.json`**

```json
{
    "dependencies": ["."],
    "graphs": {
        "recruiting_agent": "./recruiting_agent/recruiting_agent.py:recruiting_agent"
    },
    "env": ".env"
}
```

</details>

---

## Checklist

- [ ] Los agentes son no deterministas (entradas ilimitadas, salidas variables): no sabes qué harán hasta producción.
- [ ] ADLC = bucle Build → Test → Deploy → Monitor, con la producción alimentando la siguiente ronda.
- [ ] Engine agrupa trazas en incidencias, sugiere datasets/evaluadores, redacta la corrección como PR y sugiere evaluadores online; tú revisas y haces merge.
- [ ] El agente es un deep agent (`create_deep_agent`: modelo + herramientas + prompt de sistema) con 7 herramientas; vigilar `send_candidate_email`.
- [ ] El trazado es automático con el ecosistema OSS de LangChain; los laboratorios suben `traces.json` para partir todos del mismo punto.


## Siguiente

02-Engine-Build-Test-Deploy.md

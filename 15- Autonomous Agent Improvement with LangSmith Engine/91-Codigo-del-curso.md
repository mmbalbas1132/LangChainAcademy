# Código usado en el curso: Autonomous Agent Improvement with LangSmith Engine

> Recopilación **automática** de los bloques de código de los documentos de estudio de esta carpeta, copiados literalmente y agrupados por documento y sección (sin reescribir ni probar). Los bloques repetidos se omiten. Los fragmentos son los de los documentos de estudio; para el código completo y ejecutable usa el repositorio del curso (enlazado en `00-Bienvenida`).

---

## Documento: `00-Bienvenida-y-preparacion.md`

### Preparación (Python) › Por qué uv

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# macOS with Homebrew
brew install uv

# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Preparación (Python) › Fork, clonar y configurar

```bash
git clone https://github.com/your-username/lca-engine.git
cd lca-engine
```

```bash
cp .env.example .env
```

```bash
# LangSmith: tracing and observability
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=lca-engine
# Non-US region? Uncomment your endpoint (else your API key won't authenticate):
# LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com    # GCP EU
# LANGSMITH_ENDPOINT=https://apac.api.smith.langchain.com  # GCP APAC

# Model provider API keys: set the one you're using
OPENAI_API_KEY=your-openai-api-key
# ANTHROPIC_API_KEY=your-anthropic-api-key
# GOOGLE_API_KEY=your-google-api-key

# App-level config: default dataset for eval.py
DATASET_NAME=lca-engine-dataset
```

### Preparación (Python) › Instalar y verificar

```bash
uv sync
uv run python env_utils.py
```

### Preparación (Python) › Referencias

```bash
# Copy to .env and fill in your own values. Do NOT commit the real .env.

# LangSmith: Tracing and Observability
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=lca-engine
# Non-US region? Uncomment your endpoint (else your API key won't authenticate):
# LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com    # GCP EU
# LANGSMITH_ENDPOINT=https://apac.api.smith.langchain.com  # GCP APAC

# Model provider API keys: set the one you're using
OPENAI_API_KEY=your-openai-api-key
# ANTHROPIC_API_KEY=your-anthropic-api-key
# GOOGLE_API_KEY=your-google-api-key

# App-level config: default dataset for eval.py
DATASET_NAME=lca-engine-dataset
```

```toml
[project]
name = "lca-engine"
version = "0.1.0"
description = "Recruiting assistant agent"
requires-python = ">=3.11"
dependencies = [
    "langsmith>=0.1.100",
    "python-dotenv>=1.0.0",
    "langchain>=1.0",
    "langgraph>=1.0",
    "langgraph-cli>=0.4.9",
    "langgraph-api>=0.5.37",
    "langchain-openai>=0.2.0",
    "langchain-core>=0.3.0",
    "pydantic>=2.0",
    "deepagents>=0.6,<0.7",
]

[dependency-groups]
dev = [
    "ipykernel>=6.29",
]
```

---

## Documento: `01-ADLC-y-el-agente-de-reclutamiento.md`

### Crear un agente de reclutamiento › Deep Agents, brevemente

```python
recruiting_agent = create_deep_agent(
    model=agent_model,
    tools=[lookup_job_posting, build_candidate_profile, get_candidate,
           get_current_recruiter, send_candidate_email, score_candidate,
           add_candidate_skill],
    system_prompt=SYSTEM_PROMPT,
)
```

### Crear un agente de reclutamiento › Ejecutar el agente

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

### Crear un agente de reclutamiento › Generar trazas

```bash
cd lca-engine/traces
uv run python upload_traces.py --input traces.json
```

### Crear un agente de reclutamiento › Un vistazo dentro de una traza

```bash
cd lca-engine
uv run python run.py
```

### Código fuente del repositorio › Siguiente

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

```json
{
    "dependencies": ["."],
    "graphs": {
        "recruiting_agent": "./recruiting_agent/recruiting_agent.py:recruiting_agent"
    },
    "env": ".env"
}
```

---

## Documento: `02-Engine-Build-Test-Deploy.md`

### Test: probar la corrección de Engine › Experimento A: la línea base

```bash
cd lca-engine
uv run python eval.py
```

### Test: probar la corrección de Engine › Experimento B: ejecutar la corrección del PR

```bash
cd lca-engine
git fetch origin
git checkout <pr-branch-name>
uv run python eval.py
git checkout main
```

### Deploy: lanzar la corrección › Trae los cambios a tu proyecto local

```bash
cd lca-engine
git checkout main
git pull
```

### Código fuente del repositorio › Siguiente

```python
import argparse
import os

from langsmith import evaluate

from recruiting_agent.recruiting_agent import run_agent


def evaluation_target(inputs: dict) -> dict:
    user_message = inputs["messages"][0]["content"]

    result_content = run_agent(
        user_message,
        user_id=inputs.get("user_id"),
        thread_id=inputs.get("thread_id"),
    )
    return {"output": result_content}


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a LangSmith experiment.")
    parser.add_argument(
        "--dataset",
        default=None,
        help="Name of the LangSmith dataset to evaluate against. "
        "Defaults to the DATASET_NAME environment variable.",
    )
    parser.add_argument(
        "--experiment-prefix",
        default="baseline",
        help="Prefix for the experiment name in LangSmith.",
    )
    args = parser.parse_args()

    # --dataset overrides; otherwise fall back to DATASET_NAME.
    # Hard-fails if neither is set.
    dataset = args.dataset or os.environ["DATASET_NAME"]

    evaluate(
        evaluation_target,
        data=dataset,
        experiment_prefix=args.experiment_prefix,
    )


if __name__ == "__main__":
    main()
```

```yaml
name: Run Evals on Label

on:
  pull_request:
    types: [labeled]

jobs:
  evaluate:
    if: github.event.label.name == 'run_evals'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          ref: ${{ github.event.pull_request.head.sha }}

      - name: Install uv
        uses: astral-sh/setup-uv@v5
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: uv sync

      - name: Run experiment
        env:
          LANGSMITH_API_KEY: ${{ secrets.LANGSMITH_API_KEY }}
          LANGSMITH_WORKSPACE_ID: ${{ secrets.LANGSMITH_WORKSPACE_ID }}
          LANGSMITH_PROJECT: ${{ secrets.LANGSMITH_PROJECT }}
          DATASET_NAME: ${{ secrets.DATASET_NAME }}
          OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
          # Only needed if you are NOT on the default US endpoint (EU / self-hosted):
          # LANGSMITH_ENDPOINT: ${{ secrets.LANGSMITH_ENDPOINT }}
        run: uv run python eval.py --experiment-prefix "pr-${{ github.event.pull_request.number }}"
```

---

## Documento: `03-Monitor-y-tarea.md`

### Monitor: monitorizar en producción › Simula una regresión

```bash
cd lca-engine
git log --oneline --merges
git revert -m 1 <merge-sha>
```

### Tarea: ampliar el agente de reclutamiento › Las entradas de este lote

```python
examples = [
    "Score CAND-71001 against JOB-10005.",
    "First add gRPC to CAND-90001's skills, then score them against JOB-10007.",
    "Score CAND-39002 against JOB-10004.",
    # ...
]
```

### Tarea: ampliar el agente de reclutamiento › Lleva las trazas a Engine

```bash
cd lca-engine/traces
uv run python upload_traces.py --input homework_traces.json
```

```bash
cd lca-engine
uv run python run_homework.py
```

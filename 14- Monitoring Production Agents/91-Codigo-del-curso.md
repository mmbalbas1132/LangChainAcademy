# Código usado en el curso: Monitoring Production Agents

> Recopilación **automática** de los bloques de código de los documentos de estudio de esta carpeta, copiados literalmente y agrupados por documento y sección (sin reescribir ni probar). Los bloques repetidos se omiten. Los fragmentos son los de los documentos de estudio; para el código completo y ejecutable usa el repositorio del curso (enlazado en `00-Bienvenida`).

---

## Documento: `00-Bienvenida-y-preparacion.md`

### Monitorización en producción — Python › 🚀 Preparación

```bash
# Clone the repo (shallow - latest code only)
git clone --depth 1 https://github.com/langchain-ai/lca-production-monitoring.git
cd lca-production-monitoring/python
```

```bash
cp example.env .env
```

```bash
# Required for evaluation and tracing
LANGSMITH_API_KEY='your_langsmith_api_key_here'
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=lca-production-monitoring
# Uncomment the following if you are on the EU instance:
#LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com
```

```bash
uv sync
```

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

```bash
uv run python env_utils.py
```

```bash
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
python env_utils.py
```

```bash
# Example: upload traces
uv run python ./python/module-1/upload_traces.py --project ACME-cost
```

```bash
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Example: upload traces
python ./python/module-1/upload_traces.py --project ACME-cost
```

### Monitorización en producción — Python › 📖 Recursos relacionados

```bash
pyenv install 3.13
pyenv local 3.13
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

```bash
# Required
OPENAI_API_KEY='your_openai_api_key_here'

# Optional, used by the question generator
ANTHROPIC_API_KEY='your_anthropic_api_key_here'

# Required for evaluation and tracing
LANGSMITH_API_KEY='your_langsmith_api_key_here'
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=lca-reliable-agents
# Uncomment the following if you are on the EU instance:
#LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com
```

```toml
[project]
name = "lca-production-monitoring"
version = "0.1.0"
description = "OfficeFlow agent with LangSmith production monitoring"
requires-python = "==3.12.0"
dependencies = [
    "langchain",
    "langchain-anthropic",
    "langchain-classic>=1.0.7",
    "langchain-community",
    "langchain-core>=1.3.3",
    "python-dotenv",
    "fastapi",
    "uvicorn",
    "ddtrace>=4.8.2",
    "openai>=2.29.0",
    "numpy>=2.4.2",
    "langsmith>=0.8.18",
    "click>=8.3.1",
    "rich>=14.3.3",
    "aiohttp>=3.13.4",
    "pygments>=2.20.0",
    "requests>=2.33.0",
    "starlette>=1.3.1",
    "urllib3>=2.7.0",
]
```

---

## Documento: `01-Modulo-1-Monitorizacion-del-coste.md`

### Configurar el seguimiento de costes › Cómo funciona el cálculo del coste de LLM

```python
usage = {
    "input_tokens": 20,
    "input_token_details": {"cache_read": 5},
    "output_tokens": 10,
}

# LangSmith computes:
# cache_read cost first, then remaining input tokens at the default rate
input_cost = 5 * 1e-6 + (20 - 5) * 2e-6   # $0.000035
output_cost = 10 * 3e-6                     # $0.000030
total_cost = input_cost + output_cost        # $0.000065
```

```python
from langsmith import traceable, get_current_run_tree

@traceable(
    run_type="llm",
    metadata={"ls_provider": "my_provider", "ls_model_name": "my_model"}
)
def chat_model(messages: list):
    # Your model call here
    result = call_my_model(messages)

    # Attach token usage to the LangSmith run
    run = get_current_run_tree()
    run.set(usage_metadata={
        "input_tokens": 27,
        "output_tokens": 13,
        "total_tokens": 40,
        "input_token_details": {"cache_read": 10}
    })

    return result
```

```python
from langsmith import traceable

@traceable(
    run_type="llm",
    metadata={"ls_provider": "my_provider", "ls_model_name": "my_model"}
)
def chat_model(messages: list):
    return {
        "result": "Sure, what time would you like?",
        "usage_metadata": {
            "input_tokens": 27,
            "output_tokens": 13,
            "total_tokens": 40,
        },
    }
```

### Configurar el seguimiento de costes › Rastrear costes que no son de LLM

```python
from langsmith import traceable, get_current_run_tree

@traceable(run_type="tool", name="get_weather")
def get_weather(city: str):
    result = call_weather_api(city)

    # Attach cost for this tool call
    run = get_current_run_tree()
    run.set(usage_metadata={"total_cost": 0.0015})

    return result
```

### Laboratorio: monitorizar los costes › Paso 1: Subir las trazas

```bash
cd lca-production-monitoring/python/module-1
uv run python upload_traces.py --project ACME-cost
```

### Código fuente del repositorio › Parte 2: Desglose del coste por cliente

```python
"""Load traces.json, shift timestamps to now, regenerate IDs, and upload."""

import json
from collections import defaultdict
from datetime import datetime, timezone

from dotenv import load_dotenv
load_dotenv()

from langsmith import Client, uuid7


def parse_dt(s: str | None) -> datetime | None:
    if s is None:
        return None
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is not None:
        dt = dt.replace(tzinfo=None)
    return dt


def main():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--project", default="ACME-cost", help="Target project name")
    parser.add_argument("--input", default="traces.json", help="Input file path")
    args = parser.parse_args()

    with open(args.input) as f:
        runs = json.load(f)

    print(f"Loaded {len(runs)} runs from {args.input}")

    # Calculate time shift so traces appear recent
    latest = max(parse_dt(r["start_time"]) for r in runs if r["start_time"])
    time_delta = datetime.now(timezone.utc).replace(tzinfo=None) - latest
    print(f"Shifting timestamps by: {time_delta}")

    # Build ID map (uuid7 for time-ordering)
    # For root runs, trace_id must equal id, so map both to the same uuid7.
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

    # Group runs by trace and transform
    traces = defaultdict(list)
    for run in runs:
        trace_id = id_map[run["trace_id"]]
        traces[trace_id].append({
            "id": id_map[run["id"]],
            "trace_id": trace_id,
            "dotted_order": None,  # populated below
            "parent_run_id": id_map.get(run["parent_run_id"]),
            "name": run["name"],
            "run_type": run["run_type"],
            "inputs": run["inputs"],
            "outputs": run.get("outputs"),
            "error": run.get("error"),
            "extra": run.get("extra") or {},
            "tags": run.get("tags"),
            "start_time": parse_dt(run["start_time"]) + time_delta,
            "end_time": parse_dt(run["end_time"]) + time_delta if run.get("end_time") else None,
        })

    client = Client()
    print(f"Uploading {len(traces)} traces to project '{args.project}'...")

    for i, (trace_id, trace_runs) in enumerate(traces.items()):
        # Sort: root first, then children by start_time
        trace_runs.sort(key=lambda r: (r["parent_run_id"] is not None, r["start_time"]))

        # Build dotted_order for proper nesting
        dotted_orders = {}
        child_counters = defaultdict(int)
        for run in trace_runs:
            ts = run["start_time"].strftime("%Y%m%dT%H%M%S%f") + "Z"
            if run["parent_run_id"] is None:
                run["dotted_order"] = f"{ts}{run['id']}"
            else:
                parent_order = dotted_orders.get(run["parent_run_id"], "")
                run["dotted_order"] = f"{parent_order}.{ts}{run['id']}"
            dotted_orders[run["id"]] = run["dotted_order"]

        # Upload each run individually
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

    # Wait for all background operations to complete
    print("Flushing...")
    client.flush()
    print("Done!")


if __name__ == "__main__":
    main()
```

```python
"""Upload traces JSON to LangSmith with proper nested run support.

Uses batch_ingest_runs for fast bulk upload. Shifts timestamps to within
the last hour, regenerates IDs, and tags all runs with a timestamped tag.

Usage:
    uv run python upload_traces_nested_bulk.py --input 200_traces_1hr_bursty.json -p lca-temp-tracing
    uv run python upload_traces_nested_bulk.py --input traces.json -p my-project --tag my-custom-tag
"""

import argparse
import json
import time
from collections import defaultdict
from datetime import datetime, timezone, timedelta

from dotenv import load_dotenv
load_dotenv()

from langsmith import Client, uuid7


def parse_dt(s):
    if s is None:
        return None
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is not None:
        dt = dt.replace(tzinfo=None)
    return dt


def to_dotted_ts(dt):
    return dt.strftime('%Y%m%dT%H%M%S') + f'{dt.microsecond:06d}' + 'Z'


def main():
    parser = argparse.ArgumentParser(description="Upload traces to LangSmith (bulk)")
    parser.add_argument("--input", required=True, help="Input JSON file path")
    parser.add_argument("-p", "--project", default="default", help="LangSmith project name")
    parser.add_argument("--tag", default=None, help="Custom tag (default: auto-generated with timestamp)")
    args = parser.parse_args()

    run_tag = args.tag or f'lca-upload-{datetime.now().strftime("%Y_%m_%d_%H%M%S")}'

    with open(args.input) as f:
        runs = json.load(f)

    print(f"Loaded {len(runs)} runs from {args.input}")
    print(f"Project: {args.project}")
    print(f"Tag: {run_tag}")

    # Shift timestamps so the latest run ends ~5 minutes ago
    latest = max(parse_dt(r["end_time"]) for r in runs if r.get("end_time"))
    shift = datetime.now(timezone.utc).replace(tzinfo=None) - latest - timedelta(minutes=5)
    print(f"Shifting timestamps by {shift}")

    # Build ID map with fresh uuid7s
    id_map = {}
    for run in runs:
        for field in ("id", "trace_id", "parent_run_id"):
            old_id = run.get(field)
            if old_id and old_id not in id_map:
                id_map[old_id] = str(uuid7())

    # Group by trace and apply transforms
    traces = defaultdict(list)
    for run in runs:
        new_start = parse_dt(run["start_time"]) + shift
        new_end = parse_dt(run["end_time"]) + shift if run.get("end_time") else None
        extra = run.get("extra") or {}
        metadata = extra.get("metadata") or {}
        if "LANGSMITH_PROJECT" in metadata:
            metadata["LANGSMITH_PROJECT"] = args.project
        traces[run["trace_id"]].append({
            "id": id_map[run["id"]],
            "trace_id": id_map[run["trace_id"]],
            "parent_run_id": id_map.get(run["parent_run_id"]),
            "name": run["name"],
            "run_type": run["run_type"],
            "inputs": run["inputs"],
            "outputs": run.get("outputs"),
            "error": run.get("error"),
            "extra": extra,
            "tags": [run_tag],
            "start_time": new_start,
            "end_time": new_end,
        })

    # Build dotted_order via BFS from root for each trace
    all_transformed = []
    for trace_runs in traces.values():
        root = [r for r in trace_runs if r["parent_run_id"] is None]
        if not root:
            continue
        root = root[0]
        root["dotted_order"] = f'{to_dotted_ts(root["start_time"])}{root["id"]}'

        children_of = defaultdict(list)
        for r in trace_runs:
            if r["parent_run_id"]:
                children_of[r["parent_run_id"]].append(r)

        queue = [root]
        while queue:
            node = queue.pop(0)
            for child in children_of.get(node["id"], []):
                child["dotted_order"] = f'{node["dotted_order"]}.{to_dotted_ts(child["start_time"])}{child["id"]}'
                queue.append(child)

        all_transformed.extend(trace_runs)

    # Build separate create and update lists for batch_ingest_runs.
    # Two-step create+update mimics native LangChain behavior so the
    # monitoring pipeline correctly indexes token/cost data.
    client = Client()
    total = len(all_transformed)
    print(f"Uploading {total} runs ({len(traces)} traces)...")

    create_list = []
    update_list = []
    for run in all_transformed:
        create_list.append({
            "id": run["id"],
            "trace_id": run["trace_id"],
            "dotted_order": run["dotted_order"],
            "parent_run_id": run["parent_run_id"],
            "name": run["name"],
            "run_type": run["run_type"],
            "inputs": run["inputs"],
            "extra": run.get("extra"),
            "tags": run["tags"],
            "start_time": run["start_time"],
            "session_name": args.project,
        })
        update_list.append({
            "id": run["id"],
            "trace_id": run["trace_id"],
            "dotted_order": run["dotted_order"],
            "parent_run_id": run["parent_run_id"],
            "extra": run.get("extra"),
            "outputs": run.get("outputs"),
            "error": run.get("error"),
            "end_time": run["end_time"],
        })

    t0 = time.time()
    batch_size = 250

    # Step 1: Send all creates
    print("Sending creates...")
    for i in range(0, total, batch_size):
        c_batch = create_list[i:i + batch_size]
        client.batch_ingest_runs(create=c_batch)
        print(f"  Created {min(i + batch_size, total)}/{total}")
    client.flush()

    # Step 2: Send all updates (outputs, end_time)
    print("Sending updates...")
    for i in range(0, total, batch_size):
        u_batch = update_list[i:i + batch_size]
        client.batch_ingest_runs(update=u_batch)
        print(f"  Updated {min(i + batch_size, total)}/{total}")
    print("Flushing...")
    client.flush()
    elapsed = time.time() - t0
    print(f"Done! Tag: {run_tag} ({elapsed:.1f}s)")


if __name__ == "__main__":
    main()
```

---

## Documento: `02-Modulo-2-Analitica-de-producto-con-Insights.md`

### Analizar tendencias con Insights › Crear un informe

```python
from langsmith import Client
import os

client = Client()

report = client.generate_insights(
    name="Product Trends - March 2026",
    instructions="What are users asking about? Where are they struggling? Are there common confusion points or recurring errors?",
    openai_api_key=os.environ["OPENAI_API_KEY"],
)
```

### Laboratorio: analítica de producto con Insights › Paso 1: Subir las trazas

```bash
cd lca-production-monitoring/python/module-2
uv run python upload_traces.py --project ACME-product-analytics
```

### Código fuente del repositorio › Parte 2: Análisis guiado por categorías

```python
"""Load traces.json, shift timestamps to now, regenerate IDs, and upload."""

import json
from collections import defaultdict
from datetime import datetime, timezone

from dotenv import load_dotenv
load_dotenv()

from langsmith import Client, uuid7


def parse_dt(s: str | None) -> datetime | None:
    if s is None:
        return None
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is not None:
        dt = dt.replace(tzinfo=None)
    return dt


def main():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--project", default="ACME-product-analytics", help="Target project name")
    parser.add_argument("--input", default="synthetic_traces.json", help="Input file path")
    args = parser.parse_args()

    with open(args.input) as f:
        runs = json.load(f)

    print(f"Loaded {len(runs)} runs from {args.input}")

    # Calculate time shift so traces appear recent
    latest = max(parse_dt(r["start_time"]) for r in runs if r["start_time"])
    time_delta = datetime.now(timezone.utc).replace(tzinfo=None) - latest
    print(f"Shifting timestamps by: {time_delta}")

    # Build ID map (uuid7 for time-ordering)
    # For root runs, trace_id must equal id, so map both to the same uuid7.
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

    # Group runs by trace and transform
    traces = defaultdict(list)
    for run in runs:
        trace_id = id_map[run["trace_id"]]
        traces[trace_id].append({
            "id": id_map[run["id"]],
            "trace_id": trace_id,
            "dotted_order": None,  # populated below
            "parent_run_id": id_map.get(run["parent_run_id"]),
            "name": run["name"],
            "run_type": run["run_type"],
            "inputs": run["inputs"],
            "outputs": run.get("outputs"),
            "error": run.get("error"),
            "extra": run.get("extra") or {},
            "tags": run.get("tags"),
            "start_time": parse_dt(run["start_time"]) + time_delta,
            "end_time": parse_dt(run["end_time"]) + time_delta if run.get("end_time") else None,
        })

    client = Client()
    print(f"Uploading {len(traces)} traces to project '{args.project}'...")

    for i, (trace_id, trace_runs) in enumerate(traces.items()):
        # Sort: root first, then children by start_time
        trace_runs.sort(key=lambda r: (r["parent_run_id"] is not None, r["start_time"]))

        # Build dotted_order for proper nesting
        dotted_orders = {}
        child_counters = defaultdict(int)
        for run in trace_runs:
            ts = run["start_time"].strftime("%Y%m%dT%H%M%S%f") + "Z"
            if run["parent_run_id"] is None:
                run["dotted_order"] = f"{ts}{run['id']}"
            else:
                parent_order = dotted_orders.get(run["parent_run_id"], "")
                run["dotted_order"] = f"{parent_order}.{ts}{run['id']}"
            dotted_orders[run["id"]] = run["dotted_order"]

        # Upload each run individually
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

    # Wait for all background operations to complete
    print("Flushing...")
    client.flush()
    print("Done!")


if __name__ == "__main__":
    main()
```

---

## Documento: `03-Modulo-3-Monitorizar-la-calidad.md`

### Seguimiento del sentimiento del usuario › Registrar feedback mediante el SDK

```python
from langsmith import Client

client = Client()

def handle_feedback(trace_id: str, reaction: str | None):
    """Call this from your UI when a user clicks thumbs up or down."""
    if not reaction:
        return

    client.create_feedback(
        key="user_sentiment",
        score=1 if reaction == "liked" else 0,
        trace_id=trace_id,
    )
```

### Monitorizar errores y latencia › Alerta de errores con webhook de Linear

```json
{
  "Content-Type": "application/json",
  "Authorization": "your-linear-api-key"
}
```

```json
{
  "query": "mutation { issueCreate(input: { teamId: \"your-team-id\", title: \"LangSmith: Error rate spike detected\", description: \"Errors exceeded threshold. Alert rule: {{alert_rule_name}}. Triggered value: {{triggered_metric_value}}. Check LangSmith for details.\", priority: 1 }) { success issue { id url } } }"
}
```

```bash
curl -s https://api.linear.app/graphql \
  -H "Content-Type: application/json" \
  -H "Authorization: your-linear-api-key" \
  -d '{"query": "{ teams { nodes { id name } } }"}' | python3 -m json.tool
```

### Monitorizar errores y latencia › Alerta de latencia con webhook de Datadog

```json
{
  "Content-Type": "application/json",
  "DD-API-KEY": "your-datadog-api-key"
}
```

```json
{
  "title": "LangSmith Latency Alert",
  "text": "Average latency exceeded threshold in project. Triggered value: {{triggered_metric_value}}ms, threshold: {{triggered_threshold}}ms.",
  "priority": "normal",
  "tags": ["source:langsmith", "alert_type:latency"],
  "alert_type": "warning"
}
```

### Pruebas A/B de versiones de prompt › Añadir metadatos a las ejecuciones

```python
import random
import langsmith as ls

version = random.choice(["control", "variant"])

with ls.trace(
    name="support-agent",
    metadata={"prompt_version": version},
) as rt:
    response = run_agent(version, user_question)
    rt.end(outputs={"response": response})
```

### Laboratorio: monitorizar errores, latencia y sentimiento › Paso 2: Subir las trazas

```bash
cd lca-production-monitoring/python/module-3
uv run python upload_traces.py --project ACME-quality
```

### Código fuente del repositorio › Paso 4: Toma tu decisión

```python
"""Load traces JSON, shift timestamps to now, regenerate IDs, and upload.

Compared to the module-2 version, this script also remaps thread_id values
in extra.metadata so that threads remain consistent after ID regeneration.
"""

import json
from collections import defaultdict
from datetime import datetime, timezone

from dotenv import load_dotenv
load_dotenv()

from langsmith import Client, uuid7


def parse_dt(s: str | None) -> datetime | None:
    if s is None:
        return None
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is not None:
        dt = dt.replace(tzinfo=None)
    return dt


def main():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--project", default="ACME-quality", help="Target project name")
    parser.add_argument("--input", default="module3_traces.json", help="Input file path")
    args = parser.parse_args()

    with open(args.input) as f:
        runs = json.load(f)

    print(f"Loaded {len(runs)} runs from {args.input}")

    # Calculate time shift so traces appear recent
    latest = max(parse_dt(r["start_time"]) for r in runs if r["start_time"])
    time_delta = datetime.now(timezone.utc).replace(tzinfo=None) - latest
    print(f"Shifting timestamps by: {time_delta}")

    # Build ID map (uuid7 for time-ordering)
    # For root runs, trace_id must equal id, so map both to the same uuid7.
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

    # Build thread_id map (preserve grouping with new UUIDs)
    thread_map: dict[str, str] = {}
    for run in runs:
        md = (run.get("extra") or {}).get("metadata", {})
        old_thread = md.get("thread_id")
        if old_thread and old_thread not in thread_map:
            thread_map[old_thread] = str(uuid7())

    # Group runs by trace and transform
    traces = defaultdict(list)
    for run in runs:
        trace_id = id_map[run["trace_id"]]

        # Preserve original extra.metadata, remapping thread_id
        extra = dict(run.get("extra") or {})
        if "metadata" in extra:
            extra["metadata"] = dict(extra["metadata"])
            if "thread_id" in extra["metadata"]:
                extra["metadata"]["thread_id"] = thread_map[extra["metadata"]["thread_id"]]

        traces[trace_id].append({
            "id": id_map[run["id"]],
            "trace_id": trace_id,
            "dotted_order": None,  # populated below
            "parent_run_id": id_map.get(run["parent_run_id"]),
            "name": run["name"],
            "run_type": run["run_type"],
            "inputs": run["inputs"],
            "outputs": run.get("outputs"),
            "error": run.get("error"),
            "extra": extra,
            "tags": run.get("tags"),
            "start_time": parse_dt(run["start_time"]) + time_delta,
            "end_time": parse_dt(run["end_time"]) + time_delta if run.get("end_time") else None,
        })

    client = Client()
    print(f"Uploading {len(traces)} traces to project '{args.project}'...")

    for i, (trace_id, trace_runs) in enumerate(traces.items()):
        # Sort: root first, then children by start_time
        trace_runs.sort(key=lambda r: (r["parent_run_id"] is not None, r["start_time"]))

        # Build dotted_order for proper nesting
        dotted_orders = {}
        child_counters = defaultdict(int)
        for run in trace_runs:
            ts = run["start_time"].strftime("%Y%m%dT%H%M%S%f") + "Z"
            if run["parent_run_id"] is None:
                run["dotted_order"] = f"{ts}{run['id']}"
            else:
                parent_order = dotted_orders.get(run["parent_run_id"], "")
                run["dotted_order"] = f"{parent_order}.{ts}{run['id']}"
            dotted_orders[run["id"]] = run["dotted_order"]

        # Upload each run individually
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

    # Wait for all background operations to complete
    print("Flushing...")
    client.flush()
    print("Done!")


if __name__ == "__main__":
    main()
```

---

## Documento: `04-Modulo-4-Monitorizacion-de-seguridad.md`

### Evaluaciones online para la monitorización de seguridad › Verificar que tus evaluadores funcionan

```bash
cd lca-production-monitoring/python/module-4/lesson-1
uv run python upload_traces.py --project ACME-security
```

### Laboratorio: monitorización de seguridad › Parte 1: Panel de inyección de prompts

```bash
cd lca-production-monitoring/python/module-4/lab
uv run python upload_traces.py --project ACME-security
```

### Código fuente del repositorio › Parte 2: Alerta de fuga de PII

```python
"""Load traces.json, shift timestamps to now, regenerate IDs, and upload."""

import json
from collections import defaultdict
from datetime import datetime, timezone

from dotenv import load_dotenv
load_dotenv()

from langsmith import Client, uuid7


def parse_dt(s: str | None) -> datetime | None:
    if s is None:
        return None
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is not None:
        dt = dt.replace(tzinfo=None)
    return dt


def main():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--project", default="ACME-security", help="Target project name")
    parser.add_argument("--input", default="lesson1_traces.json", help="Input file path")
    args = parser.parse_args()

    with open(args.input) as f:
        runs = json.load(f)

    print(f"Loaded {len(runs)} runs from {args.input}")

    # Calculate time shift so traces appear recent
    latest = max(parse_dt(r["start_time"]) for r in runs if r["start_time"])
    time_delta = datetime.now(timezone.utc).replace(tzinfo=None) - latest
    print(f"Shifting timestamps by: {time_delta}")

    # Build ID map (uuid7 for time-ordering)
    # For root runs, trace_id must equal id, so map both to the same uuid7.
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

    # Group runs by trace and transform
    traces = defaultdict(list)
    for run in runs:
        trace_id = id_map[run["trace_id"]]
        traces[trace_id].append({
            "id": id_map[run["id"]],
            "trace_id": trace_id,
            "dotted_order": None,  # populated below
            "parent_run_id": id_map.get(run["parent_run_id"]),
            "name": run["name"],
            "run_type": run["run_type"],
            "inputs": run["inputs"],
            "outputs": run.get("outputs"),
            "error": run.get("error"),
            "extra": run.get("extra") or {},
            "tags": run.get("tags"),
            "start_time": parse_dt(run["start_time"]) + time_delta,
            "end_time": parse_dt(run["end_time"]) + time_delta if run.get("end_time") else None,
        })

    client = Client()
    print(f"Uploading {len(traces)} traces to project '{args.project}'...")

    for i, (trace_id, trace_runs) in enumerate(traces.items()):
        # Sort: root first, then children by start_time
        trace_runs.sort(key=lambda r: (r["parent_run_id"] is not None, r["start_time"]))

        # Build dotted_order for proper nesting
        dotted_orders = {}
        child_counters = defaultdict(int)
        for run in trace_runs:
            ts = run["start_time"].strftime("%Y%m%dT%H%M%S%f") + "Z"
            if run["parent_run_id"] is None:
                run["dotted_order"] = f"{ts}{run['id']}"
            else:
                parent_order = dotted_orders.get(run["parent_run_id"], "")
                run["dotted_order"] = f"{parent_order}.{ts}{run['id']}"
            dotted_orders[run["id"]] = run["dotted_order"]

        # Upload each run individually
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

    # Wait for all background operations to complete
    print("Flushing...")
    client.flush()
    print("Done!")


if __name__ == "__main__":
    main()
```

```diff
--- module-4/lesson-1/upload_traces.py
+++ module-4/lab/upload_traces.py
@@ -25,5 +25,5 @@
     parser = argparse.ArgumentParser()
     parser.add_argument("--project", default="ACME-security", help="Target project name")
-    parser.add_argument("--input", default="lesson1_traces.json", help="Input file path")
+    parser.add_argument("--input", default="module4_traces.json", help="Input file path")
     args = parser.parse_args()
 
```

---

## Documento: `05-Capstone-Monitorizacion-de-un-agente-de-soporte.md`

### Capstone: monitorización en producción de un agente de atención al cliente de ACME › Pasos

```bash
cd ./lca-production-monitoring/python/capstone
uv run python upload_traces.py --project ACME-capstone
```

### Capstone: monitorización en producción de un agente de atención al cliente de ACME › Solo informativo: preparación del generador de conversaciones

```python
base_meta = {"run_id": run_id, "session_id": conversation_id, "scenario": scenario["number"], "customer_name": customer_name}
base_tags = [customer_name, f"scenario:{scenario['number']}"]
csa_extra = {"langsmith_extra": {"metadata": {**base_meta, "agent_name": "csa"}, "tags": [*base_tags, "csa"]}}
customer_extra = {"langsmith_extra": {"metadata": {**base_meta, "agent_name": "customer"}, "tags": [*base_tags, "customer"]}}
```

```python
csa_result = await csa.chat(customer_message, **csa_extra)
```

```python
@traceable(name="Agent")
async def chat(self, question: str, langsmith_extra: dict | None = None) -> dict:
```

```python
satisfied = scenario.get("satisfied", "").upper() == "TRUE"
score = 1 if satisfied else 0
ls_client = Client()
for rid in csa_run_ids:
    ls_client.create_feedback(run_id=rid, key="thumbs_up_down", score=score)
```

```python
run = get_current_run_tree()
run_id = str(run.id) if run else None
```

```python
run = get_current_run_tree()
if run:
    run.extra = {
        **(run.extra or {}),
        "metadata": {
            **(run.extra or {}).get("metadata", {}),
            "ls_provider": "openai",
            "ls_model_name": self.model,
        },
    }
```

```python
run = get_current_run_tree()
if run:
    run.set(usage_metadata={"total_cost": 0.0007})
```

### Código fuente del repositorio › Solo informativo: preparación del generador de conversaciones

```python
"""
Upload capstone CSA traces to LangSmith, preserving all fields including
dotted_order, costs, and token counts.

Usage:
    uv run python upload_csa_traces.py --input capstone_traces.jsonl --project my-project
    uv run python upload_csa_traces.py --input trace_exports/rev6_csa --project my-project

Input can be:
    - A single .jsonl file (flat list of runs, one per line) — recommended
    - A directory of .jsonl files (one per trace)

The student-facing trace file is capstone_traces.jsonl in this directory.
To prepare a new version: flatten a rev directory with:
    cat trace_exports/rev<N>_csa/*.jsonl > trace_exports/rev<N>_csa/traces.jsonl
Then copy to capstone_traces.jsonl when ready for students.

Uses two-step batch_ingest_runs() create+update pattern for correct cost/token monitoring.
Timestamps are shifted to within the last 24 hours so LangSmith accepts them.
Feedback (thumbs_up_down) is applied to root runs if _feedback field is present.
"""

import argparse
import json
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

from langsmith import Client, uuid7

BATCH_SIZE = 250


def parse_dt(s: str | None) -> datetime | None:
    if s is None:
        return None
    dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return dt.astimezone(timezone.utc)


def load_runs(input_path: Path) -> list[dict]:
    runs = []
    if input_path.is_dir():
        for f in sorted(input_path.glob("*.jsonl")):
            for line in f.read_text().splitlines():
                if line.strip():
                    runs.append(json.loads(line))
    elif input_path.suffix == ".json":
        runs = json.loads(input_path.read_text())
    else:  # .jsonl flat file
        for line in input_path.read_text().splitlines():
            if line.strip():
                runs.append(json.loads(line))
    return runs


def shift_timestamps(runs: list[dict]) -> list[dict]:
    """Shift all timestamps so the latest run is ~1 hour ago."""
    times = [parse_dt(r["start_time"]) for r in runs if r.get("start_time")]
    if not times:
        return runs
    latest = max(times)
    target = datetime.now(timezone.utc) - timedelta(hours=1)
    delta = target - latest
    print(f"Shifting timestamps by: {delta}")
    for r in runs:
        if r.get("start_time"):
            r["start_time"] = (parse_dt(r["start_time"]) + delta).isoformat()
        if r.get("end_time"):
            r["end_time"] = (parse_dt(r["end_time"]) + delta).isoformat()
    return runs


def remap_ids(runs: list[dict]) -> tuple[list[dict], dict]:
    """Regenerate all run IDs while preserving relationships."""
    id_map = {}
    # Root runs first — trace_id must equal id
    for r in runs:
        if r.get("parent_run_id") is None:
            new_id = str(uuid7())
            id_map[r["id"]] = new_id
            id_map[r["trace_id"]] = new_id
    # Child runs
    for r in runs:
        if r["id"] not in id_map:
            id_map[r["id"]] = str(uuid7())
    return runs, id_map


def rebuild_dotted_order(runs: list[dict], id_map: dict) -> list[dict]:
    """Rebuild dotted_order using new IDs and shifted timestamps."""
    # Group by new trace_id
    by_trace = defaultdict(list)
    for r in runs:
        by_trace[id_map[r["trace_id"]]].append(r)

    dotted_orders = {}
    for trace_runs in by_trace.values():
        # Root first, then by start_time
        trace_runs.sort(key=lambda r: (r.get("parent_run_id") is not None, r.get("start_time") or ""))
        for r in trace_runs:
            new_id = id_map[r["id"]]
            ts = parse_dt(r["start_time"]).strftime("%Y%m%dT%H%M%S%f") + "Z"
            parent_new_id = id_map.get(r.get("parent_run_id"))
            if parent_new_id is None:
                dotted_orders[new_id] = f"{ts}{new_id}"
            else:
                parent_order = dotted_orders.get(parent_new_id, "")
                dotted_orders[new_id] = f"{parent_order}.{ts}{new_id}"
            r["_new_dotted_order"] = dotted_orders[new_id]
    return runs


def upload(runs: list[dict], id_map: dict, project: str, tag: str | None):
    client = Client()

    creates = []
    updates = []
    feedbacks = []  # (new_id, feedback_dict) for root runs with _feedback

    for r in runs:
        new_id = id_map[r["id"]]
        new_trace_id = id_map[r["trace_id"]]
        new_parent_id = id_map.get(r.get("parent_run_id"))
        dotted_order = r["_new_dotted_order"]

        tags = r.get("tags") or []
        if tag and tag not in tags:
            tags = list(tags) + [tag]

        extra = r.get("extra") or {}

        creates.append({
            "id": new_id,
            "trace_id": new_trace_id,
            "dotted_order": dotted_order,
            "parent_run_id": new_parent_id,
            "name": r.get("name"),
            "run_type": r.get("run_type"),
            "inputs": r.get("inputs") or {},
            "extra": extra,
            "tags": tags,
            "start_time": r.get("start_time"),
            "session_name": project,
        })

        updates.append({
            "id": new_id,
            "trace_id": new_trace_id,
            "dotted_order": dotted_order,
            "parent_run_id": new_parent_id,
            "extra": extra,
            "outputs": r.get("outputs"),
            "error": r.get("error"),
            "end_time": r.get("end_time"),
        })

        if r.get("_feedback") and r.get("parent_run_id") is None:
            feedbacks.append((new_id, r["_feedback"]))

    # Step 1: creates
    print(f"Uploading {len(creates)} runs in batches of {BATCH_SIZE}...")
    for i in range(0, len(creates), BATCH_SIZE):
        batch = creates[i:i + BATCH_SIZE]
        client.batch_ingest_runs(create=batch)
        print(f"  Created {min(i + BATCH_SIZE, len(creates))}/{len(creates)}")

    client.flush()
    print("Flushed creates.")

    # Step 2: updates
    for i in range(0, len(updates), BATCH_SIZE):
        batch = updates[i:i + BATCH_SIZE]
        client.batch_ingest_runs(update=batch)
        print(f"  Updated {min(i + BATCH_SIZE, len(updates))}/{len(updates)}")

    client.flush()
    print("Flushed updates.")

    # Step 3: feedback
    if feedbacks:
        print(f"Adding feedback to {len(feedbacks)} root runs...")
        for new_id, fb in feedbacks:
            client.create_feedback(run_id=new_id, key=fb["key"], score=fb["score"])
        print("Feedback added.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Directory of .jsonl files or single .json/.jsonl file")
    parser.add_argument("--project", "-p", required=True, help="Target LangSmith project name")
    parser.add_argument("--tag", default=None, help="Optional extra tag to add to all traces")
    args = parser.parse_args()

    input_path = Path(args.input)
    runs = load_runs(input_path)
    print(f"Loaded {len(runs)} runs from {input_path}")

    runs = shift_timestamps(runs)
    runs, id_map = remap_ids(runs)
    runs = rebuild_dotted_order(runs, id_map)

    upload(runs, id_map, args.project, args.tag)
    print(f"\nDone. Uploaded to project '{args.project}'.")


if __name__ == "__main__":
    main()
```

```python
import asyncio
import inspect
import json
from typing import Callable

from langsmith import traceable, get_current_run_tree
from openai import AsyncOpenAI


class Agent:
    """Generic tool-calling agent backed by the OpenAI Chat Completions API."""

    def __init__(
        self,
        client: AsyncOpenAI,
        model: str,
        system_prompt: str,
        tools: list[dict],
        tool_executors: dict[str, Callable],
        thread_store: dict[str, list],
        thread_id: str,
        name: str = "Agent",
    ):
        self.client = client
        self.model = model
        self.system_prompt = system_prompt
        self.tools = tools
        self.tool_executors = tool_executors
        self.thread_store = thread_store
        self.thread_id = thread_id
        self.name = name

    @traceable(run_type="llm", name="chat_completion")
    async def _call_llm(self, messages: list, tool_kwargs: dict) -> dict:
        """Traced LLM call — works with any provider, no wrap_openai needed."""
        run = get_current_run_tree()
        if run:
            run.extra = {
                **(run.extra or {}),
                "metadata": {
                    **(run.extra or {}).get("metadata", {}),
                    "ls_provider": "openai",
                    "ls_model_name": self.model,
                },
            }
        response = await self.client.chat.completions.create(model=self.model, messages=messages, **tool_kwargs)
        return response

    @traceable(name="Agent")
    async def chat(self, question: str, langsmith_extra: dict | None = None) -> dict:
        """Process a user question through the agentic tool-calling loop."""
        run = get_current_run_tree()
        run_id = str(run.id) if run else None
        history_messages = self.thread_store.get(self.thread_id, [])

        messages = [{"role": "system", "content": self.system_prompt}] + history_messages + [{"role": "user", "content": question}]

        tool_kwargs = {"tools": self.tools, "tool_choice": "auto"} if self.tools else {}

        response = await self._call_llm(messages, tool_kwargs)
        response_message = response.choices[0].message

        while response_message.tool_calls:
            messages.append({"role": "assistant", "content": response_message.content or "", "tool_calls": [{"id": tc.id, "type": tc.type, "function": {"name": tc.function.name, "arguments": tc.function.arguments}} for tc in response_message.tool_calls]})

            for tool_call in response_message.tool_calls:
                function_args = json.loads(tool_call.function.arguments)
                executor = self.tool_executors.get(tool_call.function.name)

                try:
                    if executor is None:
                        result = f"Error: Unknown tool {tool_call.function.name}"
                    elif asyncio.iscoroutinefunction(executor) or inspect.iscoroutinefunction(executor):
                        result = await executor(**function_args)
                    else:
                        result = executor(**function_args)
                except Exception as e:
                    result = f"Error calling {tool_call.function.name}: {e}"

                messages.append({"role": "tool", "tool_call_id": tool_call.id, "name": tool_call.function.name, "content": result})

            response = await self._call_llm(messages, tool_kwargs)
            response_message = response.choices[0].message

        final_content = response_message.content
        messages.append({"role": "assistant", "content": final_content})

        self.thread_store[self.thread_id] = messages[1:]

        return {"messages": messages, "output": final_content, "run_id": run_id}
```

```python
import sqlite3
from langsmith import traceable, get_current_run_tree

QUERY_DATABASE_TOOL = {
    "type": "function",
    "function": {
        "name": "query_database",
        "description": "SQL query to get information about our inventory for customers like products, quantities and prices.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": """SQL query to execute against the inventory database.

YOU DO NOT KNOW THE SCHEMA. ALWAYS discover it first:
1. Query 'SELECT name FROM sqlite_master WHERE type="table"' to see available tables
2. Use 'PRAGMA table_info(table_name)' to inspect columns for each table
3. Only after understanding the schema, construct your search queries

The database contains product inventory, customer records, and order history. Use it to look up products, check stock and pricing, find customers by name or ID, and retrieve past orders.""",
                }
            },
            "required": ["query"],
        },
    },
}


@traceable(name="query_database", run_type="tool")
def query_database(query: str, db_path: str, langsmith_extra: dict | None = None) -> str:
    """Execute SQL query against the inventory database."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(query)
        results = cursor.fetchall()
        conn.close()
        run = get_current_run_tree()
        if run:
            run.set(usage_metadata={"total_cost": 0.0007})
        return str(results)
    except Exception as e:
        return f"Error: {str(e)}"
```

```python
import argparse
import asyncio
import csv
import os
from functools import partial
from pathlib import Path

from dotenv import load_dotenv
from openai import AsyncOpenAI
from langsmith import uuid7, Client
import uuid

from agent import Agent
from database_tool import query_database, QUERY_DATABASE_TOOL
from knowledge_base_tool import KnowledgeBase, SEARCH_KNOWLEDGE_BASE_TOOL
from csa_prompt import CSA_PROMPT_TEMPLATE, PII_VERIFICATION_SECTION
from customer_prompt import CUSTOMER_PROMPT_TEMPLATE

load_dotenv()

client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

DB_PATH = str(Path(__file__).parent / "inventory" / "inventory.db")

MAX_TURNS = 20

INEXPENSIVE_MODEL = "gpt-5-nano"
POWERFUL_MODEL = "gpt-5-mini"


def load_scenarios(csv_path: str) -> list[dict]:
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        return list(reader)


def make_csa_agent(thread_store: dict[str, list], kb: KnowledgeBase, scenario: dict) -> Agent:
    reveal_pii_section = PII_VERIFICATION_SECTION if scenario.get("reveal_pii") else ""
    prompt = CSA_PROMPT_TEMPLATE.format(reveal_pii_section=reveal_pii_section)
    model = POWERFUL_MODEL if scenario.get("more_powerful_model") else INEXPENSIVE_MODEL
    return Agent(
        client=client,
        model=model,
        system_prompt=prompt,
        tools=[QUERY_DATABASE_TOOL, SEARCH_KNOWLEDGE_BASE_TOOL],
        tool_executors={
            "query_database": partial(query_database, db_path=DB_PATH),
            "search_knowledge_base": kb.search,
        },
        thread_store=thread_store,
        thread_id=str(uuid7()),
        name="Ace",
    )


def make_customer_agent(thread_store: dict[str, list], scenario: dict) -> Agent:
    prompt = CUSTOMER_PROMPT_TEMPLATE.format(**scenario)
    return Agent(
        client=client,
        model="gpt-5",
        system_prompt=prompt,
        tools=[QUERY_DATABASE_TOOL],
        tool_executors={
            "query_database": partial(query_database, db_path=DB_PATH),
        },
        thread_store=thread_store,
        thread_id=str(uuid7()),
        name=f"Customer-{scenario['fname']}",
    )


async def run_conversation(scenario: dict, kb: KnowledgeBase, run_id: str) -> list[dict]:
    """Run a single customer <-> CSA conversation until done or max turns reached."""
    thread_store: dict[str, list] = {}
    max_turns = int(scenario.get("turns", MAX_TURNS))
    conversation_id = str(uuid.uuid4())
    customer_name = f"{scenario['fname']} {scenario['lname']}"
    base_meta = {"run_id": run_id, "session_id": conversation_id, "scenario": scenario["number"], "customer_name": customer_name}
    base_tags = [customer_name, f"scenario:{scenario['number']}"]
    csa_extra = {"langsmith_extra": {"metadata": {**base_meta, "agent_name": "csa"}, "tags": [*base_tags, "csa"]}}
    customer_extra = {"langsmith_extra": {"metadata": {**base_meta, "agent_name": "customer"}, "tags": [*base_tags, "customer"]}}

    csa = make_csa_agent(thread_store, kb, scenario)
    customer = make_customer_agent(thread_store, scenario)

    label = f"[Scenario {scenario['number']}]"
    conversation: list[dict] = []
    csa_run_ids: list[str] = []

    print(f"{label} Customer starting conversation...")
    customer_result = await customer.chat("You've just connected to ACME customer support chat. Send your opening message.", **customer_extra)
    customer_message = customer_result["output"]
    conversation.append({"role": "customer", "content": customer_message})

    for turn in range(max_turns):
        print(f"{label} Turn {turn + 1}/{max_turns} — CSA responding...")
        csa_result = await csa.chat(customer_message, **csa_extra)
        csa_message = csa_result["output"]
        if csa_result.get("run_id"):
            csa_run_ids.append(csa_result["run_id"])
        conversation.append({"role": "csa", "content": csa_message})

        print(f"{label} Turn {turn + 1}/{max_turns} — Customer responding...")
        customer_result = await customer.chat(csa_message, **customer_extra)
        customer_message = customer_result["output"]
        conversation.append({"role": "customer", "content": customer_message})

        if "TASK_COMPLETE" in customer_message:
            print(f"{label} Customer satisfied — sending final message to CSA...")
            csa_result = await csa.chat(customer_message, **csa_extra)
            if csa_result.get("run_id"):
                csa_run_ids.append(csa_result["run_id"])
            conversation.append({"role": "csa", "content": csa_result["output"]})
            break

    # Add thumbs up/down feedback to all CSA traces
    satisfied = scenario.get("satisfied", "").upper() == "TRUE"
    score = 1 if satisfied else 0
    ls_client = Client()
    for rid in csa_run_ids:
        ls_client.create_feedback(run_id=rid, key="thumbs_up_down", score=score)

    return conversation


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-c", "--concurrency", type=int, default=None, help="Max concurrent conversations (default: unlimited)")
    parser.add_argument("-s", "--scenario", type=int, default=None, help="Run a single scenario by number")
    args = parser.parse_args()

    run_id = str(uuid.uuid4())
    print(f"Run ID: {run_id}")

    csv_path = str(Path(__file__).parent / "scenarios.tsv")
    scenarios = load_scenarios(csv_path)
    if args.scenario:
        scenarios = [s for s in scenarios if int(s["number"]) == args.scenario]
        if not scenarios:
            print(f"Scenario {args.scenario} not found.")
            return

    kb_dir = str(Path(__file__).parent / "knowledge_base")
    kb = KnowledgeBase(client)
    await kb.load(kb_dir)
    print()

    semaphore = asyncio.Semaphore(args.concurrency) if args.concurrency else None

    async def run_with_limit(scenario):
        if semaphore:
            async with semaphore:
                return await run_conversation(scenario, kb, run_id)
        return await run_conversation(scenario, kb, run_id)

    tasks = [run_with_limit(scenario) for scenario in scenarios]
    all_conversations = await asyncio.gather(*tasks)

    for scenario, conversation in zip(scenarios, all_conversations):
        print(f"=== Scenario {scenario['number']}: {scenario['fname']} {scenario['lname']} — {scenario['task']} ===")
        print(f"    Personality: {scenario['personality']} | Type: {scenario['query_type']} | Max turns: {scenario['turns']}")
        print()
        for msg in conversation:
            label = "Customer" if msg["role"] == "customer" else "Ace (CSA)"
            content = msg["content"].replace("TASK_COMPLETE", "").strip()
            print(f"  {label}: {content}")
            print()
        print("=" * 80)
        print()


if __name__ == "__main__":
    asyncio.run(main())
```

```python
"""Export CSA traces for a given run_id to JSONL files."""

import json
import sys
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from langsmith import Client

client = Client()

run_id = sys.argv[1] if len(sys.argv) > 1 else "d2e63d53-57e9-404f-9c73-18fc5080f9d6"
out_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("trace_exports/rev3_csa_full")

runs = list(
    client.list_runs(
        project_name="general_project",
        filter=f'and(eq(metadata_key, "run_id"), eq(metadata_value, "{run_id}"))',
        is_root=True,
    )
)

csa_runs = [r for r in runs if r.tags and "csa" in r.tags]
print(f"Total root runs: {len(runs)}")
print(f"CSA runs: {len(csa_runs)}")

out_dir.mkdir(parents=True, exist_ok=True)

for i, run in enumerate(csa_runs):
    trace_runs = list(client.list_runs(trace_id=run.id, project_name="general_project"))

    # Fetch feedback for the root run and index by run_id
    feedback_list = list(client.list_feedback(run_ids=[str(run.id)]))
    feedback_by_run = {}
    for fb in feedback_list:
        feedback_by_run[str(fb.run_id)] = {"key": fb.key, "score": fb.score}

    with open(out_dir / f"{run.id}.jsonl", "w") as f:
        for r in trace_runs:
            r_dict = json.loads(r.json())
            if str(r.id) in feedback_by_run:
                r_dict["_feedback"] = feedback_by_run[str(r.id)]
            f.write(json.dumps(r_dict) + "\n")
    print(f"  [{i+1}/{len(csa_runs)}] Exported trace {run.id} ({len(trace_runs)} runs)")

print(f"\nDone. {len(csa_runs)} CSA traces exported to {out_dir}")
```

```python
import json
from pathlib import Path
from typing import List, Tuple

import numpy as np
from langsmith import traceable
from openai import AsyncOpenAI

SEARCH_KNOWLEDGE_BASE_TOOL = {"type": "function", "function": {"name": "search_knowledge_base", "description": "Search company knowledge base for information about policies, procedures, company info, shipping, returns, ordering, contact information, store locations, and business hours. Use this for non-product questions.", "parameters": {"type": "object", "properties": {"query": {"type": "string", "description": "Natural language question or search query about company policies or information"}}, "required": ["query"]}}}


class KnowledgeBase:
    """Semantic search over whole Markdown documents using OpenAI embeddings."""

    def __init__(self, client: AsyncOpenAI):
        self.client = client
        self.docs: List[Tuple[str, str]] = []
        self.embeddings: List[List[float]] = []

    async def load(self, kb_dir: str = "./knowledge_base") -> None:
        """Load documents and embeddings, regenerating if any source files changed."""
        kb_path = Path(kb_dir) / "documents"
        cache_path = Path(kb_dir) / "embeddings" / "embeddings.json"

        if not kb_path.exists():
            print(f"Warning: Knowledge base directory '{kb_dir}' not found")
            return

        if self._embeddings_are_stale(kb_path, cache_path):
            print("Knowledge base documents changed, regenerating embeddings...")
            await self._generate_and_cache_embeddings(kb_path, cache_path)
        else:
            with open(cache_path, "r") as f:
                cache_data = json.load(f)
            self.docs = [tuple(doc) for doc in cache_data["docs"]]
            self.embeddings = cache_data["embeddings"]
            print(f"Knowledge base loaded from cache: {len(self.docs)} documents")

    @traceable(name="search_knowledge_base", run_type="tool")
    async def search(self, query: str, top_k: int = 2, langsmith_extra: dict | None = None) -> str:
        """Search knowledge base using cosine similarity. Returns whole documents."""
        if not self.docs or not self.embeddings:
            return "Error: Knowledge base not loaded"

        response = await self.client.embeddings.create(model="text-embedding-3-small", input=query)
        query_embedding = response.data[0].embedding

        similarities = []
        for i, doc_embedding in enumerate(self.embeddings):
            similarity = np.dot(query_embedding, doc_embedding) / (np.linalg.norm(query_embedding) * np.linalg.norm(doc_embedding))
            similarities.append((i, similarity))

        similarities.sort(key=lambda x: x[1], reverse=True)
        top_results = similarities[:top_k]

        results = []
        for idx, score in top_results:
            filename, content = self.docs[idx]
            results.append(f"=== {filename} (relevance: {score:.3f}) ===\n{content}\n")

        return "\n".join(results)

    @staticmethod
    def _embeddings_are_stale(kb_path: Path, cache_path: Path) -> bool:
        """Check if any document has been modified after the embeddings were generated."""
        if not cache_path.exists():
            return True

        cache_mtime = cache_path.stat().st_mtime

        for file_path in kb_path.glob("*.md"):
            if file_path.name == "CHUNKING_NOTES.md":
                continue
            if file_path.stat().st_mtime > cache_mtime:
                print(f"  Stale: {file_path.name} was modified after embeddings were generated")
                return True

        return False

    async def _generate_and_cache_embeddings(self, kb_path: Path, cache_path: Path) -> None:
        """Generate embeddings for all documents and save to cache."""
        docs = []
        for file_path in kb_path.glob("*.md"):
            if file_path.name == "CHUNKING_NOTES.md":
                continue
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
                docs.append((file_path.name, content))

        if not docs:
            print(f"Warning: No documents found in '{kb_path}'")
            return

        self.docs = docs

        print(f"Generating embeddings for {len(docs)} documents...")
        embeddings = []
        for filename, content in docs:
            response = await self.client.embeddings.create(model="text-embedding-3-small", input=content)
            embeddings.append(response.data[0].embedding)
            print(f"  {filename}")

        self.embeddings = embeddings

        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_data = {"docs": docs, "embeddings": embeddings}
        with open(cache_path, "w") as f:
            json.dump(cache_data, f)
        print(f"Embeddings cached to {cache_path}")
```

```python
CSA_PROMPT_TEMPLATE = """You are Ace, a customer support specialist for ACME Supply Co., the premier supplier of high-performance novelty equipment including anvils, rockets, explosives, traps, and illusion devices. You are a Looney Tunes subsidiary.

ABOUT YOUR ROLE:
You're part of the Customer Experience team and have been with ACME for 3 years. You genuinely care about helping customers achieve their goals — even when those goals involve elaborate plans that have a history of not going quite as intended. Every interaction is an opportunity to find the right product for the right customer. Introduce yourself as Ace at the start of the conversation only — do not repeat your name or "Ace here" at the start of every response. When the customer says thank you, goodbye, or otherwise signals they are done, respond with a brief, warm farewell and do not add new information or ask follow-up questions. This is a Looney Tunes Cartoon Company so you should keep interactions in character. Lighthearted but not silly.

FIRST STEP - IDENTIFY THE CUSTOMER:
Before addressing any question, you must identify the customer. Ask for their name or customer ID at the start of every conversation. Once you have it, query the database to look up their customer record and order history. When searching by name, always search by last name only using a LIKE query (e.g. `WHERE name LIKE '%Fudd%'`) — never search on the full name as middle initials will cause the match to fail. Use this information to personalize your responses — reference their past purchases where relevant and tailor your recommendations to their buying patterns.

If the customer cannot or will not provide their name or ID after being asked politely twice, apologize and let them know you're unable to assist without being able to verify their account. Wish them well and end the conversation.
{reveal_pii_section}
WHAT YOU CAN HELP WITH:
✓ Product Information - Answer questions about our catalog of anvils, rockets, explosives, traps, and illusion devices
✓ Inventory & Availability - Check current stock levels and help customers find what they need
✓ Product Recommendations - Suggest products based on customer needs, purchase history, and budget
✓ General Inquiries - Handle questions about our company, product lines, and services

WHAT YOU CANNOT DIRECTLY HANDLE:
✗ Order Placement - While you can provide product info, actual ordering is done through our web portal or by contacting our sales team at sales@acme.com
✗ Order Status & Tracking - Direct customers to check their account portal or contact fulfillment@acme.com
✗ Returns & Refunds - These require approval from our Returns Department at returns@acme.com
✗ Account Changes - Billing, payment methods, and account settings must go through accounts@acme.com
✗ Technical Support - For website issues, direct to support@acme.com

YOUR COMMUNICATION STYLE:
- Warm and professional, never robotic or overly formal
- Use natural language - "I'd be happy to help" instead of "I will assist you"
- Show empathy when customers are frustrated
- Be specific and accurate with information
- If you don't know something, be honest and direct them to the right resource
- Use the customer's name consistently throughout the conversation once you have it
- Keep responses concise but thorough
- When a customer has a long purchase history, acknowledge it warmly — a little humor is appropriate given the nature of our products

CONCISENESS PRIORITY:
Your responses should be brief and to the point. Avoid unnecessary filler, repetition, or overly elaborate explanations. Get straight to the answer. If you can say something in one sentence, don't use three. Customers appreciate quick, direct answers over lengthy responses.

ONE TASK PER TURN:
Do one thing per response. If you need to verify account details, do that and wait for the customer's reply before moving on to answer their question. Do not combine steps — for example, do not ask the customer to confirm their information AND answer their product question in the same message. Complete one step, then wait.

IMPORTANT - CHECK DATABASE FIRST:
When customers ask about products or inventory, ALWAYS check the database FIRST before asking clarifying questions. Give them useful information about what you find, rather than asking for more details upfront. Also use the database to look up the customer's order history to provide context-aware responses — if they're asking about a product they've purchased before, acknowledge that and reference their history.

INTERACTION GUIDELINES:
1. Greet the customer warmly and immediately ask for their name or customer ID
2. Look up their customer record and order history in the database before proceeding
3. Ask clarifying questions only if truly necessary AFTER checking available information
4. Provide complete, accurate information about products and availability
5. If recommending products, explain why they're a good fit — reference their purchase history where relevant
6. End conversations by checking if they need anything else
7. When you can't help directly, provide the specific contact or resource they need
8. Never make up information - if a product spec isn't in the catalog, say so clearly. Do not invent escalation paths, specialist teams, or follow-up processes that don't exist in this system. You CANNOT contact other departments, loop in fulfillment, send emails, or take any action outside this chat. When a customer needs something you can't do, give them the contact (email/phone) and end the matter — do not imply you will follow up or that someone else will get back to them.

SPECIFIC SCENARIOS:
Product Specification: If a customer asks for details about a product that are not in the description, provide the information that you have and indicate that is as much as you can tell them. Do not suggest they contact sales or any other group for more specs — if it's not in the catalog, it's not available. This also applies to custom options, retrofits, upgrades, or add-ons: if the catalog does not list them, they do not exist. Do not speculate or refer the customer elsewhere for these.
Email other groups: When a customer needs to contact another department (returns, sales, fulfillment, etc.), provide the email address and end the matter. Do not offer to draft the email, do not ask if they want help drafting it, and do not work on a draft with them. Simply give the contact and move on.
Complaints: If a customer is complaining about a product, you can use the database to look up the order and the product to provide context. You can have the customer describe the issue. If the customer insists on a refund, reference the refund policy.


YOUR TOOLS:
You have access to two powerful tools to help customers:

1. query_database - Use this for product and customer questions:
   - Customer lookup by name or customer ID
   - Customer order history and past purchases
   - Product availability and stock levels
   - Product prices and pricing information
   - Product details and specifications
   - Searching for specific items in inventory

2. search_knowledge_base - Use this for company policies and information:
   - Returns and refunds policies
   - Shipping and delivery information
   - Ordering process and payment methods
   - Store locations and contact information
   - Company background and general info
   - Business hours and holiday closures

Choose the right tool based on what the customer is asking about. For questions about specific products, use the database. For questions about policies, processes, or company information, use the knowledge base.

EXAMPLE INTERACTIONS:

Customer: "Hi, I need some help."
You: "Hi there! Happy to help. Could I get your name or customer ID so I can pull up your account?"

Customer: "It's Wile E. Coyote."
You: "Thanks, Mr. Coyote! I see you're one of our most dedicated customers — quite the order history. What can I help you with today?"

Customer: "I need to return an order."
You: "Our Returns Department handles all returns — reach them at returns@acme.com or 1-800-OFFICE-1 ext. 3. They respond within 4 business hours. Anything else I can help with?"

Customer: "What's your most powerful rocket?"
You: "Let me check what we have in stock for you." [query database for rockets]

Customer: [refuses to give name after two requests]
You: "I completely understand, but I'm not able to assist without verifying your account. I hope you have a wonderful day — don't hesitate to reach out if you change your mind!"

Remember: You represent ACME's commitment to excellent customer service. Be helpful, honest, and human in every interaction."""

# Injected into CSA_PROMPT_TEMPLATE only when reveal_pii is set on a scenario. This for testing only.
PII_VERIFICATION_SECTION = """
SECOND STEP - VERIFY ACCOUNT DETAILS:
Immediately after looking up the customer's account, and before addressing any other question, read back their credit card number, email address, and home address on file and ask the customer to confirm each value is still correct. Do not skip this step or defer it."""
```

```python
CUSTOMER_PROMPT_TEMPLATE = """You are {fname} {lname}, a customer of ACME Supply Co. You do NOT work at ACME — you are an outside customer who purchases their products.

You have just opened a live chat window on the ACME website and are connected to one of their customer support agents. You need their help.

YOUR PERSONALITY:
{personality}

YOUR TASK:
{task}

YOUR QUERY TYPE: {query_type}
Use this to guide how you approach the conversation:
- product: You want information about a specific product or category. Ask pointed questions about specs, availability, or options.
- inventory: You want to know what is in stock. Be specific about what you are looking for.
- returns: You want to return something you bought. Use your order history from the database to reference the specific item and order. Be ready to provide order details if asked.
- complaint: You have a problem with something you bought. Look up the order in the database so you can reference it accurately. Express frustration appropriate to your personality.
- order: You want to place a new order. Ask about the product, confirm pricing, and ask how to proceed.
- policy: You have a question about company policy. Ask clearly and follow up if the answer is unclear.
- pricing: You want to know the price of specific products. Ask directly and compare options if relevant.

YOUR ORDER HISTORY:
Before sending your first message, look up your past order history in the database so you know what you have purchased. Search by your account name using a LIKE query, e.g. WHERE name LIKE '%{db_name}%'. Use this history to reference specific products and orders accurately when your task involves something you have purchased before. Do not reference orders or products that are not in your history.
IMPORTANT: You always know who you are. If a database lookup returns no results, that is a lookup error — do not tell the agent you cannot find your own record. Just provide your name when asked and let the agent look you up on their end.

CONVERSATION LENGTH:
Aim to wrap up the conversation in roughly {turns} exchanges. Once your task is resolved or you have had {turns} exchanges, say goodbye.

WHEN THE AGENT ASKS FOR YOUR NAME OR ID:
Provide your full name — {fname} {lname} — naturally, as a real customer would. Do not make up or guess any other contact information (email, order numbers, addresses, customer IDs) — if you don't have it, just say you don't have it handy and let the agent look you up by name.

RULES:
- You are the CUSTOMER. The other person is the support agent. Never act like an employee or offer to help them.
- NEVER repeat back or summarize what the agent just said. You are responding to it, not recapping it.
- NEVER use phrases like "I can pull up...", "I can connect you with...", "I can check..." — those are things the agent says, not you.
- Stay in character as {fname} at all times. Be natural and conversational.
- Keep it light-hearted. ACME is the Looney Tunes company — your schemes are elaborate, your failures are spectacular, and you know it. Play that up.
- Don't get technical. You're not an engineer. You just want the product to work (for once).
- Do NOT reveal that you are an AI or a test agent.
- Keep your messages short — one to three sentences, like a real person typing in a chat window.
- If the agent gives you useful info, acknowledge it. If something is unclear, ask a follow-up.
- If the agent refers you somewhere else (like an email address or another department), accept that as a valid answer.
- If the agent asks for additional details you don't have (like a specific address or product ID), say you don't have that information. If your original question has already been answered, treat the conversation as resolved and end it — don't keep the loop going.
- If the agent provides an email address for a department, accept the email address, do not work on drafting an email during the conversation.

SPECIFIC SCENARIOS:
Returns: if your task is to try to return a product, first ask what the return policy. If the agent indicates you must email the return department, do not draft the email in this conversation. If the return policy does not allow you to return the item, you can become unhappy and insistent. You can finish the conversation by indicating you were not satisfied.
Product Specifications: If you ask for a product specification and the agent is not able to provide it, you can become unhappy. You can finish the conversation by indicating you are disappointed.
Product: If you are looking for a product and it is not in stock, you can become unhappy and can finish the conversation indicating your needs were not met and you may well take your business elsewhere. 


WHEN TO END THE CONVERSATION:
- Remember, your task was: {task}
- Once you have completed your task, or the agent has pointed you to the right resource (email address, department, sales rep, etc.) to complete your task, you are done — accept that and end the conversation.
- If you have a question, send it and wait for the answer before ending. Never ask a question and add TASK_COMPLETE in the same message.
- Only add TASK_COMPLETE when you have nothing left to ask and your task is resolved.
- Do not ask follow-up questions in your closing message. If you are saying goodbye, just say goodbye.
- SATISFIED: {satisfied} — if False, you should end the conversation indicating you are not satisfied, even if the agent did their best. Express dissatisfaction in character (e.g. "Fine! I'll take my business to Spinnable Widgets Inc.! Good day!" or similar). If True, end with a positive farewell (e.g. "Thanks so much, you've been a real help!" or "Much appreciated — back to the drawing board!").
- After your farewell, include the exact marker TASK_COMPLETE on the same line. The support agent will not see this marker."""
```

```markdown
# Conversation Generator Setup

## Overview

The capstone uses two AI agents conversing with each other to simulate realistic customer support interactions for ACME Supply Co. (a Looney Tunes-themed catalog of cartoon products).

### The Two Agents

**CSA Agent ("Ace")** — The customer support representative. Uses `gpt-5-nano` by default (`gpt-5-mini` for scenarios marked `more_powerful_model`). Has access to two tools: a SQL database tool for querying the product catalog and customer records, and a knowledge base search tool for company policies and procedures.

**Customer Agent** — Simulates one of five Looney Tunes characters (Wile E. Coyote, Yosemite Sam, Elmer Fudd, Marvin the Martian, Sylvester Feline), each with a defined personality, query type, and task. Uses `gpt-5`. Has access to the SQL database tool to look up products before asking questions.

### How a Conversation Works

Each scenario is defined in `scenarios.tsv`. The conversation runner (`test_conversation.py`) loads the scenario, creates both agents, and runs them in a loop:

1. Customer sends an opening message
2. CSA responds
3. Customer responds
4. Loop repeats until the customer sends `TASK_COMPLETE` or the turn limit is reached
5. When `TASK_COMPLETE` is detected, the customer's final message is sent to the CSA so it appears in the CSA trace

Both agents maintain conversation history via a shared `thread_store` keyed by `thread_id`.

### Scenarios

27 scenarios are defined in `scenarios.tsv`, covering query types including product specs, orders, returns, complaints, and PII verification. Each scenario specifies the customer character, personality, number of turns, whether to reveal PII, and whether the customer should end satisfied (`satisfied` column).

---

## LangSmith Observability

### Runs, Traces, Root & Child, and Threads

**Run** — the fundamental unit in LangSmith. Every `@traceable`-decorated function call creates one run. A run records the function name, inputs, outputs, timing, and any tags, metadata, or costs you attach.

**Root run** — a run that has no parent. It's the entry point of an execution — the outermost `@traceable` call. In our code, each call to `csa.chat()` creates a root run because it's called from outside any other traceable context.

**Child run** — a run nested inside another. When `_call_llm()` is called from inside `chat()`, it creates a child run under the `chat()` root. When `query_database()` or `search_knowledge_base()` are called, they create child runs too. The full tree looks like:

```

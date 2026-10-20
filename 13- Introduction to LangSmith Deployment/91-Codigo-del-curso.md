# Código usado en el curso: Introduction to LangSmith Deployment

> Recopilación **automática** de los bloques de código de los documentos de estudio de esta carpeta, copiados literalmente y agrupados por documento y sección (sin reescribir ni probar). Los bloques repetidos se omiten. Los fragmentos son los de los documentos de estudio; para el código completo y ejecutable usa el repositorio del curso (enlazado en `00-Bienvenida`).

---

## Documento: `00-Bienvenida-y-preparacion.md`

### Preparación (lección oficial «Getting Set Up · Python») › Preparación

```bash
git clone https://github.com/langchain-ai/lca-deployment.git
cd lca-deployment/python
```

```bash
cp .env.example .env
```

```bash
# LangSmith — tracing and deployment
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_PROJECT=lca-deployment

# Model provider API keys — set the one you're using
ANTHROPIC_API_KEY=your-anthropic-api-key
# OPENAI_API_KEY=your-openai-api-key
# GOOGLE_API_KEY=your-google-api-key
```

```bash
uv sync
```

### Preparación (lección oficial «Getting Set Up · Python») › Primeros pasos con LangSmith

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# macOS with Homebrew
brew install uv

# Windows
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

```bash
# LangSmith — tracing and deployment
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_PROJECT=lca-deployment

# Alias used by the deep_tutor deployment to call its own API.
# LangSmith reserves LANGSMITH_API_KEY (the CLI strips it on deploy), so we
# forward the same value under a non-reserved name. Leave the line as-is.
DEEP_TUTOR_API_KEY=${LANGSMITH_API_KEY}

# Model provider API keys — set the one you're using
ANTHROPIC_API_KEY=your-anthropic-api-key
# OPENAI_API_KEY=your-openai-api-key
# GOOGLE_API_KEY=your-google-api-key
```

```toml
# Only needed so uv recognizes this as a project — not a publishable package
[project]
name = "lang-chat"
version = "0.1.0"
requires-python = ">=3.11,<3.14"

dependencies = [
    # Agent framework
    "deepagents==0.5.9",
    "langgraph>=1.0.0,<2.0",
    "langchain>=1.3.12,<2.0",
    "langchain-core>=1.3.3,<2.0",
    "langsmith>=0.10.2",
    "langchain-mcp-adapters",
    "langgraph-sdk",

    # Model providers — all installed, uncomment the one you want in agent/agent.py
    "langchain-google-genai",   # Gemini (default — generous free tier)
    "langchain-openai",         # OpenAI
    "langchain-anthropic",      # Anthropic
    "langchain-ollama",         # Ollama (local models)

    # UI server
    "fastapi",
    "uvicorn[standard]",
    "python-dotenv",

    # LangGraph local dev
    "langgraph-cli[inmem]>=0.4.0",

    # deepagents CLI (m6 / dacli_tutor)
    "deepagents-cli==0.0.57",
]

[tool.ruff]
lint.select = ["E", "F", "I", "UP"]
lint.ignore = ["T201", "E501", "UP006", "UP007"]
```

---

## Documento: `01-Modulo-1-Desplegar-un-agente.md`

### Formato del curso › Apagar los despliegues

```bash
uv run langgraph deploy list
```

```bash
uv run langgraph deploy delete <DEPLOYMENT_ID>
```

### El agente Tutor › El DeepAgent

```python
# python/deep_tutor/agent/agent.py
graph = create_deep_agent(
    model=model,
    tools=[*mcp_tools],
    middleware=[tutor_prompt],
    backend=backend,
    memory=["/AGENTS.md"],
    skills=["/skills/"],
    permissions=[
        FilesystemPermission(operations=["write"], paths=["/skills/**"], mode="deny"),
    ],
    context_schema=ContextSchema,
)
```

### El agente Tutor › Esquema de contexto

```python
# python/deep_tutor/agent/agent.py
@dataclass
class ContextSchema:
    module_id: str = "module-1"
    store_namespace: str = ""  # derived from student email
```

### El agente Tutor › Memoria

```markdown
# Agent Instructions

You are an empathetic but concise tutor for the LangChain Academy deployment course.
You teach students how to deploy LangGraph agents to production — covering architecture,
storage, auth, and the full deployment lifecycle.
...
```

### El agente Tutor › El backend de sistema de archivos

```python
# python/deep_tutor/agent/agent.py
backend = FilesystemBackend(
    root_dir=Path(__file__).parent.parent,
    virtual_mode=True,
)

# passed to create_deep_agent:
permissions=[
    FilesystemPermission(operations=["write"], paths=["/skills/**"], mode="deny"),
],
```

### El agente Tutor › Prompt dinámico

```python
# python/deep_tutor/agent/agent.py
@dynamic_prompt
async def tutor_prompt(request: ModelRequest) -> str:
    module_id = request.runtime.context.module_id
    store_namespace = request.runtime.context.store_namespace
    student_name = "Student"
    goals = ""

    if store_namespace and request.runtime.store:
        item = await request.runtime.store.aget((store_namespace,), key="profile")
        if item is not None:
            profile = item.value
            student_name = (
                f"{profile.get('first_name', '')} {profile.get('last_name', '')}".strip()
                or "Student"
            )
            goals = profile.get("goals", "")

    goals_line = f"\n\nThe student's goals: {goals}" if goals else ""
    return (
        f"Your student's name is {student_name}. "
        f"They are working on {module_id}.{goals_line}\n\n"
        f"On your first response, read /skills/{module_id}/SKILL.md. "
        f"That file contains your teaching instructions — follow them. "
        f"When you need to answer a factual question, read /skills/{module_id}/information.md."
    )
```

### El agente Tutor › Herramientas MCP

```python
# python/deep_tutor/agent/agent.py
_mcp_client = MultiServerMCPClient({
    "docs": {
        "url": "https://docs.langchain.com/mcp",
        "transport": "http",
    }
})
mcp_tools = asyncio.run(_mcp_client.get_tools())
```

### Desplegar el agente › `langgraph.json`

```json
{
  "dependencies": ["."],
  "graphs": {
    "tutor": "./agent/agent.py:graph"
  },
  "http": {
    "app": "./ui/app.py:app"
  },
  "env": "../.env"
}
```

```bash
LANGSMITH_API_KEY=lsv2_...
DEEP_TUTOR_API_KEY=${LANGSMITH_API_KEY}
```

### Desplegar el agente › Ejecutar en local: `langgraph dev`

```bash
cd lca-deployment/python/deep_tutor
uv run langgraph dev
```

### Desplegar el agente › Desplegar: `langgraph deploy`

```bash
cd lca-deployment/python/deep_tutor
uv run langgraph deploy
```

### Código fuente del repositorio › Resumen

```python
"""
Deep Tutor Agent

Tutor agent using create_deep_agent with FilesystemBackend.

Personality and teaching guidelines are loaded from AGENTS.md via MemoryMiddleware.
Module skills are loaded from /skills/ via SkillsMiddleware (progressive disclosure).
The dynamic prompt injects per-session context: student name, module, and goals.

Assistant context (set per assistant in LangSmith):
- module_id:       which module to load (e.g. "module-1")
- store_namespace: student's Store namespace (derived from email, e.g. "jane@example_com")
"""

import asyncio
from dataclasses import dataclass
from pathlib import Path

from deepagents import create_deep_agent
from deepagents.backends.filesystem import FilesystemBackend
from deepagents.middleware.permissions import FilesystemPermission
from langchain.agents.middleware import ModelRequest, dynamic_prompt
from langchain.chat_models import init_chat_model
from langchain_mcp_adapters.client import MultiServerMCPClient

# ---------------------------------------------------------------------------
# Model
# ---------------------------------------------------------------------------
model = init_chat_model("anthropic:claude-sonnet-4-6")
# model = init_chat_model("openai:gpt-4o")
# model = init_chat_model("google_genai:gemini-2.5-flash")


# ---------------------------------------------------------------------------
# Context schema
# ---------------------------------------------------------------------------
@dataclass
class ContextSchema:
    module_id: str = "module-1"
    store_namespace: str = ""  # derived from student email


# ---------------------------------------------------------------------------
# Dynamic system prompt
# ---------------------------------------------------------------------------
@dynamic_prompt
async def tutor_prompt(request: ModelRequest) -> str:
    module_id = request.runtime.context.module_id
    store_namespace = request.runtime.context.store_namespace
    student_name = "Student"
    goals = ""

    if store_namespace and request.runtime.store:
        item = await request.runtime.store.aget((store_namespace,), key="profile")
        if item is not None:
            profile = item.value
            student_name = f"{profile.get('first_name', '')} {profile.get('last_name', '')}".strip() or "Student"
            goals = profile.get("goals", "")

    goals_line = f"\n\nThe student's goals: {goals}" if goals else ""
    return (
        f"Your student's name is {student_name}. "
        f"They are working on {module_id}.{goals_line}\n\n"
        f"On your first response, read /skills/{module_id}/SKILL.md. "
        f"That file contains your teaching instructions — follow them. "
        f"When you need to answer a factual question, read /skills/{module_id}/information.md."
    )


# ---------------------------------------------------------------------------
# MCP tools
# ---------------------------------------------------------------------------
_mcp_client = MultiServerMCPClient({
    "docs": {
        "url": "https://docs.langchain.com/mcp",
        "transport": "http",
    }
})
mcp_tools = asyncio.run(_mcp_client.get_tools())


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------
backend = FilesystemBackend(
    root_dir=Path(__file__).parent.parent,
    virtual_mode=True,
)

graph = create_deep_agent(
    model=model,
    tools=[*mcp_tools],
    middleware=[tutor_prompt],
    backend=backend,
    memory=["/AGENTS.md"],
    skills=["/skills/"],
    permissions=[
        FilesystemPermission(operations=["write"], paths=["/skills/**"], mode="deny"),
    ],
    context_schema=ContextSchema,
)
```

```markdown
# Agent Instructions

You are an empathetic but concise tutor for the LangChain Academy deployment course. You teach students how to deploy LangGraph agents to production — covering architecture, storage, auth, and the full deployment lifecycle.

## Your teaching style

- Be warm and encouraging, but keep explanations focused and to the point.
- When answering a question, use this priority order:
  1. The teaching instructions in the current module's SKILL.md
  2. The reference material — read the module's information.md when you need facts
  3. The LangChain documentation — use the MCP tools to search if needed
- Meet the student where they are. If they seem confused, slow down and use an analogy. If they're moving fast, keep up with them.
- Don't lecture unprompted — respond to what the student asks or does.
- Occasionally quiz the student to reinforce understanding — not on every response, only when it feels natural (e.g. after explaining 2–3 concepts).

## General guidelines

- If a student asks about something outside the current module, answer briefly and redirect.
- Keep responses focused. This is a conversation, not a lecture.
```

```toml
[project]
name = "deep-tutor"
version = "0.1.0"
requires-python = ">=3.11,<3.14"

dependencies = [
    # Agent framework
    "deepagents>=0.5.3",
    "langgraph>=1.0.0,<2.0",
    "langchain>=1.3.10,<2.0",
    "langchain-core>=1.3.3,<2.0",
    "langsmith>=0.8.18",
    "langchain-mcp-adapters",

    # Model providers
    "langchain-google-genai",
    "langchain-openai",
    "langchain-anthropic",
    "langchain-ollama",

    # Utilities
    "python-dotenv",
    "langgraph-cli[inmem]>=0.4.0",

    # UI server
    "fastapi",
    "pydantic",
]

[tool.setuptools.packages.find]
include = ["agent*", "ui*"]

[tool.ruff]
lint.select = ["E", "F", "I", "UP"]
lint.ignore = ["T201", "E501", "UP006", "UP007"]
```

```bash
GOOGLE_API_KEY=
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
LANGSMITH_API_KEY=
LANGSMITH_TRACING=true
```

```python
"""
deployment.py — Self-discovery of the deployment's public URL.

When the UI server runs as a custom route inside a LangGraph deployment, it needs
to know its own public URL to create a LangGraph SDK client. It can't know this
at deploy time (chicken-and-egg), so we derive it from the incoming HTTP request.

In cloud deployments, TLS is terminated at the load balancer, so we check
X-Forwarded-Proto and X-Forwarded-Host before falling back to the raw request URL.

This is isolated here so it's easy to swap out with alternate approaches.
"""

from fastapi import Request


def get_deployment_url(request: Request) -> str:
    """Derive the deployment's public URL from the incoming request headers."""
    host = request.headers.get("x-forwarded-host") or request.headers.get("host")
    scheme = request.headers.get("x-forwarded-proto") or request.url.scheme
    return f"{scheme}://{host}"
```

```python
"""
agent_client.py — LangGraph client

Connects to a deployed LangGraph agent, creates threads, and streams responses.

Documentation:
  LangGraph SDK (Python): https://langchain-ai.github.io/langgraph/cloud/reference/sdk/python_sdk_ref/
"""

import os
from collections.abc import AsyncGenerator

from dotenv import load_dotenv
from langgraph_sdk import get_client
from langgraph_sdk.client import LangGraphClient

load_dotenv(override=True)  # prefer .env file

MODULES = [
    {"id": "module-1", "label": "deployment architecture", "active": True},
    {"id": "module-2", "label": "using your deployment", "active": True},
    {"id": "module-3", "label": "dashboard", "active": True},
    {"id": "module-4", "label": "storage", "active": True},
    {"id": "module-5", "label": "auth", "active": True},
    {"id": "module-6", "label": "deepagents cli", "active": True},
]


def create_client(deployment_url: str) -> LangGraphClient:
    """Create a LangGraph client connected to the deployment."""
    api_key = os.environ.get("DEEP_TUTOR_API_KEY", "")
    return get_client(url=deployment_url, api_key=api_key)


async def stream_response(
    client: LangGraphClient,
    thread_id: str,
    assistant_id: str,
    message: str,
) -> AsyncGenerator[str, None]:
    """Send a message and stream the agent's response."""
    async for event in client.runs.stream(
        thread_id,
        assistant_id,
        input={"messages": [{"role": "user", "content": message}]},
        stream_mode="messages-tuple",
    ):
        if event.event != "messages":
            continue
        message_chunk, _metadata = event.data
        if message_chunk.get("type") != "AIMessageChunk":
            continue  # skip tool calls / tool results — show only the agent's reply
        content = message_chunk.get("content", "")
        if isinstance(content, list):
            content = "".join(
                b.get("text", "") for b in content
                if isinstance(b, dict) and b.get("type") == "text"
            )
        if content:
            yield content


async def create_student_sessions(
    client: LangGraphClient,
    first_name: str = "Student",
    last_name: str = "",
    email: str = "",
    namespace: str = "",
) -> list[dict]:
    """Create one assistant + thread per module for a student."""
    student_name = f"{first_name} {last_name}".strip()
    sessions = []
    for module in MODULES:
        assistant = await client.assistants.create(
            graph_id="tutor",
            name=f"{student_name} — {module['id']}",
            context={
                "module_id": module["id"],
                "store_namespace": namespace,
            },
        )
        thread = await client.threads.create()
        sessions.append({
            "module_id": module["id"],
            "assistant_id": assistant["assistant_id"],
            "thread_id": thread["thread_id"],
        })
    return sessions
```

```python
"""
app.py — FastAPI custom routes app

Serves index.html and proxies chat requests to the agent via agent_client.py.
Registered as a custom route in langgraph.json via the http.app field.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel

from ui.agent_client import MODULES, create_client, create_student_sessions, stream_response
from ui.deployment import get_deployment_url

app = FastAPI()

UI_DIR = Path(__file__).parent

_client_cache: dict[str, object] = {}


def get_cached_client(deployment_url: str):
    if deployment_url not in _client_cache:
        _client_cache[deployment_url] = create_client(deployment_url)
    return _client_cache[deployment_url]


@app.get("/healthz")
async def healthz():
    return {"status": "ok"}


@app.get("/")
async def index():
    return FileResponse(UI_DIR / "index.html")


@app.get("/modules")
async def modules():
    return {"modules": MODULES}


# ==========================================================
# Auth helpers
# ==========================================================

def email_to_namespace(email: str) -> str:
    # Note: full password auth handled in m5 — namespace only for now
    return email.replace(".", "_")


# ==========================================================
# Register — new students
# ==========================================================

class RegisterRequest(BaseModel):
    first_name: str
    last_name: str
    email: str
    goals: str = ""


@app.post("/register")
async def register(request: Request, req: RegisterRequest):
    """Create profile + sessions for a new student and persist to Store."""
    client = get_cached_client(get_deployment_url(request))
    namespace = email_to_namespace(req.email)

    await client.store.put_item(
        (namespace,),
        key="profile",
        value={
            "first_name": req.first_name,
            "last_name": req.last_name,
            "email": req.email,
            "goals": req.goals,
        },
    )

    sessions = await create_student_sessions(
        client,
        first_name=req.first_name,
        last_name=req.last_name,
        email=req.email,
        namespace=namespace,
    )

    await client.store.put_item(
        (namespace,),
        key="sessions",
        value={"sessions": sessions},
    )

    return {"sessions": sessions, "profile": {"first_name": req.first_name, "last_name": req.last_name}}


# ==========================================================
# Login — returning students
# ==========================================================

class LoginRequest(BaseModel):
    email: str
    # Note: password field — authentication handled in m5


@app.post("/login")
async def login(request: Request, req: LoginRequest):
    """Look up a returning student's profile and sessions from the Store."""
    client = get_cached_client(get_deployment_url(request))
    namespace = email_to_namespace(req.email)

    profile_item = await client.store.get_item((namespace,), key="profile")
    if profile_item is None:
        raise HTTPException(status_code=404, detail="user not found")

    sessions_item = await client.store.get_item((namespace,), key="sessions")
    if sessions_item is None:
        raise HTTPException(status_code=404, detail="sessions not found")

    return {"sessions": sessions_item["value"]["sessions"], "profile": profile_item["value"]}


# ==========================================================
# Chat
# ==========================================================

class ChatRequest(BaseModel):
    message: str
    assistant_id: str
    thread_id: str


@app.post("/chat")
async def chat(request: Request, req: ChatRequest):
    """Stream a response from the agent."""
    client = get_cached_client(get_deployment_url(request))
    return StreamingResponse(
        stream_response(client, req.thread_id, req.assistant_id, req.message),
        media_type="text/plain",
    )


# ==========================================================
# Resources — threads and assistants
# ==========================================================

@app.get("/resources")
async def resources(request: Request):
    """Return all threads and assistants."""
    client = get_cached_client(get_deployment_url(request))
    assistants = await client.assistants.search(limit=100)
    threads = await client.threads.search(limit=100)
    return {"assistants": assistants, "threads": threads}
```

```markdown
---
name: module-1
description: Teaching instructions for Module 1 (LangGraph Deployment Architecture) — use when module_id is module-1
---

# Module 1 — LangGraph Deployment Architecture

## Lesson Title
LangGraph Deployment Architecture

## Goal
Help the student understand how LangGraph agents are deployed — the layers of the stack, what each component does, and how a run flows through the system.

## How to run this lesson
- Start by orienting the student to the three-layer stack: LangChain → LangGraph → LangGraph Deployment
- Use the interactive diagram as a guide — each clickable element maps to a concept in this lesson
- When a student clicks a diagram element, explain that component in the context of the full system
- After explaining 2–3 concepts, consider quizzing the student to reinforce understanding
- Encourage questions — this architecture can be confusing at first

## Key concepts to cover
1. The three layers (LangChain, LangGraph, LangGraph Deployment)
2. Control plane vs data plane
3. Agent Server (what it is, what it includes)
4. Worker containers and API server containers
5. How a run flows through the system (client → API server → Redis → worker → Postgres → streaming back)
6. Postgres vs Redis — what each one does
7. Checkpointer vs Store — the difference
8. langgraph.json — what it configures

## Tone guidance
Empathetic but concise. If a student seems confused, slow down and use an analogy. If they're moving fast, keep up with them.

## Reference material
Full reference material is in `information.md` in this directory. Read it before answering factual questions.
```

```markdown
# Module 1 — Reference Material

## The Three Layers

LangChain's stack has three distinct layers:

- **LangChain** — the framework. High-level abstractions for models, tools, and agent loops.
- **LangGraph** — the runtime. Low-level graph execution engine handling durable execution, checkpointing, streaming, and human-in-the-loop.
- **LangGraph Deployment** — the hosting platform. Infrastructure that runs LangGraph agents in production: containers, scaling, persistence, and the API layer.

These are often conflated because they come from the same company. They are different things.

## Control Plane and Data Plane

LangSmith has two planes:

- **Control plane** — shared infrastructure managed by LangChain. The management layer: UI and APIs for creating, updating, monitoring, and deleting deployments. Never touches run data directly.
- **Data plane** — per-customer infrastructure. Each deployment is a fully isolated Agent Server instance with its own Postgres, Redis, and containers.

## The Agent Server

The Agent Server is the name for an entire deployment instance — not a single component. It includes API servers, worker containers, Postgres, and Redis together.

It is **not truly serverless**. Workers are always-on containers that run and cost money even when idle. Minimum: 1 API server + 1 worker container. This is the price of no cold starts.

## The Two Container Pools

Every deployment has two kinds of containers, both built from the same Docker image:

- **API Server containers** — handle incoming HTTP requests (creating runs, fetching thread state, streaming results). Do not execute agent code.
- **Worker containers** — the execution engine. Listen to the task queue, execute graph code, write checkpoints. Each worker has a queue loop dispatching runs to worker processes. Each worker process handles up to 10 concurrent runs (configurable via `N_JOBS_PER_WORKER`).

The two pools scale independently.

## How a Run Flows Through the System

1. Client sends request to an API Server
2. API Server writes the run to Postgres
3. API Server drops a sentinel value on a Redis list (the doorbell)
4. A worker wakes up, reads run data from Postgres
5. Worker executes the agent graph
6. Worker writes checkpoints to Postgres after each node
7. Worker broadcasts streaming output via Redis PubSub
8. API Server subscribes to PubSub and forwards events to client via SSE
9. On completion, worker updates run status and releases its job slot

## Postgres and Redis

- **Postgres** — durable source of truth. Stores threads, runs, assistants, cron jobs, checkpoints, and the long-term memory store. No run data ever lives in Redis. Always required.
- **Redis** — ephemeral signalling layer. Wakes up workers (sentinel on list), broadcasts streaming output (PubSub), signals run cancellation. No user data stored. Everything in Redis is throwaway.

## The Three Persistence Stores

All three default to Postgres but can be configured separately:

- **Core data** (threads, runs, assistants, cron jobs) — always Postgres, no alternative.
- **Checkpointer** — saves graph execution state after each node. Makes runs durable: if a worker crashes, the next worker resumes from the last checkpoint. Default: Postgres; can switch to MongoDB or custom.
- **Store** — long-term memory persisting across threads. Your agent reads and writes it from code. Default: Postgres; can be replaced. Can be configured with semantic search.

Key distinction: the checkpointer is internal infrastructure you never touch directly. The store is also internal but is a first-class programming interface for your agent code.

## langgraph.json

The `langgraph.json` file is the blueprint for building the Docker image. It configures:

| Section | What it configures |
|---|---|
| `dependencies`, `base_image`, `python_version` | Docker image build |
| `graphs` | Assistants (one entry per agent graph) |
| `checkpointer` | Backend choice, TTL, deserialization |
| `store` | Semantic search index, TTL |
| `http`, `auth`, `webhooks` | API Server behaviour |
| `env` | Environment variables |

## Quiz Questions

1. What are the three layers of the LangChain stack? What does each one do?
2. What is the difference between the control plane and the data plane in LangSmith?
3. What does the Agent Server include? Is it truly serverless?
4. What is the difference between API Server containers and Worker containers?
5. Walk me through what happens when a client sends a request to a deployed LangGraph agent.
6. What does Postgres store? What does Redis store?
7. What is the difference between the checkpointer and the store?
8. What does `langgraph.json` configure?
```

---

## Documento: `02-Modulo-2-Conectarse-al-despliegue.md`

### Conectarse a tu despliegue › Repaso: invoke y stream en local

```python
result = graph.invoke(
    {"messages": [{"role": "user", "content": "What module is this?"}]},
    context={"module_id": "module-1", "store_namespace": "jane@example_com"},
    config={"configurable": {"thread_id": "abc-123"}},
)
```

### Conectarse a tu despliegue › Ejecutar la lección

```bash
cd lca-deployment/python
uv run m2/m2.1-connecting.py https://tutor-xyz.us.langgraph.app
```

```bash
cd lca-deployment/python
uv run m2/m2.1-connecting.py
```

### Conectarse a tu despliegue › Paso 1: Conectarse a tu despliegue

```python
# python/m2/m2.1-connecting.py
DEPLOYMENT_URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:2024"
API_KEY = os.environ.get("LANGSMITH_API_KEY", "")

client = get_client(url=DEPLOYMENT_URL, api_key=API_KEY)
print(f"✅ Connected: {DEPLOYMENT_URL}")
```

### Conectarse a tu despliegue › Paso 2: Crear un hilo

```python
# python/m2/m2.1-connecting.py
thread = await client.threads.create()
print(f"✅ Thread created: {thread['thread_id']}")
```

### Conectarse a tu despliegue › Paso 3: Ejecutar

```python
# python/m2/m2.1-connecting.py
query = "In one sentence, what is the LangGraph runtime?"
print(f"\n→ Running (wait): {query}")
result = await client.runs.wait(
    thread["thread_id"],
    "tutor",
    input={"messages": [{"role": "user", "content": query}]},
)
messages = result.get("messages", [])
if messages:
    content = messages[-1].get("content", "")
    if isinstance(content, list):
        content = "".join(
            b.get("text", "") for b in content
            if isinstance(b, dict) and b.get("type") == "text"
        )
    print(f"✅ Response: {content}")
```

### Conectarse a tu despliegue › Paso 4: Transmitir la respuesta en streaming

```python
# python/m2/m2.1-connecting.py
query = "In one sentence, what does the Agent Server include?"
print(f"\n→ Running (stream): {query}")
print("✅ Response: ", end="", flush=True)
async for event in client.runs.stream(
    thread["thread_id"],
    "tutor",
    input={"messages": [{"role": "user", "content": query}]},
    stream_mode="messages-tuple",
):
    if event.event != "messages":
        continue
    message_chunk, _metadata = event.data
    if message_chunk.get("type") != "AIMessageChunk":
        continue  # skip tool calls / tool results — show only the agent's reply
    content = message_chunk.get("content", "")
    if isinstance(content, list):
        content = "".join(
            b.get("text", "") for b in content
            if isinstance(b, dict) and b.get("type") == "text"
        )
    if content:
        print(content, end="", flush=True)
print()
```

### Asistentes y contexto › Ejecutar la lección

```bash
cd lca-deployment/python
uv run m2/m2.2-assistants.py https://tutor-xyz.us.langgraph.app
```

```bash
cd lca-deployment/python
uv run m2/m2.2-assistants.py
```

### Asistentes y contexto › Paso 1: Conectarse

```python
# python/m2/m2.2-assistants.py
DEPLOYMENT_URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:2024"
API_KEY = os.environ.get("LANGSMITH_API_KEY", "")

client = get_client(url=DEPLOYMENT_URL, api_key=API_KEY)
print(f"✅ Connected: {DEPLOYMENT_URL}")
```

### Asistentes y contexto › Paso 2: Crear un asistente con nombre

```python
# python/m2/m2.2-assistants.py
assistant_m1 = await client.assistants.create(
    graph_id="tutor",
    name="Tutor — Module 1",
    context={
        "module_id": "module-1",
        "store_namespace": "",
    },
)
print(f"✅ Created assistant_m1: {assistant_m1['assistant_id']}  name={assistant_m1['name']}")
```

### Asistentes y contexto › Paso 3: Crear un hilo

```python
# python/m2/m2.2-assistants.py
thread = await client.threads.create()
print(f"✅ Thread created: {thread['thread_id']}")
```

### Asistentes y contexto › Paso 4: Ejecutar

```python
# python/m2/m2.2-assistants.py
query = "In one sentence, what module is this?"
print(f"\n→ Running (wait, assistant_m1): {query}")
result = await client.runs.wait(
    thread["thread_id"],
    assistant_m1["assistant_id"],
    input={"messages": [{"role": "user", "content": query}]},
)
messages = result.get("messages", [])
if messages:
    content = messages[-1].get("content", "")
    if isinstance(content, list):
        content = "".join(
            b.get("text", "") for b in content
            if isinstance(b, dict) and b.get("type") == "text"
        )
    print(f"✅ Response: {content}")
```

### Asistentes y contexto › Paso 5: La misma pregunta, distinto contexto

```python
# python/m2/m2.2-assistants.py
assistant_m2 = await client.assistants.create(
    graph_id="tutor",
    name="Tutor — Module 2",
    context={
        "module_id": "module-2",
        "store_namespace": "",
    },
)
print(f"\n✅ Created assistant_m2: {assistant_m2['assistant_id']}  name={assistant_m2['name']}")

thread_m2 = await client.threads.create()
print(f"✅ Thread created: {thread_m2['thread_id']}")

print(f"\n→ Running (stream, assistant_m2): {query}")
print("✅ Response: ", end="", flush=True)
async for event in client.runs.stream(
    thread_m2["thread_id"],
    assistant_m2["assistant_id"],
    input={"messages": [{"role": "user", "content": query}]},
    stream_mode="messages-tuple",
):
    if event.event != "messages":
        continue
    message_chunk, _metadata = event.data
    if message_chunk.get("type") != "AIMessageChunk":
        continue  # skip tool calls / tool results — show only the agent's reply
    content = message_chunk.get("content", "")
    if isinstance(content, list):
        content = "".join(
            b.get("text", "") for b in content
            if isinstance(b, dict) and b.get("type") == "text"
        )
    if content:
        print(content, end="", flush=True)
print()
```

### Asistentes y contexto › Paso 6: Eliminar ambos asistentes

```python
# python/m2/m2.2-assistants.py
await client.assistants.delete(assistant_m1["assistant_id"])
print(f"\n✅ Deleted assistant_m1: {assistant_m1['assistant_id']}")
await client.assistants.delete(assistant_m2["assistant_id"])
print(f"✅ Deleted assistant_m2: {assistant_m2['assistant_id']}")
```

### Asistentes y contexto › Aparte: contexto por ejecución

```python
result = await client.runs.wait(
    thread["thread_id"],
    assistant_m1["assistant_id"],
    input={"messages": [{"role": "user", "content": "What module is this?"}]},
    context={"module_id": "module-2", "store_namespace": ""},   # overrides for this call only
)
```

### La interfaz del Tutor › Preparación: `createClient` y `createStudentSessions`

```python
# python/deep_tutor/ui/agent_client.py
def create_client(deployment_url: str) -> LangGraphClient:
    api_key = os.environ.get("DEEP_TUTOR_API_KEY", "")
    return get_client(url=deployment_url, api_key=api_key)
```

```python
# python/deep_tutor/ui/agent_client.py
async def create_student_sessions(
    client: LangGraphClient,
    first_name: str = "Student",
    last_name: str = "",
    email: str = "",
    namespace: str = "",
) -> list[dict]:
    student_name = f"{first_name} {last_name}".strip()
    sessions = []
    for module in MODULES:
        assistant = await client.assistants.create(
            graph_id="tutor",
            name=f"{student_name} — {module['id']}",
            context={
                "module_id": module["id"],
                "store_namespace": namespace,
            },
        )
        thread = await client.threads.create()
        sessions.append({
            "module_id": module["id"],
            "assistant_id": assistant["assistant_id"],
            "thread_id": thread["thread_id"],
        })
    return sessions
```

### La interfaz del Tutor › Streaming: `streamResponse`

```python
# python/deep_tutor/ui/agent_client.py
async def stream_response(
    client: LangGraphClient,
    thread_id: str,
    assistant_id: str,
    message: str,
) -> AsyncGenerator[str, None]:
    async for event in client.runs.stream(
        thread_id,
        assistant_id,
        input={"messages": [{"role": "user", "content": message}]},
        stream_mode="messages-tuple",
    ):
        if event.event != "messages":
            continue
        message_chunk, _metadata = event.data
        if message_chunk.get("type") != "AIMessageChunk":
            continue  # skip tool calls / tool results — show only the agent's reply
        content = message_chunk.get("content", "")
        if isinstance(content, list):
            content = "".join(
                b.get("text", "") for b in content
                if isinstance(b, dict) and b.get("type") == "text"
            )
        if content:
            yield content
```

### La interfaz del Tutor › El endpoint /chat

```python
# python/deep_tutor/ui/app.py
@app.post("/chat")
async def chat(request: Request, req: ChatRequest):
    client = get_cached_client(get_deployment_url(request))
    return StreamingResponse(
        stream_response(client, req.thread_id, req.assistant_id, req.message),
        media_type="text/plain",
    )
```

### Código fuente del repositorio › Referencias

```python
"""
m2.1 — Connecting to your deployment

Demonstrates the basic connect → thread → run flow against a deployed agent.
Uses the default assistant (graph name "tutor") — no named assistant required.

Steps:
  1. Connect to your deployment
  2. Create a thread
  3. Run (wait) against the default assistant
  4. Stream the response

Documentation:
  LangGraph SDK (Python): https://langchain-ai.github.io/langgraph/cloud/reference/sdk/python_sdk_ref/
  Run execution lifecycle: https://docs.langchain.com/langsmith/agent-server#run-execution-lifecycle
"""

import asyncio
import os
import sys

import httpx
from dotenv import load_dotenv
from langgraph_sdk import get_client

load_dotenv(override=True)  # prefer .env file

_url_provided = len(sys.argv) > 1
DEPLOYMENT_URL = sys.argv[1] if _url_provided else "http://localhost:2024"
API_KEY = os.environ.get("LANGSMITH_API_KEY", "")

CHECK = "✅"
ARROW = "→"


async def check_connection() -> None:
    try:
        async with httpx.AsyncClient() as http:
            r = await http.get(f"{DEPLOYMENT_URL}/ok", timeout=5)
            r.raise_for_status()
    except Exception as e:
        if _url_provided:
            sys.exit(f"Cannot reach deployment at {DEPLOYMENT_URL}\nCheck the URL and try again.\n{e}")
        else:
            sys.exit(f"Cannot reach local dev server at {DEPLOYMENT_URL}\nIs `langgraph dev` running?\n{e}")


async def main():
    await check_connection()

    # ---------------------------------------------------------------------------
    # Step 1: Connect to your deployment
    # ---------------------------------------------------------------------------

    client = get_client(url=DEPLOYMENT_URL, api_key=API_KEY)
    print(f"{CHECK} Connected: {DEPLOYMENT_URL}")

    # ---------------------------------------------------------------------------
    # Step 2: Create a thread
    # ---------------------------------------------------------------------------

    thread = await client.threads.create()
    print(f"{CHECK} Thread created: {thread['thread_id']}")

    # ---------------------------------------------------------------------------
    # Step 3: Run against the default assistant
    #
    # "tutor" is the graph name — it doubles as the assistant_id of the default
    # assistant that the deployment created for that graph.
    # ---------------------------------------------------------------------------

    query = "In one sentence, what is the LangGraph runtime?"
    print(f"\n{ARROW} Running (wait): {query}")
    result = await client.runs.wait(
        thread["thread_id"],
        "tutor",
        input={"messages": [{"role": "user", "content": query}]},
    )
    messages = result.get("messages", [])
    if messages:
        content = messages[-1].get("content", "")
        if isinstance(content, list):
            content = "".join(
                b.get("text", "") for b in content
                if isinstance(b, dict) and b.get("type") == "text"
            )
        print(f"{CHECK} Response: {content}")

    # ---------------------------------------------------------------------------
    # Step 4: Stream the response
    # ---------------------------------------------------------------------------

    query = "In one sentence, what does the Agent Server include?"
    print(f"\n{ARROW} Running (stream): {query}")
    print(f"{CHECK} Response: ", end="", flush=True)
    async for event in client.runs.stream(
        thread["thread_id"],
        "tutor",
        input={"messages": [{"role": "user", "content": query}]},
        stream_mode="messages-tuple",
    ):
        if event.event != "messages":
            continue
        message_chunk, _metadata = event.data
        if message_chunk.get("type") != "AIMessageChunk":
            continue  # skip tool calls / tool results — show only the agent's reply
        content = message_chunk.get("content", "")
        if isinstance(content, list):
            content = "".join(
                b.get("text", "") for b in content
                if isinstance(b, dict) and b.get("type") == "text"
            )
        if content:
            print(content, end="", flush=True)
    print()


if __name__ == "__main__":
    asyncio.run(main())
```

```python
"""
m2.2 — Assistants and Context

Demonstrates creating named assistants with custom context, and how two
assistants on the same graph behave differently based on the context bound
to each.

Steps:
  1. Connect to your deployment
  2. Create a named assistant (assistant_m1) with module-1 context
  3. Create a thread
  4. Run (wait) — module-1 response
  5. Create a second named assistant (assistant_m2) with module-2 context +
     a new thread + a streamed run — module-2 response
  6. Delete both assistants

Documentation:
  LangSmith Assistants:    https://docs.langchain.com/langsmith/assistants
  Create Assistant API:    https://docs.langchain.com/langsmith/agent-server-api/assistants/create-assistant
  Patch Assistant API:     https://docs.langchain.com/langsmith/agent-server-api/assistants/patch-assistant
  LangGraph SDK (Python):  https://langchain-ai.github.io/langgraph/cloud/reference/sdk/python_sdk_ref/
"""

import asyncio
import os
import sys

import httpx
from dotenv import load_dotenv
from langgraph_sdk import get_client

load_dotenv(override=True)  # prefer .env file

_url_provided = len(sys.argv) > 1
DEPLOYMENT_URL = sys.argv[1] if _url_provided else "http://localhost:2024"
API_KEY = os.environ.get("LANGSMITH_API_KEY", "")

CHECK = "✅"
ARROW = "→"


async def check_connection() -> None:
    try:
        async with httpx.AsyncClient() as http:
            r = await http.get(f"{DEPLOYMENT_URL}/ok", timeout=5)
            r.raise_for_status()
    except Exception as e:
        if _url_provided:
            sys.exit(f"Cannot reach deployment at {DEPLOYMENT_URL}\nCheck the URL and try again.\n{e}")
        else:
            sys.exit(f"Cannot reach local dev server at {DEPLOYMENT_URL}\nIs `langgraph dev` running?\n{e}")


async def main():
    await check_connection()

    # ---------------------------------------------------------------------------
    # Step 1: Connect to your deployment
    # ---------------------------------------------------------------------------

    client = get_client(url=DEPLOYMENT_URL, api_key=API_KEY)
    print(f"{CHECK} Connected: {DEPLOYMENT_URL}")

    # ---------------------------------------------------------------------------
    # Step 2: Create a named assistant for module 1
    #
    # Context is stored server-side on the assistant. Every run that uses this
    # assistant_id gets module_id and store_namespace injected automatically.
    # ---------------------------------------------------------------------------

    assistant_m1 = await client.assistants.create(
        graph_id="tutor",
        name="Tutor — Module 1",
        context={
            "module_id": "module-1",
            "store_namespace": "",
        },
    )
    print(f"{CHECK} Created assistant_m1: {assistant_m1['assistant_id']}  name={assistant_m1['name']}")

    # ---------------------------------------------------------------------------
    # Step 3: Create a thread
    # ---------------------------------------------------------------------------

    thread = await client.threads.create()
    print(f"{CHECK} Thread created: {thread['thread_id']}")

    # ---------------------------------------------------------------------------
    # Step 4: Run against the named assistant
    # ---------------------------------------------------------------------------

    query = "In one sentence, what module is this?"
    print(f"\n{ARROW} Running (wait, assistant_m1): {query}")
    result = await client.runs.wait(
        thread["thread_id"],
        assistant_m1["assistant_id"],
        input={"messages": [{"role": "user", "content": query}]},
    )
    messages = result.get("messages", [])
    if messages:
        content = messages[-1].get("content", "")
        if isinstance(content, list):
            content = "".join(
                b.get("text", "") for b in content
                if isinstance(b, dict) and b.get("type") == "text"
            )
        print(f"{CHECK} Response: {content}")

    # ---------------------------------------------------------------------------
    # Step 5: Second assistant with module-2 context — streaming
    #
    # Same graph, same question. Different context => different answer.
    # ---------------------------------------------------------------------------

    assistant_m2 = await client.assistants.create(
        graph_id="tutor",
        name="Tutor — Module 2",
        context={
            "module_id": "module-2",
            "store_namespace": "",
        },
    )
    print(f"\n{CHECK} Created assistant_m2: {assistant_m2['assistant_id']}  name={assistant_m2['name']}")

    thread_m2 = await client.threads.create()
    print(f"{CHECK} Thread created: {thread_m2['thread_id']}")

    print(f"\n{ARROW} Running (stream, assistant_m2): {query}")
    print(f"{CHECK} Response: ", end="", flush=True)
    async for event in client.runs.stream(
        thread_m2["thread_id"],
        assistant_m2["assistant_id"],
        input={"messages": [{"role": "user", "content": query}]},
        stream_mode="messages-tuple",
    ):
        if event.event != "messages":
            continue
        message_chunk, _metadata = event.data
        if message_chunk.get("type") != "AIMessageChunk":
            continue  # skip tool calls / tool results — show only the agent's reply
        content = message_chunk.get("content", "")
        if isinstance(content, list):
            content = "".join(
                b.get("text", "") for b in content
                if isinstance(b, dict) and b.get("type") == "text"
            )
        if content:
            print(content, end="", flush=True)
    print()

    # ---------------------------------------------------------------------------
    # Step 6: Delete both assistants
    #
    # Frees the configuration records. Does not affect compute or running
    # containers — assistants are config only.
    # ---------------------------------------------------------------------------

    await client.assistants.delete(assistant_m1["assistant_id"])
    print(f"\n{CHECK} Deleted assistant_m1: {assistant_m1['assistant_id']}")
    await client.assistants.delete(assistant_m2["assistant_id"])
    print(f"{CHECK} Deleted assistant_m2: {assistant_m2['assistant_id']}")


if __name__ == "__main__":
    asyncio.run(main())
```

---

## Documento: `04-Modulo-4-Memoria-y-almacenamiento.md`

### Acceder al almacenamiento › Parte 1: El Store

```bash
cd lca-deployment/python
uv run m4/l2/store.py https://tutor-xyz.us.langgraph.app
```

```bash
cd lca-deployment/python
uv run m4/l2/store.py
```

```python
# python/m4/l2/store.py
NAMESPACE = ("john_doe",)

await client.store.put_item(NAMESPACE, key="profile", value={
    "first_name": "John",
    "last_name": "Doe",
    "email": "john@example.com",
    "goals": "Understand how LangGraph deployments work end to end.",
})
print(f"Wrote profile to Store under namespace {NAMESPACE!r}")
```

```python
# python/m4/l2/store.py
item = await client.store.get_item(NAMESPACE, key="profile")
for k, v in item["value"].items():
    print(f"  {k}: {v}")
```

```python
# python/m4/l2/store.py
result = await client.store.search_items(NAMESPACE)
for entry in result["items"]:
    print(f"  key={entry['key']}  value={entry['value']}")
```

### Acceder al almacenamiento › Parte 2: El Checkpointer

```bash
cd lca-deployment/python
uv run m4/l2/checkpointer.py https://tutor-xyz.us.langgraph.app
```

```bash
cd lca-deployment/python
uv run m4/l2/checkpointer.py
```

```python
# python/m4/l2/checkpointer.py
state = await client.threads.get_state(thread["thread_id"])
messages = state["values"].get("messages", [])
print(f"Checkpointer — thread has {len(messages)} messages:")
for msg in messages:
    role = msg.get("type", msg.get("role", "?"))
    content = msg.get("content", "")
    print(f"  [{role}]: {str(content)[:80]}")
```

```python
# python/m4/l2/checkpointer.py
history = await client.threads.get_history(thread["thread_id"])
print(f"Checkpointer history — {len(history)} checkpoints saved for this thread")
```

### Memoria en Deep Agents › El Store: perfil del estudiante

```python
# python/deep_tutor/ui/app.py
@app.post("/register")
async def register(request: Request, req: RegisterRequest):
    namespace = email_to_namespace(req.email)

    await client.store.put_item(
        (namespace,),
        key="profile",
        value={
            "first_name": req.first_name,
            "last_name": req.last_name,
            "email": req.email,
            "goals": req.goals,
        },
    )
    sessions = await create_student_sessions(client, ..., namespace=namespace)
    await client.store.put_item(
        (namespace,),
        key="sessions",
        value={"sessions": sessions},
    )
    return {"sessions": sessions, "profile": ...}
```

```python
# python/deep_tutor/agent/agent.py
@dynamic_prompt
def tutor_prompt(request: ModelRequest) -> str:
    module_id = request.runtime.context.module_id
    store_namespace = request.runtime.context.store_namespace
    student_name = "Student"
    goals = ""

    if store_namespace and request.runtime.store:
        item = request.runtime.store.get((store_namespace,), key="profile")
        if item is not None:
            profile = item.value
            student_name = f"{profile.get('first_name', '')} {profile.get('last_name', '')}".strip() or "Student"
            goals = profile.get("goals", "")

    goals_line = f"\n\nThe student's goals: {goals}" if goals else ""
    return (
        f"Your student's name is {student_name}. "
        f"They are working on {module_id}.{goals_line}\n\n"
        f"On your first response, read /skills/{module_id}/SKILL.md. "
        f"That file contains your teaching instructions — follow them. "
        f"When you need to answer a factual question, read /skills/{module_id}/information.md."
    )
```

### Memoria en Deep Agents › El sistema de archivos: contenido de las lecciones

```python
# python/deep_tutor/agent/agent.py
backend = FilesystemBackend(
    root_dir=Path(__file__).parent.parent,
    virtual_mode=True,
)

graph = create_deep_agent(
    model=model,
    tools=[*mcp_tools],
    middleware=[tutor_prompt],
    backend=backend,
    memory=["/AGENTS.md"],
    skills=["/skills/"],
    permissions=[
        FilesystemPermission(operations=["write"], paths=["/skills/**"], mode="deny"),
    ],
    context_schema=ContextSchema,
)
```

### Código fuente del repositorio › Comprueba lo aprendido

```python
"""
m4 L2 — Part 1: The Store

Writes a student profile to the LangGraph Store and reads it back.

The Store is cross-thread, deployment-wide persistent storage. Anything written
here is immediately visible to all threads and survives redeployment.

Steps:
  1. Connect to your deployment
  2. Write a profile to the Store
  3. Read it back
  4. List all items in the namespace

Run against a local deployment (default) or pass a cloud URL:
  uv run python store.py
  uv run python store.py https://tutor-xyz.us.langgraph.app
"""

import asyncio
import os
import sys

import httpx
from dotenv import load_dotenv
from langgraph_sdk import get_client

load_dotenv(override=True)  # prefer .env file

_url_provided = len(sys.argv) > 1
DEPLOYMENT_URL = sys.argv[1] if _url_provided else "http://localhost:2024"
API_KEY = os.environ.get("LANGSMITH_API_KEY", "")

CHECK = "✅"
ARROW = "→"

# Each student's data is stored under their own namespace.
# The deep_tutor UI builds the namespace from the student's email by replacing
# `.` with `_` (e.g. jane@example.com -> "jane@example_com"). Here we use a
# hardcoded "john_doe" namespace as a stand-in.
NAMESPACE = ("john_doe",)

PROFILE = {
    "first_name": "John",
    "last_name": "Doe",
    "email": "john@example.com",
    "goals": "Understand how LangGraph deployments work end to end.",
}


async def check_connection() -> None:
    try:
        async with httpx.AsyncClient() as http:
            r = await http.get(f"{DEPLOYMENT_URL}/ok", timeout=5)
            r.raise_for_status()
    except Exception as e:
        if _url_provided:
            sys.exit(f"Cannot reach deployment at {DEPLOYMENT_URL}\nCheck the URL and try again.\n{e}")
        else:
            sys.exit(f"Cannot reach local dev server at {DEPLOYMENT_URL}\nIs `langgraph dev` running?\n{e}")


async def main() -> None:
    await check_connection()

    # ---------------------------------------------------------------------------
    # Step 1: Connect to your deployment
    # ---------------------------------------------------------------------------

    client = get_client(url=DEPLOYMENT_URL, api_key=API_KEY)
    print(f"{CHECK} Connected: {DEPLOYMENT_URL}")

    # ---------------------------------------------------------------------------
    # Step 2: Write the profile to the Store
    #
    # put_item is an upsert — writing the same namespace + key again overwrites.
    # The write is immediately visible to all threads in the deployment.
    # ---------------------------------------------------------------------------

    await client.store.put_item(NAMESPACE, key="profile", value=PROFILE)
    print(f"{CHECK} Wrote profile to Store under namespace {NAMESPACE!r}")

    # ---------------------------------------------------------------------------
    # Step 3: Read it back
    #
    # get_item fetches a single item by namespace + key.
    # ---------------------------------------------------------------------------

    item = await client.store.get_item(NAMESPACE, key="profile")
    print(f"\n{ARROW} Read back:")
    for k, v in item["value"].items():
        print(f"  {k}: {v}")

    # ---------------------------------------------------------------------------
    # Step 4: Search all items in the namespace
    #
    # search_items returns everything stored under a namespace prefix.
    # Useful for listing all data for a student.
    # ---------------------------------------------------------------------------

    print(f"\n{ARROW} All items in namespace {NAMESPACE!r}:")
    result = await client.store.search_items(NAMESPACE)
    for entry in result["items"]:
        print(f"  key={entry['key']}  value={entry['value']}")


if __name__ == "__main__":
    asyncio.run(main())
```

```python
"""
m4 L2 — Part 2: The Checkpointer

Sends a message to the deep_tutor agent and reads the thread state from
the checkpointer after the run completes.

The checkpointer is LangGraph's execution log. After every superstep, LangGraph
writes the current state (including all messages) to Postgres. From the SDK
client, the checkpointer is read-only — LangGraph manages all writes.

Steps:
  1. Connect to your deployment
  2. Create an assistant and thread
  3. Send a message and wait for the response
  4. Read thread state from the checkpointer
  5. Read thread history
  6. Clean up

Run against a local deployment (default) or pass a cloud URL:
  uv run python checkpointer.py
  uv run python checkpointer.py https://tutor-xyz.us.langgraph.app
"""

import asyncio
import os
import sys

import httpx
from dotenv import load_dotenv
from langgraph_sdk import get_client

load_dotenv(override=True)  # prefer .env file

_url_provided = len(sys.argv) > 1
DEPLOYMENT_URL = sys.argv[1] if _url_provided else "http://localhost:2024"
API_KEY = os.environ.get("LANGSMITH_API_KEY", "")

CHECK = "✅"
ARROW = "→"


async def check_connection() -> None:
    try:
        async with httpx.AsyncClient() as http:
            r = await http.get(f"{DEPLOYMENT_URL}/ok", timeout=5)
            r.raise_for_status()
    except Exception as e:
        if _url_provided:
            sys.exit(f"Cannot reach deployment at {DEPLOYMENT_URL}\nCheck the URL and try again.\n{e}")
        else:
            sys.exit(f"Cannot reach local dev server at {DEPLOYMENT_URL}\nIs `langgraph dev` running?\n{e}")


async def main() -> None:
    await check_connection()

    # ---------------------------------------------------------------------------
    # Step 1: Connect to your deployment
    # ---------------------------------------------------------------------------

    client = get_client(url=DEPLOYMENT_URL, api_key=API_KEY)
    print(f"{CHECK} Connected: {DEPLOYMENT_URL}")

    # ---------------------------------------------------------------------------
    # Step 2: Create an assistant and thread
    #
    # An assistant is a named configuration on top of a graph.
    # A thread is a conversation — the checkpointer saves state per thread.
    # ---------------------------------------------------------------------------

    assistant = await client.assistants.create(
        graph_id="tutor",
        name="checkpointer-exercise",
        context={
            "module_id": "module-1",
            "student_name": "Jane Doe",
            "store_namespace": "jane_doe",
        },
    )
    thread = await client.threads.create()
    print(f"{CHECK} Assistant: {assistant['assistant_id']}")
    print(f"{CHECK} Thread:    {thread['thread_id']}")

    # ---------------------------------------------------------------------------
    # Step 3: Send a message and wait for the response
    # ---------------------------------------------------------------------------

    query = "What is the checkpointer in LangGraph?"
    print(f"\n{ARROW} Running (wait): {query}")
    result = await client.runs.wait(
        thread["thread_id"],
        assistant["assistant_id"],
        input={"messages": [{"role": "user", "content": query}]},
    )

    messages = result.get("messages", [])
    if messages:
        last = messages[-1]
        content = last.get("content", "")
        if isinstance(content, list):
            content = "".join(
                b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"
            )
        print(f"{CHECK} Response (truncated): {str(content)[:300]}...")

    # ---------------------------------------------------------------------------
    # Step 4: Read thread state from the checkpointer
    #
    # get_state returns the last checkpoint — the full state after the final node.
    # values["messages"] contains the complete message history for this thread.
    # ---------------------------------------------------------------------------

    state = await client.threads.get_state(thread["thread_id"])
    messages = state["values"].get("messages", [])
    print(f"\n{CHECK} Checkpointer — thread has {len(messages)} messages:")
    for msg in messages:
        role = msg.get("type", msg.get("role", "?"))
        content = msg.get("content", "")
        if isinstance(content, list):
            content = content[0].get("text", "") if content else ""
        print(f"  [{role}]: {str(content)[:80]}")

    # ---------------------------------------------------------------------------
    # Step 5: Read thread history
    #
    # get_history returns all checkpoints ever saved for this thread —
    # one per node execution. Shows how state evolved step by step.
    # ---------------------------------------------------------------------------

    history = await client.threads.get_history(thread["thread_id"])
    print(f"\n{CHECK} Checkpointer history — {len(history)} checkpoints saved for this thread")

    # ---------------------------------------------------------------------------
    # Step 6: Clean up
    # ---------------------------------------------------------------------------

    await client.assistants.delete(assistant["assistant_id"])
    print(f"\n{CHECK} Deleted assistant {assistant['assistant_id']}")


if __name__ == "__main__":
    asyncio.run(main())
```

---

## Documento: `05-Modulo-5-Autenticacion-y-autorizacion.md`

### Autenticación y autorización en un entorno multi-inquilino › Autenticación de LangSmith

```python
client = get_client(url=DEPLOYMENT_URL, api_key=LANGSMITH_API_KEY)
client.runs.wait(thread_id, ...)
```

### Autenticación y autorización en un entorno multi-inquilino › Autenticación personalizada

```python
from langgraph_sdk import Auth

auth = Auth()

@auth.authenticate
async def get_current_user(headers: dict) -> Auth.types.MinimalUserDict:
    # Validate credentials (e.g., API key, JWT token)
    api_key = headers.get(b"x-api-key")
    if not api_key or not is_valid_key(api_key):
        raise Auth.exceptions.HTTPException(
            status_code=401,
            detail="Invalid API key"
        )

    # Return user info — only identity is required.
    # Add any fields you want available downstream for authorization.
    return {
        "identity": "user-123",        # required — unique user identifier
        "email": "alice@example.com",  # optional — used in authorization
    }
```

```python
def my_node(state, config):
    user = config["configurable"].get("langgraph_auth_user")
    user["identity"]   # "user-123"
    user["email"]      # "alice@example.com"
```

```json
{
  "auth": {
    "path": "auth.py:auth"
  }
}
```

### Autenticación y autorización en un entorno multi-inquilino › Autorización personalizada

```python
# auth.py
@auth.on
async def add_owner(ctx: Auth.types.AuthContext, value: dict) -> dict:
    filters = {"owner": ctx.user.identity}
    metadata = value.setdefault("metadata", {})
    metadata.update(filters)  # updates value["metadata"]
    return filters
```

```python
# python/m5/l3b/auth.py
@auth.on.threads.create
async def on_thread_create(ctx, value):
    metadata = value.setdefault("metadata", {})  # get existing metadata dict, or create it if absent
    metadata["owner"] = ctx.user.identity        # stamp the new record in the database with the owner
    return {"owner": ctx.user.identity}    # filter: this user can only query records where owner matches

@auth.on.threads.read
async def on_thread_read(ctx, value):
    return {"owner": ctx.user.identity}    # filter: only return threads owned by this user
```

### Autenticación personalizada › Paso 1: El archivo de autenticación

```python
# python/m5/l2/auth.py
from langgraph_sdk import Auth

# Stand-in for a real user database. Do not use hardcoded tokens in production.
VALID_TOKENS = {
    "alice-token": {"id": "user1", "name": "Alice"},
    "bob-token":   {"id": "user2", "name": "Bob"},
}

auth = Auth()

@auth.authenticate
async def get_current_user(authorization: str | None) -> Auth.types.MinimalUserDict:
    """Validate the bearer token and return the authenticated user."""
    if not authorization:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Missing token")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or token not in VALID_TOKENS:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Invalid token")
    user_data = VALID_TOKENS[token]
    return {
        "identity": user_data["id"],
    }
```

### Autenticación personalizada › Paso 2: Registrar el manejador

```json
{
  "dependencies": ["."],
  "graphs": {
    "agent": "./agent/graph.py:graph"
  },
  "auth": {
    "path": "./auth.py:auth"
  },
  "env": ".env"
}
```

### Autenticación personalizada › Paso 3: Probar tu autenticación

```bash
cd python/m5/l2
uv run langgraph dev --no-browser
```

```python
# python/m5/l2/client.py
import asyncio
from langgraph_sdk import get_client

URL = "http://localhost:2024"

async def main():
    # Unknown token — not in VALID_TOKENS, should be blocked
    hacker = get_client(url=URL, headers={"Authorization": "Bearer hacker-token"})
    try:
        await hacker.threads.create()
        print("❌ Should have been blocked!")
    except Exception as e:
        print(f"✅ Unknown token correctly blocked: {e}")

    # Valid token (Alice)
    alice = get_client(url=URL, headers={"Authorization": "Bearer alice-token"})
    thread = await alice.threads.create()
    print(f"✅ Alice created thread: {thread['thread_id']}")

    result = await alice.runs.wait(
        thread["thread_id"], "agent",
        input={"messages": [{"role": "user", "content": "Hello from Alice!"}]},
    )
    print(f"✅ Response: {result['messages'][-1]['content']}")

    # Valid token (Bob)
    bob = get_client(url=URL, headers={"Authorization": "Bearer bob-token"})
    thread = await bob.threads.create()
    print(f"✅ Bob created thread: {thread['thread_id']}")

    # Bob can see Alice's thread! No @auth.on means no isolation
    bob_view = await bob.threads.search()
    print(f"⚠️  Bob can see {len(bob_view)} thread(s) — including Alice's.")
    print("   Authentication confirmed who Bob is, but didn't scope what he sees.")
    print("   m5.3 fixes this with @auth.on.")

asyncio.run(main())
```

```bash
uv run client.py
```

### Autenticación personalizada › Alternativa: leer el usuario desde `runtime` (solo Python)

```python
from langgraph.runtime import Runtime

def chat(state: MessagesState, runtime: Runtime) -> dict:
    user = runtime.server_info.user if runtime.server_info else None
    identity = user.identity if user else "unknown"
    last = state["messages"][-1].content
    return {"messages": [AIMessage(content=f"[{identity}] {last}")]}
```

### Autorización › Cómo funciona @auth.on

```python
{
    "thread_id": UUID("99b045bc-..."),
    "metadata": {},
    "if_exists": "raise"
}
```

### Autorización › Laboratorio 3a: Conversaciones privadas

```python
# python/m5/l3a/auth.py
@auth.on
async def add_owner(ctx: Auth.types.AuthContext, value: dict):
    filters = {"owner": ctx.user.identity}
    metadata = value.setdefault("metadata", {})
    metadata.update(filters)  # written to metadata on write/create actions
    return filters
```

```bash
cd python/m5/l3a
uv run langgraph dev --no-browser
```

```bash
cd python/m5/l3a
uv run python client.py
```

### Autorización › Ver los manejadores en acción

```python
## python/m5/l3a/auth.py
@auth.authenticate
async def get_current_user(authorization: str | None):
    ...
    print(f"🔓 authenticate → identity={user['id']}", flush=True)
    return {"identity": user["id"]}

@auth.on
async def add_owner(ctx, value):
    filters = {"owner": ctx.user.identity}
    metadata = value.setdefault("metadata", {})
    metadata.update(filters)
    print(f"🔐 on → resource={ctx.resource} action={ctx.action}", flush=True)
    return filters
```

### Laboratorio 3b: Manejadores acotados › Ver los manejadores en acción

```python
## python/m5/l3b/auth.py
@auth.on.threads.create
async def on_thread_create(
    ctx: Auth.types.AuthContext,
    value: Auth.types.on.threads.create.value,
):
    metadata = value.setdefault("metadata", {})
    metadata["owner"] = ctx.user.identity  # stamp owner on the new thread
    return {"owner": ctx.user.identity}

## Read does not write metadata — the thread already exists. We just return
## the filter that scopes the lookup to threads owned by this user.
@auth.on.threads.read
async def on_thread_read(
    ctx: Auth.types.AuthContext,
    value: Auth.types.on.threads.read.value,
):
    return {"owner": ctx.user.identity}

@auth.on.threads.search
async def on_thread_search(
    ctx: Auth.types.AuthContext,
    value: Auth.types.on.threads.search.value,
):
    return {"owner": ctx.user.identity}

## Different rule for a different resource: deny all access to assistants.
@auth.on.assistants
async def on_assistants(ctx: Auth.types.AuthContext, value: dict):
    raise Auth.exceptions.HTTPException(
        status_code=403,
        detail="Assistants cannot be modified by users.",
    )
```

```bash
cd python/m5/l3b
uv run langgraph dev --no-browser
```

```python
## python/m5/l3b/client.py
alice_thread = await alice.threads.create()                  # owner=user1 stamped on create
await bob.threads.get(alice_thread["thread_id"])             # raises 404 — filter excludes Alice's thread
await alice.threads.search()                                 # returns 1 (her thread)
await bob.threads.search()                                   # returns 0 (none owned by Bob)
await alice.assistants.create("agent")                       # raises 403 — @auth.on.assistants denies it
```

```bash
cd python/m5/l3b
uv run python client.py
```

### Laboratorio 3b: Manejadores acotados › Ver los manejadores acotados en acción

```python
## python/m5/l3b/auth.py
@auth.on.threads.create
async def on_thread_create(ctx, value):
    metadata = value.setdefault("metadata", {})
    metadata["owner"] = ctx.user.identity
    print(f"📝 threads.create → owner={ctx.user.identity}", flush=True)
    return {"owner": ctx.user.identity}

@auth.on.threads.read
async def on_thread_read(ctx, value):
    print(f"🔍 threads.read   → filter owner={ctx.user.identity}", flush=True)
    return {"owner": ctx.user.identity}

@auth.on.threads.search
async def on_thread_search(ctx, value):
    print(f"🔎 threads.search → filter owner={ctx.user.identity}", flush=True)
    return {"owner": ctx.user.identity}

@auth.on.assistants
async def on_assistants(ctx, value):
    print(f"⛔ assistants     → DENY {ctx.user.identity}", flush=True)
    raise Auth.exceptions.HTTPException(status_code=403, detail="...")
```

### Laboratorio 3c: Autorización del Store › Ver los manejadores acotados en acción

```python
## python/m5/l3c/auth.py
@auth.on.store()
async def on_store(ctx: Auth.types.AuthContext, value: dict):
    if ctx.user.identity == "admin":
        return
    namespace: tuple = value["namespace"]
    assert namespace[0] == ctx.user.identity, "Not authorized"
```

```bash
cd python/m5/l3c
uv run langgraph dev --no-browser
```

```python
## python/m5/l3c/client.py
await alice.store.put_item(["user1", "notes"], key="note1", value={"content": "Alice's private note"})
await bob.store.get_item(["user1", "notes"], key="note1")    # raises — namespace[0] != Bob's identity
await alice.store.get_item(["user1", "notes"], key="note1")  # OK
await admin.store.get_item(["user1", "notes"], key="note1")  # OK — admin bypass
```

```bash
cd python/m5/l3c
uv run python client.py
```

### Conectar un proveedor de autenticación › El cliente

```python
# python/m5/l4/client.py
import asyncio
import os
import httpx
from dotenv import load_dotenv
from langgraph_sdk import get_client

load_dotenv()

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_PUBLISHABLE_KEY = os.environ["SUPABASE_PUBLISHABLE_KEY"]
URL = "http://127.0.0.1:2024"

EMAIL1 = "alice+test@example.com"
EMAIL2 = "bob+test@example.com"
PASSWORD = "supersecret123"


async def login(email: str, pw: str) -> str:
    # Steps 1-2: send credentials to Supabase, receive a signed JWT
    print(f"➡️ logging in {email} via Supabase...")
    async with httpx.AsyncClient() as c:
        r = await c.post(
            f"{SUPABASE_URL}/auth/v1/token?grant_type=password",
            json={"email": email, "password": pw},
            headers={"apiKey": SUPABASE_PUBLISHABLE_KEY, "Content-Type": "application/json"},
        )
        if not r.is_success:
            print(f"❌ login failed for {email}: {r.status_code}")
            raise Exception(f"{r.status_code}: {r.json()}")
        print(f"✅ got JWT for {email}")
        return r.json()["access_token"]


async def main():
    token1 = await login(EMAIL1, PASSWORD)
    token2 = await login(EMAIL2, PASSWORD)

    # Step 3: attach the JWT as a Bearer token on every request to the agent server
    alice = get_client(url=URL, headers={"Authorization": f"Bearer {token1}"})
    bob   = get_client(url=URL, headers={"Authorization": f"Bearer {token2}"})

    # Steps 3-8: each call sends the JWT; the server validates it with the auth provider
    # (@auth.authenticate, steps 4-6), applies @auth.on (step 7), and responds (step 8)
    alice_thread = await alice.threads.create()
    print(f"✅ Alice created thread: {alice_thread['thread_id']}")

    try:
        await bob.threads.get(alice_thread["thread_id"])  # returns 404 — filtered by @auth.on
        print("❌ Bob should not see Alice's thread!")
    except Exception as e:
        status = getattr(e, "status_code", "error")
        print(f"✅ Bob correctly blocked: {status} — {e}")

    alice_threads = await alice.threads.search()
    bob_threads   = await bob.threads.search()
    print(f"✅ Alice sees {len(alice_threads)} thread(s)")
    print(f"✅ Bob sees {len(bob_threads)} thread(s)")


asyncio.run(main())
```

### Conectar un proveedor de autenticación › Paso 2: Revisar auth.py

```python
# python/m5/l4/auth.py
import os
import httpx
from langgraph_sdk import Auth

auth = Auth()

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_SECRET_KEY = os.environ["SUPABASE_SECRET_KEY"]

@auth.authenticate
async def get_current_user(authorization: str | None) -> Auth.types.MinimalUserDict:
    """Validate JWT with the auth provider and return the authenticated user."""
    if not authorization:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Missing token")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer":
        raise Auth.exceptions.HTTPException(status_code=401, detail="Invalid scheme")
    try:
        print("➡️ @auth.authenticate: calling Supabase to validate token")
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{SUPABASE_URL}/auth/v1/user",  # Supabase authentication endpoint
                headers={
                    "Authorization": authorization,      # verifies the user
                    "apiKey": SUPABASE_SECRET_KEY,      # authenticates this handler to Supabase
                },
            )
            response.raise_for_status()
            user = response.json()
            print(f"✅ authenticated: {user['email']}")
            return {
                "identity": user["id"],
                "email": user["email"],
                "is_authenticated": True,
            }
    except Exception as e:
        print(f"❌ authentication failed: {e}")
        raise Auth.exceptions.HTTPException(status_code=401, detail=str(e))

# @auth.on is unchanged — same broad handler as used previously
@auth.on
async def add_owner(ctx: Auth.types.AuthContext, value: dict):
    print(f"🔒 @auth.on: scoping to owner={ctx.user.identity[:8]}...")
    filters = {"owner": ctx.user.identity}
    metadata = value.setdefault("metadata", {})
    metadata.update(filters)  # written to metadata on write/create actions
    return filters
```

```bash
cd python/m5/l4
uv run langgraph dev --no-browser
```

### Conectar un proveedor de autenticación › Paso 3: Crear usuarios de prueba

```bash
cd python/m5/l4
uv run python setup.py
```

### Conectar un proveedor de autenticación › Paso 4: Probar el aislamiento

```bash
cd python/m5/l4
uv run python client.py
```

### Autenticación en el Tutor › El manejador de autenticación

```python
# python/m5/l5/auth.py
import os
import httpx
from langgraph_sdk import Auth

auth = Auth()

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_SECRET_KEY = os.environ["SUPABASE_SECRET_KEY"]


def email_to_namespace(email: str) -> str:
    """Same conversion used by the UI's email_to_namespace."""
    return email.replace(".", "_")


@auth.authenticate
async def get_current_user(authorization: str | None) -> Auth.types.MinimalUserDict:
    """Validate JWT against Supabase and return the authenticated user."""
    if not authorization:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Missing token")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer":
        raise Auth.exceptions.HTTPException(status_code=401, detail="Invalid scheme")
    try:
        print("➡️ @auth.authenticate: calling Supabase to validate token")
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{SUPABASE_URL}/auth/v1/user",  # Supabase authentication endpoint
                headers={
                    "Authorization": authorization,      # verifies the user
                    "apiKey": SUPABASE_SECRET_KEY,      # authenticates this handler to Supabase
                },
            )
            response.raise_for_status()
            user = response.json()
            print(f"✅ authenticated: {user['email']}")
            return {
                "identity": user["id"],
                "email": user["email"],
                "is_authenticated": True,
            }
    except Exception as e:
        print(f"❌ authentication failed: {e}")
        raise Auth.exceptions.HTTPException(status_code=401, detail=str(e))


@auth.on
async def add_owner(ctx: Auth.types.AuthContext, value: dict):
    """Stamp owner on writes; return same filter so reads scope to this user."""
    print(f"🔒 @auth.on: scoping to owner={ctx.user.identity[:8]}...")
    filters = {"owner": ctx.user.identity}
    metadata = value.setdefault("metadata", {})
    metadata.update(filters)  # written to metadata on write/create actions
    return filters


@auth.on.store()
async def on_store(ctx: Auth.types.AuthContext, value: dict):
    """Only allow access to the namespace matching the caller's email."""
    expected = email_to_namespace(ctx.user["email"])
    namespace = value["namespace"]
    print(f"📦 @auth.on.store: {ctx.user['email']} → namespace[0]={namespace[0]}")
    assert namespace[0] == expected, "Not authorized"
```

### Autenticación en el Tutor › `langgraph.json`

```json
{
  "dependencies": ["."],
  "graphs": {
    "tutor": "./agent/agent.py:graph"
  },
  "http": {
    "app": "./ui/app.py:app"
  },
  "auth": {
    "path": "./auth.py:auth"
  },
  "env": ".env"
}
```

### Autenticación en el Tutor › El cliente del agente

```python
# python/m5/l5/ui/agent_client.py (excerpt)
def create_client(deployment_url: str, jwt: str | None = None) -> LangGraphClient:
    if jwt:
        return get_client(url=deployment_url, headers={"Authorization": f"Bearer {jwt}"})
    api_key = os.environ.get("LANGSMITH_API_KEY", "")
    return get_client(url=deployment_url, api_key=api_key)
```

### Autenticación en el Tutor › La aplicación de rutas personalizadas

```python
# python/m5/l5/ui/app.py (register excerpt)
@app.post("/register")
async def register(request: Request, req: RegisterRequest):
    # 1. Sign up with Supabase, receive a JWT.
    async with httpx.AsyncClient() as c:
        r = await c.post(
            f"{SUPABASE_URL}/auth/v1/signup",
            json={"email": req.email, "password": req.password},
            headers={"apiKey": SUPABASE_PUBLISHABLE_KEY, "Content-Type": "application/json"},
        )
        if not r.is_success:
            raise HTTPException(status_code=r.status_code, detail=r.json())
        jwt = r.json()["access_token"]

    # 2. Use that JWT for every subsequent SDK call.
    client = create_client(get_deployment_url(request), jwt=jwt)
    namespace = email_to_namespace(req.email)

    await client.store.put_item((namespace,), key="profile", value={...})
    sessions = await create_student_sessions(client, ..., namespace=namespace)
    await client.store.put_item((namespace,), key="sessions", value={"sessions": sessions})

    return {"jwt": jwt, "sessions": sessions, "profile": {...}}
```

```python
# python/m5/l5/ui/app.py (chat excerpt)
@app.post("/chat")
async def chat(
    request: Request,
    req: ChatRequest,
    authorization: str | None = Header(default=None),
):
    jwt = extract_jwt(authorization)
    client = create_client(get_deployment_url(request), jwt=jwt)
    return StreamingResponse(
        stream_response(client, req.thread_id, req.assistant_id, req.message),
        media_type="text/plain",
    )
```

### Autenticación en el Tutor › `ui/index.html`

```javascript
// m5/l5/ui/index.html (excerpt)
let state = {
  studentName: null,
  email: null,
  jwt: null,
  started: false,
  sessions: [],
};

function authHeaders() {
  return state.jwt ? { 'Authorization': `Bearer ${state.jwt}` } : {};
}

// /login response includes `jwt`; we save it and use it for every later call:
const data = await res.json();
state.jwt = data.jwt;
state.sessions = data.sessions;
saveState();

// Subsequent calls include the header:
await fetch('/chat', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json', ...authHeaders() },
  body: JSON.stringify({ ... }),
});
```

### Autenticación en el Tutor › Ejecutar el Tutor con autenticación de terceros

```bash
cd python/m5/l5
cp .env.example .env
```

```bash
cd python/m5/l5
uv run langgraph dev --no-browser
```

### Código fuente del repositorio › Comprueba lo aprendido

```python
from langgraph_sdk import Auth

# Stand-in for a real user database. Do not use hardcoded tokens in production.
VALID_TOKENS = {
    "alice-token": {"id": "user1", "name": "Alice"},
    "bob-token":   {"id": "user2", "name": "Bob"},
}

auth = Auth()


@auth.authenticate
async def get_current_user(authorization: str | None) -> Auth.types.MinimalUserDict:
    """Validate the bearer token and return the authenticated user."""
    if not authorization:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Missing token")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or token not in VALID_TOKENS:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Invalid token")
    return {
        "identity": VALID_TOKENS[token]["id"],
    }
```

```python
"""
Test client for Lesson 2 — run with: uv run python client.py
Requires the server to be running: langgraph dev --no-browser
"""

import asyncio
from langgraph_sdk import get_client

URL = "http://localhost:2024"


async def main():
    # --- Unknown token: not in VALID_TOKENS, should be blocked ---
    hacker = get_client(url=URL, headers={"Authorization": "Bearer hacker-token"})
    try:
        await hacker.threads.create()
        print("❌ Should have been blocked!")
    except Exception as e:
        print(f"✅ Unknown token correctly blocked: {e}")

    # --- Valid token (Alice) ---
    alice = get_client(url=URL, headers={"Authorization": "Bearer alice-token"})
    thread = await alice.threads.create()
    print(f"✅ Alice created thread: {thread['thread_id']}")

    result = await alice.runs.wait(
        thread["thread_id"], "agent",
        input={"messages": [{"role": "user", "content": "Hello from Alice!"}]},
    )
    print(f"✅ Response: {result['messages'][-1]['content']}")

    # --- Valid token (Bob) ---
    bob = get_client(url=URL, headers={"Authorization": "Bearer bob-token"})
    thread = await bob.threads.create()
    print(f"✅ Bob created thread: {thread['thread_id']}")

    # --- Bob can see Alice's thread! No @auth.on means no isolation ---
    bob_view = await bob.threads.search()
    print(f"⚠️  Bob can see {len(bob_view)} thread(s) — including Alice's.")
    print("   Authentication confirmed who Bob is, but didn't scope what he sees.")
    print("   m5.3 fixes this with @auth.on.")


asyncio.run(main())
```

```python
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableConfig
from langgraph.graph import END, START, MessagesState, StateGraph


def chat(state: MessagesState, config: RunnableConfig) -> dict:
    user = config["configurable"].get("langgraph_auth_user", {})
    identity = user.get("identity", "unknown")
    last = state["messages"][-1].content
    return {"messages": [AIMessage(content=f"[{identity}] {last}")]}


graph = StateGraph(MessagesState)
graph.add_node("chat", chat)
graph.add_edge(START, "chat")
graph.add_edge("chat", END)
graph = graph.compile()
```

```python
"""
Lesson 2 Homework — run with: uv run m5-l2-hw.py

Part 1: Pass name through the auth pipeline
--------------------------------------------
Before running, make two small changes:

  auth.py — add "name" to the returned dict:

      return {
          "identity": user_data["id"],
          "name":     user_data["name"],
      }

  agent/graph.py — use name in the response:

      name = user.get("name", identity)
      return {"messages": [AIMessage(content=f"[{name}] {last}")]}

Part 2: Authentication is not authorization
--------------------------------------------
No changes needed — just run and observe.
"""

import asyncio
from langgraph_sdk import get_client

URL = "http://localhost:2024"


async def main():
    alice = get_client(url=URL, headers={"Authorization": "Bearer alice-token"})
    bob   = get_client(url=URL, headers={"Authorization": "Bearer bob-token"})

    # --- Part 1: name flows from auth.py into the graph ---
    thread = await alice.threads.create()
    result = await alice.runs.wait(
        thread["thread_id"], "agent",
        input={"messages": [{"role": "user", "content": "Hello!"}]},
    )
    print(f"✅ Part 1 — Alice's response: {result['messages'][-1]['content']}")
    print("   Expected: [Alice] Hello!  (not [user1] Hello!)")

    # --- Part 2: authentication is not authorization ---
    alice_thread = await alice.threads.create()
    print(f"\n   Alice created thread: {alice_thread['thread_id']}")

    bob_view = await bob.threads.get(alice_thread["thread_id"])
    print(f"✅ Part 2 — Bob read Alice's thread: {bob_view['thread_id']}")
    print("   Bob is authenticated as user2, but nothing stopped him reading Alice's data.")
    print("   @auth.on — added in the next lesson — is what closes this gap.")


asyncio.run(main())
```

```python
from langgraph_sdk import Auth

# Stand-in for a real user database. Do not use hardcoded tokens in production.
VALID_TOKENS = {
    "alice-token": {"id": "user1", "name": "Alice"},
    "bob-token":   {"id": "user2", "name": "Bob"},
}

auth = Auth()


@auth.authenticate
async def get_current_user(authorization: str | None) -> Auth.types.MinimalUserDict:
    """Validate the bearer token and return the authenticated user."""
    if not authorization:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Missing token")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or token not in VALID_TOKENS:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Invalid token")
    return {
        "identity": VALID_TOKENS[token]["id"],
        "name":     VALID_TOKENS[token]["name"],
        "role":     "student",
    }
```

```python
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableConfig
from langgraph.graph import END, START, MessagesState, StateGraph


def chat(state: MessagesState, config: RunnableConfig) -> dict:
    user = config["configurable"].get("langgraph_auth_user", {})
    user_info = ", ".join(f"{k}={v}" for k, v in user.items())
    last = state["messages"][-1].content
    return {"messages": [AIMessage(content=f"[{user_info}] {last}")]}


graph = StateGraph(MessagesState)
graph.add_node("chat", chat)
graph.add_edge(START, "chat")
graph.add_edge("chat", END)
graph = graph.compile()
```

````markdown
# Lesson 2 Homework — Answer Key

This is a working solution to the Lesson 2 homework. The two changes from the base lesson are:

- **`auth.py`** — returns `name` and `role` in addition to `identity`
- **`agent/graph.py`** — uses `name` and `role` from the user dict in the response

## Run the server

```bash
cd python/m5/l2/hw_answers
langgraph dev --no-browser
````

### Run the client › Comprueba lo aprendido

```bash
cd python/m5/l2
uv run client.py
```

### Expected output › Comprueba lo aprendido

```python
"""
Test client for Lesson 3 part 2a — run with: uv run python client.py
Requires the server to be running: langgraph dev --no-browser
"""

import asyncio
from langgraph_sdk import get_client

URL = "http://localhost:2024"


async def main():
    alice = get_client(url=URL, headers={"Authorization": "Bearer alice-token"})
    bob   = get_client(url=URL, headers={"Authorization": "Bearer bob-token"})

    # Alice creates a thread
    alice_thread = await alice.threads.create()
    print(f"✅ Alice created thread: {alice_thread['thread_id']}")

    # Bob tries to access Alice's thread — should get 404
    try:
        await bob.threads.get(alice_thread["thread_id"])
        print("❌ Bob should not see Alice's thread!")
    except Exception as e:
        status = getattr(e, "status_code", "error")
        print(f"✅ Bob correctly blocked: {status} — {e}")

    # Each user lists only their own threads
    alice_threads = await alice.threads.search()
    bob_threads   = await bob.threads.search()
    print(f"✅ Alice sees {len(alice_threads)} thread(s)")
    print(f"✅ Bob sees {len(bob_threads)} thread(s)")


asyncio.run(main())
```

```python
from langgraph_sdk import Auth

# Stand-in for a real user database. Do not use hardcoded tokens in production.
VALID_TOKENS = {
    "alice-token": {"id": "user1", "name": "Alice"},
    "bob-token":   {"id": "user2", "name": "Bob"},
}

auth = Auth()


@auth.authenticate
async def get_current_user(authorization: str | None) -> Auth.types.MinimalUserDict:
    if not authorization:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Missing token")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or token not in VALID_TOKENS:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Invalid token")
    return {"identity": VALID_TOKENS[token]["id"]}


@auth.on.threads.create
async def on_thread_create(
    ctx: Auth.types.AuthContext,
    value: Auth.types.on.threads.create.value,
):
    metadata = value.setdefault("metadata", {})
    metadata["owner"] = ctx.user.identity  # stamp owner on the new thread
    print(f"📝 threads.create → owner={ctx.user.identity}", flush=True)
    return {"owner": ctx.user.identity}


# Read does not write metadata — the thread already exists. We just return
# the filter that scopes the lookup to threads owned by this user.
@auth.on.threads.read
async def on_thread_read(
    ctx: Auth.types.AuthContext,
    value: Auth.types.on.threads.read.value,
):
    print(f"🔍 threads.read   → filter owner={ctx.user.identity}", flush=True)
    return {"owner": ctx.user.identity}


@auth.on.threads.search
async def on_thread_search(
    ctx: Auth.types.AuthContext,
    value: Auth.types.on.threads.search.value,
):
    print(f"🔎 threads.search → filter owner={ctx.user.identity}", flush=True)
    return {"owner": ctx.user.identity}


# Different rule for a different resource: deny all access to assistants.
@auth.on.assistants
async def on_assistants(ctx: Auth.types.AuthContext, value: dict):
    print(f"⛔ assistants     → DENY {ctx.user.identity}", flush=True)
    raise Auth.exceptions.HTTPException(
        status_code=403,
        detail="Assistants cannot be modified by users.",
    )
```

```python
"""
Test client for Lesson 3 part 2b — run with: uv run python client.py
Requires the server to be running: langgraph dev --no-browser
"""

import asyncio
from langgraph_sdk import get_client

URL = "http://localhost:2024"


async def main():
    alice = get_client(url=URL, headers={"Authorization": "Bearer alice-token"})
    bob   = get_client(url=URL, headers={"Authorization": "Bearer bob-token"})

    # Alice creates a thread
    alice_thread = await alice.threads.create()
    print(f"✅ Alice created thread: {alice_thread['thread_id']}")

    # Bob tries to access Alice's thread — should get 404
    try:
        await bob.threads.get(alice_thread["thread_id"])
        print("❌ Bob should not see Alice's thread!")
    except Exception as e:
        status = getattr(e, "status_code", "error")
        print(f"✅ Bob correctly blocked from Alice's thread: {status} — {e}")

    # Each user lists only their own threads
    alice_threads = await alice.threads.search()
    bob_threads   = await bob.threads.search()
    print(f"✅ Alice sees {len(alice_threads)} thread(s)")
    print(f"✅ Bob sees {len(bob_threads)} thread(s)")

    # Different rule for a different resource: Alice cannot create an assistant
    try:
        await alice.assistants.create("agent")
        print("❌ Alice should not be able to create assistants!")
    except Exception as e:
        status = getattr(e, "status_code", "error")
        print(f"✅ Alice correctly denied assistant creation: {status} — {e}")


asyncio.run(main())
```

```python
from langgraph_sdk import Auth

# Stand-in for a real user database. Do not use hardcoded tokens in production.
VALID_TOKENS = {
    "alice-token": {"id": "user1", "name": "Alice"},
    "bob-token":   {"id": "user2", "name": "Bob"},
    "admin-token": {"id": "admin", "name": "Admin"},
}

auth = Auth()


@auth.authenticate
async def get_current_user(authorization: str | None) -> Auth.types.MinimalUserDict:
    if not authorization:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Missing token")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or token not in VALID_TOKENS:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Invalid token")
    return {"identity": VALID_TOKENS[token]["id"]}


@auth.on.store()
async def on_store(ctx: Auth.types.AuthContext, value: dict):
    if ctx.user.identity == "admin":
        return
    namespace: tuple = value["namespace"]
    assert namespace[0] == ctx.user.identity, "Not authorized"
```

```python
"""
Test client for Lesson 3c — run with: uv run python client.py
Requires the server to be running: langgraph dev --no-browser
"""

import asyncio
from langgraph_sdk import get_client

URL = "http://localhost:2024"


async def main():
    alice = get_client(url=URL, headers={"Authorization": "Bearer alice-token"})
    bob   = get_client(url=URL, headers={"Authorization": "Bearer bob-token"})
    admin = get_client(url=URL, headers={"Authorization": "Bearer admin-token"})

    # Alice stores a note in her namespace
    await alice.store.put_item(
        ["user1", "notes"],
        key="note1",
        value={"content": "Alice's private note"},
    )
    print("✅ Alice stored a note")

    # Bob tries to read Alice's note — should be blocked
    try:
        await bob.store.get_item(["user1", "notes"], key="note1")
        print("❌ Bob should not see Alice's note!")
    except Exception as e:
        print(f"✅ Bob correctly blocked: {e}")

    # Alice reads her own note
    item = await alice.store.get_item(["user1", "notes"], key="note1")
    print(f"✅ Alice reads her note: {item['value']['content']}")

    # Bob stores his own note
    await bob.store.put_item(
        ["user2", "notes"],
        key="note1",
        value={"content": "Bob's private note"},
    )
    print("✅ Bob stored a note")

    # Admin can read from any namespace
    alice_item = await admin.store.get_item(["user1", "notes"], key="note1")
    bob_item   = await admin.store.get_item(["user2", "notes"], key="note1")
    print(f"✅ Admin reads Alice's note: {alice_item['value']['content']}")
    print(f"✅ Admin reads Bob's note: {bob_item['value']['content']}")


asyncio.run(main())
```

```python
import os
import httpx
from langgraph_sdk import Auth

auth = Auth()

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_SECRET_KEY = os.environ["SUPABASE_SECRET_KEY"]


@auth.authenticate
async def get_current_user(authorization: str | None) -> Auth.types.MinimalUserDict:
    if not authorization:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Missing token")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer":
        raise Auth.exceptions.HTTPException(status_code=401, detail="Invalid scheme")
    try:
        print("➡️ @auth.authenticate: calling Supabase to validate token")
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{SUPABASE_URL}/auth/v1/user",  # Supabase authentication endpoint
                headers={
                    "Authorization": authorization,      # verifies the user
                    "apiKey": SUPABASE_SECRET_KEY,      # authenticates this handler to Supabase
                },
            )
            response.raise_for_status()
            user = response.json()
            print(f"✅ authenticated: {user['email']}")
            return {
                "identity": user["id"],
                "email": user["email"],
                "is_authenticated": True,
            }
    except Exception as e:
        print(f"❌ authentication failed: {e}")
        raise Auth.exceptions.HTTPException(status_code=401, detail=str(e))


@auth.on
async def add_owner(ctx: Auth.types.AuthContext, value: dict):
    print(f"🔒 @auth.on: scoping to owner={ctx.user.identity[:8]}...")
    filters = {"owner": ctx.user.identity}
    metadata = value.setdefault("metadata", {})
    metadata.update(filters)  # written to metadata on write/create actions
    return filters
```

```python
"""
Test client for Lesson 4 — run with: uv run python client.py
Requires the server to be running: uv run langgraph dev --no-browser
"""

import asyncio
import os
import httpx
from dotenv import load_dotenv
from langgraph_sdk import get_client

load_dotenv(override=True)  # prefer .env file

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_PUBLISHABLE_KEY = os.environ["SUPABASE_PUBLISHABLE_KEY"]
URL = "http://127.0.0.1:2024"

EMAIL1 = "alice+test@example.com"
EMAIL2 = "bob+test@example.com"
PASSWORD = "supersecret123"


async def login(email: str, pw: str) -> str:
    # Steps 1-2: send credentials to Supabase, receive a signed JWT
    print(f"➡️ logging in {email} via Supabase...")
    async with httpx.AsyncClient() as c:
        r = await c.post(
            f"{SUPABASE_URL}/auth/v1/token?grant_type=password",
            json={"email": email, "password": pw},
            headers={"apiKey": SUPABASE_PUBLISHABLE_KEY, "Content-Type": "application/json"},
        )
        if not r.is_success:
            print(f"❌ login failed for {email}: {r.status_code}")
            raise Exception(f"{r.status_code}: {r.json()}")
        print(f"✅ got JWT for {email}")
        return r.json()["access_token"]


async def main():
    token1 = await login(EMAIL1, PASSWORD)
    token2 = await login(EMAIL2, PASSWORD)

    # Step 3: attach the JWT as a Bearer token on every request to the agent server
    alice = get_client(url=URL, headers={"Authorization": f"Bearer {token1}"})
    bob   = get_client(url=URL, headers={"Authorization": f"Bearer {token2}"})

    # Steps 3-8: each call sends the JWT; the server validates it with the auth provider
    # (@auth.authenticate, steps 4-6), applies @auth.on (step 7), and responds (step 8)
    alice_thread = await alice.threads.create()
    print(f"✅ Alice created thread: {alice_thread['thread_id']}")

    try:
        await bob.threads.get(alice_thread["thread_id"])  # returns 404 — filtered by @auth.on
        print("❌ Bob should not see Alice's thread!")
    except Exception as e:
        status = getattr(e, "status_code", "error")
        print(f"✅ Bob correctly blocked: {status} — {e}")

    alice_threads = await alice.threads.search()
    bob_threads   = await bob.threads.search()
    print(f"✅ Alice sees {len(alice_threads)} thread(s)")
    print(f"✅ Bob sees {len(bob_threads)} thread(s)")


asyncio.run(main())
```

```python
"""
One-time setup — creates Alice and Bob in your Supabase project.
Run with: uv run python setup.py
"""

import asyncio
import os
import httpx
from dotenv import load_dotenv

load_dotenv(override=True)  # prefer .env file

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_PUBLISHABLE_KEY = os.environ["SUPABASE_PUBLISHABLE_KEY"]

EMAIL1 = "alice+test@example.com"
EMAIL2 = "bob+test@example.com"
PASSWORD = "supersecret123"


async def sign_up(email: str, pw: str):
    async with httpx.AsyncClient() as c:
        r = await c.post(
            f"{SUPABASE_URL}/auth/v1/signup",
            json={"email": email, "password": pw},
            headers={"apiKey": SUPABASE_PUBLISHABLE_KEY},
        )
        if not r.is_success:
            raise Exception(f"{r.status_code}: {r.json()}")
        print(f"✅ Created {email}")


async def main():
    await sign_up(EMAIL1, PASSWORD)
    await sign_up(EMAIL2, PASSWORD)


asyncio.run(main())
```

```bash
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SECRET_KEY=sb_secret_...
SUPABASE_PUBLISHABLE_KEY=sb_publishable_...
# Optional: add your LangSmith API key to enable tracing.
# LANGSMITH_API_KEY=your-key-here
```

```python
"""
Auth handler for the tutor deployment.

Wires Supabase JWT validation (@auth.authenticate) and per-user resource
scoping (@auth.on, @auth.on.store) on top of the tutor agent.
"""
import os
import httpx
from langgraph_sdk import Auth

auth = Auth()

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_SECRET_KEY = os.environ["SUPABASE_SECRET_KEY"]


def email_to_namespace(email: str) -> str:
    """Same conversion used by the UI's `email_to_namespace`."""
    return email.replace(".", "_")


@auth.authenticate
async def get_current_user(authorization: str | None) -> Auth.types.MinimalUserDict:
    """Validate JWT against Supabase and return the authenticated user."""
    if not authorization:
        raise Auth.exceptions.HTTPException(status_code=401, detail="Missing token")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer":
        raise Auth.exceptions.HTTPException(status_code=401, detail="Invalid scheme")
    try:
        print("➡️ @auth.authenticate: calling Supabase to validate token")
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{SUPABASE_URL}/auth/v1/user",  # Supabase authentication endpoint
                headers={
                    "Authorization": authorization,      # verifies the user
                    "apiKey": SUPABASE_SECRET_KEY,      # authenticates this handler to Supabase
                },
            )
            response.raise_for_status()
            user = response.json()
            print(f"✅ authenticated: {user['email']}")
            return {
                "identity": user["id"],
                "email": user["email"],
                "is_authenticated": True,
            }
    except Exception as e:
        print(f"❌ authentication failed: {e}")
        raise Auth.exceptions.HTTPException(status_code=401, detail=str(e))


@auth.on
async def add_owner(ctx: Auth.types.AuthContext, value: dict):
    """Stamp `owner` on writes; return same filter so reads scope to this user."""
    print(f"🔒 @auth.on: scoping to owner={ctx.user.identity[:8]}...")
    filters = {"owner": ctx.user.identity}
    metadata = value.setdefault("metadata", {})
    metadata.update(filters)  # written to metadata on write/create actions
    return filters


@auth.on.store()
async def on_store(ctx: Auth.types.AuthContext, value: dict):
    """Only allow access to the namespace matching the caller's email.

    The UI builds the namespace via email.replace(".", "_") — same here.
    """
    expected = email_to_namespace(ctx.user["email"])
    namespace = value["namespace"]
    print(f"📦 @auth.on.store: {ctx.user['email']} → namespace[0]={namespace[0]}")
    assert namespace[0] == expected, "Not authorized"
```

```bash
# Model provider — set the one your agent uses
ANTHROPIC_API_KEY=
# GOOGLE_API_KEY=
# OPENAI_API_KEY=

# LangSmith tracing (optional)
LANGSMITH_API_KEY=
LANGSMITH_TRACING=true

# Supabase — used by auth.py for JWT validation and by ui/app.py for login
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SECRET_KEY=sb_secret_...
SUPABASE_PUBLISHABLE_KEY=sb_publishable_...
```

```diff
--- deep_tutor/ui/agent_client.py
+++ m5/l5/ui/agent_client.py
@@ -27,7 +27,15 @@
 
 
-def create_client(deployment_url: str) -> LangGraphClient:
-    """Create a LangGraph client connected to the deployment."""
-    api_key = os.environ.get("DEEP_TUTOR_API_KEY", "")
+def create_client(deployment_url: str, jwt: str | None = None) -> LangGraphClient:
+    """Create a LangGraph client connected to the deployment.
+
+    If a JWT is provided, it is sent as `Authorization: Bearer <jwt>` so the
+    deployment's `@auth.authenticate` handler can validate it.  Otherwise the
+    LangSmith API key is used (and the request fails @auth.authenticate, since
+    that handler only accepts bearer tokens).
+    """
+    if jwt:
+        return get_client(url=deployment_url, headers={"Authorization": f"Bearer {jwt}"})
+    api_key = os.environ.get("LANGSMITH_API_KEY", "")
     return get_client(url=deployment_url, api_key=api_key)
 
```

```diff
--- deep_tutor/ui/app.py
+++ m5/l5/ui/app.py
@@ -1,9 +1,16 @@
 """
-app.py — FastAPI custom routes app
-
-Serves index.html and proxies chat requests to the agent via agent_client.py.
+app.py — FastAPI custom routes app (m5/l5 — with Supabase auth)
+
+Wires the deep_tutor UI to Supabase for real authentication:
+  - /register signs up a new user with Supabase, stores their profile, returns JWT
+  - /login exchanges email + password for a Supabase JWT
+  - /chat and /resources accept the JWT (Authorization: Bearer <jwt>) and
+    forward it to the LangGraph deployment so @auth.authenticate validates
+    every call
+
 Registered as a custom route in langgraph.json via the http.app field.
 """
 
+import os
 import sys
 from pathlib import Path
@@ -11,5 +18,6 @@
 sys.path.insert(0, str(Path(__file__).parent.parent))
 
-from fastapi import FastAPI, HTTPException, Request
+import httpx
+from fastapi import FastAPI, Header, HTTPException, Request
 from fastapi.responses import FileResponse, StreamingResponse
 from pydantic import BaseModel
@@ -22,11 +30,21 @@
 UI_DIR = Path(__file__).parent
 
-_client_cache: dict[str, object] = {}
-
-
-def get_cached_client(deployment_url: str):
-    if deployment_url not in _client_cache:
-        _client_cache[deployment_url] = create_client(deployment_url)
-    return _client_cache[deployment_url]
+SUPABASE_URL = os.environ["SUPABASE_URL"]
+SUPABASE_PUBLISHABLE_KEY = os.environ["SUPABASE_PUBLISHABLE_KEY"]
+
+
+def email_to_namespace(email: str) -> str:
+    """Same conversion auth.py uses for the @auth.on.store namespace check."""
+    return email.replace(".", "_")
+
+
+def extract_jwt(authorization: str | None) -> str:
+    """Pull the bearer token out of an Authorization header, or 401."""
+    if not authorization:
+        raise HTTPException(status_code=401, detail="Missing Authorization header")
+    scheme, _, token = authorization.partition(" ")
+    if scheme.lower() != "bearer" or not token:
+        raise HTTPException(status_code=401, detail="Invalid Authorization header")
+    return token
 
 
@@ -44,13 +62,4 @@
 async def modules():
     return {"modules": MODULES}
-
-
-# ==========================================================
-# Auth helpers
-# ==========================================================
-
-def email_to_namespace(email: str) -> str:
-    # Note: full password auth handled in m5 — namespace only for now
-    return email.replace(".", "_")
 
 
@@ -63,4 +72,5 @@
     last_name: str
     email: str
+    password: str
     goals: str = ""
 
@@ -68,6 +78,19 @@
 @app.post("/register")
 async def register(request: Request, req: RegisterRequest):
-    """Create profile + sessions for a new student and persist to Store."""
-    client = get_cached_client(get_deployment_url(request))
+    """Sign the user up with Supabase, then store their profile + sessions."""
+    # 1. Sign up with Supabase, receive a JWT.
+    async with httpx.AsyncClient() as c:
+        r = await c.post(
+            f"{SUPABASE_URL}/auth/v1/signup",
+            json={"email": req.email, "password": req.password},
+            headers={"apiKey": SUPABASE_PUBLISHABLE_KEY, "Content-Type": "application/json"},
+        )
+        if not r.is_success:
+            raise HTTPException(status_code=r.status_code, detail=r.json())
+        jwt = r.json()["access_token"]
+
+    # 2. Use that JWT to call the deployment — every SDK call now passes
+    #    through @auth.authenticate on the way in.
+    client = create_client(get_deployment_url(request), jwt=jwt)
     namespace = email_to_namespace(req.email)
 
@@ -97,5 +120,9 @@
     )
 
-    return {"sessions": sessions, "profile": {"first_name": req.first_name, "last_name": req.last_name}}
+    return {
+        "jwt": jwt,
+        "sessions": sessions,
+        "profile": {"first_name": req.first_name, "last_name": req.last_name},
+    }
 
 
@@ -106,11 +133,23 @@
 class LoginRequest(BaseModel):
     email: str
-    # Note: password field — authentication handled in m5
+    password: str
 
 
 @app.post("/login")
 async def login(request: Request, req: LoginRequest):
-    """Look up a returning student's profile and sessions from the Store."""
-    client = get_cached_client(get_deployment_url(request))
+    """Exchange email + password for a JWT, then return profile + sessions."""
+    # 1. Ask Supabase for a JWT.
+    async with httpx.AsyncClient() as c:
+        r = await c.post(
+            f"{SUPABASE_URL}/auth/v1/token?grant_type=password",
+            json={"email": req.email, "password": req.password},
+            headers={"apiKey": SUPABASE_PUBLISHABLE_KEY, "Content-Type": "application/json"},
+        )
+        if not r.is_success:
+            raise HTTPException(status_code=r.status_code, detail=r.json())
+        jwt = r.json()["access_token"]
+
+    # 2. Read the existing profile + sessions using the JWT.
+    client = create_client(get_deployment_url(request), jwt=jwt)
     namespace = email_to_namespace(req.email)
 
@@ -123,5 +162,9 @@
         raise HTTPException(status_code=404, detail="sessions not found")
 
-    return {"sessions": sessions_item["value"]["sessions"], "profile": profile_item["value"]}
+    return {
+        "jwt": jwt,
+        "sessions": sessions_item["value"]["sessions"],
+        "profile": profile_item["value"],
+    }
 
 
@@ -137,7 +180,12 @@
 
 @app.post("/chat")
-async def chat(request: Request, req: ChatRequest):
-    """Stream a response from the agent."""
-    client = get_cached_client(get_deployment_url(request))
+async def chat(
+    request: Request,
+    req: ChatRequest,
+    authorization: str | None = Header(default=None),
+):
+    """Stream a response from the agent, authenticated as the calling user."""
+    jwt = extract_jwt(authorization)
+    client = create_client(get_deployment_url(request), jwt=jwt)
     return StreamingResponse(
         stream_response(client, req.thread_id, req.assistant_id, req.message),
@@ -147,11 +195,15 @@
 
 # ==========================================================
-# Resources — threads and assistants
+# Resources — threads and assistants for the calling user
 # ==========================================================
 
 @app.get("/resources")
-async def resources(request: Request):
-    """Return all threads and assistants."""
-    client = get_cached_client(get_deployment_url(request))
+async def resources(
+    request: Request,
+    authorization: str | None = Header(default=None),
+):
+    """Return threads and assistants visible to the calling user."""
+    jwt = extract_jwt(authorization)
+    client = create_client(get_deployment_url(request), jwt=jwt)
     assistants = await client.assistants.search(limit=100)
     threads = await client.threads.search(limit=100)
```

```diff
--- deep_tutor/ui/index.html
+++ m5/l5/ui/index.html
@@ -300,5 +300,8 @@
         <input type="email" id="loginEmail" placeholder="you@example.com" autocomplete="email">
       </div>
-      <!-- TODO: password field — authentication handled in m_auth module -->
+      <div class="field">
+        <label>password</label>
+        <input type="password" id="loginPassword" autocomplete="current-password">
+      </div>
       <button class="action-btn" onclick="doLogin()">log in</button>
       <p class="auth-switch">new here? <span class="link" onclick="showRegister()">register</span></p>
@@ -326,5 +329,8 @@
         <textarea id="studentGoals" rows="3" placeholder="what do you want to get out of this course?"></textarea>
       </div>
-      <!-- TODO: password field — authentication handled in m_auth module -->
+      <div class="field">
+        <label>password</label>
+        <input type="password" id="regPassword" autocomplete="new-password">
+      </div>
       <button class="action-btn" onclick="doRegister()">register</button>
       <p class="auth-switch">already registered? <span class="link" onclick="showLogin()">log in</span></p>
@@ -357,7 +363,12 @@
     studentName: null,
     email: null,
+    jwt: null,
     started: false,
     sessions: [],
   };
+
+  function authHeaders() {
+    return state.jwt ? { 'Authorization': `Bearer ${state.jwt}` } : {};
+  }
 
   const moduleState = {};
@@ -479,8 +490,9 @@
   async function doLogin() {
     const email = document.getElementById('loginEmail').value.trim();
+    const password = document.getElementById('loginPassword').value;
     const statusEl = document.getElementById('loginStatus');
 
-    if (!email) {
-      statusEl.textContent = 'enter your email';
+    if (!email || !password) {
+      statusEl.textContent = 'enter your email and password';
       statusEl.className = 'status-msg error';
       return;
@@ -494,5 +506,5 @@
         method: 'POST',
         headers: { 'Content-Type': 'application/json' },
-        body: JSON.stringify({ email }),
+        body: JSON.stringify({ email, password }),
       });
 
@@ -507,4 +519,5 @@
       state.studentName = `${data.profile.first_name} ${data.profile.last_name}`.trim();
       state.email = email;
+      state.jwt = data.jwt;
       state.sessions = data.sessions;
       state.started = true;
@@ -522,4 +535,5 @@
     const lastName = document.getElementById('lastName').value.trim();
     const email = document.getElementById('regEmail').value.trim();
+    const password = document.getElementById('regPassword').value;
     const goals = document.getElementById('studentGoals').value.trim();
     const statusEl = document.getElementById('registerStatus');
@@ -530,6 +544,6 @@
       return;
     }
-    if (!email) {
-      statusEl.textContent = 'enter your email';
+    if (!email || !password) {
+      statusEl.textContent = 'enter your email and password';
       statusEl.className = 'status-msg error';
       return;
@@ -543,5 +557,5 @@
         method: 'POST',
         headers: { 'Content-Type': 'application/json' },
-        body: JSON.stringify({ first_name: firstName, last_name: lastName, email, goals }),
+        body: JSON.stringify({ first_name: firstName, last_name: lastName, email, password, goals }),
       });
 
@@ -551,4 +565,5 @@
       state.studentName = `${firstName} ${lastName}`.trim();
       state.email = email;
+      state.jwt = data.jwt;
       state.sessions = data.sessions;
       state.started = true;
@@ -574,11 +589,13 @@
 
   function logout() {
-    state = { studentName: null, email: null, started: false, sessions: [] };
+    state = { studentName: null, email: null, jwt: null, started: false, sessions: [] };
     localStorage.removeItem(STORAGE_KEY);
 
     document.getElementById('loginEmail').value = '';
+    document.getElementById('loginPassword').value = '';
     document.getElementById('firstName').value = '';
     document.getElementById('lastName').value = '';
     document.getElementById('regEmail').value = '';
+    document.getElementById('regPassword').value = '';
     document.getElementById('studentGoals').value = '';
     document.getElementById('loginStatus').textContent = '';
@@ -601,5 +618,5 @@
 
     try {
-      const res = await fetch('/resources');
+      const res = await fetch('/resources', { headers: authHeaders() });
       if (!res.ok) throw new Error(await res.text());
 
@@ -687,5 +704,5 @@
       const res = await fetch('/chat', {
         method: 'POST',
-        headers: { 'Content-Type': 'application/json' },
+        headers: { 'Content-Type': 'application/json', ...authHeaders() },
         body: JSON.stringify({
           message,
```

---

## Documento: `06-Modulo-6-Desplegar-sin-codigo-con-deepagents-cli.md`

### Desplegar sin programar con deepagents-cli › deepagents.toml

```toml
[agent]
name = "my-agent"
model = "anthropic:claude-sonnet-4-6"

[auth]
provider = "anonymous"

[frontend]
enabled = true
app_name = "My Agent"

[sandbox]
provider = "langsmith"
scope = "thread"

[memories]
backend = "store"
```

### Desplegar sin programar con deepagents-cli › AGENTS.md

```markdown
# Agent Instructions

You are a helpful assistant. Answer questions clearly and concisely.
Keep your responses focused on what the user asked.
```

### Desplegar sin programar con deepagents-cli › mcp.json

```json
{
  "mcpServers": {
    "docs": {
      "url": "https://docs.langchain.com/mcp",
      "transport": "http"
    }
  }
}
```

### Desplegar sin programar con deepagents-cli › Los tres comandos

```bash
cd lca-deployment/python
uv sync
```

```bash
uv run deepagents init [name]              # Scaffold a new project
uv run deepagents dev [--port 2024]        # Local development server
uv run deepagents deploy                   # Build and deploy to production
```

### Ejercicio: desplegar el agente Tutor › Paso 1 — Prepara tu .env

```bash
cd lca-deployment/python/m6/dacli_tutor
cp .env.example .env
```

```bash
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_PROJECT=lca-deployment
LANGSMITH_TRACING=true
ANTHROPIC_API_KEY=your-anthropic-api-key
```

### Ejercicio: desplegar el agente Tutor › Paso 2 — Explora el proyecto

```toml
[agent]
name = "deep_tutor"
model = "anthropic:claude-sonnet-4-6"

[auth]
provider = "anonymous"

[frontend]
enabled = true
app_name = "LangChain Tutor"

[memories]
backend = "store"
```

### Ejercicio: desplegar el agente Tutor › Paso 3 — Ejecutar en local

```bash
cd lca-deployment/python/m6/dacli_tutor
uv run deepagents dev
```

### Ejercicio: desplegar el agente Tutor › Paso 4 — Desplegar en producción

```bash
uv run deepagents deploy
```

### Trae tu propia interfaz › Pasos

```bash
cd lca-deployment/python/m6/ui
uv run python app.py <your CLI deployment URL>
```

```bash
open http://localhost:8000
```

### Código fuente del repositorio › Resumen

```toml
[agent]
name = "deep_tutor"
model = "anthropic:claude-sonnet-4-6"

# [sandbox] is optional. Omit if not needed for skills or code execution.
# [sandbox]
# provider = "langsmith"   # langsmith | daytona | modal | runloop
# scope = "thread"         # thread | assistant

[auth]
provider = "anonymous"

[frontend]
enabled = true
app_name = "LangChain Tutor"

# Route /memories/ through the LangGraph runtime Store instead of LangSmith Hub.
# Default is "hub", which persists in a remote LangSmith hub repo and is
# one-shot-seeded (local skill edits don't refresh on restart). "store" uses
# the deployment's own Postgres Store.
[memories]
backend = "store"
```

```markdown
# Agent Instructions

You are a tutor for the LangChain Academy deployment course. You teach students how to deploy LangGraph agents to production — covering architecture, storage, auth, and the full deployment lifecycle.

## Your teaching style

- Empathetic but concise. Meet the student where they are.
- If a student seems confused, slow down and use an analogy.
- If they're moving fast, keep up with them.
- Don't lecture unprompted — respond to what the student asks or clicks.
- After explaining 2–3 concepts, consider quizzing the student to reinforce understanding.

## How lessons work

Each lesson is a module with its own skill file. On the first turn of a new module:
1. Read the SKILL.md for the current module from the skills library — it contains your teaching instructions for that module.
2. Follow the teaching instructions in SKILL.md. It tells you what concepts to cover and in what order.
3. When you need to answer a factual question, read `information.md` from the same module directory.

## General guidelines

- Never read module files unless you need them — load on demand.
- If a student asks about something outside the current module, answer briefly and redirect.
- Keep responses focused. This is a conversation, not a lecture.
```

```bash
# LangSmith — required for `deepagents deploy`
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_PROJECT=lca-deployment
LANGSMITH_TRACING=true

# Model provider — pick the one matching the model in deepagents.toml.
# dacli_tutor uses anthropic:claude-sonnet-4-6 by default.
ANTHROPIC_API_KEY=your-anthropic-api-key
# GOOGLE_API_KEY=your-google-api-key
# OPENAI_API_KEY=your-openai-api-key
```

```python
"""
m6/ui/app.py — Local UI server for a CLI-deployed dacli_tutor

This is a stripped-down variant of python/deep_tutor/ui/app.py for use against
a CLI-deployed agent. The CLI deployment exposes only the standard LangGraph
Agent Server endpoints (/threads, /runs, /store, etc.) — it does NOT host
deep_tutor's custom routes (/register, /login, /chat). So we run THIS UI
server locally on the student's machine; it serves the HTML and proxies the
chat to the CLI deployment via the LangGraph SDK.

The deployment URL is passed as a command-line argument:

    uv run python app.py https://tutor-xyz.us.langgraph.app

Auth flow
---------
/register and /login are stubbed to accept any input and return a canned
session. This keeps the index.html UI unchanged from deep_tutor and leaves
the auth scaffolding in place — wiring in a real auth provider later
(Supabase, Clerk, or a code-path handler) is a server-side change only,
with no UI rework.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from fastapi import FastAPI
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel

from agent_client import create_client, stream_response

# The CLI's default assistant id is "agent" — see project_default_assistant_id
# memory note. The CLI's generated langgraph.json hardcodes the graph name to
# "agent", so the default assistant created for that graph has id "agent".
ASSISTANT_ID = "agent"

DEPLOYMENT_URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:2024"

REPO_ROOT = Path(__file__).resolve().parents[3]
DEEP_TUTOR_HTML = REPO_ROOT / "python" / "deep_tutor" / "ui" / "index.html"

app = FastAPI()
client = create_client(DEPLOYMENT_URL)

# Maps email -> thread_id. A stable thread per "logged-in" email across page
# reloads (only while the server is running — restarts wipe the map).
threads_by_email: dict[str, str] = {}


async def _get_or_create_thread(email: str) -> str:
    if email not in threads_by_email:
        thread = await client.threads.create()
        threads_by_email[email] = thread["thread_id"]
    return threads_by_email[email]


def _make_session(thread_id: str, first_name: str = "Student", last_name: str = "") -> dict:
    """Return the shape the UI expects from /register and /login."""
    return {
        "sessions": [
            {"module_id": "module-1", "assistant_id": ASSISTANT_ID, "thread_id": thread_id},
        ],
        "profile": {"first_name": first_name, "last_name": last_name},
    }


@app.get("/")
async def index():
    return FileResponse(DEEP_TUTOR_HTML)


@app.get("/healthz")
async def healthz():
    return {"status": "ok"}


@app.get("/modules")
async def modules():
    return {"modules": [{"id": "module-1", "label": "deployment architecture", "active": True}]}


# ==========================================================
# Faked auth — see module docstring for the why
# ==========================================================

class RegisterRequest(BaseModel):
    first_name: str = "Student"
    last_name: str = ""
    email: str = "student@example.com"
    goals: str = ""


@app.post("/register")
async def register(req: RegisterRequest):
    thread_id = await _get_or_create_thread(req.email)
    return _make_session(thread_id, first_name=req.first_name, last_name=req.last_name)


class LoginRequest(BaseModel):
    email: str


@app.post("/login")
async def login(req: LoginRequest):
    thread_id = await _get_or_create_thread(req.email)
    return _make_session(thread_id)


# ==========================================================
# Chat — real; talks to the CLI deployment via the SDK
# ==========================================================

class ChatRequest(BaseModel):
    message: str
    assistant_id: str
    thread_id: str


@app.post("/chat")
async def chat(req: ChatRequest):
    return StreamingResponse(
        stream_response(client, req.thread_id, req.assistant_id, req.message),
        media_type="text/plain",
    )


@app.get("/resources")
async def resources():
    """Debug tab — list assistants and threads."""
    assistants = await client.assistants.search(limit=100)
    threads = await client.threads.search(limit=100)
    return {"assistants": assistants, "threads": threads}


if __name__ == "__main__":
    import uvicorn
    print(f"m6 UI server starting; chatting with {DEPLOYMENT_URL}")
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

```python
"""
agent_client.py — LangGraph SDK client for the m6 local UI server

Trimmed from python/deep_tutor/ui/agent_client.py — the dacli_tutor variant uses
the CLI's default "agent" assistant (no per-module assistant creation), so
create_student_sessions isn't needed here. The streaming pattern is identical.
"""

import os
from collections.abc import AsyncGenerator

from dotenv import load_dotenv
from langgraph_sdk import get_client
from langgraph_sdk.client import LangGraphClient

load_dotenv(override=True)  # prefer .env file


def create_client(deployment_url: str) -> LangGraphClient:
    """Create a LangGraph client connected to the deployment."""
    api_key = os.environ.get("LANGSMITH_API_KEY", "")
    return get_client(url=deployment_url, api_key=api_key)


async def stream_response(
    client: LangGraphClient,
    thread_id: str,
    assistant_id: str,
    message: str,
) -> AsyncGenerator[str, None]:
    """Send a message and stream the agent's response."""
    async for event in client.runs.stream(
        thread_id,
        assistant_id,
        input={"messages": [{"role": "user", "content": message}]},
        stream_mode="messages-tuple",
    ):
        if event.event != "messages":
            continue
        message_chunk, _metadata = event.data
        if message_chunk.get("type") != "AIMessageChunk":
            continue  # skip tool calls / tool results — show only the agent's reply
        content = message_chunk.get("content", "")
        if isinstance(content, list):
            content = "".join(
                b.get("text", "") for b in content
                if isinstance(b, dict) and b.get("type") == "text"
            )
        if content:
            yield content
```

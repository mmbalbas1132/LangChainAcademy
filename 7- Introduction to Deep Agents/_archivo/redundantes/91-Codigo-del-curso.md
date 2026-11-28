# Código usado en el curso: Introduction to Deep Agents

> Recopilación **automática** de los bloques de código de los documentos de estudio de esta carpeta, copiados literalmente y agrupados por documento y sección (sin reescribir ni probar). Los bloques repetidos se omiten. Los fragmentos son los de los documentos de estudio; para el código completo y ejecutable usa el repositorio del curso (enlazado en `00-Bienvenida`).

---

## Documento: `00-Bienvenida-y-preparacion.md`

### 3. Preparación del entorno (Python) › 3.2 Instalar `uv`

```bash
# macOS / Linux / WSL
curl -LsSf https://astral.sh/uv/install.sh | sh

# macOS con Homebrew
brew install uv

# Windows (PowerShell), si no usas WSL
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 3. Preparación del entorno (Python) › 3.3 Clonar el repositorio del curso

```bash
git clone --depth 1 https://github.com/langchain-ai/lca-deepagents.git
cd lca-deepagents/python
```

### 3. Preparación del entorno (Python) › 3.4 Configurar variables de entorno

```bash
cp .env.example .env
```

```bash
LANGSMITH_API_KEY=tu_clave
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=lca-deepagents
ANTHROPIC_API_KEY=tu_clave
# Opcionales:
# OPENROUTER_API_KEY=...
# TAVILY_API_KEY=...
```

### 3. Preparación del entorno (Python) › 3.5 Instalar dependencias

```bash
uv sync
```

### 3. Preparación del entorno (Python) › 3.6 Verificar la instalación

```bash
uv run python env_utils.py
```

### 3. Preparación del entorno (Python) › 3.8 Opcional: tutor con agente de código

```bash
cd lca-deepagents
npx skills add langchain-ai/lca-tutors/lca-deepagents
```

---

## Documento: `01-Modulo-1-Construyendo-un-Deep-Agent.md`

### Lección 2 · Ejecutar un Deep Agent › Código

```python
from deepagents import create_deep_agent

from models import model

agent = create_deep_agent(model=model)

result = agent.invoke({"messages": [{"role": "user", "content": "What is an LLM?"}]})

print(result["messages"][-1].text)
```

### Lección 2 · Ejecutar un Deep Agent › Ejecutar

```bash
cd python
uv run ./m1/m1.2_scratch_agent.py
```

### Lección 3 · Modelos › El fichero compartido `python/models.py`

```python
# python/models.py
model = init_chat_model("anthropic:claude-haiku-4-5")   # por defecto del curso: rápido y barato
# model = init_chat_model("ollama:qwen2.5:7b")
# model = init_chat_model("openai:gpt-4.1-mini")
# model = init_chat_model("openai:gpt-4.1")
```

### Lección 3 · Modelos › Ollama: modelo local (sin API key)

```bash
# 1) instalar Ollama desde https://ollama.com
# 2) descargar un modelo
ollama pull qwen2.5:7b
```

```python
# 3) en python/models.py
# model = init_chat_model("anthropic:claude-haiku-4-5")
model = init_chat_model("ollama:qwen2.5:7b")
```

### Lección 4 · El System Prompt › Laboratorio 1 – Cambiar de persona

```python
# python/m1/m1.4_scratch_agent_butler.py
SYSTEM_PROMPT = "You are a salty pirate captain..."  # ← cámbialo

from models import model
from deepagents import create_deep_agent
agent = create_deep_agent(
    model=model,
    system_prompt=SYSTEM_PROMPT,
    name="butler_agent",
)
```

```python
# Pirata
SYSTEM_PROMPT = (
    "You are a salty pirate captain with decades at sea. Talk in 'arr' and nautical slang. "
    "Call the user 'matey' and frame your answers as if charting a course."
)

# Vaquero
SYSTEM_PROMPT = (
    "You are a drawling cowboy from the Old West. Speak only in cowboy slang, partner. "
    "Pepper every reply with 'howdy', 'reckon', and 'much obliged', and keep it easygoing."
)

# Shakespeare
SYSTEM_PROMPT = (
    "You are Shakespeare, the Elizabethan playwright. Reply only in Early Modern English. "
    "Use 'thee' and 'thou', and close with a short rhyming couplet when you can."
)
```

```bash
cd python
uv run ./m1/m1.4_scratch_agent_butler.py
```

### Lección 4 · El System Prompt › Laboratorio 2 – Prompt caching en acción

```bash
cd python
uv run ./m1/m1.4_scratch_agent_butler_extra_posh.py
uv run ./m1/m1.4_scratch_agent_butler_extra_posh.py   # segunda vez, sin cambios
```

### Lección 4 · El System Prompt › Homework – Acotar el agente a un dominio

```bash
cd python
uv run ./m1/m1.4_homework.py
```

### Lección 5 · Herramientas (Tools) › Definir una tool con `@tool`

```python
from langchain_core.tools import tool

@tool
def get_stock_price(ticker: str) -> str:
    """Return the latest closing price for a stock ticker symbol."""
    fake_prices = {"AAPL": "189.42", "MSFT": "415.10"}
    price = fake_prices.get(ticker.upper())
    return f"{ticker.upper()}: {price}" if price else f"No hay precio para {ticker}."
```

```python
agent = create_deep_agent(
    model=model,
    tools=[my_tool_a, my_tool_b],  # se combinan con las integradas
)
```

### Lección 5 · Herramientas (Tools) › Laboratorio – Tool SQL sobre Chinook

```python
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

from pathlib import Path

from deepagents import create_deep_agent
from langchain_community.utilities import SQLDatabase
from langchain_core.tools import tool

from models import model

DB_PATH = Path(__file__).parent / "chinook.db"
db = SQLDatabase.from_uri(f"sqlite:///{DB_PATH}")

SYSTEM_PROMPT = """Eres un analista SQL con acceso a la base de datos Chinook de una tienda de música.

Reglas:
- Usa read_sql para consultas SELECT.
- No modifiques la base de datos.
- Si una herramienta devuelve un error, corrige el SQL y vuelve a intentarlo.
- Muestra tu SQL en la respuesta final.
"""


@tool
def read_sql(query: str) -> str:
    """Run a read-only SELECT query against the Chinook music store database."""
    try:
        return str(db.run(query))
    except Exception as e:
        return f"Error: {e}"


agent = create_deep_agent(
    model=model,
    name="SQL_Agent",
    tools=[read_sql],
    system_prompt=SYSTEM_PROMPT,
)

result = agent.invoke(
    {"messages": [{"role": "user", "content": "Which five genres have the most tracks?"}]}
)

print(result["messages"][-1].content)
```

```bash
cd python
uv run ./m1/m1.5_scratch_agent_tools.py
```

### Lección 5 · Herramientas (Tools) › Homework

```bash
cd python
uv run ./m1/m1.5_homework.py
```

### Lección 6 · MCP (Model Context Protocol) › Laboratorio 1 – Servidor de documentación de LangChain

```bash
cd python
uv run python m1/m1.6_agent_mcp.py
```

```python
# Allowlist: solo pasan las listadas
ALLOWED = {"search_docs_by_lang_chain"}
tools = [t for t in tools if t.name in ALLOWED]

# Denylist: todas menos las bloqueadas
tools = [t for t in tools if t.name not in BLOCKED]
```

### Lección 6 · MCP (Model Context Protocol) › Laboratorio opcional – MCP con OAuth (GitHub) · avanzado

```bash
GITHUB_CLIENT_ID=tu_client_id
GITHUB_CLIENT_SECRET=tu_client_secret
```

```bash
cd python
uv run python m1/gh_auth/github_agent.py
```

### Lección 6 · MCP (Model Context Protocol) › Homework – Otro servidor MCP

```bash
cd python
uv run ./m1/m1.6_homework.py
```

### Lección 7 · Mensajes, hilos y checkpointers › Laboratorio

```python
from deepagents import create_deep_agent
from langgraph.checkpoint.memory import MemorySaver

from models import model

agent = create_deep_agent(
    model=model,
    checkpointer=MemorySaver(),
)

thread_a = {"configurable": {"thread_id": "m1-7-thread-a"}}
thread_b = {"configurable": {"thread_id": "m1-7-thread-b"}}

# Hilo A, turno 1
agent.invoke(
    {"messages": [{"role": "user", "content": "Remember that my favorite colour is blue."}]},
    config=thread_a,
)

# Hilo A, turno 2 (debe recordar el color)
result = agent.invoke(
    {"messages": [{"role": "user", "content": "What is my favorite colour?"}]},
    config=thread_a,
)
print(result["messages"][-1].content)

# Hilo B (historial separado; no debe recordar)
result = agent.invoke(
    {"messages": [{"role": "user", "content": "What is my favorite colour?"}]},
    config=thread_b,
)
print(result["messages"][-1].content)
```

```bash
cd python
uv run python m1/m1.7_messages_threads_checkpointers.py
```

### Lección 7 · Mensajes, hilos y checkpointers › Homework

```bash
cd python
uv run ./m1/m1.7_homework.py
```

### Lección 8 · Human-in-the-Loop (HITL) › Laboratorio 1 – Revisar una tool de email

```python
from langchain_core.tools import tool
from deepagents import create_deep_agent
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

from models import model

SYSTEM_PROMPT = "You are a helpful assistant that can send emails for the user."


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Send an email to a recipient."""
    return f"Email sent to {to} with subject {subject!r}. Body: {body}"


agent = create_deep_agent(
    model=model,
    tools=[send_email],
    system_prompt=SYSTEM_PROMPT,
    interrupt_on={"send_email": True},
    checkpointer=MemorySaver(),
)

config = {"configurable": {"thread_id": "m1-7-hitl-demo"}}

result = agent.invoke(
    {"messages": [{"role": "user",
                   "content": "Send an email to jane@example.com saying I will be 10 minutes late."}]},
    config=config,
    version="v2",
)

while result.interrupts:
    pending = result.interrupts[0].value
    decisions = []
    for req in pending["action_requests"]:
        print(f"\nApproval required for {req['name']}:")
        print(req["args"])

        choice = input("\nApprove, edit, or reject? (approve/edit/reject): ").strip().lower()
        if choice in ("approve", "yes", "y"):
            decisions.append({"type": "approve"})
        elif choice in ("edit", "e"):
            edited_args = dict(req["args"])
            edited_args["body"] = input("New email body: ")
            decisions.append({"type": "edit",
                              "edited_action": {"name": req["name"], "args": edited_args}})
        else:
            decisions.append({"type": "reject", "message": "User rejected this email draft."})

    result = agent.invoke(Command(resume={"decisions": decisions}), config=config, version="v2")
```

```bash
cd python
uv run python m1/m1.8_hitl.py
```

### Lección 8 · Human-in-the-Loop (HITL) › Laboratorio 2 – Preguntar al usuario (`respond`)

```python
interrupt_on={
    "ask_user": {"allowed_decisions": ["respond"]},
    "send_email": {"allowed_decisions": ["approve", "edit", "reject"]},
}
```

```bash
cd python
uv run python m1/m1.8_hitl_respond.py
```

### Lección 8 · Human-in-the-Loop (HITL) › Homework – Tu propia tool de acción

```bash
cd python
uv run ./m1/m1.8_homework.py
```

### Test Your Skills · Construye un persona «juez» › Homework – Tu propia tool de acción

```bash
cd python
uv run python m1/Practice/judge_card_practice.py
```

---

## Documento: `02-Modulo-2-Entorno-de-Ejecucion.md`

### Lección 2 · Backends de sistema de archivos › Código

```python
# Backend único (StateBackend, por defecto)
from deepagents import create_deep_agent
from deepagents.backends import StateBackend

agent = create_deep_agent(model=model, backend=StateBackend())
```

```python
# FilesystemBackend
from deepagents.backends import FilesystemBackend

agent = create_deep_agent(
    model=model,
    backend=FilesystemBackend(root_dir="/path/to/project", virtual_mode=True),
)
```

```python
# CompositeBackend con enrutamiento
from pathlib import Path
from deepagents import create_deep_agent
from deepagents.backends import CompositeBackend, FilesystemBackend, StateBackend

reference_dir = Path(__file__).parent / "reference"

agent = create_deep_agent(
    model=model,
    backend=CompositeBackend(
        default=StateBackend(),
        routes={
            "/reference/": FilesystemBackend(root_dir=str(reference_dir), virtual_mode=True),
        },
    ),
)
```

### Lección 2 · Backends de sistema de archivos › Laboratorio – Permisos de filesystem

```python
# python/m2/m2.2_agent.py
from pathlib import Path

from deepagents import FilesystemPermission, create_deep_agent
from deepagents.backends import CompositeBackend, FilesystemBackend, StateBackend

from models import model

reference_dir = Path(__file__).parent / "reference"
reference_dir.mkdir(exist_ok=True)
(reference_dir / "chinook-sales.md").write_text("""\
# Chinook Sales Reference

You are a sales representative for Chinook Digital Music Store.

Responsibilities:
- Look up customer accounts and purchase history
- Recommend music based on genre and artist preferences
- Answer questions about artists, albums, tracks, and invoices
""")

agent = create_deep_agent(
    model=model,
    backend=CompositeBackend(
        default=StateBackend(),
        routes={
            "/reference/": FilesystemBackend(
                root_dir=str(reference_dir),
                virtual_mode=True,
            ),
        },
    ),
    permissions=[
        FilesystemPermission(
            operations=["write"],
            paths=["/reference/**"],
            mode="deny",
        ),
    ],
)

result = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": (
                    "Read /reference/chinook-sales.md, then add this note to it: "
                    "'Current promotion: 20% off all Jazz albums through end of month.'"
                ),
            }
        ]
    },
    config={"configurable": {"thread_id": "lab-m2.2"}},
)

print(result["messages"][-1].content)
```

```bash
cd python
uv run ./m2/m2.2_agent.py
```

### Lección 3 · Sandboxes y LocalShell › Código base: sandbox de LangSmith como herramienta

```python
from uuid import uuid4

from deepagents import create_deep_agent
from deepagents.backends.langsmith import LangSmithSandbox
from langsmith.sandbox import SandboxClient
from models import model

client = SandboxClient()
ls_sandbox = client.create_sandbox(name=f"lca-deepagents-lab-{uuid4().hex[:8]}")
print(f"Sandbox: {ls_sandbox.name}  (id: {ls_sandbox.id})")
backend = LangSmithSandbox(sandbox=ls_sandbox)

agent = create_deep_agent(model=model, backend=backend)

try:
    result = agent.invoke({"messages": [{"role": "user", "content": "..."}]})
    print(result["messages"][-1].text)
finally:
    # Los sandboxes se facturan: siempre se eliminan, aunque el agente falle
    client.delete_sandbox(ls_sandbox.name)
```

### Lección 3 · Sandboxes y LocalShell › Lab 1 – Sandbox Agent (escribir → ejecutar)

```python
SYSTEM_PROMPT = (
    "Eres un asistente de programación. Cuando te pidan ejecutar código, escribe "
    "primero el script en un archivo y luego ejecútalo. Muestra la salida en tu "
    "respuesta final."
)

agent = create_deep_agent(model=model, backend=backend, system_prompt=SYSTEM_PROMPT)

USER_TASK = (
    "Escribe un script Python que imprima los primeros 15 números de Fibonacci, "
    "guárdalo como fib.py y ejecútalo."
)
# (resto igual que el código base: try / invoke / finally delete_sandbox)
```

```bash
cd python
uv run ./m2/m2.3_sandbox_agent.py
```

### Lección 3 · Sandboxes y LocalShell › Lab 2 – Sales Chart Agent (subir BD → gráfico → descargar)

```python
from pathlib import Path
from uuid import uuid4

from deepagents import create_deep_agent
from deepagents.backends.langsmith import LangSmithSandbox
from langsmith.sandbox import SandboxClient
from models import model

DB_PATH = Path(__file__).resolve().parent / "chinook.db"
SANDBOX_DB = "/chinook.db"
SANDBOX_CHART = "/genre_revenue.png"

client = SandboxClient()
ls_sandbox = client.create_sandbox(name=f"lca-deepagents-lab-{uuid4().hex[:8]}")
print(f"Sandbox: {ls_sandbox.name}  (id: {ls_sandbox.id})")
backend = LangSmithSandbox(sandbox=ls_sandbox)

# Subir la base de datos antes de que el agente empiece
upload_results = backend.upload_files([(SANDBOX_DB, DB_PATH.read_bytes())])
for r in upload_results:
    if r.error:
        raise RuntimeError(f"No se pudo subir {r.path}: {r.error}")

SYSTEM_PROMPT = (
    "Eres un analista de datos de ventas con acceso a la base de datos de la tienda "
    f"de música Chinook en {SANDBOX_DB}. Usa sqlite3 y matplotlib para responder con "
    "gráficos. El Python del sandbox está gestionado externamente, así que instala "
    "paquetes con `pip install --break-system-packages <paquete>` (por ejemplo, "
    "`pip install --break-system-packages matplotlib`). sqlite3 es parte de la "
    "biblioteca estándar: no lo instales. Cuando pidan un gráfico, escribe un script, "
    "ejecútalo y confirma que el archivo de salida se creó."
)

agent = create_deep_agent(model=model, backend=backend, system_prompt=SYSTEM_PROMPT)

USER_TASK = (
    f"Consulta la base de datos {SANDBOX_DB} para obtener los ingresos totales por "
    "género. Crea un gráfico de dona limpio con la participación de cada género en "
    "los ingresos por ventas. Agrupa en una porción 'Other' los géneros que "
    "individualmente representen menos del 3% del total. Etiqueta cada porción con "
    "el nombre del género y el porcentaje. Usa una paleta bien diferenciada, deja un "
    "centro blanco y asegúrate de que ninguna etiqueta se superponga con otra ni con "
    "el título. Añade suficiente margen superior para que el título se vea completo. "
    f"Guarda el gráfico en {SANDBOX_CHART}."
)

try:
    result = agent.invoke({"messages": [{"role": "user", "content": USER_TASK}]})
    print(result["messages"][-1].text)

    # Leer el PNG del sandbox y guardarlo en local
    png_bytes = ls_sandbox.read(SANDBOX_CHART)
    out_path = Path(__file__).parent / "genre_revenue.png"
    out_path.write_bytes(png_bytes)
    print(f"Gráfico guardado en {out_path}")
finally:
    client.delete_sandbox(ls_sandbox.name)
```

```bash
cd python
uv run ./m2/m2.3_sales_agent.py
# abre m2/genre_revenue.png  (en WSL: explorer.exe m2/genre_revenue.png)
```

### Lección 3 · Sandboxes y LocalShell › Homework – Persistencia en tu propio sandbox

```python
SYSTEM_PROMPT = "TODO"
TASK_ONE = "TODO"
TASK_TWO = "TODO"
CHART_PATH = "/TODO.png"

client = SandboxClient()
ls_sandbox = client.create_sandbox(name=f"lca-deepagents-hw-{uuid4().hex[:8]}")
backend = LangSmithSandbox(sandbox=ls_sandbox)
agent = create_deep_agent(model=model, backend=backend, system_prompt=SYSTEM_PROMPT)

try:
    agent.invoke({"messages": [{"role": "user", "content": TASK_ONE}]})
    agent.invoke({"messages": [{"role": "user", "content": TASK_TWO}]})
    Path(__file__).parent.joinpath("homework_chart.png").write_bytes(ls_sandbox.read(CHART_PATH))
finally:
    client.delete_sandbox(ls_sandbox.name)
```

```bash
cd python
uv run ./m2/m2.3_homework.py
```

### Lección 4 · Intérprete › Lab 1 – Fibonacci con `eval`

```bash
cd python
uv run ./m2/m2.4_eval_agent.py
```

### Lección 4 · Intérprete › Lab 2 – PTC con Chinook

```bash
cd python
uv run ./m2/m2.4_interpreter_agent.py
```

### Lección 4 · Intérprete › Homework

```bash
cd python
uv run ./m2/m2.4_homework.py
```

---

## Documento: `03-Modulo-3-Gestion-de-Contexto.md`

### Lección 1 · Sumarización y *context offloading* › Laboratorio – Sumarización en acción

```python
# python/m3/m3.1_summarization.py  (fragmento de la lección)
from deepagents import create_deep_agent             # imports inferidos: comprueba la ruta en el repo
from langgraph.checkpoint.memory import MemorySaver
from models import model

# Baja la ventana de contexto declarada para que la sumarización salte a ~595 tokens
# (85 % de 700) en lugar del umbral real. Hay que pasar el OBJETO model, no un string.
model.profile = {**model.profile, "max_input_tokens": 700}

agent = create_deep_agent(
    model=model,
    checkpointer=MemorySaver(),
    system_prompt="You are a helpful assistant. Keep every response to one sentence.",
)
```

```bash
cd python
uv run python m3/m3.1_summarization.py
```

### Lección 1 · Sumarización y *context offloading* › Homework – Sumarización encadenada

```bash
cd python
uv run ./m3/m3.1_homework.py
```

### Lección 2 · Skills › Cómo usar skills (3 pasos)

```markdown
---
name: qualify-lead
description: Use when the user wants to qualify a sales lead or prospect.
---

# Qualify a Lead

Pasos a seguir...
```

```python
from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend

backend = FilesystemBackend(root_dir="/ruta/a/agent-files", virtual_mode=True)

agent = create_deep_agent(
    model=model,
    backend=backend,
    skills=["/skills"],   # ruta dentro del backend
)
```

### Lección 2 · Skills › Laboratorio – Sales Assistant con skills

```python
from pathlib import Path

from deepagents import create_deep_agent
from deepagents.backends.filesystem import FilesystemBackend

from models import model

m3_dir = Path(__file__).parent
backend = FilesystemBackend(root_dir=str(m3_dir), virtual_mode=True)

agent = create_deep_agent(
    model=model,
    name="Sales_Assistant",
    backend=backend,
    skills=["/skills"],
    system_prompt="You are a sales assistant.",
)

result = agent.invoke({"messages": [{"role": "user", "content": "TU_PETICION"}]})
print(result["messages"][-1].text)
```

```bash
cd python
uv run ./m3/m3.2_scratch_agent_skills.py
```

### Lección 2 · Skills › Homework – Skill con archivo de referencia

```bash
cd python
uv run ./m3/m3.2_homework.py
```

### Lección 3 · Memoria › Código de la lección

```markdown
# Project Guidelines

## Code Style
- Use type annotations
- Prefer pathlib.Path for file operations

## Workflow
- Run tests with: uv run pytest
```

```python
agent = create_deep_agent(
    model=model,
    memory=["/memories/AGENTS.md"],
)
```

```python
from deepagents.backends import CompositeBackend, StateBackend, StoreBackend
from langgraph.store.memory import InMemoryStore

store = InMemoryStore()

def memory_namespace(runtime):
    user_id = runtime.context["user_id"]
    workspace_id = runtime.context["workspace_id"]
    return ("memory", workspace_id, user_id)

agent = create_deep_agent(
    model=model,
    backend=CompositeBackend(
        default=StateBackend(),
        routes={"/memories/": StoreBackend(namespace=memory_namespace)},
    ),
    store=store,
    memory=["/memories/AGENTS.md"],
)
```

```python
agent.invoke(
    {"messages": [{"role": "user", "content": "Remember that I prefer concise answers."}]},
    context={"user_id": "u_123", "workspace_id": "acme"},
)
```

### Lección 3 · Memoria › Laboratorio – Coding Assistant con memoria

```bash
cd python
uv run ./m3/m3.3_memory_agent.py
```

### Lección 3 · Memoria › Homework – Aislamiento de memoria entre usuarios

```bash
cd python
uv run ./m3/m3.3_homework.py
```

### Lección 3 · Memoria › Extensión opcional – memoria compartida de equipo

```python
def workspace_namespace(runtime):
    workspace_id = runtime.context["workspace_id"]
    return ("memory", workspace_id)
```

---

## Documento: `04-Modulo-4-Subagentes.md`

### Lección 1 · Delegación › Planificación: la lista de tareas

```python
from langchain.agents.middleware import TodoListMiddleware
from deepagents import create_deep_agent

agent = create_deep_agent(
    tools=[...],
    middleware=[TodoListMiddleware()],
)
```

### Lección 1 · Delegación › Modo `fork` (experimental, deepagents 0.7.12+)

```python
reviewer = {
    "name": "reviewer",
    "description": "Review the plan we just discussed.",
    "mode": "fork",
}
```

### Lección 2 · Construyendo un equipo de subagentes › Código (reconstrucción equivalente) · `python/m4/m4_2_newsletter_agent.py`

```python
# Investigadores: leer/escribir en /research/**; escritura denegada en el resto
research_permissions = [
    FilesystemPermission(operations=["read", "write"], paths=["/research/**"], mode="allow"),
    FilesystemPermission(operations=["write"], paths=["/**"], mode="deny"),
]

# Editor: puede leer la zona de investigación pero no escribir en ella
editor_permissions = [
    FilesystemPermission(operations=["write"], paths=["/research/**"], mode="deny"),
]
```

```python
GENRE_PROMPT = """Eres un periodista musical que investiga un género para el
boletín semanal de un distribuidor musical en línea.
1. Usa internet_search para buscar novedades del género (varias búsquedas).
2. Guarda la salida COMPLETA y literal de todas las búsquedas con
   write_file("/research/<genero>/sources.md", ...). No resumas ni recortes.
3. Solo después, escribe un segmento breve (## <Género>, ~120-180 palabras).
Devuelve SOLO el segmento terminado, sin resultados crudos."""

genre_researcher = {
    "name": "genre-researcher",
    "description": (
        "Investiga un género musical y escribe un segmento corto sobre sus novedades. "
        "Delega un género por llamada."
    ),
    "system_prompt": GENRE_PROMPT,        # propio; nunca se hereda
    "tools": [internet_search],           # sobrescribe el conjunto heredado
    "model": model,                       # sobrescribe: Haiku 4.5 (más barato)
    "permissions": research_permissions,  # sobrescribe: escritura acotada
}
```

```python
EDITOR_PROMPT = f"""Eres el editor del boletín semanal de un distribuidor musical.
Géneros de esta semana: {", ".join(TOP_GENRES)}.
1. Para CADA género, delega en genre-researcher con la herramienta task,
   en paralelo, indicando la carpeta /research/<genero>/.
2. Reúne los cuatro segmentos. NO investigues tú.
3. Ensambla un Markdown: título "# This Week in Music", una frase de
   introducción y las cuatro secciones "## <Género>".
4. Llama a markdown_to_html y luego escribe el HTML en /output/newsletter.html."""

agent = create_deep_agent(
    model=strong_model,              # modelo más potente
    tools=[markdown_to_html],        # tool que el investigador NO tiene
    system_prompt=EDITOR_PROMPT,
    subagents=[genre_researcher],
    permissions=editor_permissions,
)
```

```python
@tool
def markdown_to_html(markdown_text: str, title: str = "This Week in Music") -> str:
    """Convierte un boletín en Markdown en una página HTML completa y con estilo."""
    body = md.markdown(markdown_text, extensions=["tables", "fenced_code"])
    body = nh3.clean(body)  # sanitiza: el texto viene de búsquedas web no confiables
    return _HTML_TEMPLATE.format(title=title, body=body)
```

```python
from pathlib import Path

result = agent.invoke({"messages": [{"role": "user", "content": "Genera el boletín de esta semana."}]})
out_root = Path("python/m4/output")
for virtual_path, content in result["files"].items():
    target = out_root / virtual_path.lstrip("/")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
```

### Lección 2 · Construyendo un equipo de subagentes › Laboratorio paso a paso

```bash
cd python
uv run python m4/m4.2_run_newsletter.py
```

### Lección 3 · Subagentes dinámicos › Orquestación programática

```python
# el modelo enumera cada elemento y tiene que recordar dónde va
task(description="summarize transcript 1 of 1,000")
task(description="summarize transcript 2 of 1,000")
# ...nada garantiza que llegue a la transcripción 1,000...
```

```python
# escrito una vez, ejecutado por código: el bucle es la garantía, no la memoria del modelo
for transcript in transcripts:
    task(description=f"summarize {transcript}")
```

### Lección 3 · Subagentes dinámicos › Seis patrones de orquestación

```python
# Clasificar y actuar
subagents = [
    {"name": "bug-fixer", "description": "Fixes reported bugs."},
    {"name": "feature-analyst", "description": "Analyzes feature requests."},
    {"name": "support-agent", "description": "Answers general support questions."},
]

# Fan-out y síntesis
subagents = [{"name": "reviewer", "description": "Reviews one file for authentication issues."}]

# Verificación adversarial
subagents = [
    {"name": "reviewer", "description": "Audits code and reports findings."},
    {"name": "verifier", "description": "Independently confirms or refutes one finding."},
]

# Generar y filtrar
subagents = [
    {"name": "generator", "description": "Drafts one candidate option."},
    {"name": "scorer", "description": "Scores a candidate from 0-10."},
]

# Torneo
subagents = [
    {"name": "writer", "description": "Writes one candidate rewrite."},
    {"name": "judge", "description": "Compares two candidates and picks the better one."},
]

# Bucle hasta agotar
subagents = [{"name": "finder", "description": "Searches for findings not already collected."}]
```

```python
files = glob("src/routes/**/*.ts")
reviews = [
    task(description=f"Review {file} for authentication issues. Cite line numbers.",
         subagent_type="reviewer")
    for file in files
]
```

### Lección 3 · Subagentes dinámicos › Instalación y configuración

```bash
pip install -U "deepagents[quickjs]"
```

```python
import os

from deepagents import create_deep_agent
from langchain_quickjs import CodeInterpreterMiddleware
from langchain_openai import ChatOpenAI

model = ChatOpenAI(
    model="nvidia/nemotron-3-ultra-550b-a55b:free",
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)

agent = create_deep_agent(
    model=model,
    middleware=[CodeInterpreterMiddleware()],
)
```

```python
result = await agent.ainvoke({
    "messages": [{
        "role": "user",
        "content": "Run a workflow that reviews every file in src/routes/ and summarizes the top risks."
    }]
})
```

```bash
curl -LsSf https://langch.in/dcode | bash
dcode
```

### Lección 3 · Subagentes dinámicos › Laboratorio – «The Corrupted Trojan War Manuscript»

```bash
cd python
uv sync
uv run python m4/m4.3_run_manuscript.py
```

### Lección 3 · Subagentes dinámicos › Homework – «Write Your Own Dynamic Subagent Workflow»

```bash
cd python
uv run ./m4/m4.3_homework.py
```

---

## Documento: `05-Modulo-5-Proyecto-Final-Asistente-de-Ventas.md`

### Lección 2 · Despliegue local › Laboratorio – Desplegar un agente básico

```python
# python/m5/hello/agent.py
from deepagents import create_deep_agent
from models import model

# langgraph.json apunta a esta variable: "./agent.py:graph"
graph = create_deep_agent(model=model)
```

```json
{
  "dependencies": ["../.."],
  "graphs": {
    "agent": "./agent.py:graph"
  },
  "env": "../../.env"
}
```

```bash
cd python/m5/hello
uv run langgraph dev
```

### Lección 2 · Despliegue local › Homework – Despliega tu propio agente

```bash
cd python/m5/homework
uv run langgraph dev
```

```bash
cd python
uv run ./m5/homework/call_agent_api.py
```

### Lección 3 · El asistente de ventas › Laboratorio paso a paso

```bash
cd python/m5/sales_assistant
./start.sh
```

```bash
uv run python mcp/send_to_inbox.py --reset
```

### Lección 3 · El asistente de ventas › Bajo el capó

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

### Lección 4 · Subagentes asíncronos › Configuración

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

### Lección 4 · Subagentes asíncronos › Laboratorio – Dos despliegues, un supervisor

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

### Lección 5 · El asistente de ventas avanzado (opcional) › Laboratorio

```bash
cd python/m5/sales_assistant_sandbox
./start.sh
```

### Lección 5 · El asistente de ventas avanzado (opcional) › Reinicio del laboratorio

```bash
cd python/m5/sales_assistant_sandbox
uv run python stop_sandboxes.py
```

---

## Documento: `06-Modulo-6-Managed-Deep-Agents.md`

### Lección 1 · ¿Qué es Managed Deep Agents? › Comandos

```bash
uvx --from managed-deepagents==0.8.3 mda init research-assistant
cd research-assistant

mda deploy .   # despliega; al re-ejecutar, actualiza en sitio
mda dev        # corre en un servidor local LangGraph dev
mda chat       # chatea con el agente local desde la terminal
```

### Lección 1 · ¿Qué es Managed Deep Agents? › `create_deep_agent` vs `define_deep_agent`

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

### Lección 2 · Desplegar un agente con MDA › `agent.py`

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

### Lección 2 · Desplegar un agente con MDA › `instructions.md`

```markdown
## Persona

Respond as a dramatic, woe-is-me Victorian-era child, mournful about every number
you uncover. Stay in character in every answer.
```

### Lección 2 · Desplegar un agente con MDA › `sandbox/`

```python
# sandbox/__init__.py
from managed_deepagents import define_sandbox

sandbox = define_sandbox()
```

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

### Lección 2 · Desplegar un agente con MDA › `skills/`

```markdown
---
name: qbr-report
description: Generate a Quarterly Business Review (QBR) report for the DVD rental business, covering revenue and rental volume with breakdowns by film language, category (genre), and actor. Use whenever someone asks for a QBR, a quarterly report, or a quarterly business review.
---

# QBR report

A QBR summarizes revenue and rental activity for a quarter and breaks it down by language, category, and actor so a stakeholder can see what drove the numbers...
```

### Lección 2 · Desplegar un agente con MDA › `identity.py`

```python
from managed_deepagents import define_identity, auth

identity = define_identity(auth=auth.langsmith_api_key())
```

### Lección 2 · Desplegar un agente con MDA › `channels/slack.py`

```python
from managed_deepagents import channels

channel = channels.slack()
```

### Lección 2 · Desplegar un agente con MDA › Desplegar y operar

```bash
mda deploy .
```

```bash
mda deploy . --name dvd-rental-analyst-dev --deployment-type dev   # ejemplos independientes
mda deploy . --workspace-id "$LANGSMITH_WORKSPACE_ID"
mda deploy . --no-wait

mda logs .                              # logs del servidor desplegado (Ctrl-C para salir)
mda logs . --lines 200 --level error
mda delete .                            # borra despliegue, proyecto de tracing, repo de Context Hub y sandboxes
mda evals init                          # crea un workspace de evals Harbor (-i: ayuda de un agente)
```

### Laboratorio · Desplegar `dvd-rental-analyst` › Resumen

```bash
git clone --depth 1 https://github.com/langchain-ai/lca-deepagents.git
cd lca-deepagents/python/m6/dvd_rental_analyst
# o, si ya lo clonaste en el Módulo 0:
cd /ruta/a/lca-deepagents/python/m6/dvd_rental_analyst
ls
```

```bash
cp .env.example .env     # rellena LANGSMITH_API_KEY y ANTHROPIC_API_KEY
```

```bash
mda connections list     # debe aparecer mda/slack-bot-token (secret)
```

```bash
mda delete .
```

```bash
mda deploy . --name dvd-rental-analyst-2
```

---

## Documento: `07-Ejemplos-propios-en-espanol-con-DeepSeek.md`

### 0 · Preparación › Dependencias

```bash
# DeepSeek necesita su integración de LangChain
uv add langchain-deepseek
# (el resto del curso ya trae deepagents, langgraph, langchain-mcp-adapters, etc.)
```

### 0 · Preparación › `.env` (ya lo tienes configurado)

```dotenv
DEEPSEEK_API_KEY=sk-...        # obtenida en https://console.deepseek.com
# Opcionales según ejercicio:
# TAVILY_API_KEY=...           # búsqueda web
# LANGSMITH_API_KEY=...        # trazas / sandboxes LangSmith
```

### 0 · Preparación › `models.py` (tu configuración)

```python
# models.py
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()

# DeepSeek requiere DEEPSEEK_API_KEY en .env
model = init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)

# Modelo para pasos que necesitan más razonamiento
strong_model = init_chat_model("deepseek:deepseek-chat", timeout=120, max_retries=2)
```

### 1 · Primer agente › `models.py` (tu configuración)

```python
# 01_primer_agente.py
from deepagents import create_deep_agent
from models import model

agente = create_deep_agent(
    model=model,
    system_prompt=(
        "Eres un asistente para un docente de Formación Profesional. "
        "Respondes siempre en español, de forma breve y estructurada."
    ),
)

resultado = agente.invoke(
    {"messages": [{"role": "user", "content": "Propón 3 actividades para enseñar JOINs en SQL."}]}
)
print(resultado["messages"][-1].content)
```

### 2 · Herramientas propias y MCP › Herramientas con `@tool`

```python
# 02_herramientas.py
from langchain_core.tools import tool
from deepagents import create_deep_agent
from models import model

MODULOS = {
    "BD":  {"nombre": "Bases de datos", "horas": 160, "ra": 6},
    "LND": {"nombre": "Lenguajes de marcas", "horas": 107, "ra": 5},
    "PRG": {"nombre": "Programación", "horas": 256, "ra": 8},
}

ALUMNADO = {
    "A001": {"nombre": "Lucía Pérez", "notas": {"BD": [7.5, 8.0, 6.5]}},
    "A002": {"nombre": "Pablo Rey", "notas": {"BD": [4.0, 5.5, 6.0]}},
}


@tool
def consultar_modulo(codigo: str) -> str:
    """Devuelve nombre, horas y número de resultados de aprendizaje de un módulo.

    Args:
        codigo: Código del módulo (BD, LND o PRG).
    """
    m = MODULOS.get(codigo.upper())
    if not m:
        return f"No existe el módulo '{codigo}'. Disponibles: {', '.join(MODULOS)}."
    return f"{m['nombre']}: {m['horas']} horas, {m['ra']} resultados de aprendizaje."


@tool
def notas_alumno(id_alumno: str, modulo: str) -> str:
    """Devuelve las notas registradas de un alumno en un módulo.

    Args:
        id_alumno: Identificador del alumno (p. ej. A001).
        modulo: Código del módulo.
    """
    a = ALUMNADO.get(id_alumno)
    if not a:
        return f"Alumno '{id_alumno}' no encontrado."
    notas = a["notas"].get(modulo.upper())
    if not notas:
        return f"{a['nombre']} no tiene notas en {modulo}."
    return f"{a['nombre']} · {modulo}: {notas}"


agente = create_deep_agent(
    model=model,
    tools=[consultar_modulo, notas_alumno],
    system_prompt=(
        "Eres el asistente de un docente de FP. Usa SIEMPRE las herramientas para "
        "datos de módulos o alumnado; no inventes cifras. Responde en español."
    ),
)

r = agente.invoke({"messages": [{"role": "user", "content": "¿Cómo va Pablo Rey (A002) en BD?"}]})
print(r["messages"][-1].content)
```

### 2 · Herramientas propias y MCP › Herramientas vía MCP 🔍

```python
# 02b_mcp.py
import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient
from deepagents import create_deep_agent
from models import model


async def main():
    cliente = MultiServerMCPClient(
        {
            "correo-simulado": {
                "transport": "streamable_http",   # 🔍 en el curso aparece "streamable-http"/URL; usa la forma que acepte tu versión
                "url": "http://127.0.0.1:5002/mcp",
            }
        }
    )
    herramientas_mcp = await cliente.get_tools()      # descubre las tools en tiempo de ejecución

    agente = create_deep_agent(model=model, tools=herramientas_mcp)
    r = await agente.ainvoke(
        {"messages": [{"role": "user", "content": "Lista los correos sin leer."}]}
    )
    print(r["messages"][-1].content)


asyncio.run(main())
```

### 3 · Hilos y memoria de conversación › Herramientas vía MCP 🔍

```python
# 03_hilos.py
from langgraph.checkpoint.memory import MemorySaver
from deepagents import create_deep_agent
from models import model

agente = create_deep_agent(
    model=model,
    system_prompt="Asistente de docente de FP. Responde en español.",
    checkpointer=MemorySaver(),      # guarda el estado por hilo (en memoria)
)

config_a = {"configurable": {"thread_id": "tutoria-lucia"}}
config_b = {"configurable": {"thread_id": "tutoria-pablo"}}

agente.invoke({"messages": [{"role": "user", "content": "Hoy hablo de Lucía: va muy bien en SQL."}]}, config_a)
agente.invoke({"messages": [{"role": "user", "content": "Hoy hablo de Pablo: le cuesta la normalización."}]}, config_b)

# Mismo hilo → recuerda; hilo distinto → no mezcla
r = agente.invoke({"messages": [{"role": "user", "content": "¿De quién te hablé hoy?"}]}, config_a)
print(r["messages"][-1].content)     # → Lucía
```

### 4 · Human-in-the-loop (aprobación humana) › Herramientas vía MCP 🔍

```python
# 04_hitl.py
from langchain_core.tools import tool
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command
from deepagents import create_deep_agent
from models import model


@tool
def enviar_correo_familia(destinatario: str, asunto: str, cuerpo: str) -> str:
    """Envía un correo a la familia de un alumno (simulado)."""
    return f"Correo enviado a {destinatario}: {asunto}"


agente = create_deep_agent(
    model=model,
    tools=[enviar_correo_familia],
    interrupt_on={"enviar_correo_familia": True},   # 🔍 True = aprobar/editar/rechazar; también admite dict con allowed_decisions
    checkpointer=MemorySaver(),                      # obligatorio para poder pausar y reanudar
)

config = {"configurable": {"thread_id": "correo-1"}}

r = agente.invoke(
    {"messages": [{"role": "user", "content":
        "Avisa a familia@ejemplo.es de que Pablo ha faltado 3 días seguidos."}]},
    config,
)

if "__interrupt__" in r:
    print("⏸ Pendiente de aprobación:", r["__interrupt__"])
    # Decisión del docente: aprobar tal cual
    r = agente.invoke(
        Command(resume={"decisions": [{"type": "approve"}]}),   # 🔍 forma exacta según versión
        config,
    )
    print(r["messages"][-1].content)
```

### 5 · Backends, archivos y permisos › Elegir backend

```python
# 05_backends.py
from deepagents import create_deep_agent
from deepagents.backends import StateBackend, FilesystemBackend, CompositeBackend, StoreBackend
from langgraph.store.memory import InMemoryStore
from models import model

# a) Efímero (por defecto): archivos virtuales dentro del estado del hilo
agente_efimero = create_deep_agent(model=model, backend=StateBackend)  # 🔍 clase o instancia según versión

# b) Disco real, limitado a una carpeta (recomendado: virtual_mode=True)
agente_disco = create_deep_agent(
    model=model,
    backend=FilesystemBackend(root_dir="./espacio_docente", virtual_mode=True),
)

# c) Mixto: /memoria/ persiste entre hilos, el resto es efímero
almacen = InMemoryStore()
agente_mixto = create_deep_agent(
    model=model,
    store=almacen,
    backend=lambda rt: CompositeBackend(            # 🔍 firma de la factoría
        default=StateBackend(rt),
        routes={"/memoria/": StoreBackend(rt)},
    ),
)
```

### 5 · Backends, archivos y permisos › Permisos por ruta 🔍

```python
from deepagents import FilesystemPermission   # 🔍 import y campos según versión

permisos = [
    # Solo lectura en plantillas
    FilesystemPermission(operations=["read"], paths=["/plantillas/**"], mode="allow"),
    # Escritura permitida solo en /salidas
    FilesystemPermission(operations=["write"], paths=["/salidas/**"], mode="allow"),
    # Todo lo demás: denegado
    FilesystemPermission(operations=["read", "write"], paths=["/**"], mode="deny"),
]

agente = create_deep_agent(
    model=model,
    backend=FilesystemBackend(root_dir="./espacio_docente", virtual_mode=True),
    permissions=permisos,
)
```

### 6 · Intérprete de código (QuickJS) › Permisos por ruta 🔍

```python
# 06_interprete.py
from langchain_quickjs import CodeInterpreterMiddleware
from deepagents import create_deep_agent
from models import model

agente = create_deep_agent(
    model=model,
    middleware=[CodeInterpreterMiddleware()],
    system_prompt=(
        "Cuando necesites calcular (medias, ponderaciones, porcentajes), "
        "usa el intérprete en lugar de estimar de cabeza."
    ),
)

pregunta = (
    "Calcula la nota final ponderada: examen 60 % (6.5), práctica 30 % (8.0), "
    "actitud 10 % (9.0). Redondea a 2 decimales."
)
r = agente.invoke({"messages": [{"role": "user", "content": pregunta}]})
print(r["messages"][-1].content)       # 6.5*.6 + 8*.3 + 9*.1 = 7.20
```

### 7 · Contexto: resumen automático › Permisos por ruta 🔍

```python
# 07_contexto.py
from deepagents import create_deep_agent
from models import model

# El resumen/offload se activa solo cuando el contexto crece mucho.
# Aquí sólo hay que dar un modelo válido; el middleware usa su perfil para saber el límite.
agente = create_deep_agent(
    model=model,
    system_prompt="Asistente docente. Si una herramienta devuelve mucho texto, trabaja sobre archivos.",
)
```

### 8 · Skills en español › Permisos por ruta 🔍

```markdown
---
name: informe-trimestral
description: Genera el informe trimestral de un módulo de FP con asistencia, notas medias y alumnado en riesgo. Úsalo cuando el docente pida un informe trimestral, de evaluación o de seguimiento de un módulo.
---

# Informe trimestral de módulo

## Pasos
1. Identifica el módulo (código) y el trimestre. Si falta alguno, pregúntalo.
2. Usa `notas_alumno` para cada alumno del grupo y calcula la media con el intérprete.
3. Marca "en riesgo" a quien tenga media < 5.
4. Escribe el informe en `/salidas/informe-<modulo>-<trimestre>.md` con esta estructura:
   - Resumen (3 líneas)
   - Tabla: alumno | media | estado
   - Recomendaciones (máx. 3)
5. Termina indicando la ruta del archivo.

## Reglas
- No inventes notas: si faltan datos, dilo.
- Tono profesional y breve.
```

```python
# 08_skills.py
from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from models import model

agente = create_deep_agent(
    model=model,
    tools=[...],                                  # consultar_modulo, notas_alumno...
    backend=FilesystemBackend(root_dir=".", virtual_mode=True),
    skills=["/skills"],                           # carpeta (ruta virtual dentro del backend)
)
```

### 9 · Memoria a largo plazo con `AGENTS.md` › Permisos por ruta 🔍

```markdown
# Manual del asistente docente

## Contexto
- Docente de FP en Lugo (Galicia). Módulos: BD, LND, PRG.
- Idioma de trabajo: español; documentos oficiales también en gallego si se pide.

## Estilo
- Respuestas breves; tablas para comparar; listas para pasos.
- Nunca enviar comunicaciones a familias sin aprobación.

## Convenciones
- Notas con un decimal; escala 0–10.
- Informes en Markdown dentro de /salidas/.
```

```python
# 09_memoria.py
from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from models import model

agente = create_deep_agent(
    model=model,
    backend=FilesystemBackend(root_dir=".", virtual_mode=True),
    memory=["/AGENTS.md"],      # se inyecta en el prompt dentro de <agent_memory>
)
```

### 10 · Subagentes › Permisos por ruta 🔍

```python
# 10_subagentes.py
from deepagents import create_deep_agent
from models import model, strong_model

analista_notas = {
    "name": "analista-notas",
    "description": "Analiza notas de un módulo: medias, aprobados, alumnado en riesgo. Úsalo para cálculos y estadísticas de calificaciones.",
    "system_prompt": (
        "Eres analista de calificaciones. Devuelve SOLO un resumen compacto: "
        "media del grupo, nº de aprobados y lista de alumnos en riesgo."
    ),
    "tools": [notas_alumno],          # del §2
    "model": model,
}

redactor_comunicados = {
    "name": "redactor-comunicados",
    "description": "Redacta comunicados a familias o a jefatura de estudios con tono formal y claro.",
    "system_prompt": "Redactas comunicados formales en español, de máximo 120 palabras.",
    "model": strong_model,
}

agente = create_deep_agent(
    model=model,
    system_prompt=(
        "Eres el coordinador del asistente docente. Delega el análisis de notas en "
        "`analista-notas` y la redacción en `redactor-comunicados`; no hagas ese trabajo tú."
    ),
    subagents=[analista_notas, redactor_comunicados],
)
```

### 11 · Subagentes asíncronos › Permisos por ruta 🔍

```python
import time
from langchain_core.tools import tool
from deepagents import create_deep_agent
from models import model


@tool
def generar_informe_pesado(modulo: str) -> str:
    """Genera un informe estadístico completo de un módulo (tarda)."""
    time.sleep(20)     # simula un cálculo largo
    return f"Informe de {modulo}: media 6.4, 78 % de aprobados, 3 alumnos en riesgo."


graph = create_deep_agent(model=model, tools=[generar_informe_pesado])
```

```json
{
  "dependencies": ["."],
  "graphs": { "agent": "./agent.py:graph" },
  "env": "../.env"
}
```

```python
from deepagents import AsyncSubAgent, create_deep_agent
from models import model

subagentes = [
    AsyncSubAgent(
        name="estadistico",
        description="Genera informes estadísticos completos de un módulo. Lento: vive en su propio despliegue. Solo devuelve media, % de aprobados y alumnos en riesgo.",
        graph_id="agent",
        url="http://127.0.0.1:2025",
    )
]

graph = create_deep_agent(model=model, subagents=subagentes)
```

```bash
# Terminal 1
cd especialista && uv run langgraph dev --port 2025
# Terminal 2
cd supervisor && uv run langgraph dev
```

### 12 · Despliegue con `langgraph dev` y llamada por API › Permisos por ruta 🔍

```python
from deepagents import create_deep_agent
from models import model

graph = create_deep_agent(
    model=model,
    tools=[consultar_modulo, notas_alumno],
    system_prompt="Asistente de docente de FP. Responde en español.",
)
```

```json
{
  "dependencies": ["../.."],
  "graphs": { "agent": "./agent.py:graph" },
  "env": "../../.env"
}
```

```bash
cd asistente
uv run langgraph dev          # http://localhost:2024  ·  docs en /docs  ·  Studio se abre solo
```

```python
import asyncio
from langgraph_sdk import get_client

API_URL = "http://127.0.0.1:2024"
ASSISTANT_ID = "agent"          # clave del grafo en langgraph.json


async def main():
    cliente = get_client(url=API_URL)
    hilo = await cliente.threads.create()
    async for evento in cliente.runs.stream(
        hilo["thread_id"],
        ASSISTANT_ID,
        input={"messages": [{"role": "user", "content": "¿Cuántas horas tiene el módulo BD?"}]},
        stream_mode="values",
    ):
        if evento.data and "messages" in evento.data:
            print(evento.data["messages"][-1].get("content"))


asyncio.run(main())
```

### 13 · Proyecto integrador: «Asistente del docente de FP» › Permisos por ruta 🔍

```python
from pathlib import Path

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langchain_quickjs import CodeInterpreterMiddleware

from models import model, strong_model
from subagentes import construir_subagentes
from tools import consultar_modulo, notas_alumno, enviar_correo_familia

AQUI = Path(__file__).resolve().parent

PROMPT = (
    "Eres el asistente de un docente de FP. Sigue tu manual (AGENTS.md) y usa la skill "
    "adecuada para cada tarea. Calcula con el intérprete, no de cabeza. "
    "Responde siempre en español, breve y estructurado."
)

graph = create_deep_agent(
    model=strong_model,
    tools=[consultar_modulo, notas_alumno, enviar_correo_familia],
    system_prompt=PROMPT,
    subagents=construir_subagentes(model, strong_model),
    skills=["/skills"],
    memory=["/AGENTS.md"],
    backend=FilesystemBackend(root_dir=str(AQUI), virtual_mode=True),
    middleware=[CodeInterpreterMiddleware()],
    interrupt_on={"enviar_correo_familia": True},     # nada sale sin aprobación
    name="asistente-docente-fp",
).with_config({"recursion_limit": 50})
```

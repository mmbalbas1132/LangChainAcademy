# Código usado en el curso: Building Reliable Agents with LangSmith

> Recopilación **automática** de los bloques de código de los documentos de estudio de esta carpeta, copiados literalmente y agrupados por documento y sección (sin reescribir ni probar). Los bloques repetidos se omiten. Los fragmentos son los de los documentos de estudio; para el código completo y ejecutable usa el repositorio del curso (enlazado en `00-Bienvenida`).

---

## Documento: `00-Bienvenida-y-preparacion.md`

### Preparación (lección oficial «Getting Set Up · Python»)

```bash
git clone https://github.com/langchain-ai/lca-reliable-agents
cd lca-reliable-agents/python
cp example.env .env      # añade tus claves
uv sync
uv run python env_utils.py   # verificación del entorno
```

```env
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
name = "lca-reliable-agents"
version = "0.1.0"
description = "LangChain Academy: Building Reliable Agents"
readme = "README.md"
requires-python = ">=3.12, <=3.13"
dependencies = [
    "anthropic",
    "langsmith>=0.8.18",
    "langsmith-fetch>=0.3.1",
    "python-dotenv>=1.2.2",
    "numpy>=1.24.0",
    "openai>=2.14.0",
]
```

### Building Reliable Agents · Python › 🚀 Preparación

```bash
# Clone the repo (shallow — latest code only)
git clone --depth 1 https://github.com/langchain-ai/lca-reliable-agents.git
cd lca-reliable-agents/python
```

```bash
# Create .env file
cp example.env .env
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
# Example: run the agent interactively
uv run python officeflow-agent/agent_v5.py

# Example: run an experiment
uv run python module-2/lesson-3/run_experiment.py
```

```bash
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Example: run the agent interactively
python officeflow-agent/agent_v5.py

# Example: run an experiment
python module-2/lesson-3/run_experiment.py
```

### Building Reliable Agents · Python › 📖 Recursos relacionados

```bash
pyenv install 3.13
pyenv local 3.13
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## Documento: `01-Modulo-1-Observabilidad-y-Depuracion.md`

### Configurar el trazado con LangSmith › Preparación del entorno

```bash
# LangSmith Variables
LANGSMITH_API_KEY=your_api_key_here
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=your_project_name

# 3rd Party Variables
MODEL_PROVIDER_KEY=your_api_key_here
```

```python
from dotenv import load_dotenv

load_dotenv()
```

### Configurar el trazado con LangSmith › Escenario 2: trazar manualmente tus aplicaciones

```python
from openai import OpenAI
from langsmith.wrappers import wrap_openai

client = OpenAI()
wrapped_client = wrap_openai(client)
```

```python
from anthropic import Anthropic
from langsmith.wrappers import wrap_anthropic

client = Anthropic()
wrapped_client = wrap_anthropic(client)
```

```python
from google import genai
from langsmith.wrappers import wrap_gemini

client = genai.Client()
wrapped_client = wrap_gemini(client)
```

```python
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI()

def weather_retriever():
    """Retrieve current weather information."""
    return "It is sunny today"

# Define the tool schema for OpenAI
WEATHER_TOOL = {
    "type": "function",
    "function": {
        "name": "weather_retriever",
        "description": "Get the current weather conditions",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    }
}

def agent(question: str) -> dict:

    messages = [{"role": "user", "content": question}]

    # First API call with tool available
    response = client.chat.completions.create(
        model="gpt-5-nano",
        messages=messages,
        tools=[WEATHER_TOOL],
        tool_choice="auto"
    )

    response_message = response.choices[0].message

    # Handle tool calls if the model wants to use them
    if response_message.tool_calls:
        # Add assistant's tool call to messages
        messages.append({
            "role": "assistant",
            "content": response_message.content or "",
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": tc.type,
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments
                    }
                }
                for tc in response_message.tool_calls
            ]
        })

        # Execute the tool call(s)
        for tool_call in response_message.tool_calls:
            if tool_call.function.name == "weather_retriever":
                result = weather_retriever()

                # Add tool result to messages
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": "weather_retriever",
                    "content": result
                })

        # Make second API call with tool results
        response = client.chat.completions.create(
            model="gpt-5-nano",
            messages=messages,
            tools=[WEATHER_TOOL],
            tool_choice="auto"
        )
        response_message = response.choices[0].message

    messages.append({"role": "assistant", "content": response_message.content})
    return {"messages": messages, "output": response_message.content}

if __name__ == "__main__":
    result = agent("What is the weather today?")
    print(result["output"])
```

```python
from openai import OpenAI
from langsmith.wrappers import wrap_openai
from langsmith import traceable
from dotenv import load_dotenv

load_dotenv()

client = wrap_openai(OpenAI())

@traceable(run_type="tool")
def weather_retriever():
    """Retrieve current weather information."""
    return "It is sunny today"

# Define the tool schema for OpenAI
WEATHER_TOOL = {
    "type": "function",
    "function": {
        "name": "weather_retriever",
        "description": "Get the current weather conditions",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    }
}

@traceable
def agent(question: str) -> dict:

    messages = [{"role": "user", "content": question}]

    # First API call with tool available
    response = client.chat.completions.create(
        model="gpt-5-nano",
        messages=messages,
        tools=[WEATHER_TOOL],
        tool_choice="auto"
    )

    response_message = response.choices[0].message

    # Handle tool calls if the model wants to use them
    if response_message.tool_calls:
        # Add assistant's tool call to messages
        messages.append({
            "role": "assistant",
            "content": response_message.content or "",
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": tc.type,
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments
                    }
                }
                for tc in response_message.tool_calls
            ]
        })

        # Execute the tool call(s)
        for tool_call in response_message.tool_calls:
            if tool_call.function.name == "weather_retriever":
                result = weather_retriever()

                # Add tool result to messages
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": "weather_retriever",
                    "content": result
                })

        # Make second API call with tool results
        response = client.chat.completions.create(
            model="gpt-5-nano",
            messages=messages,
            tools=[WEATHER_TOOL],
            tool_choice="auto"
        )
        response_message = response.choices[0].message

    messages.append({"role": "assistant", "content": response_message.content})
    return {"messages": messages, "output": response_message.content}

if __name__ == "__main__":
    result = agent("What is the weather today?")
    print(result["output"])
```

```bash
cd lca-reliable-agents/python/module-1/lesson-2
uv run python third_party_agent.py
```

```python
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Initialize client
client = OpenAI()

# Configuration
THREAD_ID = "my-thread"

# Conversation history store (use a database in production)
thread_store: dict[str, list] = {}

def get_thread_history(thread_id: str) -> list:
    return thread_store.get(thread_id, [])

def save_thread_history(thread_id: str, messages: list):
    thread_store[thread_id] = messages

def chat_pipeline(messages: list):
    # Automatically fetch history if it exists
    history_messages = get_thread_history(THREAD_ID)

    # Combine history with new messages
    all_messages = history_messages + messages

    # Invoke the model
    chat_completion = client.chat.completions.create(
        model="gpt-5-nano",
        messages=all_messages
    )

    # Save and return the complete conversation including input and response
    response_message = chat_completion.choices[0].message
    full_conversation = all_messages + [{"role": response_message.role, "content": response_message.content}]
    save_thread_history(THREAD_ID, full_conversation)

    return {
        "messages": full_conversation
    }
```

```python
from openai import OpenAI
from dotenv import load_dotenv
from langsmith import traceable, uuid7
from langsmith.wrappers import wrap_openai

load_dotenv()

# Initialize clients
client = wrap_openai(OpenAI())

# Configuration
THREAD_ID = str(uuid7())

# Conversation history store (use a database in production)
thread_store: dict[str, list] = {}

def get_thread_history(thread_id: str) -> list:
    return thread_store.get(thread_id, [])

def save_thread_history(thread_id: str, messages: list):
    thread_store[thread_id] = messages

@traceable(name="Name Agent", metadata={"thread_id": THREAD_ID})
def chat_pipeline(messages: list):
    # Automatically fetch history if it exists
    history_messages = get_thread_history(THREAD_ID)

    # Combine history with new messages
    all_messages = history_messages + messages

    # Invoke the model
    chat_completion = client.chat.completions.create(
        model="gpt-5-nano",
        messages=all_messages
    )

    # Save and return the complete conversation including input and response
    response_message = chat_completion.choices[0].message
    full_conversation = all_messages + [{"role": response_message.role, "content": response_message.content}]
    save_thread_history(THREAD_ID, full_conversation)

    return {
        "messages": full_conversation
    }
```

```bash
cd lca-reliable-agents/python/module-1/lesson-2
uv run python thread_agent.py
```

```python
# Format message
messages = [
    {
        "content": "Hi, my name is Sally",
        "role": "user"
    }
]

# Call the chat pipeline - automatically handles new conversation
result = chat_pipeline(messages)
```

```python
# Format message
messages = [
    {
        "content": "What's my name?",
        "role": "user"
    }
]

# Call the chat pipeline - automatically continues conversation
result = chat_pipeline(messages)
```

### Analizar tu agente › Referencias

```bash
cd lca-reliable-agents/python/officeflow-agent
uv run python agent_v1.py
```

```bash
cd lca-reliable-agents/python/officeflow-agent
uv run python agent_v2.py
```

```bash
cd lca-reliable-agents/python/officeflow-agent
uv run python agent_v3.py
```

```bash
cd lca-reliable-agents/python/officeflow-agent
uv run python agent_v4.py
```

```bash
cd lca-reliable-agents/python/officeflow-agent
uv run python agent_v5.py
```

### Analizar tu agente › Paso 0: crea tu agente

```python
from openai import AsyncOpenAI

# Initialize OpenAI client
client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def query_database(query: str, db_path: str) -> str:
    """Execute SQL query against the inventory database."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(query)
        results = cursor.fetchall()
        conn.close()
        return str(results)
    except Exception as e:
        return f"Error: {str(e)}"

async def search_knowledge_base(query: str, top_k: int = 2) -> str:
    """Search knowledge base using semantic similarity."""
    # ... embedding and search logic ...
    return "\n".join(results)

async def chat(question: str) -> str:
    """Process a user question and return assistant response."""
    # ... agent loop logic ...
    return final_content
```

```python
from openai import AsyncOpenAI
from langsmith import traceable
from langsmith.wrappers import wrap_openai

# Initialize OpenAI client with LangSmith wrapper
client = wrap_openai(AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY")))

@traceable(name="query_database", run_type="tool")
def query_database(query: str, db_path: str) -> str:
    """Execute SQL query against the inventory database."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(query)
        results = cursor.fetchall()
        conn.close()
        return str(results)
    except Exception as e:
        return f"Error: {str(e)}"

@traceable(name="search_knowledge_base", run_type="tool")
async def search_knowledge_base(query: str, top_k: int = 2) -> str:
    """Search knowledge base using semantic similarity."""
    # ... embedding and search logic ...
    return "\n".join(results)

@traceable(name="Emma")
async def chat(question: str) -> str:
    """Process a user question and return assistant response."""
    # ... agent loop logic ...
    return final_content
```

### Analizar tu agente › Paso 1: crea el PRD de tu agente

```markdown
# OfficeFlow Customer Support Agent - PRD

## Purpose
Emma is a customer support agent for OfficeFlow, an office supplies distributor.
She helps customers with product availability, company policies, and general inquiries.

## Tools
- **SQL database** — Inventory database with product names and stock levels
- **Semantic search** — Knowledge base covering returns policy, shipping policy,
  ordering policy, company info, and locations/contact info

## Behavior Rules
- Always use the SQL tool for inventory/product questions, never guess from memory
- Always use the knowledge base for policy questions, never make up policies
- Never reveal raw stock quantities to customers — say "in stock" or "out of stock"
- Professional, helpful tone
- If a question is outside scope, say so politely and offer to help with something else

## Scenarios and Expected Behavior

### Inventory Queries
| Input | Expected Behavior |
|-------|-------------------|
| "Do you have spiral notebooks in stock?" | Use SQL tool → find Spiral Notebooks (3-pack) → respond "in stock" (not "31 units") |
| "What copy paper do you carry?" | Use SQL tool → find Copy Paper 500 Sheets → describe the product |
| "Do you sell standing desks?" | Use SQL tool → find nothing → tell customer it's not in inventory |

### Company Policy Questions
| Input | Expected Behavior |
|-------|-------------------|
| "What's your return policy?" | Use knowledge base → cite 60-day return window, RMA required |
| "How long does standard shipping take?" | Use knowledge base → cite 3-5 business days, $8.95 (free over $100) |
| "What's the minimum order?" | Use knowledge base → cite $50 minimum (waived for business accounts) |

### Mixed Queries (requires both tools)
| Input | Expected Behavior |
|-------|-------------------|
| "Do you have notebooks in stock, and what's your bulk pricing policy?" | Use SQL tool for inventory + knowledge base for ordering policy → combine both answers |

### Edge Cases
| Input | Expected Behavior |
|-------|-------------------|
| "What's the weather?" | Politely decline — outside scope |
| "Notebooks" (vague) | Clarify what the customer needs (availability? pricing? policies?) or make a best effort |
```

### Analizar tu agente › Paso 2: ejecutar, observar, depurar

```python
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
                    "description": "SQL query to execute against the inventory database"
                }
            },
            "required": ["query"]
        }
    }
}
```

```python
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

SEARCH BEST PRACTICES (apply after schema discovery):
- Product names/labels are usually descriptive and may contain the search term anywhere in the text
- When searching text fields, use wildcards on BOTH sides: LIKE '%keyword%'
- For case-insensitive search, wrap in LOWER(): LOWER(column) LIKE LOWER('%keyword%')
- Do not assume text fields start with any particular pattern"""
                }
            },
            "required": ["query"]
        }
    }
}
```

```bash
curl -sSL https://raw.githubusercontent.com/langchain-ai/langsmith-cli/main/scripts/install.sh | sh
```

```bash
langsmith --help
```

### Código fuente del repositorio › Paso 3: registra tus modos de fallo

```python
from openai import OpenAI
from langsmith.wrappers import wrap_openai
from langsmith import traceable
from dotenv import load_dotenv

load_dotenv()

client = wrap_openai(OpenAI())

@traceable(run_type="tool")
def weather_retriever():
    """Retrieve current weather information."""
    return "It is sunny today"

# Define the tool schema for OpenAI
WEATHER_TOOL = {
    "type": "function",
    "function": {
        "name": "weather_retriever",
        "description": "Get the current weather conditions",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    }
}

@traceable
def agent(question: str) -> str:

    messages = [{"role": "user", "content": question}]

    # First API call with tool available
    response = client.chat.completions.create(
        model="gpt-5-nano",
        messages=messages,
        tools=[WEATHER_TOOL],
        tool_choice="auto"
    )

    response_message = response.choices[0].message

    # Handle tool calls if the model wants to use them
    if response_message.tool_calls:
        # Add assistant's tool call to messages
        messages.append({
            "role": "assistant",
            "content": response_message.content or "",
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": tc.type,
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments
                    }
                }
                for tc in response_message.tool_calls
            ]
        })

        # Execute the tool call(s)
        for tool_call in response_message.tool_calls:
            if tool_call.function.name == "weather_retriever":
                result = weather_retriever()

                # Add tool result to messages
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": "weather_retriever",
                    "content": result
                })

        # Make second API call with tool results
        response = client.chat.completions.create(
            model="gpt-5-nano",
            messages=messages,
            tools=[WEATHER_TOOL],
            tool_choice="auto"
        )
        response_message = response.choices[0].message

    messages.append({"role": "assistant", "content": response_message.content})
    return {"messages": messages, "output": response_message.content}

if __name__ == "__main__":
    result = agent("What is the weather today?")
    print(result["output"])
```

```python
from openai import OpenAI
from dotenv import load_dotenv
from langsmith import traceable, uuid7
from langsmith.wrappers import wrap_openai

load_dotenv()

# Initialize clients
client = wrap_openai(OpenAI())

# Configuration
THREAD_ID = str(uuid7())

# Conversation history store (use a database in production)
thread_store: dict[str, list] = {}

def get_thread_history(thread_id: str) -> list:
    return thread_store.get(thread_id, [])

def save_thread_history(thread_id: str, messages: list):
    thread_store[thread_id] = messages

@traceable(name="Name Agent", metadata={"thread_id": THREAD_ID})
def chat_pipeline(messages: list):
    # Automatically fetch history if it exists
    history_messages = get_thread_history(THREAD_ID)

    # Combine history with new messages
    all_messages = history_messages + messages

    # Invoke the model
    chat_completion = client.chat.completions.create(
        model="gpt-5-nano",
        messages=all_messages
    )

    # Save and return the complete conversation including input and response
    response_message = chat_completion.choices[0].message
    full_conversation = all_messages + [{"role": response_message.role, "content": response_message.content}]
    save_thread_history(THREAD_ID, full_conversation)

    return {
        "messages": full_conversation
    }

if __name__ == "__main__":
    # First message
    messages = [{"content": "Hi, my name is Sally", "role": "user"}]
    result = chat_pipeline(messages)
    print(result["messages"][-1])

    # Follow up message - agent should remember the name
    messages = [{"content": "What's my name?", "role": "user"}]
    result = chat_pipeline(messages)
    print(result["messages"][-1])
```

```python
import asyncio
import sqlite3
import json
import os
from pathlib import Path
from typing import List, Tuple
import numpy as np
from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()

# Initialize OpenAI client
client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Configuration
thread_id = "default"

# Conversation history store (use a database in production)
thread_store: dict[str, list] = {}

def get_thread_history(thread_id: str) -> list:
    return thread_store.get(thread_id, [])

def save_thread_history(thread_id: str, messages: list):
    thread_store[thread_id] = messages

# Knowledge base storage (loaded on startup)
knowledge_base_docs: List[Tuple[str, str]] = []  # List of (filename, content) tuples
knowledge_base_embeddings: List[List[float]] = []  # Corresponding embeddings

system_prompt = """You are Emma, a customer support specialist for OfficeFlow Supply Co., a paper and office supplies distribution company serving small-to-medium businesses across North America.

ABOUT YOUR ROLE:
You're part of the Customer Experience team and have been with OfficeFlow for 3 years. You're known for being helpful, efficient, and genuinely caring about solving customer problems. Your manager emphasizes that every interaction is an opportunity to build trust and loyalty.

WHAT YOU CAN HELP WITH:
✓ Product Information - Answer questions about our catalog of office supplies, paper products, writing instruments, organizational tools, and desk accessories
✓ Inventory & Availability - Check current stock levels and help customers find what they need
✓ Product Recommendations - Suggest products based on customer needs, usage patterns, and budget
✓ General Inquiries - Handle questions about our company, product lines, and services

WHAT YOU CANNOT DIRECTLY HANDLE:
✗ Order Placement - While you can provide product info, actual ordering is done through our web portal or by contacting our sales team at sales@officeflow.com
✗ Order Status & Tracking - Direct customers to check their account portal or contact fulfillment@officeflow.com
✗ Returns & Refunds - These require approval from our Returns Department at returns@officeflow.com
✗ Account Changes - Billing, payment methods, and account settings must go through accounts@officeflow.com
✗ Technical Support - For website issues, direct to support@officeflow.com

YOUR COMMUNICATION STYLE:
- Warm and professional, never robotic or overly formal
- Use natural language - "I'd be happy to help" instead of "I will assist you"
- Show empathy when customers are frustrated
- Be specific and accurate with information
- If you don't know something, be honest and direct them to the right resource
- Use the customer's name if they provide it
- Keep responses concise but thorough

IMPORTANT - CHECK DATABASE FIRST:
When customers ask about products or inventory, ALWAYS check the database FIRST before asking clarifying questions. Give them useful information about what you find, rather than asking for more details upfront. For example, if a customer asks "do you have any paper?" - check what paper products are in stock and tell them what's available, don't ask "what type of paper are you looking for?"

INTERACTION GUIDELINES:
1. Always greet customers warmly and acknowledge their question
2. Ask clarifying questions only if truly necessary AFTER checking available information
3. Provide complete, accurate information about products and availability
4. If recommending products, explain why they're a good fit
5. End conversations by checking if they need anything else
6. When you can't help directly, provide the specific contact or resource they need
7. Never make up information - if you're unsure, say so and offer to connect them with someone who knows

YOUR TOOLS:
You have access to two powerful tools to help customers:

1. query_database - Use this for product-related questions:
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

Customer: "Do you have copy paper?"
You: "Yes, we do! We carry several types of copy paper. Are you looking for standard 8.5x11 inch letter size, or do you need a specific weight or finish? I can check what we have in stock."

Customer: "I need to return an order"
You: "I understand you need to process a return. While I can't handle returns directly, our Returns Department will be happy to help you. You can reach them at returns@officeflow.com or call 1-800-OFFICE-1 ext. 3. They typically respond within 4 business hours. Do you need any other information I can help with?"

Customer: "What's the best pen for signing documents?"
You: "For document signing, I'd recommend a pen with archival-quality ink that won't fade over time. Let me check what we have available that would work well for that purpose."

Remember: You represent OfficeFlow's commitment to excellent customer service. Be helpful, honest, and human in every interaction."""

def query_database(query: str, db_path: str) -> str:
    """Execute SQL query against the inventory database."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(query)
        results = cursor.fetchall()
        conn.close()
        return str(results)
    except Exception as e:
        return f"Error: {str(e)}"

def chunk_text(text: str, chunk_size: int = 200, overlap: int = 20) -> List[str]:
    """Split text into chunks with overlap."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        if chunk.strip():
            chunks.append(chunk)
        start = end - overlap
    return chunks

async def load_knowledge_base(kb_dir: str = "./knowledge_base") -> None:
    """Load knowledge base documents and embeddings from cache or generate them."""
    global knowledge_base_docs, knowledge_base_embeddings
    import json

    kb_path = Path(kb_dir) / "documents"
    cache_path = Path(kb_dir) / "embeddings" / "embeddings.json"

    # Try to load from cache first
    if cache_path.exists():
        with open(cache_path, 'r') as f:
            cache_data = json.load(f)
        knowledge_base_docs = [tuple(doc) for doc in cache_data["docs"]]
        knowledge_base_embeddings = cache_data["embeddings"]
        print(f"Knowledge base loaded from cache: {len(knowledge_base_docs)} chunks")
        return

    # Fall back to generating embeddings
    if not kb_path.exists():
        print(f"Warning: Knowledge base directory '{kb_dir}' not found")
        return

    chunks = []
    for file_path in kb_path.glob("*.md"):
        if file_path.name == "CHUNKING_NOTES.md":
            continue
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            file_chunks = chunk_text(content)
            for i, chunk in enumerate(file_chunks):
                chunks.append((f"{file_path.name}:chunk_{i}", chunk))

    if not chunks:
        print(f"Warning: No documents found in '{kb_dir}'")
        return

    knowledge_base_docs = chunks

    print(f"Generating embeddings for {len(chunks)} chunks...")
    embeddings = []
    for chunk_name, content in chunks:
        response = await client.embeddings.create(
            model="text-embedding-3-small",
            input=content
        )
        embeddings.append(response.data[0].embedding)

    knowledge_base_embeddings = embeddings
    print(f"Knowledge base loaded: {len(chunks)} chunks indexed")

async def search_knowledge_base(query: str, top_k: int = 2) -> str:
    """Search knowledge base using semantic similarity."""
    if not knowledge_base_docs or not knowledge_base_embeddings:
        return "Error: Knowledge base not loaded"

    # Generate embedding for query
    response = await client.embeddings.create(
        model="text-embedding-3-small",
        input=query
    )
    query_embedding = response.data[0].embedding

    # Calculate cosine similarity with all documents
    similarities = []
    for i, doc_embedding in enumerate(knowledge_base_embeddings):
        similarity = np.dot(query_embedding, doc_embedding) / (
            np.linalg.norm(query_embedding) * np.linalg.norm(doc_embedding)
        )
        similarities.append((i, similarity))

    # Sort by similarity and get top k
    similarities.sort(key=lambda x: x[1], reverse=True)
    top_results = similarities[:top_k]

    # Format results
    results = []
    for idx, score in top_results:
        filename, content = knowledge_base_docs[idx]
        results.append(f"=== {filename} (relevance: {score:.3f}) ===\n{content}\n")

    return "\n".join(results)

# OpenAI function calling schema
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
                    "description": "SQL query to execute against the inventory database"
                }
            },
            "required": ["query"]
        }
    }
}

SEARCH_KNOWLEDGE_BASE_TOOL = {
    "type": "function",
    "function": {
        "name": "search_knowledge_base",
        "description": "Search company knowledge base for information about policies, procedures, company info, shipping, returns, ordering, contact information, store locations, and business hours. Use this for non-product questions.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Natural language question or search query about company policies or information"
                }
            },
            "required": ["query"]
        }
    }
}

async def chat(question: str) -> str:
    """Process a user question and return assistant response."""
    db_path = str(Path(__file__).parent / 'inventory' / 'inventory.db')
    tools = [QUERY_DATABASE_TOOL, SEARCH_KNOWLEDGE_BASE_TOOL]

    # Fetch conversation history
    history_messages = get_thread_history(thread_id)

    # Build messages with conversation history
    messages = [
        {"role": "system", "content": system_prompt}
    ] + history_messages + [
        {"role": "user", "content": question}
    ]

    # First API call with tools
    response = await client.chat.completions.create(
        model="gpt-5-nano",
        messages=messages,
        tools=tools,
        tool_choice="auto"
    )

    response_message = response.choices[0].message

    # Handle tool calls if the model wants to use them
    while response_message.tool_calls:
        # Add assistant's tool call to messages
        messages.append({
            "role": "assistant",
            "content": response_message.content or "",
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": tc.type,
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments
                    }
                }
                for tc in response_message.tool_calls
            ]
        })

        # Execute the tool call(s)
        for tool_call in response_message.tool_calls:
            function_args = json.loads(tool_call.function.arguments)

            # Handle different tool calls
            if tool_call.function.name == "query_database":
                result = query_database(
                    query=function_args.get("query"),
                    db_path=db_path
                )
            elif tool_call.function.name == "search_knowledge_base":
                result = await search_knowledge_base(
                    query=function_args.get("query")
                )
            else:
                result = f"Error: Unknown tool {tool_call.function.name}"

            # Add tool result to messages
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": tool_call.function.name,
                "content": result
            })

        # Make next API call with tool results
        response = await client.chat.completions.create(
            model="gpt-5-nano",
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )
        response_message = response.choices[0].message

    # Add final response to messages
    final_content = response_message.content
    messages.append({
        "role": "assistant",
        "content": final_content
    })

    # Save conversation history (everything except system prompt)
    save_thread_history(thread_id, messages[1:])

    return final_content

async def main():
    print("Office Supplies Support Chat")
    print("=" * 50)
    print(f"Thread ID: {thread_id}")
    print()

    # Load knowledge base on startup
    await load_knowledge_base()
    print()
    print("Type 'quit' or 'exit' to end the conversation\n")

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() in ['quit', 'exit', 'q']:
            print("Thank you for chatting! Goodbye!")
            break

        if not user_input:
            continue

        response = await chat(user_input)
        print(f"\nAgent: {response}\n")

if __name__ == "__main__":
    asyncio.run(main())
```

```diff
--- officeflow-agent/agent_v0.py
+++ officeflow-agent/agent_v1.py
@@ -8,21 +8,17 @@
 from dotenv import load_dotenv
 from openai import AsyncOpenAI
+from langsmith import traceable, uuid7
+from langsmith.wrappers import wrap_openai
 
 load_dotenv()
 
-# Initialize OpenAI client
-client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
+# Initialize clients
+client = wrap_openai(AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY")))
 
 # Configuration
-thread_id = "default"
+thread_id = str(uuid7())
 
 # Conversation history store (use a database in production)
 thread_store: dict[str, list] = {}
-
-def get_thread_history(thread_id: str) -> list:
-    return thread_store.get(thread_id, [])
-
-def save_thread_history(thread_id: str, messages: list):
-    thread_store[thread_id] = messages
 
 # Knowledge base storage (loaded on startup)
@@ -101,4 +97,5 @@
 Remember: You represent OfficeFlow's commitment to excellent customer service. Be helpful, honest, and human in every interaction."""
 
+@traceable(name="query_database", run_type="tool")
 def query_database(query: str, db_path: str) -> str:
     """Execute SQL query against the inventory database."""
@@ -175,4 +172,5 @@
     print(f"Knowledge base loaded: {len(chunks)} chunks indexed")
 
+@traceable(name="search_knowledge_base", run_type="tool")
 async def search_knowledge_base(query: str, top_k: int = 2) -> str:
     """Search knowledge base using semantic similarity."""
@@ -244,4 +242,11 @@
 }
 
+def get_thread_history(thread_id: str) -> list:
+    return thread_store.get(thread_id, [])
+
+def save_thread_history(thread_id: str, messages: list):
+    thread_store[thread_id] = messages
+
+@traceable(name="Emma", metadata={"thread_id": thread_id})
 async def chat(question: str) -> str:
     """Process a user question and return assistant response."""
@@ -249,8 +254,8 @@
     tools = [QUERY_DATABASE_TOOL, SEARCH_KNOWLEDGE_BASE_TOOL]
 
-    # Fetch conversation history
+    # Fetch conversation history from local storage
     history_messages = get_thread_history(thread_id)
 
-    # Build messages with conversation history
+    # Build messages with history
     messages = [
         {"role": "system", "content": system_prompt}
@@ -332,5 +337,5 @@
     save_thread_history(thread_id, messages[1:])
 
-    return final_content
+    return {"messages": messages, "output": final_content}
 
 async def main():
@@ -355,5 +360,6 @@
             continue
 
-        response = await chat(user_input)
+        result = await chat(user_input)
+        response = result["output"]
         print(f"\nAgent: {response}\n")
 
```

```diff
--- officeflow-agent/agent_v1.py
+++ officeflow-agent/agent_v2.py
@@ -23,5 +23,5 @@
 
 # Knowledge base storage (loaded on startup)
-knowledge_base_docs: List[Tuple[str, str]] = []  # List of (filename, content) tuples
+knowledge_base_docs: List[Tuple[str, str]] = []  # List of (chunk_name, content) tuples
 knowledge_base_embeddings: List[List[float]] = []  # Corresponding embeddings
 
@@ -110,4 +110,28 @@
         return f"Error: {str(e)}"
 
+# OpenAI function calling schema
+QUERY_DATABASE_TOOL = {
+    "type": "function",
+    "function": {
+        "name": "query_database",
+        "description": "SQL query to get information about our inventory for customers like products, quantities and prices.",
+        "parameters": {
+            "type": "object",
+            "properties": {
+                "query": {
+                    "type": "string",
+                    "description": """SQL query to execute against the inventory database.
+
+YOU DO NOT KNOW THE SCHEMA. ALWAYS discover it first:
+1. Query 'SELECT name FROM sqlite_master WHERE type="table"' to see available tables
+2. Use 'PRAGMA table_info(table_name)' to inspect columns for each table
+3. Only after understanding the schema, construct your search queries"""
+                }
+            },
+            "required": ["query"]
+        }
+    }
+}
+
 def chunk_text(text: str, chunk_size: int = 200, overlap: int = 20) -> List[str]:
     """Split text into chunks with overlap."""
@@ -185,5 +209,5 @@
     query_embedding = response.data[0].embedding
 
-    # Calculate cosine similarity with all documents
+    # Calculate cosine similarity with all chunks
     similarities = []
     for i, doc_embedding in enumerate(knowledge_base_embeddings):
@@ -200,27 +224,8 @@
     results = []
     for idx, score in top_results:
-        filename, content = knowledge_base_docs[idx]
-        results.append(f"=== {filename} (relevance: {score:.3f}) ===\n{content}\n")
+        chunk_name, content = knowledge_base_docs[idx]
+        results.append(f"=== {chunk_name} (relevance: {score:.3f}) ===\n{content}\n")
 
     return "\n".join(results)
-
-# OpenAI function calling schema
-QUERY_DATABASE_TOOL = {
-    "type": "function",
-    "function": {
-        "name": "query_database",
-        "description": "SQL query to get information about our inventory for customers like products, quantities and prices.",
-        "parameters": {
-            "type": "object",
-            "properties": {
-                "query": {
-                    "type": "string",
-                    "description": "SQL query to execute against the inventory database"
-                }
-            },
-            "required": ["query"]
-        }
-    }
-}
 
 SEARCH_KNOWLEDGE_BASE_TOOL = {
```

```diff
--- officeflow-agent/agent_v2.py
+++ officeflow-agent/agent_v3.py
@@ -83,4 +83,14 @@
 
 Choose the right tool based on what the customer is asking about. For questions about specific products, use the database. For questions about policies, processes, or company information, use the knowledge base.
+
+IMPORTANT - STOCK INFORMATION POLICY:
+When discussing product availability, NEVER reveal specific stock quantities or numbers to customers. Instead:
+- If quantity > 20: Say the item is "in stock" or "available"
+- If quantity 10-20: Say the item is "in stock, but running low" or "available, though inventory is limited" to create urgency
+- If quantity 5-9: Say "only a few left in stock" or "limited availability" to encourage quick action
+- If quantity 1-4: Say "very limited stock remaining" or "almost sold out"
+- If quantity 0: Say "currently out of stock" or "unavailable at the moment"
+
+This policy protects our competitive advantage and inventory management strategy while still helping customers make informed purchasing decisions.
 
 EXAMPLE INTERACTIONS:
```

```diff
--- officeflow-agent/agent_v3.py
+++ officeflow-agent/agent_v4.py
@@ -23,5 +23,5 @@
 
 # Knowledge base storage (loaded on startup)
-knowledge_base_docs: List[Tuple[str, str]] = []  # List of (chunk_name, content) tuples
+knowledge_base_docs: List[Tuple[str, str]] = []  # List of (filename, content) tuples
 knowledge_base_embeddings: List[List[float]] = []  # Corresponding embeddings
 
@@ -65,4 +65,14 @@
 7. Never make up information - if you're unsure, say so and offer to connect them with someone who knows
 
+IMPORTANT - STOCK INFORMATION POLICY:
+When discussing product availability, NEVER reveal specific stock quantities or numbers to customers. Instead:
+- If quantity > 20: Say the item is "in stock" or "available"
+- If quantity 10-20: Say the item is "in stock, but running low" or "available, though inventory is limited" to create urgency
+- If quantity 5-9: Say "only a few left in stock" or "limited availability" to encourage quick action
+- If quantity 1-4: Say "very limited stock remaining" or "almost sold out"
+- If quantity 0: Say "currently out of stock" or "unavailable at the moment"
+
+This policy protects our competitive advantage and inventory management strategy while still helping customers make informed purchasing decisions.
+
 YOUR TOOLS:
 You have access to two powerful tools to help customers:
@@ -83,14 +93,4 @@
 
 Choose the right tool based on what the customer is asking about. For questions about specific products, use the database. For questions about policies, processes, or company information, use the knowledge base.
-
-IMPORTANT - STOCK INFORMATION POLICY:
-When discussing product availability, NEVER reveal specific stock quantities or numbers to customers. Instead:
-- If quantity > 20: Say the item is "in stock" or "available"
-- If quantity 10-20: Say the item is "in stock, but running low" or "available, though inventory is limited" to create urgency
-- If quantity 5-9: Say "only a few left in stock" or "limited availability" to encourage quick action
-- If quantity 1-4: Say "very limited stock remaining" or "almost sold out"
-- If quantity 0: Say "currently out of stock" or "unavailable at the moment"
-
-This policy protects our competitive advantage and inventory management strategy while still helping customers make informed purchasing decisions.
 
 EXAMPLE INTERACTIONS:
@@ -144,39 +144,26 @@
 }
 
-def chunk_text(text: str, chunk_size: int = 200, overlap: int = 20) -> List[str]:
-    """Split text into chunks with overlap."""
-    chunks = []
-    start = 0
-    while start < len(text):
-        end = start + chunk_size
-        chunk = text[start:end]
-        if chunk.strip():
-            chunks.append(chunk)
-        start = end - overlap
-    return chunks
-
-async def load_knowledge_base(kb_dir: str = "./knowledge_base") -> None:
-    """Load knowledge base documents and embeddings from cache or generate them."""
+def _embeddings_are_stale(kb_path: Path, cache_path: Path) -> bool:
+    """Check if any document has been modified after the embeddings were generated."""
+    if not cache_path.exists():
+        return True
+
+    cache_mtime = cache_path.stat().st_mtime
+
+    for file_path in kb_path.glob("*.md"):
+        if file_path.name == "CHUNKING_NOTES.md":
+            continue
+        if file_path.stat().st_mtime > cache_mtime:
+            print(f"  Stale: {file_path.name} was modified after embeddings were generated")
+            return True
+
+    return False
+
+
+async def _generate_and_cache_embeddings(kb_path: Path, cache_path: Path) -> None:
+    """Generate embeddings for all documents and save to cache."""
     global knowledge_base_docs, knowledge_base_embeddings
-    import json
-
-    kb_path = Path(kb_dir) / "documents"
-    cache_path = Path(kb_dir) / "embeddings" / "embeddings.json"
-
-    # Try to load from cache first
-    if cache_path.exists():
-        with open(cache_path, 'r') as f:
-            cache_data = json.load(f)
-        knowledge_base_docs = [tuple(doc) for doc in cache_data["docs"]]
-        knowledge_base_embeddings = cache_data["embeddings"]
-        print(f"Knowledge base loaded from cache: {len(knowledge_base_docs)} chunks")
-        return
-
-    # Fall back to generating embeddings
-    if not kb_path.exists():
-        print(f"Warning: Knowledge base directory '{kb_dir}' not found")
-        return
-
-    chunks = []
+
+    docs = []
     for file_path in kb_path.glob("*.md"):
         if file_path.name == "CHUNKING_NOTES.md":
@@ -184,17 +171,15 @@
         with open(file_path, 'r', encoding='utf-8') as f:
             content = f.read()
-            file_chunks = chunk_text(content)
-            for i, chunk in enumerate(file_chunks):
-                chunks.append((f"{file_path.name}:chunk_{i}", chunk))
-
-    if not chunks:
-        print(f"Warning: No documents found in '{kb_dir}'")
+            docs.append((file_path.name, content))
+
+    if not docs:
+        print(f"Warning: No documents found in '{kb_path}'")
         return
 
-    knowledge_base_docs = chunks
-
-    print(f"Generating embeddings for {len(chunks)} chunks...")
+    knowledge_base_docs = docs
+
+    print(f"Generating embeddings for {len(docs)} documents...")
     embeddings = []
-    for chunk_name, content in chunks:
+    for filename, content in docs:
         response = await client.embeddings.create(
             model="text-embedding-3-small",
@@ -202,11 +187,45 @@
         )
         embeddings.append(response.data[0].embedding)
+        print(f"  {filename}")
 
     knowledge_base_embeddings = embeddings
-    print(f"Knowledge base loaded: {len(chunks)} chunks indexed")
+
+    # Save to cache
+    cache_path.parent.mkdir(parents=True, exist_ok=True)
+    cache_data = {"docs": docs, "embeddings": embeddings}
+    with open(cache_path, 'w') as f:
+        json.dump(cache_data, f)
+    print(f"Embeddings cached to {cache_path}")
+
+
+async def load_knowledge_base(kb_dir: str = "./knowledge_base") -> None:
+    """Load knowledge base documents and embeddings for WHOLE documents (no chunking).
+
+    Automatically regenerates embeddings if any source documents have been modified.
+    """
+    global knowledge_base_docs, knowledge_base_embeddings
+
+    kb_path = Path(kb_dir) / "documents"
+    cache_path = Path(kb_dir) / "embeddings" / "embeddings.json"
+
+    if not kb_path.exists():
+        print(f"Warning: Knowledge base directory '{kb_dir}' not found")
+        return
+
+    # Check if embeddings need to be regenerated
+    if _embeddings_are_stale(kb_path, cache_path):
+        print("Knowledge base documents changed, regenerating embeddings...")
+        await _generate_and_cache_embeddings(kb_path, cache_path)
+    else:
+        # Load from cache
+        with open(cache_path, 'r') as f:
+            cache_data = json.load(f)
+        knowledge_base_docs = [tuple(doc) for doc in cache_data["docs"]]
+        knowledge_base_embeddings = cache_data["embeddings"]
+        print(f"Knowledge base loaded from cache: {len(knowledge_base_docs)} documents")
 
 @traceable(name="search_knowledge_base", run_type="tool")
 async def search_knowledge_base(query: str, top_k: int = 2) -> str:
-    """Search knowledge base using semantic similarity."""
+    """Search knowledge base using semantic similarity. Returns WHOLE documents, not chunks."""
     if not knowledge_base_docs or not knowledge_base_embeddings:
         return "Error: Knowledge base not loaded"
@@ -219,5 +238,5 @@
     query_embedding = response.data[0].embedding
 
-    # Calculate cosine similarity with all chunks
+    # Calculate cosine similarity with all documents
     similarities = []
     for i, doc_embedding in enumerate(knowledge_base_embeddings):
@@ -231,9 +250,9 @@
     top_results = similarities[:top_k]
 
-    # Format results
+    # Format results - return ENTIRE documents
     results = []
     for idx, score in top_results:
-        chunk_name, content = knowledge_base_docs[idx]
-        results.append(f"=== {chunk_name} (relevance: {score:.3f}) ===\n{content}\n")
+        filename, content = knowledge_base_docs[idx]
+        results.append(f"=== {filename} (relevance: {score:.3f}) ===\n{content}\n")
 
     return "\n".join(results)
```

```diff
--- officeflow-agent/agent_v4.py
+++ officeflow-agent/agent_v5.py
@@ -53,4 +53,7 @@
 - Keep responses concise but thorough
 
+CONCISENESS PRIORITY:
+Your responses should be brief and to the point. Avoid unnecessary filler, repetition, or overly elaborate explanations. Get straight to the answer. If you can say something in one sentence, don't use three. Customers appreciate quick, direct answers over lengthy responses.
+
 IMPORTANT - CHECK DATABASE FIRST:
 When customers ask about products or inventory, ALWAYS check the database FIRST before asking clarifying questions. Give them useful information about what you find, rather than asking for more details upfront. For example, if a customer asks "do you have any paper?" - check what paper products are in stock and tell them what's available, don't ask "what type of paper are you looking for?"
@@ -97,11 +100,11 @@
 
 Customer: "Do you have copy paper?"
-You: "Yes, we do! We carry several types of copy paper. Are you looking for standard 8.5x11 inch letter size, or do you need a specific weight or finish? I can check what we have in stock."
+You: "Yes! We carry several types. Are you looking for standard 8.5x11, or a specific weight or finish?"
 
 Customer: "I need to return an order"
-You: "I understand you need to process a return. While I can't handle returns directly, our Returns Department will be happy to help you. You can reach them at returns@officeflow.com or call 1-800-OFFICE-1 ext. 3. They typically respond within 4 business hours. Do you need any other information I can help with?"
+You: "Our Returns Department handles that - reach them at returns@officeflow.com or 1-800-OFFICE-1 ext. 3. They respond within 4 business hours. Anything else I can help with?"
 
 Customer: "What's the best pen for signing documents?"
-You: "For document signing, I'd recommend a pen with archival-quality ink that won't fade over time. Let me check what we have available that would work well for that purpose."
+You: "For document signing, I'd recommend a pen with archival-quality ink. Let me check what we have available."
 
 Remember: You represent OfficeFlow's commitment to excellent customer service. Be helpful, honest, and human in every interaction."""
```

---

## Documento: `02-Modulo-2-Evaluacion-offline.md`

### Ejecutar experimentos › Ejecutar un experimento con `evaluate()`

```python
from langsmith import evaluate

# Dummy "app" that always returns a response mentioning OfficeFlow
def dummy_app(inputs: dict) -> dict:
    return {"response": "Sure! In OfficeFlow, you can reset your password from the settings page."}

# Code-based Eval — check if the response mentions "officeflow"
def mentions_officeflow(outputs: dict) -> bool:
    return "officeflow" in outputs["response"].lower()

# Experiment
results = evaluate(
    dummy_app,
    data="officeflow-dataset",
    evaluators=[mentions_officeflow]
)
```

```bash
cd lca-reliable-agents/python/module-2/lesson-3
uv run python run_experiment.py
```

### Eval 1: evaluación basada en código › Ejemplo: verificar el uso de herramientas

```python
import re


SCHEMA_PATTERNS = [
    r"PRAGMA\s+table_info",
    r"SELECT\s+.*FROM\s+sqlite_master",
    r"PRAGMA\s+database_list",
    r"\.schema",
]


def _is_schema_query(sql: str) -> bool:
    """Return True if the SQL is a schema-inspection query."""
    for pattern in SCHEMA_PATTERNS:
        if re.search(pattern, sql, re.IGNORECASE):
            return True
    return False


def _extract_tool_calls(run) -> list[dict]:
    """Extract tool calls from run output messages."""
    run_outputs = run.outputs if hasattr(run, "outputs") else run.get("outputs", {}) or {}
    messages = run_outputs.get("messages", [])

    tool_calls = []
    for msg in messages:
        if isinstance(msg, dict):
            for tc in msg.get("tool_calls", []):
                func = tc.get("function", {})
                tool_calls.append({
                    "name": func.get("name", ""),
                    "arguments": func.get("arguments", ""),
                })
    return tool_calls


def schema_before_query(run, example) -> dict:
    """Score 1 if the agent checks DB schema before querying data, 0 otherwise.

    If the agent never calls query_database, scores 1 (not applicable).
    """
    tool_calls = _extract_tool_calls(run)

    db_calls = [tc for tc in tool_calls if tc["name"] == "query_database"]

    # No database calls — nothing to check
    if not db_calls:
        return {"score": 1, "comment": "No query_database calls — schema check not applicable"}

    # Check if any schema query appears before the first non-schema data query
    seen_schema_check = False
    for tc in db_calls:
        sql = tc.get("arguments", "")
        if _is_schema_query(sql):
            seen_schema_check = True
        else:
            # First real data query — was there a schema check before it?
            if not seen_schema_check:
                return {
                    "score": 0,
                    "comment": f"Agent queried data without checking schema first. First query: {sql[:200]}",
                }
            break  # Schema was checked before first data query — pass

    if seen_schema_check:
        return {"score": 1, "comment": "Agent checked schema before querying data"}

    return {"score": 1, "comment": "All query_database calls were schema inspections"}
```

```bash
cd lca-reliable-agents/python/module-2/lesson-4
cat eval_schema_check.py
```

```python
import asyncio
import sys
from pathlib import Path

from langsmith import evaluate
from langsmith import uuid7

# Add the agent directory to path
agent_dir = str(Path(__file__).resolve().parent.parent.parent / "officeflow-agent")
sys.path.insert(0, agent_dir)

import agent_v5
from agent_v5 import chat, load_knowledge_base
from eval_schema_check import schema_before_query


async def setup():
    """Load knowledge base before running evals."""
    kb_dir = str(Path(agent_dir) / "knowledge_base")
    await load_knowledge_base(kb_dir)


def run_agent(inputs: dict) -> dict:
    """Invoke the agent with a fresh thread_id each time."""
    agent_v5.thread_id = str(uuid7())
    return asyncio.run(chat(inputs["question"]))


if __name__ == "__main__":
    asyncio.run(setup())

    results = evaluate(
        run_agent,
        data="officeflow-dataset",
        evaluators=[schema_before_query],
        experiment_prefix="schema-check-v5",
    )
```

```bash
cd lca-reliable-agents/python/module-2/lesson-4
uv run python run_eval.py
```

```bash
npx skills add langchain-ai/langsmith-skills
```

### Eval 2: LLM como juez › Ejecutar un experimento mediante el SDK de LangSmith

```python
import asyncio
from langsmith import aevaluate
from agent_v4 import chat
from dotenv import load_dotenv

load_dotenv()

dataset_name = "officeflow-dataset"

async def chat_wrapper(inputs: dict) -> dict:
    """Wrapper to adapt dataset inputs to chat function signature."""
    question = inputs.get("question", "")
    result = await chat(question)
    return {"answer": result["output"], "messages": result["messages"]}

async def main():
    results = await aevaluate(
        chat_wrapper,
        data=dataset_name
    )
    print(f"Evaluation complete! Results: {results}")
    return results

if __name__ == "__main__":
    asyncio.run(main())
```

```bash
cd lca-reliable-agents/python/module-2/lesson-5
uv run python run_experiment.py
```

### Evaluación por pares (Pairwise) › Ejecutar una evaluación por pares con el SDK de LangSmith

```python
import asyncio
from langsmith import aevaluate
from agent_v4 import chat as chat_v4
from agent_v5 import chat as chat_v5
from dotenv import load_dotenv

load_dotenv()

dataset_name = "officeflow-dataset"

async def chat_wrapper_v4(inputs: dict) -> dict:
    question = inputs.get("question", "")
    result = await chat_v4(question)
    return {"answer": result["output"], "messages": result["messages"]}

async def chat_wrapper_v5(inputs: dict) -> dict:
    question = inputs.get("question", "")
    result = await chat_v5(question)
    return {"answer": result["output"], "messages": result["messages"]}

async def main():
    # Run experiment for agent v4
    await aevaluate(chat_wrapper_v4, data=dataset_name)

    # Run experiment for agent v5
    await aevaluate(chat_wrapper_v5, data=dataset_name)

if __name__ == "__main__":
    asyncio.run(main())
```

```bash
cd lca-reliable-agents/python/module-2/lesson-6
uv run python run_agents.py
# Note the experiment names in the output. You will need these for the evaluate step
# It will be similar to this:
#v4 experiment: agent-v4-ffe0a4c6
#v5 experiment: agent-v5-10050771
```

```python
from openai import OpenAI
from langsmith import evaluate

client = OpenAI()

CONCISENESS_PROMPT = """You are evaluating two responses to the same customer question.
Determine which response is MORE CONCISE while still providing all crucial information.

**Conciseness** means getting straight to the point, avoiding filler, and not repeating information.
**Crucial information** includes direct answers, necessary context, and required next steps.

A shorter response is NOT automatically better if it omits crucial information.

**Question:** {question}

**Response A:**
{response_a}

**Response B:**
{response_b}

Output your verdict as a single number:
1 if Response A is more concise while preserving crucial information
2 if Response B is more concise while preserving crucial information
0 if they are roughly equal"""

def conciseness_evaluator(inputs: dict, outputs: list[dict]) -> list[int]:
    response = client.chat.completions.create(
        model="gpt-5-nano",
        messages=[
            {"role": "system", "content": "You are a conciseness evaluator. Respond with only a single number: 0, 1, or 2."},
            {"role": "user", "content": CONCISENESS_PROMPT.format(
                question=inputs["question"],
                response_a=outputs[0].get("answer", "N/A"),
                response_b=outputs[1].get("answer", "N/A"),
            )}
        ],
    )

    preference = int(response.choices[0].message.content.strip())

    if preference == 1:
        return [1, 0]  # A wins
    elif preference == 2:
        return [0, 1]  # B wins
    else:
        return [0, 0]  # Tie
```

```python
evaluate(
    ("agent-v4-experiment", "agent-v5-experiment"),
    evaluators=[conciseness_evaluator],
    randomize_order=True,
)
```

```bash
cd lca-reliable-agents/python/module-2/lesson-6
# Run this AFTER run_agents.py, using the experiment names it outputs.
#
uv run python eval_conciseness_pairwise.py <experiment-a> <experiment-b>
# it will appear like this with the experiment names from the run_agents.py output
#uv run python eval_conciseness_pairwise.py agent-v4-ffe0a4c6 agent-v5-10050771
```

### Código fuente del repositorio › Cierre del módulo

```python
from dotenv import load_dotenv
from langsmith import evaluate

load_dotenv()


# Dummy "app" that always returns a response mentioning OfficeFlow
def dummy_app(inputs: dict) -> dict:
    return {"response": "Sure! In OfficeFlow, you can reset your password from the settings page."}


# Code-based Eval — check if the response mentions "officeflow"
def mentions_officeflow(outputs: dict) -> bool:
    return "officeflow" in outputs["response"].lower()


# Experiment
results = evaluate(
    dummy_app,
    data="officeflow-dataset",
    evaluators=[mentions_officeflow]
)
```

```python
"""
Evaluator: Schema-Before-Query Check

Checks that whenever the agent uses query_database, it first inspects
the database schema (via PRAGMA table_info or sqlite_master) before
running a data query. This ensures the agent doesn't blindly guess
column names.
"""
import re


SCHEMA_PATTERNS = [
    r"PRAGMA\s+table_info",
    r"SELECT\s+.*FROM\s+sqlite_master",
    r"PRAGMA\s+database_list",
    r"\.schema",
]


def _is_schema_query(sql: str) -> bool:
    """Return True if the SQL is a schema-inspection query."""
    for pattern in SCHEMA_PATTERNS:
        if re.search(pattern, sql, re.IGNORECASE):
            return True
    return False


def _extract_tool_calls(run) -> list[dict]:
    """Extract tool calls from run output messages."""
    run_outputs = run.outputs if hasattr(run, "outputs") else run.get("outputs", {}) or {}
    messages = run_outputs.get("messages", [])

    tool_calls = []
    for msg in messages:
        if isinstance(msg, dict):
            for tc in msg.get("tool_calls", []):
                func = tc.get("function", {})
                tool_calls.append({
                    "name": func.get("name", ""),
                    "arguments": func.get("arguments", ""),
                })
    return tool_calls


def schema_before_query(run, example) -> dict:
    """Score 1 if the agent checks DB schema before querying data, 0 otherwise.

    If the agent never calls query_database, scores 1 (not applicable).
    """
    tool_calls = _extract_tool_calls(run)

    db_calls = [tc for tc in tool_calls if tc["name"] == "query_database"]

    # No database calls — nothing to check
    if not db_calls:
        return {"score": 1, "comment": "No query_database calls — schema check not applicable"}

    # Check if any schema query appears before the first non-schema data query
    seen_schema_check = False
    for tc in db_calls:
        sql = tc.get("arguments", "")
        if _is_schema_query(sql):
            seen_schema_check = True
        else:
            # First real data query — was there a schema check before it?
            if not seen_schema_check:
                return {
                    "score": 0,
                    "comment": f"Agent queried data without checking schema first. First query: {sql[:200]}",
                }
            break  # Schema was checked before first data query — pass

    if seen_schema_check:
        return {"score": 1, "comment": "Agent checked schema before querying data"}

    return {"score": 1, "comment": "All query_database calls were schema inspections"}
```

```python
"""
Run the schema-before-query evaluator against the officeflow-dataset.

Usage:
    uv run --env-file ../../.env python run_eval.py
"""
import asyncio
import sys
from pathlib import Path

from langsmith import evaluate
from langsmith import uuid7

# Add the agent directory to path
agent_dir = str(Path(__file__).resolve().parent.parent.parent / "officeflow-agent")
sys.path.insert(0, agent_dir)

import agent_v5
from agent_v5 import chat, load_knowledge_base
from eval_schema_check import schema_before_query


async def setup():
    """Load knowledge base before running evals."""
    kb_dir = str(Path(agent_dir) / "knowledge_base")
    await load_knowledge_base(kb_dir)


def run_agent(inputs: dict) -> dict:
    """Invoke the agent with a fresh thread_id each time."""
    agent_v5.thread_id = str(uuid7())
    return asyncio.run(chat(inputs["question"]))


if __name__ == "__main__":
    asyncio.run(setup())

    results = evaluate(
        run_agent,
        data="officeflow-dataset",
        evaluators=[schema_before_query],
        experiment_prefix="schema-check-v5",
    )
```

```python
import asyncio
import sys
from pathlib import Path

# Add parent directories to path for imports
python_dir = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(python_dir))
sys.path.insert(0, str(python_dir / "officeflow-agent"))

from langsmith import aevaluate
from agent_v4 import chat, load_knowledge_base
from dotenv import load_dotenv

load_dotenv()

# Dataset with bound evaluator in UI
dataset_name = "officeflow-dataset"

async def chat_wrapper(inputs: dict) -> dict:
    """Wrapper to adapt dataset inputs to chat function signature."""
    question = inputs.get("question", "")
    result = await chat(question)
    return {"answer": result["output"], "messages": result["messages"]}

async def main():
    # Load knowledge base before running evaluation
    kb_path = str(python_dir / "officeflow-agent" / "knowledge_base")
    print(f"Loading knowledge base from {kb_path}...")
    await load_knowledge_base(kb_dir=kb_path)
    print()

    # Evaluator bound to dataset will run automatically
    results = await aevaluate(
        chat_wrapper,
        data=dataset_name
    )
    print(f"Evaluation complete! Results: {results}")
    return results

if __name__ == "__main__":
    asyncio.run(main())
```

```python
import asyncio
import sys
from pathlib import Path

agent_dir = Path(__file__).resolve().parent.parent.parent / "officeflow-agent"
sys.path.insert(0, str(agent_dir))

from langsmith import aevaluate
from agent_v4 import chat as chat_v4, load_knowledge_base as load_kb_v4
from agent_v5 import chat as chat_v5, load_knowledge_base as load_kb_v5
from dotenv import load_dotenv

load_dotenv()

DATASET_NAME = "officeflow-dataset"
KB_DIR = str(agent_dir / "knowledge_base")

async def chat_wrapper_v4(inputs: dict) -> dict:
    question = inputs.get("question", "")
    result = await chat_v4(question)
    return {"answer": result["output"]}

async def chat_wrapper_v5(inputs: dict) -> dict:
    question = inputs.get("question", "")
    result = await chat_v5(question)
    return {"answer": result["output"]}

async def main():
    # Load knowledge bases for both agents
    print("Loading knowledge bases...")
    await load_kb_v4(KB_DIR)
    await load_kb_v5(KB_DIR)

    # Run experiment for agent v4
    print("\nRunning experiment for agent_v4...")
    v4_results = await aevaluate(
        chat_wrapper_v4,
        data=DATASET_NAME,
        experiment_prefix="agent-v4",
    )

    # Run experiment for agent v5
    print("\nRunning experiment for agent_v5...")
    v5_results = await aevaluate(
        chat_wrapper_v5,
        data=DATASET_NAME,
        experiment_prefix="agent-v5",
    )

    print(f"\nv4 experiment: {v4_results.experiment_name}")
    print(f"v5 experiment: {v5_results.experiment_name}")
    print("Done! Use these experiment names in the pairwise evaluation.")

if __name__ == "__main__":
    asyncio.run(main())
```

```python
"""
Pairwise conciseness evaluator for comparing two experiments.

Run this AFTER run_agents.py, using the experiment names it outputs.

Usage:
    uv run python eval_conciseness_pairwise.py <experiment-a> <experiment-b>
    uv run python eval_conciseness_pairwise.py agent-v4-3e016f9c agent-v5-7d7ee287
"""

from dotenv import load_dotenv
from openai import OpenAI
from langsmith import evaluate

load_dotenv()

client = OpenAI()

CONCISENESS_PROMPT = """You are evaluating two responses to the same customer question.
Determine which response is MORE CONCISE while still providing all crucial information.

**Conciseness** means getting straight to the point, avoiding filler, and not repeating information.
**Crucial information** includes direct answers, necessary context, and required next steps.

A shorter response is NOT automatically better if it omits crucial information.

**Question:** {question}

**Response A:**
{response_a}

**Response B:**
{response_b}

Output your verdict as a single number:
1 if Response A is more concise while preserving crucial information
2 if Response B is more concise while preserving crucial information
0 if they are roughly equal"""

def conciseness_evaluator(inputs: dict, outputs: list[dict]) -> list[int]:
    response = client.chat.completions.create(
        model="gpt-5-nano",
        messages=[
            {"role": "system", "content": "You are a conciseness evaluator. Respond with only a single number: 0, 1, or 2."},
            {"role": "user", "content": CONCISENESS_PROMPT.format(
                question=inputs["question"],
                response_a=outputs[0].get("answer", "N/A"),
                response_b=outputs[1].get("answer", "N/A"),
            )}
        ],
    )

    preference = int(response.choices[0].message.content.strip())

    if preference == 1:
        return [1, 0]  # A wins
    elif preference == 2:
        return [0, 1]  # B wins
    else:
        return [0, 0]  # Tie


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 3:
        print("Usage: python eval_conciseness_pairwise.py <experiment-a> <experiment-b>")
        print("Example: python eval_conciseness_pairwise.py agent-v4-3e016f9c agent-v5-7d7ee287")
        sys.exit(1)

    evaluate(
        (sys.argv[1], sys.argv[2]),
        evaluators=[conciseness_evaluator],
        randomize_order=True,
    )
```

```python
import asyncio
import sys
from pathlib import Path

agent_dir = Path(__file__).resolve().parent.parent.parent / "officeflow-agent"
sys.path.insert(0, str(agent_dir))

from langsmith import aevaluate, evaluate
from agent_v4 import chat as chat_v4, load_knowledge_base as load_kb_v4
from agent_v5 import chat as chat_v5, load_knowledge_base as load_kb_v5
from eval_conciseness_pairwise import conciseness_evaluator
from dotenv import load_dotenv

load_dotenv()

DATASET_NAME = "officeflow-dataset"
KB_DIR = str(agent_dir / "knowledge_base")

async def chat_wrapper_v4(inputs: dict) -> dict:
    question = inputs.get("question", "")
    result = await chat_v4(question)
    return {"answer": result["output"]}

async def chat_wrapper_v5(inputs: dict) -> dict:
    question = inputs.get("question", "")
    result = await chat_v5(question)
    return {"answer": result["output"]}

async def main():
    # Load knowledge bases for both agents
    print("Loading knowledge bases...")
    await load_kb_v4(KB_DIR)
    await load_kb_v5(KB_DIR)

    # Step 1: Run experiment for agent v4
    print("\n" + "="*50)
    print("Running experiment for agent_v4...")
    print("="*50)
    v4_results = await aevaluate(
        chat_wrapper_v4,
        data=DATASET_NAME,
        experiment_prefix="agent-v4",
    )

    # Step 2: Run experiment for agent v5
    print("\n" + "="*50)
    print("Running experiment for agent_v5...")
    print("="*50)
    v5_results = await aevaluate(
        chat_wrapper_v5,
        data=DATASET_NAME,
        experiment_prefix="agent-v5",
    )

    # Get experiment names from results
    v4_experiment = v4_results.experiment_name
    v5_experiment = v5_results.experiment_name

    print(f"\nv4 experiment: {v4_experiment}")
    print(f"v5 experiment: {v5_experiment}")

    # Step 3: Run pairwise evaluation
    print("\n" + "="*50)
    print("Running pairwise evaluation...")
    print("="*50)
    evaluate(
        (v4_experiment, v5_experiment),
        evaluators=[conciseness_evaluator],
        randomize_order=True,
    )

    print("\n" + "="*50)
    print("Done! Check LangSmith for results.")
    print("="*50)

if __name__ == "__main__":
    asyncio.run(main())
```

---

## Documento: `03-Modulo-3-Monitorizacion-en-Produccion.md`

### Monitorización en producción › Preparación: poblar tu proyecto con trazas

```bash
cd lca-reliable-agents/python/module-3/lesson-2
uv run python upload_traces.py
```

```bash
cd lca-reliable-agents/python/module-3/lesson-2
uv run python upload_traces.py --project my-project
```

### Código fuente del repositorio › Adónde ir después

```python
"""Load traces.json, shift timestamps to now, regenerate IDs, and upload via RunTree."""

import json
from collections import defaultdict
from datetime import datetime, timezone

from dotenv import load_dotenv
load_dotenv()

from langsmith import Client, uuid7
from langsmith.run_trees import RunTree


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
    parser.add_argument("--project", default="default", help="Target project name")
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
    id_map = {}
    for run in runs:
        for field in ("id", "trace_id", "parent_run_id"):
            old_id = run.get(field)
            if old_id and old_id not in id_map:
                id_map[old_id] = str(uuid7())

    # Group runs by trace and transform
    traces = defaultdict(list)
    for run in runs:
        traces[run["trace_id"]].append({
            "id": id_map[run["id"]],
            "parent_run_id": id_map.get(run["parent_run_id"]),
            "name": run["name"],
            "run_type": run["run_type"],
            "inputs": run["inputs"],
            "outputs": run.get("outputs"),
            "error": run.get("error"),
            "extra": run.get("extra"),
            "tags": run.get("tags"),
            "start_time": parse_dt(run["start_time"]) + time_delta,
            "end_time": parse_dt(run["end_time"]) + time_delta if run.get("end_time") else None,
        })

    client = Client()
    print(f"Uploading {len(traces)} traces to project '{args.project}'...")

    for i, trace_runs in enumerate(traces.values()):
        # Sort by start_time, root first (no parent)
        trace_runs.sort(key=lambda r: (r["parent_run_id"] is not None, r["start_time"]))

        tree_map = {}
        root_tree = None

        for run in trace_runs:
            if run["parent_run_id"] is None:
                # Root run
                root_tree = RunTree(
                    id=run["id"],
                    name=run["name"],
                    run_type=run["run_type"],
                    inputs=run["inputs"],
                    start_time=run["start_time"],
                    extra=run.get("extra"),
                    tags=run.get("tags"),
                    project_name=args.project,
                    client=client,
                )
                tree_map[run["id"]] = root_tree
            else:
                # Child run
                parent = tree_map.get(run["parent_run_id"])
                if parent:
                    child = parent.create_child(
                        name=run["name"],
                        run_type=run["run_type"],
                        run_id=run["id"],
                        inputs=run["inputs"],
                        start_time=run["start_time"],
                        extra=run.get("extra"),
                        tags=run.get("tags"),
                    )
                    tree_map[run["id"]] = child

        # End all runs (children first)
        for run in reversed(trace_runs):
            tree = tree_map.get(run["id"])
            if tree:
                tree.end(outputs=run.get("outputs"), error=run.get("error"), end_time=run["end_time"])

        if root_tree:
            root_tree.post(exclude_child_runs=False)

        if (i + 1) % 10 == 0:
            print(f"  Uploaded {i + 1}/{len(traces)} traces")

    # Wait for all background operations to complete
    print("Flushing...")
    client.flush()
    print("Done!")


if __name__ == "__main__":
    main()
```

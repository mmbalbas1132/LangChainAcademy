# Módulo 4 · Agente de investigación con MCP

> **Curso:** Project: Deep Research with LangGraph (LangChain Academy)
> **Fuentes:** vídeo del módulo, transcripciones oficiales (`Course-Transcripts.txt`), texto "Getting Set Up" y repositorio `langchain-ai/deep_research_from_scratch`. Página: https://academy.langchain.com/courses/take/deep-research-with-langgraph
> **Nota de fidelidad:** el código es el del repositorio, **sin modificar**. Los resúmenes salen del vídeo y del código; las transcripciones están traducidas. Los vídeos de introducción de cada módulo no tienen transcripción en el archivo oficial y no se resumen aquí.

## Introducción

Se adapta el agente para usar herramientas de un servidor MCP (sistema de archivos) en vez de Tavily.

**Lección:** Research Agent with MCP (vídeo) + notebook del repo.

**Ideas clave**
- MCP: protocolo cliente-servidor (JSON-RPC sobre stdio; servidores remotos por HTTP).
- `MultiServerMCPClient` arranca el servidor local con el comando de la configuración; `get_tools()` devuelve herramientas de LangChain.
- Protocolo asíncrono: el nodo de herramientas usa `ainvoke`.
- El resto del agente es idéntico; cambian las herramientas y las instrucciones del prompt.
- Requiere Node.js y `npx`.

**API / elementos que aparecen**
- `MultiServerMCPClient`
- `client.get_tools()`
- `ainvoke`

## Código del notebook (`notebooks/3_research_agent_mcp.ipynb`)

```python
# Load environment variables and set up auto-reload
from dotenv import load_dotenv
load_dotenv()

%load_ext autoreload
%autoreload 2
```

```python
from utils import show_prompt
from deep_research_from_scratch.prompts import research_agent_prompt_with_mcp
show_prompt(research_agent_prompt_with_mcp, "Research Agent Instructions MCP")
```

```python
# Simple MCP Example
import os
from langchain_mcp_adapters.client import MultiServerMCPClient
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()

# Get the absolute path to our sample research docs
sample_docs_path = os.path.abspath("./files/")
console.print(f"[bold blue]Sample docs path:[/bold blue] {sample_docs_path}")

# Check if the directory exists
if os.path.exists(sample_docs_path):
    console.print(f"[green]✓ Directory exists with files:[/green] {os.listdir(sample_docs_path)}")
else:
    console.print("[red]✗ Directory does not exist![/red]")

# MCP Client configuration - filesystem server for local document access
mcp_config = {
    "filesystem": {
        "command": "npx",
        "args": [
            "-y",  # Auto-install if needed
            "@modelcontextprotocol/server-filesystem",
            sample_docs_path
        ],
        "transport": "stdio"
    }
}

console.print(Panel("[bold yellow]Creating MCP client...[/bold yellow]", expand=False))
client = MultiServerMCPClient(mcp_config)
console.print("[green]✓ MCP client created successfully![/green]")

# Test getting tools
console.print(Panel("[bold yellow]Getting tools...[/bold yellow]", expand=False))
tools = await client.get_tools()

# Create a rich table for tool display
table = Table(title="Available MCP Tools", show_header=True, header_style="bold magenta")
table.add_column("Tool Name", style="cyan", width=25)
table.add_column("Description", style="white", width=80)

for tool in tools:
    # Truncate long descriptions for better display
    description = tool.description[:77] + "..." if len(tool.description) > 80 else tool.description
    table.add_row(tool.name, description)

console.print(table)
console.print(f"[bold green]✓ Successfully retrieved {len(tools)} tools from MCP server[/bold green]")
```

```python
%%writefile ../src/deep_research_from_scratch/research_agent_mcp.py

"""Research Agent with MCP Integration.

This module implements a research agent that integrates with Model Context Protocol (MCP)
servers to access tools and resources. The agent demonstrates how to use MCP filesystem
server for local document research and analysis.

Key features:
- MCP server integration for tool access
- Async operations for concurrent tool execution (required by MCP protocol)
- Filesystem operations for local document research
- Secure directory access with permission checking
- Research compression for efficient processing
- Lazy MCP client initialization for LangGraph Platform compatibility
"""

import os

from typing_extensions import Literal

from langchain.chat_models import init_chat_model
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage, filter_messages
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.graph import StateGraph, START, END

from deep_research_from_scratch.prompts import research_agent_prompt_with_mcp, compress_research_system_prompt, compress_research_human_message
from deep_research_from_scratch.state_research import ResearcherState, ResearcherOutputState
from deep_research_from_scratch.utils import get_today_str, think_tool, get_current_dir

# ===== CONFIGURATION =====

# MCP server configuration for filesystem access
mcp_config = {
    "filesystem": {
        "command": "npx",
        "args": [
            "-y",  # Auto-install if needed
            "@modelcontextprotocol/server-filesystem",
            str(get_current_dir() / "files")  # Path to research documents
        ],
        "transport": "stdio"  # Communication via stdin/stdout
    }
}

# Global client variable - will be initialized lazily
_client = None

def get_mcp_client():
    """Get or initialize MCP client lazily to avoid issues with LangGraph Platform."""
    global _client
    if _client is None:
        _client = MultiServerMCPClient(mcp_config)
    return _client

# Initialize models
compress_model = init_chat_model(model="openai:gpt-4.1", max_tokens=32000)
model = init_chat_model(model="anthropic:claude-sonnet-4-6")

# ===== AGENT NODES =====

async def llm_call(state: ResearcherState):
    """Analyze current state and decide on tool usage with MCP integration.

    This node:
    1. Retrieves available tools from MCP server
    2. Binds tools to the language model
    3. Processes user input and decides on tool usage

    Returns updated state with model response.
    """
    # Get available tools from MCP server
    client = get_mcp_client()
    mcp_tools = await client.get_tools()

    # Use MCP tools for local document access
    tools = mcp_tools + [think_tool]

    # Initialize model with tool binding
    model_with_tools = model.bind_tools(tools)

    # Process user input with system prompt
    return {
        "researcher_messages": [
            model_with_tools.invoke(
                [SystemMessage(content=research_agent_prompt_with_mcp.format(date=get_today_str()))] + state["researcher_messages"]
            )
        ]
    }

async def tool_node(state: ResearcherState):
    """Execute tool calls using MCP tools.

    This node:
    1. Retrieves current tool calls from the last message
    2. Executes all tool calls using async operations (required for MCP)
    3. Returns formatted tool results

    Note: MCP requires async operations due to inter-process communication
    with the MCP server subprocess. This is unavoidable.
    """
    tool_calls = state["researcher_messages"][-1].tool_calls

    async def execute_tools():
        """Execute all tool calls. MCP tools require async execution."""
        # Get fresh tool references from MCP server
        client = get_mcp_client()
        mcp_tools = await client.get_tools()
        tools = mcp_tools + [think_tool]
        tools_by_name = {tool.name: tool for tool in tools}

        # Execute tool calls (sequentially for reliability)
        observations = []
        for tool_call in tool_calls:
            tool = tools_by_name[tool_call["name"]]
            if tool_call["name"] == "think_tool":
                # think_tool is sync, use regular invoke
                observation = tool.invoke(tool_call["args"])
            else:
                # MCP tools are async, use ainvoke
                observation = await tool.ainvoke(tool_call["args"])
            observations.append(observation)

        # Format results as tool messages
        tool_outputs = [
            ToolMessage(
                content=observation,
                name=tool_call["name"],
                tool_call_id=tool_call["id"],
            )
            for observation, tool_call in zip(observations, tool_calls)
        ]

        return tool_outputs

    messages = await execute_tools()

    return {"researcher_messages": messages}

def compress_research(state: ResearcherState) -> dict:
    """Compress research findings into a concise summary.

    Takes all the research messages and tool outputs and creates
    a compressed summary suitable for further processing or reporting.

    This function filters out think_tool calls and focuses on substantive
    file-based research content from MCP tools.
    """
    
    system_message = compress_research_system_prompt.format(date=get_today_str())
    messages = [SystemMessage(content=system_message)] + state.get("researcher_messages", []) + [HumanMessage(content=compress_research_human_message)]

    response = compress_model.invoke(messages)

    # Extract raw notes from tool and AI messages
    raw_notes = [
        str(m.content) for m in filter_messages(
            state["researcher_messages"], 
            include_types=["tool", "ai"]
        )
    ]

    return {
        "compressed_research": str(response.content),
        "raw_notes": ["\n".join(raw_notes)]
    }

# ===== ROUTING LOGIC =====

def should_continue(state: ResearcherState) -> Literal["tool_node", "compress_research"]:
    """Determine whether to continue with tool execution or compress research.

    Determines whether to continue with tool execution or compress research
    based on whether the LLM made tool calls.
    """
    messages = state["researcher_messages"]
    last_message = messages[-1]

    # Continue to tool execution if tools were called
    if last_message.tool_calls:
        return "tool_node"
    # Otherwise, compress research findings
    return "compress_research"

# ===== GRAPH CONSTRUCTION =====

# Build the agent workflow
agent_builder_mcp = StateGraph(ResearcherState, output_schema=ResearcherOutputState)

# Add nodes to the graph
agent_builder_mcp.add_node("llm_call", llm_call)
agent_builder_mcp.add_node("tool_node", tool_node)
agent_builder_mcp.add_node("compress_research", compress_research)

# Add edges to connect nodes
agent_builder_mcp.add_edge(START, "llm_call")
agent_builder_mcp.add_conditional_edges(
    "llm_call",
    should_continue,
    {
        "tool_node": "tool_node",        # Continue to tool execution
        "compress_research": "compress_research",  # Compress research findings
    },
)
agent_builder_mcp.add_edge("tool_node", "llm_call")  # Loop back for more processing
agent_builder_mcp.add_edge("compress_research", END)

# Compile the agent
agent_mcp = agent_builder_mcp.compile()
```

```python
from IPython.display import Image, display
from deep_research_from_scratch.research_agent_mcp import agent_mcp

# Show the agent
display(Image(agent_mcp.get_graph(xray=True).draw_mermaid_png()))
```

```python
# Run the agent
from utils import format_messages
from langchain_core.messages import HumanMessage

research_brief = """I want to identify and evaluate the coffee shops in San Francisco that are considered the best based specifically  
on coffee quality. My research should focus on analyzing and comparing coffee shops within the San Francisco area, 
using coffee quality as the primary criterion. I am open regarding methods of assessing coffee quality (e.g.,      
expert reviews, customer ratings, specialty coffee certifications), and there are no constraints on ambiance,      
location, wifi, or food options unless they directly impact perceived coffee quality. Please prioritize primary    
sources such as the official websites of coffee shops, reputable third-party coffee review organizations (like     
Coffee Review or Specialty Coffee Association), and prominent review aggregators like Google or Yelp where direct  
customer feedback about coffee quality can be found. The study should result in a well-supported list or ranking of
the top coffee shops in San Francisco, emphasizing their coffee quality according to the latest available data as  
of July 2025."""

result = await agent_mcp.ainvoke({"researcher_messages": [HumanMessage(content=f"{research_brief}.")]})
format_messages(result['researcher_messages'])
```

```python
from rich.markdown import Markdown
Markdown(result['compressed_research'])
```

## Código fuente del repositorio

<details>
<summary><code>src/deep_research_from_scratch/research_agent_mcp.py</code></summary>

**`src/deep_research_from_scratch/research_agent_mcp.py`**

```python

"""Research Agent with MCP Integration.

This module implements a research agent that integrates with Model Context Protocol (MCP)
servers to access tools and resources. The agent demonstrates how to use MCP filesystem
server for local document research and analysis.

Key features:
- MCP server integration for tool access
- Async operations for concurrent tool execution (required by MCP protocol)
- Filesystem operations for local document research
- Secure directory access with permission checking
- Research compression for efficient processing
- Lazy MCP client initialization for LangGraph Platform compatibility
"""

import os

from typing_extensions import Literal

from langchain.chat_models import init_chat_model
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage, filter_messages
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.graph import StateGraph, START, END

from deep_research_from_scratch.prompts import research_agent_prompt_with_mcp, compress_research_system_prompt, compress_research_human_message
from deep_research_from_scratch.state_research import ResearcherState, ResearcherOutputState
from deep_research_from_scratch.utils import get_today_str, think_tool, get_current_dir

# ===== CONFIGURATION =====

# MCP server configuration for filesystem access
mcp_config = {
    "filesystem": {
        "command": "npx",
        "args": [
            "-y",  # Auto-install if needed
            "@modelcontextprotocol/server-filesystem",
            str(get_current_dir() / "files")  # Path to research documents
        ],
        "transport": "stdio"  # Communication via stdin/stdout
    }
}

# Global client variable - will be initialized lazily
_client = None

def get_mcp_client():
    """Get or initialize MCP client lazily to avoid issues with LangGraph Platform."""
    global _client
    if _client is None:
        _client = MultiServerMCPClient(mcp_config)
    return _client

# Initialize models
compress_model = init_chat_model(model="openai:gpt-4.1", max_tokens=32000)
model = init_chat_model(model="anthropic:claude-sonnet-4-6")

# ===== AGENT NODES =====

async def llm_call(state: ResearcherState):
    """Analyze current state and decide on tool usage with MCP integration.

    This node:
    1. Retrieves available tools from MCP server
    2. Binds tools to the language model
    3. Processes user input and decides on tool usage

    Returns updated state with model response.
    """
    # Get available tools from MCP server
    client = get_mcp_client()
    mcp_tools = await client.get_tools()

    # Use MCP tools for local document access
    tools = mcp_tools + [think_tool]

    # Initialize model with tool binding
    model_with_tools = model.bind_tools(tools)

    # Process user input with system prompt
    return {
        "researcher_messages": [
            model_with_tools.invoke(
                [SystemMessage(content=research_agent_prompt_with_mcp.format(date=get_today_str()))] + state["researcher_messages"]
            )
        ]
    }

async def tool_node(state: ResearcherState):
    """Execute tool calls using MCP tools.

    This node:
    1. Retrieves current tool calls from the last message
    2. Executes all tool calls using async operations (required for MCP)
    3. Returns formatted tool results

    Note: MCP requires async operations due to inter-process communication
    with the MCP server subprocess. This is unavoidable.
    """
    tool_calls = state["researcher_messages"][-1].tool_calls

    async def execute_tools():
        """Execute all tool calls. MCP tools require async execution."""
        # Get fresh tool references from MCP server
        client = get_mcp_client()
        mcp_tools = await client.get_tools()
        tools = mcp_tools + [think_tool]
        tools_by_name = {tool.name: tool for tool in tools}

        # Execute tool calls (sequentially for reliability)
        observations = []
        for tool_call in tool_calls:
            tool = tools_by_name[tool_call["name"]]
            if tool_call["name"] == "think_tool":
                # think_tool is sync, use regular invoke
                observation = tool.invoke(tool_call["args"])
            else:
                # MCP tools are async, use ainvoke
                observation = await tool.ainvoke(tool_call["args"])
            observations.append(observation)

        # Format results as tool messages
        tool_outputs = [
            ToolMessage(
                content=observation,
                name=tool_call["name"],
                tool_call_id=tool_call["id"],
            )
            for observation, tool_call in zip(observations, tool_calls)
        ]

        return tool_outputs

    messages = await execute_tools()

    return {"researcher_messages": messages}

def compress_research(state: ResearcherState) -> dict:
    """Compress research findings into a concise summary.

    Takes all the research messages and tool outputs and creates
    a compressed summary suitable for further processing or reporting.

    This function filters out think_tool calls and focuses on substantive
    file-based research content from MCP tools.
    """

    system_message = compress_research_system_prompt.format(date=get_today_str())
    messages = [SystemMessage(content=system_message)] + state.get("researcher_messages", []) + [HumanMessage(content=compress_research_human_message)]

    response = compress_model.invoke(messages)

    # Extract raw notes from tool and AI messages
    raw_notes = [
        str(m.content) for m in filter_messages(
            state["researcher_messages"], 
            include_types=["tool", "ai"]
        )
    ]

    return {
        "compressed_research": str(response.content),
        "raw_notes": ["\n".join(raw_notes)]
    }

# ===== ROUTING LOGIC =====

def should_continue(state: ResearcherState) -> Literal["tool_node", "compress_research"]:
    """Determine whether to continue with tool execution or compress research.

    Determines whether to continue with tool execution or compress research
    based on whether the LLM made tool calls.
    """
    messages = state["researcher_messages"]
    last_message = messages[-1]

    # Continue to tool execution if tools were called
    if last_message.tool_calls:
        return "tool_node"
    # Otherwise, compress research findings
    return "compress_research"

# ===== GRAPH CONSTRUCTION =====

# Build the agent workflow
agent_builder_mcp = StateGraph(ResearcherState, output_schema=ResearcherOutputState)

# Add nodes to the graph
agent_builder_mcp.add_node("llm_call", llm_call)
agent_builder_mcp.add_node("tool_node", tool_node)
agent_builder_mcp.add_node("compress_research", compress_research)

# Add edges to connect nodes
agent_builder_mcp.add_edge(START, "llm_call")
agent_builder_mcp.add_conditional_edges(
    "llm_call",
    should_continue,
    {
        "tool_node": "tool_node",        # Continue to tool execution
        "compress_research": "compress_research",  # Compress research findings
    },
)
agent_builder_mcp.add_edge("tool_node", "llm_call")  # Loop back for more processing
agent_builder_mcp.add_edge("compress_research", END)

# Compile the agent
agent_mcp = agent_builder_mcp.compile()
```

</details>

## Transcripción del vídeo

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático.

**Lance:** Ahora quiero hablar de adaptar nuestro agente de investigación con MCP. MCP significa *Model Context Protocol*. Es un protocolo de código abierto desarrollado por Anthropic que conecta clientes —en nuestro caso, un agente— con herramientas, prompts o contexto. Aquí conectaremos nuestro agente a un servidor MCP popular y sencillo que da acceso al sistema de archivos. Ves el enlace aquí, pero básicamente este servidor MCP ofrece varias operaciones habituales para trabajar con archivos —leer, escribir, editar, etc.— además de gestión de directorios y búsqueda.

Hay muchas preguntas sobre qué es realmente MCP, así que quiero explicarlo con cuidado. MCP es un protocolo que conecta clientes y servidores. En nuestro caso, el agente será el cliente, y el flujo es este: el usuario envía una petición de investigación; nuestro agente lanzará el proceso del servidor, que se ejecuta localmente en mi máquina (verás enseguida la configuración que lo arranca); luego el cliente puede consultar al servidor las herramientas disponibles; el servidor se las devuelve; usamos una librería adaptadora para convertir esas herramientas en herramientas de LangChain y enlazarlas a nuestro modelo, y entonces podemos usarlas igual que vimos antes con Tavily. Nuestro modelo puede hacer llamadas a herramientas, que se envían al servidor, este las ejecuta y el cliente recibe el resultado. Toda esta interacción entre cliente y servidor ocurre mediante JSON-RPC sobre stdio, y es asíncrona.

En cuanto al prompting, la estructura del prompt del agente no cambia mucho: solo modificamos ligeramente las herramientas disponibles y las instrucciones; el resto de principios son los mismos.

¿Cómo usamos un servidor MCP de sistema de archivos? Te muestro un ejemplo sencillo de arrancar el servidor fuera del agente. Lo clave: los servidores MCP tienen una configuración; en este caso solo contiene el comando para lanzar el servidor localmente como proceso: el comando `npx`, los argumentos y el tipo de transporte. De `langchain_mcp_adapters` importamos el cliente de servidores; le pasamos la configuración y eso levanta un cliente MCP. El cliente inicia el proceso del servidor en local, tal como indica la configuración, y podemos llamar a `client.get_tools` para ver las herramientas disponibles. Lo ejecutamos: muy bien. Lo único que ha pasado es que creamos el cliente MCP, que arrancó el servidor; consultamos las herramientas disponibles, las recibimos y las listamos. Estas son las herramientas que enlazaremos a un LLM en nuestro agente.

El código del agente es esencialmente idéntico al anterior; la única diferencia es que ahora enlazamos herramientas del servidor MCP en lugar de la herramienta de búsqueda Tavily. Como antes, definimos la configuración del servidor (de nuevo, el servidor de sistema de archivos), y en el nodo de llamada al LLM la única diferencia es que obtenemos las herramientas disponibles del servidor MCP, creamos una lista de herramientas que incluye las MCP y la `think_tool`, lo enlazamos todo al modelo e invocamos el modelo como antes con nuestro prompt.

El nodo de herramientas también es muy similar; la única diferencia es que añadimos una función asíncrona para ejecutar las herramientas porque, recuerda, MCP es un protocolo asíncrono. En esta función miramos las llamadas a herramientas del modelo: si es la herramienta de pensar, simplemente la invocamos; si es una herramienta MCP, tenemos que usar `ainvoke` para obtener la observación, y la añadimos a la lista de observaciones (la respuesta al ejecutar la herramienta). Después las empaquetamos en mensajes de herramienta que se pasan de vuelta al LLM y los escribimos en la lista de mensajes. El resto del código y de la estructura del agente es idéntico a lo anterior: la única diferencia es que obtuvimos herramientas de un servidor MCP, las enlazamos al LLM y añadimos lógica al nodo de herramientas para ejecutar tanto las herramientas MCP como la de pensar.

Ahora vemos la invocación, idéntica a la anterior: pasamos el brief. El modelo tiene acceso a las herramientas MCP y llama a una de ellas, `list_allowed_directories`: ve los directorios permitidos, que pasamos en la configuración del servidor. Hace una llamada para listar el directorio, que devuelve un archivo; lo lee (ves la salida de la herramienta con lo que hay en el archivo), busca por si hay otros archivos, no encuentra ninguno, piensa, reflexiona sobre lo hecho y da una respuesta final indicando lo aprendido del único archivo que proporcionamos. Y como antes obtenemos investigación comprimida con el resumen de lo aprendido de ese archivo.

Recapitulando: MCP es solo un protocolo cliente-servidor para acceder a herramientas, prompts o contexto. Definimos un cliente, le pasamos la configuración del servidor, y eso hace que el cliente arranque ese proceso local en mi máquina; el comando para arrancarlo es exactamente el de la configuración, con todos sus componentes. Nuestro agente se comunicó con el servidor por stdio; ten en cuenta que también puedes usar servidores remotos, que se comunicarían por HTTP. El cliente dentro del agente consulta las herramientas del servidor, las enlazamos al LLM, el LLM puede elegir llamarlas, esas peticiones van al servidor, se ejecuta la llamada y devolvemos el resultado al LLM, que puede razonar para decidir qué hacer después. Este es solo un servidor MCP sencillo de ejemplo, pero hay muchos que deberías mirar: unos locales, como este, y otros remotos. Hay un mundo muy grande de servidores MCP que podrías querer usar para investigar; esto solo muestra cómo conectar un agente a MCP de forma sencilla. Con esto en su sitio, pasamos a hablar de nuestro supervisor multiagente.

</details>

---

## Checklist

- [ ] MCP: protocolo cliente-servidor (JSON-RPC sobre stdio; servidores remotos por HTTP).
- [ ] `MultiServerMCPClient` arranca el servidor local con el comando de la configuración; `get_tools()` devuelve herramientas de LangChain.
- [ ] Protocolo asíncrono: el nodo de herramientas usa `ainvoke`.
- [ ] El resto del agente es idéntico; cambian las herramientas y las instrucciones del prompt.


## Siguiente

Módulo 5 · Supervisor de investigación.

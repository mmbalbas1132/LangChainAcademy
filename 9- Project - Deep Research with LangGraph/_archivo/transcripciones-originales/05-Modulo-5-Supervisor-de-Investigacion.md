# Módulo 5 · Supervisor de investigación

> **Curso:** Project: Deep Research with LangGraph (LangChain Academy)
> **Fuentes:** vídeo del módulo, transcripciones oficiales (`Course-Transcripts.txt`), texto "Getting Set Up" y repositorio `langchain-ai/deep_research_from_scratch`. Página: https://academy.langchain.com/courses/take/deep-research-with-langgraph
> **Nota de fidelidad:** el código es el del repositorio, **sin modificar**. Los resúmenes salen del vídeo y del código; las transcripciones están traducidas. Los vídeos de introducción de cada módulo no tienen transcripción en el archivo oficial y no se resumen aquí.

## Introducción

Sistema multiagente: un supervisor delega temas en subagentes de investigación en paralelo, cada uno con su contexto aislado.

**Lección:** Research Supervisor (vídeo) + notebook del repo.

**Ideas clave**
- Motivo: aislamiento de contexto (evitar *context clash* al meter varios subtemas en una sola ventana).
- Los subagentes se llaman **como herramienta** (`ConductResearch`); `ResearchComplete` marca el final.
- Paralelismo con `asyncio.gather`, tope `max_concurrent_research_units` y máximo de iteraciones.
- Comunicación subagente→supervisor: `compressed_research` en un mensaje de herramienta.
- Sesgar el prompt hacia un único agente; multiagente solo con subtemas claros y sin solapamiento.
- Evaluación: ¿paraleliza el supervisor cuando toca (OpenAI vs Gemini) y no cuando no (restaurantes en Chelsea)?

**API / elementos que aparecen**
- `ConductResearch`, `ResearchComplete`
- `supervisor`, `supervisor_tools`
- `asyncio.gather`

## Código del notebook (`notebooks/4_research_supervisor.ipynb`)

```python
# Load environment variables and set up auto-reload
from dotenv import load_dotenv
load_dotenv()

%load_ext autoreload
%autoreload 2
```

```python
from utils import show_prompt
from deep_research_from_scratch.prompts import lead_researcher_prompt
show_prompt(lead_researcher_prompt, "Lead Researcher Prompt")
```

```python
%%writefile ../src/deep_research_from_scratch/state_multi_agent_supervisor.py

"""
State Definitions for Multi-Agent Research Supervisor

This module defines the state objects and tools used for the multi-agent
research supervisor workflow, including coordination state and research tools.
"""

import operator
from typing_extensions import Annotated, TypedDict, Sequence

from langchain_core.messages import BaseMessage
from langchain_core.tools import tool
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field

class SupervisorState(TypedDict):
    """
    State for the multi-agent research supervisor.
    
    Manages coordination between supervisor and research agents, tracking
    research progress and accumulating findings from multiple sub-agents.
    """
    
    # Messages exchanged with supervisor for coordination and decision-making
    supervisor_messages: Annotated[Sequence[BaseMessage], add_messages]
    # Detailed research brief that guides the overall research direction
    research_brief: str
    # Processed and structured notes ready for final report generation
    notes: Annotated[list[str], operator.add] = []
    # Counter tracking the number of research iterations performed
    research_iterations: int = 0
    # Raw unprocessed research notes collected from sub-agent research
    raw_notes: Annotated[list[str], operator.add] = []

@tool
class ConductResearch(BaseModel):
    """Tool for delegating a research task to a specialized sub-agent."""
    research_topic: str = Field(
        description="The topic to research. Should be a single topic, and should be described in high detail (at least a paragraph).",
    )

@tool
class ResearchComplete(BaseModel):
    """Tool for indicating that the research process is complete."""
    pass
```

```python
%%writefile ../src/deep_research_from_scratch/multi_agent_supervisor.py

"""Multi-agent supervisor for coordinating research across multiple specialized agents.

This module implements a supervisor pattern where:
1. A supervisor agent coordinates research activities and delegates tasks
2. Multiple researcher agents work on specific sub-topics independently
3. Results are aggregated and compressed for final reporting

The supervisor uses parallel research execution to improve efficiency while
maintaining isolated context windows for each research topic.
"""

import asyncio

from typing_extensions import Literal

from langchain.chat_models import init_chat_model
from langchain_core.messages import (
    HumanMessage, 
    BaseMessage, 
    SystemMessage, 
    ToolMessage,
    filter_messages
)
from langgraph.graph import StateGraph, START, END
from langgraph.types import Command

from deep_research_from_scratch.prompts import lead_researcher_prompt
from deep_research_from_scratch.research_agent import researcher_agent
from deep_research_from_scratch.state_multi_agent_supervisor import (
    SupervisorState, 
    ConductResearch, 
    ResearchComplete
)
from deep_research_from_scratch.utils import get_today_str, think_tool

def get_notes_from_tool_calls(messages: list[BaseMessage]) -> list[str]:
    """Extract research notes from ToolMessage objects in supervisor message history.
    
    This function retrieves the compressed research findings that sub-agents
    return as ToolMessage content. When the supervisor delegates research to
    sub-agents via ConductResearch tool calls, each sub-agent returns its
    compressed findings as the content of a ToolMessage. This function
    extracts all such ToolMessage content to compile the final research notes.
    
    Args:
        messages: List of messages from supervisor's conversation history
        
    Returns:
        List of research note strings extracted from ToolMessage objects
    """
    return [tool_msg.content for tool_msg in filter_messages(messages, include_types="tool")]

# Ensure async compatibility for Jupyter environments
try:
    import nest_asyncio
    # Only apply if running in Jupyter/IPython environment
    try:
        from IPython import get_ipython
        if get_ipython() is not None:
            nest_asyncio.apply()
    except ImportError:
        pass  # Not in Jupyter, no need for nest_asyncio
except ImportError:
    pass  # nest_asyncio not available, proceed without it


# ===== CONFIGURATION =====

supervisor_tools = [ConductResearch, ResearchComplete, think_tool]
supervisor_model = init_chat_model(model="anthropic:claude-sonnet-4-6")
supervisor_model_with_tools = supervisor_model.bind_tools(supervisor_tools)

# System constants
# Maximum number of tool call iterations for individual researcher agents
# This prevents infinite loops and controls research depth per topic
max_researcher_iterations = 6 # Calls to think_tool + ConductResearch

# Maximum number of concurrent research agents the supervisor can launch
# This is passed to the lead_researcher_prompt to limit parallel research tasks
max_concurrent_researchers = 3

# ===== SUPERVISOR NODES =====

async def supervisor(state: SupervisorState) -> Command[Literal["supervisor_tools"]]:
    """Coordinate research activities.
    
    Analyzes the research brief and current progress to decide:
    - What research topics need investigation
    - Whether to conduct parallel research
    - When research is complete
    
    Args:
        state: Current supervisor state with messages and research progress
        
    Returns:
        Command to proceed to supervisor_tools node with updated state
    """
    supervisor_messages = state.get("supervisor_messages", [])
    
    # Prepare system message with current date and constraints
    system_message = lead_researcher_prompt.format(
        date=get_today_str(), 
        max_concurrent_research_units=max_concurrent_researchers,
        max_researcher_iterations=max_researcher_iterations
    )
    messages = [SystemMessage(content=system_message)] + supervisor_messages
    
    # Make decision about next research steps
    response = await supervisor_model_with_tools.ainvoke(messages)
    
    return Command(
        goto="supervisor_tools",
        update={
            "supervisor_messages": [response],
            "research_iterations": state.get("research_iterations", 0) + 1
        }
    )

async def supervisor_tools(state: SupervisorState) -> Command[Literal["supervisor", "__end__"]]:
    """Execute supervisor decisions - either conduct research or end the process.
    
    Handles:
    - Executing think_tool calls for strategic reflection
    - Launching parallel research agents for different topics
    - Aggregating research results
    - Determining when research is complete
    
    Args:
        state: Current supervisor state with messages and iteration count
        
    Returns:
        Command to continue supervision, end process, or handle errors
    """
    supervisor_messages = state.get("supervisor_messages", [])
    research_iterations = state.get("research_iterations", 0)
    most_recent_message = supervisor_messages[-1]
    
    # Initialize variables for single return pattern
    tool_messages = []
    all_raw_notes = []
    next_step = "supervisor"  # Default next step
    should_end = False
    
    # Check exit criteria first
    exceeded_iterations = research_iterations >= max_researcher_iterations
    no_tool_calls = not most_recent_message.tool_calls
    research_complete = any(
        tool_call["name"] == "ResearchComplete" 
        for tool_call in most_recent_message.tool_calls
    )
    
    if exceeded_iterations or no_tool_calls or research_complete:
        should_end = True
        next_step = END
    
    else:
        # Execute ALL tool calls before deciding next step
        try:
            # Separate think_tool calls from ConductResearch calls
            think_tool_calls = [
                tool_call for tool_call in most_recent_message.tool_calls 
                if tool_call["name"] == "think_tool"
            ]
            
            conduct_research_calls = [
                tool_call for tool_call in most_recent_message.tool_calls 
                if tool_call["name"] == "ConductResearch"
            ]

            # Handle think_tool calls (synchronous)
            for tool_call in think_tool_calls:
                observation = think_tool.invoke(tool_call["args"])
                tool_messages.append(
                    ToolMessage(
                        content=observation,
                        name=tool_call["name"],
                        tool_call_id=tool_call["id"]
                    )
                )

            # Handle ConductResearch calls (asynchronous)
            if conduct_research_calls:
                # Launch parallel research agents
                coros = [
                    researcher_agent.ainvoke({
                        "researcher_messages": [
                            HumanMessage(content=tool_call["args"]["research_topic"])
                        ],
                        "research_topic": tool_call["args"]["research_topic"]
                    }) 
                    for tool_call in conduct_research_calls
                ]

                # Wait for all research to complete
                tool_results = await asyncio.gather(*coros)

                # Format research results as tool messages
                # Each sub-agent returns compressed research findings in result["compressed_research"]
                # We write this compressed research as the content of a ToolMessage, which allows
                # the supervisor to later retrieve these findings via get_notes_from_tool_calls()
                research_tool_messages = [
                    ToolMessage(
                        content=result.get("compressed_research", "Error synthesizing research report"),
                        name=tool_call["name"],
                        tool_call_id=tool_call["id"]
                    ) for result, tool_call in zip(tool_results, conduct_research_calls)
                ]
                
                tool_messages.extend(research_tool_messages)

                # Aggregate raw notes from all research
                all_raw_notes = [
                    "\n".join(result.get("raw_notes", [])) 
                    for result in tool_results
                ]
                
        except Exception as e:
            print(f"Error in supervisor tools: {e}")
            should_end = True
            next_step = END
    
    # Single return point with appropriate state updates
    if should_end:
        return Command(
            goto=next_step,
            update={
                "notes": get_notes_from_tool_calls(supervisor_messages),
                "research_brief": state.get("research_brief", "")
            }
        )
    else:
        return Command(
            goto=next_step,
            update={
                "supervisor_messages": tool_messages,
                "raw_notes": all_raw_notes
            }
        )

# ===== GRAPH CONSTRUCTION =====

# Build supervisor graph
supervisor_builder = StateGraph(SupervisorState)
supervisor_builder.add_node("supervisor", supervisor)
supervisor_builder.add_node("supervisor_tools", supervisor_tools)
supervisor_builder.add_edge(START, "supervisor")
supervisor_agent = supervisor_builder.compile()
```

```python
from IPython.display import Image, display
from deep_research_from_scratch.multi_agent_supervisor import supervisor_agent

# Show the agent
display(Image(supervisor_agent.get_graph(xray=True).draw_mermaid_png()))
```

```python
# Run the multi-agent supervisor agent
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

result = await supervisor_agent.ainvoke({"supervisor_messages": [HumanMessage(content=f"{research_brief}.")]})
format_messages(result['supervisor_messages'])
```

```python
# Example messages with think_tool calls and tool messages for evaluation
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

should_parallelize = [
    HumanMessage(content="Compare OpenAI vs Gemini deep research."),
    AIMessage(content="I need to analyze this request to determine if can should be parallelized.", tool_calls=[
        {
            "name": "think_tool",
            "args": {"reflection": "This is a comparison task involving two distinct AI products: OpenAI v Gemini Deep Research."},
            "id": "call_think_1"
        }
    ]),
    ToolMessage(content="Analysis complete: This is a comparison task involving two distinct AI products: OpenAI v Gemini Deep Research.", tool_call_id="call_think_1", name="think_tool")
]

should_not_parallelize = [
    HumanMessage(content="What are the top three Chinese restaurants in Chelsea, Manhattan"),
    AIMessage(content="Let me think about whether this task requires parallelization.", tool_calls=[
        {
            "name": "think_tool", 
            "args": {"reflection": "This is a ranking/listing task for restaurants in a specific geographic area (Chelsea, Manhattan)."},
            "id": "call_think_2"
        }
    ]),
    ToolMessage(content="Analysis complete: This is a ranking/listing task for restaurants in a specific geographic area (Chelsea, Manhattan).", tool_call_id="call_think_2", name="think_tool")
]
```

```python
import os
from langsmith import Client

# Initialize client 
langsmith_client = Client(api_key=os.getenv("LANGSMITH_API_KEY"))

# Create the dataset
dataset_name = "deep_research_supervisor_parallelism"
if not langsmith_client.has_dataset(dataset_name=dataset_name):

    dataset = langsmith_client.create_dataset(
        dataset_name=dataset_name,
        description="A dataset that evaluates whether a supervisor can accurately decide when to parallelize research.",
    )

    langsmith_client.create_examples(
        dataset_id=dataset.id,
        examples=[
            {
                "inputs": {"supervisor_messages": should_parallelize},
                "outputs": {"num_expected_threads": 2},
            },
            {
                "inputs": {"supervisor_messages": should_not_parallelize},
                "outputs": {"num_expected_threads": 1},
            },
        ],
    )
```

```python
import uuid

def evaluate_parallelism(outputs: dict, reference_outputs:dict):
    tool_calls = outputs["output"].update["supervisor_messages"][-1].tool_calls
    return {
        "key": "correct_next_step",
        "score": len(tool_calls) == reference_outputs["num_expected_threads"]
    }

async def target_func(inputs: dict):
    config = {"configurable": {"thread_id": uuid.uuid4()}}
    return await supervisor_agent.nodes["supervisor"].ainvoke(inputs, config=config)

await langsmith_client.aevaluate(
    target_func,
    data=dataset_name,
    evaluators=[evaluate_parallelism],
    experiment_prefix="Supervisor Parallelism",
)
```

## Código fuente del repositorio

<details>
<summary><code>src/deep_research_from_scratch/state_multi_agent_supervisor.py</code></summary>

**`src/deep_research_from_scratch/state_multi_agent_supervisor.py`**

```python

"""
State Definitions for Multi-Agent Research Supervisor

This module defines the state objects and tools used for the multi-agent
research supervisor workflow, including coordination state and research tools.
"""

import operator
from typing_extensions import Annotated, TypedDict, Sequence

from langchain_core.messages import BaseMessage
from langchain_core.tools import tool
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field

class SupervisorState(TypedDict):
    """
    State for the multi-agent research supervisor.

    Manages coordination between supervisor and research agents, tracking
    research progress and accumulating findings from multiple sub-agents.
    """

    # Messages exchanged with supervisor for coordination and decision-making
    supervisor_messages: Annotated[Sequence[BaseMessage], add_messages]
    # Detailed research brief that guides the overall research direction
    research_brief: str
    # Processed and structured notes ready for final report generation
    notes: Annotated[list[str], operator.add] = []
    # Counter tracking the number of research iterations performed
    research_iterations: int = 0
    # Raw unprocessed research notes collected from sub-agent research
    raw_notes: Annotated[list[str], operator.add] = []

@tool
class ConductResearch(BaseModel):
    """Tool for delegating a research task to a specialized sub-agent."""
    research_topic: str = Field(
        description="The topic to research. Should be a single topic, and should be described in high detail (at least a paragraph).",
    )

@tool
class ResearchComplete(BaseModel):
    """Tool for indicating that the research process is complete."""
    pass
```

</details>

<details>
<summary><code>src/deep_research_from_scratch/multi_agent_supervisor.py</code></summary>

**`src/deep_research_from_scratch/multi_agent_supervisor.py`**

```python

"""Multi-agent supervisor for coordinating research across multiple specialized agents.

This module implements a supervisor pattern where:
1. A supervisor agent coordinates research activities and delegates tasks
2. Multiple researcher agents work on specific sub-topics independently
3. Results are aggregated and compressed for final reporting

The supervisor uses parallel research execution to improve efficiency while
maintaining isolated context windows for each research topic.
"""

import asyncio

from typing_extensions import Literal

from langchain.chat_models import init_chat_model
from langchain_core.messages import (
    HumanMessage, 
    BaseMessage, 
    SystemMessage, 
    ToolMessage,
    filter_messages
)
from langgraph.graph import StateGraph, START, END
from langgraph.types import Command

from deep_research_from_scratch.prompts import lead_researcher_prompt
from deep_research_from_scratch.research_agent import researcher_agent
from deep_research_from_scratch.state_multi_agent_supervisor import (
    SupervisorState, 
    ConductResearch, 
    ResearchComplete
)
from deep_research_from_scratch.utils import get_today_str, think_tool

def get_notes_from_tool_calls(messages: list[BaseMessage]) -> list[str]:
    """Extract research notes from ToolMessage objects in supervisor message history.

    This function retrieves the compressed research findings that sub-agents
    return as ToolMessage content. When the supervisor delegates research to
    sub-agents via ConductResearch tool calls, each sub-agent returns its
    compressed findings as the content of a ToolMessage. This function
    extracts all such ToolMessage content to compile the final research notes.

    Args:
        messages: List of messages from supervisor's conversation history

    Returns:
        List of research note strings extracted from ToolMessage objects
    """
    return [tool_msg.content for tool_msg in filter_messages(messages, include_types="tool")]

# Ensure async compatibility for Jupyter environments
try:
    import nest_asyncio
    # Only apply if running in Jupyter/IPython environment
    try:
        from IPython import get_ipython
        if get_ipython() is not None:
            nest_asyncio.apply()
    except ImportError:
        pass  # Not in Jupyter, no need for nest_asyncio
except ImportError:
    pass  # nest_asyncio not available, proceed without it


# ===== CONFIGURATION =====

supervisor_tools = [ConductResearch, ResearchComplete, think_tool]
supervisor_model = init_chat_model(model="anthropic:claude-sonnet-4-6")
supervisor_model_with_tools = supervisor_model.bind_tools(supervisor_tools)

# System constants
# Maximum number of tool call iterations for individual researcher agents
# This prevents infinite loops and controls research depth per topic
max_researcher_iterations = 6 # Calls to think_tool + ConductResearch

# Maximum number of concurrent research agents the supervisor can launch
# This is passed to the lead_researcher_prompt to limit parallel research tasks
max_concurrent_researchers = 3

# ===== SUPERVISOR NODES =====

async def supervisor(state: SupervisorState) -> Command[Literal["supervisor_tools"]]:
    """Coordinate research activities.

    Analyzes the research brief and current progress to decide:
    - What research topics need investigation
    - Whether to conduct parallel research
    - When research is complete

    Args:
        state: Current supervisor state with messages and research progress

    Returns:
        Command to proceed to supervisor_tools node with updated state
    """
    supervisor_messages = state.get("supervisor_messages", [])

    # Prepare system message with current date and constraints
    system_message = lead_researcher_prompt.format(
        date=get_today_str(), 
        max_concurrent_research_units=max_concurrent_researchers,
        max_researcher_iterations=max_researcher_iterations
    )
    messages = [SystemMessage(content=system_message)] + supervisor_messages

    # Make decision about next research steps
    response = await supervisor_model_with_tools.ainvoke(messages)

    return Command(
        goto="supervisor_tools",
        update={
            "supervisor_messages": [response],
            "research_iterations": state.get("research_iterations", 0) + 1
        }
    )

async def supervisor_tools(state: SupervisorState) -> Command[Literal["supervisor", "__end__"]]:
    """Execute supervisor decisions - either conduct research or end the process.

    Handles:
    - Executing think_tool calls for strategic reflection
    - Launching parallel research agents for different topics
    - Aggregating research results
    - Determining when research is complete

    Args:
        state: Current supervisor state with messages and iteration count

    Returns:
        Command to continue supervision, end process, or handle errors
    """
    supervisor_messages = state.get("supervisor_messages", [])
    research_iterations = state.get("research_iterations", 0)
    most_recent_message = supervisor_messages[-1]

    # Initialize variables for single return pattern
    tool_messages = []
    all_raw_notes = []
    next_step = "supervisor"  # Default next step
    should_end = False

    # Check exit criteria first
    exceeded_iterations = research_iterations >= max_researcher_iterations
    no_tool_calls = not most_recent_message.tool_calls
    research_complete = any(
        tool_call["name"] == "ResearchComplete" 
        for tool_call in most_recent_message.tool_calls
    )

    if exceeded_iterations or no_tool_calls or research_complete:
        should_end = True
        next_step = END

    else:
        # Execute ALL tool calls before deciding next step
        try:
            # Separate think_tool calls from ConductResearch calls
            think_tool_calls = [
                tool_call for tool_call in most_recent_message.tool_calls 
                if tool_call["name"] == "think_tool"
            ]

            conduct_research_calls = [
                tool_call for tool_call in most_recent_message.tool_calls 
                if tool_call["name"] == "ConductResearch"
            ]

            # Handle think_tool calls (synchronous)
            for tool_call in think_tool_calls:
                observation = think_tool.invoke(tool_call["args"])
                tool_messages.append(
                    ToolMessage(
                        content=observation,
                        name=tool_call["name"],
                        tool_call_id=tool_call["id"]
                    )
                )

            # Handle ConductResearch calls (asynchronous)
            if conduct_research_calls:
                # Launch parallel research agents
                coros = [
                    researcher_agent.ainvoke({
                        "researcher_messages": [
                            HumanMessage(content=tool_call["args"]["research_topic"])
                        ],
                        "research_topic": tool_call["args"]["research_topic"]
                    }) 
                    for tool_call in conduct_research_calls
                ]

                # Wait for all research to complete
                tool_results = await asyncio.gather(*coros)

                # Format research results as tool messages
                # Each sub-agent returns compressed research findings in result["compressed_research"]
                # We write this compressed research as the content of a ToolMessage, which allows
                # the supervisor to later retrieve these findings via get_notes_from_tool_calls()
                research_tool_messages = [
                    ToolMessage(
                        content=result.get("compressed_research", "Error synthesizing research report"),
                        name=tool_call["name"],
                        tool_call_id=tool_call["id"]
                    ) for result, tool_call in zip(tool_results, conduct_research_calls)
                ]

                tool_messages.extend(research_tool_messages)

                # Aggregate raw notes from all research
                all_raw_notes = [
                    "\n".join(result.get("raw_notes", [])) 
                    for result in tool_results
                ]

        except Exception as e:
            print(f"Error in supervisor tools: {e}")
            should_end = True
            next_step = END

    # Single return point with appropriate state updates
    if should_end:
        return Command(
            goto=next_step,
            update={
                "notes": get_notes_from_tool_calls(supervisor_messages),
                "research_brief": state.get("research_brief", "")
            }
        )
    else:
        return Command(
            goto=next_step,
            update={
                "supervisor_messages": tool_messages,
                "raw_notes": all_raw_notes
            }
        )

# ===== GRAPH CONSTRUCTION =====

# Build supervisor graph
supervisor_builder = StateGraph(SupervisorState)
supervisor_builder.add_node("supervisor", supervisor)
supervisor_builder.add_node("supervisor_tools", supervisor_tools)
supervisor_builder.add_edge(START, "supervisor")
supervisor_agent = supervisor_builder.compile()
```

</details>

## Transcripción del vídeo

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático.

**Lance:** Hemos construido el scoping, nuestro agente de investigación individual y hemos mostrado cómo usarlo con MCP. Ahora llega la adición clave: un supervisor de investigación. Primero, ¿por qué construir un sistema multiagente? Merece reflexión cuidadosa: los sistemas multiagente añaden complejidad y pueden costar más tokens, así que debe haber una buena razón. Una de las principales que hemos encontrado es que, si le das a un solo agente varios subtemas claros que comparar, fuerzas la investigación de todos ellos en la ventana de contexto de un único LLM, y hay numerosos modos de fallo a medida que ese contexto crece. Dejo un enlace que muestra varios, incluido el *context clash* (conflicto de contexto): los LLM pueden confundirse si la ventana contiene información sobre temas distintos que pueden entrar en conflicto. Así que la motivación e intuición reales de un sistema multiagente es delegar la investigación de subtemas específicos en agentes individuales con **ventanas de contexto aisladas**. Ese es el punto principal, y también el que destacó Anthropic en sus entradas de blog sobre cómo construyeron su sistema multiagente de investigación, que te animo a leer. La idea clave es el **aislamiento de contexto**: los temas de investigación claramente separables se delegan en ventanas de contexto distintas.

Este es un esquema: un supervisor de investigación llama a distintos subagentes con un tema concreto; esos subagentes investigan cosas independientes en ventanas de contexto independientes y en paralelo; los hallazgos vuelven al supervisor, que decide qué hacer a continuación.

Igual que con el agente individual, el prompting del supervisor es crítico. En particular, pensar como el agente: la clave es decidir cómo delegar. Considera la pregunta y cómo delegar si es posible: ¿hay varias direcciones independientes que se puedan explorar simultáneamente? Damos heurísticas concretas; en particular, limito el sistema a tres llamadas a `ConductResearch`, la herramienta para delegar investigación en un número de subagentes; es decir, el supervisor solo puede hacerlo tres veces. Es un ejemplo y puedes ajustarlo, pero he visto que hay que tener cuidado con el uso de tokens. Pedimos al supervisor que muestre su razonamiento y damos reglas de escalado: cuándo usar un único agente y cuándo varios. Queremos multiagente cuando hay subtemas claros, distintos y sin solapamiento. Todo esto está en `lead_researcher_prompt`, con límites duros y reglas de escalado. Un punto general: es importante **sesgar el sistema hacia un único agente**. La delegación multiagente cuesta tokens extra y queremos restringirla a casos en que esté muy claro que el tema debe investigarse en paralelo, como una comparación (investigadores profundos de OpenAI frente a Anthropic, por ejemplo). Este es el arte de hacer prompting a un sistema multiagente —cuándo crear varios agentes y cuándo basta uno— y probablemente la parte más delicada; hay que pensarla con mucho cuidado.

Definimos el estado del supervisor, muy parecido al anterior: una lista de mensajes; el brief, pasado por la fase de scoping; `notes`, que captura la investigación comprimida hecha por cualquier subagente; `raw_notes`, la investigación en bruto recogida de los subagentes; y `research_iterations`, que indica cuántas rondas de llamadas a herramientas se han realizado. Definimos dos herramientas: `ConductResearch`, para delegar investigación en un subagente, y `ResearchComplete`, para indicar que el proceso de investigación ha terminado. Recuerda que en el prompt decimos al supervisor que puede lanzar varias llamadas a `ConductResearch` en paralelo si quiere delegar en varios subagentes: usará llamadas a herramientas en paralelo para crear los subagentes, con un tope dado por `max_concurrent_research_units`.

Ahora el supervisor multiagente. Ya definimos las herramientas. La intuición clave: cuando el supervisor llama a `ConductResearch`, simplemente llamamos a nuestro agente de investigación **como una herramienta**: le pasamos un tema, el agente hace todo su trabajo y devuelve `compressed_research` como mensaje de herramienta al supervisor. Eso es todo: una forma muy simple de orquestar un sistema multiagente, tratar a los subagentes como una herramienta.

Si miramos el código: definimos el nodo `supervisor`, que llama al modelo, devuelve el mensaje de salida, actualiza el estado e incrementa las iteraciones de investigación. `supervisor_tools` es donde delegamos en los subagentes. Primero comprueba si se cumple algún criterio de salida: que se llame a `ResearchComplete`, que no haya ninguna llamada a herramienta, o que se haya superado el máximo de iteraciones; si alguno se cumple, el siguiente paso es el nodo final. Si no, ejecuta las herramientas, separando `think_tool` de `ConductResearch`: toma las llamadas de pensar y las de investigación, itera por las de pensar, invoca la herramienta y añade a la lista un mensaje de herramienta con la observación (la reflexión). Si hay una llamada a `conduct_research`, aquí lanzamos cualquier número de subagentes en paralelo: por eso usamos `asyncio`, y aquí montamos las corrutinas a paralelizar. Obtenemos los resultados, y esto es muy importante: de cada subagente, recuerda que nuestro objeto de estado tiene la clave `compressed_research` con la investigación que el agente comprimió a lo largo de su trayectoria. Tomamos esa clave del estado y ese es nuestro mensaje de herramienta: así se comunica el subagente con el supervisor, mediante `compressed_research` escrito en un mensaje de herramienta. Una forma muy simple de comunicar subagente y supervisor. También obtenemos las notas en bruto de cada subagente. Tras ejecutar todas las llamadas, devolvemos. Si decidimos terminar —la investigación está completa— vamos a END, y escribimos en la clave `notes` todos los mensajes de herramienta de `supervisor_messages`, con una pequeña función auxiliar que los obtiene de la lista de mensajes. En otro caso, volvemos al supervisor y le pasamos los mensajes de herramienta ejecutados y todas las notas en bruto.

Compilamos el grafo y lo visualizamos: el supervisor llama a herramientas. El agente de investigación es básicamente un subgrafo que llamamos como herramienta: es el bucle `llm_call` / `tool_node` anterior que se ejecutaba dentro de cada agente, y `compress_research` lo devuelve como mensaje de herramienta al supervisor. El supervisor reflexiona sobre ello y puede llamar iterativamente a esta herramienta de investigación hasta el máximo de iteraciones que especifiquemos. Cuando el bucle termina, acabamos y pasamos a la fase final de escritura, de la que hablaremos a continuación.

Lo probamos: tomamos un brief, lo pasamos como mensaje. Instruimos al supervisor a pensar primero —una especie de paso de planificación—. Formatea bien su enfoque y, en este caso, llama a `ConductResearch` una vez con un tema; eso crea un único subagente que investiga ese tema. Y este es el punto clave: el mensaje de herramienta que sale es esa investigación comprimida que hizo nuestro agente, con todos estos resultados. El supervisor lo recibe, lo piensa, dice «excelente, tengo hallazgos completos» y sale; terminamos la investigación.

El multiagente ofrece una buena oportunidad de evaluación: podemos evaluar si el supervisor paraleliza adecuadamente o no. Un caso en que esperaríamos paralelización: una comparación clara, por ejemplo OpenAI frente a Gemini. Podemos simular la entrada y la reflexión de `think_tool` y dejar que el supervisor decida si paraleliza. Igualmente, un caso de búsqueda más abierta —los mejores restaurantes chinos de Chelsea— donde la paralelización no es tan obvia, porque el tema no se segmenta fácilmente en subtemas según nuestro prompt. Creamos un dataset y lanzamos la evaluación. El dataset contiene las listas de mensajes y el número esperado de subinvestigaciones (hilos) creadas en cada caso. Como con el agente individual, nuestra función de evaluación es una prueba simple: miramos el número de llamadas a herramientas frente a la salida de referencia. Vemos los resultados en LangSmith —entradas, salidas de referencia y la determinación del evaluador— que confirman el número correcto de siguientes pasos. Algo bueno: podemos abrir la traza expandida y ver el nodo LLM dentro de nuestro supervisor, que llama a la herramienta `ConductResearch` y reparte perfectamente la investigación entre los dos subtemas con llamadas a herramientas en paralelo, sembrando un subagente en cada tema. Es exactamente lo que esperamos. Así vemos de nuevo lo útil que es la evaluación para probar de forma aislada si nuestro supervisor reparte las tareas correctamente.

</details>

---

## Checklist

- [ ] Motivo: aislamiento de contexto (evitar *context clash* al meter varios subtemas en una sola ventana).
- [ ] Los subagentes se llaman **como herramienta** (`ConductResearch`); `ResearchComplete` marca el final.
- [ ] Paralelismo con `asyncio.gather`, tope `max_concurrent_research_units` y máximo de iteraciones.
- [ ] Comunicación subagente→supervisor: `compressed_research` en un mensaje de herramienta.


## Siguiente

Módulo 6 · Sistema multiagente completo.

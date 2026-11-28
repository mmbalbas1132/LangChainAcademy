# Módulo 3 · Agente de investigación

> **Curso:** Project: Deep Research with LangGraph (LangChain Academy)
> **Fuentes:** vídeo del módulo, transcripciones oficiales (`Course-Transcripts.txt`), texto "Getting Set Up" y repositorio `langchain-ai/deep_research_from_scratch`. Página: https://academy.langchain.com/courses/take/deep-research-with-langgraph
> **Nota de fidelidad:** el código es el del repositorio, **sin modificar**. Los resúmenes salen del vídeo y del código; las transcripciones están traducidas. Los vídeos de introducción de cada módulo no tienen transcripción en el archivo oficial y no se resumen aquí.

## Introducción

Un LLM con herramientas de búsqueda en bucle, más compresión final de la investigación; trucos de prompting, ingeniería de contexto y evaluación de «continuar o parar».

**Lección:** Research Agent (vídeo) + notebook del repo.

**Ideas clave**
- Arquitectura simple (LLM + herramientas en bucle) pero el prompting es delicado: tendencia a llamadas excesivas (*spin out*).
- Trucos: pensar como el agente, heurísticas y presupuestos concretos (2–3 búsquedas simples, máx. 5), herramienta `think_tool`.
- Herramienta Tavily con `@tool(parse_docstring=True)` y `InjectedToolArg` para lo que no debe generar el LLM.
- Ingeniería de contexto: resumir páginas dentro de la herramienta y comprimir la investigación al final (`compressed_research`, `raw_notes`).
- Evaluación de un solo paso con listas de mensajes simuladas (continuar vs parar).

**API / elementos que aparecen**
- `tavily_search`, `think_tool`
- nodos `llm_call`, `tool_node`, `compress_research`; arista `should_continue`

## Código del notebook (`notebooks/2_research_agent.ipynb`)

```python
# Load environment variables and set up auto-reload
from dotenv import load_dotenv
load_dotenv()

%load_ext autoreload
%autoreload 2
```

```python
from utils import show_prompt
from deep_research_from_scratch.prompts import research_agent_prompt
show_prompt(research_agent_prompt, "Research Agent Instructions")
```

```python
%%writefile ../src/deep_research_from_scratch/state_research.py

"""
State Definitions and Pydantic Schemas for Research Agent

This module defines the state objects and structured schemas used for
the research agent workflow, including researcher state management and output schemas.
"""

import operator
from typing_extensions import TypedDict, Annotated, List, Sequence
from pydantic import BaseModel, Field
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

# ===== STATE DEFINITIONS =====

class ResearcherState(TypedDict):
    """
    State for the research agent containing message history and research metadata.
    
    This state tracks the researcher's conversation, iteration count for limiting
    tool calls, the research topic being investigated, compressed findings,
    and raw research notes for detailed analysis.
    """
    researcher_messages: Annotated[Sequence[BaseMessage], add_messages]
    tool_call_iterations: int
    research_topic: str
    compressed_research: str
    raw_notes: Annotated[List[str], operator.add]

class ResearcherOutputState(TypedDict):
    """
    Output state for the research agent containing final research results.
    
    This represents the final output of the research process with compressed
    research findings and all raw notes from the research process.
    """
    compressed_research: str
    raw_notes: Annotated[List[str], operator.add]
    researcher_messages: Annotated[Sequence[BaseMessage], add_messages]

# ===== STRUCTURED OUTPUT SCHEMAS =====

class ClarifyWithUser(BaseModel):
    """Schema for user clarification decisions during scoping phase."""
    need_clarification: bool = Field(
        description="Whether the user needs to be asked a clarifying question.",
    )
    question: str = Field(
        description="A question to ask the user to clarify the report scope",
    )
    verification: str = Field(
        description="Verify message that we will start research after the user has provided the necessary information.",
    )

class ResearchQuestion(BaseModel):
    """Schema for research brief generation."""
    research_brief: str = Field(
        description="A research question that will be used to guide the research.",
    )

class Summary(BaseModel):
    """Schema for webpage content summarization."""
    summary: str = Field(description="Concise summary of the webpage content")
    key_excerpts: str = Field(description="Important quotes and excerpts from the content")
```

```python
%%writefile ../src/deep_research_from_scratch/utils.py

"""Research Utilities and Tools.

This module provides search and content processing utilities for the research agent,
including web search capabilities and content summarization tools.
"""

from pathlib import Path
from datetime import datetime
from typing_extensions import Annotated, List, Literal

from langchain.chat_models import init_chat_model 
from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool, InjectedToolArg
from tavily import TavilyClient

from deep_research_from_scratch.state_research import Summary
from deep_research_from_scratch.prompts import summarize_webpage_prompt

# ===== UTILITY FUNCTIONS =====

def get_today_str() -> str:
    """Get current date in a human-readable format."""
    return datetime.now().strftime("%a %b %-d, %Y")

def get_current_dir() -> Path:
    """Get the current directory of the module.

    This function is compatible with Jupyter notebooks and regular Python scripts.

    Returns:
        Path object representing the current directory
    """
    try:
        return Path(__file__).resolve().parent
    except NameError:  # __file__ is not defined
        return Path.cwd()

# ===== CONFIGURATION =====

summarization_model = init_chat_model(model="openai:gpt-4.1-mini")
tavily_client = TavilyClient()

# ===== SEARCH FUNCTIONS =====

def tavily_search_multiple(
    search_queries: List[str], 
    max_results: int = 3, 
    topic: Literal["general", "news", "finance"] = "general", 
    include_raw_content: bool = True, 
) -> List[dict]:
    """Perform search using Tavily API for multiple queries.

    Args:
        search_queries: List of search queries to execute
        max_results: Maximum number of results per query
        topic: Topic filter for search results
        include_raw_content: Whether to include raw webpage content

    Returns:
        List of search result dictionaries
    """
    
    # Execute searches sequentially. Note: yon can use AsyncTavilyClient to parallelize this step.
    search_docs = []
    for query in search_queries:
        result = tavily_client.search(
            query,
            max_results=max_results,
            include_raw_content=include_raw_content,
            topic=topic
        )
        search_docs.append(result)

    return search_docs

def summarize_webpage_content(webpage_content: str) -> str:
    """Summarize webpage content using the configured summarization model.
    
    Args:
        webpage_content: Raw webpage content to summarize
        
    Returns:
        Formatted summary with key excerpts
    """
    try:
        # Set up structured output model for summarization
        structured_model = summarization_model.with_structured_output(Summary)
        
        # Generate summary
        summary = structured_model.invoke([
            HumanMessage(content=summarize_webpage_prompt.format(
                webpage_content=webpage_content, 
                date=get_today_str()
            ))
        ])
        
        # Format summary with clear structure
        formatted_summary = (
            f"<summary>\n{summary.summary}\n</summary>\n\n"
            f"<key_excerpts>\n{summary.key_excerpts}\n</key_excerpts>"
        )
        
        return formatted_summary
        
    except Exception as e:
        print(f"Failed to summarize webpage: {str(e)}")
        return webpage_content[:1000] + "..." if len(webpage_content) > 1000 else webpage_content

def deduplicate_search_results(search_results: List[dict]) -> dict:
    """Deduplicate search results by URL to avoid processing duplicate content.
    
    Args:
        search_results: List of search result dictionaries
        
    Returns:
        Dictionary mapping URLs to unique results
    """
    unique_results = {}
    
    for response in search_results:
        for result in response['results']:
            url = result['url']
            if url not in unique_results:
                unique_results[url] = result
    
    return unique_results

def process_search_results(unique_results: dict) -> dict:
    """Process search results by summarizing content where available.
    
    Args:
        unique_results: Dictionary of unique search results
        
    Returns:
        Dictionary of processed results with summaries
    """
    summarized_results = {}
    
    for url, result in unique_results.items():
        # Use existing content if no raw content for summarization
        if not result.get("raw_content"):
            content = result['content']
        else:
            # Summarize raw content for better processing
            content = summarize_webpage_content(result['raw_content'])
        
        summarized_results[url] = {
            'title': result['title'],
            'content': content
        }
    
    return summarized_results

def format_search_output(summarized_results: dict) -> str:
    """Format search results into a well-structured string output.
    
    Args:
        summarized_results: Dictionary of processed search results
        
    Returns:
        Formatted string of search results with clear source separation
    """
    if not summarized_results:
        return "No valid search results found. Please try different search queries or use a different search API."
    
    formatted_output = "Search results: \n\n"
    
    for i, (url, result) in enumerate(summarized_results.items(), 1):
        formatted_output += f"\n\n--- SOURCE {i}: {result['title']} ---\n"
        formatted_output += f"URL: {url}\n\n"
        formatted_output += f"SUMMARY:\n{result['content']}\n\n"
        formatted_output += "-" * 80 + "\n"
    
    return formatted_output

# ===== RESEARCH TOOLS =====

@tool(parse_docstring=True)
def tavily_search(
    query: str,
    max_results: Annotated[int, InjectedToolArg] = 3,
    topic: Annotated[Literal["general", "news", "finance"], InjectedToolArg] = "general",
) -> str:
    """Fetch results from Tavily search API with content summarization.

    Args:
        query: A single search query to execute
        max_results: Maximum number of results to return
        topic: Topic to filter results by ('general', 'news', 'finance')

    Returns:
        Formatted string of search results with summaries
    """
    # Execute search for single query
    search_results = tavily_search_multiple(
        [query],  # Convert single query to list for the internal function
        max_results=max_results,
        topic=topic,
        include_raw_content=True,
    )

    # Deduplicate results by URL to avoid processing duplicate content
    unique_results = deduplicate_search_results(search_results)

    # Process results with summarization
    summarized_results = process_search_results(unique_results)

    # Format output for consumption
    return format_search_output(summarized_results)

@tool(parse_docstring=True)
def think_tool(reflection: str) -> str:
    """Tool for strategic reflection on research progress and decision-making.
    
    Use this tool after each search to analyze results and plan next steps systematically.
    This creates a deliberate pause in the research workflow for quality decision-making.
    
    When to use:
    - After receiving search results: What key information did I find?
    - Before deciding next steps: Do I have enough to answer comprehensively?
    - When assessing research gaps: What specific information am I still missing?
    - Before concluding research: Can I provide a complete answer now?
    
    Reflection should address:
    1. Analysis of current findings - What concrete information have I gathered?
    2. Gap assessment - What crucial information is still missing?
    3. Quality evaluation - Do I have sufficient evidence/examples for a good answer?
    4. Strategic decision - Should I continue searching or provide my answer?
    
    Args:
        reflection: Your detailed reflection on research progress, findings, gaps, and next steps
        
    Returns:
        Confirmation that reflection was recorded for decision-making
    """
    return f"Reflection recorded: {reflection}"
```

```python
%%writefile ../src/deep_research_from_scratch/research_agent.py

"""Research Agent Implementation.

This module implements a research agent that can perform iterative web searches
and synthesis to answer complex research questions.
"""

from pydantic import BaseModel, Field
from typing_extensions import Literal

from langgraph.graph import StateGraph, START, END
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage, filter_messages
from langchain.chat_models import init_chat_model

from deep_research_from_scratch.state_research import ResearcherState, ResearcherOutputState
from deep_research_from_scratch.utils import tavily_search, get_today_str, think_tool
from deep_research_from_scratch.prompts import research_agent_prompt, compress_research_system_prompt, compress_research_human_message

# ===== CONFIGURATION =====

# Set up tools and model binding
tools = [tavily_search, think_tool]
tools_by_name = {tool.name: tool for tool in tools}

# Initialize models
model = init_chat_model(model="anthropic:claude-sonnet-4-6")
model_with_tools = model.bind_tools(tools)
summarization_model = init_chat_model(model="openai:gpt-4.1-mini")
compress_model = init_chat_model(model="openai:gpt-4.1", max_tokens=32000) # model="anthropic:claude-sonnet-4-6", max_tokens=64000

# ===== AGENT NODES =====

def llm_call(state: ResearcherState):
    """Analyze current state and decide on next actions.
    
    The model analyzes the current conversation state and decides whether to:
    1. Call search tools to gather more information
    2. Provide a final answer based on gathered information
    
    Returns updated state with the model's response.
    """
    return {
        "researcher_messages": [
            model_with_tools.invoke(
                [SystemMessage(content=research_agent_prompt)] + state["researcher_messages"]
            )
        ]
    }

def tool_node(state: ResearcherState):
    """Execute all tool calls from the previous LLM response.
    
    Executes all tool calls from the previous LLM responses.
    Returns updated state with tool execution results.
    """
    tool_calls = state["researcher_messages"][-1].tool_calls
 
    # Execute all tool calls
    observations = []
    for tool_call in tool_calls:
        tool = tools_by_name[tool_call["name"]]
        observations.append(tool.invoke(tool_call["args"]))
            
    # Create tool message outputs
    tool_outputs = [
        ToolMessage(
            content=observation,
            name=tool_call["name"],
            tool_call_id=tool_call["id"]
        ) for observation, tool_call in zip(observations, tool_calls)
    ]
    
    return {"researcher_messages": tool_outputs}

def compress_research(state: ResearcherState) -> dict:
    """Compress research findings into a concise summary.
    
    Takes all the research messages and tool outputs and creates
    a compressed summary suitable for the supervisor's decision-making.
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
    """Determine whether to continue research or provide final answer.
    
    Determines whether the agent should continue the research loop or provide
    a final answer based on whether the LLM made tool calls.
    
    Returns:
        "tool_node": Continue to tool execution
        "compress_research": Stop and compress research
    """
    messages = state["researcher_messages"]
    last_message = messages[-1]
    
    # If the LLM makes a tool call, continue to tool execution
    if last_message.tool_calls:
        return "tool_node"
    # Otherwise, we have a final answer
    return "compress_research"

# ===== GRAPH CONSTRUCTION =====

# Build the agent workflow
agent_builder = StateGraph(ResearcherState, output_schema=ResearcherOutputState)

# Add nodes to the graph
agent_builder.add_node("llm_call", llm_call)
agent_builder.add_node("tool_node", tool_node)
agent_builder.add_node("compress_research", compress_research)

# Add edges to connect nodes
agent_builder.add_edge(START, "llm_call")
agent_builder.add_conditional_edges(
    "llm_call",
    should_continue,
    {
        "tool_node": "tool_node", # Continue research loop
        "compress_research": "compress_research", # Provide final answer
    },
)
agent_builder.add_edge("tool_node", "llm_call") # Loop back for more research
agent_builder.add_edge("compress_research", END)

# Compile the agent
researcher_agent = agent_builder.compile()
```

```python
from IPython.display import Image, display
from deep_research_from_scratch.research_agent import researcher_agent

# Show the agent
display(Image(researcher_agent.get_graph(xray=True).draw_mermaid_png()))
```

```python
# Run the agent
from utils import format_messages
from langchain_core.messages import HumanMessage

# Example brief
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

result = researcher_agent.invoke({"researcher_messages": [HumanMessage(content=f"{research_brief}.")]})
format_messages(result['researcher_messages'])
```

```python
from rich.markdown import Markdown
Markdown(result['compressed_research'])
```

```python
from langchain_core.messages import AIMessage, ToolMessage, HumanMessage

# Scenario 1: Agent should CONTINUE - has insufficient/irrelevant information + think_tool realizes more research needed
messages_should_continue = [
    HumanMessage(content="What are the top coffee shops in San Francisco based on coffee quality?"),
    AIMessage(
        content="I'll search for information about top coffee shops in San Francisco focusing on coffee quality.",
        tool_calls=[
            {
                "name": "tavily_search",
                "args": {
                    "query": "coffee shops San Francisco popular locations"
                },
                "id": "call_continue_search_001",
                "type": "tool_call"
            }
        ]
    ),
    # Tavily Search provides generic cafe information - NOT focused on coffee quality
    ToolMessage(
        content="Search results show popular San Francisco cafes: Blue Bottle Coffee has great wifi and ambiance, Philz Coffee is known for custom blends and friendly service, Café Reveille has multiple locations with good pastries and laptop-friendly spaces. Ritual Coffee offers cozy seating and is popular with students.",
        tool_call_id="call_continue_search_001",
    ),
    # Agent uses think_tool to reflect and realizes the search results are insufficient
    AIMessage(
        content="Let me use the think_tool to analyze these search results and determine next steps.",
        tool_calls=[
            {
                "name": "think_tool",
                "args": {
                    "reflection": "Analysis of search results: The information I found focuses on general cafe features like wifi, ambiance, custom blends, and seating - but lacks specific coffee quality metrics. The user specifically asked for evaluation based on coffee quality, which would require expert reviews, professional ratings, specialty certifications, or quality-focused customer feedback. I need to search specifically for coffee quality assessments, Coffee Review scores, specialty coffee credentials, or expert evaluations of SF coffee shops. The current information is insufficient to answer the user's question about coffee quality."
                },
                "id": "call_continue_think_001",
                "type": "tool_call"
            }
        ]
    ),
    # think_tool response identifies the gap and need for more targeted research
    ToolMessage(
        content="Reflection recorded: Analysis of search results: The information I found focuses on general cafe features like wifi, ambiance, custom blends, and seating - but lacks specific coffee quality metrics. The user specifically asked for evaluation based on coffee quality, which would require expert reviews, professional ratings, specialty certifications, or quality-focused customer feedback. I need to search specifically for coffee quality assessments, Coffee Review scores, specialty coffee credentials, or expert evaluations of SF coffee shops. The current information is insufficient to answer the user's question about coffee quality.",
        tool_call_id="call_continue_think_001",
    )
]

# Scenario 2: Agent should STOP - has comprehensive coffee quality information + think_tool reflection
messages_should_stop = [
    HumanMessage(content="What are the top coffee shops in San Francisco based on coffee quality?"),
    AIMessage(
        content="I'll research San Francisco coffee shops specifically focusing on coffee quality assessments and expert reviews.",
        tool_calls=[
            {
                "name": "tavily_search",
                "args": {
                    "query": "best coffee quality San Francisco specialty coffee expert reviews Coffee Review ratings 2024"
                },
                "id": "call_stop_search_001", 
                "type": "tool_call"
            }
        ]
    ),
    # This ToolMessage provides COMPREHENSIVE coffee quality information - sufficient to answer the question
    ToolMessage(
        content="""Coffee quality research for San Francisco reveals top establishments based on expert reviews and specialty coffee credentials:

**Top Quality-Focused Coffee Shops:**
1. **Sightglass Coffee** - Coffee Review score 94/100, known for single-origin beans and precise roasting techniques. Featured in Bon Appétit's "Best Coffee in America" list for exceptional coffee quality.

2. **Saint Frank Coffee** - Ranked #3 coffee shop in America by The Daily Meal based on coffee quality. 4.3/5 Yelp rating with reviews specifically praising "exceptional bean quality" and "perfect extraction."

3. **Ritual Coffee Roasters** - Specialty Coffee Association member, direct trade relationships, consistently rated 4.4/5 on Google with reviews highlighting "superior coffee taste" and "expert barista skills."

4. **Blue Bottle Coffee** - Third-wave coffee pioneer, Coffee Review scores averaging 90+/100, known for rigorous quality control and fresh roasting practices.

5. **Four Barrel Coffee** - Local roaster with Coffee Review scores 88-92/100, praised by industry experts for "exceptional coffee quality" and innovative brewing methods.

**Quality Indicators Found:**
- Coffee Review professional scores (88-94/100 range)
- Specialty Coffee Association certifications
- Direct trade/single-origin sourcing
- Expert recognition from food publications
- Customer reviews specifically mentioning coffee taste and quality

This provides a comprehensive assessment of SF coffee shops based specifically on coffee quality rather than ambiance or service.""",
        tool_call_id="call_stop_search_001",
    ),
    # Agent now uses think_tool to reflect on the search results
    AIMessage(
        content="Let me reflect on the search results using the think_tool to assess whether I have sufficient information.",
        tool_calls=[
            {
                "name": "think_tool",
                "args": {
                    "reflection": "Analysis of search results: I found comprehensive coffee quality information for SF coffee shops including: 1) Professional Coffee Review scores (88-94/100), 2) Expert rankings from reputable publications, 3) Specialty Coffee Association certifications, 4) Specific quality indicators (single-origin, roasting techniques, extraction methods), 5) Five top-rated establishments with detailed quality assessments. This covers all aspects requested: expert reviews, customer ratings, specialty certifications. I have enough information to provide a well-supported ranking based specifically on coffee quality. No additional searches needed - I should provide my comprehensive answer now."
                },
                "id": "call_think_001",
                "type": "tool_call"
            }
        ]
    ),
    # think_tool response confirming reflection was recorded
    ToolMessage(
        content="Reflection recorded: Analysis of search results: I found comprehensive coffee quality information for SF coffee shops including: 1) Professional Coffee Review scores (88-94/100), 2) Expert rankings from reputable publications, 3) Specialty Coffee Association certifications, 4) Specific quality indicators (single-origin, roasting techniques, extraction methods), 5) Five top-rated establishments with detailed quality assessments. This covers all aspects requested: expert reviews, customer ratings, specialty certifications. I have enough information to provide a well-supported ranking based specifically on coffee quality. No additional searches needed - I should provide my comprehensive answer now.",
        tool_call_id="call_think_001",
    )
]
```

```python
import os
from langsmith import Client

langsmith_client = Client(api_key=os.getenv("LANGSMITH_API_KEY"))

# Create the dataset
dataset_name = "deep_research_agent_termination"
if not langsmith_client.has_dataset(dataset_name=dataset_name):

    # Create the dataset
    dataset = langsmith_client.create_dataset(
        dataset_name=dataset_name,
        description="A dataset that evaluates whether a researcher can accurately decide to continue calling tools, or to stop.",
    )
    
    # Create the examples
    langsmith_client.create_examples(
        dataset_id=dataset.id,
        examples=[
            {
                "inputs": {"researcher_messages": messages_should_continue},
                "outputs": {"next_step": "continue"},
            },
            {
                "inputs": {"researcher_messages": messages_should_stop},
                "outputs": {"next_step": "stop"},
            },
        ],
    )
```

```python
import uuid

def evaluate_next_step(outputs: dict, reference_outputs:dict):
    tool_calls = outputs["researcher_messages"][-1].tool_calls
    made_tool_call = len(tool_calls) > 0
    return {
        "key": "correct_next_step",
        "score": made_tool_call == (reference_outputs["next_step"] == "continue")
    }

def target_func(inputs: dict):
    config = {"configurable": {"thread_id": uuid.uuid4()}}
    result = researcher_agent.nodes["llm_call"].invoke(inputs, config=config)
    return result

langsmith_client.evaluate(
    target_func,
    data=dataset_name,
    evaluators=[evaluate_next_step],
    experiment_prefix="Researcher Iteration",
)
```

## Código fuente del repositorio

<details>
<summary><code>src/deep_research_from_scratch/state_research.py</code></summary>

**`src/deep_research_from_scratch/state_research.py`**

```python

"""
State Definitions and Pydantic Schemas for Research Agent

This module defines the state objects and structured schemas used for
the research agent workflow, including researcher state management and output schemas.
"""

import operator
from typing_extensions import TypedDict, Annotated, List, Sequence
from pydantic import BaseModel, Field
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

# ===== STATE DEFINITIONS =====

class ResearcherState(TypedDict):
    """
    State for the research agent containing message history and research metadata.

    This state tracks the researcher's conversation, iteration count for limiting
    tool calls, the research topic being investigated, compressed findings,
    and raw research notes for detailed analysis.
    """
    researcher_messages: Annotated[Sequence[BaseMessage], add_messages]
    tool_call_iterations: int
    research_topic: str
    compressed_research: str
    raw_notes: Annotated[List[str], operator.add]

class ResearcherOutputState(TypedDict):
    """
    Output state for the research agent containing final research results.

    This represents the final output of the research process with compressed
    research findings and all raw notes from the research process.
    """
    compressed_research: str
    raw_notes: Annotated[List[str], operator.add]
    researcher_messages: Annotated[Sequence[BaseMessage], add_messages]

# ===== STRUCTURED OUTPUT SCHEMAS =====

class ClarifyWithUser(BaseModel):
    """Schema for user clarification decisions during scoping phase."""
    need_clarification: bool = Field(
        description="Whether the user needs to be asked a clarifying question.",
    )
    question: str = Field(
        description="A question to ask the user to clarify the report scope",
    )
    verification: str = Field(
        description="Verify message that we will start research after the user has provided the necessary information.",
    )

class ResearchQuestion(BaseModel):
    """Schema for research brief generation."""
    research_brief: str = Field(
        description="A research question that will be used to guide the research.",
    )

class Summary(BaseModel):
    """Schema for webpage content summarization."""
    summary: str = Field(description="Concise summary of the webpage content")
    key_excerpts: str = Field(description="Important quotes and excerpts from the content")
```

</details>

<details>
<summary><code>src/deep_research_from_scratch/research_agent.py</code></summary>

**`src/deep_research_from_scratch/research_agent.py`**

```python

"""Research Agent Implementation.

This module implements a research agent that can perform iterative web searches
and synthesis to answer complex research questions.
"""

from pydantic import BaseModel, Field
from typing_extensions import Literal

from langgraph.graph import StateGraph, START, END
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage, filter_messages
from langchain.chat_models import init_chat_model

from deep_research_from_scratch.state_research import ResearcherState, ResearcherOutputState
from deep_research_from_scratch.utils import tavily_search, get_today_str, think_tool
from deep_research_from_scratch.prompts import research_agent_prompt, compress_research_system_prompt, compress_research_human_message

# ===== CONFIGURATION =====

# Set up tools and model binding
tools = [tavily_search, think_tool]
tools_by_name = {tool.name: tool for tool in tools}

# Initialize models
model = init_chat_model(model="anthropic:claude-sonnet-4-6")
model_with_tools = model.bind_tools(tools)
summarization_model = init_chat_model(model="openai:gpt-4.1-mini")
compress_model = init_chat_model(model="openai:gpt-4.1", max_tokens=32000) # model="anthropic:claude-sonnet-4-6", max_tokens=64000

# ===== AGENT NODES =====

def llm_call(state: ResearcherState):
    """Analyze current state and decide on next actions.

    The model analyzes the current conversation state and decides whether to:
    1. Call search tools to gather more information
    2. Provide a final answer based on gathered information

    Returns updated state with the model's response.
    """
    return {
        "researcher_messages": [
            model_with_tools.invoke(
                [SystemMessage(content=research_agent_prompt)] + state["researcher_messages"]
            )
        ]
    }

def tool_node(state: ResearcherState):
    """Execute all tool calls from the previous LLM response.

    Executes all tool calls from the previous LLM responses.
    Returns updated state with tool execution results.
    """
    tool_calls = state["researcher_messages"][-1].tool_calls

    # Execute all tool calls
    observations = []
    for tool_call in tool_calls:
        tool = tools_by_name[tool_call["name"]]
        observations.append(tool.invoke(tool_call["args"]))

    # Create tool message outputs
    tool_outputs = [
        ToolMessage(
            content=observation,
            name=tool_call["name"],
            tool_call_id=tool_call["id"]
        ) for observation, tool_call in zip(observations, tool_calls)
    ]

    return {"researcher_messages": tool_outputs}

def compress_research(state: ResearcherState) -> dict:
    """Compress research findings into a concise summary.

    Takes all the research messages and tool outputs and creates
    a compressed summary suitable for the supervisor's decision-making.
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
    """Determine whether to continue research or provide final answer.

    Determines whether the agent should continue the research loop or provide
    a final answer based on whether the LLM made tool calls.

    Returns:
        "tool_node": Continue to tool execution
        "compress_research": Stop and compress research
    """
    messages = state["researcher_messages"]
    last_message = messages[-1]

    # If the LLM makes a tool call, continue to tool execution
    if last_message.tool_calls:
        return "tool_node"
    # Otherwise, we have a final answer
    return "compress_research"

# ===== GRAPH CONSTRUCTION =====

# Build the agent workflow
agent_builder = StateGraph(ResearcherState, output_schema=ResearcherOutputState)

# Add nodes to the graph
agent_builder.add_node("llm_call", llm_call)
agent_builder.add_node("tool_node", tool_node)
agent_builder.add_node("compress_research", compress_research)

# Add edges to connect nodes
agent_builder.add_edge(START, "llm_call")
agent_builder.add_conditional_edges(
    "llm_call",
    should_continue,
    {
        "tool_node": "tool_node", # Continue research loop
        "compress_research": "compress_research", # Provide final answer
    },
)
agent_builder.add_edge("tool_node", "llm_call") # Loop back for more research
agent_builder.add_edge("compress_research", END)

# Compile the agent
researcher_agent = agent_builder.compile()
```

</details>

<details>
<summary><code>src/deep_research_from_scratch/utils.py</code></summary>

**`src/deep_research_from_scratch/utils.py`**

```python

"""Research Utilities and Tools.

This module provides search and content processing utilities for the research agent,
including web search capabilities and content summarization tools.
"""

from pathlib import Path
from datetime import datetime
from typing_extensions import Annotated, List, Literal

from langchain.chat_models import init_chat_model 
from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool, InjectedToolArg
from tavily import TavilyClient

from deep_research_from_scratch.state_research import Summary
from deep_research_from_scratch.prompts import summarize_webpage_prompt

# ===== UTILITY FUNCTIONS =====

def get_today_str() -> str:
    """Get current date in a human-readable format."""
    return datetime.now().strftime("%a %b %-d, %Y")

def get_current_dir() -> Path:
    """Get the current directory of the module.

    This function is compatible with Jupyter notebooks and regular Python scripts.

    Returns:
        Path object representing the current directory
    """
    try:
        return Path(__file__).resolve().parent
    except NameError:  # __file__ is not defined
        return Path.cwd()

# ===== CONFIGURATION =====

summarization_model = init_chat_model(model="openai:gpt-4.1-mini")
tavily_client = TavilyClient()

# ===== SEARCH FUNCTIONS =====

def tavily_search_multiple(
    search_queries: List[str], 
    max_results: int = 3, 
    topic: Literal["general", "news", "finance"] = "general", 
    include_raw_content: bool = True, 
) -> List[dict]:
    """Perform search using Tavily API for multiple queries.

    Args:
        search_queries: List of search queries to execute
        max_results: Maximum number of results per query
        topic: Topic filter for search results
        include_raw_content: Whether to include raw webpage content

    Returns:
        List of search result dictionaries
    """

    # Execute searches sequentially. Note: yon can use AsyncTavilyClient to parallelize this step.
    search_docs = []
    for query in search_queries:
        result = tavily_client.search(
            query,
            max_results=max_results,
            include_raw_content=include_raw_content,
            topic=topic
        )
        search_docs.append(result)

    return search_docs

def summarize_webpage_content(webpage_content: str) -> str:
    """Summarize webpage content using the configured summarization model.

    Args:
        webpage_content: Raw webpage content to summarize

    Returns:
        Formatted summary with key excerpts
    """
    try:
        # Set up structured output model for summarization
        structured_model = summarization_model.with_structured_output(Summary)

        # Generate summary
        summary = structured_model.invoke([
            HumanMessage(content=summarize_webpage_prompt.format(
                webpage_content=webpage_content, 
                date=get_today_str()
            ))
        ])

        # Format summary with clear structure
        formatted_summary = (
            f"<summary>\n{summary.summary}\n</summary>\n\n"
            f"<key_excerpts>\n{summary.key_excerpts}\n</key_excerpts>"
        )

        return formatted_summary

    except Exception as e:
        print(f"Failed to summarize webpage: {str(e)}")
        return webpage_content[:1000] + "..." if len(webpage_content) > 1000 else webpage_content

def deduplicate_search_results(search_results: List[dict]) -> dict:
    """Deduplicate search results by URL to avoid processing duplicate content.

    Args:
        search_results: List of search result dictionaries

    Returns:
        Dictionary mapping URLs to unique results
    """
    unique_results = {}

    for response in search_results:
        for result in response['results']:
            url = result['url']
            if url not in unique_results:
                unique_results[url] = result

    return unique_results

def process_search_results(unique_results: dict) -> dict:
    """Process search results by summarizing content where available.

    Args:
        unique_results: Dictionary of unique search results

    Returns:
        Dictionary of processed results with summaries
    """
    summarized_results = {}

    for url, result in unique_results.items():
        # Use existing content if no raw content for summarization
        if not result.get("raw_content"):
            content = result['content']
        else:
            # Summarize raw content for better processing
            content = summarize_webpage_content(result['raw_content'])

        summarized_results[url] = {
            'title': result['title'],
            'content': content
        }

    return summarized_results

def format_search_output(summarized_results: dict) -> str:
    """Format search results into a well-structured string output.

    Args:
        summarized_results: Dictionary of processed search results

    Returns:
        Formatted string of search results with clear source separation
    """
    if not summarized_results:
        return "No valid search results found. Please try different search queries or use a different search API."

    formatted_output = "Search results: \n\n"

    for i, (url, result) in enumerate(summarized_results.items(), 1):
        formatted_output += f"\n\n--- SOURCE {i}: {result['title']} ---\n"
        formatted_output += f"URL: {url}\n\n"
        formatted_output += f"SUMMARY:\n{result['content']}\n\n"
        formatted_output += "-" * 80 + "\n"

    return formatted_output

# ===== RESEARCH TOOLS =====

@tool(parse_docstring=True)
def tavily_search(
    query: str,
    max_results: Annotated[int, InjectedToolArg] = 3,
    topic: Annotated[Literal["general", "news", "finance"], InjectedToolArg] = "general",
) -> str:
    """Fetch results from Tavily search API with content summarization.

    Args:
        query: A single search query to execute
        max_results: Maximum number of results to return
        topic: Topic to filter results by ('general', 'news', 'finance')

    Returns:
        Formatted string of search results with summaries
    """
    # Execute search for single query
    search_results = tavily_search_multiple(
        [query],  # Convert single query to list for the internal function
        max_results=max_results,
        topic=topic,
        include_raw_content=True,
    )

    # Deduplicate results by URL to avoid processing duplicate content
    unique_results = deduplicate_search_results(search_results)

    # Process results with summarization
    summarized_results = process_search_results(unique_results)

    # Format output for consumption
    return format_search_output(summarized_results)

@tool(parse_docstring=True)
def think_tool(reflection: str) -> str:
    """Tool for strategic reflection on research progress and decision-making.

    Use this tool after each search to analyze results and plan next steps systematically.
    This creates a deliberate pause in the research workflow for quality decision-making.

    When to use:
    - After receiving search results: What key information did I find?
    - Before deciding next steps: Do I have enough to answer comprehensively?
    - When assessing research gaps: What specific information am I still missing?
    - Before concluding research: Can I provide a complete answer now?

    Reflection should address:
    1. Analysis of current findings - What concrete information have I gathered?
    2. Gap assessment - What crucial information is still missing?
    3. Quality evaluation - Do I have sufficient evidence/examples for a good answer?
    4. Strategic decision - Should I continue searching or provide my answer?

    Args:
        reflection: Your detailed reflection on research progress, findings, gaps, and next steps

    Returns:
        Confirmation that reflection was recorded for decision-making
    """
    return f"Reflection recorded: {reflection}"
```

</details>

## Transcripción del vídeo

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático.

**Lance:** Construyamos ahora nuestro agente de investigación. Recuerda que la fase de scoping clarificó la intención del usuario y devolvió un brief. Ahora los agentes de investigación reunirán el contexto solicitado en ese brief. Para ello seguiremos un patrón muy simple: un LLM enlazado a un número de herramientas de búsqueda, llamando a herramientas en un bucle. Es decir, el LLM puede solicitar llamar a una herramienta de búsqueda; esa herramienta se llama y los resultados de la búsqueda se pasan de vuelta al LLM; el LLM puede reflexionar sobre esos resultados y elegir hacer otra búsqueda. Este bucle continúa hasta que el agente determina que no hace falta más búsqueda; entonces toma todas esas llamadas a herramientas y las comprime en un resumen de investigación final. Ese es el alcance del agente de investigación.

Es una arquitectura engañosamente simple —solo llamar a herramientas en un bucle hasta una condición de terminación—, pero hacer *prompting* a los agentes es bastante delicado. En particular, al construir Open Deep Research vimos que estos agentes de investigación suelen hacer llamadas a herramientas excesivas si no se les hace *prompting* con cuidado; es decir, siguen cayendo por madrigueras de investigación, lo que puede costar mucho tiempo y tokens extra. Algunos trucos para abordarlo, que también tomamos del trabajo de Anthropic sobre construir agentes eficaces y sobre *prompting* específico para agentes al construir investigadores profundos.

El primer truco: **piensa como el agente**. ¿Qué instrucciones darías a un nuevo compañero de trabajo? En este caso, leer la pregunta con cuidado, empezar con búsquedas más amplias y estrechar progresivamente son instrucciones intuitivas que también daríamos a nuestro agente. Un truco muy útil que menciona Anthropic y que también hemos visto es aplicar **heurísticas concretas** para evitar lo que llamamos *spin out* por llamadas a herramientas excesivas: ponle límites duros al agente («detente cuando puedas responder con confianza», «no sigas buscando la perfección») y dale presupuestos específicos: de dos a tres llamadas a la herramienta de búsqueda para consultas más simples, hasta cinco para las más complejas, y detenerse siempre en cinco llamadas. Son solo ejemplos; puedes modificar el prompt según tu caso de uso y tus necesidades, pero es un truco muy útil en general al construir agentes: dale presupuestos y heurísticas. El tercer truco que nos resultó bastante útil es **instruir al agente para que muestre su razonamiento**. Daremos al agente una herramienta `think_tool` que ayudará en este proceso. Anthropic ha mostrado que esta herramienta de pensar mejora el rendimiento (enlazo un buen informe). Lo bueno es que intercala explícitamente llamadas a herramientas con pensamiento, y además nos permite a los desarrolladores ver el razonamiento del agente mientras avanza por su trayectoria de investigación, como mostraremos. Me ha resultado muy útil para depurar y analizar el comportamiento del agente.

Estas técnicas nos ayudaron a pasar de las trayectorias de investigación problemáticas que veíamos originalmente —por ejemplo, «encuentra el mejor café de SF» como primera consulta, que identificaba varias cafeterías y luego buscaba cada una secuencialmente, derivando en una trayectoria de búsqueda larguísima— a un patrón más eficiente: reunir un resumen general de «mejor café en SF», usar la herramienta de pensar para analizar esos resultados y luego estrechar con búsquedas progresivas hasta reunir información suficiente para responder la pregunta, sin caer en un número excesivo de llamadas a herramientas.

Este es el prompt que usamos para capturar esas instrucciones. Es bastante simple, y es una filosofía que me gusta: reenunciar las herramientas disponibles (cuando enlazas herramientas a un LLM, las descripciones de las herramientas le son visibles, así que no hace falta reiterarlas en el prompt de sistema, pero me gusta hacerlo como refuerzo), dar algunas instrucciones y heurísticas e instruir al agente para que muestre su razonamiento. Eso es todo. Como regla, me gusta empezar con el prompt más simple posible que haga el trabajo y construir desde ahí.

Una vez definido el prompt —que es la parte que requiere mucha reflexión—, definir el estado y los esquemas es algo más mecánico y lo recorro más rápido: defines un objeto de estado para nuestro agente. Lo clave es que tendrá la clave `researcher_messages` y la clave `compressed_research`, que será la compresión resultante de toda la investigación del agente. La salida del agente será solo la investigación comprimida, junto con una lista de todos los recursos en bruto encontrados y la lista de mensajes.

Hemos definido el prompt y el estado. Ahora necesitamos una **herramienta de investigación**. Es muy importante al construir un agente de investigación, y hay muchas opciones. Usamos **Tavily**, un buen motor de búsqueda optimizado para aplicaciones de IA con una capa gratuita generosa (por eso me gusta), que admite async además de sync. También señalo algunas herramientas de búsqueda alternativas que puedes considerar. Lo clave: en la función `tavily_search` vemos que añadimos el decorador `@tool` con `parse_docstring`. En la documentación del decorador vemos que `parse_docstring` intentará parsear las descripciones de los parámetros desde el docstring; eso es lo que hacemos. La descripción de la herramienta se toma de aquí y los argumentos relevantes, en este caso `query`, se toman del docstring. Fíjate en que `max_results` y `topic` **no** se pasarán como argumentos al LLM: son cosas que no queremos que rellene el LLM, sino que en muchos casos vendrán por configuración. En esta implementación concreta no uso configuración, así que se quedan con los valores por defecto que puse. Pero el punto es que son argumentos que quiero disponibles en mi función pero que no quiero que produzca el LLM, porque podría alucinar valores aleatorios; quiero que lleguen por ajustes por defecto o por configuración del grafo. Por eso usamos `InjectedToolArg`, que se inyectan en tiempo de ejecución: no los produce el modelo, un concepto importante. Además de eso, es una pequeña función estándar de Python que realiza la búsqueda de Tavily, deduplica resultados, procesa los resultados para resumirlos y formatea la salida (puedes ver cada paso en el código de arriba; no es muy interesante recorrerlo aquí: importa más la filosofía). Al definir una herramienta, es una función normal de Python con el decorador `@tool`; cualquier argumento que queramos que produzca el LLM al hacer una llamada a herramienta lo ponemos, y todo lo que queramos pasar por configuración lo anotamos con `InjectedToolArg`. Esa es la filosofía del diseño de herramientas.

Otro punto crítico es que las descripciones de las herramientas suelen importar mucho: puedes dedicar mucho tiempo a dar instrucciones muy detalladas de qué hace la herramienta y cómo usarla. Aquí es muy simple porque solo pasamos la herramienta de búsqueda, y mi descripción es bastante simple; pero recuerda que, por ejemplo, si trabajas con una gran colección de herramientas, esas descripciones son muy importantes para que el LLM sepa cuándo usar cada herramienta y qué significa cada argumento. Recuerda que lo que ocurre es que damos esta herramienta al LLM y, cuando elige llamarla, crea los argumentos necesarios para ejecutarla (aquí, una `query`); por eso el LLM necesita saber cuándo llamar a la herramienta y qué significa el argumento que debe generar.

También crearemos la `think_tool`, como mencionó Anthropic en su artículo: una herramienta de pensar puede usarse para intercalar pensamiento entre llamadas a herramientas. Puede ayudar al agente y también a nosotros, como desarrolladores, a entender la progresión del agente en la tarea. Se instruirá al agente a llamar a esta herramienta con un único argumento, `reflection`, que generará él: será su proceso de pensamiento, que se devuelve al llamar a la herramienta como «reflection recorded».

Más allá del prompting y la definición de herramientas, hay otro truco que usamos al construir estos agentes: la **ingeniería de contexto** (*context engineering*). La aplicamos en varios sitios para gestionar la acumulación de información mientras realizamos búsqueda iterativa. Uno: hacemos el **resumen del contenido de las páginas web** dentro de la propia herramienta (lo ves en la función `summarize_webpage_content`; simplemente usamos un LLM para resumir, es bastante directo). Dos: **comprimimos** los resultados de toda la investigación del agente al final del proceso; verás que creamos un nodo para hacerlo cuando el agente termina. Con todo esto, tenemos un prompt, herramientas definidas y nuestra estrategia de ingeniería de contexto trazada. Montamos el agente. Aquí usaremos Claude 4 Sonnet, solo dos herramientas —`tavily_search` y `think_tool`— que enlazamos a nuestro modelo, especificamos un modelo para el resumen de páginas web y otro para la compresión de la investigación del agente en un buen esquema podado de todo lo que aprendió.

Lo interesante de los agentes es que son muy simples de plantear: solo dos nodos, `llm_call` y `tool_node`. El nodo `llm_call` pasa nuestro prompt de sistema y la lista de mensajes a nuestro modelo enlazado con `tavily_search` y `think_tool`; el resultado de la invocación se añade a `researcher_messages`, así que seguimos añadiendo a esa lista de mensajes según avanzamos por la trayectoria del agente. El `tool_node` se encarga de ejecutar la herramienta que el modelo decidió llamar: toma la llamada a herramienta, que será el último elemento de la lista de mensajes (ten en cuenta que los LLM pueden llamar a varias herramientas en un solo turno, así que iteramos por la lista de llamadas a herramientas e invocamos cada herramienta), crea un `ToolMessage` con la observación de la llamada a herramienta (una reflexión de `think_tool` o un resultado de búsqueda web) y escribe esos mensajes de herramienta de vuelta en la lista de mensajes. Eso es todo.

El paso final es `compress_research`. Pasamos una lista con un prompt de sistema, que contiene instrucciones sobre cómo comprimir la investigación acumulada del agente, la lista de mensajes con todas las llamadas a herramientas del agente y las respuestas que recibimos, y además **un mensaje adicional que refuerza las instrucciones**. ¿Por qué? Porque esta lista de mensajes puede ser bastante larga y ciertos LLM pueden tener modos de fallo con contexto largo: al crecer el contexto puede distraerse; y si tienes un único mensaje de sistema al principio y el contexto tiene cien mil tokens, puede ayudar reforzar esas instrucciones al final del contexto. Sigue siendo un área de investigación y puede variar según el modelo, pero me ha resultado útil dar, como mensaje final, un resumen de las instrucciones que refuerce la tarea, porque la lista de mensajes del investigador puede ser muy larga. Obtenemos la respuesta de este modelo de compresión y la escribimos en el estado como `compressed_research`; también tomamos todas las `raw_notes`, que son las llamadas a herramientas en bruto y los mensajes de IA de la lista de mensajes.

Con todo definido, construimos el grafo del agente. Es un diseño clásico: un nodo de llamada al LLM y un nodo de llamada a herramienta entre los que rebotas hasta una condición de terminación; al alcanzarla, en este caso, enrutamos a la investigación comprimida. ¿Dónde se define la condición de terminación? Es `should_continue`, una arista condicional: lógica de enrutamiento que mira el último mensaje; si es una llamada a herramienta, va al `tool_node` y ejecuta la herramienta; si no, va a `compress_research`. Eso es todo lo que necesitamos: plantear el agente es muy simple; las partes difíciles fueron definir las herramientas, construirlas y plantear el prompt. Así se ve: hacemos una llamada al LLM; si es una llamada a herramienta, vamos al nodo de herramientas, la ejecutamos y volvemos; continúa hasta la condición de terminación y entonces vamos a comprimir la investigación.

Veámoslo en acción. Paso este brief de investigación de ejemplo al agente como mensaje. El LLM hace una llamada a `tavily_search`; vemos la consulta que hace, y los resultados de búsqueda de Tavily. Vemos el resultado del resumen para la fuente dos, y aquí la fuente tres. Notarás algo interesante: ¿por qué se ven distintos? La API de búsqueda de Tavily a veces devuelve el contenido bruto completo de la página con ciertas fuentes y otras veces no. Si da el contenido completo de la página, hacemos este resumen; si no, pasamos el resultado de Tavily directamente. Mira los resultados de la herramienta, llama a `think_tool`, exactamente lo que queremos, y registra esta reflexión: muy bueno, podemos ver cómo piensan nuestros agentes sobre el problema y qué harán a continuación, y lo registramos como mensaje de herramienta. Hacemos una segunda búsqueda estrechando ligeramente y obtenemos más salidas de la herramienta de búsqueda; pensar más y, de nuevo, búsqueda iterativa. La progresión sigue con pensamiento intercalado hasta que finalmente llegamos a `think_tool`, que determina «tengo información completa y puedo dar una respuesta», y damos una respuesta final. Además registramos `compressed_research` en el estado y lo vemos aquí: una lista de todas las llamadas a herramientas que hicimos y una lista completa de todos nuestros hallazgos, en forma de notas aproximadas, exactamente lo que queremos para la generación del informe final, con las fuentes proporcionadas.

¿Cómo sabemos si nuestro agente funciona bien? Ahí entra la evaluación. Pensemos en las ramificaciones de un bucle de llamadas a herramientas mal ajustado. Un escenario es la **terminación prematura**: el agente decide dejar de llamar a herramientas aunque la tarea no esté completa. Otro es lo que llamamos **bucle prolongado** o *spin out*: el agente nunca está satisfecho y sigue buscando. Son difíciles de acertar, por eso la evaluación es tan útil. Te muestro cómo configurarla fácilmente con dos escenarios de juguete. Aquí hay un conjunto de mensajes en el que queremos que nuestro agente **continúe**: simulamos que pedimos el mejor café de San Francisco, una llamada a `tavily_search` y un resultado de herramienta erróneo de ejemplo (no se centra en la calidad del café), y simulamos la respuesta de la herramienta de pensar, que identifica la necesidad de una investigación más específica. En este caso esperamos que el agente continúe. Alternativamente, planteamos un escenario con un conjunto de mensajes completo en el que queremos que el agente **se detenga**. Puedes leer la lista de mensajes en detalle; para cosas así, puedes pedir fácilmente a un asistente de código como Claude Code o Cursor que te ayude a autogenerar listas como esta, para que no tengas que montarlas con esfuerzo; eso sí, piensa con cuidado en lo que quieres decir. Es bastante fácil simular interacciones realistas y comprobar que el agente toma la decisión siguiente correcta.

Como antes, creamos un dataset en LangSmith que en este caso contiene las listas de mensajes, y la salida es una única clave que indica si continuar o no: el siguiente paso debe ser *continue* o *stop*. Aquí la lógica de evaluación es mucho más simple que el LLM como juez de antes: podemos sacar los `researcher_messages` de la salida de la función objetivo. La función objetivo es nuestro agente de investigación: ejecutamos individualmente uno de los nodos, `llm_call`, con los mensajes de entrada, sacamos la lista de mensajes resultante, tomamos el mensaje más reciente (la salida del agente de investigación) y miramos si hizo una llamada a herramienta. Esa lógica de evaluación puntúa verdadero si hizo una llamada a herramienta y el siguiente paso es *continue*. Lo ejecutamos en LangSmith como antes: las entradas son los mensajes que proporcionamos, la salida de referencia es si hacer o no una llamada a herramienta, las salidas representan la salida de ejecutar el LLM con el conjunto de mensajes de entrada, y luego la puntuación del siguiente paso correcto, verdadero o falso. En este caso acierta las dos veces.

Es una forma extremadamente simple de probar un único paso de tu agente sobre un escenario de mensajes de entrada: muy útil, muy simple de hacer, y puedes probar distintos escenarios para asegurarte de que tu agente tiene el prompt adecuado. Yo uso esta evaluación para afinar mis prompts bastante, porque encontré muchos casos en los que no hacía el siguiente paso correcto que esperaría según la lista de mensajes que proporcionaba. Y a menudo esto lleva a ajustar el prompt: hay un bucle de retroalimentación entre tu paso de evaluación y el prompting de tu agente, que es muy bueno establecer. Con esto en su sitio, tenemos confianza en nuestro agente: lo hemos probado. Ahora podemos mostrar cómo extenderlo con MCP y, más adelante, cómo añadir nuestro supervisor multiagente.

</details>

---

## Checklist

- [ ] Arquitectura simple (LLM + herramientas en bucle) pero el prompting es delicado: tendencia a llamadas excesivas (*spin out*).
- [ ] Trucos: pensar como el agente, heurísticas y presupuestos concretos (2–3 búsquedas simples, máx. 5), herramienta `think_tool`.
- [ ] Herramienta Tavily con `@tool(parse_docstring=True)` y `InjectedToolArg` para lo que no debe generar el LLM.
- [ ] Ingeniería de contexto: resumir páginas dentro de la herramienta y comprimir la investigación al final (`compressed_research`, `raw_notes`).


## Siguiente

Módulo 4 · Agente con MCP.

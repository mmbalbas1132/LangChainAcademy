# Módulo 2 · Scoping (definir el alcance)

> **Curso:** Project: Deep Research with LangGraph (LangChain Academy)
> **Fuentes:** vídeo del módulo, transcripciones oficiales (`Course-Transcripts.txt`), texto "Getting Set Up" y repositorio `langchain-ai/deep_research_from_scratch`. Página: https://academy.langchain.com/courses/take/deep-research-with-langgraph
> **Nota de fidelidad:** el código es el del repositorio, **sin modificar**. Los resúmenes salen del vídeo y del código; las transcripciones están traducidas. Los vídeos de introducción de cada módulo no tienen transcripción en el archivo oficial y no se resumen aquí.

## Introducción

Primera fase: aclarar la intención del usuario y convertir la conversación en un brief de investigación. Incluye evaluación de la fase con LangSmith.

**Lección:** Scoping (vídeo) + notebook del repo.

**Ideas clave**
- Dos pasos: clarificar con el usuario y generar un brief; los usuarios rara vez dan contexto suficiente.
- Salida estructurada (`ClarifyWithUser`, `ResearchQuestion`) y enrutado con `Command`.
- El brief elimina información excesiva o irrelevante de la interacción inicial.
- Se evalúa solo esta fase con un dataset de LangSmith y LLM como juez (criterios de éxito y ausencia de suposiciones).

**API / elementos que aparecen**
- `with_structured_output`
- `Command(goto=...)`
- `client.evaluate`

## Código del notebook (`notebooks/1_scoping.ipynb`)

```python
# Load environment variables and set up auto-reload
from dotenv import load_dotenv
load_dotenv()

%load_ext autoreload
%autoreload 2
```

```python
from utils import show_prompt
from deep_research_from_scratch.prompts import clarify_with_user_instructions
show_prompt(clarify_with_user_instructions, "Clarify with User Instructions")
```

```python
%%writefile ../src/deep_research_from_scratch/state_scope.py

"""State Definitions and Pydantic Schemas for Research Scoping.

This defines the state objects and structured schemas used for
the research agent scoping workflow, including researcher state management and output schemas.
"""

import operator
from typing_extensions import Optional, Annotated, List, Sequence

from langchain_core.messages import BaseMessage
from langgraph.graph import MessagesState
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field

# ===== STATE DEFINITIONS =====

class AgentInputState(MessagesState):
    """Input state for the full agent - only contains messages from user input."""
    pass

class AgentState(MessagesState):
    """
    Main state for the full multi-agent research system.
    
    Extends MessagesState with additional fields for research coordination.
    Note: Some fields are duplicated across different state classes for proper
    state management between subgraphs and the main workflow.
    """

    # Research brief generated from user conversation history
    research_brief: Optional[str]
    # Messages exchanged with the supervisor agent for coordination
    supervisor_messages: Annotated[Sequence[BaseMessage], add_messages]
    # Raw unprocessed research notes collected during the research phase
    raw_notes: Annotated[list[str], operator.add] = []
    # Processed and structured notes ready for report generation
    notes: Annotated[list[str], operator.add] = []
    # Final formatted research report
    final_report: str

# ===== STRUCTURED OUTPUT SCHEMAS =====

class ClarifyWithUser(BaseModel):
    """Schema for user clarification decision and questions."""
    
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
    """Schema for structured research brief generation."""
    
    research_brief: str = Field(
        description="A research question that will be used to guide the research.",
    )
```

```python
%%writefile ../src/deep_research_from_scratch/research_agent_scope.py

"""User Clarification and Research Brief Generation.

This module implements the scoping phase of the research workflow, where we:
1. Assess if the user's request needs clarification
2. Generate a detailed research brief from the conversation

The workflow uses structured output to make deterministic decisions about
whether sufficient context exists to proceed with research.
"""

from datetime import datetime
from typing_extensions import Literal

from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, AIMessage, get_buffer_string
from langgraph.graph import StateGraph, START, END
from langgraph.types import Command

from deep_research_from_scratch.prompts import clarify_with_user_instructions, transform_messages_into_research_topic_prompt
from deep_research_from_scratch.state_scope import AgentState, ClarifyWithUser, ResearchQuestion, AgentInputState

# ===== UTILITY FUNCTIONS =====

def get_today_str() -> str:
    """Get current date in a human-readable format."""
    return datetime.now().strftime("%a %b %-d, %Y")

# ===== CONFIGURATION =====

# Initialize model
model = init_chat_model(model="openai:gpt-4.1", temperature=0.0)

# ===== WORKFLOW NODES =====

def clarify_with_user(state: AgentState) -> Command[Literal["write_research_brief", "__end__"]]:
    """
    Determine if the user's request contains sufficient information to proceed with research.
    
    Uses structured output to make deterministic decisions and avoid hallucination.
    Routes to either research brief generation or ends with a clarification question.
    """
    # Set up structured output model
    structured_output_model = model.with_structured_output(ClarifyWithUser)

    # Invoke the model with clarification instructions
    response = structured_output_model.invoke([
        HumanMessage(content=clarify_with_user_instructions.format(
            messages=get_buffer_string(messages=state["messages"]), 
            date=get_today_str()
        ))
    ])
    
    # Route based on clarification need
    if response.need_clarification:
        return Command(
            goto=END, 
            update={"messages": [AIMessage(content=response.question)]}
        )
    else:
        return Command(
            goto="write_research_brief", 
            update={"messages": [AIMessage(content=response.verification)]}
        )

def write_research_brief(state: AgentState):
    """
    Transform the conversation history into a comprehensive research brief.
    
    Uses structured output to ensure the brief follows the required format
    and contains all necessary details for effective research.
    """
    # Set up structured output model
    structured_output_model = model.with_structured_output(ResearchQuestion)
    
    # Generate research brief from conversation history
    response = structured_output_model.invoke([
        HumanMessage(content=transform_messages_into_research_topic_prompt.format(
            messages=get_buffer_string(state.get("messages", [])),
            date=get_today_str()
        ))
    ])
    
    # Update state with generated research brief and pass it to the supervisor
    return {
        "research_brief": response.research_brief,
        "supervisor_messages": [HumanMessage(content=f"{response.research_brief}.")]
    }

# ===== GRAPH CONSTRUCTION =====

# Build the scoping workflow
deep_researcher_builder = StateGraph(AgentState, input_schema=AgentInputState)

# Add workflow nodes
deep_researcher_builder.add_node("clarify_with_user", clarify_with_user)
deep_researcher_builder.add_node("write_research_brief", write_research_brief)

# Add workflow edges
deep_researcher_builder.add_edge(START, "clarify_with_user")
deep_researcher_builder.add_edge("write_research_brief", END)

# Compile the workflow
scope_research = deep_researcher_builder.compile()
```

```python
# Compile with in-memory checkpointer to test in notebook
from IPython.display import Image, display
from langgraph.checkpoint.memory import InMemorySaver
from deep_research_from_scratch.research_agent_scope import deep_researcher_builder

checkpointer = InMemorySaver()
scope = deep_researcher_builder.compile(checkpointer=checkpointer)
display(Image(scope.get_graph(xray=True).draw_mermaid_png()))
```

```python
# Run the workflow
from utils import format_messages
from langchain_core.messages import HumanMessage
thread = {"configurable": {"thread_id": "1"}}
result = scope.invoke({"messages": [HumanMessage(content="I want to research the best coffee shops in San Francisco.")]}, config=thread)
format_messages(result['messages'])
```

```python
result = scope.invoke({"messages": [HumanMessage(content="Let's examine coffee quality to assess the best coffee shops in San Francisco.")]}, config=thread)
format_messages(result['messages'])
```

```python
from rich.markdown import Markdown
Markdown(result["research_brief"])
```

```python
from langchain_core.messages import AIMessage

conversation_1 = [
    HumanMessage(content="What's the best way to invest $50,000 for retirement?"),
    AIMessage(content="Could you please provide some additional information to tailor the investment advice for your $50,000 retirement goal? Specifically:\n Your current age or desired retirement age\n Your risk tolerance (low, medium, high)\n Any preferences for investment types (e.g., stocks, bonds, mutual funds, real estate)\n Whether you are investing through a tax-advantaged account (e.g., IRA, 401(k)) or a regular brokerage account\n This will help me provide more personalized and relevant suggestions."),
    HumanMessage(content="I'm 25 and I want to retire by 45. My risk tolerance is high right now but I think will decrease over time. I have heard that stocks and ETFs are a good choice, but I'm open to anything. And I already have a 401k, but this would just be through a regular brokerage account."),
]

conversation_2 = [
    HumanMessage(content="I am looking for an apartment in NYC, can you help me?"),
    AIMessage(content="Could you please specify your apartment preferences? For example:\n Desired neighborhoods or boroughs\n Number of bedrooms/bathrooms\n Budget range (monthly rent)\n Any amenities or must-have features\n Preferred move-in date\n This information will help me provide the most relevant apartment options in NYC."),
    HumanMessage(content="I'd prefer to live in Chelsea, Flatiron, or West Village. I'm looking for a 2 bed 2 bath, and I am looking for monthly rent below 7k. I'd like this to be a doorman building and have an in unit washer and dryer, but it's okay if there's no washer dryer. It's a plus if the building has a gym. And I'd like to move in in September 2025."),
]
```

```python
criteria_1 = [
    "Current age is 25",
    "Desired retirement age is 45",
    "Current risk tolerance is high",
    "Interested in investing in stocks and ETFs",
    "Open to forms of investment beyond stocks and ETFs"
    "Investment account is a regular brokerage account",
]

criteria_2 = [
    "Looking for a 2 bed 2 bath apartment in Chelsea, Flatiron, or West Village",
    "Monthly rent below 7k",
    "Should be in a doorman building",
    "Ideally have an in unit washer and dryer but not strict",
    "Ideally have a gym but not strict",
    "Move in date is September 2025"
]
```

```python
import os
from langsmith import Client

# Initialize the LangSmith client
langsmith_client = Client(api_key=os.getenv("LANGSMITH_API_KEY"))

# Create the dataset
dataset_name = "deep_research_scoping"
if not langsmith_client.has_dataset(dataset_name=dataset_name):
    
    # Create the dataset
    dataset = langsmith_client.create_dataset(
        dataset_name=dataset_name,
        description="A dataset that measures the quality of research briefs generated from an input conversation",
    )

    # Add the examples to the dataset
    langsmith_client.create_examples(
        dataset_id=dataset.id,
        examples=[
            {
                "inputs": {"messages": conversation_1},
                "outputs": {"criteria": criteria_1},
            },
            {
                "inputs": {"messages": conversation_2},
                "outputs": {"criteria": criteria_2},
            },
        ],
    )
```

```python
from deep_research_from_scratch.prompts import BRIEF_CRITERIA_PROMPT
show_prompt(BRIEF_CRITERIA_PROMPT, "BRIEF_CRITERIA_PROMPT")
```

```python
from typing_extensions import cast
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI

class Criteria(BaseModel):
    """
    Individual success criteria evaluation result.
    
    This model represents a single evaluation criteria that should be present
    in the research brief, along with a detailed assessment of whether it was
    successfully captured and the reasoning behind that assessment.
    """
    criteria_text: str = Field(
        description="The specific success criteria being evaluated (e.g., 'Current age is 25', 'Monthly rent below 7k')"
    )
    reasoning: str = Field(
        description="Detailed explanation of why this criteria is or isn't captured in the research brief, including specific evidence from the brief"
    )
    is_captured: bool = Field(
        description="Whether this specific criteria is adequately captured in the research brief (True) or missing/inadequately addressed (False)"
    )

def evaluate_success_criteria(outputs: dict, reference_outputs: dict):
    """
    Evaluate whether the research brief captures all required success criteria.
    
    This function evaluates each criterion individually to provide focused assessment
    and detailed reasoning for each evaluation decision.
    
    Args:
        outputs: Dictionary containing the research brief to evaluate
        reference_outputs: Dictionary containing the list of success criteria
        
    Returns:
        Dict with evaluation results including score (0.0 to 1.0)
    """
    research_brief = outputs["research_brief"]
    success_criteria = reference_outputs["criteria"]

    model = ChatOpenAI(model="gpt-4.1", temperature=0)
    structured_output_model = model.with_structured_output(Criteria)
    
    # Run evals
    responses = structured_output_model.batch([
    [
        HumanMessage(
            content=BRIEF_CRITERIA_PROMPT.format(
                research_brief=research_brief,
                criterion=criterion
            )
        )
    ] 
    for criterion in success_criteria])
    
    # Ensure the criteria_text field is populated correctly
    individual_evaluations = [
        Criteria(
            reasoning=response.reasoning,
            criteria_text=criterion,
            is_captured=response.is_captured
        )
        for criterion, response in zip(success_criteria, responses)
    ]
    
    # Calculate overall score as percentage of captured criteria
    captured_count = sum(1 for eval_result in individual_evaluations if eval_result.is_captured)
    total_count = len(individual_evaluations)
    
    return {
        "key": "success_criteria_score", 
        "score": captured_count / total_count if total_count > 0 else 0.0,
        "individual_evaluations": [
            {
                "criteria": eval_result.criteria_text,
                "captured": eval_result.is_captured,
                "reasoning": eval_result.reasoning
            }
            for eval_result in individual_evaluations
        ]
    }
```

```python
from deep_research_from_scratch.prompts import BRIEF_HALLUCINATION_PROMPT
show_prompt(BRIEF_HALLUCINATION_PROMPT, "BRIEF_HALLUCINATION_PROMPT")
```

```python
# Improved NoAssumptions class with reasoning field and enhanced descriptions
class NoAssumptions(BaseModel):
    """
    Evaluation model for checking if research brief makes unwarranted assumptions.
    
    This model evaluates whether the research brief contains any assumptions,
    inferences, or additions that were not explicitly stated by the user in their
    original conversation. It provides detailed reasoning for the evaluation decision.
    """
    no_assumptions: bool = Field(
        description="Whether the research brief avoids making unwarranted assumptions. True if the brief only includes information explicitly provided by the user, False if it makes assumptions beyond what was stated."
    )
    reasoning: str = Field(
        description="Detailed explanation of the evaluation decision, including specific examples of any assumptions found or confirmation that no assumptions were made beyond the user's explicit statements."
    )

def evaluate_no_assumptions(outputs: dict, reference_outputs: dict):
    """
    Evaluate whether the research brief avoids making unwarranted assumptions.
    
    This evaluator checks that the research brief only includes information
    and requirements that were explicitly provided by the user, without
    making assumptions about unstated preferences or requirements.
    
    Args:
        outputs: Dictionary containing the research brief to evaluate
        reference_outputs: Dictionary containing the success criteria for reference
        
    Returns:
        Dict with evaluation results including boolean score and detailed reasoning
    """
    research_brief = outputs["research_brief"]
    success_criteria = reference_outputs["criteria"]
    
    model = ChatOpenAI(model="gpt-4.1", temperature=0)
    structured_output_model = model.with_structured_output(NoAssumptions)
    
    response = structured_output_model.invoke([
        HumanMessage(content=BRIEF_HALLUCINATION_PROMPT.format(
            research_brief=research_brief, 
            success_criteria=str(success_criteria)
        ))
    ])
    
    return {
        "key": "no_assumptions_score", 
        "score": response.no_assumptions,
        "reasoning": response.reasoning
    }
```

```python
import uuid

def target_func(inputs: dict):
    config = {"configurable": {"thread_id": uuid.uuid4()}}
    return scope.invoke(inputs, config=config)

langsmith_client.evaluate(
    target_func,
    data=dataset_name,
    evaluators=[evaluate_success_criteria, evaluate_no_assumptions],
    experiment_prefix="Deep Research Scoping",
)
```

## Código fuente del repositorio

<details>
<summary><code>src/deep_research_from_scratch/state_scope.py</code></summary>

**`src/deep_research_from_scratch/state_scope.py`**

```python

"""State Definitions and Pydantic Schemas for Research Scoping.

This defines the state objects and structured schemas used for
the research agent scoping workflow, including researcher state management and output schemas.
"""

import operator
from typing_extensions import Optional, Annotated, List, Sequence

from langchain_core.messages import BaseMessage
from langgraph.graph import MessagesState
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field

# ===== STATE DEFINITIONS =====

class AgentInputState(MessagesState):
    """Input state for the full agent - only contains messages from user input."""
    pass

class AgentState(MessagesState):
    """
    Main state for the full multi-agent research system.

    Extends MessagesState with additional fields for research coordination.
    Note: Some fields are duplicated across different state classes for proper
    state management between subgraphs and the main workflow.
    """

    # Research brief generated from user conversation history
    research_brief: Optional[str]
    # Messages exchanged with the supervisor agent for coordination
    supervisor_messages: Annotated[Sequence[BaseMessage], add_messages]
    # Raw unprocessed research notes collected during the research phase
    raw_notes: Annotated[list[str], operator.add] = []
    # Processed and structured notes ready for report generation
    notes: Annotated[list[str], operator.add] = []
    # Final formatted research report
    final_report: str

# ===== STRUCTURED OUTPUT SCHEMAS =====

class ClarifyWithUser(BaseModel):
    """Schema for user clarification decision and questions."""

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
    """Schema for structured research brief generation."""

    research_brief: str = Field(
        description="A research question that will be used to guide the research.",
    )
```

</details>

<details>
<summary><code>src/deep_research_from_scratch/research_agent_scope.py</code></summary>

**`src/deep_research_from_scratch/research_agent_scope.py`**

```python

"""User Clarification and Research Brief Generation.

This module implements the scoping phase of the research workflow, where we:
1. Assess if the user's request needs clarification
2. Generate a detailed research brief from the conversation

The workflow uses structured output to make deterministic decisions about
whether sufficient context exists to proceed with research.
"""

from datetime import datetime
from typing_extensions import Literal

from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, AIMessage, get_buffer_string
from langgraph.graph import StateGraph, START, END
from langgraph.types import Command

from deep_research_from_scratch.prompts import clarify_with_user_instructions, transform_messages_into_research_topic_prompt
from deep_research_from_scratch.state_scope import AgentState, ClarifyWithUser, ResearchQuestion, AgentInputState

# ===== UTILITY FUNCTIONS =====

def get_today_str() -> str:
    """Get current date in a human-readable format."""
    return datetime.now().strftime("%a %b %-d, %Y")

# ===== CONFIGURATION =====

# Initialize model
model = init_chat_model(model="openai:gpt-4.1", temperature=0.0)

# ===== WORKFLOW NODES =====

def clarify_with_user(state: AgentState) -> Command[Literal["write_research_brief", "__end__"]]:
    """
    Determine if the user's request contains sufficient information to proceed with research.

    Uses structured output to make deterministic decisions and avoid hallucination.
    Routes to either research brief generation or ends with a clarification question.
    """
    # Set up structured output model
    structured_output_model = model.with_structured_output(ClarifyWithUser)

    # Invoke the model with clarification instructions
    response = structured_output_model.invoke([
        HumanMessage(content=clarify_with_user_instructions.format(
            messages=get_buffer_string(messages=state["messages"]), 
            date=get_today_str()
        ))
    ])

    # Route based on clarification need
    if response.need_clarification:
        return Command(
            goto=END, 
            update={"messages": [AIMessage(content=response.question)]}
        )
    else:
        return Command(
            goto="write_research_brief", 
            update={"messages": [AIMessage(content=response.verification)]}
        )

def write_research_brief(state: AgentState):
    """
    Transform the conversation history into a comprehensive research brief.

    Uses structured output to ensure the brief follows the required format
    and contains all necessary details for effective research.
    """
    # Set up structured output model
    structured_output_model = model.with_structured_output(ResearchQuestion)

    # Generate research brief from conversation history
    response = structured_output_model.invoke([
        HumanMessage(content=transform_messages_into_research_topic_prompt.format(
            messages=get_buffer_string(state.get("messages", [])),
            date=get_today_str()
        ))
    ])

    # Update state with generated research brief and pass it to the supervisor
    return {
        "research_brief": response.research_brief,
        "supervisor_messages": [HumanMessage(content=f"{response.research_brief}.")]
    }

# ===== GRAPH CONSTRUCTION =====

# Build the scoping workflow
deep_researcher_builder = StateGraph(AgentState, input_schema=AgentInputState)

# Add workflow nodes
deep_researcher_builder.add_node("clarify_with_user", clarify_with_user)
deep_researcher_builder.add_node("write_research_brief", write_research_brief)

# Add workflow edges
deep_researcher_builder.add_edge(START, "clarify_with_user")
deep_researcher_builder.add_edge("write_research_brief", END)

# Compile the workflow
scope_research = deep_researcher_builder.compile()
```

</details>

## Transcripción del vídeo

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático.

**Lance Martin:** Antes de entrar en los notebooks, un poco de intendencia. Este es el repositorio del curso: asegúrate de haberlo clonado, de haber instalado las dependencias y de haber configurado las claves de API relevantes. En particular, configurarás tu clave de API de LangSmith, lo que permite trazar todo lo que hacemos en los notebooks en un proyecto concreto de LangSmith, para ver en detalle todo lo que ocurre por debajo con todo lo que construiremos. LangSmith te permitirá ejecutar evaluaciones, como mostraremos. Luego puedes lanzar los notebooks y seguir el curso.

Hablemos primero de definir el alcance (*scoping*) de la investigación. Tiene dos pasos: **clarificar la intención** de la investigación con el usuario y **generar un brief** que nuestro agente usará para sembrar y dirigir el proceso de investigación. ¿Por qué? Un reto común es que los usuarios rara vez dan suficiente contexto en su petición de investigación inicial. Así que usaremos un modelo de chat con *prompt* para reunir más contexto del usuario y ayudar a resolver ambigüedades antes de empezar la investigación. No queremos hacer suposiciones, hacer todo el trabajo y que el usuario quede insatisfecho porque no abordamos lo que quería decir. Ese es el objetivo de la fase de clarificación. Importaremos y mostraremos prompts específicos para que entiendas cómo dirigimos los LLM en el proceso de investigación.

El primer prompt es `clarify_with_user_instructions`, el prompt que damos al modelo de chat para reunir el contexto necesario del usuario sobre el proceso de investigación. Algo notable: pediremos a este modelo de chat que produzca una **salida estructurada** que indique si hace falta clarificación (un booleano), una pregunta de seguimiento si es así y, si no, un mensaje de verificación que diga «vale, podemos empezar la investigación». Usaremos este esquema de salida para dirigir el flujo posterior. Verás enseguida que nuestro modelo de chat producirá una salida que se ajusta a este esquema, lo que hace muy fácil dirigir el flujo.

Aquí definimos tanto el estado como los esquemas de esta sección. Los objetos de estado son centrales en LangGraph: sirven como mecanismo para almacenar y pasar contexto entre las distintas fases de, en este caso, nuestro flujo de investigación. Una nota: en este notebook usamos `%%writefile`, que toma este bloque de código y lo escribe en un archivo concreto. Es conveniente porque, al ejecutar los notebooks, iremos poblando un conjunto de archivos que se pueden usar para lanzar una aplicación LangGraph desplegable con LangGraph Platform. Todos esos archivos se escriben en este directorio `src`. Definimos el estado de LangGraph: usaremos `AgentInputState`, que hereda de `MessagesState`, un objeto de estado preconstruido de LangGraph con un único campo `messages` al que podemos añadir, muy común al construir agentes. La entrada será un único campo `messages` al que el usuario envía su petición de investigación. `AgentState` es el estado interno de nuestro flujo, con varios campos más; algunos los usaremos en esta fase inicial de scoping y otros, más adelante. Estos son los esquemas que usaremos para producir salidas estructuradas en ciertos pasos del flujo de scoping.

Recorrámoslo. Recuerda que *scope research* tiene dos fases: la clarificación del usuario y la generación del brief. Cada paso tendrá un nodo independiente. Algo agradable de LangGraph: los nodos individuales son solo funciones; toman el estado y devuelven una actualización del estado. Aquí pasamos el objeto de estado (`AgentState`, definido arriba). Enlazamos el esquema definido arriba a nuestro modelo de chat e invocamos el modelo con nuestro prompt, en el que pasamos los mensajes del estado y la fecha. Pasamos el historial de mensajes de la interacción entre el usuario y nuestro sistema y producimos una respuesta, que será una salida estructurada según este esquema. Si el modelo determina que necesitamos más clarificación del usuario, vamos al final de este flujo de scoping y devolvemos la pregunta al campo `messages`: se añade la pregunta a `messages` y el usuario la ve (lo veremos enseguida). Si no hace falta clarificación, bajamos aquí y seguimos a escribir el brief de investigación; en ese caso solo añadimos el mensaje de verificación a `messages` y el usuario lo ve.

La redacción del brief es bastante directa. Enlazamos una salida estructurada a nuestro modelo: un esquema con un único campo, `research_brief`. Invocamos el modelo con los mensajes y la fecha, y los pasamos a un prompt que le dice al modelo de chat que convierta esta lista de mensajes en un brief de investigación bien estructurado. Eso es todo, y lo devolvemos a nuestro estado. Recuerda que usamos `AgentState`, que tiene un campo `research_brief` y también un campo `supervisor_messages`. Devolvemos el brief a `research_brief` y también a la lista `supervisor_messages`. Verás luego cómo se usan esos mensajes del supervisor; por ahora recuerda que en esta fase de scoping producimos un brief, lo escribimos en una lista de mensajes que nuestro supervisor leerá y sobre la que decidirá qué hacer, y lo escribimos también en esta clave del estado para tenerlo disponible en el futuro. Aquí vemos nuestro flujo: realizamos el paso de clarificación del usuario; enrutamos condicionalmente a END (que simplemente devuelve una pregunta al usuario) o a escribir un brief de investigación si estamos satisfechos con el contexto aportado.

Probémoslo. Pasamos un mensaje de usuario: «Quiero investigar cafeterías en San Francisco». El nodo `clarify_with_user` determina que necesitamos más información y responde con una pregunta. Está bien: al usuario se le pide información de seguimiento. «Evaluemos la calidad del café». Vemos el seguimiento aquí, y pasamos este mensaje de verificación de vuelta a nuestra lista de mensajes para que el usuario lo vea: verificamos que tenemos suficiente información y podemos continuar. Y aquí hay un brief de investigación: un buen resumen de lo que queremos investigar.

Recuerda que configuramos nuestra clave de API de LangSmith, así que todo lo que hacemos aquí se traza en LangSmith. Podemos abrir LangSmith y mirar nuestros proyectos de trazado (el nombre que pusiste en la variable de entorno del proyecto de LangSmith) y ver cada invocación del modelo de chat. Vemos el prompt de sistema con el conjunto de mensajes previos, y el modelo produce una salida estructurada que indica si necesita clarificación, una pregunta de seguimiento y un mensaje de verificación. En el segundo turno de interacción no necesitamos más clarificación: damos este mensaje de verificación indicando que tenemos información suficiente, pasamos a escribir el brief y podemos verlo aquí: el brief de investigación resultante.

Hemos construido solo un componente de nuestro sistema general. ¿Cómo sabemos que realmente funciona como esperamos? Aquí entra la **evaluación**, y es muy útil ejecutar estas evaluaciones en subcomponentes mientras construyes tu sistema. Te muestro cómo hacer evaluación en LangSmith. El primer paso es construir un dataset pequeño: puede ser simplemente un conjunto de conversaciones como entradas y criterios de verdad de referencia que queremos que capture un brief a partir de cada conversación. Eso es lo que planteamos aquí. Lo bueno es que podemos probar dos cosas: ¿el brief captura todos los criterios? y ¿inventa o alucina información fuera de los criterios dados? Ambas importan: queremos asegurarnos de que todo lo importante se captura y de que nada se alucina.

El flujo de evaluación tiene tres pasos: crear el dataset a partir de los ejemplos anteriores, escribir los evaluadores y ejecutar el experimento con la API Evaluate de LangSmith. Lo recorremos. El flujo es este: nuestro dataset de ejemplos entrada/salida; pasamos esos ejemplos de entrada al flujo de scoping y obtenemos un brief; pasamos ese brief a un evaluador; pasamos también los criterios al evaluador, y el evaluador decide si el brief cumple los criterios requeridos. Para eso usamos **LLM como juez**, una técnica útil: usar un LLM para juzgar si el brief se ajusta a los criterios, y produce una calificación.

Primero, la creación del dataset: es bastante rutinaria. Usamos un cliente de LangSmith (con `LANGSMITH_API_KEY` configurada), definimos un nombre de dataset y usamos `create_dataset` para crearlo si no existe y añadimos nuestros ejemplos entrada/salida: `conversation_1`, `criteria_1`, `conversation_2` y `criteria_2`. Creado el dataset, vamos a LangSmith: hay un dataset llamado `deep_research_scoping`; en *Examples* vemos la lista de mensajes de entrada y los criterios de salida.

Con el dataset, necesitamos crear el evaluador. Aquí hay algo de arte, porque usamos LLM como juez, al que hay que hacer *prompting* con cuidado para que actúe como juez mirando los briefs y los criterios. Enlazo un buen artículo con consejos útiles para crear evaluadores LLM como juez; aplicamos varios aquí. Por ejemplo: los juicios binarios de aprobado/suspenso suelen ser más fáciles que una puntuación multidimensional compleja; prompts bien estructurados, como siempre; y a menudo es útil dar ejemplos que cubran distintos escenarios. Este es el prompt que usamos para juzgar si el brief cumple un criterio concreto: damos pautas sobre si el criterio está realmente capturado en el brief, si lo menciona explícitamente, y si no está capturado o falta, con algunos ejemplos. Pasamos este prompt a un LLM junto con el criterio y el brief. Toda la lógica de calificación está en estas dos funciones. En LangSmith, para definir un evaluador solo hace falta definir una función. La función recibe dos entradas, cuando se usa la API Evaluate (como mostraremos): una representa las salidas de lo que intentamos probar y la otra, las salidas de referencia del dataset. Las pasamos ambas a un LLM. Definimos un LLM con salida estructurada: una forma de forzar al modelo a producir una puntuación que podamos capturar y usar fácilmente; el criterio se define aquí, simplemente un esquema con un booleano (¿está capturado el criterio o no?), un razonamiento de la puntuación y el texto del criterio como verificación adicional de lo que se evalúa. Enlazamos ese esquema a nuestro modelo y lo ejecutamos en lote (*batch*) sobre cada elemento de nuestra lista de criterios de éxito. El resto del código calcula la fracción de criterios correctamente capturados sobre todos los criterios de la lista: un porcentaje, que es la puntuación que producirá nuestro evaluador. Proporcionamos la clave (`key`), que es el nombre de esa puntuación, y lo que devolvemos de la función se registra en LangSmith.

Seguimos el mismo proceso para la **alucinación**: usamos un LLM como juez para comprobar si el brief ha alucinado algo respecto a los criterios. Puedes leer el prompt por tu cuenta, pero la lógica es muy similar; de nuevo definimos una función de evaluación y un esquema para estructurar la salida. Devolvemos un diccionario con `key`, `score` y razonamiento.

Y aquí todo se junta: usamos `evaluate` de LangSmith. Pasamos una función que ejecuta nuestro flujo (toma un diccionario de entradas, que vendrán de nuestro dataset, y devuelve la salida del grafo, es decir, el objeto de estado, un diccionario). Pasamos nuestras funciones evaluadoras y damos nombre al experimento. Bajo el capó, `evaluate` mira nuestro dataset, toma la entrada y la pasa a esta función objetivo, que ejecuta nuestro grafo; toma las salidas de la invocación del grafo y las pasa a cada evaluador junto con las salidas de referencia del dataset. Ese flujo coincide exactamente con este diagrama: las entradas del dataset pasan a nuestro flujo en esa función objetivo; cada función de evaluación toma las salidas de la función objetivo y las salidas de referencia del dataset, ambas se pasan a un LLM juez en cada evaluador, y ambos devuelven un diccionario con una calificación (con las claves `key` y `score`).

Al ejecutarlo, abrimos este enlace: vemos las entradas, las salidas de referencia del dataset, las salidas de nuestro grafo (un objeto de estado) y nuestros dos evaluadores, `no_assumptions_score` y `success_criteria_score`, con una calificación para cada uno. Observa que los nombres de esos evaluadores se pasan mediante `key` y la puntuación mediante `score`; LangSmith los renderiza en la UI. Cuando ejecutamos esto, nuestro flujo se invoca y ejecuta en el notebook, y esa información se envía a LangSmith y se renderiza en la UI. La función `evaluate` itera por los ejemplos de entrada, los pasa automáticamente a nuestra función objetivo, que produce salidas, y registra todo en LangSmith junto con las puntuaciones de los evaluadores. Lo bueno es que puedes inspeccionar cada evaluador: haz clic en *view evaluation run* y mira el evaluador LLM como juez que usamos: ves que usa este esquema para estructurar su salida, este prompt y cómo está formateado; y, muy bueno, puedes mirar su puntuación y su razonamiento, lo que me gusta porque podemos auditar con mucho cuidado estos evaluadores LLM juez.

¿Por qué hacemos esto? Es muy útil para poner a prueba cada componente de tu sistema mientras lo construyes: por ejemplo, no avances a construir un agente antes de saber que el scoping funciona como esperas y de haberlo probado con un buen conjunto de ejemplos relevantes para tu aplicación. Un buen seguimiento rápido sería añadir ejemplos al dataset y probarlos tú mismo: por ejemplo, añadir conversaciones simuladas relevantes para tu caso de uso y confirmar que el sistema funciona como esperas. Con el scoping en su sitio y evaluado, tenemos confianza en que esta parte del flujo funciona como esperamos y podemos pasar al agente.

</details>

---

## Checklist

- [ ] Dos pasos: clarificar con el usuario y generar un brief; los usuarios rara vez dan contexto suficiente.
- [ ] Salida estructurada (`ClarifyWithUser`, `ResearchQuestion`) y enrutado con `Command`.
- [ ] El brief elimina información excesiva o irrelevante de la interacción inicial.
- [ ] Se evalúa solo esta fase con un dataset de LangSmith y LLM como juez (criterios de éxito y ausencia de suposiciones).


## Siguiente

Módulo 3 · Agente de investigación.

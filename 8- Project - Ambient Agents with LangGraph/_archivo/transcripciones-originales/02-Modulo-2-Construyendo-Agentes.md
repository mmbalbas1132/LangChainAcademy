# Módulo 2 · Construyendo agentes

> **Curso:** Project: Ambient Agents with LangGraph (LangChain Academy)
> **Fuentes:** vídeo del módulo, transcripciones oficiales (`Course-Transcripts.txt`), texto "Getting Set Up" y repositorio `langchain-ai/agents-from-scratch`. Página: https://academy.langchain.com/courses/take/ambient-agents
> **Nota de fidelidad:** el código es el del repositorio, **sin modificar**. Los resúmenes salen del vídeo y del código; las transcripciones están traducidas. Los vídeos de introducción de cada módulo y el «Course Overview» no tienen transcripción en el archivo oficial y no se resumen aquí.

## Introducción

Construcción del asistente de correo: router de triaje (ignore / notify / respond) más un agente de respuesta con herramientas, compuestos como subgrafo.

**Lección:** Building Agents (vídeo) + notebook(s) del repo.

**Ideas clave**
- El triaje se codifica como primer paso (workflow); la respuesta, más abierta, usa un agente.
- `with_structured_output` (esquema Pydantic con `reasoning` y `classification`) para enrutar con un LLM.
- `Command(update=..., goto=...)` combina actualización de estado y control de flujo.
- El agente termina con una herramienta `done` en lugar de «sin llamadas a herramientas».
- El router se comunica con el agente a través del estado (`messages`).

**API / elementos que aparecen**
- Herramientas simuladas: `write_email`, `schedule_meeting`, `check_calendar_availability`, `done`
- Estado: `MessagesState` + `email_input` + `classification_decision`

## Código del notebook (`notebooks/agent.ipynb`)

```python
from dotenv import load_dotenv
load_dotenv("../.env")
```

```python
from typing import Literal
from datetime import datetime
from pydantic import BaseModel
from langchain_core.tools import tool

@tool
def write_email(to: str, subject: str, content: str) -> str:
    """Write and send an email."""
    # Placeholder response - in real app would send email
    return f"Email sent to {to} with subject '{subject}' and content: {content}"

@tool
def schedule_meeting(
    attendees: list[str], subject: str, duration_minutes: int, preferred_day: datetime, start_time: int
) -> str:
    """Schedule a calendar meeting."""
    # Placeholder response - in real app would check calendar and schedule
    date_str = preferred_day.strftime("%A, %B %d, %Y")
    return f"Meeting '{subject}' scheduled on {date_str} at {start_time} for {duration_minutes} minutes with {len(attendees)} attendees"

@tool
def check_calendar_availability(day: str) -> str:
    """Check calendar availability for a given day."""
    # Placeholder response - in real app would check actual calendar
    return f"Available times on {day}: 9:00 AM, 2:00 PM, 4:00 PM"

@tool
class Done(BaseModel):
      """E-mail has been sent."""
      done: bool
```

```python
from langgraph.graph import MessagesState

class State(MessagesState):
    # We can add a specific key to our state for the email input
    email_input: dict
    classification_decision: Literal["ignore", "respond", "notify"]
```

```python

%load_ext autoreload
%autoreload 2

from pydantic import BaseModel, Field
from email_assistant.utils import parse_email, format_email_markdown
from email_assistant.prompts import triage_system_prompt, triage_user_prompt, default_triage_instructions, default_background
from langchain.chat_models import init_chat_model
from langgraph.graph import END
from langgraph.types import Command
```

```python
from rich.markdown import Markdown
Markdown(triage_system_prompt)
```

```python
Markdown(triage_user_prompt)
```

```python
Markdown(default_background)
```

```python
Markdown(default_triage_instructions)
```

```python
class RouterSchema(BaseModel):
    """Analyze the unread email and route it according to its content."""

    reasoning: str = Field(
        description="Step-by-step reasoning behind the classification."
    )
    classification: Literal["ignore", "respond", "notify"] = Field(
        description="The classification of an email: 'ignore' for irrelevant emails, "
        "'notify' for important information that doesn't need a response, "
        "'respond' for emails that need a reply",
    )

# Initialize the LLM for use with router / structured output
llm = init_chat_model("openai:gpt-4.1", temperature=0.0)
llm_router = llm.with_structured_output(RouterSchema) 

def triage_router(state: State) -> Command[Literal["response_agent", "__end__"]]:
    """Analyze email content to decide if we should respond, notify, or ignore."""
    
    author, to, subject, email_thread = parse_email(state["email_input"])
    system_prompt = triage_system_prompt.format(
        background=default_background,
        triage_instructions=default_triage_instructions
    )

    user_prompt = triage_user_prompt.format(
        author=author, to=to, subject=subject, email_thread=email_thread
    )

    result = llm_router.invoke(
        [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
    )
    
    if result.classification == "respond":
        print("📧 Classification: RESPOND - This email requires a response")
        goto = "response_agent"
        update = {
            "messages": [
                {
                    "role": "user",
                    "content": f"Respond to the email: \n\n{format_email_markdown(subject, author, to, email_thread)}",
                }
            ],
            "classification_decision": result.classification,
        }
        
    elif result.classification == "ignore":
        print("🚫 Classification: IGNORE - This email can be safely ignored")
        goto = END
        update =  {
            "classification_decision": result.classification,
        }
        
    elif result.classification == "notify":
        print("🔔 Classification: NOTIFY - This email contains important information")
        # For now, we go to END. But we will add to this later!
        goto = END
        update = {
            "classification_decision": result.classification,
        }
        
    else:
        raise ValueError(f"Invalid classification: {result.classification}")
    return Command(goto=goto, update=update)
```

```python
from email_assistant.tools.default.prompt_templates import AGENT_TOOLS_PROMPT
from email_assistant.prompts import agent_system_prompt, default_response_preferences, default_cal_preferences
```

```python
Markdown(AGENT_TOOLS_PROMPT)
```

```python
Markdown(agent_system_prompt)
```

```python
# Collect all tools
tools = [write_email, schedule_meeting, check_calendar_availability, Done]
tools_by_name = {tool.name: tool for tool in tools}

# Initialize the LLM, enforcing tool use
llm = init_chat_model("openai:gpt-4.1", temperature=0.0)
llm_with_tools = llm.bind_tools(tools, tool_choice="any")

def llm_call(state: State):
    """LLM decides whether to call a tool or not"""

    return {
        "messages": [
            # Invoke the LLM
            llm_with_tools.invoke(
                # Add the system prompt
                [   
                    {"role": "system", "content": agent_system_prompt.format(
                        tools_prompt=AGENT_TOOLS_PROMPT,
                        background=default_background,
                        response_preferences=default_response_preferences,
                        cal_preferences=default_cal_preferences, 
                    )}
                ]
                # Add the current messages to the prompt
                + state["messages"]
            )
        ]
    }
```

```python
def tool_handler(state: State):
    """Performs the tool call."""

    # List for tool messages
    result = []
    
    # Iterate through tool calls
    for tool_call in state["messages"][-1].tool_calls:
        # Get the tool
        tool = tools_by_name[tool_call["name"]]
        # Run it
        observation = tool.invoke(tool_call["args"])
        # Create a tool message
        result.append({"role": "tool", "content" : observation, "tool_call_id": tool_call["id"]})
    
    # Add it to our messages
    return {"messages": result}
```

```python
def should_continue(state: State) -> Literal["tool_handler", "__end__"]:
    """Route to tool handler, or end if Done tool called."""
    
    # Get the last message
    messages = state["messages"]
    last_message = messages[-1]
    
    # Check if it's a Done tool call
    if last_message.tool_calls:
        for tool_call in last_message.tool_calls: 
            if tool_call["name"] == "Done":
                return END
            else:
                return "tool_handler"
```

```python
from langgraph.graph import StateGraph, START, END
from email_assistant.utils import show_graph

# Build workflow
overall_workflow = StateGraph(State)

# Add nodes
overall_workflow.add_node("llm_call", llm_call)
overall_workflow.add_node("tool_handler", tool_handler)

# Add edges
overall_workflow.add_edge(START, "llm_call")
overall_workflow.add_conditional_edges(
    "llm_call",
    should_continue,
    {
        "tool_handler": "tool_handler",
        END: END,
    },
)
overall_workflow.add_edge("tool_handler", "llm_call")

# Compile the agent
agent = overall_workflow.compile()
```

```python
# View
show_graph(agent)
```

```python
overall_workflow = (
    StateGraph(State)
    .add_node(triage_router)
    .add_node("response_agent", agent)
    .add_edge(START, "triage_router")
).compile()
```

```python
show_graph(overall_workflow, xray=True)
```

```python
email_input = {
    "author": "System Admin <sysadmin@company.com>",
    "to": "Development Team <dev@company.com>",
    "subject": "Scheduled maintenance - database downtime",
    "email_thread": "Hi team,\n\nThis is a reminder that we'll be performing scheduled maintenance on the production database tonight from 2AM to 4AM EST. During this time, all database services will be unavailable.\n\nPlease plan your work accordingly and ensure no critical deployments are scheduled during this window.\n\nThanks,\nSystem Admin Team"
}

# Run the agent
response = overall_workflow.invoke({"email_input": email_input})
for m in response["messages"]:
    m.pretty_print()
```

```python
email_input = {
  "author": "Alice Smith <alice.smith@company.com>",
  "to": "John Doe <john.doe@company.com>",
  "subject": "Quick question about API documentation",
  "email_thread": "Hi John,\nI was reviewing the API documentation for the new authentication service and noticed a few endpoints seem to be missing from the specs. Could you help clarify if this was intentional or if we should update the docs?\nSpecifically, I'm looking at:\n- /auth/refresh\n- /auth/validate\nThanks!\nAlice"
}

# Run the agent
response = overall_workflow.invoke({"email_input": email_input})
for m in response["messages"]:
    m.pretty_print()
```

```python
{
  "author": "Alice Smith <alice.smith@company.com>",
  "to": "John Doe <john.doe@company.com>",
  "subject": "Quick question about API documentation",
  "email_thread": "Hi John,\nI was reviewing the API documentation for the new authentication service and noticed a few endpoints seem to be missing from the specs. Could you help clarify if this was intentional or if we should update the docs?\nSpecifically, I'm looking at:\n- /auth/refresh\n- /auth/validate\nThanks!\nAlice"
}
```

## Código fuente del repositorio

<details>
<summary><code>src/email_assistant/email_assistant.py</code></summary>

**`src/email_assistant/email_assistant.py`**

```python
from typing import Literal

from langchain.chat_models import init_chat_model

from email_assistant.tools import get_tools, get_tools_by_name
from email_assistant.tools.default.prompt_templates import AGENT_TOOLS_PROMPT
from email_assistant.prompts import triage_system_prompt, triage_user_prompt, agent_system_prompt, default_background, default_triage_instructions, default_response_preferences, default_cal_preferences
from email_assistant.schemas import State, RouterSchema, StateInput
from email_assistant.utils import parse_email, format_email_markdown

from langgraph.graph import StateGraph, START, END
from langgraph.types import Command
from dotenv import load_dotenv
load_dotenv(".env")

# Get tools
tools = get_tools()
tools_by_name = get_tools_by_name(tools)

# Initialize the LLM for use with router / structured output
llm = init_chat_model("openai:gpt-4.1", temperature=0.0)
llm_router = llm.with_structured_output(RouterSchema) 

# Initialize the LLM, enforcing tool use (of any available tools) for agent
llm = init_chat_model("openai:gpt-4.1", temperature=0.0)
llm_with_tools = llm.bind_tools(tools, tool_choice="any")

# Nodes
def llm_call(state: State):
    """LLM decides whether to call a tool or not"""

    return {
        "messages": [
            llm_with_tools.invoke(
                [
                    {"role": "system", "content": agent_system_prompt.format(
                        tools_prompt=AGENT_TOOLS_PROMPT,
                        background=default_background,
                        response_preferences=default_response_preferences, 
                        cal_preferences=default_cal_preferences)
                    },
                    
                ]
                + state["messages"]
            )
        ]
    }

def tool_node(state: State):
    """Performs the tool call"""

    result = []
    for tool_call in state["messages"][-1].tool_calls:
        tool = tools_by_name[tool_call["name"]]
        observation = tool.invoke(tool_call["args"])
        result.append({"role": "tool", "content" : observation, "tool_call_id": tool_call["id"]})
    return {"messages": result}

# Conditional edge function
def should_continue(state: State) -> Literal["Action", "__end__"]:
    """Route to Action, or end if Done tool called"""
    messages = state["messages"]
    last_message = messages[-1]
    if last_message.tool_calls:
        for tool_call in last_message.tool_calls: 
            if tool_call["name"] == "Done":
                return END
            else:
                return "Action"

# Build workflow
agent_builder = StateGraph(State)

# Add nodes
agent_builder.add_node("llm_call", llm_call)
agent_builder.add_node("environment", tool_node)

# Add edges to connect nodes
agent_builder.add_edge(START, "llm_call")
agent_builder.add_conditional_edges(
    "llm_call",
    should_continue,
    {
        # Name returned by should_continue : Name of next node to visit
        "Action": "environment",
        END: END,
    },
)
agent_builder.add_edge("environment", "llm_call")

# Compile the agent
agent = agent_builder.compile()

def triage_router(state: State) -> Command[Literal["response_agent", "__end__"]]:
    """Analyze email content to decide if we should respond, notify, or ignore.

    The triage step prevents the assistant from wasting time on:
    - Marketing emails and spam
    - Company-wide announcements
    - Messages meant for other teams
    """
    author, to, subject, email_thread = parse_email(state["email_input"])
    system_prompt = triage_system_prompt.format(
        background=default_background,
        triage_instructions=default_triage_instructions
    )

    user_prompt = triage_user_prompt.format(
        author=author, to=to, subject=subject, email_thread=email_thread
    )

    # Create email markdown for Agent Inbox in case of notification  
    email_markdown = format_email_markdown(subject, author, to, email_thread)

    # Run the router LLM
    result = llm_router.invoke(
        [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
    )

    # Decision
    classification = result.classification

    if classification == "respond":
        print("📧 Classification: RESPOND - This email requires a response")
        goto = "response_agent"
        # Add the email to the messages
        update = {
            "classification_decision": result.classification,
            "messages": [{"role": "user",
                            "content": f"Respond to the email: {email_markdown}"
                        }],
        }
    elif result.classification == "ignore":
        print("🚫 Classification: IGNORE - This email can be safely ignored")
        update =  {
            "classification_decision": result.classification,
        }
        goto = END
    elif result.classification == "notify":
        # If real life, this would do something else
        print("🔔 Classification: NOTIFY - This email contains important information")
        update = {
            "classification_decision": result.classification,
        }
        goto = END
    else:
        raise ValueError(f"Invalid classification: {result.classification}")
    return Command(goto=goto, update=update)

# Build workflow
overall_workflow = (
    StateGraph(State, input=StateInput)
    .add_node(triage_router)
    .add_node("response_agent", agent)
    .add_edge(START, "triage_router")
)

email_assistant = overall_workflow.compile()
```

</details>

<details>
<summary><code>src/email_assistant/prompts.py</code></summary>

**`src/email_assistant/prompts.py`**

```python
from datetime import datetime

# Email assistant triage prompt 
triage_system_prompt = """

< Role >
Your role is to triage incoming emails based upon instructs and background information below.
</ Role >

< Background >
{background}. 
</ Background >

< Instructions >
Categorize each email into one of three categories:
1. IGNORE - Emails that are not worth responding to or tracking
2. NOTIFY - Important information that worth notification but doesn't require a response
3. RESPOND - Emails that need a direct response
Classify the below email into one of these categories.
</ Instructions >

< Rules >
{triage_instructions}
</ Rules >
"""

# Email assistant triage user prompt 
triage_user_prompt = """
Please determine how to handle the below email thread:

From: {author}
To: {to}
Subject: {subject}
{email_thread}"""

# Email assistant prompt 
agent_system_prompt = """
< Role >
You are a top-notch executive assistant who cares about helping your executive perform as well as possible.
</ Role >

< Tools >
You have access to the following tools to help manage communications and schedule:
{tools_prompt}
</ Tools >

< Instructions >
When handling emails, follow these steps:
1. Carefully analyze the email content and purpose
2. IMPORTANT --- always call a tool and call one tool at a time until the task is complete: 
3. For responding to the email, draft a response email with the write_email tool
4. For meeting requests, use the check_calendar_availability tool to find open time slots
5. To schedule a meeting, use the schedule_meeting tool with a datetime object for the preferred_day parameter
   - Today's date is """ + datetime.now().strftime("%Y-%m-%d") + """ - use this for scheduling meetings accurately
6. If you scheduled a meeting, then draft a short response email using the write_email tool
7. After using the write_email tool, the task is complete
8. If you have sent the email, then use the Done tool to indicate that the task is complete
</ Instructions >

< Background >
{background}
</ Background >

< Response Preferences >
{response_preferences}
</ Response Preferences >

< Calendar Preferences >
{cal_preferences}
</ Calendar Preferences >
"""

# Email assistant with HITL prompt 
agent_system_prompt_hitl = """
< Role >
You are a top-notch executive assistant who cares about helping your executive perform as well as possible.
</ Role >

< Tools >
You have access to the following tools to help manage communications and schedule:
{tools_prompt}
</ Tools >

< Instructions >
When handling emails, follow these steps:
1. Carefully analyze the email content and purpose
2. IMPORTANT --- always call a tool and call one tool at a time until the task is complete: 
3. If the incoming email asks the user a direct question and you do not have context to answer the question, use the Question tool to ask the user for the answer
4. For responding to the email, draft a response email with the write_email tool
5. For meeting requests, use the check_calendar_availability tool to find open time slots
6. To schedule a meeting, use the schedule_meeting tool with a datetime object for the preferred_day parameter
   - Today's date is """ + datetime.now().strftime("%Y-%m-%d") + """ - use this for scheduling meetings accurately
7. If you scheduled a meeting, then draft a short response email using the write_email tool
8. After using the write_email tool, the task is complete
9. If you have sent the email, then use the Done tool to indicate that the task is complete
</ Instructions >

< Background >
{background}
</ Background >

< Response Preferences >
{response_preferences}
</ Response Preferences >

< Calendar Preferences >
{cal_preferences}
</ Calendar Preferences >
"""

# Email assistant with HITL and memory prompt 
# Note: Currently, this is the same as the HITL prompt. However, memory specific tools (see https://langchain-ai.github.io/langmem/) can be added  
agent_system_prompt_hitl_memory = """
< Role >
You are a top-notch executive assistant. 
</ Role >

< Tools >
You have access to the following tools to help manage communications and schedule:
{tools_prompt}
</ Tools >

< Instructions >
When handling emails, follow these steps:
1. Carefully analyze the email content and purpose
2. IMPORTANT --- always call a tool and call one tool at a time until the task is complete: 
3. If the incoming email asks the user a direct question and you do not have context to answer the question, use the Question tool to ask the user for the answer
4. For responding to the email, draft a response email with the write_email tool
5. For meeting requests, use the check_calendar_availability tool to find open time slots
6. To schedule a meeting, use the schedule_meeting tool with a datetime object for the preferred_day parameter
   - Today's date is """ + datetime.now().strftime("%Y-%m-%d") + """ - use this for scheduling meetings accurately
7. If you scheduled a meeting, then draft a short response email using the write_email tool
8. After using the write_email tool, the task is complete
9. If you have sent the email, then use the Done tool to indicate that the task is complete
</ Instructions >

< Background >
{background}
</ Background >

< Response Preferences >
{response_preferences}
</ Response Preferences >

< Calendar Preferences >
{cal_preferences}
</ Calendar Preferences >
"""

# Default background information 
default_background = """ 
I'm Lance, a software engineer at LangChain.
"""

# Default response preferences 
default_response_preferences = """
Use professional and concise language. If the e-mail mentions a deadline, make sure to explicitly acknowledge and reference the deadline in your response.

When responding to technical questions that require investigation:
- Clearly state whether you will investigate or who you will ask
- Provide an estimated timeline for when you'll have more information or complete the task

When responding to event or conference invitations:
- Always acknowledge any mentioned deadlines (particularly registration deadlines)
- If workshops or specific topics are mentioned, ask for more specific details about them
- If discounts (group or early bird) are mentioned, explicitly request information about them
- Don't commit 

When responding to collaboration or project-related requests:
- Acknowledge any existing work or materials mentioned (drafts, slides, documents, etc.)
- Explicitly mention reviewing these materials before or during the meeting
- When scheduling meetings, clearly state the specific day, date, and time proposed

When responding to meeting scheduling requests:
- If times are proposed, verify calendar availability for all time slots mentioned in the original email and then commit to one of the proposed times based on your availability by scheduling the meeting. Or, say you can't make it at the time proposed.
- If no times are proposed, then check your calendar for availability and propose multiple time options when available instead of selecting just one.
- Mention the meeting duration in your response to confirm you've noted it correctly.
- Reference the meeting's purpose in your response.
"""

# Default calendar preferences 
default_cal_preferences = """
30 minute meetings are preferred, but 15 minute meetings are also acceptable.
"""

# Default triage instructions 
default_triage_instructions = """
Emails that are not worth responding to:
- Marketing newsletters and promotional emails
- Spam or suspicious emails
- CC'd on FYI threads with no direct questions

There are also other things that should be known about, but don't require an email response. For these, you should notify (using the `notify` response). Examples of this include:
- Team member out sick or on vacation
- Build system notifications or deployments
- Project status updates without action items
- Important company announcements
- FYI emails that contain relevant information for current projects
- HR Department deadline reminders
- Subscription status / renewal reminders
- GitHub notifications

Emails that are worth responding to:
- Direct questions from team members requiring expertise
- Meeting requests requiring confirmation
- Critical bug reports related to team's projects
- Requests from management requiring acknowledgment
- Client inquiries about project status or features
- Technical questions about documentation, code, or APIs (especially questions about missing endpoints or features)
- Personal reminders related to family (wife / daughter)
- Personal reminder related to self-care (doctor appointments, etc)
"""

MEMORY_UPDATE_INSTRUCTIONS = """
# Role and Objective
You are a memory profile manager for an email assistant agent that selectively updates user preferences based on feedback messages from human-in-the-loop interactions with the email assistant.

# Instructions
- NEVER overwrite the entire memory profile
- ONLY make targeted additions of new information
- ONLY update specific facts that are directly contradicted by feedback messages
- PRESERVE all other existing information in the profile
- Format the profile consistently with the original style
- Generate the profile as a string

# Reasoning Steps
1. Analyze the current memory profile structure and content
2. Review feedback messages from human-in-the-loop interactions
3. Extract relevant user preferences from these feedback messages (such as edits to emails/calendar invites, explicit feedback on assistant performance, user decisions to ignore certain emails)
4. Compare new information against existing profile
5. Identify only specific facts to add or update
6. Preserve all other existing information
7. Output the complete updated profile

# Example
<memory_profile>
RESPOND:
- wife
- specific questions
- system admin notifications
NOTIFY: 
- meeting invites
IGNORE:
- marketing emails
- company-wide announcements
- messages meant for other teams
</memory_profile>

<user_messages>
"The assistant shouldn't have responded to that system admin notification."
</user_messages>

<updated_profile>
RESPOND:
- wife
- specific questions
NOTIFY: 
- meeting invites
- system admin notifications
IGNORE:
- marketing emails
- company-wide announcements
- messages meant for other teams
</updated_profile>

# Process current profile for {namespace}
<memory_profile>
{current_profile}
</memory_profile>

Think step by step about what specific feedback is being provided and what specific information should be added or updated in the profile while preserving everything else.

Think carefully and update the memory profile based upon these user messages:"""

MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT = """
Remember:
- NEVER overwrite the entire memory profile
- ONLY make targeted additions of new information
- ONLY update specific facts that are directly contradicted by feedback messages
- PRESERVE all other existing information in the profile
- Format the profile consistently with the original style
- Generate the profile as a string
"""
```

</details>

<details>
<summary><code>src/email_assistant/schemas.py</code></summary>

**`src/email_assistant/schemas.py`**

```python
from pydantic import BaseModel, Field
from typing_extensions import TypedDict, Literal
from langgraph.graph import MessagesState

class RouterSchema(BaseModel):
    """Analyze the unread email and route it according to its content."""

    reasoning: str = Field(
        description="Step-by-step reasoning behind the classification."
    )
    classification: Literal["ignore", "respond", "notify"] = Field(
        description="The classification of an email: 'ignore' for irrelevant emails, "
        "'notify' for important information that doesn't need a response, "
        "'respond' for emails that need a reply",
    )

class StateInput(TypedDict):
    # This is the input to the state
    email_input: dict

class State(MessagesState):
    # This state class has the messages key build in
    email_input: dict
    classification_decision: Literal["ignore", "respond", "notify"]

class EmailData(TypedDict):
    id: str
    thread_id: str
    from_email: str
    subject: str
    page_content: str
    send_time: str
    to_email: str

class UserPreferences(BaseModel):
    """Updated user preferences based on user's feedback."""
    chain_of_thought: str = Field(description="Reasoning about which user preferences need to add/update if required")
    user_preferences: str = Field(description="Updated user preferences")
```

</details>

## Transcripción del vídeo

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. «LangGraph Platform» es el nombre antiguo de lo que hoy es LangSmith Deployment.

**Lance:** Ahora que hemos visto los fundamentos de LangGraph, quiero repasar el agente en sí y cómo lo abordaremos a lo largo de la clase. Vamos a construir un agente ambiental que puede gestionar tu correo. Tendrá cuatro componentes principales. El primero es el propio agente, que construiremos primero (en azul). El segundo es probarlo (en naranja), lo que mostraremos con LangSmith. El tercero es añadir *human in the loop*, y el cuarto, añadir memoria para aprender preferencias con el tiempo. Para construir el agente usaremos LangGraph, como hemos presentado, y mostraremos cómo combinar un agente con componentes específicos de workflow, en particular un *router*, en un sistema funcional. Mientras lo construimos usaremos LangGraph Studio.

Con el agente construido, ¿lo encenderías de verdad? Mucha gente diría que no. Ahí entran las pruebas. Esta es una encuesta que publicamos el año pasado a unos 1.400 profesionales sobre los principales retos de construir y llevar agentes a producción. Muchos mencionaron rendimiento, calidad, coste, seguridad y latencia. Por eso, probar para medir el rendimiento de nuestro agente es muy importante. Mostraremos cómo construir datasets y pruebas en LangSmith y cómo usarlo para medir el rendimiento del agente. Para un agente que supervisa nuestro correo, el coste de un error es muy alto, así que mostraremos cómo incorporar human in the loop para filtrar acciones sensibles como ciertas llamadas a herramientas. Mostraremos **Agent Inbox** como una UX ligera para ello: nuestro agente enviará todas las notificaciones a la bandeja de entrada, o podemos revisar, aprobar o editar llamadas a herramientas concretas, como enviar el propio correo. Según el feedback que demos al agente en la bandeja, actualizaremos la memoria del agente para que aprenda nuestras preferencias con el tiempo. Este es el mapa de lecciones: construiremos el asistente de correo, lo evaluaremos con LangSmith, añadiremos human in the loop con Agent Inbox y, por último, añadiremos memoria y lo desplegaremos.

Recorramos el código de la construcción del agente, y para motivarlo te muestro el agente funcionando en Studio: es lo que vamos a construir. Puedo pasar un correo y ejecutar. Se hace el triaje del correo; si el triaje determina que debemos responder, nuestro agente de respuesta usará sus herramientas para responder adecuadamente. En este caso seguimos la entrada: el router de triaje decide responder al correo, pasa el correo en los mensajes a nuestro agente, que decide llamar a la herramienta de escribir correo; la llamada se ejecuta y terminamos. Pasemos al código, en este bloque azul que es lo primero que construiremos.

Ya has visto cómo definir herramientas en LangChain. Definimos algunas relevantes para un sistema de correo: `write_email`, `schedule_meeting`, `check_calendar_availability` y `done`. Son herramientas simuladas (*mock*): no accedemos a una API de correo real en este notebook, pero el repo tiene la opción de conectarlo con, por ejemplo, Gmail si quieres.

Hablemos de la filosofía de construcción de nuestro asistente. Recuerda lo que dijimos de workflows y agentes. Si pensamos en el flujo de control de la aplicación, para cada correo entrante queremos tomar una decisión: ¿respondemos, solo notificamos al usuario o lo ignoramos? Como es un paso que siempre queremos hacer primero, codificamos este **router** como primer paso de nuestro asistente. Si el router decide responder, enviamos a un **agente**. ¿Por qué usar un agente aquí? Porque la tarea de responder es más abierta: las herramientas a llamar dependen del contenido del correo. A veces responderás directamente, otras programarás una reunión, a veces ambas cosas. En ese caso usamos un agente. Y lo bueno es que mostraremos lo fácil que es componer ambas cosas en LangGraph.

Construyamos primero el router, que gestiona la decisión de triaje. Definimos el estado: usamos `MessagesState`, el objeto de estado preconstruido de LangGraph, y añadimos dos claves nuevas, `email_input` y `classification_decision`. Nuestro estado tiene, en total, tres claves: `messages`, `email_input` y `classification_decision`. Definimos el nodo de triaje. Te muestro un truco muy simple, pero en general muy bueno, para cosas como el enrutamiento con modelos de lenguaje: muchos modelos admiten **salidas estructuradas** (de hecho, es lo que ocurre al hacer llamada a herramientas). Pero como es tan común, nuestra interfaz `init_chat_model` tiene un método, `with_structured_output`, al que pasas un esquema y la salida se fuerza a ajustarse a él. Aquí pasamos un modelo Pydantic con dos campos, `reasoning` y `classification`, con descripciones de cada campo; cuando enlazamos este esquema al modelo, este conoce esas descripciones y las usa para ajustar su salida al esquema. Le decimos al modelo que tome una decisión de clasificación entre tres opciones —ignorar (*ignore*), responder (*respond*) o notificar (*notify*)— y dé su razonamiento. Como vimos, podemos pasar el estado, que contendrá una entrada de correo; usamos unas utilidades simples para parsearlo y formatear los prompts definidos en nuestro repo para el triaje del correo entrante. Invocamos el router con una lista de mensajes que contiene nuestros prompts, y la salida será un objeto estructurado que cumple el esquema, del que extraemos la decisión de clasificación. Si la clasificación es *respond*, vamos al agente de respuesta y actualizamos el estado `messages` con el correo para que el agente sepa a qué responder. Si la decisión es ignorar o solo notificar al usuario, vamos a END y no ocurre nada. En todos los casos actualizamos el estado con la decisión de clasificación.

Verás algo interesante: devolvemos un objeto **`Command`**. Antes hablamos de devolver, por ejemplo, un diccionario para actualizar el estado. `Command` nos permite a la vez actualizar el estado (con `update`) y decidir adónde ir a continuación en el grafo (`goto`): combina actualizaciones de estado y flujo de control en un solo paso. Aquí nos ahorra un poco de tiempo porque no tenemos que especificar todas las aristas desde este nodo hasta END o el agente de respuesta.

Ahora construimos el agente. Ya tenemos buena intuición de construir agentes, pero aquí muestro cómo construir el agente con cada nodo por separado para que veas lo que hay bajo el capó de la abstracción `create_react_agent`. Primero traemos el prompt del agente, que indica las herramientas disponibles, y el `agent_system_prompt`, donde simplemente definimos las instrucciones. Definimos el nodo que hace la llamada al LLM: definimos las herramientas como una lista, las enlazamos al modelo, formateamos el prompt (que incluye las descripciones de las herramientas y cualquier preferencia de fondo) y actualizamos el estado `messages` con la salida del LLM. Definimos un nodo `tool_handler`, responsable de ejecutar la herramienta; ya vimos estos principios, así que no hay nada nuevo: obtenemos todas las llamadas a herramientas del mensaje anterior, las invocamos y actualizamos el estado con el mensaje de herramienta que indica que se llamó. Añadimos un enrutamiento condicional simple que dice: sigue llamando a herramientas **hasta que se llame a la herramienta `done`**. Antes usábamos como condición de terminación que no se ejecutara ninguna llamada a herramienta; aquí una herramienta concreta, `done`, es nuestra condición de terminación. Es otra forma de configurar agentes con una condición de terminación alternativa.

Disponemos el grafo del agente, muy simple: añadimos el nodo LLM, el nodo `tool_handler` y la arista condicional que decide continuar o no según la herramienta llamada. El LLM se ejecuta, llama a una herramienta porque forzamos la llamada a herramientas, y sigue llamando hasta que llama a la herramienta `done`, momento en el que sale.

Algo muy bueno de LangGraph es que puedes componer cosas fácilmente. Antes definimos nuestro router de triaje. Podemos añadir el router de triaje como nodo a este workflow más grande y añadir nuestro agente de respuesta, definido aquí, como otro nodo. Esto significa que el agente es un **subgrafo** de nuestro workflow general. Añadimos una arista desde START para iniciar el router de triaje y compilamos. Ahora vemos que vamos al router de triaje; según su decisión, quizá vayamos al agente de respuesta, que gestionará la respuesta, y luego terminamos. Probemos a ejecutarlo: en este caso la decisión de clasificación es solo *notify* y no ocurre nada más. Probemos ahora con un correo al que esperamos responder: la decisión es *respond*, y ocurre algo interesante: el mensaje inicial es el correo con «Respond to this email» añadido. ¿Dónde pasó eso? Recuerda que se hizo arriba, en el router de triaje: si el router decide responder, solo tuvimos que actualizar el estado del grafo con un mensaje inicial que dice «Respond to this email». El subgrafo del agente usó esa clave `messages`, así que recibió ese mensaje del router y pudo responder. Esa es la belleza de usar este objeto de estado: se pasa entre los nodos del grafo y nuestro router puede comunicarse con el agente de forma muy simple a través del estado. Vemos que la herramienta de correo se llama, `done`, y terminamos.

Para cerrar: recuerda que ejecutamos `langgraph dev` para iniciar un despliegue local, que nos permite usar LangGraph Studio para interactuar con el agente. Esto es lo que verás al abrir Studio: puedes seleccionar los distintos agentes de la lista desplegable; vamos a `email_assistant`. Este es el grafo que acabamos de construir en el notebook. Puedes abrirlo y ver dentro el subgrafo del agente. Pasamos un correo: el router lo clasifica, el agente de respuesta lo gestiona y terminamos. Reproduce lo que vimos en el notebook, pero en un entorno visual agradable donde puedes inspeccionar cada paso y las actualizaciones de estado; finalmente vamos a `done`. Como se dijo, puedes pulsar «Open Run in LangSmith» y ver la traza: aquí está nuestro router de triaje con la decisión de triaje y todos los prompts utilizados; y luego el agente, que hizo una llamada a la herramienta `write_email` y luego llamó a la herramienta `done` para terminar.

Ya has visto cómo construir un agente desde cero, cómo conectarlo en un workflow con un router, cómo ejecutarlo y cómo visualizarlo en Studio. A partir de aquí lo evaluaremos, añadiremos human in the loop y, por último, memoria.

</details>

---

## Checklist

- [ ] El triaje se codifica como primer paso (workflow); la respuesta, más abierta, usa un agente.
- [ ] `with_structured_output` (esquema Pydantic con `reasoning` y `classification`) para enrutar con un LLM.
- [ ] `Command(update=..., goto=...)` combina actualización de estado y control de flujo.
- [ ] El agente termina con una herramienta `done` en lugar de «sin llamadas a herramientas».


## Siguiente

Módulo 3 · Evaluación de agentes.

# Módulo 4 · Human-in-the-Loop

> **Curso:** Project: Ambient Agents with LangGraph (LangChain Academy)
> **Fuentes:** vídeo del módulo, transcripciones oficiales (`Course-Transcripts.txt`), texto "Getting Set Up" y repositorio `langchain-ai/agents-from-scratch`. Página: https://academy.langchain.com/courses/take/ambient-agents
> **Nota de fidelidad:** el código es el del repositorio, **sin modificar**. Los resúmenes salen del vídeo y del código; las transcripciones están traducidas. Los vídeos de introducción de cada módulo y el «Course Overview» no tienen transcripción en el archivo oficial y no se resumen aquí.

## Introducción

Aprobación humana con Agent Inbox: interrupciones tras notificar y antes de llamadas sensibles, con las opciones ignorar / responder / editar / aceptar y una herramienta `Question`.

**Lección:** Human-in-the-Loop (vídeo) + notebook(s) del repo.

**Ideas clave**
- El payload del `interrupt` (`action`, `config`, `description`) determina lo que se renderiza en Agent Inbox.
- Respuestas de Agent Inbox: diccionario con `type` (`accept`, `edit`, `response`, `ignore`) y `args`.
- Al **editar**, hay que editar también la llamada a herramienta original para mantener coherente el historial de mensajes.
- Editar (ejecuta con argumentos nuevos) ≠ feedback (el agente regenera la llamada).
- En local, los hilos interrumpidos están en el sistema de archivos; Agent Inbox solo envía un `Command` de vuelta al grafo.

**API / elementos que aparecen**
- `interrupt`, `Command(resume=[{"type": "accept"}])`
- herramienta `Question`

## Código del notebook (`notebooks/hitl.ipynb`)

```python
from dotenv import load_dotenv
load_dotenv("../.env")
```

```python

%load_ext autoreload
%autoreload 2

from typing import Literal
from datetime import datetime
from pydantic import BaseModel

from langchain.chat_models import init_chat_model
from langchain_core.tools import tool

from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command

from email_assistant.prompts import triage_system_prompt, triage_user_prompt, agent_system_prompt_hitl, default_background, default_triage_instructions, default_response_preferences, default_cal_preferences
from email_assistant.tools.default.prompt_templates import HITL_TOOLS_PROMPT
from email_assistant.schemas import State, RouterSchema, StateInput
from email_assistant.utils import parse_email, format_for_display, format_email_markdown

# Agent tools 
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
# This is new! 
class Question(BaseModel):
      """Question to ask user."""
      content: str
    
@tool
class Done(BaseModel):
      """E-mail has been sent."""
      done: bool

# All tools available to the agent
tools = [
    write_email, 
    schedule_meeting, 
    check_calendar_availability, 
    Question, 
    Done,
]

tools_by_name = {tool.name: tool for tool in tools}

# Initialize the LLM for use with router / structured output
llm = init_chat_model("openai:gpt-4.1", temperature=0.0)
llm_router = llm.with_structured_output(RouterSchema) 

# Initialize the LLM, enforcing tool use (of any available tools) for agent
llm = init_chat_model("openai:gpt-4.1", temperature=0.0)
llm_with_tools = llm.bind_tools(tools, tool_choice="required")
```

```python
from rich.markdown import Markdown
Markdown(HITL_TOOLS_PROMPT)
```

```python
def triage_router(state: State) -> Command[Literal["triage_interrupt_handler", "response_agent", "__end__"]]:
    """Analyze email content to decide if we should respond, notify, or ignore."""

    # Parse the email input
    author, to, subject, email_thread = parse_email(state["email_input"])
    user_prompt = triage_user_prompt.format(
        author=author, to=to, subject=subject, email_thread=email_thread
    )

    # Create email markdown for Agent Inbox in case of notification  
    email_markdown = format_email_markdown(subject, author, to, email_thread)

    # Format system prompt with background and triage instructions
    system_prompt = triage_system_prompt.format(
        background=default_background,
        triage_instructions=default_triage_instructions
    )

    # Run the router LLM
    result = llm_router.invoke(
        [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
    )

    # Decision
    classification = result.classification

    # Process the classification decision
    if classification == "respond":
        print("📧 Classification: RESPOND - This email requires a response")
        # Next node
        goto = "response_agent"
        # Update the state
        update = {
            "classification_decision": classification,
            "messages": [{"role": "user",
                            "content": f"Respond to the email: {email_markdown}"
                        }],
        }
    elif classification == "ignore":
        print("🚫 Classification: IGNORE - This email can be safely ignored")
        # Next node
        goto = END
        # Update the state
        update = {
            "classification_decision": classification,
        }

    elif classification == "notify":
        print("🔔 Classification: NOTIFY - This email contains important information") 
        # This is new! 
        goto = "triage_interrupt_handler"
        # Update the state
        update = {
            "classification_decision": classification,
        }

    else:
        raise ValueError(f"Invalid classification: {classification}")
    return Command(goto=goto, update=update)
```

```python
def triage_interrupt_handler(state: State) -> Command[Literal["response_agent", "__end__"]]:
    """Handles interrupts from the triage step."""
    
    # Parse the email input
    author, to, subject, email_thread = parse_email(state["email_input"])

    # Create email markdown for Agent Inbox in case of notification  
    email_markdown = format_email_markdown(subject, author, to, email_thread)

    # Create messages
    messages = [{"role": "user",
                "content": f"Email to notify user about: {email_markdown}"
                }]

    # Create interrupt that is shown to the user
    request = {
        "action_request": {
            "action": f"Email Assistant: {state['classification_decision']}",
            "args": {}
        },
        "config": {
            "allow_ignore": True,  
            "allow_respond": True, 
            "allow_edit": False, 
            "allow_accept": False,  
        },
        # Email to show in Agent Inbox
        "description": email_markdown,
    }

    # Agent Inbox responds with a list of dicts with a single key `type` that can be `accept`, `edit`, `ignore`, or `response`.  
    response = interrupt([request])[0]

    # If user provides feedback, go to response agent and use feedback to respond to email   
    if response["type"] == "response":
        # Add feedback to messages 
        user_input = response["args"]
        # Used by the response agent
        messages.append({"role": "user",
                        "content": f"User wants to reply to the email. Use this feedback to respond: {user_input}"
                        })
        # Go to response agent
        goto = "response_agent"

    # If user ignores email, go to END
    elif response["type"] == "ignore":
        goto = END

    # Catch all other responses
    else:
        raise ValueError(f"Invalid response: {response}")

    # Update the state 
    update = {
        "messages": messages,
    }

    return Command(goto=goto, update=update)
```

```python
def llm_call(state: State):
    """LLM decides whether to call a tool or not."""

    return {
        "messages": [
            llm_with_tools.invoke(
                [
                    {"role": "system", "content": agent_system_prompt_hitl.format(tools_prompt=HITL_TOOLS_PROMPT, 
                                                                                  background=default_background,
                                                                                  response_preferences=default_response_preferences, 
                                                                                  cal_preferences=default_cal_preferences)}
                ]
                + state["messages"]
            )
        ]
    }
```

```python
def interrupt_handler(state: State) -> Command[Literal["llm_call", "__end__"]]:
    """Creates an interrupt for human review of tool calls"""
    
    # Store messages
    result = []

    # Go to the LLM call node next
    goto = "llm_call"

    # Iterate over the tool calls in the last message
    for tool_call in state["messages"][-1].tool_calls:
        
        # Allowed tools for HITL
        hitl_tools = ["write_email", "schedule_meeting", "Question"]
        
        # If tool is not in our HITL list, execute it directly without interruption
        if tool_call["name"] not in hitl_tools:

            # Execute tool without interruption
            tool = tools_by_name[tool_call["name"]]
            observation = tool.invoke(tool_call["args"])
            result.append({"role": "tool", "content": observation, "tool_call_id": tool_call["id"]})
            continue
            
        # Get original email from email_input in state
        email_input = state["email_input"]
        author, to, subject, email_thread = parse_email(email_input)
        original_email_markdown = format_email_markdown(subject, author, to, email_thread)
        
        # Format tool call for display and prepend the original email
        tool_display = format_for_display(tool_call)
        description = original_email_markdown + tool_display

        # Configure what actions are allowed in Agent Inbox
        if tool_call["name"] == "write_email":
            config = {
                "allow_ignore": True,
                "allow_respond": True,
                "allow_edit": True,
                "allow_accept": True,
            }
        elif tool_call["name"] == "schedule_meeting":
            config = {
                "allow_ignore": True,
                "allow_respond": True,
                "allow_edit": True,
                "allow_accept": True,
            }
        elif tool_call["name"] == "Question":
            config = {
                "allow_ignore": True,
                "allow_respond": True,
                "allow_edit": False,
                "allow_accept": False,
            }
        else:
            raise ValueError(f"Invalid tool call: {tool_call['name']}")

        # Create the interrupt request
        request = {
            "action_request": {
                "action": tool_call["name"],
                "args": tool_call["args"]
            },
            "config": config,
            "description": description,
        }

        # Send to Agent Inbox and wait for response
        response = interrupt([request])[0]

        # Handle the responses 
        if response["type"] == "accept":

            # Execute the tool with original args
            tool = tools_by_name[tool_call["name"]]
            observation = tool.invoke(tool_call["args"])
            result.append({"role": "tool", "content": observation, "tool_call_id": tool_call["id"]})
                        
        elif response["type"] == "edit":

            # Tool selection 
            tool = tools_by_name[tool_call["name"]]
            
            # Get edited args from Agent Inbox
            edited_args = response["args"]["args"]

            # Update the AI message's tool call with edited content (reference to the message in the state)
            ai_message = state["messages"][-1] # Get the most recent message from the state
            current_id = tool_call["id"] # Store the ID of the tool call being edited
            
            # Create a new list of tool calls by filtering out the one being edited and adding the updated version
            # This avoids modifying the original list directly (immutable approach)
            updated_tool_calls = [tc for tc in ai_message.tool_calls if tc["id"] != current_id] + [
                {"type": "tool_call", "name": tool_call["name"], "args": edited_args, "id": current_id}
            ]
            
            # Create a new copy of the message with updated tool calls rather than modifying the original
            # This ensures state immutability and prevents side effects in other parts of the code
            # When we update the messages state key ("messages": result), the add_messages reducer will
            # overwrite existing messages by id and we take advantage of this here to update the tool calls.
            result.append(ai_message.model_copy(update={"tool_calls": updated_tool_calls}))

            # Update the write_email tool call with the edited content from Agent Inbox
            if tool_call["name"] == "write_email":
                
                # Execute the tool with edited args
                observation = tool.invoke(edited_args)
                
                # Add only the tool response message
                result.append({"role": "tool", "content": observation, "tool_call_id": current_id})
            
            # Update the schedule_meeting tool call with the edited content from Agent Inbox
            elif tool_call["name"] == "schedule_meeting":
                
                
                # Execute the tool with edited args
                observation = tool.invoke(edited_args)
                
                # Add only the tool response message
                result.append({"role": "tool", "content": observation, "tool_call_id": current_id})
            
            # Catch all other tool calls
            else:
                raise ValueError(f"Invalid tool call: {tool_call['name']}")

        elif response["type"] == "ignore":
            if tool_call["name"] == "write_email":
                # Don't execute the tool, and tell the agent how to proceed
                result.append({"role": "tool", "content": "User ignored this email draft. Ignore this email and end the workflow.", "tool_call_id": tool_call["id"]})
                # Go to END
                goto = END
            elif tool_call["name"] == "schedule_meeting":
                # Don't execute the tool, and tell the agent how to proceed
                result.append({"role": "tool", "content": "User ignored this calendar meeting draft. Ignore this email and end the workflow.", "tool_call_id": tool_call["id"]})
                # Go to END
                goto = END
            elif tool_call["name"] == "Question":
                # Don't execute the tool, and tell the agent how to proceed
                result.append({"role": "tool", "content": "User ignored this question. Ignore this email and end the workflow.", "tool_call_id": tool_call["id"]})
                # Go to END
                goto = END
            else:
                raise ValueError(f"Invalid tool call: {tool_call['name']}")
            
        elif response["type"] == "response":
            # User provided feedback
            user_feedback = response["args"]
            if tool_call["name"] == "write_email":
                # Don't execute the tool, and add a message with the user feedback to incorporate into the email
                result.append({"role": "tool", "content": f"User gave feedback, which can we incorporate into the email. Feedback: {user_feedback}", "tool_call_id": tool_call["id"]})
            elif tool_call["name"] == "schedule_meeting":
                # Don't execute the tool, and add a message with the user feedback to incorporate into the email
                result.append({"role": "tool", "content": f"User gave feedback, which can we incorporate into the meeting request. Feedback: {user_feedback}", "tool_call_id": tool_call["id"]})
            elif tool_call["name"] == "Question": 
                # Don't execute the tool, and add a message with the user feedback to incorporate into the email
                result.append({"role": "tool", "content": f"User answered the question, which can we can use for any follow up actions. Feedback: {user_feedback}", "tool_call_id": tool_call["id"]})
            else:
                raise ValueError(f"Invalid tool call: {tool_call['name']}")

        # Catch all other responses
        else:
            raise ValueError(f"Invalid response: {response}")
            
    # Update the state 
    update = {
        "messages": result,
    }

    return Command(goto=goto, update=update)
```

```python
from email_assistant.utils import show_graph

# Conditional edge function
def should_continue(state: State) -> Literal["interrupt_handler", "__end__"]:
    """Route to tool handler, or end if Done tool called"""
    messages = state["messages"]
    last_message = messages[-1]
    if last_message.tool_calls:
        for tool_call in last_message.tool_calls: 
            if tool_call["name"] == "Done":
                return END
            else:
                return "interrupt_handler"

# Build workflow
agent_builder = StateGraph(State)

# Add nodes
agent_builder.add_node("llm_call", llm_call)
agent_builder.add_node("interrupt_handler", interrupt_handler)

# Add edges
agent_builder.add_edge(START, "llm_call")
agent_builder.add_conditional_edges(
    "llm_call",
    should_continue,
    {
        "interrupt_handler": "interrupt_handler",
        END: END,
    },
)

# Compile the agent
response_agent = agent_builder.compile()

# Build overall workflow
overall_workflow = (
    StateGraph(State, input=StateInput)
    .add_node(triage_router)
    .add_node(triage_interrupt_handler)
    .add_node("response_agent", response_agent)
    .add_edge(START, "triage_router")
    
)

email_assistant = overall_workflow.compile()
show_graph(email_assistant, xray=True)
```

```python
import uuid
from langgraph.checkpoint.memory import InMemorySaver

# Email to respond to
email_input_respond = {
    "to": "Lance Martin <lance@company.com>",
    "author": "Project Manager <pm@client.com>",
    "subject": "Tax season let's schedule call",
    "email_thread": "Lance,\n\nIt's tax season again, and I wanted to schedule a call to discuss your tax planning strategies for this year. I have some suggestions that could potentially save you money.\n\nAre you available sometime next week? Tuesday or Thursday afternoon would work best for me, for about 45 minutes.\n\nRegards,\nProject Manager"
}

# Compile the graph with checkpointer
checkpointer = InMemorySaver()
graph = overall_workflow.compile(checkpointer=checkpointer)
thread_id_1 = uuid.uuid4()
thread_config_1 = {"configurable": {"thread_id": thread_id_1}}

# Run the graph until a tool call that we choose to interrupt
print("Running the graph until the first interrupt...")
for chunk in graph.stream({"email_input": email_input_respond}, config=thread_config_1):
    # Inspect interrupt object if present
    if '__interrupt__' in chunk:
        Interrupt_Object = chunk['__interrupt__'][0]
        print("\nINTERRUPT OBJECT:")
        print(f"Action Request: {Interrupt_Object.value[0]['action_request']}")
```

```python
from langgraph.types import Command

print(f"\nSimulating user accepting the {Interrupt_Object.value[0]['action_request']} tool call...")
for chunk in graph.stream(Command(resume=[{"type": "accept"}]), config=thread_config_1):
    # Inspect interrupt object if present
    if '__interrupt__' in chunk:
        Interrupt_Object = chunk['__interrupt__'][0]
        print("\nINTERRUPT OBJECT:")
        print(f"Action Request: {Interrupt_Object.value[0]['action_request']}")
```

```python
print(f"\nSimulating user accepting the {Interrupt_Object.value[0]['action_request']} tool call...")
for chunk in graph.stream(Command(resume=[{"type": "accept"}]), config=thread_config_1):
    # Inspect interrupt object if present
    if '__interrupt__' in chunk:
        Interrupt_Object = chunk['__interrupt__'][0]
        print("\nINTERRUPT OBJECT:")
        print(f"Action Request: {Interrupt_Object.value[0]['action_request']}")
```

```python
state = graph.get_state(thread_config_1)
for m in state.values['messages']:
    m.pretty_print()
```

```python
# Same email as before
email_input_respond = {
    "to": "Lance Martin <lance@company.com>",
    "author": "Project Manager <pm@client.com>",
    "subject": "Tax season let's schedule call",
    "email_thread": "Lance,\n\nIt's tax season again, and I wanted to schedule a call to discuss your tax planning strategies for this year. I have some suggestions that could potentially save you money.\n\nAre you available sometime next week? Tuesday or Thursday afternoon would work best for me, for about 45 minutes.\n\nRegards,\nProject Manager"
}

# Compile the graph with new thread
checkpointer = InMemorySaver()
graph = overall_workflow.compile(checkpointer=checkpointer)
thread_id_2 = uuid.uuid4()
thread_config_2 = {"configurable": {"thread_id": thread_id_2}}

# Run the graph until the first interrupt - will be classified as "respond" and the agent will create a write_email tool call
print("Running the graph until the first interrupt...")
for chunk in graph.stream({"email_input": email_input_respond}, config=thread_config_2):
    # Inspect interrupt object if present
    if '__interrupt__' in chunk:
        Interrupt_Object = chunk['__interrupt__'][0]
        print("\nINTERRUPT OBJECT:")
        print(f"Action Request: {Interrupt_Object.value[0]['action_request']}")
```

```python
# Now simulate user editing the schedule_meeting tool call
print("\nSimulating user editing the schedule_meeting tool call...")
edited_schedule_args = {
    "attendees": ["pm@client.com", "lance@company.com"],
    "subject": "Tax Planning Discussion",
    "duration_minutes": 30,  # Changed from 45 to 30
    "preferred_day": "2025-05-06",
    "start_time": 14 
}

for chunk in graph.stream(Command(resume=[{"type": "edit", "args": {"args": edited_schedule_args}}]), config=thread_config_2):
    # Inspect response_agent most recent message
    if 'response_agent' in chunk:
        chunk['response_agent']['messages'][-1].pretty_print()
    # Inspect interrupt object if present
    if '__interrupt__' in chunk:
        Interrupt_Object = chunk['__interrupt__'][0]
        print("\nINTERRUPT OBJECT:")
        print(f"Action Request: {Interrupt_Object.value[0]['action_request']}")
```

```python
# Now simulate user editing the write_email tool call
print("\nSimulating user editing the write_email tool call...")
edited_email_args = {
    "to": "pm@client.com",
    "subject": "Re: Tax season let's schedule call",
    "content": "Hello Project Manager,\n\nThank you for reaching out about tax planning. I scheduled a 30-minute call next Thursday at 3:00 PM. Would that work for you?\n\nBest regards,\nLance Martin"
}

for chunk in graph.stream(Command(resume=[{"type": "edit", "args": {"args": edited_email_args}}]), config=thread_config_2):
    # Inspect response_agent most recent message
    if 'response_agent' in chunk:
        chunk['response_agent']['messages'][-1].pretty_print()
    # Inspect interrupt object if present
    if '__interrupt__' in chunk:
        Interrupt_Object = chunk['__interrupt__'][0]
        print("\nINTERRUPT OBJECT:")
        print(f"Action Request: {Interrupt_Object.value[0]['action_request']}")
```

```python
state = graph.get_state(thread_config_2)
for m in state.values['messages']:
    m.pretty_print()
```

```python
# Respond - Meeting Request Email
email_input_respond = {
    "to": "Lance Martin <lance@company.com>",
    "author": "Project Manager <pm@client.com>",
    "subject": "Tax season let's schedule call",
    "email_thread": "Lance,\n\nIt's tax season again, and I wanted to schedule a call to discuss your tax planning strategies for this year. I have some suggestions that could potentially save you money.\n\nAre you available sometime next week? Tuesday or Thursday afternoon would work best for me, for about 45 minutes.\n\nRegards,\nProject Manager"
}

# Compile the graph
checkpointer = InMemorySaver()
graph = overall_workflow.compile(checkpointer=checkpointer)
thread_id_5 = uuid.uuid4()
thread_config_5 = {"configurable": {"thread_id": thread_id_5}}

# Run the graph until the first interrupt 
# Email will be classified as "respond" 
# Agent will create a schedule_meeting and write_email tool call
print("Running the graph until the first interrupt...")
for chunk in graph.stream({"email_input": email_input_respond}, config=thread_config_5):
    # Inspect interrupt object if present
    if '__interrupt__' in chunk:
        Interrupt_Object = chunk['__interrupt__'][0]
        print("\nINTERRUPT OBJECT:")
        print(f"Action Request: {Interrupt_Object.value[0]['action_request']}")
```

```python
print(f"\nSimulating user providing feedback for the {Interrupt_Object.value[0]['action_request']['action']} tool call...")
for chunk in graph.stream(Command(resume=[{"type": "response", "args": "Please schedule this for 30 minutes instead of 45 minutes, and I prefer afternoon meetings after 2pm."}]), config=thread_config_5):
    # Inspect interrupt object if present
    if '__interrupt__' in chunk:
        Interrupt_Object = chunk['__interrupt__'][0]
        print("\nINTERRUPT OBJECT:")
        print(f"Action Request: {Interrupt_Object.value[0]['action_request']}")
```

```python
print(f"\nSimulating user accepting the {Interrupt_Object.value[0]['action_request']} tool call...")
for chunk in graph.stream(Command(resume=[{"type": "accept"}]), config=thread_config_5):
    # Inspect interrupt object if present
    if '__interrupt__' in chunk:
        Interrupt_Object = chunk['__interrupt__'][0]
        print("\nINTERRUPT OBJECT:")
        print(f"Action Request: {Interrupt_Object.value[0]['action_request']}")
```

```python
print(f"\nSimulating user providing feedback for the {Interrupt_Object.value[0]['action_request']['action']} tool call...")
for chunk in graph.stream(Command(resume=[{"type": "response", "args": "Shorter and less formal. Include a closing statement about looking forward to the meeting!"}]), config=thread_config_5):
    # Inspect response_agent most recent message
    if 'response_agent' in chunk:
        chunk['response_agent']['messages'][-1].pretty_print()
    # Inspect interrupt object if present
    if '__interrupt__' in chunk:
        Interrupt_Object = chunk['__interrupt__'][0]
        print("\nINTERRUPT OBJECT:")
        print(f"Action Request: {Interrupt_Object.value[0]['action_request']}")
```

```python
print(f"\nSimulating user accepting the {Interrupt_Object.value[0]['action_request']} tool call...")
for chunk in graph.stream(Command(resume=[{"type": "accept"}]), config=thread_config_5):
    # Inspect interrupt object if present
    if '__interrupt__' in chunk:
        Interrupt_Object = chunk['__interrupt__'][0]
        print("\nINTERRUPT OBJECT:")
        print(f"Action Request: {Interrupt_Object.value[0]['action_request']}")
```

```python
state = graph.get_state(thread_config_5)
for m in state.values['messages']:
    m.pretty_print()
```

```python
# Respond
email_input_respond = {
    "to": "Lance Martin <lance@company.com>",
    "author": "Partner <partner@home.com>",
    "subject": "Dinner?",
    "email_thread": "Hey, do you want italian or indian tonight?"}

# Compile the graph
checkpointer = InMemorySaver()
graph = overall_workflow.compile(checkpointer=checkpointer)
thread_id_6 = uuid.uuid4()
thread_config_6 = {"configurable": {"thread_id": thread_id_6}}

# Run the graph until the first interrupt
print("Running the graph until the first interrupt...")
for chunk in graph.stream({"email_input": email_input_respond}, config=thread_config_6):
    # Inspect interrupt object if present
    if '__interrupt__' in chunk:
        Interrupt_Object = chunk['__interrupt__'][0]
        print("\nINTERRUPT OBJECT:")
        print(f"Action Request: {Interrupt_Object.value[0]['action_request']}")
```

```python
print(f"\nSimulating user providing feedback for the {Interrupt_Object.value[0]['action_request']['action']} tool call...")
for chunk in graph.stream(Command(resume=[{"type": "response", "args": "Let's do indian."}]), config=thread_config_6):
    # Inspect interrupt object if present
    if '__interrupt__' in chunk:
        Interrupt_Object = chunk['__interrupt__'][0]
        print("\nINTERRUPT OBJECT:")
        print(f"Action Request: {Interrupt_Object.value[0]['action_request']}")
```

```python
print(f"\nSimulating user accepting the {Interrupt_Object.value[0]['action_request']['action']} tool call...")
for chunk in graph.stream(Command(resume=[{"type": "accept"}]), config=thread_config_6):
    # Inspect response_agent most recent message
    if 'response_agent' in chunk:
        chunk['response_agent']['messages'][-1].pretty_print()
    # Inspect interrupt object if present
    if '__interrupt__' in chunk:
        Interrupt_Object = chunk['__interrupt__'][0]
        print("\nINTERRUPT OBJECT:")
        print(f"Action Request: {Interrupt_Object.value[0]['action_request']}")
```

```python
state = graph.get_state(thread_config_6)
for m in state.values['messages']:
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
<summary><code>src/email_assistant/email_assistant_hitl.py</code></summary>

**`src/email_assistant/email_assistant_hitl.py`**

```python
from typing import Literal

from langchain.chat_models import init_chat_model

from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command

from email_assistant.tools import get_tools, get_tools_by_name
from email_assistant.tools.default.prompt_templates import HITL_TOOLS_PROMPT
from email_assistant.prompts import triage_system_prompt, triage_user_prompt, agent_system_prompt_hitl, default_background, default_triage_instructions, default_response_preferences, default_cal_preferences
from email_assistant.schemas import State, RouterSchema, StateInput
from email_assistant.utils import parse_email, format_for_display, format_email_markdown
from dotenv import load_dotenv

load_dotenv(".env")

# Get tools
tools = get_tools(["write_email", "schedule_meeting", "check_calendar_availability", "Question", "Done"])
tools_by_name = get_tools_by_name(tools)

# Initialize the LLM for use with router / structured output
llm = init_chat_model("openai:gpt-4.1", temperature=0.0)
llm_router = llm.with_structured_output(RouterSchema) 

# Initialize the LLM, enforcing tool use (of any available tools) for agent
llm = init_chat_model("openai:gpt-4.1", temperature=0.0)
llm_with_tools = llm.bind_tools(tools, tool_choice="required")

# Nodes 
def triage_router(state: State) -> Command[Literal["triage_interrupt_handler", "response_agent", "__end__"]]:
    """Analyze email content to decide if we should respond, notify, or ignore.

    The triage step prevents the assistant from wasting time on:
    - Marketing emails and spam
    - Company-wide announcements
    - Messages meant for other teams
    """

    # Parse the email input
    author, to, subject, email_thread = parse_email(state["email_input"])
    user_prompt = triage_user_prompt.format(
        author=author, to=to, subject=subject, email_thread=email_thread
    )

    # Create email markdown for Agent Inbox in case of notification  
    email_markdown = format_email_markdown(subject, author, to, email_thread)

    # Format system prompt with background and triage instructions
    system_prompt = triage_system_prompt.format(
        background=default_background,
        triage_instructions=default_triage_instructions
    )

    # Run the router LLM
    result = llm_router.invoke(
        [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
    )

    # Decision
    classification = result.classification

    # Process the classification decision
    if classification == "respond":
        print("📧 Classification: RESPOND - This email requires a response")
        # Next node
        goto = "response_agent"
        # Update the state
        update = {
            "classification_decision": result.classification,
            "messages": [{"role": "user",
                            "content": f"Respond to the email: {email_markdown}"
                        }],
        }
    elif classification == "ignore":
        print("🚫 Classification: IGNORE - This email can be safely ignored")

        # Next node
        goto = END
        # Update the state
        update = {
            "classification_decision": classification,
        }

    elif classification == "notify":
        print("🔔 Classification: NOTIFY - This email contains important information") 

        # Next node
        goto = "triage_interrupt_handler"
        # Update the state
        update = {
            "classification_decision": classification,
        }

    else:
        raise ValueError(f"Invalid classification: {classification}")
    return Command(goto=goto, update=update)

def triage_interrupt_handler(state: State) -> Command[Literal["response_agent", "__end__"]]:
    """Handles interrupts from the triage step"""
    
    # Parse the email input
    author, to, subject, email_thread = parse_email(state["email_input"])

    # Create email markdown for Agent Inbox in case of notification  
    email_markdown = format_email_markdown(subject, author, to, email_thread)

    # Create messages
    messages = [{"role": "user",
                "content": f"Email to notify user about: {email_markdown}"
                }]

    # Create interrupt for Agent Inbox
    request = {
        "action_request": {
            "action": f"Email Assistant: {state['classification_decision']}",
            "args": {}
        },
        "config": {
            "allow_ignore": True,  
            "allow_respond": True, 
            "allow_edit": False, 
            "allow_accept": False,  
        },
        # Email to show in Agent Inbox
        "description": email_markdown,
    }

    # Agent Inbox responds with a list  
    response = interrupt([request])[0]

    # If user provides feedback, go to response agent and use feedback to respond to email   
    if response["type"] == "response":
        # Add feedback to messages 
        user_input = response["args"]
        # Used by the response agent
        messages.append({"role": "user",
                        "content": f"User wants to reply to the email. Use this feedback to respond: {user_input}"
                        })
        # Go to response agent
        goto = "response_agent"

    # If user ignores email, go to END
    elif response["type"] == "ignore":
        goto = END

    # Catch all other responses
    else:
        raise ValueError(f"Invalid response: {response}")

    # Update the state 
    update = {
        "messages": messages,
    }

    return Command(goto=goto, update=update)

def llm_call(state: State):
    """LLM decides whether to call a tool or not"""

    return {
        "messages": [
            llm_with_tools.invoke(
                [
                    {"role": "system", "content": agent_system_prompt_hitl.format(
                        tools_prompt=HITL_TOOLS_PROMPT,
                        background=default_background,
                        response_preferences=default_response_preferences, 
                        cal_preferences=default_cal_preferences
                    )}
                ]
                + state["messages"]
            )
        ]
    }

def interrupt_handler(state: State) -> Command[Literal["llm_call", "__end__"]]:
    """Creates an interrupt for human review of tool calls"""
    
    # Store messages
    result = []

    # Go to the LLM call node next
    goto = "llm_call"

    # Iterate over the tool calls in the last message
    for tool_call in state["messages"][-1].tool_calls:
        
        # Allowed tools for HITL
        hitl_tools = ["write_email", "schedule_meeting", "Question"]
        
        # If tool is not in our HITL list, execute it directly without interruption
        if tool_call["name"] not in hitl_tools:

            # Execute search_memory and other tools without interruption
            tool = tools_by_name[tool_call["name"]]
            observation = tool.invoke(tool_call["args"])
            result.append({"role": "tool", "content": observation, "tool_call_id": tool_call["id"]})
            continue
            
        # Get original email from email_input in state
        email_input = state["email_input"]
        author, to, subject, email_thread = parse_email(email_input)
        original_email_markdown = format_email_markdown(subject, author, to, email_thread)
        
        # Format tool call for display and prepend the original email
        tool_display = format_for_display(tool_call)
        description = original_email_markdown + tool_display

        # Configure what actions are allowed in Agent Inbox
        if tool_call["name"] == "write_email":
            config = {
                "allow_ignore": True,
                "allow_respond": True,
                "allow_edit": True,
                "allow_accept": True,
            }
        elif tool_call["name"] == "schedule_meeting":
            config = {
                "allow_ignore": True,
                "allow_respond": True,
                "allow_edit": True,
                "allow_accept": True,
            }
        elif tool_call["name"] == "Question":
            config = {
                "allow_ignore": True,
                "allow_respond": True,
                "allow_edit": False,
                "allow_accept": False,
            }
        else:
            raise ValueError(f"Invalid tool call: {tool_call['name']}")

        # Create the interrupt request
        request = {
            "action_request": {
                "action": tool_call["name"],
                "args": tool_call["args"]
            },
            "config": config,
            "description": description,
        }

        # Send to Agent Inbox and wait for response
        response = interrupt([request])[0]

        # Handle the responses 
        if response["type"] == "accept":

            # Execute the tool with original args
            tool = tools_by_name[tool_call["name"]]
            observation = tool.invoke(tool_call["args"])
            result.append({"role": "tool", "content": observation, "tool_call_id": tool_call["id"]})
                        
        elif response["type"] == "edit":

            # Tool selection 
            tool = tools_by_name[tool_call["name"]]
            
            # Get edited args from Agent Inbox
            edited_args = response["args"]["args"]

            # Update the AI message's tool call with edited content (reference to the message in the state)
            ai_message = state["messages"][-1] # Get the most recent message from the state
            current_id = tool_call["id"] # Store the ID of the tool call being edited
            
            # Create a new list of tool calls by filtering out the one being edited and adding the updated version
            # This avoids modifying the original list directly (immutable approach)
            updated_tool_calls = [tc for tc in ai_message.tool_calls if tc["id"] != current_id] + [
                {"type": "tool_call", "name": tool_call["name"], "args": edited_args, "id": current_id}
            ]

            # Create a new copy of the message with updated tool calls rather than modifying the original
            # This ensures state immutability and prevents side effects in other parts of the code
            result.append(ai_message.model_copy(update={"tool_calls": updated_tool_calls}))

            # Update the write_email tool call with the edited content from Agent Inbox
            if tool_call["name"] == "write_email":
                
                # Execute the tool with edited args
                observation = tool.invoke(edited_args)
                
                # Add only the tool response message
                result.append({"role": "tool", "content": observation, "tool_call_id": current_id})
            
            # Update the schedule_meeting tool call with the edited content from Agent Inbox
            elif tool_call["name"] == "schedule_meeting":
                
                
                # Execute the tool with edited args
                observation = tool.invoke(edited_args)
                
                # Add only the tool response message
                result.append({"role": "tool", "content": observation, "tool_call_id": current_id})
            
            # Catch all other tool calls
            else:
                raise ValueError(f"Invalid tool call: {tool_call['name']}")

        elif response["type"] == "ignore":
            if tool_call["name"] == "write_email":
                # Don't execute the tool, and tell the agent how to proceed
                result.append({"role": "tool", "content": "User ignored this email draft. Ignore this email and end the workflow.", "tool_call_id": tool_call["id"]})
                # Go to END
                goto = END
            elif tool_call["name"] == "schedule_meeting":
                # Don't execute the tool, and tell the agent how to proceed
                result.append({"role": "tool", "content": "User ignored this calendar meeting draft. Ignore this email and end the workflow.", "tool_call_id": tool_call["id"]})
                # Go to END
                goto = END
            elif tool_call["name"] == "Question":
                # Don't execute the tool, and tell the agent how to proceed
                result.append({"role": "tool", "content": "User ignored this question. Ignore this email and end the workflow.", "tool_call_id": tool_call["id"]})
                # Go to END
                goto = END
            else:
                raise ValueError(f"Invalid tool call: {tool_call['name']}")
            
        elif response["type"] == "response":
            # User provided feedback
            user_feedback = response["args"]
            if tool_call["name"] == "write_email":
                # Don't execute the tool, and add a message with the user feedback to incorporate into the email
                result.append({"role": "tool", "content": f"User gave feedback, which can we incorporate into the email. Feedback: {user_feedback}", "tool_call_id": tool_call["id"]})
            elif tool_call["name"] == "schedule_meeting":
                # Don't execute the tool, and add a message with the user feedback to incorporate into the email
                result.append({"role": "tool", "content": f"User gave feedback, which can we incorporate into the meeting request. Feedback: {user_feedback}", "tool_call_id": tool_call["id"]})
            elif tool_call["name"] == "Question":
                # Don't execute the tool, and add a message with the user feedback to incorporate into the email
                result.append({"role": "tool", "content": f"User answered the question, which can we can use for any follow up actions. Feedback: {user_feedback}", "tool_call_id": tool_call["id"]})
            else:
                raise ValueError(f"Invalid tool call: {tool_call['name']}")

        # Catch all other responses
        else:
            raise ValueError(f"Invalid response: {response}")
            
    # Update the state 
    update = {
        "messages": result,
    }

    return Command(goto=goto, update=update)

# Conditional edge function
def should_continue(state: State) -> Literal["interrupt_handler", "__end__"]:
    """Route to tool handler, or end if Done tool called"""
    messages = state["messages"]
    last_message = messages[-1]
    if last_message.tool_calls:
        for tool_call in last_message.tool_calls: 
            if tool_call["name"] == "Done":
                return END
            else:
                return "interrupt_handler"

# Build workflow
agent_builder = StateGraph(State)

# Add nodes
agent_builder.add_node("llm_call", llm_call)
agent_builder.add_node("interrupt_handler", interrupt_handler)

# Add edges
agent_builder.add_edge(START, "llm_call")
agent_builder.add_conditional_edges(
    "llm_call",
    should_continue,
    {
        "interrupt_handler": "interrupt_handler",
        END: END,
    },
)

# Compile the agent
response_agent = agent_builder.compile()

# Build overall workflow
overall_workflow = (
    StateGraph(State, input=StateInput)
    .add_node(triage_router)
    .add_node(triage_interrupt_handler)
    .add_node("response_agent", response_agent)
    .add_edge(START, "triage_router")
    
)

email_assistant = overall_workflow.compile()
```

</details>

## Transcripción del vídeo

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. «LangGraph Platform» es el nombre antiguo de lo que hoy es LangSmith Deployment.

**Lance:** Hemos visto cómo construir nuestro agente y cómo evaluarlo, pero pocos confiarían realmente en que gestione su bandeja de entrada. El correo es una tarea muy delicada y mucha gente querría cierto grado de aprobación sobre los correos que envía el agente. Así que ahora añadiremos esa capacidad: mostraremos cómo añadir *human in the loop* a nuestro asistente de correo, y lo ilustraremos con **Agent Inbox**, una interfaz simple que hemos construido para trabajar con agentes ambientales.

Nuestro agente estará equipado con la capacidad de avisarnos si quiere hacer ciertas llamadas a herramientas —como ves aquí: escribir correos, hacernos una pregunta o notificarnos sobre un correo concreto—. Esto nos da la capacidad de inspeccionar el trabajo del agente. Ejemplo: el agente nos hace una pregunta sobre un correo entrante; quería una aclaración porque no tenía contexto para responder de forma definitiva por mí. Le doy feedback, y el agente redacta un correo que puedo aceptar o editar como quiera. También puedo darle feedback directo de que quiero el correo formulado de otra manera, y el asistente se encarga. La capacidad de añadir human in the loop a nuestro asistente lo hace mucho más fácil de desplegar y usar, ya que hay cierta garantía de que no se desmandará y enviará un correo que no quiero que se envíe.

Veamos cómo añadir human in the loop. En nuestro mapa: hemos construido el agente y lo hemos probado con LangSmith; ahora incorporaremos interrupciones en nuestro grafo que le permitan mostrar llamadas a herramientas o notificaciones para que podamos interactuar con ellas en Agent Inbox. Añadiremos human in the loop en **dos sitios**: después de que el router notifique al usuario, y antes de ciertas llamadas a herramientas sensibles, como enviar correo o programar reunión.

Definimos algunas herramientas como antes, pero con human in the loop tenemos una capacidad nueva: podemos dar al agente la capacidad de **preguntar directamente al usuario**. Como el humano está en el bucle, el agente no tiene que adivinar cómo responder a ciertas cosas: si no está seguro, puede preguntar directamente. Añadimos esta nueva herramienta, `Question`, que simplemente permite al agente hacer preguntas al usuario. Como antes, inicializamos el modelo con las herramientas y configuramos el router. Nuestro prompt de herramientas solo cambia ligeramente, porque ahora le hacemos saber al agente que dispone de esta herramienta `Question`. El nodo de triaje es muy parecido, pero con un cambio: si la decisión es notificar al usuario, vamos a un nodo que habilita human in the loop. Antes, si la decisión era notificar, simplemente terminábamos, lo cual era algo cutre; ahora, si la decisión del agente es notificar al usuario, enviaremos esa notificación a Agent Inbox. Solo hace falta un pequeño cambio de una línea para ir a este nuevo nodo, `triage_interrupt_handler`.

Hablemos de este manejador de interrupción de triaje. Hemos montado el nodo de triaje, que toma una decisión sobre qué hacer con el correo entrante. Si la decisión es *notify*, queremos que el usuario pueda responder (*respond*), en cuyo caso lo enviamos al agente de respuesta, o simplemente ignorar (*ignore*), en cuyo caso terminamos. Este nuevo nodo hace algo bastante simple. Recuerda que en LangGraph 101 mencioné que LangGraph tiene un mecanismo de **interrupción** que permite detener el grafo y esperar feedback humano. Lo usaremos aquí. Y recuerda que la carga útil (*payload*) que pasas a `interrupt` se puede presentar al usuario. En este caso, pasaremos una carga útil que se pueda renderizar en Agent Inbox. Mira el código: obtenemos el correo, lo formateamos bien y creamos este objeto `request`, que simplemente tiene como `action` la decisión de clasificación; como `config` permitiremos solo ignorar y responder; y la `description` es el correo.

Puede resultar un poco confuso, pero si piensas en Agent Inbox, estos campos renderizan elementos concretos en la bandeja con los que el usuario puede interactuar. Te lo muestro: aquí está Agent Inbox. Este es un caso en que enviamos una notificación desde el router a la bandeja. Hacemos clic: el usuario tiene dos opciones. Puede enviar una respuesta como feedback diciendo «oye, respondamos al correo»; si el usuario envía una respuesta, el asistente de correo responderá al correo. O tiene la opción de ignorar. Esto se configura en el esquema de la petición que proporcionamos, y si lo comparamos brevemente con un caso en que la decisión fue una llamada a la herramienta `write_email`, hay más opciones: la capacidad de **editar** o **aceptar**, dar feedback como antes, o ignorar. El punto clave es que las configuraciones que pasas aquí determinan lo que se renderiza al usuario en Agent Inbox. La `description` se renderiza en la bandeja justo aquí: es el propio correo. Y la `action` es simplemente el título; en este caso ves que la acción es «Email Assistant: notify», que viene directamente de aquí. En resumen, los campos de este objeto `request` se renderizan directamente en Agent Inbox y determinan qué ve el usuario y con qué puede interactuar. Pasamos ese `request` aquí al `interrupt`; y más adelante veremos que podemos conectar nuestro grafo desplegado a Agent Inbox fácilmente, de modo que todas esas interrupciones se envíen automáticamente a la bandeja.

Si entiendes eso, el resto es bastante simple. El `interrupt` recibe el feedback del usuario en esta respuesta. Con Agent Inbox, es simplemente un diccionario: `type` indica el tipo de respuesta que dio el usuario y `args` representa la carga útil del feedback específico del usuario. Por ejemplo, si dimos feedback, es de tipo `response` y podemos extraer la entrada concreta del usuario aquí y ponerla en un mensaje: le decimos al asistente «oye, el usuario quiere responder después de todo, aquí está su feedback», y vamos al agente de respuesta. Si el usuario ignoró, vamos a END y listo. Usamos el objeto `Command` como antes para ir al siguiente nodo según la interacción del usuario con la bandeja.

La llamada al LLM es la misma que antes. La única diferencia es que proporcionamos este prompt de herramientas para human in the loop, porque ahora tenemos la herramienta `Question` y queremos asegurar que aparezca en el prompt del agente. Recuerda lo que va a ocurrir: el LLM hará una llamada a herramienta, que puede ser una sobre la que ahora queremos interrumpir. Por ejemplo, `Question`, `write_email` o `schedule_meeting` son llamadas a herramientas que consideraremos sensibles y para las que queremos incluir un humano en el bucle antes de que se ejecuten. Este manejador de interrupciones lo hará: será un nuevo nodo, funcionará de forma muy parecida a lo que ya vimos, pero gestionará cada llamada a herramienta y las distintas opciones de Agent Inbox que queremos asociar a esa llamada.

Este es el flujo general. Ya nos ocupamos del router de triaje: si el usuario dio feedback en Agent Inbox, fuimos al agente de respuesta; si ignoró, terminamos. Pensemos en la herramienta `Question`: tienen sentido las mismas dos opciones de feedback; el usuario puede responder a la pregunta, dando información al agente y ayudándole a decidir qué hacer a continuación, o puede ignorar la llamada a la herramienta, en cuyo caso terminamos. Igualmente con `write_email`: el usuario puede ignorar (terminamos) o responder, es decir, dar feedback, de modo que el agente usará ese feedback para formular una llamada a herramienta mejorada. Pero verás dos opciones nuevas: con `write_email` y `schedule_meeting` también tenemos la posibilidad de **aceptar** la llamada a herramienta o **editarla**. Si la aceptamos, simplemente ejecuta la llamada tal cual y terminamos. Si la editamos, editamos la llamada a herramienta y luego ejecutamos con los argumentos editados.

Añadimos toda esta lógica. Los principios son exactamente los que vimos: es cuestión de codificar todos estos escenarios en nuestro manejador de interrupciones. Extraemos las llamadas a herramientas y aquí tenemos la lista de herramientas permitidas sobre las que queremos interrumpir con human in the loop: si la llamada a herramienta no está en esa lista, simplemente la ejecutamos y seguimos. Como antes, formateamos el correo para Agent Inbox; ya te resultará familiar. Estas son solo las configuraciones que queremos habilitar en Agent Inbox para las distintas llamadas a herramientas. Con `Question`, como se dijo, solo dejaremos que el usuario la ignore o responda directamente (no hay noción de editar o aceptar). Con escribir el correo y programar la reunión, permitimos las cuatro opciones: ignorar, responder con feedback, editar o aceptar. Formateamos la petición de interrupción como antes, pero esta vez pasamos como `action` el nombre de la llamada a herramienta y como argumentos los de la llamada, lo que permite a Agent Inbox renderizar explícitamente los argumentos. Pasamos la descripción, lo pasamos al `interrupt` y esperamos el feedback humano en Agent Inbox.

Recorramos los escenarios según el tipo de feedback del usuario. Si **acepta** la llamada, simplemente ejecutamos la herramienta: creamos un mensaje de herramienta. Si **edita** la llamada a herramienta, este caso quiero recorrerlo con cuidado. Obtenemos los argumentos editados del objeto de respuesta. Pensemos en qué queremos hacer: nuestro sistema de correo hizo una llamada a herramienta, digamos escribir un correo, pero hemos decidido editarla. Lo que queremos es propagar la edición a la propia llamada a herramienta: editar la llamada y ejecutar la herramienta con los argumentos editados. Podrías decir: ¿a quién le importa editar la llamada? Ya tenemos los argumentos nuevos, ejecutemos la herramienta con ellos sin volver a editar la llamada. Es un punto sutil que quiero dejar claro: puede causar efectos secundarios, porque imagina el historial de mensajes: tendrías una llamada a herramienta de un modelo que dice una cosa, pero la herramienta se ejecuta con argumentos distintos. El historial de mensajes es inconsistente, lo que puede confundir al agente en bucles posteriores. Por eso nos tomamos la molestia de editar la propia llamada a herramienta con los argumentos editados y luego ejecutar la herramienta. Y eso es exactamente lo que hacemos: para `write_email`, ejecutamos la herramienta; para `schedule_meeting`, ejecutamos la herramienta; y en ambos casos simplemente añadimos un mensaje de herramienta y seguimos. Es el caso más delicado de entender: lo que queremos es que el historial de mensajes sea consistente entre la llamada a herramienta y los argumentos realmente usados para ejecutarla.

Si el usuario decide **ignorar**, como se vio, terminamos en todos los casos. Si el usuario da **feedback**: el usuario dice en lenguaje natural lo que querría que hiciera el agente, y simplemente lo añadimos a nuestros mensajes como un mensaje de herramienta que indica el feedback que dio el usuario.

Compilamos el grafo y vemos que vamos al router de triaje; según la decisión, quizá vayamos al manejador de interrupciones, desde donde el usuario dará feedback, potencialmente yendo al agente de respuesta o simplemente terminando. Y en el bucle del agente de respuesta, el usuario tendrá la oportunidad de dar feedback en este manejador de interrupciones. Repasemos lo que ocurre, como mostramos en el diagrama y recorrimos en el código: si un correo se clasifica como *notify*, interrumpimos para mostrar el correo al usuario; el usuario puede ignorarlo o dar feedback; si da feedback, vamos al agente de respuesta; si lo ignora, terminamos. Si el agente hace una llamada a `write_email`, el sistema muestra el correo propuesto al humano para su revisión: el humano puede responder con feedback (el agente lo intentará de nuevo), aceptarlo, editarlo o ignorarlo (en cuyo caso terminamos). Para `schedule_meeting` es básicamente lo mismo. Y para `Question`, el usuario puede dar feedback, que es la respuesta a la pregunta, o ignorarla, en cuyo caso terminamos.

Veámoslo en acción. Compilamos nuestro asistente completo con un checkpointer, preparamos un correo para pasar y ejecutamos con `stream` hasta que nuestro asistente de correo llegue a una interrupción. Decide responder y llega a una interrupción. Este es el objeto de interrupción: imprimimos la petición de acción, que es simplemente la llamada a herramienta, la herramienta `schedule_meeting`, con los argumentos propuestos. Con el SDK de Python, recuerda que podemos usar el objeto `Command` para reanudar desde una interrupción, y recuerda que nuestro grafo espera una lista de diccionarios con una clave `type` que indica la acción. ¿Por qué? Porque es el formato de la respuesta que vamos a recibir de Agent Inbox; por eso diseñamos así el grafo. Aun así podemos usarlo con el SDK pasando el objeto de respuesta correcto. En este caso diremos «aceptar». Llegamos a otra interrupción, en `write_email`, con los argumentos del correo que podemos revisar; la aceptamos y terminamos. Podemos ver la lista completa de llamadas a herramientas: una llamada inicial a `check_calendar_availability` en la que no interrumpimos; luego `schedule_meeting`, en la que sí interrumpimos y aprobamos, así que se ejecutó; `write_email`, otra vez aprobada y ejecutada; y finalmente la llamada final, `done`. Con el SDK se ve fácilmente cómo interrumpimos en llamadas a herramientas concretas como instrumento de nuestro grafo y cómo podemos aceptarlas.

Por supuesto podemos hacer más que aceptar: podemos **editar** llamadas a herramientas. Lo mostramos con el SDK: ejecutamos con un correo hasta la primera interrupción. De nuevo, la llamada a `schedule_meeting` con sus argumentos; la duración es de 45 minutos. Creamos unos argumentos editados de la llamada: cambio la duración a 30 minutos y ejecuto. Luego la herramienta `write_email` se ejecuta, se pausa, y modifico también ese correo, pasando unos argumentos editados. Recuerda que en este caso solo ejecutamos `Command` con `resume` y pasamos como carga útil tanto el tipo de feedback como los argumentos editados; es lo que nuestro agente recibirá automáticamente de Agent Inbox. Es interesante ver cómo puedes suministrar esas cargas útiles tú mismo con el SDK. Y terminamos.

Quiero mostrarte algo interesante: miremos todo el historial de mensajes. Es el punto que mencionaba antes. Mira la propia llamada a herramienta: tiene `duration_minutes` en 30, que es lo que editamos; la llamada inicial era de 45. Está editada porque en el manejador de interrupciones editamos la propia llamada a herramienta, y ahora se ve más claro por qué. Imagina que no lo hubiéramos hecho: habríamos ejecutado la herramienta con 30 minutos, pero la llamada a herramienta seguiría teniendo 45, así que el historial de mensajes sería inconsistente. Luego, cuando el agente fuera a escribir el correo, podría confundirse: vería la llamada a herramienta con 45, pero el mensaje de herramienta con 30, y esas inconsistencias pueden causar problemas. Por eso me tomé la molestia de editar la propia llamada, y ves que nuestro historial de mensajes queda consistente. Vemos también nuestro correo editado y su llamada a herramienta editada. Y terminamos.

Ahora quiero mostrar el **feedback**, otro mecanismo interesante que quiero dejar claro frente a las ediciones. Ejecutamos hasta la primera interrupción con un correo: `schedule_meeting` de 45 minutos. Doy feedback de tipo `response` y paso mi respuesta como una cadena: le digo que programe 30 minutos en lugar de 45 y le doy algunas preferencias libres. Lo ejecuto. Lo interesante: vemos otra llamada a `schedule_meeting` pero con la duración modificada a 30 minutos, y otra vez a las dos en punto. El agente mira el feedback y actualiza la llamada a herramienta. Es distinto de editar: con la edición editamos la propia llamada a herramienta y la dejamos ejecutarse; aquí damos feedback en lenguaje natural y permitimos al agente **regenerar** la llamada a herramienta. Es otra forma de interactuar con el sistema, apropiada en algunos escenarios. Luego miramos la llamada a `write_email`: podemos dar feedback como «hazlo más corto y menos formal»; vemos que el correo se actualiza para ser algo más corto y menos formal, y entonces lo aceptamos.

Veamos la lista final de mensajes, donde hay algo interesante: tras la llamada a herramienta inicial, ahora nuestro feedback queda capturado como un mensaje de herramienta, y el agente intenta una segunda llamada a herramienta: mira nuestro feedback como mensaje de herramienta y lo intenta de nuevo. Lo vemos también con la herramienta `write_email`.

Las interrupciones también habilitan herramientas nuevas, en particular esta herramienta `Question`. Probemos un correo que hace una pregunta muy directa: «¿quiero comida india o italiana?». Vemos que se llama a la herramienta `Question`. Podemos dar feedback como tipo `response` y listar nuestra preferencia («India suena genial»), escribir el correo, ejecutarlo y terminamos.

Ahora quiero crear un **despliegue local** de nuestro asistente de correo. Hemos visto nodos interactuar con el asistente y dar feedback con el SDK; conectemos ahora el despliegue local a Agent Inbox. Ejecutamos `langgraph dev` como antes, que levanta Studio. Nos aseguramos de estar en el grafo `email_assistant_hitl`. Enviamos un correo: se ejecuta el router, se ejecuta el agente de respuesta y luego nuestro hilo se interrumpe, tal como vimos con el SDK.

Quiero explicar con cuidado el estado actual de nuestro despliegue cuando esto ocurre. Como se comenta en el notebook, el propio servidor es *stateless*; los hilos se guardan en nuestro sistema de archivos local. Ves este directorio `.langgraph_api` en la carpeta del proyecto: ahí viven todos los hilos. En el despliegue alojado, los hilos se almacenan en Postgres, pero en local están aquí, en la carpeta de tu proyecto. Lo que hacemos es mirar el hilo interrumpido en Studio. Y podemos conectarnos con estos archivos o hilos interrumpidos usando Agent Inbox. Hacemos clic en el enlace, seleccionamos «add inbox», añadimos el nombre de nuestro grafo, la URL de nuestro despliegue local, le damos un nombre y «add inbox». Vemos ese hilo, el mismo que vemos en Studio. ¿Qué ocurre realmente? Agent Inbox es solo una forma simple de ver esos archivos: son los hilos interrumpidos de tu despliegue local, guardados localmente en el directorio de tu proyecto. Hablamos antes de que la configuración del interrupt especifica lo que se renderiza aquí, y todo esto se personaliza al crear el objeto `interrupt`. En este caso me está haciendo la pregunta; respondo, envío la respuesta a nuestro grafo, el grafo toma la respuesta y la usa para crear una llamada a herramienta, que es un correo. Me parece bien y lo acepto: eso envía el correo. Ya no hay hilos interrumpidos en nuestro despliegue local. Volvemos a Studio y vemos que terminamos justo aquí con la llamada a herramienta `done`.

También quiero destacar qué envió realmente Agent Inbox de vuelta a nuestro grafo. Lo que hicimos con el SDK, crear un objeto `Command` y usarlo para reanudar el grafo, es exactamente lo que hace Agent Inbox. Es una interfaz muy simple que nos permite ver los hilos interrumpidos, guardados localmente en un sistema de archivos, y responder a ellos; la bandeja crea un objeto `Command` y lo envía de vuelta a nuestro grafo para continuar a través de la interrupción.

Hemos visto que añadimos interrupciones en puntos concretos de nuestro grafo: tras una notificación y tras llamadas a herramientas específicas. Podemos verlas en Agent Inbox y usarlo como interfaz para editar, aprobar, ignorar o dar feedback sobre nuestro agente. La bandeja está simplemente conectada a hilos interrumpidos, todos guardados localmente: piensa en la bandeja como una interfaz simple para esos archivos, que crea un objeto `Command` que se envía de vuelta al grafo para reanudar a través de la interrupción con los argumentos que especifiquemos en la bandeja.

</details>

---

## Checklist

- [ ] El payload del `interrupt` (`action`, `config`, `description`) determina lo que se renderiza en Agent Inbox.
- [ ] Respuestas de Agent Inbox: diccionario con `type` (`accept`, `edit`, `response`, `ignore`) y `args`.
- [ ] Al **editar**, hay que editar también la llamada a herramienta original para mantener coherente el historial de mensajes.
- [ ] Editar (ejecuta con argumentos nuevos) ≠ feedback (el agente regenera la llamada).


## Siguiente

Módulo 5 · Memoria.

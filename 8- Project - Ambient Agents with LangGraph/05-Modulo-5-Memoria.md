# Módulo 5 · Memoria

> **Curso:** Project: Ambient Agents with LangGraph (LangChain Academy)
> **Fuentes:** vídeo del módulo, transcripciones oficiales (`Course-Transcripts.txt`), texto "Getting Set Up" y repositorio `langchain-ai/agents-from-scratch`. Página: https://academy.langchain.com/courses/take/ambient-agents
> **Nota de fidelidad:** el código es el del repositorio, **sin modificar**. Los resúmenes salen del vídeo y del código; las transcripciones están traducidas. Los vídeos de introducción de cada módulo y el «Course Overview» no tienen transcripción en el archivo oficial y no se resumen aquí.

## Introducción

Memoria a largo plazo con el LangGraph Store: tres perfiles de preferencias (triaje, respuesta, calendario) como cadenas, actualizados por un LLM a partir del feedback humano. Incluye conexión a Gmail y despliegue alojado.

**Lección:** Memory (vídeo) + notebook(s) del repo.

**Ideas clave**
- Memoria de hilo (checkpointer) frente a memoria entre hilos (store con espacios de nombres, `put` / `search`).
- Estructura simple (cadenas) y actualización con un LLM + `with_structured_output` (perfil actualizado + justificación).
- Solo se forma memoria cuando hay feedback (editar, ignorar, responder); aceptar no la modifica.
- Studio muestra el store en la pestaña Memory; el LLM generaliza las ediciones a reglas de preferencias.
- Gmail real: credenciales OAuth, `run_ingest`, despliegue en LangSmith y `setup_cron` (cada 10 min por defecto).
- Más allá: búsqueda semántica sobre colecciones de memorias y LangMem.

**API / elementos que aparecen**
- `store.put(namespace, key, value)`, `store.search(namespace)`
- `graph.compile(checkpointer=..., store=...)`

## Código del notebook (`notebooks/memory.ipynb`)

```python
from dotenv import load_dotenv
load_dotenv("../.env")
```

```python
from langgraph.store.memory import InMemoryStore
in_memory_store = InMemoryStore()
```

```python
user_id = "1"
namespace_for_memory = (user_id, "memories")
```

```python
import uuid
memory_id = str(uuid.uuid4())
memory = {"food_preference" : "I like pizza"}
in_memory_store.put(namespace_for_memory, memory_id, memory)
```

```python
memories = in_memory_store.search(namespace_for_memory)
memories[-1].dict()
```

```python
# We need this because we want to enable threads (conversations)
from langgraph.checkpoint.memory import InMemorySaver
checkpointer = InMemorySaver()
# We need this because we want to enable across-thread memory
from langgraph.store.memory import InMemoryStore
in_memory_store = InMemoryStore()
# Compile the graph with the checkpointer and store
# graph = graph.compile(checkpointer=checkpointer, store=in_memory_store)
```

```python

%load_ext autoreload
%autoreload 2

from typing import Literal
from datetime import datetime
from pydantic import BaseModel, Field

from langchain.chat_models import init_chat_model
from langchain_core.tools import tool

from langgraph.graph import StateGraph, START, END
from langgraph.store.base import BaseStore
from langgraph.types import interrupt, Command

from email_assistant.prompts import triage_system_prompt, triage_user_prompt, agent_system_prompt_hitl_memory, default_triage_instructions, default_background, default_response_preferences, default_cal_preferences, MEMORY_UPDATE_INSTRUCTIONS, MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT
from email_assistant.tools.default.prompt_templates import HITL_MEMORY_TOOLS_PROMPT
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
    Done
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
Markdown(default_triage_instructions)
```

```python
Markdown(default_cal_preferences)
```

```python
Markdown(default_response_preferences)
```

```python
def get_memory(store, namespace, default_content=None):
    """Get memory from the store or initialize with default if it doesn't exist.
    
    Args:
        store: LangGraph BaseStore instance to search for existing memory
        namespace: Tuple defining the memory namespace, e.g. ("email_assistant", "triage_preferences")
        default_content: Default content to use if memory doesn't exist
        
    Returns:
        str: The content of the memory profile, either from existing memory or the default
    """
    # Search for existing memory with namespace and key
    user_preferences = store.get(namespace, "user_preferences")
    
    # If memory exists, return its content (the value)
    if user_preferences:
        return user_preferences.value
    
    # If memory doesn't exist, add it to the store and return the default content
    else:
        # Namespace, key, value
        store.put(namespace, "user_preferences", default_content)
        user_preferences = default_content
    
    # Return the default content
    return user_preferences
```

```python

Markdown(MEMORY_UPDATE_INSTRUCTIONS)
```

```python
Markdown(MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT)
```

```python
class UserPreferences(BaseModel):
    """Updated user preferences based on user's feedback."""
    chain_of_thought: str = Field(description="Reasoning about which user preferences need to add / update if required")
    user_preferences: str = Field(description="Updated user preferences")

def update_memory(store, namespace, messages):
    """Update memory profile in the store.
    
    Args:
        store: LangGraph BaseStore instance to update memory
        namespace: Tuple defining the memory namespace, e.g. ("email_assistant", "triage_preferences")
        messages: List of messages to update the memory with
    """

    # Get the existing memory
    user_preferences = store.get(namespace, "user_preferences")

    # Update the memory
    llm = init_chat_model("openai:gpt-4.1", temperature=0.0).with_structured_output(UserPreferences)
    result = llm.invoke(
        [
            {"role": "system", "content": MEMORY_UPDATE_INSTRUCTIONS.format(current_profile=user_preferences.value, namespace=namespace)},
        ] + messages
    )
    
    # Save the updated memory to the store
    store.put(namespace, "user_preferences", result.user_preferences)
```

```python
def triage_router(state: State, store: BaseStore) -> Command[Literal["triage_interrupt_handler", "response_agent", "__end__"]]:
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

    # Search for existing triage_preferences memory
    triage_instructions = get_memory(store, ("email_assistant", "triage_preferences"), default_triage_instructions)

    # Format system prompt with background and triage instructions
    system_prompt = triage_system_prompt.format(
        background=default_background,
        triage_instructions=triage_instructions,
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
```

```python
def triage_interrupt_handler(state: State, store: BaseStore) -> Command[Literal["response_agent", "__end__"]]:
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

    # Send to Agent Inbox and wait for response
    response = interrupt([request])[0]

    # If user provides feedback, go to response agent and use feedback to respond to email   
    if response["type"] == "response":
        # Add feedback to messages 
        user_input = response["args"]
        messages.append({"role": "user",
                        "content": f"User wants to reply to the email. Use this feedback to respond: {user_input}"
                        })
        # This is new: update triage_preferences with feedback
        update_memory(store, ("email_assistant", "triage_preferences"), [{
            "role": "user",
            "content": f"The user decided to respond to the email, so update the triage preferences to capture this."
        }] + messages)

        goto = "response_agent"

    # If user ignores email, go to END
    elif response["type"] == "ignore":
        # Make note of the user's decision to ignore the email
        messages.append({"role": "user",
                        "content": f"The user decided to ignore the email even though it was classified as notify. Update triage preferences to capture this."
                        })
        # This is new: triage_preferences with feedback
        update_memory(store, ("email_assistant", "triage_preferences"), messages)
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
def llm_call(state: State, store: BaseStore):
    """LLM decides whether to call a tool or not"""

    # Search for existing cal_preferences memory
    cal_preferences = get_memory(store, ("email_assistant", "cal_preferences"), default_cal_preferences)
    
    # Search for existing response_preferences memory
    response_preferences = get_memory(store, ("email_assistant", "response_preferences"), default_response_preferences)

    return {
        "messages": [
            llm_with_tools.invoke(
                [
                    {"role": "system", "content": agent_system_prompt_hitl_memory.format(tools_prompt=HITL_MEMORY_TOOLS_PROMPT,
                                                                                         background=default_background,
                                                                                         response_preferences=response_preferences, 
                                                                                         cal_preferences=cal_preferences)}
                ]
                + state["messages"]
            )
        ]
    }
```

```python
def interrupt_handler(state: State, store: BaseStore) -> Command[Literal["llm_call", "__end__"]]:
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
            initial_tool_call = tool_call["args"]
            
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

            # Save feedback in memory and update the write_email tool call with the edited content from Agent Inbox
            if tool_call["name"] == "write_email":
                
                # Execute the tool with edited args
                observation = tool.invoke(edited_args)
                
                # Add only the tool response message
                result.append({"role": "tool", "content": observation, "tool_call_id": current_id})

                # This is new: update the memory
                update_memory(store, ("email_assistant", "response_preferences"), [{
                    "role": "user",
                    "content": f"User edited the email response. Here is the initial email generated by the assistant: {initial_tool_call}. Here is the edited email: {edited_args}. Follow all instructions above, and remember: {MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT}."
                }])
            
            # Save feedback in memory and update the schedule_meeting tool call with the edited content from Agent Inbox
            elif tool_call["name"] == "schedule_meeting":
                
                # Execute the tool with edited args
                observation = tool.invoke(edited_args)
                
                # Add only the tool response message
                result.append({"role": "tool", "content": observation, "tool_call_id": current_id})

                # This is new: update the memory
                update_memory(store, ("email_assistant", "cal_preferences"), [{
                    "role": "user",
                    "content": f"User edited the calendar invitation. Here is the initial calendar invitation generated by the assistant: {initial_tool_call}. Here is the edited calendar invitation: {edited_args}. Follow all instructions above, and remember: {MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT}."
                }])
            
            # Catch all other tool calls
            else:
                raise ValueError(f"Invalid tool call: {tool_call['name']}")

        elif response["type"] == "ignore":

            if tool_call["name"] == "write_email":
                # Don't execute the tool, and tell the agent how to proceed
                result.append({"role": "tool", "content": "User ignored this email draft. Ignore this email and end the workflow.", "tool_call_id": tool_call["id"]})
                # Go to END
                goto = END
                # This is new: update the memory
                update_memory(store, ("email_assistant", "triage_preferences"), state["messages"] + result + [{
                    "role": "user",
                    "content": f"The user ignored the email draft. That means they did not want to respond to the email. Update the triage preferences to ensure emails of this type are not classified as respond. Follow all instructions above, and remember: {MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT}."
                }])

            elif tool_call["name"] == "schedule_meeting":
                # Don't execute the tool, and tell the agent how to proceed
                result.append({"role": "tool", "content": "User ignored this calendar meeting draft. Ignore this email and end the workflow.", "tool_call_id": tool_call["id"]})
                # Go to END
                goto = END
                # This is new: update the memory
                update_memory(store, ("email_assistant", "triage_preferences"), state["messages"] + result + [{
                    "role": "user",
                    "content": f"The user ignored the calendar meeting draft. That means they did not want to schedule a meeting for this email. Update the triage preferences to ensure emails of this type are not classified as respond. Follow all instructions above, and remember: {MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT}."
                }])

            elif tool_call["name"] == "Question":
                # Don't execute the tool, and tell the agent how to proceed
                result.append({"role": "tool", "content": "User ignored this question. Ignore this email and end the workflow.", "tool_call_id": tool_call["id"]})
                # Go to END
                goto = END
                # This is new: update the memory
                update_memory(store, ("email_assistant", "triage_preferences"), state["messages"] + result + [{
                    "role": "user",
                    "content": f"The user ignored the Question. That means they did not want to answer the question or deal with this email. Update the triage preferences to ensure emails of this type are not classified as respond. Follow all instructions above, and remember: {MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT}."
                }])

            else:
                raise ValueError(f"Invalid tool call: {tool_call['name']}")

        elif response["type"] == "response":
            # User provided feedback
            user_feedback = response["args"]
            if tool_call["name"] == "write_email":
                # Don't execute the tool, and add a message with the user feedback to incorporate into the email
                result.append({"role": "tool", "content": f"User gave feedback, which can we incorporate into the email. Feedback: {user_feedback}", "tool_call_id": tool_call["id"]})
                # This is new: update the memory
                update_memory(store, ("email_assistant", "response_preferences"), state["messages"] + result + [{
                    "role": "user",
                    "content": f"User gave feedback, which we can use to update the response preferences. Follow all instructions above, and remember: {MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT}."
                }])

            elif tool_call["name"] == "schedule_meeting":
                # Don't execute the tool, and add a message with the user feedback to incorporate into the email
                result.append({"role": "tool", "content": f"User gave feedback, which can we incorporate into the meeting request. Feedback: {user_feedback}", "tool_call_id": tool_call["id"]})
                # This is new: update the memory
                update_memory(store, ("email_assistant", "cal_preferences"), state["messages"] + result + [{
                    "role": "user",
                    "content": f"User gave feedback, which we can use to update the calendar preferences. Follow all instructions above, and remember: {MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT}."
                }])

            elif tool_call["name"] == "Question":
                # Don't execute the tool, and add a message with the user feedback to incorporate into the email
                result.append({"role": "tool", "content": f"User answered the question, which can we can use for any follow up actions. Feedback: {user_feedback}", "tool_call_id": tool_call["id"]})

            else:
                raise ValueError(f"Invalid tool call: {tool_call['name']}")

    # Update the state 
    update = {
        "messages": result,
    }

    return Command(goto=goto, update=update)
```

```python
from email_assistant.utils import show_graph

# Conditional edge function
def should_continue(state: State, store: BaseStore) -> Literal["interrupt_handler", END]:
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

# Add nodes - with store parameter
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

# Build overall workflow with store and checkpointer
overall_workflow = (
    StateGraph(State, input=StateInput)
    .add_node(triage_router)
    .add_node(triage_interrupt_handler)
    .add_node("response_agent", response_agent)
    .add_edge(START, "triage_router")
)

email_assistant = overall_workflow.compile()
show_graph(email_assistant)
```

```python
import uuid 
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command
from langgraph.store.memory import InMemoryStore

# Helper function to display memory content
def display_memory_content(store, namespace=None):
    # Display current memory content for all namespaces
    print("\n======= CURRENT MEMORY CONTENT =======")
    if namespace:
        memory = store.get(namespace, "user_preferences")
        if memory:
            print(f"\n--- {namespace[1]} ---")
            print(memory.value)
        else:
            print(f"\n--- {namespace[1]} ---")
            print("No memory found")
    else:
        for namespace in [
            ("email_assistant", "triage_preferences"),
            ("email_assistant", "response_preferences"),
            ("email_assistant", "cal_preferences"),
            ("email_assistant", "background")
        ]:
            memory = store.get(namespace, "user_preferences")
            if memory:
                print(f"\n--- {namespace[1]} ---")
                print(memory.value)
            else:
                print(f"\n--- {namespace[1]} ---")
                print("No memory found")
            print("=======================================\n")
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
checkpointer = MemorySaver()
store = InMemoryStore()
graph = overall_workflow.compile(checkpointer=checkpointer, store=store)
thread_id_1 = uuid.uuid4()
thread_config_1 = {"configurable": {"thread_id": thread_id_1}}

# Run the graph until the first interrupt 
# Email will be classified as "respond" 
# Agent will create a schedule_meeting and write_email tool call
print("Running the graph until the first interrupt...")
for chunk in graph.stream({"email_input": email_input_respond}, config=thread_config_1):
    # Inspect interrupt object if present
    if '__interrupt__' in chunk:
        Interrupt_Object = chunk['__interrupt__'][0]
        print("\nINTERRUPT OBJECT:")
        print(f"Action Request: {Interrupt_Object.value[0]['action_request']}")

# Check memory after first interrupt
display_memory_content(store)
```

```python
print(f"\nSimulating user accepting the {Interrupt_Object.value[0]['action_request']['action']} tool call...")
for chunk in graph.stream(Command(resume=[{"type": "accept"}]), config=thread_config_1):
    # Inspect interrupt object if present
    if '__interrupt__' in chunk:
        Interrupt_Object = chunk['__interrupt__'][0]
        print("\nINTERRUPT OBJECT:")
        print(f"Action Request: {Interrupt_Object.value[0]['action_request']}")
```

```python
print(f"\nSimulating user accepting the {Interrupt_Object.value[0]['action_request']['action']} tool call...")
for chunk in graph.stream(Command(resume=[{"type": "accept"}]), config=thread_config_1):
    # Inspect response_agent most recent message
    if 'response_agent' in chunk:
        chunk['response_agent']['messages'][-1].pretty_print()
    # Inspect interrupt object if present
    if '__interrupt__' in chunk:
        Interrupt_Object = chunk['__interrupt__'][0]
        print("\nINTERRUPT OBJECT:")
        print(f"Action Request: {Interrupt_Object.value[0]['action_request']}")

# Check memory after accepting the write_email tool call
display_memory_content(store)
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
checkpointer = MemorySaver()
store = InMemoryStore()
graph = overall_workflow.compile(checkpointer=checkpointer, store=store)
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

# Check memory after first interrupt
display_memory_content(store,("email_assistant", "cal_preferences"))
```

```python
# Now simulate user editing the schedule_meeting tool call
print("\nSimulating user editing the schedule_meeting tool call...")
edited_schedule_args = {
    "attendees": ["pm@client.com", "lance@company.com"],
    "subject": "Tax Planning Discussion",
    "duration_minutes": 30, # Changed from 45 to 30
    "preferred_day": "2025-04-22",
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

# Check memory after editing schedule_meeting
print("\nChecking memory after editing schedule_meeting:")
display_memory_content(store,("email_assistant", "cal_preferences"))
```

```python
display_memory_content(store,("email_assistant", "response_preferences"))
# Now simulate user editing the write_email tool call
print("\nSimulating user editing the write_email tool call...")
edited_email_args = {
    "to": "pm@client.com",
    "subject": "Re: Tax season let's schedule call",
    "content": "Thanks! I scheduled a 30-minute call next Thursday at 3:00 PM. Would that work for you?\n\nBest regards,\nLance Martin"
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

# Check memory after editing write_email
print("\nChecking memory after editing write_email:")
display_memory_content(store,("email_assistant", "response_preferences"))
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
checkpointer = MemorySaver()
store = InMemoryStore()
graph = overall_workflow.compile(checkpointer=checkpointer, store=store)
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

# Check memory after first interrupt 
display_memory_content(store, ("email_assistant", "cal_preferences"))
```

```python
print(f"\nSimulating user providing feedback for the {Interrupt_Object.value[0]['action_request']['action']} tool call...")
for chunk in graph.stream(Command(resume=[{"type": "response", "args": "Please schedule this for 30 minutes instead of 45 minutes, and I prefer afternoon meetings after 2pm."}]), config=thread_config_5):
    # Inspect interrupt object if present
    if '__interrupt__' in chunk:
        Interrupt_Object = chunk['__interrupt__'][0]
        print("\nINTERRUPT OBJECT:")
        print(f"Action Request: {Interrupt_Object.value[0]['action_request']}")

# Check memory after providing feedback for schedule_meeting
print("\nChecking memory after providing feedback for schedule_meeting:")
display_memory_content(store, ("email_assistant", "cal_preferences"))
```

```python
print(f"\nSimulating user accepting the {Interrupt_Object.value[0]['action_request']['action']} tool call...")
for chunk in graph.stream(Command(resume=[{"type": "accept"}]), config=thread_config_5):
    # Inspect interrupt object if present
    if '__interrupt__' in chunk:
        Interrupt_Object = chunk['__interrupt__'][0]
        print("\nINTERRUPT OBJECT:")
        print(f"Action Request: {Interrupt_Object.value[0]['action_request']}")

# Check memory after accepting schedule_meeting after feedback
print("\nChecking memory after accepting schedule_meeting after feedback:")
display_memory_content(store, ("email_assistant", "response_preferences"))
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

# Check memory after providing feedback for write_email
print("\nChecking memory after providing feedback for write_email:")
display_memory_content(store, ("email_assistant", "response_preferences"))
```

```python
print(f"\nSimulating user accepting the {Interrupt_Object.value[0]['action_request']['action']} tool call...")
for chunk in graph.stream(Command(resume=[{"type": "accept"}]), config=thread_config_5):
    # Inspect interrupt object if present
    if '__interrupt__' in chunk:
        Interrupt_Object = chunk['__interrupt__'][0]
        print("\nINTERRUPT OBJECT:")
        print(f"Action Request: {Interrupt_Object.value[0]['action_request']}")

# Check memory after accepting write_email after feedback
print("\nChecking memory after accepting write_email after feedback:")
display_memory_content(store, ("email_assistant", "response_preferences"))
```

```python
state = graph.get_state(thread_config_5)
for m in state.values['messages']:
    m.pretty_print()
```

## Código fuente del repositorio

<details>
<summary><code>src/email_assistant/email_assistant_hitl_memory.py</code></summary>

**`src/email_assistant/email_assistant_hitl_memory.py`**

```python
from typing import Literal

from langchain.chat_models import init_chat_model

from langgraph.graph import StateGraph, START, END
from langgraph.store.base import BaseStore
from langgraph.types import interrupt, Command

from email_assistant.tools import get_tools, get_tools_by_name
from email_assistant.tools.default.prompt_templates import HITL_MEMORY_TOOLS_PROMPT
from email_assistant.prompts import triage_system_prompt, triage_user_prompt, agent_system_prompt_hitl_memory, default_triage_instructions, default_background, default_response_preferences, default_cal_preferences, MEMORY_UPDATE_INSTRUCTIONS, MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT
from email_assistant.schemas import State, RouterSchema, StateInput, UserPreferences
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

def get_memory(store, namespace, default_content=None):
    """Get memory from the store or initialize with default if it doesn't exist.
    
    Args:
        store: LangGraph BaseStore instance to search for existing memory
        namespace: Tuple defining the memory namespace, e.g. ("email_assistant", "triage_preferences")
        default_content: Default content to use if memory doesn't exist
        
    Returns:
        str: The content of the memory profile, either from existing memory or the default
    """
    # Search for existing memory with namespace and key
    user_preferences = store.get(namespace, "user_preferences")
    
    # If memory exists, return its content (the value)
    if user_preferences:
        return user_preferences.value
    
    # If memory doesn't exist, add it to the store and return the default content
    else:
        # Namespace, key, value
        store.put(namespace, "user_preferences", default_content)
        user_preferences = default_content
    
    # Return the default content
    return user_preferences 

def update_memory(store, namespace, messages):
    """Update memory profile in the store.
    
    Args:
        store: LangGraph BaseStore instance to update memory
        namespace: Tuple defining the memory namespace, e.g. ("email_assistant", "triage_preferences")
        messages: List of messages to update the memory with
    """

    # Get the existing memory
    user_preferences = store.get(namespace, "user_preferences")
    # Update the memory
    llm = init_chat_model("openai:gpt-4.1", temperature=0.0).with_structured_output(UserPreferences)
    result = llm.invoke(
        [
            {"role": "system", "content": MEMORY_UPDATE_INSTRUCTIONS.format(current_profile=user_preferences.value, namespace=namespace)},
        ] + messages
    )
    # Save the updated memory to the store
    store.put(namespace, "user_preferences", result.user_preferences)

# Nodes 
def triage_router(state: State, store: BaseStore) -> Command[Literal["triage_interrupt_handler", "response_agent", "__end__"]]:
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

    # Search for existing triage_preferences memory
    triage_instructions = get_memory(store, ("email_assistant", "triage_preferences"), default_triage_instructions)

    # Format system prompt with background and triage instructions
    system_prompt = triage_system_prompt.format(
        background=default_background,
        triage_instructions=triage_instructions,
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

def triage_interrupt_handler(state: State, store: BaseStore) -> Command[Literal["response_agent", "__end__"]]:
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

    # Send to Agent Inbox and wait for response
    response = interrupt([request])[0]

    # If user provides feedback, go to response agent and use feedback to respond to email   
    if response["type"] == "response":
        # Add feedback to messages 
        user_input = response["args"]
        messages.append({"role": "user",
                        "content": f"User wants to reply to the email. Use this feedback to respond: {user_input}"
                        })
        # Update memory with feedback
        update_memory(store, ("email_assistant", "triage_preferences"), [{
            "role": "user",
            "content": f"The user decided to respond to the email, so update the triage preferences to capture this."
        }] + messages)

        goto = "response_agent"

    # If user ignores email, go to END
    elif response["type"] == "ignore":
        # Make note of the user's decision to ignore the email
        messages.append({"role": "user",
                        "content": f"The user decided to ignore the email even though it was classified as notify. Update triage preferences to capture this."
                        })
        # Update memory with feedback 
        update_memory(store, ("email_assistant", "triage_preferences"), messages)
        goto = END

    # Catch all other responses
    else:
        raise ValueError(f"Invalid response: {response}")

    # Update the state 
    update = {
        "messages": messages,
    }

    return Command(goto=goto, update=update)

def llm_call(state: State, store: BaseStore):
    """LLM decides whether to call a tool or not"""
    
    # Search for existing cal_preferences memory
    cal_preferences = get_memory(store, ("email_assistant", "cal_preferences"), default_cal_preferences)
    
    # Search for existing response_preferences memory
    response_preferences = get_memory(store, ("email_assistant", "response_preferences"), default_response_preferences)

    return {
        "messages": [
            llm_with_tools.invoke(
                [
                    {"role": "system", "content": agent_system_prompt_hitl_memory.format(
                        tools_prompt=HITL_MEMORY_TOOLS_PROMPT,
                        background=default_background,
                        response_preferences=response_preferences, 
                        cal_preferences=cal_preferences
                    )}
                ]
                + state["messages"]
            )
        ]
    }
    
def interrupt_handler(state: State, store: BaseStore) -> Command[Literal["llm_call", "__end__"]]:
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
            initial_tool_call = tool_call["args"]
            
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

            # Save feedback in memory and update the write_email tool call with the edited content from Agent Inbox
            if tool_call["name"] == "write_email":
                
                # Execute the tool with edited args
                observation = tool.invoke(edited_args)
                
                # Add only the tool response message
                result.append({"role": "tool", "content": observation, "tool_call_id": current_id})

                # This is new: update the memory
                update_memory(store, ("email_assistant", "response_preferences"), [{
                    "role": "user",
                    "content": f"User edited the email response. Here is the initial email generated by the assistant: {initial_tool_call}. Here is the edited email: {edited_args}. Follow all instructions above, and remember: {MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT}."
                }])
            
            # Save feedback in memory and update the schedule_meeting tool call with the edited content from Agent Inbox
            elif tool_call["name"] == "schedule_meeting":
                
                # Execute the tool with edited args
                observation = tool.invoke(edited_args)
                
                # Add only the tool response message
                result.append({"role": "tool", "content": observation, "tool_call_id": current_id})

                # This is new: update the memory
                update_memory(store, ("email_assistant", "cal_preferences"), [{
                    "role": "user",
                    "content": f"User edited the calendar invitation. Here is the initial calendar invitation generated by the assistant: {initial_tool_call}. Here is the edited calendar invitation: {edited_args}. Follow all instructions above, and remember: {MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT}."
                }])
            
            # Catch all other tool calls
            else:
                raise ValueError(f"Invalid tool call: {tool_call['name']}")

        elif response["type"] == "ignore":

            if tool_call["name"] == "write_email":
                # Don't execute the tool, and tell the agent how to proceed
                result.append({"role": "tool", "content": "User ignored this email draft. Ignore this email and end the workflow.", "tool_call_id": tool_call["id"]})
                # Go to END
                goto = END
                # This is new: update the memory
                update_memory(store, ("email_assistant", "triage_preferences"), state["messages"] + result + [{
                    "role": "user",
                    "content": f"The user ignored the email draft. That means they did not want to respond to the email. Update the triage preferences to ensure emails of this type are not classified as respond. Follow all instructions above, and remember: {MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT}."
                }])

            elif tool_call["name"] == "schedule_meeting":
                # Don't execute the tool, and tell the agent how to proceed
                result.append({"role": "tool", "content": "User ignored this calendar meeting draft. Ignore this email and end the workflow.", "tool_call_id": tool_call["id"]})
                # Go to END
                goto = END
                # This is new: update the memory
                update_memory(store, ("email_assistant", "triage_preferences"), state["messages"] + result + [{
                    "role": "user",
                    "content": f"The user ignored the calendar meeting draft. That means they did not want to schedule a meeting for this email. Update the triage preferences to ensure emails of this type are not classified as respond. Follow all instructions above, and remember: {MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT}."
                }])

            elif tool_call["name"] == "Question":
                # Don't execute the tool, and tell the agent how to proceed
                result.append({"role": "tool", "content": "User ignored this question. Ignore this email and end the workflow.", "tool_call_id": tool_call["id"]})
                # Go to END
                goto = END
                # This is new: update the memory
                update_memory(store, ("email_assistant", "triage_preferences"), state["messages"] + result + [{
                    "role": "user",
                    "content": f"The user ignored the Question. That means they did not want to answer the question or deal with this email. Update the triage preferences to ensure emails of this type are not classified as respond. Follow all instructions above, and remember: {MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT}."
                }])

            else:
                raise ValueError(f"Invalid tool call: {tool_call['name']}")

        elif response["type"] == "response":
            # User provided feedback
            user_feedback = response["args"]
            if tool_call["name"] == "write_email":
                # Don't execute the tool, and add a message with the user feedback to incorporate into the email
                result.append({"role": "tool", "content": f"User gave feedback, which can we incorporate into the email. Feedback: {user_feedback}", "tool_call_id": tool_call["id"]})
                # This is new: update the memory
                update_memory(store, ("email_assistant", "response_preferences"), state["messages"] + result + [{
                    "role": "user",
                    "content": f"User gave feedback, which we can use to update the response preferences. Follow all instructions above, and remember: {MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT}."
                }])

            elif tool_call["name"] == "schedule_meeting":
                # Don't execute the tool, and add a message with the user feedback to incorporate into the email
                result.append({"role": "tool", "content": f"User gave feedback, which can we incorporate into the meeting request. Feedback: {user_feedback}", "tool_call_id": tool_call["id"]})
                # This is new: update the memory
                update_memory(store, ("email_assistant", "cal_preferences"), state["messages"] + result + [{
                    "role": "user",
                    "content": f"User gave feedback, which we can use to update the calendar preferences. Follow all instructions above, and remember: {MEMORY_UPDATE_INSTRUCTIONS_REINFORCEMENT}."
                }])

            elif tool_call["name"] == "Question":
                # Don't execute the tool, and add a message with the user feedback to incorporate into the email
                result.append({"role": "tool", "content": f"User answered the question, which can we can use for any follow up actions. Feedback: {user_feedback}", "tool_call_id": tool_call["id"]})

            else:
                raise ValueError(f"Invalid tool call: {tool_call['name']}")

    # Update the state 
    update = {
        "messages": result,
    }

    return Command(goto=goto, update=update)

# Conditional edge function
def should_continue(state: State, store: BaseStore) -> Literal["interrupt_handler", "__end__"]:
    """Route to tool handler, or end if Done tool called"""
    messages = state["messages"]
    last_message = messages[-1]
    if last_message.tool_calls:
        for tool_call in last_message.tool_calls: 
            if tool_call["name"] == "Done":
                # TODO: Here, we could update the background memory with the email-response for follow up actions. 
                return END
            else:
                return "interrupt_handler"

# Build workflow
agent_builder = StateGraph(State)

# Add nodes - with store parameter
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

# Build overall workflow with store and checkpointer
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

<details>
<summary><code>src/email_assistant/tools/gmail/README.md</code></summary>

**`src/email_assistant/tools/gmail/README.md`**

```markdown
# Gmail Integration Tools

Connect your email assistant to Gmail and Google Calendar APIs.

## Graph

The `src/email_assistant/email_assistant_hitl_memory_gmail.py` graph is configured to use Gmail tools.
  
You simply need to run the setup below to obtain the credentials needed to run the graph with your own email.

## Setup Credentials

### 1. Set up Google Cloud Project and Enable Required APIs

#### Enable Gmail and Calendar APIs

1. Go to the [Google APIs Library and enable the Gmail API](https://developers.google.com/workspace/gmail/api/quickstart/python#enable_the_api)
2. Go to the [Google APIs Library and enable the Google Calendar API](https://developers.google.com/workspace/calendar/api/quickstart/python#enable_the_api)

#### Create OAuth Credentials

1. Authorize credentials for a desktop application [here](https://developers.google.com/workspace/gmail/api/quickstart/python#authorize_credentials_for_a_desktop_application)
2. Go to Credentials → Create Credentials → OAuth Client ID
3. Set Application Type to "Desktop app"
4. Click "Create"

> Note: If using a personal email (non-Google Workspace) select "External" under "Audience"

<img width="1496" alt="Screenshot 2025-04-26 at 7 43 57 AM" src="https://github.com/user-attachments/assets/718da39e-9b10-4a2a-905c-eda87c1c1126" />

> Then, add yourself as a test user
 
5. Save the downloaded JSON file (you'll need this in the next step)

### 2. Set Up Authentication Files

1. Move your downloaded client secret JSON file to the `.secrets` directory

```bash
# Create a secrets directory
mkdir -p src/email_assistant/tools/gmail/.secrets

# Move your downloaded client secret to the secrets directory
mv /path/to/downloaded/client_secret.json src/email_assistant/tools/gmail/.secrets/secrets.json
```

2. Run the Gmail setup script

```bash
# Run the Gmail setup script
python src/email_assistant/tools/gmail/setup_gmail.py
```

-  This will open a browser window for you to authenticate with your Google account
-  This will create a `token.json` file in the `.secrets` directory
-  This token will be used for Gmail API access

## Use With A Local Deployment

### 1. Run the Gmail Ingestion Script with Locally Running LangGraph Server

1. Once you have authentication set up, run LangGraph server locally:

```
langgraph dev
```

2. Run the ingestion script in another terminal with desired parameters:

```bash
python src/email_assistant/tools/gmail/run_ingest.py --email lance@langgraph.dev --minutes-since 1000
```

- By default, this will use the local deployment URL (http://127.0.0.1:2024) and fetch emails from the past 1000 minutes.
- It will use the LangGraph SDK to pass each email to the locally running email assistant.
- It will use the `email_assistant_hitl_memory_gmail` graph, which is configured to use Gmail tools.

#### Parameters:

- `--graph-name`: Name of the LangGraph to use (default: "email_assistant_hitl_memory_gmail")
- `--email`: The email address to fetch messages from (alternative to setting EMAIL_ADDRESS)
- `--minutes-since`: Only process emails that are newer than this many minutes (default: 60)
- `--url`: URL of the LangGraph deployment (default: http://127.0.0.1:2024)
- `--rerun`: Process emails that have already been processed (default: false)
- `--early`: Stop after processing one email (default: false)
- `--include-read`: Include emails that have already been read (by default only unread emails are processed)
- `--skip-filters`: Process all emails without filtering (by default only latest messages in threads where you're not the sender are processed)

#### Troubleshooting:

- **Missing emails?** The Gmail API applies filters to show only important/primary emails by default. You can:
  - Increase the `--minutes-since` parameter to a larger value (e.g., 1000) to fetch emails from a longer time period
  - Use the `--include-read` flag to process emails marked as "read" (by default only unread emails are processed)
  - Use the `--skip-filters` flag to include all messages (not just the latest in a thread, and including ones you sent)
  - Try running with all options to process everything: `--include-read --skip-filters --minutes-since 1000`
  - Use the `--mock` flag to test the system with simulated emails

### 2. Connect to Agent Inbox

After ingestion, you can access your all interrupted threads in Agent Inbox (https://dev.agentinbox.ai/):
* Deployment URL: http://127.0.0.1:2024
* Assistant/Graph ID: `email_assistant_hitl_memory_gmail`
* Name: `Graph Name`

## Run A Hosted Deployment

### 1. Deploy to LangGraph Platform

1. Navigate to the deployments page in LangSmith
2. Click New Deployment
3. Connect it to your fork of the [this repo](https://github.com/langchain-ai/agents-from-scratch) and desired branch
4. Give it a name like `Yourname-Email-Assistant`
5. Add the following environment variables:
   * `OPENAI_API_KEY`
   * `GMAIL_SECRET` - This is the full dictionary in `.secrets/secrets.json`
   * `GMAIL_TOKEN` - This is the full dictionary in `.secrets/token.json`
6. Click Submit 
7. Get the `API URL` (https://your-email-assistant-xxx.us.langgraph.app) from the deployment page 

### 2. Run Ingestion with Hosted Deployment

Once your LangGraph deployment is up and running, you can test the email ingestion with:

```bash
python src/email_assistant/tools/gmail/run_ingest.py --email lance@langchain.dev --minutes-since 2440 --include-read --url https://your-email-assistant-xxx.us.langgraph.app
```

### 3. Connect to Agent Inbox

After ingestion, you can access your all interrupted threads in Agent Inbox (https://dev.agentinbox.ai/):
* Deployment URL: https://your-email-assistant-xxx.us.langgraph.app
* Assistant/Graph ID: `email_assistant_hitl_memory_gmail`
* Name: `Graph Name`
* LangSmith API Key: `LANGSMITH_API_KEY`

### 4. Set up Cron Job

With a hosted deployment, you can set up a cron job to run the ingestion script at a specified interval.

To automate email ingestion, set up a scheduled cron job using the included setup script:

```bash
python src/email_assistant/tools/gmail/setup_cron.py --email lance@langchain.dev --url https://lance-email-assistant-4681ae9646335abe9f39acebbde8680b.us.langgraph.app 
```

#### Parameters:

- `--email`: Email address to fetch messages for (required)
- `--url`: LangGraph deployment URL (required)
- `--minutes-since`: Only fetch emails newer than this many minutes (default: 60)
- `--schedule`: Cron schedule expression (default: "*/10 * * * *" = every 10 minutes)
- `--graph-name`: Name of the graph to use (default: "email_assistant_hitl_memory_gmail")
- `--include-read`: Include emails marked as read (by default only unread emails are processed) (default: false)

#### How the Cron Works

The cron consists of two main components:

1. **`src/email_assistant/cron.py`**: Defines a simple LangGraph graph that:
   - Calls the same `fetch_and_process_emails` function used by `run_ingest.py`
   - Wraps this in a simple graph so that it can be run as a hosted cron using LangGraph Platform

2. **`src/email_assistant/tools/gmail/setup_cron.py`**: Creates the scheduled cron job:
   - Uses LangGraph SDK `client.crons.create` to create a cron job for the hosted `cron.py` graph

#### Managing Cron Jobs

To view, update, or delete existing cron jobs, you can use the LangGraph SDK:

```python
from langgraph_sdk import get_client

# Connect to deployment
client = get_client(url="https://your-deployment-url.us.langgraph.app")

# List all cron jobs
cron_jobs = await client.crons.list()
print(cron_jobs)

# Delete a cron job
await client.crons.delete(cron_job_id)
```

## How Gmail Ingestion Works

The Gmail ingestion process works in three main stages:

### 1. CLI Parameters → Gmail Search Query

CLI parameters are translated into a Gmail search query:

- `--minutes-since 1440` → `after:TIMESTAMP` (emails from the last 24 hours)
- `--email you@example.com` → `to:you@example.com OR from:you@example.com` (emails where you're sender or recipient)
- `--include-read` → removes `is:unread` filter (includes read messages)

For example, running:
```
python run_ingest.py --email you@example.com --minutes-since 1440 --include-read
```

Creates a Gmail API search query like:
```
(to:you@example.com OR from:you@example.com) after:1745432245
```

### 2. Search Results → Thread Processing

For each message returned by the search:

1. The script obtains the thread ID
2. Using this thread ID, it fetches the **complete thread** with all messages
3. Messages in the thread are sorted by date to identify the latest message
4. Depending on filtering options, it processes either:
   - The specific message found in the search (default behavior)
   - The latest message in the thread (when using `--skip-filters`)

### 3. Default Filters and `--skip-filters` Behavior

#### Default Filters Applied

Without `--skip-filters`, the system applies these three filters in sequence:

1. **Unread Filter** (controlled by `--include-read`):
   - Default behavior: Only processes unread messages 
   - With `--include-read`: Processes both read and unread messages
   - Implementation: Adds `is:unread` to the Gmail search query
   - This filter happens at the search level before any messages are retrieved

2. **Sender Filter**:
   - Default behavior: Skips messages sent by your own email address
   - Implementation: Checks if your email appears in the "From" header
   - Logic: `is_from_user = email_address in from_header`
   - This prevents the assistant from responding to your own emails

3. **Thread-Position Filter**:
   - Default behavior: Only processes the most recent message in each thread
   - Implementation: Compares message ID with the last message in thread
   - Logic: `is_latest_in_thread = message["id"] == last_message["id"]`
   - Prevents processing older messages when a newer reply exists
   
The combination of these filters means only the latest message in each thread that was not sent by you and is unread (unless `--include-read` is specified) will be processed.

#### Effect of `--skip-filters` Flag

When `--skip-filters` is enabled:

1. **Bypasses Sender and Thread-Position Filters**:
   - Messages sent by you will be processed
   - Messages that aren't the latest in thread will be processed
   - Logic: `should_process = skip_filters or (not is_from_user and is_latest_in_thread)`

2. **Changes Which Message Is Processed**:
   - Without `--skip-filters`: Uses the specific message found by search
   - With `--skip-filters`: Always uses the latest message in the thread
   - Even if the latest message wasn't found in the search results

3. **Unread Filter Still Applies (unless overridden)**:
   - `--skip-filters` does NOT bypass the unread filter
   - To process read messages, you must still use `--include-read`
   - This is because the unread filter happens at the search level

In summary:
- Default: Process only unread messages where you're not the sender and that are the latest in their thread
- `--skip-filters`: Process all messages found by search, using the latest message in each thread
- `--include-read`: Include read messages in the search
- `--include-read --skip-filters`: Most comprehensive, processes the latest message in all threads found by search

## Important Gmail API Limitations

The Gmail API has several limitations that affect email ingestion:

1. **Search-Based API**: Gmail doesn't provide a direct "get all emails from timeframe" endpoint
   - All email retrieval relies on Gmail's search functionality
   - Search results can be delayed for very recent messages (indexing lag)
   - Search results might not include all messages that technically match criteria

2. **Two-Stage Retrieval Process**:
   - Initial search to find relevant message IDs
   - Secondary thread retrieval to get complete conversations
   - This two-stage process is necessary because search doesn't guarantee complete thread information
```

</details>

<details>
<summary><code>src/email_assistant/tools/gmail/run_ingest.py</code></summary>

**`src/email_assistant/tools/gmail/run_ingest.py`**

```python
#!/usr/bin/env python
"""
Simple Gmail ingestion script based directly on test.ipynb that works with LangSmith tracing.

This script provides a minimal implementation for ingesting emails to the LangGraph server,
with reliable LangSmith tracing.
"""

import base64
import json
import uuid
import hashlib
import asyncio
import argparse
import os
from pathlib import Path
from datetime import datetime
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from langgraph_sdk import get_client
from dotenv import load_dotenv

load_dotenv()

# Setup paths
_ROOT = Path(__file__).parent.absolute()
_SECRETS_DIR = _ROOT / ".secrets"
TOKEN_PATH = _SECRETS_DIR / "token.json"

def extract_message_part(payload):
    """Extract content from a message part."""
    # If this is multipart, process with preference for text/plain
    if payload.get("parts"):
        # First try to find text/plain part
        for part in payload["parts"]:
            mime_type = part.get("mimeType", "")
            if mime_type == "text/plain" and part.get("body", {}).get("data"):
                data = part["body"]["data"]
                return base64.urlsafe_b64decode(data).decode("utf-8")
                
        # If no text/plain found, try text/html
        for part in payload["parts"]:
            mime_type = part.get("mimeType", "")
            if mime_type == "text/html" and part.get("body", {}).get("data"):
                data = part["body"]["data"]
                return base64.urlsafe_b64decode(data).decode("utf-8")
                
        # If we still haven't found content, recursively check for nested parts
        for part in payload["parts"]:
            content = extract_message_part(part)
            if content:
                return content
    
    # Not multipart, try to get content directly
    if payload.get("body", {}).get("data"):
        data = payload["body"]["data"]
        return base64.urlsafe_b64decode(data).decode("utf-8")

    return ""

def load_gmail_credentials():
    """
    Load Gmail credentials from token.json or environment variables.
    
    This function attempts to load credentials from multiple sources in this order:
    1. Environment variables GMAIL_TOKEN
    2. Local file at token_path (.secrets/token.json)
    
    Returns:
        Google OAuth2 Credentials object or None if credentials can't be loaded
    """
    token_data = None
    
    # 1. Try environment variable
    env_token = os.getenv("GMAIL_TOKEN")
    if env_token:
        try:
            token_data = json.loads(env_token)
            print("Using GMAIL_TOKEN environment variable")
        except Exception as e:
            print(f"Could not parse GMAIL_TOKEN environment variable: {str(e)}")
    
    # 2. Try local file as fallback
    if token_data is None:
        if TOKEN_PATH.exists():
            try:
                with open(TOKEN_PATH, "r") as f:
                    token_data = json.load(f)
                print(f"Using token from {TOKEN_PATH}")
            except Exception as e:
                print(f"Could not load token from {TOKEN_PATH}: {str(e)}")
        else:
            print(f"Token file not found at {TOKEN_PATH}")
    
    # If we couldn't get token data from any source, return None
    if token_data is None:
        print("Could not find valid token data in any location")
        return None
    
    try:
        # Create credentials object
        credentials = Credentials(
            token=token_data.get("token"),
            refresh_token=token_data.get("refresh_token"),
            token_uri=token_data.get("token_uri", "https://oauth2.googleapis.com/token"),
            client_id=token_data.get("client_id"),
            client_secret=token_data.get("client_secret"),
            scopes=token_data.get("scopes", ["https://www.googleapis.com/auth/gmail.modify"])
        )
        return credentials
    except Exception as e:
        print(f"Error creating credentials object: {str(e)}")
        return None

def extract_email_data(message):
    """Extract key information from a Gmail message."""
    headers = message['payload']['headers']
    
    # Extract key headers
    subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
    from_email = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown Sender')
    to_email = next((h['value'] for h in headers if h['name'] == 'To'), 'Unknown Recipient')
    date = next((h['value'] for h in headers if h['name'] == 'Date'), 'Unknown Date')
    
    # Extract message content
    content = extract_message_part(message['payload'])
    
    # Create email data object
    email_data = {
        "from_email": from_email,
        "to_email": to_email,
        "subject": subject,
        "page_content": content,
        "id": message['id'],
        "thread_id": message['threadId'],
        "send_time": date
    }
    
    return email_data

async def ingest_email_to_langgraph(email_data, graph_name, url="http://127.0.0.1:2024"):
    """Ingest an email to LangGraph."""
    # Connect to LangGraph server
    client = get_client(url=url)
    
    # Create a consistent UUID for the thread
    raw_thread_id = email_data["thread_id"]
    thread_id = str(
        uuid.UUID(hex=hashlib.md5(raw_thread_id.encode("UTF-8")).hexdigest())
    )
    print(f"Gmail thread ID: {raw_thread_id} → LangGraph thread ID: {thread_id}")
    
    thread_exists = False
    try:
        # Try to get existing thread info
        thread_info = await client.threads.get(thread_id)
        thread_exists = True
        print(f"Found existing thread: {thread_id}")
    except Exception as e:
        # If thread doesn't exist, create it
        print(f"Creating new thread: {thread_id}")
        thread_info = await client.threads.create(thread_id=thread_id)
    
    # If thread exists, clean up previous runs
    if thread_exists:
        try:
            # List all runs for this thread
            runs = await client.runs.list(thread_id)
            
            # Delete all previous runs to avoid state accumulation
            for run_info in runs:
                run_id = run_info.id
                print(f"Deleting previous run {run_id} from thread {thread_id}")
                try:
                    await client.runs.delete(thread_id, run_id)
                except Exception as e:
                    print(f"Failed to delete run {run_id}: {str(e)}")
        except Exception as e:
            print(f"Error listing/deleting runs: {str(e)}")
    
    # Update thread metadata with current email ID
    await client.threads.update(thread_id, metadata={"email_id": email_data["id"]})
    
    # Create a fresh run for this email
    print(f"Creating run for thread {thread_id} with graph {graph_name}")
    
    run = await client.runs.create(
        thread_id,
        graph_name,
        input={"email_input": {
            "from": email_data["from_email"],
            "to": email_data["to_email"],
            "subject": email_data["subject"],
            "body": email_data["page_content"],
            "id": email_data["id"]
        }},
        multitask_strategy="rollback",
    )
    
    print(f"Run created successfully with thread ID: {thread_id}")
    
    return thread_id, run

async def fetch_and_process_emails(args):
    """Fetch emails from Gmail and process them through LangGraph."""
    # Load Gmail credentials
    credentials = load_gmail_credentials()
    if not credentials:
        print("Failed to load Gmail credentials")
        return 1
        
    # Build Gmail service
    service = build("gmail", "v1", credentials=credentials)
    
    # Process emails
    processed_count = 0
    
    try:
        # Get messages from the specified email address
        email_address = args.email
        
        # Construct Gmail search query
        query = f"to:{email_address} OR from:{email_address}"
        
        # Add time constraint if specified
        if args.minutes_since > 0:
            # Calculate timestamp for filtering
            from datetime import timedelta
            after = int((datetime.now() - timedelta(minutes=args.minutes_since)).timestamp())
            query += f" after:{after}"
            
        # Only include unread emails unless include_read is True
        if not args.include_read:
            query += " is:unread"
            
        print(f"Gmail search query: {query}")
        
        # Execute the search
        results = service.users().messages().list(userId="me", q=query).execute()
        messages = results.get("messages", [])
        
        if not messages:
            print("No emails found matching the criteria")
            return 0
            
        print(f"Found {len(messages)} emails")
        
        # Process each email
        for i, message_info in enumerate(messages):
            # Stop early if requested
            if args.early and i > 0:
                print(f"Early stop after processing {i} emails")
                break
                
            # Check if we should reprocess this email
            if not args.rerun:
                # TODO: Add check for already processed emails
                pass
                
            # Get the full message
            message = service.users().messages().get(userId="me", id=message_info["id"]).execute()
            
            # Extract email data
            email_data = extract_email_data(message)
            
            print(f"\nProcessing email {i+1}/{len(messages)}:")
            print(f"From: {email_data['from_email']}")
            print(f"Subject: {email_data['subject']}")
            
            # Ingest to LangGraph
            thread_id, run = await ingest_email_to_langgraph(
                email_data, 
                args.graph_name,
                url=args.url
            )
            
            processed_count += 1
            
        print(f"\nProcessed {processed_count} emails successfully")
        return 0
        
    except Exception as e:
        print(f"Error processing emails: {str(e)}")
        return 1

def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description="Simple Gmail ingestion for LangGraph with reliable tracing")
    
    parser.add_argument(
        "--email", 
        type=str, 
        required=True,
        help="Email address to fetch messages for"
    )
    parser.add_argument(
        "--minutes-since", 
        type=int, 
        default=120,
        help="Only retrieve emails newer than this many minutes"
    )
    parser.add_argument(
        "--graph-name", 
        type=str, 
        default="email_assistant_hitl_memory_gmail",
        help="Name of the LangGraph to use"
    )
    parser.add_argument(
        "--url", 
        type=str, 
        default="http://127.0.0.1:2024",
        help="URL of the LangGraph deployment"
    )
    parser.add_argument(
        "--early", 
        action="store_true",
        help="Early stop after processing one email"
    )
    parser.add_argument(
        "--include-read",
        action="store_true",
        help="Include emails that have already been read"
    )
    parser.add_argument(
        "--rerun", 
        action="store_true",
        help="Process the same emails again even if already processed"
    )
    parser.add_argument(
        "--skip-filters",
        action="store_true",
        help="Skip filtering of emails"
    )
    return parser.parse_args()

if __name__ == "__main__":
    # Get command line arguments
    args = parse_args()
    
    # Run the script
    exit(asyncio.run(fetch_and_process_emails(args)))
```

</details>

<details>
<summary><code>src/email_assistant/tools/gmail/setup_cron.py</code></summary>

**`src/email_assistant/tools/gmail/setup_cron.py`**

```python
#!/usr/bin/env python
"""
Setup cron job for email ingestion in LangGraph.

This script creates a scheduled cron job in LangGraph that periodically
runs the email ingestion graph to process new emails.
"""

import argparse
import asyncio
from typing import Optional
from langgraph_sdk import get_client
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

async def main(
    email: str,
    url: Optional[str] = None,
    minutes_since: int = 60,
    schedule: str = "*/10 * * * *",
    graph_name: str = "email_assistant_hitl_memory_gmail",
    include_read: bool = False,
):
    """Set up a cron job for email ingestion"""
    # Connect to LangGraph server
    if url is None:
        client = get_client(url="http://127.0.0.1:2024")
    else:
        client = get_client(url=url)
    
    # Create cron job configuration
    cron_input = {
        "email": email,
        "minutes_since": minutes_since,
        "graph_name": graph_name,
        "url": url if url else "http://127.0.0.1:2024",
        "include_read": include_read,
        "rerun": False,
        "early": False,
        "skip_filters": False
    }
    
    # Register the cron job
    cron = await client.crons.create(
        "cron",              # The graph name for the cron
        schedule=schedule,   # Cron schedule expression
        input=cron_input     # Input parameters for the cron graph
    )
    
    print(f"Cron job created successfully with schedule: {schedule}")
    print(f"Email ingestion will run for: {email}")
    print(f"Processing emails from the past {minutes_since} minutes")
    print(f"Using graph: {graph_name}")
    
    return cron

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Set up a cron job for email ingestion in LangGraph")
    
    parser.add_argument(
        "--email",
        type=str,
        required=True,
        help="Email address to fetch messages for",
    )
    parser.add_argument(
        "--url",
        type=str,
        required=True,
        help="URL to the LangGraph server",
    )
    parser.add_argument(
        "--minutes-since",
        type=int,
        default=60,
        help="Only process emails that are less than this many minutes old",
    )
    parser.add_argument(
        "--schedule",
        type=str,
        default="*/10 * * * *",
        help="Cron schedule expression (default: every 10 minutes)",
    )
    parser.add_argument(
        "--graph-name",
        type=str,
        default="email_assistant_hitl_memory_gmail",
        help="Name of the graph to use for processing emails",
    )
    parser.add_argument(
        "--include-read",
        action="store_true",
        help="Include emails that have already been read",
    )
    
    args = parser.parse_args()
    
    asyncio.run(
        main(
            email=args.email,
            url=args.url,
            minutes_since=args.minutes_since,
            schedule=args.schedule,
            graph_name=args.graph_name,
            include_read=args.include_read,
        )
    )
```

</details>

<details>
<summary><code>src/email_assistant/cron.py</code></summary>

**`src/email_assistant/cron.py`**

```python
import os
import sys
import asyncio
from typing import Dict, Any, TypedDict
from dataclasses import dataclass, field
from langgraph.graph import StateGraph, START, END
from email_assistant.tools.gmail.run_ingest import fetch_and_process_emails

@dataclass(kw_only=True)
class JobKickoff:
    """State for the email ingestion cron job"""
    email: str
    minutes_since: int = 60
    graph_name: str = "email_assistant_hitl_memory_gmail"
    url: str = "http://127.0.0.1:2024"
    include_read: bool = False
    rerun: bool = False
    early: bool = False
    skip_filters: bool = False

async def main(state: JobKickoff):
    """Run the email ingestion process"""
    print(f"Kicking off job to fetch emails from the past {state.minutes_since} minutes")
    print(f"Email: {state.email}")
    print(f"URL: {state.url}")
    print(f"Graph name: {state.graph_name}")
    
    try:
        # Convert state to args object for fetch_and_process_emails
        class Args:
            def __init__(self, **kwargs):
                for key, value in kwargs.items():
                    setattr(self, key, value)
                print(f"Created Args with attributes: {dir(self)}")
        
        args = Args(
            email=state.email,
            minutes_since=state.minutes_since,
            graph_name=state.graph_name,
            url=state.url,
            include_read=state.include_read,
            rerun=state.rerun,
            early=state.early,
            skip_filters=state.skip_filters
        )
        
        # Print email and URL to verify they're being passed correctly
        print(f"Args email: {args.email}")
        print(f"Args url: {args.url}")
        
        # Run the ingestion process
        print("Starting fetch_and_process_emails...")
        result = await fetch_and_process_emails(args)
        print(f"fetch_and_process_emails returned: {result}")
        
        # Return the result status
        return {"status": "success" if result == 0 else "error", "exit_code": result}
    except Exception as e:
        import traceback
        print(f"Error in cron job: {str(e)}")
        print(traceback.format_exc())
        return {"status": "error", "error": str(e)}

# Build the graph
graph = StateGraph(JobKickoff)
graph.add_node("ingest_emails", main)
graph.set_entry_point("ingest_emails")
graph = graph.compile()
```

</details>

## Transcripción del vídeo

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. «LangGraph Platform» es el nombre antiguo de lo que hoy es LangSmith Deployment.

**Lance:** Hemos construido un sistema de correo que puede hacer triaje de los correos y usar herramientas para responderlos. Lo hemos evaluado y también le hemos añadido human in the loop, pero todavía no tiene la capacidad de **aprender** de ese feedback humano, y ahí entra la memoria. Es la pieza final de nuestro asistente que lo une todo.

Primero conviene explicar muy brevemente la memoria en LangGraph. Con human in the loop configuramos un checkpointer, que nos permitió pausar el agente y esperar feedback humano. Eso es lo que llamamos **memoria con alcance de hilo** (*thread-scoped*): cada interacción con el agente era un hilo, y los hilos nos permiten conservar el historial de la conversación durante una interacción dada, incluso con interrupciones. Pero ¿qué pasa si queremos conservar cierta información a través de muchas interacciones distintas, por ejemplo con el usuario? Ahí entra la noción de memoria **entre hilos o a largo plazo**, que es la que usaremos aquí.

LangGraph trae un *store* integrado que habilita esta memoria a largo plazo. El store es, simplemente, un diccionario, integrado en LangGraph por comodidad; además hay extensiones que permiten añadir stores personalizados si quieres. Puedes ejecutarlo de varias formas. En memoria es simplemente un `dict` de Python, pero sin persistencia, así que se pierde cuando, por ejemplo, termina el entorno del notebook; es muy útil para prototipado rápido. Cuando ejecutamos `langgraph dev`, creamos un servidor de desarrollo local de LangGraph que trae un store integrado que podemos usar; se guarda localmente en tu máquina y lo usaremos para pruebas con LangGraph Studio ejecutándose en local. También está LangGraph Platform, que admite despliegues de producción con Postgres.

Mostremos el store en memoria: lo importamos aquí. En el store, todo lo que quieras mantener como memoria se organiza con un espacio de nombres (*namespace*) en forma de tupla. Con el método `put` añadimos memorias al store, proporcionando una clave y un valor: `put(namespace, key, value)`. Podemos recuperar memorias fácilmente con el método `search`, por ejemplo, y vemos aquí nuestro valor. El store es accesible en cualquier nodo de LangGraph siempre que compilemos el grafo con el store. Aquí un ejemplo: llamamos a `graph.compile` con un checkpointer para la memoria con alcance de hilo y un store para la memoria entre hilos.

¿Cómo se relaciona esto con nuestro asistente? Mira nuestro flujo: cuando añadimos feedback —por ejemplo, responder a distintas llamadas a herramientas, editarlas o incluso ignorarlas— no retuvimos esa información. Pero podemos añadir un paso muy simple para actualizar nuestra memoria según el feedback proporcionado, que da a nuestro asistente la capacidad de capturar nuestras preferencias para que no tengamos que seguir diciéndole que haga las mismas cosas.

Configuremos nuestro asistente. Por ahora usaremos las mismas herramientas que con human in the loop. Lo nuevo es que guardaremos información sobre el usuario en la memoria y la actualizaremos cuando corresponda. Con la memoria hay al menos dos preguntas a considerar: ¿cómo quieres que esté estructurada la memoria? y ¿cómo quieres actualizarla? Para la estructura, para mantenerlo muy simple, usemos **cadenas**. Ya estábamos pasando a nuestro nodo LLM instrucciones de triaje por defecto, preferencias de calendario e instrucciones de respuesta simplemente como cadenas. Así que mantengamos las memorias de estas tres categorías como cadenas, pero actualizándolas. ¿Cómo queremos actualizarlas? Podemos usar un LLM para mirar cualquier feedback y actualizar la memoria directamente.

Para configurarlo definimos algunas funciones auxiliares simples para trabajar con la memoria, que toman como entradas el store, el espacio de nombres y un contenido por defecto. Este es el método para buscar memorias: se pasa un espacio de nombres, que puede ser cualquiera de estos tres —instrucciones de triaje del usuario, preferencias de calendario del usuario, preferencias de respuesta—, obtenemos del store la memoria de ese espacio de nombres; si existe, devolvemos el valor; si no existe, inicializamos la memoria con el valor por defecto y lo devolvemos. Así, al inicializar el grafo, si el store está vacío lo inicializamos con estas memorias por defecto como punto de partida, y según ejecutamos las actualizamos con el feedback humano.

¿Cómo se actualiza la memoria? Aquí entra el *prompting*. La guía de prompting de GPT-4.1 tiene buenos consejos; este modelo está entrenado específicamente para seguir instrucciones. Añado unas instrucciones muy simples sobre cómo actualizar las memorias, bastante intuitivas: básicamente, mira el perfil de memoria existente, reflexiona sobre el feedback dado según el historial de mensajes presentado, y actualiza el perfil de memoria en consecuencia. Se dan como instrucciones, con algunos pasos de razonamiento concretos y algunos ejemplos; paso el perfil de memoria actual y los mensajes. Luego usamos la función `update_memory` con las instrucciones que acabamos de definir; le pasamos el perfil de memoria actual para el espacio de nombres con el que trabajamos y también los mensajes, que vienen de nuestra interacción con el asistente de correo y contendrán cualquier feedback que queramos darle. Obtenemos un perfil nuevo de esta invocación del modelo y lo guardamos en el store. Verás otro truquito: llamamos a `with_structured_output` con un esquema simple que fuerza al modelo a devolver una cadena con el perfil actualizado junto con una justificación de los cambios realizados, lo que nos da mucha transparencia en la actualización del perfil de memoria.

En general es bastante simple: guardamos tres perfiles de memoria diferentes —que capturan las preferencias de triaje, de respuesta y de calendario—, almacenados como cadenas en el LangGraph Store, y usamos un LLM para actualizarlos según el feedback de human in the loop que recibe nuestro asistente. Lo bueno es que requiere muy pocos cambios en nuestro código. El router de triaje es idéntico al anterior, sin cambios. Hacemos un único cambio pequeño en el manejador de interrupciones: recuerda que en el manejador procesábamos aquí el feedback de respuesta del usuario, donde añadíamos los mensajes de que el usuario quiere responder al correo dado ese feedback. Solo necesitamos actualizar la memoria: pasamos el store y también el espacio de nombres. En este caso queremos actualizar las preferencias de triaje para indicar que el usuario realmente quería responder a este correo en lugar de simplemente ser notificado, y le pedimos al asistente que actualice las preferencias de triaje para capturarlo. Si ignoramos el correo, vamos a END, pero también actualizamos las preferencias de triaje, porque en este caso el usuario eligió explícitamente ignorar la notificación y queremos que quede capturado en nuestras preferencias de triaje.

En nuestra llamada al LLM solo hay un cambio menor: obtenemos de la memoria las preferencias de calendario y de respuesta y las conectamos al prompt de sistema; en lugar de usar el fondo codificado por defecto, usaremos nuestra memoria, que se actualiza continuamente.

Ahora nuestro manejador de interrupciones tiene que actualizar la memoria según el feedback, como vimos en el manejador de triaje. El resto de este código es idéntico al anterior; solo te muestro lo que cambió. Si editamos una llamada a herramienta, por ejemplo `write_email`, actualizaremos la memoria en consecuencia, indicando que el usuario editó la respuesta del correo y actualizando las preferencias de respuesta. Lo que pasamos como mensajes contiene la llamada a herramienta inicial, el correo editado y un refuerzo de las instrucciones. Este es un punto sutil: la guía de prompting de GPT-4.1 menciona que dar instrucciones al principio y al final del prompt mejora el rendimiento. Y este es un caso delicado en el que no queremos omitir nada del perfil de memoria existente, así que añadir estas instrucciones al principio y al final del prompt mejora el rendimiento. Los mismos principios se aplican a `schedule_meeting`, y asimismo a *ignore*: en el caso de ignorar, hemos decidido que no nos importa hacer ninguna de las llamadas a herramientas, lo que señala a nuestro asistente que ese correo en realidad no merece una respuesta, y por eso nos aseguramos de actualizar las preferencias de triaje. Y finalmente, con *response*: cualquier feedback relacionado con escribir un correo actualiza la memoria de preferencias de respuesta; el feedback relacionado con programar reuniones actualiza las preferencias de calendario. El resto del asistente es igual que antes: continuamos hasta la herramienta `done`. Nuestro grafo se ve igual que antes.

Probémoslo. Añado una función auxiliar simple solo para ver el contenido de la memoria. Probemos primero **aceptar** llamadas a herramientas: pasamos un correo al que queremos responder y compilamos el grafo con un checkpointer para la memoria con alcance de hilo y nuestro store para la memoria a largo plazo entre hilos. Llegamos a la primera interrupción; respondemos. Como vimos antes, tenemos una interrupción en `schedule_meeting` y vemos los argumentos de la llamada; pero además imprimo las preferencias de triaje, de respuesta y de calendario. Este es el estado inicial del store, porque al ejecutar nuestro agente inicializamos el store con nuestras preferencias por defecto. Aceptamos la llamada a `schedule_meeting`, aceptamos la de `write_email` y terminamos. También imprimo el contenido del store. Miremos uno de ellos como ejemplo: en las preferencias de calendario, se prefieren reuniones de 30 minutos, pero 15 también son aceptables. Subimos al principio y lo miramos: es idéntico. ¿Por qué? Porque aceptamos todas las llamadas a herramientas, no dimos ningún feedback y nunca activamos la formación de memoria. Recuerda, por el recorrido del código, que solo activamos la formación de memoria cuando añadimos feedback específico de human in the loop sobre ciertas llamadas a herramientas.

Mostrémoslo probando a **editar** y programar reuniones. Ejecutamos hasta la primera interrupción y miramos las preferencias de calendario: se prefieren reuniones de 30 minutos, 15 son aceptables. Ahora editamos: cambiamos la reunión de 45 minutos a 30 minutos (cambiamos la hora de inicio, así que modificamos la duración) y ejecutamos. Ahora estamos en la llamada a `write_email`. Miremos algo interesante: la memoria actual, las preferencias de calendario, y vemos que se ha modificado: ahora, al programar reuniones, se prefieren 30 minutos sobre duraciones más largas, como 45. Miró nuestra edición e intentó generalizar los cambios en las reglas de preferencias de calendario. Esto, por supuesto, es un poco un arte: se trata de hacer *prompting* al LLM para que actualice el perfil de memoria; pero lo bueno es que es totalmente transparente y puedes modificar el prompt de arriba, definido en la función `update_memory`. Otra cosa interesante que notó es que cambiamos el título: lo llamamos «tax planning discussion», y aquí era «tax planning strategy discussion». Vio ese cambio y anotó actualizar la línea de asunto de la solicitud de reunión. Es bastante genial: el LLM reflexiona sobre los cambios que hicimos mediante feedback y los usa para actualizar la memoria. Todo es totalmente configurable en el prompt que proporciones.

Ahora miremos la respuesta: es bastante larga, y digamos que quiero editar esa llamada a herramienta y la acorto. Lo ejecuto. Lo interesante: mira la respuesta y añade un nuevo punto que intenta generalizar a partir de lo que hicimos: al programar reuniones, preferir proponer una hora específica y pedir al destinatario que confirme si le funciona, en lugar de programar unilateralmente u ofrecer varias opciones a menos que sea necesario. Es nuestra llamada al LLM de actualización de memoria intentando generalizar a partir de las ediciones que hicimos; y puedes hacerle *prompting* como quieras. Y de nuevo podemos mirar el historial completo de mensajes, idéntico a lo que vimos antes con las llamadas a herramientas editadas. Lo bueno es que nuestro sistema ha intentado generalizar las actualizaciones de las reglas según las ediciones que hicimos, así que la próxima vez el sistema debería estar más alineado con nuestras preferencias.

Te muestro otro truco interesante. Como antes, estoy ahora en Studio: abro `email_assistant_hitl_memory`. Aquí está nuestro grafo con memoria. Podemos elegir un correo y pasárselo a nuestro asistente. Llegaremos a una interrupción como antes, pero quiero mostrarte algo interesante: en Studio, haz clic en la pestaña **Memory**. Se abre y permite visualizar la memoria del store de nuestro despliegue local de Studio. Recuerda que en el notebook ejecutamos un diccionario en memoria que, por supuesto, desaparece en cuanto matamos el kernel del notebook; pero en este caso es un diccionario *pickle* que se persiste en nuestra máquina local. Por supuesto, no es para producción, pero es apropiado para pruebas locales. Vemos que nuestras memorias se han inicializado: aún no hemos dado feedback, pero ya existen memorias en el store. Vamos a Agent Inbox. Aquí está el correo. Lo editamos: en lugar de la respuesta larga, escribo algo muy escueto y lo envío. No acepto, edito. Nuestro grafo se ejecuta y termina.

Quiero mostrarte algo interesante: ve a LangSmith. En la traza vemos la llamada a herramienta que se hizo, que es la edición que hicimos en Agent Inbox. ¿Y qué es esto? Lo abrimos: es la actualización de memoria. Vemos que llamó a nuestro esquema de preferencias de usuario; aquí está nuestro prompt de memoria con las instrucciones, lo que ocurrió, y reforzamos esas instrucciones al final. Y aquí está el perfil actualizado. Me gusta que da esta justificación: «El usuario editó la respuesta a la pregunta técnica del asistente para que fuera más concisa y amistosa, eliminando la mención explícita de los pasos de investigación. Un breve acuse de recibo y un tono menos formal son aceptables». Por eso y así actualizó nuestras preferencias de respuesta: vemos exactamente por qué en esta justificación. Si volvemos a Studio y abrimos Memory, vemos que las preferencias de usuario para responder se actualizaron hace poco, y el perfil se actualizó para incluir este punto sobre usar un lenguaje conciso y amistoso. Así ves lo potente que es: solo añadimos este pequeño paso para actualizar la memoria según el feedback y hace nuestro asistente mucho más personalizado con el tiempo. Se ve cómo esto reúne muchas ideas: un agente con human in the loop para revisar acciones y memoria para aprender de cualquier respuesta del feedback del usuario.

Quiero mostrar también cómo podrías **desplegarlo realmente y conectarlo a tu Gmail**. Si miras el repo, en el directorio del asistente de correo hay una carpeta `tools`. Hemos estado usando estas herramientas por defecto, que son simuladas (no se conectan a nada realmente) y son geniales para probar. También hay una carpeta `gmail` con su propio README, y un grafo `email_assistant_hitl_memory_gmail` ya configurado para usarlas. Lo que querrás hacer es configurar tus credenciales. Primero, habilitas las APIs de Gmail y Calendar siguiendo las instrucciones; luego haces un proceso OAuth bastante rápido: creamos una nueva aplicación de escritorio (puede que necesites añadirte como usuario de prueba si usas una cuenta personal). El punto clave es que guardas el archivo JSON descargado y lo añades al directorio `tools/gmail/.secrets`. Luego ejecutas este script para crear un token y eso es todo lo que necesitas. El repo explica cómo usarlo con un despliegue local: como antes, ejecutas `langgraph dev`, pero hay un script `run_ingest` que ingiere correos de una dirección concreta. Aquí está mi correo de trabajo, que he configurado. Puedes especificar el rango de tiempo para obtener correos y hay algunos parámetros útiles; por debajo simplemente usa la API de Gmail para filtrar correos según los parámetros que proporcionaste, en particular `minutes-since` y la dirección de correo, por supuesto. Los principios del agente son todos los mismos; la única diferencia es que cambiamos las herramientas: en lugar de un envío de correo simulado, ahora la herramienta se conecta de verdad a la API de Gmail, y lo ves todo en el archivo de herramientas de Gmail, donde se definen las herramientas como enviar correo, consultar calendario, programar reunión, etc.

Una vez configuradas las credenciales de Gmail, si quieres usar un despliegue alojado mediante LangGraph Platform, es bastante simple: vas a LangSmith, haces clic en *Deployments* y seleccionas *New deployment*. Se puede conectar a tu GitHub, conectando a tu fork de este repo; puedes seleccionar otra rama, ponerle nombre al despliegue y añadir la clave de API del modelo que uses, por ejemplo OpenAI. Y, importante, como se muestra aquí, añade tu autenticación como `GMAIL_SECRET` y `GMAIL_TOKEN`. Cuando acabes, pulsas *Submit*, lo que crea un despliegue. Como ejemplo, aquí hay un despliegue de mi propio correo de trabajo, y lo genial es que puedo ver trazas a lo largo del tiempo: todos los correos y las decisiones de clasificación. Aquí está la URL de mi despliegue. Si abres Agent Inbox como antes, *add inbox*, añades la URL de tu despliegue y te pedirá tu clave de API de LangSmith; como antes, das el nombre del asistente y añades la bandeja. Una vez desplegado, puedes seguir ejecutando la ingesta como antes aplicando la URL de tu despliegue; eso es para una ingesta puntual. Si quieres configurarlo como **cron job**, ejecutas `setup_cron` con tu correo y la URL de tu despliegue: usa el SDK de LangGraph para configurar un cron para tu grafo desplegado. Por defecto se ejecuta cada 10 minutos y consulta la API de Gmail para ver si ha llegado algún correo nuevo que cumpla nuestros criterios; lo ves aquí, en `setup_cron.py`, donde se configuran las entradas del cron. Aquí usamos el SDK de LangGraph para crear un cron para nuestro grafo, y ese cron se pone en marcha. Una vez configurados el despliegue y el cron, podemos añadir nuestro despliegue a Agent Inbox fácilmente: añadimos la URL del despliegue (añadirá también tu clave de API de LangSmith), le ponemos nombre y añadimos el grafo.

Aquí un ejemplo de mi correo de trabajo, depurado de cualquier cosa interesante o sensible. Solo puedo ver que llegó mi asiento de Windsurf; ninguna sorpresa, uso Windsurf, uso Cursor, uso Claude Code. Es un correo ficticio que me envié a mí mismo: es una pregunta. Respondo «sí» y genial; me gusta la respuesta y la envío, y la veo en mi carpeta de enviados de mi Gmail real. Hemos visto el proceso de crear un despliegue alojado con LangGraph Platform y conectarlo a Agent Inbox. Refuerzo un poco lo que ocurrió: con un despliegue alojado usamos Postgres como capa de persistencia, que gestiona tanto el store (las memorias, como vimos arriba) como todos nuestros hilos. En este caso, Agent Inbox simplemente está conectado a los hilos guardados en el Postgres de nuestro despliegue alojado y nos permite visualizarlos como hicimos antes con el despliegue local.

Para cerrar, quiero destacar que hay mucho más que puedes hacer con la memoria. Recuerda que ahora nuestro esquema de memoria es lo más simple posible, solo para introducir los conceptos: nuestro esquema es una cadena y siempre sobrescribimos la memoria existente con una cadena nueva. Una pregunta que surge mucho es qué pasa con el tiempo y si la memoria «explotará» al aprender cada vez más sobre el usuario. La respuesta es que puede. Por eso el store usado aquí con nuestro despliegue de LangGraph se puede configurar fácilmente para distintas modalidades de búsqueda, notablemente la **búsqueda semántica** sobre una colección de memorias: una forma alternativa de buscar en un gran conjunto de memorias según similitud semántica. También puedes ser mucho más sofisticado con el esquema de tu memoria, en lugar de usar una cadena y sobrescribirla: considera **LangMem**, que tiene muchas primitivas útiles para la gestión de memoria. La memoria es un tema grande y te dejo leer la documentación de LangMem para aprender más. Lo importante es que esto solo introduce el concepto de que human in the loop y memoria funcionan muy bien juntos para crear sistemas con feedback y personalización integrados.

Para cerrar el curso, refuerzo todo lo que hicimos. Primero, sentamos las bases de LangGraph: hablamos de nodos y aristas, de persistencia, de los fundamentos de agentes frente a workflows, introdujimos el mecanismo de interrupciones y hablamos de despliegues en LangGraph con LangGraph Platform. Luego construimos el agente, como vemos aquí en azul, con LangGraph. Lo probamos con LangSmith, mostrando la API Evaluate y pytest; mostramos cómo construir pruebas unitarias para agentes así como evaluaciones de extremo a extremo, en ese caso con un evaluador LLM como juez. Mostramos cómo añadir feedback humano e introducir una interfaz, Agent Inbox, para ver los hilos interrumpidos de nuestro agente. Y finalmente cerramos el círculo con la actualización de memoria: según el feedback humano, mostramos cómo actualizar las memorias que dictaban nuestras preferencias de respuesta, de calendario y de triaje. También mencionamos brevemente que la memoria es un tema grande y que hay muchas otras formas de estructurar las memorias con esquemas concretos como colecciones y/o usando distintos métodos de búsqueda como la similitud semántica. También mostramos cómo conectar este agente a tu Gmail real y lo mostramos funcionando en Agent Inbox con mi cuenta personal.

Aunque el correo no sea la aplicación que más te interesa, los principios mostrados aquí —construir agentes, probarlos, añadir human in the loop, añadir memoria— son generalmente aplicables, y esta arquitectura puede aplicarse a muchos tipos distintos de agentes ambientales que funcionen con distintos disparadores y realicen distintas acciones simplemente sustituyendo el conjunto de herramientas utilizado. Ves ese directorio `tools` donde cambiamos nuestras herramientas de correo por defecto por Gmail: es una forma modular bastante agradable de probar distintas herramientas con estos componentes básicos de la arquitectura. En general, espero que esto haya sido una introducción útil a la construcción de agentes ambientales, a qué son los agentes ambientales y a cómo LangGraph admite construir agentes usando estos componentes generales. Gracias.

</details>

---

## Checklist

- [ ] Memoria de hilo (checkpointer) frente a memoria entre hilos (store con espacios de nombres, `put` / `search`).
- [ ] Estructura simple (cadenas) y actualización con un LLM + `with_structured_output` (perfil actualizado + justificación).
- [ ] Solo se forma memoria cuando hay feedback (editar, ignorar, responder); aceptar no la modifica.
- [ ] Studio muestra el store en la pestaña Memory; el LLM generaliza las ediciones a reglas de preferencias.


## Siguiente

Módulo 6 · Despliegue.

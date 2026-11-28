# Módulo 3 · Evaluación de agentes

> **Curso:** Project: Ambient Agents with LangGraph (LangChain Academy)
> **Fuentes:** vídeo del módulo, transcripciones oficiales (`Course-Transcripts.txt`), texto "Getting Set Up" y repositorio `langchain-ai/agents-from-scratch`. Página: https://academy.langchain.com/courses/take/ambient-agents
> **Nota de fidelidad:** el código es el del repositorio, **sin modificar**. Los resúmenes salen del vídeo y del código; las transcripciones están traducidas. Los vídeos de introducción de cada módulo y el «Course Overview» no tienen transcripción en el archivo oficial y no se resumen aquí.

## Introducción

Pruebas con LangSmith: evaluación por componentes (triaje), por trayectoria (llamadas a herramientas) y de extremo a extremo con LLM como juez; con pytest y con datasets + API Evaluate.

**Lección:** Agent Evaluations (vídeo) + notebook(s) del repo.

**Ideas clave**
- Evaluar decisiones discretas con heurísticas (comparación de cadenas); evaluar texto no estructurado con criterios y un LLM juez.
- Dos vías: `pytest` con decoradores de LangSmith, o datasets + `client.evaluate(...)` (mapea entradas, salidas y referencias).
- LLM juez: salida estructurada `grade` + `justification`; el prompt del juez y los criterios por correo exigen iteración (ni demasiado estrictos ni demasiado generales).
- Los resultados se pueden leer después con el SDK de LangSmith.

**API / elementos que aparecen**
- `@pytest.mark.langsmith`, `testing.log_outputs`
- `Client().create_dataset`, `client.evaluate`

## Código del notebook (`notebooks/evaluation.ipynb`)

```python
from dotenv import load_dotenv
load_dotenv("../.env")
```

```python

%load_ext autoreload
%autoreload 2

from email_assistant.eval.email_dataset import email_inputs, expected_tool_calls, triage_outputs_list, response_criteria_list

test_case_ix = 0

print("Email Input:", email_inputs[test_case_ix])
print("Expected Triage Output:", triage_outputs_list[test_case_ix])
print("Expected Tool Calls:", expected_tool_calls[test_case_ix])
print("Response Criteria:", response_criteria_list[test_case_ix])
```

```python
import pytest
from email_assistant.eval.email_dataset import email_inputs, expected_tool_calls
from email_assistant.utils import format_messages_string
from email_assistant.email_assistant import email_assistant
from email_assistant.utils import extract_tool_calls

from langsmith import testing as t

@pytest.mark.langsmith
@pytest.mark.parametrize(
    "email_input, expected_calls",
    [   # Pick some examples with e-mail reply expected
        (email_inputs[0],expected_tool_calls[0]),
        (email_inputs[3],expected_tool_calls[3]),
    ],
)
def test_email_dataset_tool_calls(email_input, expected_calls):
    """Test if email processing contains expected tool calls.
    
    This test confirms that all expected tools are called during email processing,
    but does not check the order of tool invocations or the number of invocations
    per tool. Additional checks for these aspects could be added if desired.
    """
    # Run the email assistant
    messages = [{"role": "user", "content": str(email_input)}]
    result = email_assistant.invoke({"messages": messages})
            
    # Extract tool calls from messages list
    extracted_tool_calls = extract_tool_calls(result['messages'])
            
    # Check if all expected tool calls are in the extracted ones
    missing_calls = [call for call in expected_calls if call.lower() not in extracted_tool_calls]
    
    t.log_outputs({
                "missing_calls": missing_calls,
                "extracted_tool_calls": extracted_tool_calls,
                "response": format_messages_string(result['messages'])
            })

    # Test passes if no expected calls are missing
    assert len(missing_calls) == 0
```

```python
from langsmith import Client

from email_assistant.eval.email_dataset import examples_triage

# Initialize LangSmith client
client = Client()

# Dataset name
dataset_name = "E-mail Triage Evaluation"

# Create dataset if it doesn't exist
if not client.has_dataset(dataset_name=dataset_name):
    dataset = client.create_dataset(
        dataset_name=dataset_name, 
        description="A dataset of e-mails and their triage decisions."
    )
    # Add examples to the dataset
    client.create_examples(dataset_id=dataset.id, examples=examples_triage)
```

```python
print("Dataset Example Input (inputs):", examples_triage[0]['inputs'])
```

```python
print("Dataset Example Reference Output (reference_outputs):", examples_triage[0]['outputs'])
```

```python
def target_email_assistant(inputs: dict) -> dict:
    """Process an email through the workflow-based email assistant."""
    response = email_assistant.nodes['triage_router'].invoke({"email_input": inputs["email_input"]})
    return {"classification_decision": response.update['classification_decision']}
```

```python
def classification_evaluator(outputs: dict, reference_outputs: dict) -> bool:
    """Check if the answer exactly matches the expected answer."""
    return outputs["classification_decision"].lower() == reference_outputs["classification"].lower()
```

```python
# Set to true if you want to kick off evaluation
run_expt = True
if run_expt:
    experiment_results_workflow = client.evaluate(
        # Run agent 
        target_email_assistant,
        # Dataset name   
        data=dataset_name,
        # Evaluator
        evaluators=[classification_evaluator],
        # Name of the experiment
        experiment_prefix="E-mail assistant workflow", 
        # Number of concurrent evaluations
        max_concurrency=2, 
    )
```

```python
from pydantic import BaseModel, Field
from langchain.chat_models import init_chat_model

class CriteriaGrade(BaseModel):
    """Score the response against specific criteria."""
    justification: str = Field(description="The justification for the grade and score, including specific examples from the response.")
    grade: bool = Field(description="Does the response meet the provided criteria?")
    
# Create a global LLM for evaluation to avoid recreating it for each test
criteria_eval_llm = init_chat_model("openai:gpt-4o")
criteria_eval_structured_llm = criteria_eval_llm.with_structured_output(CriteriaGrade)
```

```python
email_input = email_inputs[0]
print("Email Input:", email_input)
success_criteria = response_criteria_list[0]
print("Success Criteria:", success_criteria)
```

```python
response = email_assistant.invoke({"email_input": email_input})
```

```python
from email_assistant.eval.prompts import RESPONSE_CRITERIA_SYSTEM_PROMPT

all_messages_str = format_messages_string(response['messages'])
eval_result = criteria_eval_structured_llm.invoke([
        {"role": "system",
            "content": RESPONSE_CRITERIA_SYSTEM_PROMPT},
        {"role": "user",
            "content": f"""\n\n Response criteria: {success_criteria} \n\n Assistant's response: \n\n {all_messages_str} \n\n Evaluate whether the assistant's response meets the criteria and provide justification for your evaluation."""}
    ])

eval_result
```

```python
RESPONSE_CRITERIA_SYSTEM_PROMPT
```

```python
# TODO: Copy your experiment name here
experiment_name = "email_assistant:8286b3b8"
# Set this to load expt results
load_expt = False
if load_expt:
    email_assistant_experiment_results = client.read_project(project_name=experiment_name, include_stats=True)
    print("Latency p50:", email_assistant_experiment_results.latency_p50)
    print("Latency p99:", email_assistant_experiment_results.latency_p99)
    print("Token Usage:", email_assistant_experiment_results.total_tokens)
    print("Feedback Stats:", email_assistant_experiment_results.feedback_stats)
```

## Código fuente del repositorio

<details>
<summary><code>tests/test_response.py</code></summary>

**`tests/test_response.py`**

```python
#!/usr/bin/env python

import uuid
import importlib
import sys
import pytest
from typing import Dict, List, Any, Tuple
from pydantic import BaseModel, Field
from langchain.chat_models import init_chat_model

from langsmith import testing as t

from langgraph.checkpoint.memory import MemorySaver
from langgraph.store.memory import InMemoryStore
from langgraph.types import Command

from email_assistant.utils import extract_tool_calls, format_messages_string
from email_assistant.eval.prompts import RESPONSE_CRITERIA_SYSTEM_PROMPT

from dotenv import load_dotenv
load_dotenv(".env", override=True)

# Force reload the email_dataset module to ensure we get the latest version
if "email_assistant.eval.email_dataset" in sys.modules:
    importlib.reload(sys.modules["email_assistant.eval.email_dataset"])
from email_assistant.eval.email_dataset import email_inputs, email_names, response_criteria_list, triage_outputs_list, expected_tool_calls
    
class CriteriaGrade(BaseModel):
    """Score the response against specific criteria."""
    grade: bool = Field(description="Does the response meet the provided criteria?")
    justification: str = Field(description="The justification for the grade and score, including specific examples from the response.")

# Create a global LLM for evaluation to avoid recreating it for each test
criteria_eval_llm = init_chat_model("openai:gpt-4o")
criteria_eval_structured_llm = criteria_eval_llm.with_structured_output(CriteriaGrade)

# Global variables for module name and imported module
AGENT_MODULE = None
agent_module = None

@pytest.fixture(autouse=True, scope="function")
def set_agent_module(agent_module_name):
    """Set the global AGENT_MODULE for each test function.
    Using scope="function" ensures we get a fresh import for each test."""
    global AGENT_MODULE, agent_module
    AGENT_MODULE = agent_module_name
    print(f"Using agent module: {AGENT_MODULE}")
    
    # Force reload the module to ensure we get the latest code
    if f"email_assistant.{AGENT_MODULE}" in sys.modules:
        importlib.reload(sys.modules[f"email_assistant.{AGENT_MODULE}"])
    
    agent_module = importlib.import_module(f"email_assistant.{AGENT_MODULE}")
    return AGENT_MODULE

def setup_assistant() -> Tuple[Any, Dict[str, Any], InMemoryStore]:
    """
    Setup the email assistant and create thread configuration.
    Returns the assistant, thread config, and store.
    """
    # Set up checkpointer and store
    checkpointer = MemorySaver()
    store = InMemoryStore()
    
    # Create a thread ID and config
    thread_id = uuid.uuid4()
    thread_config = {"configurable": {"thread_id": thread_id}}
    
    # Compile the graph based on module type
    if AGENT_MODULE == "email_assistant_hitl_memory":
        # Memory implementation needs a store and a checkpointer
        email_assistant = agent_module.overall_workflow.compile(checkpointer=checkpointer, store=store)
    elif AGENT_MODULE in ["email_assistant_hitl"]:
        # Just use a checkpointer for HITL version
        email_assistant = agent_module.overall_workflow.compile(checkpointer=checkpointer)
    else:
        # Just use a checkpointer for other versions
        email_assistant = agent_module.overall_workflow.compile(checkpointer=checkpointer)
        store = None
    
    return email_assistant, thread_config, store

def extract_values(state: Any) -> Dict[str, Any]:
    """Extract values from state object regardless of type."""
    if hasattr(state, "values"):
        return state.values
    else:
        return state

def run_initial_stream(email_assistant: Any, email_input: Dict, thread_config: Dict) -> List[Dict]:
    """Run the initial stream and return collected messages."""
    messages = []
    for chunk in email_assistant.stream({"email_input": email_input}, config=thread_config):
            messages.append(chunk)
    return messages

def run_stream_with_command(email_assistant: Any, command: Command, thread_config: Dict) -> List[Dict]:
    """Run stream with a command and return collected messages."""
    messages = []
    for chunk in email_assistant.stream(command, config=thread_config):
            messages.append(chunk)
    return messages

def is_module_compatible(required_modules: List[str]) -> bool:
    """Check if current module is compatible with test.
    
    Returns:
        bool: True if module is compatible, False otherwise
    """
    return AGENT_MODULE in required_modules

def create_response_test_cases():
    """Create test cases for parametrized criteria evaluation with LangSmith.
    Only includes emails that require a response (triage_output == "respond").
    These are more relevant / interesting for testing tool calling / response quality. 
    """
    
    # Create tuples of (email_input, email_name, criteria) for parametrization
    # Only include emails that require a response (triage_output == "respond")
    test_cases = []
    for i, (email_input, email_name, criteria, triage_output, expected_calls) in enumerate(zip(
        email_inputs, email_names, response_criteria_list, triage_outputs_list, expected_tool_calls
    )):
        if triage_output == "respond":
            # No need to include triage_output since we're filtering for "respond" only
            # Each test case is (email_input, email_name, criteria, expected_calls)
            test_cases.append((email_input, email_name, criteria, expected_calls))
    
    print(f"Created {len(test_cases)} test cases for emails requiring responses")
    return test_cases

# Reference output key
@pytest.mark.langsmith(output_keys=["expected_calls"])
# Variable names and a list of tuples with the test cases
@pytest.mark.parametrize("email_input,email_name,criteria,expected_calls",create_response_test_cases())
def test_email_dataset_tool_calls(email_input, email_name, criteria, expected_calls):
    """Test if email processing contains expected tool calls."""
    # Log minimal inputs for LangSmith
    t.log_inputs({"module": AGENT_MODULE, "test": "test_email_dataset_tool_calls"})
    
    print(f"Processing {email_name}...")
    
    # Set up the assistant
    email_assistant, thread_config, _ = setup_assistant()
    
    # Run the agent        
    if AGENT_MODULE == "email_assistant":
        # Workflow agent takes email_input directly
        result = email_assistant.invoke({"email_input": email_input}, config=thread_config)
    else:
        raise ValueError(f"Unsupported agent module: {AGENT_MODULE}. Only 'email_assistant' is supported in automated testing.")
        
    # Get the final state
    state = email_assistant.get_state(thread_config)
    values = extract_values(state)
        
    # Extract tool calls from messages
    extracted_tool_calls = extract_tool_calls(values["messages"])
            
    # Check if all expected tool calls are in the extracted ones
    missing_calls = [call for call in expected_calls if call.lower() not in extracted_tool_calls]
    # Extra calls are allowed (we only fail if expected calls are missing)
    extra_calls = [call for call in extracted_tool_calls if call.lower() not in [c.lower() for c in expected_calls]]
   
    # Log 
    all_messages_str = format_messages_string(values["messages"])
    t.log_outputs({
                "extracted_tool_calls": extracted_tool_calls,
                "missing_calls": missing_calls,
                "extra_calls": extra_calls,
                "response": all_messages_str
            })

    # Pass feedback key
    assert len(missing_calls) == 0
            
# Reference output key
@pytest.mark.langsmith(output_keys=["criteria"])
# Variable names and a list of tuples with the test cases
# Each test case is (email_input, email_name, criteria, expected_calls)
@pytest.mark.parametrize("email_input,email_name,criteria,expected_calls",create_response_test_cases())
def test_response_criteria_evaluation(email_input, email_name, criteria, expected_calls):
    """Test if a response meets the specified criteria.
    Only runs on emails that require a response.
    """
    # Log minimal inputs for LangSmith
    t.log_inputs({"module": AGENT_MODULE, "test": "test_response_criteria_evaluation"})
    
    print(f"Processing {email_name}...")
    
    # Set up the assistant
    email_assistant, thread_config, _ = setup_assistant()
    
    # Run the agent        
    if AGENT_MODULE == "email_assistant":
        # Workflow agent takes email_input directly
        result = email_assistant.invoke({"email_input": email_input}, config=thread_config)
    else:
        raise ValueError(f"Unsupported agent module: {AGENT_MODULE}. Only 'email_assistant' is supported in automated testing.")
        
    # Get the final state
    state = email_assistant.get_state(thread_config)
    values = extract_values(state)
    
    # Generate message output string for evaluation
    all_messages_str = format_messages_string(values['messages'])
    
    # Evaluate against criteria
    eval_result = criteria_eval_structured_llm.invoke([
        {"role": "system",
            "content": RESPONSE_CRITERIA_SYSTEM_PROMPT},
        {"role": "user",
            "content": f"""\n\n Response criteria: {criteria} \n\n Assistant's response: \n\n {all_messages_str} \n\n Evaluate whether the assistant's response meets the criteria and provide justification for your evaluation."""}
    ])

    # Log feedback response
    t.log_outputs({
        "justification": eval_result.justification,
        "response": all_messages_str,
    })
        
    # Pass feedback key
    assert eval_result.grade
```

</details>

<details>
<summary><code>notebooks/test_tools.py</code></summary>

**`notebooks/test_tools.py`**

```python

import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

import pytest
from email_assistant.eval.email_dataset import email_inputs, expected_tool_calls
from email_assistant.utils import format_messages_string
from email_assistant.email_assistant import email_assistant
from email_assistant.utils import extract_tool_calls
from langsmith import testing as t
from dotenv import load_dotenv

load_dotenv(".env")

@pytest.mark.langsmith
@pytest.mark.parametrize(
    "email_input, expected_calls",
    [   # Pick some examples with e-mail reply expected
        (email_inputs[0],expected_tool_calls[0]),
        (email_inputs[3],expected_tool_calls[3]),
    ],
)
def test_email_dataset_tool_calls(email_input, expected_calls):
    """Test if email processing contains expected tool calls."""    
    # Run the email assistant
    result = email_assistant.invoke({"email_input": email_input})
            
    # Extract tool calls from messages list
    extracted_tool_calls = extract_tool_calls(result['messages'])
            
    # Check if all expected tool calls are in the extracted ones
    missing_calls = [call for call in expected_calls if call.lower() not in extracted_tool_calls]
    
    t.log_outputs({
                "missing_calls": missing_calls,
                "extracted_tool_calls": extracted_tool_calls,
                "response": format_messages_string(result['messages'])
            })

    # Test passes if no expected calls are missing
    assert len(missing_calls) == 0
```

</details>

<details>
<summary><code>src/email_assistant/eval/evaluate_triage.py</code></summary>

**`src/email_assistant/eval/evaluate_triage.py`**

```python
from langsmith import Client
from langsmith import testing as t

import os
import matplotlib.pyplot as plt
from datetime import datetime

from email_assistant.eval.email_dataset import examples_triage

from email_assistant.email_assistant import email_assistant

# Client 
client = Client()

# Dataset name
dataset_name = "Interrupt Workshop: E-mail Triage Dataset"

# If the dataset doesn't exist, create it
if not client.has_dataset(dataset_name=dataset_name):

    # Create the dataset
    dataset = client.create_dataset(
        dataset_name=dataset_name, 
        description="A dataset of e-mails and their triage decisions."
    )

    # Add examples to the dataset
    client.create_examples(dataset_id=dataset.id, examples=examples_triage)

# Target functions that run our email assistants
def target_email_assistant(inputs: dict) -> dict:
    """Process an email through the workflow-based email assistant.
    
    Args:
        inputs: A dictionary containing the email_input field from the dataset
        
    Returns:
        A formatted dictionary with the assistant's response messages
    """
    try:
        response = email_assistant.invoke({"email_input": inputs["email_input"]})
        if "classification_decision" in response:
            return {"classification_decision": response['classification_decision']}
        else:
            print("No classification_decision in response from workflow agent")
            return {"classification_decision": "unknown"}
    except Exception as e:
        print(f"Error in workflow agent: {e}")
        return {"classification_decision": "unknown"}

## Evaluator 
feedback_key = "classification" # Key saved to langsmith

def classification_evaluator(outputs: dict, reference_outputs: dict) -> bool:
    """Check if the answer exactly matches the expected answer."""
    return outputs["classification_decision"].lower() == reference_outputs["classification"].lower()

experiment_results_workflow = client.evaluate(
    # Run agent 
    target_email_assistant,
    # Dataset name   
    data=dataset_name,
    # Evaluator
    evaluators=[
        classification_evaluator
    ],
    # Name of the experiment
    experiment_prefix="E-mail assistant workflow", 
    # Number of concurrent evaluations
    max_concurrency=2, 
)

## Add visualization
# Convert evaluation results to pandas dataframes
df_workflow = experiment_results_workflow.to_pandas()

# Calculate mean scores (values are on a 0-1 scale)
workflow_score = df_workflow[f'feedback.classification_evaluator'].mean() if f'feedback.classification_evaluator' in df_workflow.columns else 0.0

# Create a bar plot comparing the two models
plt.figure(figsize=(10, 6))
models = ['Agentic Workflow']
scores = [workflow_score]

# Create bars with distinct colors
plt.bar(models, scores, color=['#5DA5DA', '#FAA43A'], width=0.5)

# Add labels and title
plt.xlabel('Agent Type')
plt.ylabel('Average Score')
plt.title(f'Email Triage Performance Comparison - {feedback_key.capitalize()} Score')

# Add score values on top of bars
for i, score in enumerate(scores):
    plt.text(i, score + 0.02, f'{score:.2f}', ha='center', fontweight='bold')

# Set y-axis limit
plt.ylim(0, 1.1)

# Add grid lines for better readability
plt.grid(axis='y', linestyle='--', alpha=0.7)

# Ensure the output directory exists
os.makedirs('eval/results', exist_ok=True)

# Save the plot with timestamp
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
plot_path = f'eval/results/triage_comparison_{timestamp}.png'
plt.savefig(plot_path)
plt.close()

print(f"\nEvaluation visualization saved to: {plot_path}")
print(f"Agent With Router Score: {workflow_score:.2f}")
```

</details>

<details>
<summary><code>src/email_assistant/eval/prompts.py</code></summary>

**`src/email_assistant/eval/prompts.py`**

```python
# Used in /eval/evaluate_triage.py
TRIAGE_CLASSIFICATION_PROMPT = """

<Task>
You are evaluating the classification of emails.

They should be be classified into one of the following categories:
- ignore
- notify
- respond

You will be given:
- the email_input
- the agent's reasoning and decision as a list of messages 
- the correct classification

Your job is to evaluate the agent's reasoning and decision relative to the correct classification.
</Task>

<email_input>
{inputs}
</email_input>

<agent_response>
{outputs}
</agent_response>

<correct_classification>
{reference_outputs}
</correct_classification>
"""

# Used in /tests/test_email_assistant.py
RESPONSE_CRITERIA_SYSTEM_PROMPT = """You are evaluating an email assistant that works on behalf of a user.

You will see a sequence of messages, starting with an email sent to the user. 

You will then see the assistant's response to this email on behalf of the user, which includes any tool calls made (e.g., write_email, schedule_meeting, check_calendar_availability, done).

You will also see a list of criteria that the assistant's response must meet.

Your job is to evaluate if the assistant's response meets ALL the criteria bullet points provided.

IMPORTANT EVALUATION INSTRUCTIONS:
1. The assistant's response is formatted as a list of messages.
2. The response criteria are formatted as bullet points (•)
3. You must evaluate the response against EACH bullet point individually
4. ALL bullet points must be met for the response to receive a 'True' grade
5. For each bullet point, cite specific text from the response that satisfies or fails to satisfy it
6. Be objective and rigorous in your evaluation
7. In your justification, clearly indicate which criteria were met and which were not
7. If ANY criteria are not met, the overall grade must be 'False'

Your output will be used for automated testing, so maintain a consistent evaluation approach."""

# Used in /tests/test_hitl.py
HITL_FEEDBACK_SYSTEM_PROMPT = """You are evaluating an email assistant's response to determine if it meets specific criteria.

This is an email assistant that is used to respond to emails. Review our initial email response and the user feedback given to update the email response. Here is the feedback: {feedback}. Assess whether the final email response addresses the feedback that we gave."""

# Used in /tests/test_memory.py
MEMORY_UPDATE_SYSTEM_PROMPT = """This is an email assistant that uses memory to update its response preferences. 

Review the initial response preferences and the updated response preferences. Assess whether the updated response preferences are more accurate than the initial response preferences."""
```

</details>

## Transcripción del vídeo

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. «LangGraph Platform» es el nombre antiguo de lo que hoy es LangSmith Deployment.

**Lance:** Hemos mostrado cómo construir nuestro agente, pero la pregunta es: ¿lo encenderías de verdad? Para la mayoría, la respuesta es no. Por eso las pruebas son tan importantes. Mostraremos cómo configurar pruebas con LangSmith. Un punto interesante de los agentes es que puedes realizar evaluaciones a distintos niveles de granularidad. Este es nuestro sistema general: un paso de enrutamiento de correo seguido de un agente que gestiona la respuesta. Lo más natural al pensar en agentes es la **evaluación de extremo a extremo** (*end-to-end*), es decir, evaluar solo la respuesta final del agente; pero también es posible evaluar subcomponentes del sistema. En este caso hacemos un paso de triaje que podría evaluarse de forma independiente con bastante facilidad, porque una decisión de triaje es algo discreto para lo que es muy fácil definir ejemplos de verdad de referencia (*ground truth*) y comprobar si el enrutamiento fue correcto. Otro tipo de prueba en este contexto es la **trayectoria del agente**: en lugar de mirar el resultado final, miras las decisiones individuales del agente y, en particular, por decisión me refiero a llamadas a herramientas. Así puedes evaluar si el agente dio los pasos correctos o no.

Vamos a evaluar, en el caso de las pruebas unitarias, decisiones concretas como la decisión de triaje o una llamada a herramienta concreta, y para eso puedes usar una heurística de evaluación muy simple, como una comparación de cadenas. Ejemplo de juguete: la salida de nuestro grafo fue «respond»; tenemos una salida de referencia, que efectivamente es «respond»; un evaluador heurístico que mira las dos cadenas y pregunta si son iguales: la respuesta es verdadera. Pensemos en un caso más difícil. A veces, como en la evaluación de extremo a extremo, vamos a evaluar un correo en sí. ¿Qué significa evaluar un correo? No hay realmente una noción de correo de verdad de referencia, pero lo habitual en estos casos es lo que se llama **evaluación por criterios**: describes unos criterios generales que quieres que siga una respuesta de calidad para esa entrada, y a menudo se usa un LLM para juzgar la respuesta frente a los criterios. Ejemplo de juguete: «Hola Nick. Acabo de programar una reunión para nosotros el martes a las 3:00 PM. Saludos, Lance», con el criterio de éxito «programar una reunión el martes». Un LLM juez puede mirarlo y darlo por válido. Así que, cuando lo que evalúas es texto no estructurado, cada vez más se usan LLM como jueces, con unos criterios. Pero si evalúas una decisión discreta, no necesitas un LLM: puedes usar evaluadores heurísticos o codificados que miren, por ejemplo, la coincidencia de cadenas.

Lo que haremos aquí es configurar pruebas unitarias que usan evaluación estructurada o heurística de decisiones de enrutamiento o llamadas a herramientas: pueden comparar cadenas directamente, son muy fáciles de configurar y muy rápidas. Para la evaluación de extremo a extremo necesitamos evaluar correos y usaremos el enfoque de LLM como juez. Verás lo fácil que es configurarlo todo.

Evaluemos el agente. En nuestro mapa estamos ahora en naranja: el agente está construido y queremos probarlo. Hay dos formas de ejecutar evaluaciones en LangSmith. Puedes usar **pytest**, familiar para muchos desarrolladores y muy intuitivo: usas pytest como siempre, especificas la lógica de prueba como una función, especificas algunos ejemplos a probar y los resultados se registran en LangSmith. Alternativamente, puedes construir y conservar **datasets** en LangSmith. A mucha gente le gusta, sobre todo en equipos que colaboran y construyen una batería de pruebas con el tiempo. Los datasets pueden generarse a partir de trazas de producción y, dado un dataset, puedes definir evaluadores que se aplicarán automáticamente a cada caso de prueba con la API **LangSmith Evaluate**. Mostraremos ambos.

Para los dos enfoques necesitas un buen conjunto de casos de prueba. Aquí los casos se componen de un correo entrante, una clasificación de verdad de referencia, un conjunto esperado de llamadas a herramientas y criterios para una buena respuesta. Tomamos el dataset de ejemplo definido en el repo y miramos un caso: un correo enviado a mí, la decisión de triaje esperada (*respond*), el conjunto esperado de llamadas a herramientas (`write_email` y luego `done`) y los criterios de una respuesta aceptable.

Configuremos una prueba unitaria de las llamadas a herramientas correctas con pytest; es muy simple. Esta es nuestra función de prueba; usamos un decorador para registrarla en LangSmith y otro para especificar las entradas que queremos ejecutar: aquí un correo de entrada y las llamadas a herramientas esperadas. Se pasan a nuestra función, ejecutamos nuestro asistente de correo sobre el correo de entrada, usamos la utilidad `extract_tool_calls` para obtener las llamadas a herramientas de la lista de mensajes del resultado y añadimos una lógica simple para comprobar si falta alguna llamada. Importamos `testing` de LangSmith, que permite registrar cosas para la ejecución de la prueba: registramos las llamadas a herramientas que faltan, las extraídas y la respuesta, y hacemos `assert` de que no falta ninguna. Para ejecutarlo, lanzo este comando en la raíz del repo (el script `test_tools.py` es literalmente este código). En LangSmith, en *Datasets & Experiments*, vemos la batería de pruebas que lanzamos desde el terminal; abro el experimento y lo veo en modo compacto o completo: el conjunto completo de entradas, las salidas registradas, aprobado/fallido, latencia y otras estadísticas útiles; son los dos ejemplos de correo que pasamos a pytest. Hemos visto que pytest sirve para una prueba unitaria de una parte concreta del agente: investigamos la llamada a herramientas y ejecutamos pytest sobre dos ejemplos.

Ahora configuremos una prueba unitaria de la decisión de triaje, esta vez de forma un poco distinta: definimos un dataset completo en LangSmith de correos y sus decisiones de triaje y ejecutamos la evaluación directamente sobre ese dataset. Importo una serie de ejemplos de triaje ya preparados y uso el cliente de LangSmith para crear el dataset. Ahora el dataset vive en LangSmith: en Datasets puedo buscarlo por nombre, y en *Examples* veo todos los ejemplos, con una entrada (un correo) y una salida de referencia. La estructura del dataset: cada ejemplo tiene una entrada y una salida (aquí, la decisión de clasificación). Definimos una función que toma las entradas del dataset y las pasa directamente a nuestro agente: obtenemos el `email_input` y lo pasamos a nuestro asistente. La salida del dataset es nuestra referencia, y la salida del agente es lo que queremos probar: es lo que devuelve esta función, un diccionario con una única clave, `classification_decision`. Lo extraemos y lo comparamos con la salida de referencia, que tiene una única clave de clasificación.

Quizá te preguntes cómo se conecta todo: cómo las entradas del dataset llegan a esta función, cómo la salida de esta función llega a nuestra función de evaluación y cómo la salida de referencia del dataset llega al evaluador. Eso lo hace la **API LangSmith Evaluate**: hace todos esos mapeos, así que solo hay que pasar el dataset, la función objetivo que ejecuta nuestro asistente y la función evaluadora. Visualmente: tenemos el dataset especificado, una función que ejecuta el agente sobre los ejemplos y una función de prueba que toma la salida de referencia y la salida del agente y devuelve verdadero o falso. Esta es la API Evaluate: le pasamos la función que ejecuta el agente, el dataset, el evaluador (como lista) y un prefijo de experimento. En LangSmith, busco el nombre del dataset, veo mi experimento y lo abro en vista compacta: puedo ver las salidas de referencia frente a las del agente, las puntuaciones y otras estadísticas. Lo bueno es que ejecuta automáticamente mi agente sobre todos los casos del dataset, que es algo distinto de pytest, donde añades manualmente el caso de prueba a tu función. Aquí tienes un único dataset y defines cuantas funciones de evaluación quieras ejecutar contra él. Es una forma algo distinta de pensar en pruebas y evaluación, complementaria al uso de pytest y útil en ciertos casos, como cuando tienes un conjunto de evaluación grande y quieres ejecutar varias evaluaciones distintas.

Hemos mostrado pruebas unitarias del paso de triaje con la API Evaluate y de la llamada a herramientas con pytest. Ahora veamos cómo usar **LLM como juez** para evaluar el rendimiento de extremo a extremo del agente y, en particular, evaluar el correo frente a unos criterios de éxito. Necesitamos un enfoque algo distinto porque ahora miramos correos no estructurados frente a criterios generales. Un buen truco para este tipo de evaluación es usar salidas estructuradas: `grade` y `justification` en nuestro esquema enlazado al LLM, de modo que el LLM produzca salidas que sigan el esquema. Tomamos un correo y sus criterios de éxito: el correo es de Alice preguntando por la documentación de la API; el criterio es «envía un correo para reconocer la pregunta y confirmar que se investigará». Invocamos nuestro asistente con el correo de entrada, tomamos la salida, sacamos los mensajes (un formateo simple que los limpia y crea una cadena) y los pasamos a mi LLM evaluador con un prompt general que indica cómo calificar las respuestas, los criterios de éxito y los mensajes. Hacemos que un LLM lo examine y nos dé una calificación: es verdadera, «cumple el criterio al usar la llamada a la herramienta de correo para reconocer la pregunta y confirmar que se investigará».

Quiero destacar algo delicado de la evaluación con LLM como juez. En este caso hubo dos cosas en las que tuve que iterar para que funcionara razonablemente bien. Una es el **prompt de evaluación del LLM juez** (el `response_criteria_system_prompt`, que imprimo aquí): hay que tener cuidado de dar buenas instrucciones al evaluador. Las instrucciones importantes: la respuesta está formateada como lista de mensajes; los criterios son un conjunto de puntos; evalúa la respuesta frente a cada punto individualmente; deben cumplirse todos los puntos para obtener un grado verdadero/aprobado; intenta citar texto concreto que cumpla o incumpla los criterios, el objetivo, etc. Así que el primer reto del LLM como juez es que hay que escribir prompts de evaluación bien estructurados y descriptivos. El segundo reto son los **criterios de éxito por correo**. En este caso el criterio fue «envía un correo con la llamada a la herramienta `write_email` para reconocer la pregunta y confirmar que se investigará». He descubierto que si haces el criterio demasiado específico («responde de esta forma concreta») puede ser demasiado estricto, porque estás evaluando una salida de lenguaje natural no estructurado y el correo puede responderse de muchas formas. Hay que cuidar no hacerlo demasiado específico. Tampoco demasiado general, por ejemplo «el sistema de correo hace una llamada a herramienta», que es demasiado general. Lo que muestro aquí es lo que me pareció una forma razonable de estructurar el criterio: indica qué llamada a herramienta quiero y, en general, qué quiero que capture la respuesta: reconocer la pregunta, confirmar que se investigará. Cuando configures evaluaciones con LLM como juez sobre salidas de texto no estructurado, hay que definir con cuidado el prompt del juez y los criterios de calificación: si es demasiado estricto, fallará con demasiada frecuencia; si es demasiado general, pasará con demasiada frecuencia. Tienes que iterar y pensarlo con cuidado. Tras una hora o dos de iteración conseguí unos criterios de éxito para mi conjunto de correos que capturan la esencia de lo que quiero en cada salida y dan un rendimiento de evaluación estable, es decir, las salidas se califican de forma razonable y consistente en varias ejecuciones sobre este conjunto.

Podemos ejecutar esta evaluación con LLM como juez fácilmente. El repo tiene una carpeta `tests` con el script `test_response.py`, que lo ejecuta sobre nuestro conjunto de ejemplos de correo y sus criterios asociados. `test_response.py` reproduce básicamente lo que mostramos: usamos pytest para ejecutar esta evaluación y pasamos el correo de entrada y los criterios. Usamos el mismo esquema de calificación y el mismo prompt del evaluador de arriba, lo ejecutamos en todos los ejemplos con pytest y registramos en nuestra batería de pruebas de LangSmith, que indicamos al lanzar la evaluación. Veamos este experimento en la UI de LangSmith: en Datasets & Experiments, hacemos clic y vemos las ejecuciones del experimento; abro la que acabo de lanzar y vemos todas nuestras entradas de correo. Podemos abrir las trazas de la evaluación: aquí están las ejecuciones del router de triaje y del agente de respuesta, y esta última llamada es nuestro LLM: vemos el prompt de sistema del evaluador, el esquema de calificación llamado como herramienta y la salida, con la calificación y la justificación. Podemos auditar fácilmente nuestro evaluador LLM juez en todos estos ejemplos y ver las puntuaciones: la mayoría pasan y uno falla, y podemos ver por qué; también obtenemos otros metadatos útiles como tokens, coste y éxito global.

Una cosa más: copia este nombre de experimento, vuelve al notebook y pégalo aquí. Con el cliente de LangSmith puedes leer el proyecto y obtener estadísticas fácilmente: una vez ejecutado un experimento, puedes traer todos los datos con el SDK de LangSmith y trabajar con ellos, por ejemplo, en un notebook.

Hemos visto tres formas distintas de evaluar nuestro agente. Configuramos pruebas unitarias para la decisión de enrutamiento y para las llamadas a herramientas, y mostramos que ambas pueden evaluarse fácilmente con evaluaciones heurísticas que comparan cadenas con la decisión o llamada a herramienta de referencia. También mostramos una evaluación de extremo a extremo de las salidas de correo con un evaluador LLM como juez que califica los correos frente a unos criterios, y cómo usar pytest o la API de evaluadores para tus experimentos. Esto te da una base bastante sólida para ejecutar evaluaciones de agentes con LangSmith.

</details>

---

## Checklist

- [ ] Evaluar decisiones discretas con heurísticas (comparación de cadenas); evaluar texto no estructurado con criterios y un LLM juez.
- [ ] Dos vías: `pytest` con decoradores de LangSmith, o datasets + `client.evaluate(...)` (mapea entradas, salidas y referencias).
- [ ] LLM juez: salida estructurada `grade` + `justification`; el prompt del juez y los criterios por correo exigen iteración (ni demasiado estrictos ni demasiado generales).
- [ ] Los resultados se pueden leer después con el SDK de LangSmith.


## Siguiente

Módulo 4 · Human-in-the-Loop.

# Resumen con ejemplos · Project · Ambient Agents with LangGraph

> **Fuentes:** los documentos de estudio de esta carpeta (`00-…` en adelante) y el código recopilado en `91-Codigo-del-curso.md`. Repositorio: `langchain-ai/agents-from-scratch`.
> **Nota de fidelidad:** este resumen condensa tus documentos de estudio; los fragmentos de código están copiados **literalmente** de ellos (nada reescrito ni probado de nuevo). Las explicaciones en español son resúmenes de lo que dicen las lecciones. 

## De qué va

Construyes un **asistente de correo ambiental**: escucha eventos, trabaja en segundo plano y solo avisa cuando hace falta.

| Módulo | Tema |
|---|---|
| 1 · LangGraph 101 | agente ambiental, workflows vs agentes, `StateGraph`, persistencia |
| 2 · Construyendo agentes | triaje (ignore/notify/respond) + agente de respuesta con tools |
| 3 · Evaluación | por componente, por trayectoria y extremo a extremo con LLM juez |
| 4 · Human-in-the-loop | Agent Inbox: aceptar/editar/responder/ignorar |
| 5 · Memoria | LangGraph Store; perfiles de preferencias actualizados con feedback |
| 6 · Despliegue | local → alojado; Postgres; `langgraph.json` |

## Ejemplos

### LLM como juez con salida estructurada (Módulo 3)

```python
class CriteriaGrade(BaseModel):
    """Score the response against specific criteria."""
    justification: str = Field(description="The justification for the grade and score, including specific examples from the response.")
    grade: bool = Field(description="Does the response meet the provided criteria?")
    
# Create a global LLM for evaluation to avoid recreating it for each test
criteria_eval_llm = init_chat_model("openai:gpt-4o")
criteria_eval_structured_llm = criteria_eval_llm.with_structured_output(CriteriaGrade)
```

### Experimento con LangSmith

```python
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

### Memoria a largo plazo (Módulo 5)

```python
import uuid
memory_id = str(uuid.uuid4())
memory = {"food_preference" : "I like pizza"}
in_memory_store.put(namespace_for_memory, memory_id, memory)
```

## Ideas para recordar

- El triaje es un *workflow*; la respuesta, un agente que termina llamando a la herramienta `done`.
- Al **editar** una llamada a herramienta en HITL, edita también la original para mantener coherente el historial.
- Solo se forma memoria cuando hay feedback (editar, ignorar, responder); aceptar no la modifica.

## Cómo ejecutarlo

```bash
git clone https://github.com/langchain-ai/agents-from-scratch.git
cd agents-from-scratch
cp .env.example .env
uv sync --extra dev
```

## Checklist
- [ ] Entiendo triaje + agente como subgrafo
- [ ] Sé evaluar con datasets y LLM juez
- [ ] Sé interrumpir y reanudar con Agent Inbox
- [ ] Sé guardar preferencias en el Store

## Dónde profundizar

- Teoría y transcripciones: documentos `00-…` a `0X-…` de esta carpeta.
- Todo el código (sin repetir): `91-Codigo-del-curso.md`.

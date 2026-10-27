# Resumen con ejemplos · Introduction to LangGraph (Python)

> **Fuentes:** los documentos de estudio de esta carpeta (`00-…` en adelante) y el código recopilado en `91-Codigo-del-curso.md`. Repositorio: `langchain-ai/langchain-academy`, carpetas `module-1` … `module-6`.
> **Nota de fidelidad:** este resumen condensa tus documentos de estudio; los fragmentos de código están copiados **literalmente** de ellos (nada reescrito ni probado de nuevo). Las explicaciones en español son resúmenes de lo que dicen las lecciones. 

## De qué va

Seis módulos que construyen, paso a paso, la teoría de LangGraph: del grafo simple al despliegue.

| Módulo | Contenido |
|---|---|
| 1 · Introducción | grafo simple, cadena, router, agente ReAct, agente con memoria |
| 2 · Estado y memoria | esquemas de estado, reductores, esquemas múltiples, mensajes, chatbot con resumen |
| 3 · UX y HITL | streaming, breakpoints, edición de estado, interrupciones dinámicas, *time travel* |
| 4 · Asistente | paralelización, subgrafos, map-reduce, asistente de investigación |
| 5 · Memoria a largo plazo | LangGraph Store, perfil y colección, Trustcall, `task_mAIstro` |
| 6 · Despliegue | conceptos de la plataforma, `langgraph.json`, double texting, assistants |

## Ideas clave con ejemplos

### Un grafo = estado + nodos + aristas

```python
class State(TypedDict):
    graph_state: str
```

Una arista condicional decide el siguiente nodo:

```python
def decide_mood(state) -> Literal["node_2", "node_3"]:
    
    # Often, we will use state to decide on the next node to visit
    user_input = state['graph_state'] 
    
    # Here, let's just do a 50 / 50 split between nodes 2, 3
    if random.random() < 0.5:

        # 50% of the time, we return Node 2
        return "node_2"
    
    # 50% of the time, we return Node 3
    return "node_3"
```

```python
# Build graph
builder = StateGraph(State)
builder.add_node("node_1", node_1)
builder.add_node("node_2", node_2)
builder.add_node("node_3", node_3)

# Logic
builder.add_edge(START, "node_1")
builder.add_conditional_edges("node_1", decide_mood)
builder.add_edge("node_2", END)
builder.add_edge("node_3", END)

# Add
graph = builder.compile()
```

### Map-reduce con `Send`

```python
from langgraph.types import Send
def continue_to_jokes(state: OverallState):
    return [Send("generate_joke", {"subject": s}) for s in state["subjects"]]
```

### Tabla de ideas por módulo

| Idea | Resumen |
|---|---|
| Reductor | sin reductor un valor se sobrescribe; con reductor se combina (`add_messages`) |
| Checkpointer + `thread_id` | memoria de la conversación |
| Breakpoint | exige checkpointer; `update_state` crea un nuevo checkpoint |
| Replay vs fork | replay repite; fork crea una rama nueva |
| Store | comparte memoria **entre hilos** (perfil frente a colección) |
| Despliegue | Redis (streaming/cancelación) + Postgres (memoria y cola) |

## Cómo ejecutarlo

```bash
git clone https://github.com/langchain-ai/langchain-academy.git
cd langchain-academy
```
(El README del repo y `00-Bienvenida-y-preparacion.md` tienen el resto de pasos.)

## Checklist
- [ ] Sé definir estado, nodos y aristas condicionales
- [ ] Entiendo reductores y `add_messages`
- [ ] Sé usar checkpointer, breakpoints y `Command`
- [ ] Distingo memoria de hilo y Store

## Dónde profundizar

- Teoría y transcripciones: documentos `00-…` a `0X-…` de esta carpeta.
- Todo el código (sin repetir): `91-Codigo-del-curso.md`.

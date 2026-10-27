# Resumen con ejemplos · Quickstart · LangGraph Essentials (Python)

> **Fuentes:** los documentos de estudio de esta carpeta (`00-…` en adelante) y el código recopilado en `91-Codigo-del-curso.md`. Repositorio: `langchain-ai/lca-langgraph-essentials`.
> **Nota de fidelidad:** este resumen condensa tus documentos de estudio; los fragmentos de código están copiados **literalmente** de ellos (nada reescrito ni probado de nuevo). Las explicaciones en español son resúmenes de lo que dicen las lecciones. 

## De qué va

Seis lecciones sobre los fundamentos de LangGraph.

| Lección | Idea central |
|---|---|
| L1 | estado + nodos + aristas; el grafo se compila e invoca |
| L2 | *super steps* y reductores: el control sigue a las aristas, los datos no |
| L3 | aristas condicionales o `Command(update, goto)` |
| L4 | checkpointer + `thread_id` = memoria entre invocaciones |
| L5 | `interrupt` / `Command(resume)`; el nodo se reejecuta desde el inicio |
| L6 | flujo completo de email con paralelismo, `Command` y human-in-the-loop |

## Ejemplo: `interrupt` + `Command` en un nodo

```python
def node_a(state: State) -> State:
    print(f"node a is receiving {state['nlist']}")
    note = "Hello World from Node a"
    return(State(nlist = [note]))
```

Al reanudar con `Command(resume=...)`, el valor llega a la variable que recibe `interrupt(...)` (aquí `admin`).

## Cómo ejecutarlo

```bash
git clone https://github.com/langchain-ai/lca-langgraph-essentials.git
cd ./lca-langgraph-essentials/python
cp example.env .env
uv sync
cp .env ./studio/.
cd studio
```

## Checklist
- [ ] Sé construir y compilar un grafo
- [ ] Sé enrutar con aristas condicionales o `Command`
- [ ] Sé pausar y reanudar con `interrupt`

## Dónde profundizar

- Teoría y transcripciones: documentos `00-…` a `0X-…` de esta carpeta.
- Todo el código (sin repetir): `91-Codigo-del-curso.md`.

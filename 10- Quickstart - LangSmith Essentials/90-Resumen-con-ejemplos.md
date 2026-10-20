# Resumen con ejemplos · Quickstart · LangSmith Essentials

> **Fuentes:** los documentos de estudio de esta carpeta (`00-…` en adelante) y el código recopilado en `91-Codigo-del-curso.md`. Repositorio: `langchain-ai/lca-langsmith-essentials` (agente de la pizzería LangSlice).
> **Nota de fidelidad:** este resumen condensa tus documentos de estudio; los fragmentos de código están copiados **literalmente** de ellos (nada reescrito ni probado de nuevo). Las explicaciones en español son resúmenes de lo que dicen las lecciones. 

## De qué va

Recorres el **ADLC** (Build → Test → Deploy → Monitor) con LangSmith sobre un agente real.

| Módulo | Etapa | Idea |
|---|---|---|
| 1 | Build | trazas, Studio, depurar un bug sin error |
| 2 | Test | datasets desde trazas, evaluadores, experimentos |
| 3 | Deploy | `langgraph dev` vs `up` vs `deploy` |
| 4 | Monitor | evaluadores online, colas de anotación, Insights, alertas |
| 5 | Cierre | llevar hallazgos de producción a Test; LangSmith Engine |

## Ejemplos

### Trazar tus propias funciones

```python
@traceable
def get_ingredient(name: str) -> dict[str, Any] | None:
```

### Lanzar un experimento

```python
def main() -> None:
    dataset = os.environ["DATASET_NAME"]

    evaluate(
        evaluation_target,
        data=dataset,
        evaluators=[ingredient_stock_evaluator],
        experiment_prefix="stock-fixed",
    )


if __name__ == "__main__":
    main()
```

### Probar en local con Studio

```bash
cd lca-langsmith-essentials/langgraph-agent
uv run langgraph dev
```

## Ideas para recordar

- Run = un paso; traza = recorrido completo; thread = conversación.
- Una experiencia sin errores no significa buen comportamiento.
- Experimento = dataset + evaluadores + target; cambia una sola cosa y compara con una línea base.

## Cómo ejecutarlo

```bash
git clone https://github.com/langchain-ai/lca-langsmith-essentials
cd lca-langsmith-essentials
cp .env.example .env     # y rellena las claves
cd langgraph-agent
uv sync
```

## Checklist
- [ ] Leo trazas y encuentro un bug que no lanza error
- [ ] Construyo dataset + evaluador + experimento
- [ ] Distingo `dev` / `up` / `deploy`
- [ ] Configuro evaluadores online y alertas

## Dónde profundizar

- Teoría y transcripciones: documentos `00-…` a `0X-…` de esta carpeta.
- Todo el código (sin repetir): `91-Codigo-del-curso.md`.

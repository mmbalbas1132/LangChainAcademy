# Resumen con ejemplos · Project · Deep Research with LangGraph

> **Fuentes:** los documentos de estudio de esta carpeta (`00-…` en adelante) y el código recopilado en `91-Codigo-del-curso.md`. Repositorio: `langchain-ai/deep_research_from_scratch`.
> **Nota de fidelidad:** este resumen condensa tus documentos de estudio; los fragmentos de código están copiados **literalmente** de ellos (nada reescrito ni probado de nuevo). Las explicaciones en español son resúmenes de lo que dicen las lecciones. 

## De qué va

Construyes un sistema de **investigación profunda** en tres fases: *scope → research → write*.

| Módulo | Tema |
|---|---|
| 2 · Scoping | aclarar la intención y generar un *brief* |
| 3 · Agente de investigación | LLM + búsqueda en bucle + compresión |
| 4 · Agente con MCP | sustituye Tavily por herramientas de un servidor MCP |
| 5 · Supervisor | subagentes de investigación en paralelo |
| 6 · Sistema completo | scope + supervisor + informe final, `langgraph dev` |

## Ejemplos

### El supervisor delega con una «herramienta»

```python
class ConductResearch(BaseModel):
    """Tool for delegating a research task to a specialized sub-agent."""
    research_topic: str = Field(
        description="The topic to research. Should be a single topic, and should be described in high detail (at least a paragraph).",
    )
```

### Herramientas desde un servidor MCP

```python
client = MultiServerMCPClient(mcp_config)
```

## Ideas para recordar

- Los subagentes se llaman **como herramienta** (`ConductResearch`) y `ResearchComplete` marca el final.
- Paralelismo con `asyncio.gather` y tope `max_concurrent_research_units`.
- Aislar contexto evita el *context clash*; comprime la investigación antes de devolverla.

## Cómo ejecutarlo

```bash
git clone https://github.com/langchain-ai/deep_research_from_scratch
cd deep_research_from_scratch
uv sync
```
El MCP del módulo 4 requiere Node.js y `npx`.

## Checklist
- [ ] Entiendo scoping → brief
- [ ] Sé construir el bucle LLM + herramientas con compresión
- [ ] Sé orquestar un supervisor con subagentes en paralelo

## Dónde profundizar

- Teoría y transcripciones: documentos `00-…` a `0X-…` de esta carpeta.
- Todo el código (sin repetir): `91-Codigo-del-curso.md`.

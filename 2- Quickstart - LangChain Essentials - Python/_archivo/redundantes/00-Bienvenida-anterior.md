# Curso 2 · Quickstart - LangChain Essentials (Python) — Bienvenida y preparación

> **Fuentes:** páginas «Getting Set Up», «Local Models», «Forum & Slack» y vídeo «Getting Started» del curso; repositorio `https://github.com/langchain-ai/lca-langchainV1-essentials`.
> **Nota de fidelidad:** el vídeo «Getting Started» no tiene transcripción en el archivo oficial, por lo que su contenido no se resume aquí. Todo lo demás procede del texto del curso y del repositorio.

## Qué vas a hacer
Un único módulo con 9 laboratorios (L1–L9): agente SQL rápido, mensajes, streaming, herramientas, MCP, memoria, salida estructurada, prompt dinámico y human-in-the-loop. Ver `01-Modulo-1-LangChain-Essentials.md`.

## Requisitos
- Chrome y git recomendados.
- `uv` (recomendado) o `pip`. **Python >= 3.11 y < 3.14** (`pyproject.toml`).
- Node.js + `npx` (lo exige el texto del curso para el servidor MCP de L5; ver nota abajo).
- Clave de API: `OPENAI_API_KEY` (el curso está escrito con OpenAI; puedes usar otros proveedores cambiando el código, pero un modelo distinto al del notebook puede dar resultados inesperados). Opcional: `LANGSMITH_API_KEY` para trazas.

## Instalación
```bash
git clone https://github.com/langchain-ai/lca-langchainV1-essentials.git
cd ./lca-langchainV1-essentials/python
cp example.env .env      # edita .env con tus claves
uv sync
uv run jupyter lab       # o: source .venv/bin/activate (Windows: .venv\Scripts\activate)
```

`example.env` del repo:
```
OPENAI_API_KEY=your_openai_api_key_here
LANGSMITH_API_KEY=your_langsmith_api_key_here
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=lc-essentials
```
(El texto del curso menciona también `LANGSMITH_PROJECT=langchain-py-essentials`, `#ANTHROPIC_API_KEY` y, para cuentas EU, `LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com`.)

Dependencias principales (`pyproject.toml`): `langgraph>=1.0.0`, `langchain>=1.3.10`, `langchain-core>=1.4.0`, `langchain-openai`, `langchain-anthropic`, `sqlalchemy>=2.0`, `jupyter`, `langgraph-cli[inmem]`, `langchain-mcp-adapters`.

### Studio (opcional)
```bash
cp .env ./studio/.
cd studio
uv run langgraph dev     # o: langgraph dev
```

> ⚠️ **Nota L5/MCP:** el texto de preparación del curso dice que hace falta Node.js/npx para el notebook 5, pero el notebook actual del repo lanza el servidor con `uvx ... mcp-server-time` (requiere `uv`). Sigue lo que indica tu copia del notebook.

## Variante con modelos locales (Ollama)
Los notebooks de `python_local` usan el modelo `gpt-oss` con Ollama (usa GPU Nvidia/AMD o Apple silicon):
```bash
ollama pull gpt-oss
ollama run gpt-oss
ollama ps
cd ./lca-langchainV1-essentials/python_local
```
Si solo usas modelos de Ollama, `OPENAI_API_KEY` no es necesaria.

## Mapa de lecciones
| Lección | Notebook |
|---|---|
| L1 Fast Agent | `L1_fast_agent.ipynb` |
| L2 Mensajes | `L2_messages.ipynb` |
| L3 Streaming | `L3_streaming.ipynb` |
| L4 Herramientas | `L4_tools.ipynb` |
| L5 Herramientas con MCP | `L5_tools_with_mcp.ipynb` |
| L6 Memoria | `L6_memory.ipynb` |
| L7 Salida estructurada | `L7_structuredOutput.ipynb` |
| L8 Prompt dinámico | `L8_dynamic.ipynb` |
| L9 HITL | `L9_HITL.ipynb` |

Lecciones 2–7: bloques básicos; 8–9: personalización con middleware.

## Foro y soporte
La comunidad de Slack no es soporte oficial; los clientes pueden escribir a support@langchain.dev.

## ➡️ Siguiente
`01-Modulo-1-LangChain-Essentials.md`

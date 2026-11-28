# 📋 Progreso de la estandarización de cursos

> Registro vivo. Cada sesión que aplique `PROMPT-Estandarizar-Curso.md` debe **leer este archivo al empezar** y **actualizarlo al terminar cada módulo**.
> Estados: ⬜ pendiente · 🟨 en curso · ✅ hecho · 🧪 hecho y probado con modelo simulado · ➖ no aplica

## Resumen por curso

> Orden revisado el 26-10-2026 (8 y 9 antes del 7; 17 tras el 7; 16 tras el 15). Ver `ORDEN-Y-RESUMEN-DE-CURSOS.md`.

| Orden | Curso | Tipo | Estado | Módulos | Notas |
|---|---|---|---|---|---|
| — | 1- Introduction to LangChain - Python | modelo | 🧪 | 3/3 + global | Referencia. Pendiente solo la prueba con claves reales. |
| 1 | 2- Quickstart - LangChain Essentials - Python | A | 🧪 | 1/1 | Estandarizado (guía + Ejemplo-Final + Bienvenida + requirements/.env.example/verificar_entorno). Sin Ejemplo-Global (un solo módulo). Añadido `sql_db.py` en la raíz (helper oficial, sustituye a langchain-community). Probado con modelo simulado y servidores MCP reales; NO probado con clave real, Python 3.14/Windows ni Studio. Aviso: el curso pide Python <3.14. |
| 2 | 5- Quickstart - LangGraph Essentials - Python | A | 🧪 | 1/1 | Estandarizado (guía + Ejemplo-Final + Bienvenida + requirements/.env.example/verificar_entorno). Sin Ejemplo-Global (un solo módulo: el Ejemplo-Final hace de global). Probado con modelo simulado y `langgraph dev` real + SDK; NO probado con clave real, Studio en navegador ni Python 3.14. Aviso: el curso pide Python 3.11–3.13. |
| 3 | 4- Introduction to LangGraph - Python | A | 🧪 | 6/6 + global | Completo: Bienvenida, `requirements.txt`, `.env.example`, `verificar_entorno.py`, 6 módulos (guía + ejemplo final), `07-Ejemplo-Global` y originales archivados (hashes verificados). Probado con modelo simulado y `langgraph dev` real. **Sin probar:** claves reales (OpenAI, Tavily), `langgraph build`/Docker, Studio en navegador, Python 3.14 y Windows. Aviso: el curso pide Python 3.11–3.13 (el entorno compartido usa 3.14; ver la Bienvenida, 4.1).
| 4 | 8- Project - Ambient Agents with LangGraph | A | 🧪 | 6/6 + global | Completo: Bienvenida, `requirements.txt`, `.env.example`, `verificar_entorno.py`, 6 módulos (guía + ejemplo final), `07-Ejemplo-Global` y originales archivados (hashes verificados; 90/91 en `_archivo/redundantes/`). Probado con modelo simulado y `langgraph dev` real + SDK. **Sin probar:** OpenAI real, Gmail/OAuth, LangSmith, despliegue alojado, Agent Inbox, Python 3.14. Aviso: Python 3.11–3.13. |
| 5 | 9- Project - Deep Research with LangGraph | A | 🧪 | 5/5 + global | Completo: Bienvenida, `requirements.txt`, `.env.example`, `verificar_entorno.py`, módulos 02–06 (guía + ejemplo final), `07-Ejemplo-Global`, `resources/files` y originales archivados (hashes verificados; 90/91 en `_archivo/redundantes/`). Probado con modelo simulado, servidor MCP real (`npx`) y `langgraph dev` real. **Sin probar:** OpenAI/Anthropic/Tavily/LangSmith reales, Studio, `npx` en Windows, Python 3.14. Avisos: Python 3.11–3.13; necesita Node.js. |
| 6 | 7- Introduction to Deep Agents | A | 🧪 | 6/6 + global | Completo: Bienvenida, `requirements.txt`, `.env.example`, `verificar_entorno.py`, 6 módulos (guía + ejemplo final), `07-Ejemplo-Global` y originales archivados (90/91 en `_archivo/redundantes/`). `mis-ejemplos/` intacto. Sin claves reales; MDA `deploy`/`delete`, sandboxes, Slack y Context Hub sin probar. |
| 7 | 17- dcode Essentials | B | ⬜ | 0/3 | CLI; WSL. |
| 8 | 10- Quickstart - LangSmith Essentials | B | ⬜ | 0/5 | Plataforma + scripts. |
| 9 | 11- Introduction to Agent Observability & Evaluations | B | ⬜ | 0/5 | |
| 10 | 12- Building Reliable Agents with LangSmith | B | ⬜ | 0/3 | |
| 11 | 13- Introduction to LangSmith Deployment | B | ⬜ | 0/6 | Plan Plus; Docker opcional. |
| 12 | 14- Monitoring Production Agents | B | ⬜ | 0/5 | 4 módulos + capstone; Insights requiere Plus. |
| 13 | 15- Autonomous Agent Improvement with LangSmith Engine | B | ⬜ | 0/3 | Requiere Plus. |
| 14 | 16- LangSmith Fleet | C | ⬜ | — | Curso web, sin entorno local. |
| 15 | 18- LCAE Practice Exam | D | ⬜ | — | Examen: guía y plan de estudio. |
| ➖ | 3- … TypeScript | — | ➖ | — | Se omite. |
| ➖ | 6- … TypeScript | — | ➖ | — | Se omite. |

## Detalle por módulo

_(Cada sesión añade aquí una subsección por curso: módulo · estado · qué se probó · qué falta · incidencias.)_

### 1- Introduction to LangChain - Python
| Módulo | Guía | Ejemplo final | Prueba |
|---|---|---|---|
| 1 · Create Agent | ✅ | ✅ | Importación y construcción del agente con claves falsas |
| 2 · Agente Avanzado | ✅ | ✅ | Servidor MCP por stdio real; coordinador con y sin SQL |
| 3 · Agente para Producción | ✅ | ✅ | Flujo completo con modelo simulado (auth → interrupción → approve/reject/edit) |
| Global | ✅ | ✅ | Concierge asíncrono con modelo simulado y `context=` al reanudar; rutas desde subcarpeta con `Chinook.db` real |

**Pendiente:** ejecutar las demos con claves reales (OpenAI, Tavily, Kiwi) y revisar el comportamiento del modelo.

### 4- Introduction to LangGraph - Python
| Módulo | Guía | Ejemplo final | Prueba |
|---|---|---|---|
| 1 · Introducción | ✅ | ✅ | Todos los fragmentos de la guía y el ejemplo con modelo simulado; `langgraph dev` real con clave falsa + SDK (grafo simple completo; el agente falla en el servidor por la clave falsa, error controlado) |
| 2 · Estado y memoria | ✅ | ✅ | 20 fragmentos de la guía y el ejemplo con modelo simulado; SQLite real (persistencia entre «sesiones»); Pydantic/`trim_messages`/`InvalidUpdateError` verificados en `langgraph 1.2.16` |
| 3 · UX y Human-in-the-Loop | ✅ | ✅ | 21 bloques de la guía (16 con modelo simulado, 5 de SDK contra `langgraph dev` real con modelo simulado) y las 7 demos del ejemplo + `sdk`; `langgraph.json` propuesto probado con clave falsa. Hallazgos verificados en `langgraph 1.2.17`: el *replay* reejecuta los nodos posteriores (el vídeo dice que no) y `NodeInterrupt` está obsoleto (se documenta con `interrupt()` como 📘) |
| 4 · Construyendo tu asistente | ✅ | ✅ | 22 bloques de la guía con modelo, Tavily y Wikipedia simulados; las demos del ejemplo; `langgraph dev` real con el `langgraph.json` propuesto y el archivo real del ejemplo (3 grafos servidos, SDK y flujo de investigación con «approve» completo). Hallazgo: `strip("## Insights")` del curso recorta el final del informe (corregido con `removeprefix`). No probado: claves reales (OpenAI/Tavily), Studio en navegador |
| 5 · Memoria a largo plazo | ✅ | ✅ | 20 bloques de la guía y 8 demos del ejemplo con modelo simulado que soporta Trustcall (parches `PatchDoc`, `json_doc_id`, `Spy`); `langgraph dev` real con el `langgraph.json` propuesto y lectura del Store por SDK. Hallazgo: sin `user_id`, el servidor lo entrega vacío (el Store lo rechaza) → se usa `default-user`. No probado: claves reales, Studio en navegador, Python 3.14 con `trustcall` |
| 6 · Despliegue | ✅ | ✅ | 14 bloques de la guía y las 4 demos de cliente del ejemplo (`sdk`, `remoto`, `doble`, `asistentes`) contra `langgraph dev` real, sirviendo los 4 ficheros que genera `despliegue`, con modelo simulado con retraso (reject→409, enqueue, interrupt→`interrupted`, rollback→404, assistants con rol y `todo_category` distintos). **No probado:** `langgraph build`/`docker compose` (sin daemon de Docker), puerto 8123, Redis/Postgres, claves reales, Studio. |
| Global (módulos 1–6) | ✅ | ✅ | Demos `mapa`, `flujo` (aprobación y rechazo), `sqlite`, `replay` y resumen con modelo simulado; `langgraph dev` real sirviendo `graph_global` y el SDK (breakpoint en el servidor, reanudación, Store, assistant). |
| Entrada y apoyo | ✅ | ✅ | `00-Bienvenida`, `requirements.txt`, `.env.example` y `verificar_entorno.py` (ejecutado en las rutas con y sin `.env`); enlaces (100), anclas, bloques de código, identidad `.md`↔`.py` y ausencia de residuos comprobados en la carpeta real; cobertura de `91-Codigo-del-curso.md` (382 bloques, solo falta `pprint`). |

### 5- Quickstart - LangGraph Essentials - Python
| Módulo | Guía | Ejemplo final | Prueba |
|---|---|---|---|
| 1 · LangGraph Essentials | ✅ | ✅ | 29 bloques de la guía (con `input()` simulado y modelo simulado con `with_structured_output`) y las 9 demos del ejemplo (lecciones 1–5 sin modelo; correo con reglas y con modelo simulado); `langgraph dev` real con el `langgraph.json` propuesto y el SDK (pausa en `human_review`, reanudación con edición, error al responder con una cadena, correo normal sin pausa). Hallazgos verificados en `langgraph 1.2.17`: con ramas de distinta longitud dos `add_edge` ejecutan el nodo de unión dos veces (lista de orígenes o `defer=True` lo evitan); `try/except Exception` captura la pausa de `interrupt`; reanudar en otro `thread_id` no reanuda; `draw_mermaid_png` usa mermaid.ink por defecto. Se corrigen dos fallos del notebook de la lección 6 (`SearchAPIError` sin definir, `str[e]`). No probado: claves reales (OpenAI `gpt-5-mini`), Studio en navegador, el `builder` sin compilar del curso en el servidor, Python 3.14. |
| Entrada y apoyo | ✅ | ✅ | `00-Bienvenida`, `requirements.txt`, `.env.example` y `verificar_entorno.py` (ejecutado con y sin `.env`); enlaces (17) y anclas, bloques de código, identidad `.md`↔`.py` y ausencia de residuos comprobados; originales íntegros por hash; cobertura de `91-Codigo-del-curso.md` completa (solo se omiten `IPython.display` y la celda auxiliar `doublecheck_env`). El resumen `90` traía un ejemplo erróneo (mostraba un nodo simple como ejemplo de `interrupt`): no se arrastró. |

### 8- Project - Ambient Agents with LangGraph
Probado con `langgraph 1.2.18`, `langchain 1.4.7`, `langgraph-cli 0.4.40`, `langgraph-sdk 0.4.10`, Python 3.13, siempre con **modelo simulado** (sin claves reales).

| Módulo | Guía | Ejemplo final | Prueba |
|---|---|---|---|
| 1 · LangGraph 101 | ✅ | ✅ | Bloques de la guía y demos con modelo simulado |
| 2 · Construyendo agentes | ✅ | ✅ | Router + agente con herramientas simuladas; aviso `tool_node` (repo) vs `tool_handler` (notebook) |
| 3 · Evaluación | ✅ | ✅ | Casos y evaluadores con modelo simulado; §4.6 con los 3 prompts de evaluación traducidos; LangSmith **sin probar** |
| 4 · Human-in-the-Loop | ✅ | ✅ | `interrupt`/`Command(resume=…)` con aceptar, editar, ignorar y responder |
| 5 · Memoria | ✅ | ✅ | Tres perfiles de memoria y `update_memory` con salida estructurada |
| 6 · Despliegue | ✅ | ✅ | `langgraph dev` real (puerto 2124) + SDK: estructura, buscador, local, ingesta y cron; Gmail, despliegue alojado y Agent Inbox **sin probar** |
| Global (módulos 1–6) | ✅ | ✅ | Demos primitivas, asistente, evaluacion, hitl, memoria, estructura, buscador, jornada, ingesta y cron con modelo simulado |
| Entrada y apoyo | ✅ | ✅ | `ast` de 8 `.py` y 88 bloques, fences, 39 enlaces, sin inglés residual, ejemplo incrustado idéntico al `.py` (M1–M6), hashes de originales, sin residuos |

**Avisos:** el curso pide Python 3.11–3.13 (el entorno compartido usa 3.14) · puerto 2024 puede estar ocupado · `crons.list()` no existe en `langgraph-sdk 0.4.10`: se usa `crons.search()` · los correos ignorados no se marcan como leídos (deducido del código) · DeepSeek como alternativa es sugerencia sin probar.

### 9- Project - Deep Research with LangGraph
Probado con `langgraph 1.2.18`, `langchain 1.4.7`, `langchain-core 1.7.0`, `langchain-mcp-adapters 0.3.2`, `langgraph-cli 0.4.40`, Python 3.13, con **modelo y buscador simulados** (sin claves reales) y servidor MCP real. El módulo 1 es solo un vídeo (resumen en la Bienvenida).

| Módulo | Guía | Ejemplo final | Prueba |
|---|---|---|---|
| 2 · Scoping | ✅ | ✅ | Bloques de la guía y demos con modelo simulado; jueces LLM y dataset en local; LangSmith **sin probar** |
| 3 · Agente de investigación | ✅ | ✅ | Bucle `llm_call`/`tool_node`/compresión con Tavily simulado; evaluación de un paso en local |
| 4 · Agente con MCP | ✅ | ✅ | **Servidor MCP real** (`@modelcontextprotocol/server-filesystem` 2.1.0 vía `npx`); `langgraph dev` real |
| 5 · Supervisor | ✅ | ✅ | `ConductResearch` en paralelo medido (2,0 s frente a ≥4 s); topes de iteraciones y errores tragados verificados |
| 6 · Sistema completo | ✅ | ✅ | Scope → research → write; `langgraph dev` real con el nombre de archivo con guiones, puerto alternativo y subgrafo en `xray`; Studio **sin probar** |
| Global (módulos 2–6) | ✅ | ✅ | Las 12 demos con modelo simulado (`archivos` e `investigar-archivos` con MCP real); `evaluacion` se omite sin `LANGSMITH_API_KEY` |
| Entrada y apoyo | ✅ | ✅ | `ast` de 7 `.py` y 59 bloques, fences, 36 enlaces, sin inglés residual, ejemplo incrustado idéntico al `.py` (M2–M6), hashes de originales (8/8), sin residuos; cobertura del 91 (los 7 identificadores ausentes son renombrados, listados en la Bienvenida §5) |

**Avisos:** el curso pide Python 3.11–3.13 (el entorno compartido usa 3.14) · hace falta `ANTHROPIC_API_KEY` además de OpenAI y Tavily · el prompt del investigador del curso no rellena `{date}` ni `{research_topic}` (corregido) · falta una coma en `criteria_1` (corregido) · `recursion_limit` va en el primer nivel del config, no en `configurable` · el supervisor traga los errores de los investigadores y `notes` incluye las reflexiones de `think_tool` · el servidor MCP expone herramientas de escritura y su subproceso no hereda el proxy · `resources/files/coffee_shops_sf.md` copiado del repositorio oficial · DeepSeek es sugerencia sin probar.

### 7- Introduction to Deep Agents
Probado con `deepagents 0.7.32` (el curso fija 0.7.0), `langgraph 1.2.18`, `managed-deepagents 0.8.3`, Python 3.13, siempre con **modelos simulados** (sin claves reales).

| Módulo | Guía | Ejemplo final | Prueba |
|---|---|---|---|
| 1 · Construyendo un Deep Agent | ✅ | ✅ | Fragmentos de la guía y demos con modelo simulado; MCP local por stdio; HITL (approve/reject/edit/respond) |
| 2 · Entorno de ejecución | ✅ | ✅ | Permisos (primera regla que coincide gana), shell local, intérprete `eval`/`ptc` con modelo simulado; sandboxes de LangSmith **sin probar** |
| 3 · Gestión de contexto | ✅ | ✅ | Sumarización, offloading, skills, memoria y aislamiento con modelo simulado |
| 4 · Subagentes | ✅ | ✅ | Planificación, delegación, `fork`, equipo y dinámicos con modelo simulado; `equipo-web` (Tavily) **sin probar** |
| 5 · Proyecto final | ✅ | ✅ | `langgraph dev` real (puertos alternativos) + SDK, MCP, subagente asíncrono, con modelo simulado; sandbox y `avanzado` **sin probar** |
| 6 · Managed Deep Agents | ✅ | ✅ | `crear`, `comparar`, `compilar` y `local` (`mda build`/`mda dev` reales, 0.8.3); `desplegar` y `borrar` (con `--confirmar`) **sin probar** |
| Global (módulos 1–6) | ✅ | ✅ | Demos `local` (incl. `--interactivo` con rechazo), `servidor` (HTTP con aprobación) y `mda` con modelo simulado; permisos verificados |
| Entrada y apoyo | ✅ | ✅ | `00-Bienvenida`, `requirements.txt`, `.env.example` y `verificar_entorno.py` (con y sin `.env`, clave comentada y clave falsa; no imprime valores); `ast`, fences, enlaces, hashes de originales y ausencia de residuos |

**Avisos:** `.venv` raíz es de Windows (WSL necesita uno de Linux; no creado) · `ANTHROPIC_API_KEY` comentada en el `.env` · el curso escribe `anthropic:claude-sonnet-5` (id no oficial; se usa `claude-sonnet-5-5`, también en `models.py`) · lab del módulo 3 falla con 700 tokens en 0.7.32 · `epic_corpus` ausente (manuscrito sintético) · carpeta `sales_assistant`, agent-chat-ui y `start.sh` ausentes · política de descuentos ficticia · `setup.sh` y SKILL del módulo 6 son reconstrucciones (el curso los trunca) · Python 3.14 y `langchain-quickjs` sin probar · `mis-ejemplos/07-…` parece generado por un asistente y sin probar.

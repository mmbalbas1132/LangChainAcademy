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
| 4 | 8- Project - Ambient Agents with LangGraph | A | ⬜ | 0/6 | |
| 5 | 9- Project - Deep Research with LangGraph | A | ⬜ | 0/5 | Módulos 02–06; requiere Node.js/`npx`. |
| 6 | 7- Introduction to Deep Agents | A | ⬜ | 0/6 | WSL. Hay `07-Ejemplos-propios-en-espanol-con-DeepSeek.md` (del usuario). |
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

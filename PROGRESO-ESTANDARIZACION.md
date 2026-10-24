# 📋 Progreso de la estandarización de cursos

> Registro vivo. Cada sesión que aplique `PROMPT-Estandarizar-Curso.md` debe **leer este archivo al empezar** y **actualizarlo al terminar cada módulo**.
> Estados: ⬜ pendiente · 🟨 en curso · ✅ hecho · 🧪 hecho y probado con modelo simulado · ➖ no aplica

## Resumen por curso

| Orden | Curso | Tipo | Estado | Módulos | Notas |
|---|---|---|---|---|---|
| — | 1- Introduction to LangChain - Python | modelo | 🧪 | 3/3 + global | Referencia. Pendiente solo la prueba con claves reales. |
| 1 | 2- Quickstart - LangChain Essentials - Python | A | 🧪 | 1/1 | Estandarizado (guía + Ejemplo-Final + Bienvenida + requirements/.env.example/verificar_entorno). Sin Ejemplo-Global (un solo módulo). Añadido `sql_db.py` en la raíz (helper oficial, sustituye a langchain-community). Probado con modelo simulado y servidores MCP reales; NO probado con clave real, Python 3.14/Windows ni Studio. Aviso: el curso pide Python <3.14. |
| 2 | 5- Quickstart - LangGraph Essentials - Python | A | ⬜ | 0/1 | Un módulo. |
| 3 | 4- Introduction to LangGraph - Python | A | ⬜ | 0/6 | Studio por carpeta; Tavily (módulo 4). |
| 4 | 7- Introduction to Deep Agents | A | ⬜ | 0/6 | WSL. Hay `07-Ejemplos-propios-en-espanol-con-DeepSeek.md` (del usuario). |
| 5 | 8- Project - Ambient Agents with LangGraph | A | ⬜ | 0/6 | |
| 6 | 9- Project - Deep Research with LangGraph | A | ⬜ | 0/5 | Módulos 02–06; requiere Node.js/`npx`. |
| 7 | 10- Quickstart - LangSmith Essentials | B | ⬜ | 0/5 | Plataforma + scripts. |
| 8 | 11- Introduction to Agent Observability & Evaluations | B | ⬜ | 0/5 | |
| 9 | 12- Building Reliable Agents with LangSmith | B | ⬜ | 0/3 | |
| 10 | 13- Introduction to LangSmith Deployment | B | ⬜ | 0/6 | Plan Plus; Docker opcional. |
| 11 | 14- Monitoring Production Agents | B | ⬜ | 0/5 | 4 módulos + capstone; Insights requiere Plus. |
| 12 | 15- Autonomous Agent Improvement with LangSmith Engine | B | ⬜ | 0/3 | Requiere Plus. |
| 13 | 17- dcode Essentials | B | ⬜ | 0/3 | CLI; WSL. |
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

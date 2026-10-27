# 🧭 Orden de estudio y resumen de los cursos · LangChain Academy

> **Fecha del análisis:** 26-10-2026 · **Alcance:** los 16 cursos en Python de la carpeta (los **3** y **6** son TypeScript y se omiten).
> **Fuentes:** el contenido real de cada curso en esta carpeta (módulos, `00-Bienvenida`, tamaños y menciones cruzadas), `Configuracion-inicial-de-entornos.md` y la guía oficial del examen LCAE (`18-…/00-Guia-oficial-del-examen-LCAE.md`).
> **Estado de la propuesta:** ✅ **aplicada** (26-10-2026) a `PROMPT-Estandarizar-Curso.md` y `PROGRESO-ESTANDARIZACION.md`.

---

## 1. Veredicto

El orden actual es **bueno en general**; se recomiendan **tres ajustes** pequeños.

| Orden actual | `2 → 5 → 4 → 7 → 8 → 9 → 10 → 11 → 12 → 13 → 14 → 15 → 17 → 16 → 18` |
|---|---|
| **Orden propuesto** | `2 → 5 → 4 → 8 → 9 → 7 → 17 → 10 → 11 → 12 → 13 → 14 → 15 → 16 → 18` |

(El curso **1** ya estaba hecho y es el modelo. Los cursos 2, 5 y 4 ya están estandarizados.)

### Qué está bien (no se toca)

| Tramo | Por qué es correcto |
|---|---|
| **1 → 2 → 5 → 4** | De LangChain a LangGraph y de los *quickstart* al curso completo |
| **10 → 11 → 12** | El 10 es el mapa de la plataforma (Build, Test, Deploy, Monitor y Engine); el 11 y el 12 profundizan |
| **13 → 14 → 15** | Desplegar, luego monitorizar y después mejorar con Engine (que necesita trazas y plan Plus) |
| **7 antes del 13** | El módulo 6 del 13 usa `deepagents-cli` (95 menciones de Deep Agents en el curso 13) |
| **18 al final** | Es el examen; todo lo que recomienda tiene que estar hecho antes |

### Qué se cambia y por qué

| Cambio | Motivo |
|---|---|
| **8 y 9 antes del 7** | El 8 y el 9 son proyectos con las piezas básicas de LangGraph (205 y 60 menciones; **0** de Deep Agents): continúan directamente el curso 4. El 9 construye a mano un supervisor, subagentes y gestión de contexto, que es lo que Deep Agents trae ya hecho: primero la mano, luego la abstracción. Con el orden actual, el 7 interrumpe esa continuidad |
| **17 justo después del 7** | `dcode` es un agente de terminal construido sobre el Deep Agents SDK (60 menciones de Deep Agents, ninguna de LangGraph). Los dos cursos se hacen en **WSL**, así que juntos evitas cambiar de entorno dos veces |
| **16 después del 15** | Fleet es corto (12 KB), sin entorno local, y pertenece a la plataforma LangSmith: encaja al final de ese bloque, no detrás de dcode |

### El orden propuesto, por bloques

| Bloque | Cursos | Entorno |
|---|---|---|
| Base (hecho) | 1 · 2 · 5 · 4 | Windows (`.venv` compartido) |
| LangGraph aplicado | 8 → 9 | Windows |
| Deep Agents | 7 → 17 | **WSL** |
| Plataforma LangSmith | 10 → 11 → 12 → 13 → 14 → 15 → 16 | Windows |
| Examen | 18 | – |

### Solapes que conviene saber

- **Despliegue:** aparece en tres sitios (módulo 6 del curso 4, módulo 6 del 8 y el curso 13). El 13 es el actual (*LangSmith Deployment*); los otros usan la terminología antigua (*LangGraph Platform*).
- **11 y 12:** se pisan en trazas, evaluación offline y monitorización. El 11 es más amplio; el 12 es más aplicado y se basa en *scripts*. Puedes hojear lo repetido.
- **Evaluación:** el curso 8 (módulo 3) la introduce con LangSmith antes de verla a fondo en el 11 y el 12. No es un problema: es una primera toma de contacto.

### Atajo si tu prioridad es el examen LCAE

La guía oficial recomienda solo **cinco cursos**: **1, 7, 12, 13 y 14**. Con cualquiera de los dos órdenes, los cinco quedan antes del 18. El resto (2, 4, 5, 8, 9, 10, 11, 15, 16 y 17) es profundización.

| Dominio del examen | Curso recomendado por la guía |
|---|---|
| Build | 1 · Introduction to LangChain; 7 · Introduction to Deep Agents |
| Test | 12 · Building Reliable Agents |
| Deploy | 13 · Introduction to LangSmith Deployment |
| Monitor | 14 · Monitoring Production Agents |

---

## 2. Qué incluye y qué enseña cada curso

**Estado:** ✅ estandarizado (guía + ejemplo final) · ⬜ pendiente.

### Base de LangChain y LangGraph

| # | Curso | Estado | Qué incluye y qué enseña |
|---|---|---|---|
| 1 | **Introduction to LangChain - Python** | ✅ | Curso *foundation* de LangChain v1 en tres módulos: crear un agente con `create_agent`, agente avanzado (por ejemplo, MCP) y agente para producción (por ejemplo, *human-in-the-loop*). Es el **modelo** de estructura de todos los demás. |
| 2 | **Quickstart - LangChain Essentials** | ✅ | Un módulo con **9 laboratorios** sobre una base de datos de ejemplo: agente SQL, mensajes, *streaming*, herramientas, MCP, memoria, salida estructurada, *prompt* dinámico y *human-in-the-loop*. Versión rápida del curso 1. |
| 5 | **Quickstart - LangGraph Essentials** | ✅ | Un módulo (≈1 h de vídeo) con los cinco conceptos clave de LangGraph: **estado, nodos, aristas (condicionales y paralelas), memoria con *checkpointers* e interrupciones**. Cierra con un flujo de soporte por correo clasificado, redactado y revisado por una persona. |
| 4 | **Introduction to LangGraph** | ✅ | Seis módulos: introducción (grafos, router, agente ReAct, Studio), estado y memoria, UX y *human-in-the-loop* (*streaming*, *breakpoints*, *time travel*), construir un asistente (paralelización, subgrafos, *map-reduce*), memoria a largo plazo (Store, Trustcall) y despliegue (servidor, SDK, *double texting*, *assistants*). |

### LangGraph aplicado

| # | Curso | Estado | Qué incluye y qué enseña |
|---|---|---|---|
| 8 | **Project: Ambient Agents with LangGraph** | ⬜ | Construir un **agente ambiental** que gestiona el correo: triaje, respuesta con herramientas, evaluación con LangSmith, *human-in-the-loop* con Agent Inbox, memoria y despliegue. Seis módulos (el texto oficial dice cinco). |
| 9 | **Project: Deep Research with LangGraph** | ⬜ | Construir un agente de ***deep research*** en tres fases (*scope → research → write*), basado en Open Deep Research: definición del alcance, agente investigador, integración de **MCP**, supervisor y sistema multiagente completo. Requiere Node.js y `npx`. |

### Deep Agents

| # | Curso | Estado | Qué incluye y qué enseña |
|---|---|---|---|
| 7 | **Introduction to Deep Agents** | ⬜ | Seis módulos: construir un *deep agent*, entorno de ejecución, gestión de contexto, subagentes, proyecto final (asistente de ventas) y *Managed Deep Agents*. Incluye además tus ejemplos propios con DeepSeek, que se conservan sin tocar. Se hace en WSL. |
| 17 | **dcode Essentials** | ⬜ | Usar **Deep Agents Code (`dcode`)**, el agente de programación de terminal de LangChain, construyendo funciones sobre una app de gastos (*Ledger*): comando `/goal`, *skills*, MCP, *plugins*, subagentes y uso en la empresa. Se hace en WSL. |

### Plataforma LangSmith

| # | Curso | Estado | Qué incluye y qué enseña |
|---|---|---|---|
| 10 | **Quickstart: LangSmith Essentials** | ⬜ | Recorre el ciclo **ADLC** (*Build, Test, Deploy, Monitor*) con un agente de pedidos de pizza: *tracing*, depuración en Studio, *datasets* y evaluación offline, despliegue, evaluadores online, colas de anotación, Insights y dashboards, y el cierre del bucle con Engine. Mezcla interfaz y scripts. |
| 11 | **Introduction to Agent Observability & Evaluations** | ⬜ | Fundamentos de LangSmith en cinco módulos con *notebooks*: *tracing*, evaluación offline (*datasets*, evaluadores, experimentos, comparación por pares), ingeniería de *prompts* (Playground, Prompt Hub), *feedback* humano y monitorización en producción. |
| 12 | **Building Reliable Agents with LangSmith** | ⬜ | Lleva un agente de atención al cliente (**Emma**, versiones v0–v5) hacia producción con ciclos de mejora: observabilidad y depuración, evaluación offline (con código, LLM como juez y por pares) y monitorización (Insights, evaluaciones online, automatizaciones). Usa *scripts*. |
| 13 | **Introduction to LangSmith Deployment** | ⬜ | Desplegar y usar un agente (**el Tutor**, hecho con Deep Agents): conectarse con SDK y *assistants*, recorrido por la interfaz, memoria y almacenamiento, autenticación y autorización, y despliegue sin código con `deepagents-cli`. El despliegue en la nube exige plan **Plus**; Docker es opcional. |
| 14 | **Monitoring Production Agents** | ⬜ | Monitorizar agentes en producción con trazas ya preparadas: **coste**, analítica de producto con **Insights** (plan Plus, opcional), **calidad** (sentimiento, errores, latencia, pruebas A/B) y **seguridad** (inyección de *prompts*, datos personales). Cierra con un capstone de un agente de soporte. |
| 15 | **Autonomous Agent Improvement with LangSmith Engine** | ⬜ | Usar **LangSmith Engine**, que escanea las trazas de producción, las agrupa en incidencias y redacta correcciones como *pull requests*, dentro del ciclo ADLC, con un agente de reclutamiento. Requiere plan **Plus** o superior. |
| 16 | **LangSmith Fleet** | ⬜ | Crear agentes **sin código** con LangSmith Fleet (*Agent Builder*), construyendo paso a paso un agente de ventas (SDR). Es casi todo vídeo y **sin transcripción accesible**, así que la guía será mínima y solo con lo que existe en texto. |

### Examen

| # | Curso | Estado | Qué incluye y qué enseña |
|---|---|---|---|
| 18 | **LCAE Practice Exam** | ⬜ | Preparación del examen **LangChain Certified Agent Engineer**: guía oficial (40 preguntas, 120 min, aprobado 28/40 según la página de la certificación, 99 USD, en inglés, supervisado), estructura del *practice exam* y plan de estudio por dominios (Build, Test, Deploy, Monitor). ⚠️ Los datos de la guía salen de un resumen automático: **verifícalos en las fuentes oficiales** antes de reservar. No incluye preguntas de examen. |

---

## 3. Próximos pasos propuestos

1. **Confirmar** el orden propuesto (o quedarte con el actual).
2. Si se confirma: actualizar la tabla de la sección 3 de `PROMPT-Estandarizar-Curso.md` y las filas de `PROGRESO-ESTANDARIZACION.md`.
3. Empezar por el curso **8 · Project: Ambient Agents with LangGraph**.

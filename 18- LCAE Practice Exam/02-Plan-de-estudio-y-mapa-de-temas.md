# Plan de estudio y mapa de temas para el LCAE

> **Fuentes:** dominios de la guía oficial (`00-…`) y tus propios apuntes de los cursos ya hechos.
> **Nota de fidelidad:** el mapa tema → documento lo ha hecho el asistente buscando palabras clave en tus apuntes; es **orientativo, no oficial** y no garantiza cobertura. Hay temas del examen que **no aparecen** en tus apuntes (ver «Huecos»). Los cursos oficiales recomendados no coinciden uno a uno con tus carpetas.

## Mapa por dominio

### Build (25 %)
| Tema del examen | Dónde repasar en tus carpetas |
|---|---|
| `create_agent`, middleware | `1- Introduction to LangChain - Python` (Módulos 1–3); `2- Quickstart - LangChain Essentials`; `10- Quickstart - LangSmith Essentials` (Build) |
| `deepagents`, subagentes, contexto, sandbox | `7- Introduction to Deep Agents` (Módulos 1–4) |
| `AGENTS.md` y `SKILL.md` | `7- Introduction to Deep Agents`; `13- Introduction to LangSmith Deployment` (deepagents-cli); `17- …` si trata skills/plugins |
| Memoria / checkpointer / resumen | `1-`, `2-`, `7- (Módulo 3 Gestión de contexto)` |

### Test (25 %)
| Tema | Dónde |
|---|---|
| Evaluadores código vs LLM-as-judge, experimentos, datasets | `12- Building Reliable Agents with LangSmith` (02-Evaluación offline); `11- Introduction to Agent Observability & Evaluations` (02-Evaluación); `10-` (02-Pruebas) |
| Alineación de evaluadores | `12-` (aparece mencionada) |
| Evaluadores online vs offline | `10-`, `11-`, `14- Monitoring Production Agents` |
| Colas de anotación, feedback | `11-` (04-Feedback y anotación), `12-` |

### Deploy (25 %)
| Tema | Dónde |
|---|---|
| Graph, deployment, revision, assistant, thread, run | `13- Introduction to LangSmith Deployment` (01–03); `10-` (03-Despliegue) |
| Autenticación vs autorización | `13-` (05) |
| Memoria y almacenamiento (durabilidad) | `13-` (04) |
| Secretos / variables de entorno | `13-` (menciones) |
| Multirregión | solo menciones sueltas en `10-`; **ver Huecos** |
| Double texting | `4- Introduction to LangGraph`, `10-`, `8-` (menciones) |

### Monitor (25 %)
| Tema | Dónde |
|---|---|
| Leer trazas, threads | `10-` (01, 04), `11-` (01-Tracing), `12-` (01), `14-` |
| Costes (`usage_metadata`, atribución) | `14- Monitoring Production Agents` (Módulo 1) |
| Insights vs Online Evals | `14-` (Módulo 2 Insights, 3 Calidad), `10-`, `12-` |
| Alertas | `14-` (revisar apartados) |
| Sentimiento de usuario | `14-` |

## Huecos detectados (búsqueda de palabras clave)

- No aparece ningún `PIIMiddleware` ni equivalente en tus apuntes: para el tema de redacción de PII consulta `docs.langchain.com` (middleware integrados). *No es respuesta a la pregunta del practice; solo una indicación de dónde mirar.*
- Multirregión y regiones de LangSmith: muy poca cobertura. Revisa la documentación permitida.
- Durabilidad del almacenamiento y gestión de secretos: cobertura parcial en `13-`.

## Plan sugerido (propuesta del asistente, ajústalo a tu ritmo)

1. **Día 1:** guía oficial + repaso Build (`1-`, `7-`).
2. **Día 2:** Test (`12-`, `11-`).
3. **Día 3:** Deploy (`13-`) + huecos en la documentación.
4. **Día 4:** Monitor (`14-`, `10-`).
5. **Día 5:** Practice exam completo (con trazas subidas), repasar fallos.
6. **Día 6:** segunda pasada cronometrada y logística del examen.

## Día del examen

- [ ] Documento de identidad, sala, mesa, conexión estable
- [ ] Entrar 15 min antes
- [ ] Pestañas solo de `smith.langchain.com`, `docs.langchain.com`, `academy.langchain.com`
- [ ] Sin asistentes de IA, sin buscadores, sin notas
- [ ] ≈3 min por pregunta; marca las dudosas y vuelve
- [ ] Dudas del examen o la plataforma: support@talview.com

**Nota sobre DeepSeek:** el examen se hace sobre LangSmith y la documentación permitida; no se usa un modelo propio, así que aquí DeepSeek no es relevante.

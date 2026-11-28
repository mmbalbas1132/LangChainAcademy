# Ejemplo global · Módulos 2 a 6 — «El investigador de cafeterías de San Francisco»

> 🌐 **Idioma de ejecución:** prompts, descripciones de *tools*, textos de ejemplo y mensajes de salida están en **español de España**. Los **nombres** de funciones, *tools* (`tavily_search`, `think_tool`, `ConductResearch`, `ResearchComplete`), campos del estado, nodos y claves de `langgraph.json` se mantienen en inglés porque son identificadores técnicos.

> 📁 **Archivo:** [`Ejemplo-Global-Modulos-2-a-6.py`](Ejemplo-Global-Modulos-2-a-6.py). Calcula todo desde su propia ubicación y **funciona lanzado desde cualquier carpeta**, con el entorno compartido activado ([`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md)).

> ⚠️ **Qué está probado y qué no.** Todas las demos se ejecutaron con un **modelo simulado** y buscador simulado (sin gastar nada); las de archivos (`archivos`, `investigar-archivos`) se ejecutaron además contra el **servidor MCP real** (`npx`). **No se han ejecutado con OpenAI, Anthropic, Tavily ni LangSmith reales**: lo que ves en «Qué verás» es el recorrido del modelo simulado; con modelos reales las decisiones, los textos y el coste cambiarán.

---

## 1 · Qué hace

Un único programa reúne las piezas de los cinco módulos de código alrededor de **la misma pregunta del curso**: *¿cuáles son las mejores cafeterías de San Francisco según la calidad del café?*

1. **Alcance (Módulo 2).** Una petición vaga («quiero investigar las mejores cafeterías») provoca una pregunta de aclaración; con la respuesta, el sistema escribe un **brief** de investigación sin inventar supuestos.
2. **Investigador (Módulo 3).** Un agente busca en la web (`tavily_search`), reflexiona (`think_tool`), resume las páginas y **comprime** sus hallazgos.
3. **Investigador con MCP (Módulo 4).** El mismo bucle, pero con las herramientas de un servidor de archivos (`@modelcontextprotocol/server-filesystem`): investiga `resources/files/coffee_shops_sf.md` en vez de la web.
4. **Supervisor (Módulo 5).** Reparte el brief entre varios investigadores **en paralelo** (`ConductResearch` + `asyncio.gather`) y decide cuándo parar (`ResearchComplete`).
5. **Sistema completo (Módulo 6).** Encadena *scope → research → write*: un último nodo redacta el **informe final** con citas, y todo queda listo para `langgraph dev`.
6. **Evaluaciones (Módulos 2, 3 y 5).** Tres experimentos en LangSmith: jueces LLM sobre el brief, ¿continúa o para el investigador?, ¿paraleliza el supervisor cuando toca?

Cada demo se lanza por separado o todas juntas (`todo`). Las dos baratas (`herramientas`, `estructura`) no necesitan claves.

## 2 · Arquitectura

```
 mensaje del usuario
        │
        ▼
 ┌──────────────── FASE 1 · SCOPE (Módulo 2) ────────────────┐
 │ clarify_with_user ──(¿falta algo?)──► pregunta ──► END      │
 │        │ no                                                 │
 │        ▼                                                    │
 │ write_research_brief ──► research_brief + supervisor_messages│
 └───────────────────────────┬─────────────────────────────────┘
                             ▼
 ┌──────────────── FASE 2 · RESEARCH (Módulos 3-5) ──────────┐
 │ supervisor (M5) ── ConductResearch ×N (en paralelo)        │
 │    │                   │                                   │
 │    │                   ▼  cada uno es un subgrafo (M3 / M4):│
 │    │          llm_call ⇄ tool_node ──► compress_research    │
 │    │          (web: tavily_search + think_tool,             │
 │    │           o archivos: servidor MCP)                    │
 │    └── ResearchComplete / límites ──► notes                 │
 └───────────────────────────┬─────────────────────────────────┘
                             ▼
 ┌──────────────── FASE 3 · WRITE (Módulo 6) ────────────────┐
 │ final_report_generation ──► final_report (con «Sources»)    │
 └─────────────────────────────────────────────────────────────┘

 Evaluaciones en LangSmith (aparte, no forman parte del grafo):
   M2 jueces del brief · M3 «¿continúa o para?» · M5 «¿paraleliza?»
```

El grafo compilado `agent` (§ 9 del archivo) es el que expondría `langgraph.json`; `agent_mcp` (§ 10) es el investigador del Módulo 4 por separado.

## 3 · Mapa «pieza → módulo / lección»

| Pieza del archivo | Qué es | Módulo y guía |
|---|---|---|
| § 0-1 `crear_modelo`, `get_today_str`, `texto_de_contenido`, `mostrar_mensajes` | Modelos en una línea, fecha portable, utilidades | [M2](../02-Modulo-2-Scoping/02-Modulo-2-Scoping-ESTUDIO.md) · [M4](../04-Modulo-4-Agente-con-MCP/04-Modulo-4-Agente-con-MCP-ESTUDIO.md) |
| § 2 prompts | Aclaración, brief, investigador, resumen, compresión, supervisor, informe | Cada módulo |
| § 3 `AgentState`, `ResearcherState`, `SupervisorState` | Estados y esquemas | [M2](../02-Modulo-2-Scoping/02-Modulo-2-Scoping-ESTUDIO.md) · [M3](../03-Modulo-3-Agente-de-Investigacion/03-Modulo-3-Agente-de-Investigacion-ESTUDIO.md) · [M5](../05-Modulo-5-Supervisor-de-Investigacion/05-Modulo-5-Supervisor-de-Investigacion-ESTUDIO.md) |
| § 4 `tavily_search`, `think_tool` | Herramientas del investigador web | [M3](../03-Modulo-3-Agente-de-Investigacion/03-Modulo-3-Agente-de-Investigacion-ESTUDIO.md) |
| § 5 `construir_agente` → `researcher_agent` | Bucle `llm_call` ⇄ `tool_node` → compresión | [M3](../03-Modulo-3-Agente-de-Investigacion/03-Modulo-3-Agente-de-Investigacion-ESTUDIO.md) |
| § 6 `supervisor`, `supervisor_tools` | Delegación en paralelo | [M5](../05-Modulo-5-Supervisor-de-Investigacion/05-Modulo-5-Supervisor-de-Investigacion-ESTUDIO.md) |
| § 7 `clarify_with_user`, `write_research_brief` | Fase SCOPE | [M2](../02-Modulo-2-Scoping/02-Modulo-2-Scoping-ESTUDIO.md) |
| § 8 `final_report_generation` | Fase WRITE | [M6](../06-Modulo-6-Sistema-Multiagente-Completo/06-Modulo-6-Sistema-Multiagente-Completo-ESTUDIO.md) |
| § 9 `construir_agente_completo`, `agent`, `LANGGRAPH_JSON_EJEMPLO` | Grafo completo y despliegue local | [M6](../06-Modulo-6-Sistema-Multiagente-Completo/06-Modulo-6-Sistema-Multiagente-Completo-ESTUDIO.md) |
| § 10 `*_mcp`, `agent_mcp` | Investigador con servidor MCP | [M4](../04-Modulo-4-Agente-con-MCP/04-Modulo-4-Agente-con-MCP-ESTUDIO.md) |
| § 11 `*_scoping`, `*_terminacion`, `*_supervisor` | Evaluaciones en LangSmith | M2 · M3 · M5 |

Los nombres que en los módulos coincidían (`NOMBRE_DATASET`, `crear_dataset`, `lanzar_evaluacion`, `llm_call`…) llevan aquí un sufijo (`_scoping`, `_terminacion`, `_mcp`) para convivir en un solo archivo.

## 4 · Explicación por bloques

### Bloque 1 · Modelos y utilidades (§ 0-1) — demo `herramientas`

Cada modelo se define en **una línea** (`MODELO_ALCANCE`, `MODELO_JUEZ`, `MODELO_INVESTIGADOR`, …) y se crea de forma **perezosa**: importar el archivo, ver `estructura` o ejecutar `herramientas` no pide claves. `herramientas` enseña qué esquema ve el modelo de `tavily_search` y `think_tool` y cómo se deduplican y formatean los resultados de búsqueda (con resultados de ejemplo, sin red).

### Bloque 2 · Alcance (§ 7) — demos `alcance` y `juez`

`clarify_with_user` usa salida estructurada (`ClarifyWithUser`) y **enruta con `Command`**: o termina con una pregunta o pasa a `write_research_brief`, que produce el brief (`ResearchQuestion`). `juez` evalúa dos conversaciones de ejemplo con dos jueces LLM: criterios de éxito (puntuación) y ausencia de suposiciones (booleano).

### Bloque 3 · El investigador (§ 4-5) — demos `siguiente_paso` e `investigar`

```python
def construir_agente():
    """Construye y compila el agente de investigación (bucle LLM ↔ herramientas + compresión)."""
    agent_builder = StateGraph(ResearcherState, output_schema=ResearcherOutputState)
    agent_builder.add_node("llm_call", llm_call)
    agent_builder.add_node("tool_node", tool_node)
    agent_builder.add_node("compress_research", compress_research)

    agent_builder.add_edge(START, "llm_call")
    agent_builder.add_conditional_edges(
        "llm_call",
        should_continue,
        {
            "tool_node": "tool_node",                  # continuar el bucle de investigación
            "compress_research": "compress_research",  # dar la respuesta final
        },
    )
    agent_builder.add_edge("tool_node", "llm_call")    # volver a razonar tras ejecutar la herramienta
    agent_builder.add_edge("compress_research", END)
    return agent_builder.compile()
```

`siguiente_paso` comprueba, con mensajes fijos, si el modelo **sigue** investigando (llama a `think_tool` o a la búsqueda) o **se detiene** (responde sin herramientas). `investigar` ejecuta el bucle entero y devuelve el texto comprimido.

### Bloque 4 · Supervisor (§ 6) — demos `paralelismo` y `supervisar`

```python
async def supervisor_tools(state: SupervisorState) -> Command[Literal["supervisor", "__end__"]]:
    """Ejecuta las decisiones del supervisor: investigar o terminar el proceso.

    Se ocupa de ejecutar ``think_tool``, lanzar agentes investigadores EN PARALELO para distintos temas,
    agregar sus resultados y decidir cuándo termina la investigación.

    Args:
        state: Estado del supervisor con los mensajes y el contador de iteraciones.

    Returns:
        ``Command`` para seguir supervisando o terminar.
    """
    supervisor_messages = state.get("supervisor_messages", [])
    research_iterations = state.get("research_iterations", 0)
    most_recent_message = supervisor_messages[-1]

    # Variables para tener un único punto de retorno
    tool_messages = []
    all_raw_notes = []
    next_step = "supervisor"  # siguiente paso por defecto
    should_end = False

    # Primero se comprueban los criterios de salida
    exceeded_iterations = research_iterations >= max_researcher_iterations
    no_tool_calls = not most_recent_message.tool_calls
    research_complete = any(
        tool_call["name"] == "ResearchComplete" for tool_call in most_recent_message.tool_calls
    )

    if exceeded_iterations or no_tool_calls or research_complete:
        should_end = True
        next_step = END

    else:
        # Se ejecutan TODAS las llamadas a herramientas antes de decidir el siguiente paso
        try:
            # Separar las llamadas a think_tool de las de ConductResearch
            think_tool_calls = [
                tool_call for tool_call in most_recent_message.tool_calls if tool_call["name"] == "think_tool"
            ]
            conduct_research_calls = [
                tool_call for tool_call in most_recent_message.tool_calls if tool_call["name"] == "ConductResearch"
            ]

            # Llamadas a think_tool (síncronas)
            for tool_call in think_tool_calls:
                observation = think_tool.invoke(tool_call["args"])
                tool_messages.append(
                    ToolMessage(content=observation, name=tool_call["name"], tool_call_id=tool_call["id"])
                )

            # Llamadas a ConductResearch (asíncronas)
            if conduct_research_calls:
                # Lanzar los agentes investigadores en paralelo
                coros = [
                    researcher_agent.ainvoke(
                        {
                            "researcher_messages": [HumanMessage(content=tool_call["args"]["research_topic"])],
                            "research_topic": tool_call["args"]["research_topic"],
                        }
                    )
                    for tool_call in conduct_research_calls
                ]

                # Esperar a que terminen todas las investigaciones
                tool_results = await asyncio.gather(*coros)

                # Cada subagente devuelve su investigación comprimida en result["compressed_research"]. Se
                # escribe como contenido de un ToolMessage para que luego se pueda recuperar con
                # get_notes_from_tool_calls().
                research_tool_messages = [
                    ToolMessage(
                        content=result.get("compressed_research", "Error al sintetizar el informe de investigación"),
                        name=tool_call["name"],
                        tool_call_id=tool_call["id"],
                    )
                    for result, tool_call in zip(tool_results, conduct_research_calls)
                ]
                tool_messages.extend(research_tool_messages)

                # Agregar las notas en bruto de toda la investigación
                all_raw_notes = ["\n".join(result.get("raw_notes", [])) for result in tool_results]

        except Exception as e:
            print(f"Error en supervisor_tools: {e}")
            should_end = True
            next_step = END

    # Un único punto de retorno con las actualizaciones de estado correspondientes
    if should_end:
        return Command(
            goto=next_step,
            update={
                "notes": get_notes_from_tool_calls(supervisor_messages),
                "research_brief": state.get("research_brief", ""),
            },
        )
    else:
        return Command(
            goto=next_step,
            update={"supervisor_messages": tool_messages, "raw_notes": all_raw_notes},
        )
```

Las llamadas a `ConductResearch` de un mismo turno se lanzan con `asyncio.gather`; el tope de iteraciones cuenta **respuestas del supervisor**, no rondas de investigación (ver «Trampas»).

### Bloque 5 · El informe y el grafo completo (§ 8-9) — demos `estructura` e `informe`

```python
async def final_report_generation(state: AgentState) -> dict:
    """Nodo de generación del informe final: sintetiza todos los hallazgos en un informe completo.

    Usa el brief (``research_brief``), las notas que dejó el supervisor (``notes``) y la fecha.

    Args:
        state: Estado del agente completo.

    Returns:
        Actualización con ``final_report`` y con el informe como mensaje en ``messages``.
    """
    notes = state.get("notes", [])
    findings = "\n".join(notes)

    final_report_prompt = final_report_generation_prompt.format(
        research_brief=state.get("research_brief", ""),
        findings=findings,
        date=get_today_str(),
    )

    final_report = await modelo_redactor().ainvoke([HumanMessage(content=final_report_prompt)])
    informe = texto_de_contenido(final_report.content)

    return {
        "final_report": informe,
        # ⚠️ Como en el curso, se añade una CADENA: ``add_messages`` la convierte en un HumanMessage
        # (comprobado), no en un AIMessage. Se traduce el prefijo; el resto no cambia.
        "messages": ["Aquí tienes el informe final: " + informe],
    }
```

```python
def construir_agente_completo(checkpointer=None):
    """Conecta las tres fases en un único grafo y lo compila.

    El supervisor del Módulo 5 entra como SUBGRAFO (``supervisor_agent``): comparte con el grafo padre las
    claves ``supervisor_messages``, ``research_brief``, ``notes`` y ``raw_notes``.

    Args:
        checkpointer: Persistencia opcional (``InMemorySaver()``…). Se necesita para continuar la
            conversación tras la pregunta de aclaración con el mismo ``thread_id``.

    Returns:
        El grafo compilado.
    """
    deep_researcher_builder = StateGraph(AgentState, input_schema=AgentInputState)

    # Nodos del flujo
    deep_researcher_builder.add_node("clarify_with_user", clarify_with_user)
    deep_researcher_builder.add_node("write_research_brief", write_research_brief)
    deep_researcher_builder.add_node("supervisor_subgraph", supervisor_agent)
    deep_researcher_builder.add_node("final_report_generation", final_report_generation)

    # Aristas del flujo (clarify_with_user decide con un Command si sigue o termina)
    deep_researcher_builder.add_edge(START, "clarify_with_user")
    deep_researcher_builder.add_edge("write_research_brief", "supervisor_subgraph")
    deep_researcher_builder.add_edge("supervisor_subgraph", "final_report_generation")
    deep_researcher_builder.add_edge("final_report_generation", END)

    return deep_researcher_builder.compile(checkpointer=checkpointer)
```

`estructura` imprime nodos y aristas del grafo (también desplegando el subgrafo del supervisor) y el `langgraph.json` de ejemplo. `informe` recorre la conversación completa: petición vaga → aclaración → respuesta → investigación → informe.

### Bloque 6 · Investigación con archivos por MCP (§ 10) — demos `archivos` e `investigar-archivos`

`archivos` lanza el servidor con `npx`, lista sus herramientas y llama a las de solo lectura. `investigar-archivos` ejecuta el investigador de `agent_mcp` sobre `resources/files/`. Todo el bucle es **asíncrono** (`ainvoke`): una herramienta MCP no admite `invoke` síncrono. Si `get_tools()` no responde en 120 s, el programa lo dice y sugiere revisar el proxy (el subproceso del servidor solo hereda unas pocas variables de entorno).

### Bloque 7 · Evaluaciones (§ 11) — demo `evaluacion`

Crea (si no existen) tres *datasets* en LangSmith —`NOMBRE_DATASET_SCOPING`, `NOMBRE_DATASET_TERMINACION`, `NOMBRE_DATASET_SUPERVISOR`— y lanza un experimento por cada uno. Sin `LANGSMITH_API_KEY` la demo se omite con un mensaje.

## 5 · Cómo ejecutarlo

```bash
# Con el entorno compartido activado (cualquier carpeta funciona):
python Ejemplo-Global-Modulos-2-a-6.py                         # = herramientas + estructura (gratis)
python Ejemplo-Global-Modulos-2-a-6.py alcance juez
python Ejemplo-Global-Modulos-2-a-6.py archivos                # necesita Node.js (npx)
python Ejemplo-Global-Modulos-2-a-6.py informe                 # las tres claves; coste alto
python Ejemplo-Global-Modulos-2-a-6.py todo
```

| Demo | Módulo | Qué hace | Requisitos | Coste |
|---|---|---|---|---|
| `herramientas` | 3 | Esquemas de herramientas y procesado de resultados | Ninguno | Gratis |
| `estructura` | 5-6 | Grafo, subgrafo y `langgraph.json` | Ninguno | Gratis |
| `alcance` | 2 | Aclaración → brief en dos turnos | `OPENAI_API_KEY` | Bajo |
| `juez` | 2 | Dos jueces LLM sobre dos conversaciones | `OPENAI_API_KEY` | Bajo |
| `siguiente_paso` | 3 | ¿Continúa o para el investigador? | `ANTHROPIC_API_KEY` | Bajo |
| `investigar` | 3 | Investigación web completa | Anthropic + OpenAI + `TAVILY_API_KEY` | Medio |
| `archivos` | 4 | Servidor MCP y sus herramientas | Node.js (`npx`) y red para descargar el paquete la primera vez | Gratis |
| `investigar-archivos` | 4 | Investigación sobre `resources/files/` | Node + Anthropic + OpenAI | Medio |
| `paralelismo` | 5 | ¿Cuántos investigadores pide el supervisor? | `ANTHROPIC_API_KEY` | Bajo |
| `supervisar` | 5 | Supervisor completo | Anthropic + OpenAI + Tavily | Alto |
| `informe` | 6 | Conversación completa hasta el informe | Las tres claves | **Alto** |
| `evaluacion` | 2, 3, 5 | Tres experimentos en LangSmith | `LANGSMITH_API_KEY` + modelos | Medio-alto |

Coste orientativo, no una tarifa: un sistema multiagente consume muchos más *tokens* que un chat; Anthropic cifra en torno a **15 veces** más su sistema multiagente de investigación (📘 ver «Fuentes»). `todo` **no es barato**: empieza por las gratuitas. Las demos con una clave que falta se **omiten con un mensaje** en lugar de fallar.

## 6 · Qué verás (modelo simulado)

Extracto de `alcance` y `siguiente_paso`; con modelos reales los textos y las decisiones variarán:

```
===== M2 · Lecciones 1-2 · Scoping en dos turnos =====
--- Turno 1: petición ambigua → pregunta de aclaración ---
🤖 Agente: ¿Qué criterio quieres priorizar (calidad del café, ambiente…)?
--- Turno 2: ya hay información → verificación + brief ---
🤖 Agente: Entendido; empiezo la investigación.

===== M3 · Lección 4 · Evaluación de un paso (en local) =====
should_continue: esperado=continue  llamadas a herramientas=['think_tool']
   correct_next_step = True
should_stop: esperado=stop  llamadas a herramientas=[]
   correct_next_step = True
```

## 7 · Resumen de conceptos

| Concepto | Qué es / para qué sirve | Dónde se ve |
|---|---|---|
| Pipeline scope → research → write | Tres fases en un grafo | `estructura`, `informe` |
| Salida estructurada + `Command` | Enrutar según lo que decide el modelo | `alcance` |
| Bucle de herramientas + compresión | El investigador razona, busca y resume | `investigar` |
| `think_tool` | Reflexión explícita entre búsquedas | `siguiente_paso` |
| MCP (stdio) | Herramientas de un servidor externo; todo `async` | `archivos` |
| Supervisor y `asyncio.gather` | Delegar en paralelo y recoger notas | `paralelismo`, `supervisar` |
| Subgrafo | El supervisor y el investigador como nodos | `estructura` |
| LLM como juez y evaluaciones de un paso | Medir calidad sin leerlo todo a mano | `juez`, `siguiente_paso`, `evaluacion` |
| `langgraph.json` + `langgraph dev` | Despliegue local con Studio | `estructura` |

## 8 · Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| Python 3.14 | El repositorio del curso exige `>=3.11,<3.14`; avisa la Bienvenida y `verificar_entorno.py` |
| Falta `ANTHROPIC_API_KEY` | Supervisor e investigadores usan Claude en el curso; sin la clave esas demos se omiten |
| `{date}` y `{research_topic}` sin sustituir | En el código del curso el prompt del investigador no se formatea; aquí **sí** se rellenan |
| `recursion_limit` no tiene efecto | Debe ir como clave de primer nivel del *config*, no dentro de `configurable` |
| Informe pobre sin error visible | El supervisor **captura** los errores de los investigadores; mira `notes` y las trazas |
| `notes` incluye las reflexiones de `think_tool` | Es el comportamiento del curso; el informe las recibe también |
| `strftime("%-d")` falla en Windows | Por eso la fecha usa `get_today_str()` portable |
| `archivos` se queda colgado | El subproceso de `npx` no hereda el proxy; revisa el mensaje a los 120 s |
| El servidor MCP puede **escribir** | Expone 14 herramientas, incluidas `write_file`, `edit_file`, `move_file`; el directorio permitido es solo `resources/files/` |
| `invoke` sobre una herramienta MCP | Lanza `NotImplementedError`: usa `ainvoke` |
| El informe aparece como mensaje «humano» | Una cadena en `messages` se convierte en `HumanMessage` (comportamiento de `add_messages`) |
| `langgraph dev` | Probado solo en Linux con Python 3.13; Studio (interfaz) no probado |

## 9 · Fuentes

- Transcripciones del curso «Project: Deep Research with LangGraph» (LangChain Academy), módulos 2 a 6, en `_archivo/transcripciones-originales/`.
- Repositorio del curso: <https://github.com/langchain-ai/deep_research_from_scratch>.
- Guías de cada módulo de esta carpeta (`0N-Modulo-N-…/…-ESTUDIO.md`), de donde procede cada pieza.
- 📘 Anthropic, sistema multiagente de investigación: <https://www.anthropic.com/engineering/multi-agent-research-system>.
- 📘 `asyncio.gather`: <https://docs.python.org/3/library/asyncio-task.html#asyncio.gather>.
- 📘 Subgrafos en LangGraph: <https://docs.langchain.com/oss/python/langgraph/use-subgraphs>.
- 📘 Protocolo MCP, transportes: <https://modelcontextprotocol.io/specification/2025-06-18/basic/transports>.
- 📘 `langchain-mcp-adapters`: <https://github.com/langchain-ai/langchain-mcp-adapters>.
- Comprobación propia: demos ejecutadas con modelo simulado (LangGraph 1.2.18, LangChain 1.4.7), el servidor MCP real y `langgraph dev` (CLI 0.4.40).

**Siguiente:** vuelve al [índice de la Bienvenida](../00-Bienvenida-y-preparacion.md).

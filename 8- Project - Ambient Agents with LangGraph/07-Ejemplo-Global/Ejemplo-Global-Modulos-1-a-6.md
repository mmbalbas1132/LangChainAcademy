# Ejemplo global · Módulos 1 a 6 — «La bandeja de entrada de Lance»

> 🌐 **Idioma de ejecución:** prompts, descripciones de *tools*, correos de ejemplo, perfiles de memoria y mensajes de salida están en **español de España**. Los **nombres** de funciones, tools, campos del estado, claves del protocolo de Agent Inbox (`accept`, `edit`, `response`, `ignore`), claves de `langgraph.json` y parámetros de línea de órdenes (`--url`, `--email`, `--minutes-since`…) se mantienen en inglés porque son identificadores técnicos.

> 📁 **Archivo:** [`Ejemplo-Global-Modulos-1-a-6.py`](Ejemplo-Global-Modulos-1-a-6.py). Calcula todo desde su propia ubicación y **funciona lanzado desde cualquier carpeta**, con el entorno compartido activado ([`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md)).

> ⚠️ **Qué está probado y qué no.** Las demos se ejecutaron enteras con un **modelo simulado** (sin gastar nada) y la ingesta, además, contra un servidor `langgraph dev` real. **No se han ejecutado con OpenAI real**, ni con Gmail/Google Calendar reales, ni con LangSmith, Agent Inbox o un despliegue alojado: lo que ves abajo como «qué verás» es el recorrido del modelo simulado; con un modelo real, las decisiones y los textos cambiarán. Gmail, el calendario y el envío de correos están **simulados** en el programa.

---

## 1 · Qué hace

Un único programa reúne las piezas de los seis módulos alrededor de una misma historia: **un asistente de correo vigila la bandeja de Lance**, decide qué merece atención, redacta respuestas, **pide permiso** antes de actuar, **aprende** de las correcciones y se ejecuta **como un servicio** que ingiere correos con el formato de Gmail.

El hilo conductor es **el mismo buzón simulado** en todas las demos:

| Correo | Qué es | Qué le pasa en el recorrido |
|---|---|---|
| `m1` | Un gestor propone una llamada sobre impuestos | Triaje `respond` → el agente comprueba el calendario, agenda y redacta la respuesta → Lance **edita** la reunión → el asistente **aprende** su preferencia → se marca como leído |
| `m2` | Aviso de mantenimiento de la base de datos | Triaje `notify` → el asistente avisa → Lance **lo ignora** → se actualiza el perfil de triaje |
| `m3` | Boletín de promociones | Triaje `ignore` → no se hace nada |
| `m4a`/`m4b`, `m6`, `m5` | Hilo donde el último mensaje es de Lance, mensaje ya leído, mensaje antiguo | Los descartan los **filtros** de la ingesta (Lección 3 del Módulo 6) |

Cada demo se puede lanzar por separado (`primitivas`, `asistente`, `evaluacion`, `hitl`, `memoria`, `jornada`…) o todas juntas (`todo`).

## 2 · Arquitectura

```
                    ┌──────────────────────────────────────────────────────────┐
  Buzón simulado    │  INGESTA (Módulo 6)                                      │
  (Gmail)           │  buscar_correos ── consulta tipo Gmail + 3 filtros       │
  m1 m2 m3 …  ────► │  id_hilo_langgraph ── un hilo de LangGraph por hilo Gmail│
                    │  entrada_del_grafo ── {"email_input": {from,to,subject,  │
                    └─────────────────────────────┬────────────────  body,id}}──┘
                                                  ▼
        ┌─────────────────────  email_assistant (overall_workflow)  ─────────────────────┐
        │                                                                                │
        │   triage_router (M2) ── lee el perfil de triaje del STORE (M5)                 │
        │      │ ignore ───────────────────────────────────────────────► END             │
        │      │ notify ──► triage_interrupt_handler (M4, interrupt) ───► END / agente   │
        │      │                  └─ ignorar o dar feedback ──► update_memory (M5)       │
        │      ▼ respond                                                                 │
        │   response_agent  (subgrafo, M2)                                               │
        │      llm_call ─► interrupt_handler (M4: accept/edit/response/ignore)           │
        │         ▲              │ edit / response ──► update_memory (M5)                │
        │         └──────────────┘                                                       │
        │      Done ─► mark_as_read_node (M6) ─► END                                     │
        └────────────────────────────────────────────────────────────────────────────────┘
        Persistencia:  scripts → compile(checkpointer=InMemorySaver(), store=InMemoryStore())
                       servidor → compile()   (la plataforma pone checkpointer y store)   (M6)

        Evaluación offline (M3): DATASET ──► target_triage / ejecutar_asistente ──► evaluadores
        Cron (M6):  graph «cron» ──► vuelve a lanzar la ingesta cada N minutos (despliegue alojado)
```

## 3 · Mapa «pieza → módulo / lección»

| Pieza del programa | Módulo · lección | Qué muestra |
|---|---|---|
| `obtener_modelo`, `MODELO` | M1 · L1 | Modelo de chat configurable en una línea |
| `write_email`, `modelo_con_herramientas` | M1 · L1 | *Tool calling*: el modelo propone, la herramienta se ejecuta aparte |
| `construir_workflow` | M1 · L2 | Workflow `START → nodo → END` |
| `construir_agente_manual` (`llamar_llm`, `ejecutar_herramienta`, `debe_continuar`) | M1 · L2 | Agente nodo a nodo con arista condicional |
| `construir_grafo_interrupcion` | M1 · L3 | `interrupt` + `Command(resume=…)` con checkpointer |
| `RouterSchema`, `triage_router` | M2 · L2 | Router con salida estructurada que devuelve `Command` |
| `llm_call`, `construir_agente` | M2 · L3 | Agente de respuesta: modelo con herramientas + bucle |
| `overall_workflow` (agente como subgrafo) | M2 · L4 | Composición del workflow general |
| `DATASET`, `classification_evaluator` | M3 · L1-2 | Dataset y evaluador heurístico del triaje |
| `llamadas_faltantes`, `extract_tool_calls` | M3 · L2 | Evaluación de la trayectoria |
| `evaluar_con_juez`, `CriteriaGrade` | M3 · L3 | LLM como juez (opcional, modelo extra) |
| `crear_peticion`, `format_for_display`, `interrupt_handler` | M4 · L1-3 | Peticiones de interrupción para Agent Inbox |
| `responder`, `avanzar` | M4 | Respuestas del humano: `accept`, `edit`, `response`, `ignore` |
| `get_memory`, `update_memory`, `UserPreferences` | M5 · L1-2 | Perfiles de preferencias en el store y su actualización |
| `snapshot`, `mostrar_cambios` | M5 · L4 | Qué respuesta del humano forma memoria |
| `LANGGRAPH_JSON_EJEMPLO`, `email_assistant` | M6 · L1-2 | `langgraph.json` y grafo sin checkpointer ni store |
| `MensajeGmail`, `buscar_correos`, `construir_consulta` | M6 · L3 | Buscador tipo Gmail y filtros (simulados) |
| `mark_as_read_node`, `should_continue` | M6 · L3 | `Done → mark_as_read_node → END` |
| `id_hilo_langgraph`, `ingestar_correo`, `ingestar_buzon` | M6 · L4 | Un hilo por hilo de Gmail, `runs.create` con `rollback` |
| `JobKickoff`, `graph`, `crear_cron` | M6 · L5 | Grafo `cron` y tarea programada |
| `demo_jornada` | M6 + todo | La bandeja entera: ingesta → HITL → memoria → leído |

## 4 · Explicación por bloques

Los fragmentos son **extractos literales** del archivo; el programa completo está en [`Ejemplo-Global-Modulos-1-a-6.py`](Ejemplo-Global-Modulos-1-a-6.py).

### Bloque 1 · Las primitivas (Módulo 1) — demo `primitivas`

Un modelo con una herramienta obligatoria propone una llamada; **solo propone**: la herramienta se ejecuta aparte. Ese mismo patrón se convierte primero en un workflow de ruta fija y luego en un agente con arista condicional.

```python
def modelo_con_herramientas():
    """Modelo con ``write_email`` enlazada y llamada a herramienta obligatoria (Módulo 1, Lección 1).

    ``tool_choice="any"`` obliga a llamar a alguna herramienta; ``parallel_tool_calls=False`` limita a una por turno.
    """
    return obtener_modelo().bind_tools([write_email], tool_choice="any", parallel_tool_calls=False)


def construir_workflow():
    """Workflow START -> nodo -> END: la ruta es fija y se puede dibujar de antemano."""
    flujo = StateGraph(EstadoWorkflow)
    flujo.add_node("write_email_node", nodo_escribir_correo)
    flujo.add_edge(START, "write_email_node")
    flujo.add_edge("write_email_node", END)
    return flujo.compile()
```

La interrupción (`feedback_humano` + `Command(resume=…)`) es la semilla de todo el Módulo 4: un grafo con *checkpointer* se detiene en `interrupt(...)` y se reanuda con lo que responda el humano.

### Bloque 2 · El correo y sus dos formatos (Módulos 2 y 6)

Los módulos 2 a 5 reciben `author` / `email_thread`; la ingesta de Gmail envía `from` / `body` / `id`. Una sola función acepta ambos para no duplicar los nodos del grafo:

```python
def parse_email(email_input: Dict[str, str]) -> Tuple[str, str, str, str]:
    """Extrae los cuatro campos de un correo, aceptando dos formatos de entrada.

    * Formato de los módulos 2-5: ``author``, ``to``, ``subject``, ``email_thread``.
    * Formato Gmail (el que envía la ingesta): ``from``, ``to``, ``subject``, ``body`` (y ``id``).

    En el repositorio son dos funciones distintas (``parse_email`` y ``parse_gmail``, esta última devuelve
    también el id); aquí una sola acepta ambos formatos para no duplicar los nodos del grafo.

    Args:
        email_input: Diccionario con el correo.

    Returns:
        Tupla ``(author, to, subject, email_thread)``.
    """
    autor = email_input.get("author") or email_input.get("from", "")
    hilo = email_input.get("email_thread") or email_input.get("body", "")
    return autor, email_input["to"], email_input["subject"], hilo
```

### Bloque 3 · Router y agente (Módulo 2) — demo `asistente`

`triage_router` pide al modelo una salida estructurada (`RouterSchema`: `ignore` / `notify` / `respond`) y devuelve un `Command(goto=…, update=…)`; si hay que responder, el flujo pasa al subgrafo `response_agent` (`llm_call` ⇄ herramientas). El módulo 2 original no tenía interrupciones: aquí la demo las **acepta todas**, lo que equivale a «piloto automático».

### Bloque 4 · Evaluación (Módulo 3) — demos `evaluacion` y `juez`

El dataset usa los **mismos correos de la bandeja** (más un recordatorio médico) con el triaje y las llamadas esperadas. Dos evaluadores baratos y deterministas, y uno opcional con juez:

```python
def classification_evaluator(outputs: dict, reference_outputs: dict) -> bool:
    """Evaluador heurístico: la decisión coincide con la de referencia (comparación de cadenas)."""
    return outputs["classification_decision"].lower() == reference_outputs["classification"].lower()


def llamadas_faltantes(esperadas: List[str], extraidas: List[str]) -> List[str]:
    """Llamadas esperadas que no aparecen. No comprueba orden ni número de veces."""
    return [llamada for llamada in esperadas if llamada.lower() not in extraidas]
```

`target_triage` ejecuta **solo** el nodo `triage_router` (con un `InMemoryStore` limpio), que es lo que `Client.evaluate` de LangSmith recibiría como función objetivo. La demo `evaluacion` lo hace en local, sin subir nada a LangSmith. La trayectoria comprueba que el agente **llama a las herramientas esperadas** (no el orden ni cuántas veces). La demo `juez` añade el LLM como juez con `MODELO_JUEZ`.

### Bloque 5 · Human in the loop (Módulo 4) — demo `hitl`

El humano responde en Agent Inbox con `Command(resume=[{"type": …}])`. La función `responder` lo simula:

```python
def responder(grafo: Any, hilo: dict, tipo: str, args: Any = None) -> Optional[dict]:
    """Simula la respuesta del usuario en Agent Inbox: ``Command(resume=[{"type": …, "args": …}])``."""
    carga: Dict[str, Any] = {"type": tipo}
    if args is not None:
        carga["args"] = args
    print(f"   ▶  El usuario responde: {tipo}" + (f" → {args if tipo == 'response' else '(argumentos editados)'}" if args else ""))
    return avanzar(grafo, Command(resume=[carga]), hilo)
```

| Respuesta | Qué hace el grafo |
|---|---|
| `accept` | Ejecuta la herramienta con los argumentos propuestos |
| `edit` | Ejecuta con **tus** argumentos (`{"args": {...}}`) |
| `response` | No ejecuta: vuelve al agente con tu **feedback** en lenguaje natural |
| `ignore` | Termina el flujo sin ejecutar |

### Bloque 6 · Memoria (Módulo 5) — demo `memoria`

Tres perfiles de texto (triaje, respuesta, calendario) viven en el *store* bajo `("email_assistant", "<x>_preferences")`. Se **leen** al construir los prompts y se **actualizan** cuando el humano edita, da feedback o ignora:

```python
def get_memory(store: BaseStore, namespace: Tuple[str, ...], default_content: str) -> str:
    """Devuelve el perfil del store o, si no existe, lo inicializa con el contenido por defecto.

    Args:
        store: Instancia de ``BaseStore`` de LangGraph donde buscar la memoria.
        namespace: Espacio de nombres del perfil, p. ej. ``("email_assistant", "triage_preferences")``.
        default_content: Texto con el que inicializar el perfil si aún no existe.

    Returns:
        El texto del perfil (el guardado o el valor por defecto).
    """
    perfil = leer_perfil(store, namespace)
    if perfil is not None:
        return perfil
    store.put(namespace, CLAVE_PERFIL, {CAMPO_TEXTO: default_content})
    return default_content
```

La demo muestra el efecto con `snapshot` + `mostrar_cambios`: **aceptar no cambia nada**; **editar** o dar feedback cambia el perfil de calendario o de respuesta; **ignorar** un aviso o un borrador cambia el perfil de triaje; y un **hilo nuevo con el mismo store** ya ve lo aprendido (memoria *entre* hilos).

### Bloque 7 · Buzón, filtros y marcar como leído (Módulo 6) — demos `buscador` y `jornada`

`buscar_correos` traduce los parámetros a una consulta tipo Gmail (`to:X OR from:X after:TS is:unread`) y aplica los filtros por defecto (sin leer, no enviado por ti, último del hilo); `--skip-filters` usa siempre el último mensaje del hilo. El nodo final marca como leído solo cuando el agente termina con `Done`:

```python
def mark_as_read_node(state: State) -> None:
    """Último nodo del agente: marca el correo como leído cuando la tarea ha terminado (``Done``).

    Nota (se deduce del código del curso): solo se llega aquí por ``Done``. Si el usuario ignora un borrador
    (``END`` desde el gestor de interrupciones) o el router ignora el correo, NO se marca como leído.
    """
    id_correo = obtener_id_correo(state["email_input"])
    if id_correo:
        print(f"   📬 Marcando como leído: {id_correo}")
        marcar_como_leido(id_correo)


def should_continue(state: State) -> Literal["interrupt_handler", "mark_as_read_node"]:
    """Arista condicional: con ``Done`` (o sin llamadas) se marca como leído; si no, pasa por el gestor de interrupciones."""
    ultimo = state["messages"][-1]
    if not ultimo.tool_calls or any(llamada["name"] == "Done" for llamada in ultimo.tool_calls):
        return "mark_as_read_node"
    return "interrupt_handler"
```

⚠️ Se deduce del código del curso (no probado con Gmail real) que **los correos ignorados no se marcan como leídos**: con una tarea *cron* seguirían apareciendo mientras estén dentro de la ventana de tiempo.

### Bloque 8 · Ingesta, `langgraph.json` y cron (Módulo 6) — demos `estructura`, `ingesta`, `cron`

Un hilo de Gmail siempre cae en el mismo hilo de LangGraph gracias a un UUID derivado de un hash:

```python
def id_hilo_langgraph(gmail_thread_id: str) -> str:
    """UUID estable para un hilo de Gmail: el mismo hilo de Gmail siempre cae en el mismo hilo de LangGraph."""
    return str(uuid.UUID(hex=hashlib.md5(gmail_thread_id.encode("UTF-8")).hexdigest()))
```

`ingestar_correo` crea o reutiliza el hilo, borra sus ejecuciones anteriores y lanza una ejecución con `multitask_strategy="rollback"`. El `langgraph.json` de ejemplo (`LANGGRAPH_JSON_EJEMPLO`) apunta a **este mismo archivo** (`email_assistant` y `graph`, ambos compilados **sin** checkpointer ni store). El grafo `cron` (`JobKickoff`) vuelve a lanzar la ingesta y se registra con `client.crons.create(…)` en un despliegue **alojado**.

### Bloque 9 · La jornada completa — demo `jornada`

Todo junto, con un único grafo compilado con *checkpointer* y *store*: el buzón entra por la ingesta, el humano **edita** la reunión (se forma memoria de calendario) y **ignora** el aviso (se forma memoria de triaje), el correo que acaba con `Done` se marca como leído y el perfil aprendido queda disponible para la siguiente pasada.

```python
def demo_jornada() -> None:
    """Módulo 6 + todo lo anterior: la bandeja entera entra por la ingesta y el humano enseña al asistente.

    Un único grafo (con checkpointer y store) procesa el buzón simulado como lo haría el servidor: un hilo por
    hilo de Gmail, el humano EDITA la reunión (memoria) y IGNORA los avisos (triaje), el correo terminado
    con ``Done`` se marca como leído y, al repetir la ingesta, la memoria ya sabe lo que prefiere Lance.
    """
    print("\n===== Módulo 6 · Una jornada completa: ingesta → HITL → memoria → marcar como leído =====")
    reiniciar_buzon()
    grafo, store = nuevo_entorno()
    consulta, correos = buscar_correos()
    print(f"   Consulta (simulada): {consulta}\n   Correos a procesar: {[m.id for m in correos]}")
    for m in correos:
        datos = extraer_datos(m)
        hilo = {"configurable": {"thread_id": id_hilo_langgraph(datos["thread_id"])}}
        print(f"\n   --- {m.id}: «{m.asunto}» (hilo de Gmail {m.thread_id}) ---")
        pendiente = avanzar(grafo, entrada_del_grafo(datos), hilo)
        antes = snapshot(store)
        for _ in range(10):
            if not pendiente:
                break
            if pendiente["action"] == "schedule_meeting":
                pendiente = responder(grafo, hilo, "edit", {"args": ARGS_REUNION_EDITADOS})   # el humano corrige la reunión
            else:
                pendiente = responder(grafo, hilo, _politica_usuario(pendiente))
        mostrar_cambios(antes, snapshot(store))
    print(f"\n   Sin leer tras la primera pasada: {[m.id for m in BUZON if m.no_leido]}")

    print("\n   -- Segunda ingesta: el perfil de calendario ya refleja lo aprendido --")
    print("   " + (leer_perfil(store, NS_CALENDARIO) or "").replace("\n", "\n   "))
    print("   (Con el servidor real, la segunda ingesta reutiliza el MISMO hilo y borra su ejecución anterior; ver `ingesta`.)")
```

## 5 · Cómo ejecutarlo

```bash
# Con el entorno compartido activado (cualquier carpeta funciona):
python Ejemplo-Global-Modulos-1-a-6.py                        # = todo
python Ejemplo-Global-Modulos-1-a-6.py estructura buscador    # solo las gratuitas
python Ejemplo-Global-Modulos-1-a-6.py hitl memoria
python Ejemplo-Global-Modulos-1-a-6.py juez                   # evaluación con LLM como juez (modelo extra)
python Ejemplo-Global-Modulos-1-a-6.py ingesta --url http://127.0.0.1:2024    # con `langgraph dev` en marcha
python Ejemplo-Global-Modulos-1-a-6.py cron --url https://TU-DESPLIEGUE.us.langgraph.app --email tu@correo
```

| Demo | Módulo | Qué hace | Llamadas al modelo* | Requisitos |
|---|---|---|---|---|
| `primitivas` | 1 | Tool calling, workflow, agente a mano, interrupción | 3 | `OPENAI_API_KEY` |
| `asistente` | 2 | Triaje + agente sobre `m1`, aceptando todo | 5 | `OPENAI_API_KEY` |
| `evaluacion` | 3 | Precisión del triaje y trayectoria sobre el dataset | 12 | `OPENAI_API_KEY` |
| `juez` | 3 | Lo anterior de la trayectoria + LLM como juez | 10 | `OPENAI_API_KEY` y acceso a `MODELO_JUEZ` · **no entra en `todo`** |
| `hitl` | 4 | `edit`, `response` e `ignore` | 15 | `OPENAI_API_KEY` |
| `memoria` | 5 | Qué respuestas forman memoria; memoria entre hilos | 17 | `OPENAI_API_KEY` |
| `estructura` | 6 | `langgraph.json` y quién pone el checkpointer y el store | 0 | Gratis |
| `buscador` | 6 | Consulta y filtros sobre el buzón simulado | 0 | Gratis |
| `jornada` | 6 | Ingesta → HITL → memoria → leído | 9 | `OPENAI_API_KEY` |
| `ingesta` | 6 | Envía el buzón a un servidor LangGraph | las hace el **servidor** | `langgraph dev` en marcha (`langgraph-cli[inmem]`) · **no entra en `todo`** |
| `cron` | 6 | Registra la tarea programada | – | Despliegue **alojado** · **no se ha probado** · **no entra en `todo`** |

\* Llamadas contadas en el recorrido del **modelo simulado** (`todo` ≈ 61). Con un modelo real el agente puede dar más o menos pasos, así que es un **orden de magnitud**, no una tarifa.

⚠️ `ingesta` y `cron` comparten la dirección `--url`; `langgraph dev` usa por omisión el puerto **2024** y, si está ocupado, **elige otro por su cuenta** (mira la línea «🚀 API» al arrancar y pasa esa URL).

## 6 · Qué verás (modelo simulado)

Extracto de `jornada`; con un modelo real los textos y las decisiones variarán:

```
   --- m1: «Temporada de impuestos: programemos una llamada» (hilo de Gmail t1) ---
📧 Clasificación: RESPOND - este correo requiere respuesta
   ⏸  INTERRUPCIÓN → acción: schedule_meeting | argumentos: {…, 'duration_minutes': 45, …}
   ▶  El usuario responde: edit → (argumentos editados)
   🧠 Memoria actualizada [cal_preferences] → …
   ⏸  INTERRUPCIÓN → acción: write_email | argumentos: {…}
   ▶  El usuario responde: accept
   📬 Marcando como leído: m1
   📝 Perfil «calendario» CAMBIADO. Líneas nuevas: …
   --- m2: «Mantenimiento programado - caída de la base de datos» (hilo de Gmail t2) ---
🔔 Clasificación: NOTIFY - este correo contiene información importante
   ▶  El usuario responde: ignore
   🧠 Memoria actualizada [triage_preferences] → …
   --- m3: «¡Boletín de promociones de otoño!» (hilo de Gmail t3) ---
🚫 Clasificación: IGNORE - este correo se puede ignorar sin problema
   Sin leer tras la primera pasada: ['m2', 'm3', 'm4a', 'm5']
```

## 7 · Resumen de conceptos

| Concepto | Qué es / para qué sirve | Dónde se ve |
|---|---|---|
| *Tool calling* | El modelo propone la llamada; la herramienta se ejecuta aparte | `primitivas` |
| Workflow frente a agente | Ruta fija frente a bucle con decisión del modelo | `primitivas` |
| `interrupt` + `Command(resume=…)` | Pausa y reanudación; exige *checkpointer* | `primitivas`, `hitl` |
| Router con salida estructurada | Clasifica `ignore` / `notify` / `respond` | `asistente` |
| Agente como subgrafo | El agente de respuesta dentro del workflow general | `asistente` |
| Dataset + evaluadores | Triaje (heurístico), trayectoria, juez (LLM) | `evaluacion`, `juez` |
| `accept` / `edit` / `response` / `ignore` | Las cuatro respuestas del humano | `hitl` |
| *Store* + perfiles | Memoria entre hilos; se actualiza con edición, feedback e ignorar | `memoria` |
| `langgraph.json` | Declara grafos (`archivo.py:variable`), entorno y dependencias | `estructura` |
| Checkpointer/store suministrados | El grafo desplegable se compila **sin** ellos | `estructura` |
| Consulta y filtros de Gmail | Sin leer · no enviado por ti · último del hilo | `buscador` |
| Un hilo por hilo de Gmail | UUID estable desde un hash; `rollback` | `ingesta`, `jornada` |
| Cron | Ingesta periódica en un despliegue alojado (UTC) | `cron` |

## 8 · Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| `todo` gasta más de lo esperado | Hace ≈ 60 llamadas en el recorrido simulado; empieza por `estructura`, `buscador` y `asistente` |
| El buzón «olvida» entre ejecuciones | Es una lista **en memoria de cada proceso**; las demos la restauran con `reiniciar_buzon()` |
| La ingesta falla con `ReadError` o conexión rechazada | El servidor no está en marcha o `langgraph dev` cambió de puerto; usa la URL que imprime |
| Los correos ignorados siguen sin leer | Solo `Done` pasa por `mark_as_read_node` (deducido del código del curso) |
| `edit` no cambia nada | El formato es `{"args": {…}}` dentro de la respuesta; `responder` lo construye por ti |
| `store.put` con un texto suelto falla | El valor debe ser un diccionario: aquí `{"preferencias": texto}` |
| Python 3.14 | El repositorio del curso exige `<3.14`; avisa la Bienvenida y `verificar_entorno.py` |
| Consola de Windows y emojis | El programa fuerza UTF-8 en la salida |
| El juez no se ejecuta con DeepSeek | `MODELO_JUEZ` es de OpenAI en el curso; cámbialo en una línea si usas otro proveedor |

## 9 · Fuentes

- Transcripciones del curso «Project: Ambient Agents with LangGraph» (LangChain Academy), módulos 1 a 6, en `_archivo/transcripciones-originales/`.
- Repositorio del curso: <https://github.com/langchain-ai/agents-from-scratch> (grafos, prompts, `run_ingest.py`, `cron.py`).
- Guías de cada módulo de esta carpeta (`0N-Modulo-N-…/…-ESTUDIO.md`), de donde procede cada pieza.
- 📘 Documentación oficial: estructura de una aplicación LangGraph <https://docs.langchain.com/oss/python/langgraph/application-structure> y tareas programadas <https://docs.langchain.com/langsmith/cron-jobs>.
- Comprobación propia: las demos se ejecutaron con un modelo simulado y la ingesta contra `langgraph dev` (LangGraph 1.2.18, `langgraph-sdk` 0.4.10).

**Siguiente:** vuelve al [índice de la Bienvenida](../00-Bienvenida-y-preparacion.md) o repasa el módulo que más te interese.

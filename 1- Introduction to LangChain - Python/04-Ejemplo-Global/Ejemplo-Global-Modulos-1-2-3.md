# 🌍 Ejemplo global · Módulos 1 + 2 + 3 — «Concierge de bodas»

> 🌐 **Idioma de ejecución:** todos los *system prompts*, descripciones de *tools*, preguntas de ejemplo y mensajes de salida de este documento y de su ejemplo final están en **español de España**, y los prompts piden al modelo que responda en ese idioma. Los **nombres** de funciones, tools y campos del estado (`update_state`, `origin`…) se mantienen en inglés porque son identificadores técnicos. Excepciones inevitables: el PDF del manual (`acmecorp-employee-handbook.pdf`) y los géneros de `Chinook.db` (Jazz, Rock…) están en inglés, y los datos que devuelve Kiwi/Tavily dependen de cada servicio; el agente los traduce al responder.

> 📁 **Dónde ejecutar:** los fragmentos de las lecciones usan rutas como `resources/…` o `img/…`: ejecútalos desde la **carpeta raíz del curso**. Los ejemplos finales (`*-Ejemplo-Final.py`, `Ejemplo-Global-…py`) calculan esas rutas desde su propia ubicación y **funcionan lanzados desde cualquier carpeta**. Guía de preparación: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> Un único programa que reúne **todo** el curso *Introduction to LangChain – Python*.
> Archivo de código: [`Ejemplo-Global-Modulos-1-2-3.py`](Ejemplo-Global-Modulos-1-2-3.py) (completamente comentado y con docstrings).
> Documentos de estudio: [M1](../01-Modulo-1-Create-Agent/01-Modulo-1-Create-Agent-ESTUDIO.md) · [M2](../02-Modulo-2-Agente-Avanzado/02-Modulo-2-Agente-Avanzado-ESTUDIO.md) · [M3](../03-Modulo-3-Agente-para-Produccion/03-Modulo-3-Agente-para-Produccion-ESTUDIO.md)

**Leyenda:** 🎓 concepto · 💻 código · ⚠️ trampa · 📌 resumen

---

## 1. Qué hace el programa

Un **coordinador** (agente supervisor) planifica una boda de destino:

1. Pregunta/recibe origen, destino, nº de invitados y género musical y los **guarda en el estado**.
2. **Delega** en subagentes (vuelos por MCP, recintos por búsqueda web, playlist por SQL).
3. Para **enviar invitaciones** exige autenticarse y, antes de enviar, **se detiene** para que una persona apruebe, rechace o edite el correo.
4. Adapta **modelo, herramientas y prompt** en cada paso según el rol, el login y la longitud de la conversación.

```
                     ┌─────────────────────────────────────────────┐
  usuario ──────────►│  CONCIERGE (create_agent + checkpointer)    │
  context=Concierge  │  state_schema: origin, destination, ...     │
                     │                                             │
                     │  middleware (orden de ejecución)            │
                     │   1 tools_dinamicas   (§C2, async)          │
                     │   2 modelo_dinamico   (§C2, async)          │
                     │   3 prompt_dinamico   (§C2)                 │
                     │   4 SummarizationMiddleware (§C1)           │
                     │   5 HumanInTheLoopMiddleware (§C3)          │
                     └───────┬──────────┬───────────┬──────────────┘
                             │          │           │
              search_flights │  search_venues  suggest_playlist (solo internos)
                             ▼          ▼           ▼
                     travel_agent  venue_agent  playlist_agent
                     (tools MCP    (web_search  (SQL Chinook)
                      Kiwi + retry) Tavily)
                             
   update_state / leer_plan / authenticate  →  Command(update=...) sobre el ESTADO
   send_invitation  →  INTERRUMPE hasta decisión humana (approve / reject / edit)
```

---

## 2. Mapa: cada pieza → dónde se explicó en el curso

| § en el `.py` | Qué es | Módulo / Lección | Función / clase |
|---|---|---|---|
| A1 | `init_chat_model` y parámetros | M1 · modelos | `crear_modelo` |
| A2–A3 | `create_agent`, system prompt, few-shot, `response_format` | M1 · agentes y salida estructurada | `demo_prompt`, `crear_pydantic_propuesta` |
| A4 | Streaming `stream_mode="messages"` | M1 · streaming | `demo_stream` |
| A5 | `InMemorySaver` + `thread_id` | M1 · memoria | `demo_memoria` |
| A6 | Bloques multimodales en Base64 | M1 · multimodal | `imagen_a_mensaje`, `demo_imagen` |
| A7 | `@tool`, Tavily, límite de búsquedas | M1 · tools / M2 · subagentes | `crear_web_search_limitada` |
| B1 | Servidor MCP propio (tool, resource, prompt) | M2 · L1 | `ejecutar_servidor_mcp` |
| B2 | `MultiServerMCPClient`, stdio / HTTP, interceptor de reintentos | M2 · L1–L2 | `demo_mcp`, `crear_interceptor_reintentos` |
| B3 | Contexto (`context_schema`, `runtime.context`) y estado (`state_schema`, `Command`) | M2 · L2 | `ConciergeContext`, `crear_estado`, `update_state`, `authenticate` |
| B4 | Subagentes como tools | M2 · L3 | `crear_subagentes`, `search_flights`, `search_venues` |
| B5 | SQL y RAG | M2 · L4 | `crear_tool_sql`, `crear_tool_manual` |
| C1 | `SummarizationMiddleware`, `@before_agent` + `RemoveMessage` | M3 · L1–L2 | `demo_resumen`, `demo_recorte`, `crear_recortador` |
| C2 | `@dynamic_prompt`, `@wrap_model_call` (tools y modelo) | M3 · L4 | `crear_middleware_concierge` |
| C3 | `HumanInTheLoopMiddleware` + `Command(resume=...)` | M3 · L3 | `demo_hitl`, `demo_concierge` |

---

## 3. Explicación por bloques (con el código clave)

### 3.1 Estado vs contexto (la pieza que une M2 y M3)

🎓 **Contexto** = datos de **solo lectura** que entregas al invocar. **Estado** = datos **mutables** que el agente escribe durante la ejecución.

💻
```python
@dataclass
class ConciergeContext:            # CONTEXTO: no cambia durante la ejecución
    nombre: str = "Alex"
    idioma: str = "español de España"
    user_role: str = "external"    # decide qué tools se ven (§C2)
    email_address: str = "alex@example.com"
    password: str = "password123"

class ConciergeState(AgentState):  # ESTADO: lo escribe el agente
    origin: str; destination: str; guest_count: str; genre: str
    authenticated: bool
```

| Quiero… | Uso |
|---|---|
| leer datos fijos desde una tool | `runtime.context.campo` |
| leer datos mutables desde una tool | `runtime.state["campo"]` |
| escribir en el estado | `return Command(update={...})` |
| leer contexto/estado desde middleware | `request.runtime.context`, `request.state` |

⚠️ Una tool que devuelve `Command(update=...)` **debe** incluir un `ToolMessage` con `tool_call_id=runtime.tool_call_id`; si no, el historial queda inválido.

### 3.2 Subagentes como tools

🎓 El coordinador no ejecuta el trabajo: **llama a otro agente envuelto en una tool**. Cada subagente tiene su propio prompt, sus tools y su propio contexto limpio.

💻
```python
@tool
async def search_flights(runtime: ToolRuntime) -> str:
    """El agente de viajes busca vuelos hasta el destino de la boda."""
    origen, destino = runtime.state["origin"], runtime.state["destination"]
    r = await travel_agent.ainvoke({"messages": [HumanMessage(content=f"Busca vuelos de {origen} a {destino}")]})
    return r["messages"][-1].content      # el coordinador solo recibe la respuesta final
```

📌 Es `async` porque las tools MCP solo existen en modo asíncrono.

### 3.3 MCP con reintentos

🎓 Servidores MCP de terceros (Kiwi) fallan de vez en cuando. El **interceptor** envuelve cada llamada: reintenta con espera exponencial (1 s, 2 s, 4 s) y, si agota los intentos, **devuelve el error como texto** (`isError=False`) para que el agente decida qué hacer en vez de romperse.

El mismo archivo contiene también un **servidor MCP propio** (`--servidor-mcp`) con una tool (`calcular_mesas`), un resource (`boda://consejos`) y un prompt (`prompt_organizador`), que sirve para estudiar MCP sin depender de internet.

### 3.4 Agentes dinámicos (M3)

🎓 `wrap_model_call` intercepta **cada llamada al modelo** y puede sustituir tools, modelo o prompt con `request.override(...)`.

💻
```python
@wrap_model_call
async def tools_dinamicas(request, handler):
    contexto = request.runtime.context                     # rol (contexto)
    autenticado = bool(request.state.get("authenticated")) # login (estado)
    nombres = ["update_state", "leer_plan", "search_flights", "search_venues"]
    if contexto.user_role == "internal":
        nombres.append("suggest_playlist")                 # SQL solo internos
    nombres.append("send_invitation" if autenticado else "authenticate")
    return await handler(request.override(tools=[todas[n] for n in nombres]))
```

| Middleware | Cambia | Según |
|---|---|---|
| `tools_dinamicas` | tools visibles | rol (contexto) + login (estado) |
| `modelo_dinamico` | modelo | nº de mensajes (> 10 → modelo grande) |
| `prompt_dinamico` | system prompt | login (estado) + idioma (contexto) |

⚠️ **Verificado en pruebas:** un `@wrap_model_call` **síncrono** solo funciona con `invoke`; uno **asíncrono** solo con `ainvoke` (el otro caso lanza `NotImplementedError`). Como el concierge usa tools MCP/subagentes asíncronos, **todo es `async` + `ainvoke`**. (`@dynamic_prompt` sirve en ambos modos.)

⚠️ Todas las tools se **registran** en `create_agent(tools=...)`; el middleware solo decide cuáles **ve** el modelo en cada paso.

### 3.5 Resumen automático y recorte

- `SummarizationMiddleware(model=..., trigger=("tokens", 4000), keep=("messages", 20))`: cuando se supera el umbral, resume lo antiguo y conserva los últimos mensajes. En la demo `resumen` se baja el umbral a 100 tokens para verlo funcionar.
- `@before_agent` + `RemoveMessage(id=...)`: middleware propio que **borra** del estado los `ToolMessage` antes de arrancar (demo `recorte`).

### 3.6 Human in the loop

💻
```python
HumanInTheLoopMiddleware(
    interrupt_on={nombre: (nombre == "send_invitation") for nombre in todas},  # solo invitar pide permiso
    description_prefix="La ejecución de la herramienta requiere aprobación")

# Reanudar:
await concierge.ainvoke(Command(resume={"decisions": [{"type": "approve"}]}),
                        config=config, context=contexto)   # ← context otra vez
```

| Decisión | Efecto |
|---|---|
| `approve` | ejecuta la tool tal cual |
| `reject` + `message` | no ejecuta; el agente recibe el motivo y redacta otro borrador (interrumpe de nuevo) |
| `edit` + `edited_action` | ejecuta con los argumentos corregidos (sin bucle extra) |

⚠️ **Verificado en pruebas:** al reanudar **hay que volver a pasar `context=`**; si el middleware lee `request.runtime.context`, de lo contrario falla con `'NoneType' ... has no attribute 'user_role'`. Además, HITL **exige checkpointer** y el mismo `thread_id`.

---

## 4. Cómo ejecutarlo

```bash
pip install langchain langchain-openai langchain-anthropic langgraph \
            langchain-mcp-adapters mcp langchain-community \
            langchain-text-splitters pypdf tavily-python python-dotenv
```

`.env`:
```
OPENAI_API_KEY=...
TAVILY_API_KEY=...
ANTHROPIC_API_KEY=...    # opcional: modelo grande
LANGSMITH_TRACING=true   # opcional
LANGSMITH_API_KEY=...
```

```bash
python Ejemplo-Global-Modulos-1-2-3.py                 # muestra la ayuda
python Ejemplo-Global-Modulos-1-2-3.py modelo prompt   # demos sueltas
python Ejemplo-Global-Modulos-1-2-3.py concierge       # la pieza central
python Ejemplo-Global-Modulos-1-2-3.py imagen                # usa la foto de img/
python Ejemplo-Global-Modulos-1-2-3.py imagen:otra_foto.png
python Ejemplo-Global-Modulos-1-2-3.py todo
```

| Demo | Módulo | Necesita |
|---|---|---|
| `modelo`, `prompt`, `stream`, `memoria` | 1 | OpenAI |
| `imagen` / `imagen:ruta` | 1 | OpenAI + una imagen (`imagen` usa la de `img/`) |
| `mcp` | 2 | OpenAI (el servidor MCP es local) |
| `rag` | 2 | OpenAI + `resources/acmecorp-employee-handbook.pdf` |
| `recorte`, `resumen`, `hitl` | 3 | OpenAI |
| `concierge` | 1+2+3 | OpenAI + Tavily + internet (Kiwi); `Chinook.db` y PDF opcionales |

📁 `Chinook.db` y el PDF del manual deben estar en `resources/` (en la raíz del curso). Si falta alguno, el playlist agent o la tool de manual **se omiten solos** (el programa no falla).

---

## 5. Tabla resumen de conceptos de los tres módulos

| Concepto | Para qué sirve | Dónde verlo |
|---|---|---|
| `init_chat_model` | Modelo agnóstico del proveedor | `crear_modelo` |
| `create_agent` | Bucle modelo ↔ tools | todo el archivo |
| `system_prompt` / few-shot | Rol y ejemplos | `PROMPT_PROPUESTA` |
| `response_format` | Salida estructurada validada | `demo_prompt` |
| `stream_mode="messages"` | Menor latencia percibida | `demo_stream` |
| `InMemorySaver` + `thread_id` | Memoria por conversación | `demo_memoria`, concierge |
| Bloque `image` Base64 | Entrada multimodal | `imagen_a_mensaje` |
| `@tool` | Capacidades del agente | `web_search`, tools del concierge |
| FastMCP | Servidor MCP propio | `ejecutar_servidor_mcp` |
| `MultiServerMCPClient` | Cliente MCP (stdio / HTTP) | `demo_mcp`, `demo_concierge` |
| `tool_interceptors` | Reintentos y errores controlados | `crear_interceptor_reintentos` |
| `context_schema` / `runtime.context` | Datos de solo lectura | `ConciergeContext` |
| `state_schema` / `Command(update=)` | Datos mutables | `ConciergeState`, `update_state` |
| Subagentes como tools | Multiagente | `crear_subagentes` |
| SQL / RAG | Datos estructurados y documentos | `crear_tool_sql`, `crear_tool_manual` |
| `SummarizationMiddleware` | Conversaciones largas | `demo_resumen`, concierge |
| `@before_agent` + `RemoveMessage` | Limpiar el estado | `crear_recortador` |
| `@dynamic_prompt` / `@wrap_model_call` | Prompt, tools y modelo dinámicos | `crear_middleware_concierge` |
| `HumanInTheLoopMiddleware` | Aprobación humana | `demo_hitl`, concierge |

---

## 6. Trampas más frecuentes (resumen de los tres módulos)

| ⚠️ Trampa | Solución |
|---|---|
| Tools MCP con `invoke` | Usar `ainvoke` |
| `wrap_model_call` sync con `ainvoke` (o al revés) | Mismo modo en ambos; aquí, async |
| Reanudar HITL sin `context=` | Pasarlo en cada `ainvoke` |
| HITL sin checkpointer / otro `thread_id` | `InMemorySaver` y el mismo `thread_id` |
| `Command(update=)` sin `ToolMessage` | Incluirlo con `runtime.tool_call_id` |
| Windows + stdio MCP | `WindowsProactorEventLoopPolicy` (ya incluido) |
| Imagen sin `mime_type` | Siempre indicarlo |
| Llamar `update_state` junto a otras tools | Llamarla sola y esperar |

---

## 7. Fuentes

- Curso *Introduction to LangChain – Python* (LangChain Academy), módulos 1–3 (transcripciones y notebooks originales).
- Documentación oficial de LangChain: <https://docs.langchain.com> (agents, middleware, MCP, human-in-the-loop, short-term memory).
- Model Context Protocol: <https://modelcontextprotocol.io>.
- Comportamientos marcados como «verificado» (sync/async de `wrap_model_call`, `context=` al reanudar) se comprobaron ejecutando el código con langchain 1.4.x y un modelo simulado.

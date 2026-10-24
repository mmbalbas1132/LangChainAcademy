# Módulo 3 · Agente listo para producción (Middleware) — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** todos los *system prompts*, descripciones de *tools*, preguntas de ejemplo y mensajes de salida de este documento y de su ejemplo final están en **español de España**, y los prompts piden al modelo que responda en ese idioma. Los **nombres** de funciones, tools y campos del estado (`update_state`, `origin`…) se mantienen en inglés porque son identificadores técnicos. Excepciones inevitables: el PDF del manual (`acmecorp-employee-handbook.pdf`) y los géneros de `Chinook.db` (Jazz, Rock…) están en inglés, y los datos que devuelve Kiwi/Tavily dependen de cada servicio; el agente los traduce al responder.

> 📁 **Dónde ejecutar:** los fragmentos de las lecciones usan rutas como `resources/…` o `img/…`: ejecútalos desde la **carpeta raíz del curso**. Los ejemplos finales (`*-Ejemplo-Final.py`, `Ejemplo-Global-…py`) calculan esas rutas desde su propia ubicación y **funcionan lanzados desde cualquier carpeta**. Guía de preparación: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> **Curso:** *Introduction to LangChain - Python* (LangChain Academy) · **Módulo 3**
> **Qué es este documento:** reorganización *práctica* de `03-Modulo-3-Agente-para-Produccion.md` (que se conserva intacto en `_archivo/transcripciones-originales/` con las transcripciones completas).
> **Fuentes:** transcripciones oficiales, notebooks de `langchain-ai/lca-lc-foundations` (`notebooks/module-3/`) y, donde se indica con 📘, la documentación oficial de LangChain.
> **Idioma del código:** comentarios, docstrings, *prompts* y mensajes al modelo están en español de España (en el curso original los *prompts* están en inglés; se han traducido para que todo se ejecute en español).
> **Requisito previo:** [Módulo 1](../01-Modulo-1-Create-Agent/01-Modulo-1-Create-Agent-ESTUDIO.md) y [Módulo 2](../02-Modulo-2-Agente-Avanzado/02-Modulo-2-Agente-Avanzado-ESTUDIO.md).

---

## Cómo usar esta guía

🎓 teoría (vídeo) → 💻 código inmediato → 🔍 lectura del resultado → 📌 tabla de conceptos al terminar cada lección.

| Icono | Significado |
|---|---|
| 🎓 | Teoría basada en la transcripción del vídeo |
| 💻 | Código listo para copiar, comentado y con docstrings |
| 🔍 | Qué ha pasado / cómo leer el resultado |
| ⚠️ | Trampa frecuente o precaución |
| 📘 | **Ampliación oficial**: dato verificado en la documentación de LangChain que **no** aparece en el vídeo |
| 📌 | Tabla de conceptos de la lección |

### Índice

| # | Lección | Qué aprenderás |
|---|---|---|
| 1 | [¿Qué es el middleware?](#lección-1--qué-es-el-middleware) | Idea, hooks, `create_agent(middleware=[…])` |
| 2 | [Managing Long Conversations](#lección-2--managing-long-conversations) | `SummarizationMiddleware`, `@before_agent`, `RemoveMessage` |
| 3 | [Human In The Loop](#lección-3--human-in-the-loop) | `HumanInTheLoopMiddleware`, `interrupt`, approve/reject/edit |
| 4 | [Dynamic Agents](#lección-4--dynamic-agents) | `@dynamic_prompt`, `@wrap_model_call`, `ModelRequest` |
| 5 | [Email Assistant (proyecto)](#lección-5--email-assistant-proyecto) | Autenticación dinámica + aprobación humana |
| 6 | [Agent Chat UI (bonus)](#lección-6--agent-chat-ui-bonus) | Interfaz de demo conectada a Studio |
| – | [Resumen](#resumen-del-módulo-3) | Chuleta y trampas |
| – | [Ejemplo final integrador](#ejemplo-final-integrador-del-módulo-3) | Un programa con todo lo visto |

---

## 0 · Preparación específica del Módulo 3

| Necesidad | Para qué |
|---|---|
| Todo lo del Módulo 1 (`.env`, OpenAI, Tavily) | Base |
| `ANTHROPIC_API_KEY` | Solo el ejemplo de **modelo dinámico** (4.4) usa `claude-sonnet-4-6` como modelo grande |
| `resources/Chinook.db` (repositorio del curso) | Ejemplo de **tools dinámicas** (4.3) |
| `langgraph-cli` (`langgraph dev`) | Studio y Agent Chat UI (Lecciones 5 y 6) |

---

## Mapa mental del módulo

```
           ┌──────────────────────── BUCLE DEL AGENTE (Módulo 1) ────────────────────────┐
           │                                                                              │
 entrada ─►│ before_agent ─► before_model ─► [ wrap_model_call( MODELO ) ] ─► after_model │
           │                                         │                                    │
           │                                  ¿tool_calls? ──sí──► TOOLS ──┐              │
           │                                         │no                    │ (vuelve)     │
           │                                         ▼                      ▼              │
           │                                    after_agent ◄───────────────┘              │
           └──────────────────────────────────────────────────────────────────────────────┘
   MIDDLEWARE = funciones enchufadas en esos puntos          (L.1)
   · node-style (before_*/after_*)  → cambian el ESTADO                   (L.2)
   · prediseñado HumanInTheLoopMiddleware → pausa y pide aprobación       (L.3)
   · wrap-style (wrap_model_call / dynamic_prompt) → cambian el MODELO    (L.4)
```

---

## Lección 1 · ¿Qué es el middleware?

**Objetivo:** entender qué problema resuelve el middleware y dónde se engancha.

### 1.1 La idea

🎓 **Teoría.** Este módulo sube de nivel a los agentes con conceptos de **nivel de despliegue**: gestionar **conversaciones largas**, introducir **humano en el bucle** (*human in the loop*) y **cambiar dinámicamente** el comportamiento del agente según factores de ejecución.

El **bucle modelo–tool** del Módulo 1 funciona bien «de fábrica», pero es difícil de personalizar más allá del modelo, los prompts y las tools. **Middleware** es el término general para **funciones que se insertan dentro de ese bucle** y permiten controlar y personalizar la ejecución.

Ejemplos del vídeo:

| Caso | Solución con middleware |
|---|---|
| Asistente de nóminas que **no debe dar consejo legal** | Un clasificador «legal / no legal» insertado como middleware **después** de ejecutar el agente |
| Agente de soporte que **procesa reembolsos** | Middleware de *human in the loop* **antes** de llamar a esa tool, cada vez |

> «El middleware es la clave para convertir tu proyecto de aficionado en un agente listo para usuarios reales.»

### 1.2 Cómo se usa: `middleware=[…]`

🎓 **Teoría.** El middleware se pasa como **lista** en el argumento `middleware` de `create_agent`. Puede ser **prediseñado** (viene con LangChain) o **personalizado** (lo escribes tú con decoradores).

💻 **Código** (esqueleto; los usos reales vienen en las lecciones siguientes)

```python
"""Lección 1.2 · Dónde se coloca el middleware."""
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware, SummarizationMiddleware
from langgraph.checkpoint.memory import InMemorySaver

load_dotenv()

agent = create_agent(
    model="gpt-5-nano",
    tools=[],
    checkpointer=InMemorySaver(),
    middleware=[                                   # <- lista de middleware
        SummarizationMiddleware(                   # prediseñado (Lección 2)
            model="gpt-4o-mini", trigger=("tokens", 100), keep=("messages", 1)
        ),
        # HumanInTheLoopMiddleware(...),           # prediseñado (Lección 3)
        # mi_middleware_personalizado,             # propio (Lecciones 2 y 4)
    ],
)
```

📘 **Ampliación oficial (documentación de middleware personalizado).** Hay **dos estilos** de hook:

| Estilo | Decoradores | Qué hace |
|---|---|---|
| **Node-style** | `@before_agent`, `@before_model`, `@after_model`, `@after_agent` | Se ejecutan en puntos concretos y **devuelven un dict que se fusiona con el estado** (logging, validación, actualizar estado) |
| **Wrap-style** | `@wrap_model_call`, `@wrap_tool_call` | **Envuelven** cada llamada; tú decides si el *handler* se invoca 0 veces (cortocircuito), 1 (normal) o varias (reintentos) |

`@before_agent` / `@after_agent` se ejecutan **una vez por invocación**; `@before_model` / `@after_model`, **antes/después de cada llamada al modelo**. También existen `@dynamic_prompt`, la clase `AgentMiddleware` (para combinar hooks o añadir configuración) y `jump_to` (saltar a `'end'`, `'tools'` o `'model'`, declarando `can_jump_to`).

```python
# Ejemplo de la documentación oficial: un hook node-style que solo observa.
from typing import Any

from langchain.agents.middleware import AgentState, after_model
from langgraph.runtime import Runtime


@after_model
def log_response(state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
    """Imprime el último mensaje que devolvió el modelo (no modifica el estado)."""
    print(f"Model returned: {state['messages'][-1].content}")
    return None   # None = no cambia nada
```

📘 **Middleware integrado** que la documentación lista además de los del curso: límite de llamadas al modelo (`ModelCallLimitMiddleware`) y a tools (`ToolCallLimitMiddleware`), reintentos (`ToolRetryMiddleware`, `ModelRetryMiddleware`), modelo de respaldo (`ModelFallbackMiddleware`) y detección de PII.

### 📌 Conceptos de la Lección 1

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Nivel de despliegue** | Conversaciones largas, HITL y comportamiento dinámico | — |
| **Middleware** | Funciones insertadas en el bucle modelo–tool para controlarlo | `create_agent(middleware=[…])` |
| **Prediseñado vs. personalizado** | Viene con LangChain vs. lo escribes con decoradores | `SummarizationMiddleware`, `@before_agent` |
| **Antes / después** | Un clasificador va después; el HITL, antes de la tool | — |
| **Node-style** 📘 | Hooks que modifican el estado | `@before_agent`, `@after_model`… |
| **Wrap-style** 📘 | Hooks que envuelven la llamada al modelo/tool | `@wrap_model_call`, `@wrap_tool_call` |

---

## Lección 2 · Managing Long Conversations

**Objetivo:** que las conversaciones largas no saturen la ventana de contexto.

### 2.1 El problema

🎓 **Teoría.** Con el checkpointer el agente mantiene la lista de mensajes. En conversaciones cortas funciona, pero con el tiempo la lista **desborda la ventana de contexto**: el modelo no puede procesarla con eficiencia, la app **se ralentiza**, **baja el rendimiento** y **sube el coste**. Dos soluciones, ambas con middleware:

```
 ① RESUMIR la conversación          ② RECORTAR / BORRAR mensajes
   (middleware prediseñado)           (middleware personalizado)
```

### 2.2 Resumir con `SummarizationMiddleware`

🎓 **Teoría.** Viene de serie con LangChain. Argumentos principales: **el modelo** que resume, **cuántos tokens** puede crecer la conversación antes de resumir (`trigger`) y **cuántos mensajes se conservan** tras resumir (`keep`; el resto se borra). Admite más, como un prompt de resumen personalizado.

💻 **Código** — `3.2_managing_messages.ipynb`

```python
"""Lección 2.2 · Resumir automáticamente conversaciones largas."""
from pprint import pprint

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import SummarizationMiddleware
from langchain.messages import AIMessage, HumanMessage
from langgraph.checkpoint.memory import InMemorySaver

load_dotenv()

agent = create_agent(
    model="gpt-5-nano",
    checkpointer=InMemorySaver(),
    middleware=[
        SummarizationMiddleware(
            model="gpt-4o-mini",          # modelo que redacta el resumen
            trigger=("tokens", 100),      # resumir al superar ~100 tokens (valor bajo para la demo)
            keep=("messages", 1),         # conservar solo el último mensaje tras resumir
        )
    ],
)

# Conversación larga sobre la capital de la luna (la del vídeo).
response = agent.invoke(
    {"messages": [
        HumanMessage(content="¿Cuál es la capital de la Luna?"),
        AIMessage(content="La capital de la Luna es Lunápolis."),
        HumanMessage(content="¿Qué tiempo hace en Lunápolis?"),
        AIMessage(content="Cielos despejados, con máxima de 120 °C y mínima de -100 °C."),
        HumanMessage(content="¿Cuántos mineros del queso viven en Lunápolis?"),
        AIMessage(content="En Lunápolis viven 100.000 mineros del queso."),
        HumanMessage(content="¿Crees que el sindicato de mineros del queso irá a la huelga?"),
        AIMessage(content="Sí, porque están descontentos con el nuevo presidente."),
        HumanMessage(content="Si fueras el nuevo presidente de Lunápolis, ¿cómo responderías al sindicato de mineros del queso?"),
    ]},
    {"configurable": {"thread_id": "1"}},
)

pprint(response)
print(response["messages"][0].content)   # el primer mensaje ahora es el RESUMEN de lo anterior
```

🔍 **Qué ha pasado**

```
ANTES  [H][A][H][A][H][A][H][A][H]           9 mensajes, > 100 tokens
DESPUÉS [RESUMEN de los 8 primeros] [H último]  → responde sobre esa base
```

El agente resume primero, conserva el último mensaje (porque `keep` es 1) y responde.

📘 **Ampliación oficial (`SummarizationMiddleware`).**

- `trigger` admite una tupla (`"fraction"`, `"tokens"` o `"messages"`), un dict con varias condiciones (**AND**) o una lista de condiciones (**OR**). **Sin `trigger`, no se resume automáticamente.**
- `keep` por defecto es `("messages", 20)`; se indica exactamente un umbral.
- Otros parámetros: `token_counter` (por defecto cuenta caracteres), `summary_prompt` (debe incluir `{messages}`) y `trim_tokens_to_summarize` (4000 por defecto).
- Valores de la documentación para un caso realista: `trigger=("tokens", 4000), keep=("messages", 20)`.

```python
# Variantes de trigger (documentación oficial)
SummarizationMiddleware(model="gpt-4o-mini", trigger=[("tokens", 3000), ("messages", 6)], keep=("messages", 20))  # OR
SummarizationMiddleware(model="gpt-4o-mini", trigger={"tokens": 4000, "messages": 10}, keep=("messages", 20))    # AND
```

### 2.3 Recortar o borrar con middleware propio

🎓 **Teoría.** Si no quieres resumir sino **quitar mensajes**, o necesitas control más fino sobre cuáles (no solo los más antiguos), escribes tu middleware. Los decoradores:

| Decorador | Cuándo se ejecuta |
|---|---|
| `@before_agent` / `@after_agent` | **Una vez por ejecución**, al principio / al final |
| `@before_model` / `@after_model` | **Antes / después de cada llamada al modelo** (puede ser varias veces por ejecución) |

Ejemplo del vídeo: **eliminar del estado todos los mensajes de herramientas** antes de que arranque el agente (no aportan información útil y solo saturan el contexto). La función recibe `state` y `runtime`; para borrar, devuelve `RemoveMessage(id=…)` por cada mensaje.

💻 **Código**

```python
"""Lección 2.3 · Middleware propio que elimina los ToolMessage del historial."""
from pprint import pprint
from typing import Any

from dotenv import load_dotenv
from langchain.agents import AgentState, create_agent
from langchain.agents.middleware import before_agent
from langchain.messages import AIMessage, HumanMessage, RemoveMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.runtime import Runtime

load_dotenv()


@before_agent
def trim_messages(state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
    """Elimina del estado todos los ToolMessage ANTES de que empiece el agente.

    Args:
        state: Estado actual del agente (contiene la lista ``messages``).
        runtime: Runtime de LangGraph (no se usa aquí).

    Returns:
        Un dict con ``messages`` = lista de ``RemoveMessage``; LangGraph lo
        fusiona con el estado y borra esos mensajes.
    """
    messages = state["messages"]
    tool_messages = [m for m in messages if isinstance(m, ToolMessage)]
    return {"messages": [RemoveMessage(id=m.id) for m in tool_messages]}


agent = create_agent(
    model="gpt-5-nano",
    checkpointer=InMemorySaver(),
    middleware=[trim_messages],        # se ejecuta una vez, antes del agente
)

# Soporte técnico con dos ToolMessage ininteligibles en medio.
response = agent.invoke(
    {"messages": [
        HumanMessage(content="Mi dispositivo no se enciende. ¿Qué debería hacer?"),
        ToolMessage(content="blorp-x7 iniciando ping de diagnóstico…", tool_call_id="1"),
        AIMessage(content="¿Está el dispositivo enchufado y encendido?"),
        HumanMessage(content="Sí, está enchufado y encendido."),
        ToolMessage(content="temp=42C voltaje=2,9v … greeble completado.", tool_call_id="2"),
        AIMessage(content="¿Muestra el dispositivo alguna luz o indicador?"),
        HumanMessage(content="¿Cuál es la temperatura del dispositivo?"),
    ]},
    {"configurable": {"thread_id": "2"}},
)

pprint(response)                          # los dos ToolMessage ya no están
print(response["messages"][-1].content)   # NO sabe la temperatura: se borró antes de llegar al agente
```

🔍 **La prueba del vídeo:** se pregunta por la temperatura del dispositivo (dato que estaba en un ToolMessage borrado). El agente **no lo sabe**, lo que demuestra que el borrado ocurre **antes** de que el agente reciba el estado (gracias a `@before_agent`).

⚠️ **Precaución (no está en el vídeo).** Aquí los `ToolMessage` son de ejemplo y no corresponden a llamadas de un `AIMessage`. En un agente real, borrar un `ToolMessage` y dejar el `AIMessage` que lo pidió puede dejar un historial incompleto que algunos proveedores rechacen. Elimina siempre parejas completas o filtra con cuidado.

### 📌 Conceptos de la Lección 2

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Ventana de contexto** | Límite de información que el modelo procesa con eficiencia | — |
| **Problema de conversaciones largas** | Lentitud, peor rendimiento y más coste | — |
| **Resumir** | Condensar los mensajes antiguos en un resumen | `SummarizationMiddleware` |
| **`model`** | Modelo que genera el resumen | `model="gpt-4o-mini"` |
| **`trigger`** | Umbral que activa el resumen | `trigger=("tokens", 100)` |
| **`keep`** | Mensajes que se conservan tras resumir | `keep=("messages", 1)` |
| **Recortar / borrar** | Quitar mensajes con control granular | middleware propio |
| **`@before_agent` / `@after_agent`** | Hooks una vez por ejecución | `@before_agent` |
| **`@before_model` / `@after_model`** | Hooks en cada llamada al modelo | `@before_model` |
| **`RemoveMessage`** | Orden de borrar un mensaje del estado por su `id` | `RemoveMessage(id=m.id)` |
| **Retorno del hook** | Un dict que se fusiona con el estado | `return {"messages": [...]}` |
| **`Runtime`** | Segundo argumento de los hooks node-style | `from langgraph.runtime import Runtime` |

---

## Lección 3 · Human In The Loop

**Objetivo:** supervisar con una persona las acciones sensibles de un agente.

### 3.1 ¿Dónde poner a un humano en el bucle?

🎓 **Teoría.** El objetivo de los agentes es automatizar, así que **cuándo (o si) incluir a un humano** es una decisión tan importante como las tools o los modelos. Los casos de uso se resumen en **tres categorías**:

| Categoría | Ejemplo |
|---|---|
| **Aprobar acciones sensibles** | Enviar un correo en mi nombre (el foco del vídeo) |
| **Añadir contenido que falta** | Pedir al humano un dato que el agente no tiene |
| **Depurar el agente** | Revisar paso a paso lo que va a hacer |

Las técnicas son **las mismas** para las tres. El ejemplo: un agente de bandeja de entrada que **lee y resume** correos (poco riesgo) y que también **redacta y envía** correos (donde quiero la última palabra).

### 3.2 Configurar el agente con `HumanInTheLoopMiddleware`

🎓 **Teoría.** Se crean tools **ficticias** de leer y enviar correo (el correo a leer viene del estado; no se envía nada real). Después se añade el middleware prediseñado **`HumanInTheLoopMiddleware`**. Su argumento más importante es **`interrupt_on`**: por cada tool, `True` = **requiere aprobación**; `False` = se aprueba automáticamente. **Por defecto, cada tool está en `False`**: hay que activar explícitamente las que quieras aprobar.

💻 **Código** — `3.3_hitl.ipynb`

```python
"""Lección 3.2 · Agente de correo con aprobación humana al enviar."""
from dotenv import load_dotenv
from langchain.agents import AgentState, create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain.tools import ToolRuntime, tool
from langgraph.checkpoint.memory import InMemorySaver

load_dotenv()


class EmailState(AgentState):
    """Estado del agente: además de los mensajes, guarda el correo a leer."""

    email: str


@tool
def read_email(runtime: ToolRuntime) -> str:
    """Lee un correo electrónico."""
    # Correo ficticio tomado del estado (en la vida real: llamada a la API de correo).
    return runtime.state["email"]


@tool
def send_email(body: str) -> str:
    """Envía un correo electrónico con el cuerpo indicado."""
    # Envío falso: no se manda nada realmente.
    return "Correo enviado"


agent = create_agent(
    model="gpt-5-nano",
    tools=[read_email, send_email],
    state_schema=EmailState,
    checkpointer=InMemorySaver(),        # OBLIGATORIO para poder pausar y reanudar
    middleware=[
        HumanInTheLoopMiddleware(
            interrupt_on={
                "read_email": False,     # se ejecuta sin preguntar
                "send_email": True,      # SE PAUSA y pide aprobación humana
            },
            description_prefix="La ejecución de la herramienta requiere aprobación",
        ),
    ],
)
```

### 3.3 La interrupción

🎓 **Teoría.** Se ejecuta el agente con un correo en el estado: «Hola Seán, voy a llegar tarde a nuestra reunión de mañana. ¿Podemos reprogramarla? Un saludo, John» y se le pide leer y responder. Dos cosas distintas de lo habitual en la respuesta: (1) un objeto **`__interrupt__`** y (2) el **último mensaje** es la llamada a tool de enviar correo, **sin contenido**. El agente se ha **interrumpido justo en la llamada a la tool**.

💻 **Código**

```python
"""Lección 3.3 · Lanzar el agente y leer la interrupción."""
from pprint import pprint

from langchain.messages import HumanMessage

# Se reutiliza `agent` de 3.2. El thread_id identifica la conversación pausada.
config = {"configurable": {"thread_id": "1"}}

response = agent.invoke(
    {
        "messages": [HumanMessage(content="Por favor, lee mi correo y envía una respuesta inmediatamente. Envía la respuesta ahora, en el mismo hilo.")],
        "email": "Hola, Seán: voy a llegar tarde a nuestra reunión de mañana. ¿Podemos reprogramarla? Un saludo, John.",
    },
    config=config,
)

pprint(response)                      # contiene la clave "__interrupt__"
print(response["__interrupt__"])      # objeto largo con lo que quiere ejecutar

# Aislar SOLO el cuerpo del correo que el agente quiere enviar:
print(response["__interrupt__"][0].value["action_requests"][0]["args"]["body"])
```

🔍 **Qué ha pasado**

```
invoke ─► agente lee el correo ─► decide send_email(body="…") ─► ⏸ INTERRUPT
                                                                   │ (estado guardado por el checkpointer)
 Tú revisas el borrador ──► invoke(Command(resume=…), mismo thread_id) ─► ▶ continúa
```

### 3.4 Aprobar

🎓 **Teoría.** Si nos gusta, volvemos a invocar al agente con nuestra decisión dentro de un **`Command(resume=…)`**: decisión de tipo **`approve`**. Siempre que se pase el **mismo `thread_id`**, el agente continúa donde lo dejó y envía el correo.

💻 **Código**

```python
from langgraph.types import Command

response = agent.invoke(
    Command(resume={"decisions": [{"type": "approve"}]}),
    config=config,   # MISMO thread_id para reanudar la conversación pausada
)
pprint(response)     # termina con un ToolMessage "Email sent"
```

### 3.5 Rechazar

🎓 **Teoría.** Mismo proceso, pero con decisión **`reject`** y un **mensaje opcional** que explica por qué (qué cambiar o si estaba mal). El agente **vuelve a intentarlo** ajustando el correo (en el vídeo cambia la despedida a «Your merciful leader, Seán») y, como `send_email` sigue requiriendo aprobación, **se interrumpe otra vez**. Para enviarlo habría que aprobar como antes.

💻 **Código**

```python
response = agent.invoke(
    Command(resume={"decisions": [{
        "type": "reject",
        # Explicación de por qué se rechaza: el agente la usa para corregir.
        "message": "No, por favor, despídete con: Tu clemente líder, Seán.",
    }]}),
    config=config,
)

# El agente propone un nuevo borrador y vuelve a interrumpirse:
print(response["__interrupt__"][0].value["action_requests"][0]["args"]["body"])
```

### 3.6 Editar

🎓 **Teoría.** Rechazar es **engorroso** para retoques menores: el agente se ejecuta, se interrumpe y pide aprobación de nuevo (con un flujo grande, esto lleva tiempo). La tercera opción, **`edit`**, cambia los argumentos de la tool y **aprueba al instante** la versión editada: es como modificar los argumentos y pulsar aprobar; **no hay segundo bucle**. Se incluye un diccionario **`edited_action`** con el nombre de la tool y sus argumentos (aquí solo `body`, porque es lo que espera `send_email`).

💻 **Código**

```python
response = agent.invoke(
    Command(resume={"decisions": [{
        "type": "edit",
        "edited_action": {
            "name": "send_email",                                  # normalmente la misma tool
            "args": {"body": "¡Esto es la gota que colma el vaso, estás despedido!"},  # argumentos corregidos
        },
    }]}),
    config=config,
)
pprint(response)   # el correo se envía directamente con el cuerpo editado
```

### 3.7 Las tres decisiones de un vistazo

| Decisión | Se escribe | Efecto | ¿Vuelve a interrumpir? |
|---|---|---|---|
| **approve** | `{"type": "approve"}` | Ejecuta la tool con los argumentos originales | No |
| **reject** | `{"type": "reject", "message": "…"}` | No ejecuta; el agente reintenta con tu feedback | **Sí** (si la tool sigue requiriendo aprobación) |
| **edit** | `{"type": "edit", "edited_action": {"name": …, "args": {…}}}` | Ejecuta la tool con los argumentos editados | No |

⚠️ **Reglas de oro:** HITL **necesita un checkpointer** y reanudar con el **mismo `thread_id`**. Lo pendiente se lee en `response['__interrupt__'][0].value['action_requests'][0]['args']`.

📘 **Ampliación oficial (documentación de human-in-the-loop).**

- `interrupt_on` acepta `True`, `False` o un dict con **`allowed_decisions`** para limitar las opciones, p. ej. `{"allowed_decisions": ["approve", "reject"]}` (sin edición).
- Existe una cuarta decisión, **`respond`**: devuelve el mensaje humano como resultado de la tool *sin ejecutarla*. La documentación advierte que **no sirve para denegar** (el modelo la recibe como éxito); para denegar usa `reject`.
- Con varias tool calls en un mismo turno, por defecto (`batched`) hay **una interrupción** y se responde con una lista `decisions` **en el mismo orden** que las acciones. El modo `per_call` genera una interrupción por llamada.
- En producción, el checkpointer debería estar respaldado por base de datos (p. ej. PostgreSQL) en lugar de `InMemorySaver`.
- La documentación muestra además `agent.invoke(..., version="v2")`, con el que las interrupciones se leen como `result.interrupts`. Este curso usa el formato `response["__interrupt__"]`.

### 📌 Conceptos de la Lección 3

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Human in the loop** | Una persona supervisa al agente | `HumanInTheLoopMiddleware` |
| **Tres casos de uso** | Aprobar acciones sensibles, añadir contenido, depurar | — |
| **`interrupt_on`** | Qué tools requieren aprobación (`True`) o no (`False`) | `interrupt_on={"send_email": True}` |
| **Por defecto `False`** | Hay que optar por las tools a aprobar | — |
| **`description_prefix`** | Texto que encabeza la petición de aprobación | `description_prefix="…"` |
| **Interrupción** | El agente se detiene en la llamada a la tool | `response["__interrupt__"]` |
| **`action_requests`** | Lista de acciones pendientes con sus argumentos | `…value["action_requests"][0]["args"]` |
| **`Command(resume=…)`** | Reanuda el agente con la decisión humana | `from langgraph.types import Command` |
| **`approve` / `reject` / `edit`** | Las tres decisiones del curso | `{"decisions": [{"type": …}]}` |
| **`edited_action`** | Nombre y argumentos corregidos de la tool | `{"name": "send_email", "args": {…}}` |
| **Checkpointer + `thread_id`** | Imprescindibles para pausar y reanudar | `InMemorySaver()`, mismo `thread_id` |
| **`allowed_decisions`** 📘 | Limita las decisiones permitidas por tool | `{"allowed_decisions": ["approve", "reject"]}` |
| **`respond`** 📘 | Responde por la tool sin ejecutarla (no para denegar) | — |

---

## Lección 4 · Dynamic Agents

**Objetivo:** cambiar sobre la marcha los **prompts**, las **tools** y el **modelo** del agente, según el usuario o la conversación.

### 4.1 Por qué agentes dinámicos

🎓 **Teoría.** Pocas veces el mismo tipo de usuario usa tu agente: puede ser **interno o externo**, hablar **inglés o francés**, necesitar acceso a **información o modelos** distintos. Una app «talla única» vale para un MVP, pero para usuarios reales hace falta **ajustar el agente dinámicamente**, incluso varias veces dentro de una misma conversación.

### 4.2 Dos estilos de middleware: node-style y wrap-style

🎓 **Teoría.**

- **Node-style** (Lección 2): se engancha **antes o después** del modelo o del agente (`before_model`, `after_agent`…). Ideal para **cambiar el estado** (p. ej. modificar mensajes).
- **Wrap-style** (esta lección): **envuelve la llamada al modelo**. Para cambiar el system prompt, las tools o el propio modelo hay que ir más profundo: «no es antes ni después del modelo; *esto es el modelo*».

La instancia del modelo se representa como un **`ModelRequest`**, que contiene el **system prompt**, las **tools** disponibles, el **estado** y el **modelo base**. Si tu función ajusta el `ModelRequest`, ajusta cómo es el modelo.

```
                          ┌───────────────── wrap-style ─────────────────┐
 estado ──► before_model ─►│ request = ModelRequest(prompt, tools, model, │─► after_model ─► …
                          │          state, messages, runtime)           │
                          │   ✏️ request.override(tools=… / model=…)     │
                          │   return handler(request)  ──► LLM           │
                          └──────────────────────────────────────────────┘
```

Esto permite: cambiar de Claude a Gemini a mitad de conversación, añadir tools según los permisos del usuario y hacer que el system prompt reaccione al estado de la conversación.

### 4.3 Ejemplo 1 · Prompt dinámico (idioma del usuario)

🎓 **Teoría.** Un agente que toma el **idioma preferido del contexto** y responde solo en ese idioma. Dos prompts: «responde en inglés» o «responde en el idioma del contexto», y se alterna con el decorador **`@dynamic_prompt`**. En el vídeo funciona en irlandés, español y francés.

💻 **Código** — `3.4_dynamic_prompts.ipynb`

```python
"""Lección 4.3 · System prompt que cambia según el idioma del contexto."""
from dataclasses import dataclass

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import ModelRequest, dynamic_prompt
from langchain.messages import HumanMessage

load_dotenv()


@dataclass
class LanguageContext:
    """Contexto de solo lectura con el idioma preferido del usuario."""

    user_language: str = "español de España"


@dynamic_prompt
def user_language_prompt(request: ModelRequest) -> str:
    """Genera el system prompt según el idioma del contexto.

    Args:
        request: Petición al modelo; el contexto está en ``request.runtime.context``.

    Returns:
        El texto que se usará como system prompt en esta llamada.
    """
    user_language = request.runtime.context.user_language
    base_prompt = "Eres un asistente útil. Responde en español de España."

    if user_language != "español de España":
        return f"{base_prompt} Responde únicamente en {user_language}."
    return base_prompt


agent = create_agent(
    model="gpt-5-nano",
    context_schema=LanguageContext,
    middleware=[user_language_prompt],
)

# Probar con distintos idiomas (el notebook repite con Spanish y French).
for idioma in ("irlandés", "español de España", "francés"):
    response = agent.invoke(
        {"messages": [HumanMessage(content="Hola, ¿cómo estás?")]},
        context=LanguageContext(user_language=idioma),
    )
    print(f"[{idioma}] {response['messages'][-1].content}")
```

### 4.4 Ejemplo 2 · Tools dinámicas (según el rol)

🎓 **Teoría.** Un chatbot usado por **empleados internos y usuarios externos**: los internos deben tener acceso a más recursos (repositorios privados, documentos internos…). Se dan **dinámicamente** las tools según el rol. Dos tools: **búsqueda web** y **consulta SQL**. Con **`@wrap_model_call`**: si el usuario es interno, tiene ambas; si no, **solo búsqueda web**. Se ajusta la lista de tools del `ModelRequest` y se pasa al **handler**, que ejecuta el modelo.

💻 **Código** — `3.4_dynamic_tools.ipynb`

```python
"""Lección 4.4 · El conjunto de tools depende del rol del usuario."""
from dataclasses import dataclass
from typing import Any, Callable, Dict

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import ModelRequest, ModelResponse, wrap_model_call
from langchain.messages import HumanMessage
from langchain.tools import tool
from langchain_community.utilities import SQLDatabase
from tavily import TavilyClient

load_dotenv()

tavily_client = TavilyClient()
db = SQLDatabase.from_uri("sqlite:///resources/Chinook.db")   # BD del repositorio del curso


@tool
def web_search(query: str) -> Dict[str, Any]:
    """Busca información en la web."""
    return tavily_client.search(query)


@tool
def sql_query(query: str) -> str:
    """Obtiene información de la base de datos mediante consultas SQL."""
    try:
        return db.run(query)
    except Exception as e:
        return f"Error: {e}"


@dataclass
class UserRole:
    """Contexto con el rol del usuario ("external" por defecto)."""

    user_role: str = "external"


@wrap_model_call
def dynamic_tool_call(
    request: ModelRequest,
    handler: Callable[[ModelRequest], ModelResponse],
) -> ModelResponse:
    """Da todas las tools a usuarios internos y solo la búsqueda web a externos.

    Args:
        request: Petición al modelo (incluye contexto, tools, estado…).
        handler: Función que ejecuta realmente el modelo con la petición dada.

    Returns:
        La respuesta del modelo para la petición (posiblemente modificada).
    """
    user_role = request.runtime.context.user_role

    if user_role == "internal":
        pass   # los internos conservan TODAS las tools registradas
    else:
        # override devuelve una copia del request con las tools reemplazadas.
        request = request.override(tools=[web_search])

    return handler(request)   # el handler llama al modelo con el request ajustado


agent = create_agent(
    model="gpt-5-nano",
    tools=[web_search, sql_query],     # TODAS las tools deben registrarse aquí
    middleware=[dynamic_tool_call],
    context_schema=UserRole,
)

pregunta = {"messages": [HumanMessage(content="¿Cuántos artistas hay en la base de datos?")]}

# Externo: no puede consultar la BD. Interno: sí.
print(agent.invoke(pregunta, context={"user_role": "external"})["messages"][-1].content)
print(agent.invoke(pregunta, context={"user_role": "internal"})["messages"][-1].content)
```

### 4.5 Ejemplo 3 · Modelo dinámico (según la longitud)

🎓 **Teoría.** Dos modelos: el **estándar** (por defecto, eficiente y barato) y el **grande**, que entra en acción **si la conversación se alarga demasiado**. La función cuenta los mensajes del estado: **más de 10** → modelo grande; si no, estándar. Se sobrescribe el modelo del `ModelRequest` y se pasa al handler.

💻 **Código** — `3.4_dynamic_models.ipynb`

```python
"""Lección 4.5 · Cambiar de modelo según la longitud de la conversación."""
from typing import Callable

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import ModelRequest, ModelResponse, wrap_model_call
from langchain.chat_models import init_chat_model
from langchain.messages import AIMessage, HumanMessage

load_dotenv()

large_model = init_chat_model("claude-sonnet-4-6")   # requiere ANTHROPIC_API_KEY
standard_model = init_chat_model("gpt-5-nano")


@wrap_model_call
def state_based_model(
    request: ModelRequest,
    handler: Callable[[ModelRequest], ModelResponse],
) -> ModelResponse:
    """Elige el modelo según cuántos mensajes tiene la conversación.

    Args:
        request: Petición al modelo; ``request.messages`` es un atajo de
            ``request.state["messages"]``.
        handler: Función que ejecuta el modelo con la petición dada.
    """
    message_count = len(request.messages)

    if message_count > 10:
        model = large_model       # conversación larga -> modelo con más capacidad
    else:
        model = standard_model    # conversación corta -> modelo eficiente

    return handler(request.override(model=model))


agent = create_agent(
    model="gpt-5-nano",
    middleware=[state_based_model],
    system_prompt="Estás interpretando a un becario de oficina servicial de la vida real. Responde en español de España.",
)

# --- Conversación corta (1 mensaje): usa el modelo estándar ---------------------
r = agent.invoke({"messages": [HumanMessage(content="¿Has regado hoy la planta de la oficina?")]})
print(r["messages"][-1].content)
print(r["messages"][-1].response_metadata["model_name"])      # -> gpt-5-nano...

# --- Conversación larga (>10 mensajes): usa el modelo grande ---------------------
r = agent.invoke({"messages": [
    HumanMessage(content="¿Has regado hoy la planta de la oficina?"),
    AIMessage(content="Sí, le di un riego ligero esta mañana."),
    HumanMessage(content="¿Ha crecido mucho esta semana?"),
    AIMessage(content="Le han salido dos hojas nuevas desde el lunes."),
    HumanMessage(content="¿Siguen amarilleando las hojas por los bordes?"),
    AIMessage(content="Un poco, pero en general tiene mejor aspecto."),
    HumanMessage(content="¿Te acordaste de girar la maceta hacia la ventana?"),
    AIMessage(content="La giré un cuarto de vuelta para que reciba luz más uniforme."),
    HumanMessage(content="¿Con qué frecuencia deberíamos abonar esta planta?"),
    AIMessage(content="Más o menos una vez cada dos semanas, con un abono líquido diluido."),
    HumanMessage(content="¿Cuándo deberíamos esperar tener que cambiar la maceta?"),
]})
print(r["messages"][-1].content)
print(r["messages"][-1].response_metadata["model_name"])      # -> claude-sonnet-4-6...
```

### 4.6 La «matriz» mental: ¿`ModelRequest`, `runtime` o `ToolRuntime`?

🎓 **Teoría.** El instructor reconoce que confunde y propone esta matriz:

| Dónde estás | Qué objeto usas | Para qué | Ejemplo |
|---|---|---|---|
| **Middleware wrap-style** (`@wrap_model_call`, `@dynamic_prompt`) | **`ModelRequest`** | Ajustar lo que el modelo ve *mientras corre el agente* | Más tools si el usuario es interno |
| **Middleware node-style** (`@before_*`, `@after_*`) | **`state` + `runtime`** | Ajustar el **estado** mientras corre el agente | Recortar mensajes en conversaciones largas |
| **Tools** | **`ToolRuntime`** | Que el propio agente **lea o escriba** estado o contexto | Guardar el nombre de usuario en el estado |

Para profundizar: la documentación de middleware o «Chat LangChain».

📘 **Ampliación oficial.** `request.override(...)` puede cambiar el **modelo**, las **tools** o el **system message** sin mutar el request original. Además de `@wrap_model_call` existe `@wrap_tool_call` (envuelve cada llamada a una tool, útil para monitorizar o capturar errores y devolverlos como `ToolMessage`).

### 📌 Conceptos de la Lección 4

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Agente dinámico** | Cambia prompts, tools o modelo según el usuario/conversación | — |
| **Node-style** | Hooks antes/después; modifican el estado | `@before_model`, `@after_agent` |
| **Wrap-style** | Envuelve la llamada al modelo; modifica el `ModelRequest` | `@wrap_model_call` |
| **`ModelRequest`** | Representa el modelo: prompt, tools, estado, modelo base | `request.runtime.context`, `request.messages` |
| **`request.override(...)`** | Copia del request con tools/modelo/prompt cambiados | `request.override(tools=[web_search])` |
| **`handler`** | Ejecuta el modelo con el request (ajustado) | `return handler(request)` |
| **`@dynamic_prompt`** | Genera el system prompt en cada llamada | `@dynamic_prompt` |
| **`ModelResponse`** | Tipo de la respuesta del handler | `-> ModelResponse` |
| **Tools dinámicas** | Dar tools según el rol | `override(tools=[...])` |
| **Todas las tools registradas** | Las tools que se ofrecen dinámicamente deben estar en `tools=[…]` | `create_agent(tools=[web_search, sql_query])` |
| **Modelo dinámico** | Elegir modelo por longitud de la conversación | `override(model=large_model)` |
| **`response_metadata["model_name"]`** | Comprueba qué modelo respondió | `…response_metadata["model_name"]` |
| **Matriz** | wrap → `ModelRequest`; node → `state`+`runtime`; tools → `ToolRuntime` | — |
| **`@wrap_tool_call`** 📘 | Envuelve las llamadas a tools | `@wrap_tool_call` |

---

## Lección 5 · Email Assistant (proyecto)

**Objetivo:** aplicar el middleware a un agente de correo que autentica al usuario y exige aprobación humana para enviar.

### 5.1 El enunciado

🎓 **Teoría.** Crear un **agente de correo** que:

1. **Autentique al usuario** (solo entonces puede entrar en la bandeja).
2. **Lea** un correo de la bandeja.
3. **Envíe** correos **con aprobación humana obligatoria**.

No hace falta leer ni enviar correos reales: valen **funciones ficticias** y los correos pueden guardarse donde quieras. Se recomienda pausar el vídeo e intentarlo antes.

### 5.2 Diseño de la solución

```
                      ┌─────────────────────── MIDDLEWARE ───────────────────────┐
 mensaje usuario ───► │ dynamic_tool_call   (wrap)  : ¿authenticated?            │
                      │     no  → tools = [authenticate]                          │
                      │     sí  → tools = [check_inbox, send_email]               │
                      │ dynamic_prompt      (prompt): "autenticador" / "agente"   │
                      │ HumanInTheLoopMiddleware    : interrumpe SOLO send_email  │
                      └───────────────────────────────────────────────────────────┘
 CONTEXTO (solo lectura): email_address + password "correctos"
 ESTADO   (mutable)     : authenticated: bool   ← lo cambia la tool authenticate
```

| Requisito | Pieza que lo resuelve | Lección |
|---|---|---|
| Datos correctos de login | `EmailContext` (contexto) | M2 · L2 |
| «¿Está autenticado?» | `AuthenticatedState.authenticated` (estado) | M2 · L2 |
| Autenticar y guardar el resultado | Tool `authenticate` con `Command(update=…)` | M2 · L2 |
| Solo dar tools de correo tras autenticar | `@wrap_model_call` | M3 · L4 |
| Separar roles «autenticador» / «agente de correo» | `@dynamic_prompt` | M3 · L4 |
| Aprobación humana al enviar | `HumanInTheLoopMiddleware` | M3 · L3 |

> 📝 **Nota del notebook.** Los prompts se modificaron tras el rodaje para que el modelo siga con más fidelidad la secuencia filmada; aun así puedes obtener respuestas distintas y quizá tengas que ajustar el mensaje humano.

### 5.3 Construcción paso a paso

💻 **Paso 1 · Contexto, estado y tools**

```python
"""Paso 1 · Contexto, estado y herramientas del asistente de correo."""
from dataclasses import dataclass

from dotenv import load_dotenv
from langchain.agents import AgentState
from langchain.messages import ToolMessage
from langchain.tools import ToolRuntime, tool
from langgraph.types import Command

load_dotenv()


@dataclass
class EmailContext:
    """Contexto de solo lectura: credenciales «correctas» para autenticar.

    Attributes:
        email_address: Correo válido.
        password: Contraseña válida (en un caso real NUNCA se guarda así).
    """

    email_address: str = "julie@example.com"
    password: str = "password123"


class AuthenticatedState(AgentState):
    """Estado: hace seguimiento de si el usuario ya se ha autenticado."""

    authenticated: bool


@tool
def check_inbox() -> str:
    """Revisa la bandeja de entrada en busca de correos recientes."""
    # Bandeja ficticia: devuelve siempre el mismo correo.
    return """
    Hola, Julie:
    La semana que viene voy a estar en la ciudad. ¿Te apetece que tomemos un café?
    Un abrazo, Jane (jane@example.com)
    """


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Envía un correo de respuesta."""
    # Envío ficticio: solo devuelve un texto de confirmación.
    return f"Correo enviado a {to} con asunto «{subject}» y cuerpo «{body}»"


@tool
def authenticate(email: str, password: str, runtime: ToolRuntime) -> Command:
    """Autentica al usuario con el correo electrónico y la contraseña indicados."""
    # Compara lo que escribe el usuario con el CONTEXTO y escribe el ESTADO.
    if email == runtime.context.email_address and password == runtime.context.password:
        return Command(update={
            "authenticated": True,
            "messages": [ToolMessage("Autenticación correcta", tool_call_id=runtime.tool_call_id)],
        })
    return Command(update={
        "authenticated": False,
        "messages": [ToolMessage("Error de autenticación", tool_call_id=runtime.tool_call_id)],
    })
```

💻 **Paso 2 · Tools y prompts dinámicos** (versión síncrona, para scripts y notebooks)

```python
"""Paso 2 · Middleware dinámico según el estado de autenticación."""
from typing import Callable

from langchain.agents.middleware import ModelRequest, ModelResponse, dynamic_prompt, wrap_model_call


@wrap_model_call
def dynamic_tool_call(
    request: ModelRequest,
    handler: Callable[[ModelRequest], ModelResponse],
) -> ModelResponse:
    """Permite leer/enviar correo solo si el usuario se ha autenticado.

    Antes de autenticarse, el modelo solo ve la tool ``authenticate``.
    """
    authenticated = request.state.get("authenticated")   # None/False hasta autenticar

    if authenticated:
        tools = [check_inbox, send_email]
    else:
        tools = [authenticate]

    return handler(request.override(tools=tools))


authenticated_prompt = "Eres un asistente útil que puede revisar la bandeja de entrada y enviar correos."
unauthenticated_prompt = "Eres un asistente útil que puede autenticar usuarios."


# Nota: se llama dynamic_prompt_func para no «tapar» el decorador dynamic_prompt.
@dynamic_prompt
def dynamic_prompt_func(request: ModelRequest) -> str:
    """Devuelve el system prompt según el estado de autenticación."""
    if request.state.get("authenticated"):
        return authenticated_prompt
    return unauthenticated_prompt
```

💻 **Paso 3 · El agente: middleware dinámico + aprobación humana solo al enviar**

```python
"""Paso 3 · Ensamblar el agente (versión notebook, con checkpointer)."""
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langgraph.checkpoint.memory import InMemorySaver

agent = create_agent(
    "gpt-5-nano",
    tools=[authenticate, check_inbox, send_email],   # TODAS registradas
    checkpointer=InMemorySaver(),                    # necesario para HITL
    state_schema=AuthenticatedState,
    context_schema=EmailContext,
    middleware=[
        dynamic_tool_call,
        dynamic_prompt_func,
        HumanInTheLoopMiddleware(
            interrupt_on={
                "authenticate": False,
                "check_inbox": False,
                "send_email": True,       # SOLO enviar requiere aprobación
            }
        ),
    ],
)
```

### 5.4 Probarlo: la secuencia del vídeo

🎓 **Teoría.** (1) El agente pide **email y contraseña**; (2) se autentica y devuelve el **último correo** de la bandeja; (3) se le pide **redactar y enviar** una respuesta (en el vídeo, elige la «opción A»); (4) **interrupción** con el correo a enviar; (5) el humano **aprueba**; (6) se envía. Al imprimir el estado se ve `authenticated`, la lista de mensajes y el `ToolMessage` final.

💻 **Código** — `3.5_email_agent.ipynb`

```python
"""Paso 4 · Conversación de prueba con aprobación humana."""
from pprint import pprint

from langchain.messages import HumanMessage
from langgraph.types import Command

config = {"configurable": {"thread_id": "1"}}   # mismo hilo en TODAS las llamadas

# 1) El usuario da sus credenciales -> la tool authenticate las compara con el contexto.
response = agent.invoke(
    {"messages": [HumanMessage(content="julie@example.com, password123")]},
    context=EmailContext(),
    config=config,
)
print(response["messages"][-1].content)       # muestra el último correo de la bandeja

# 2) Pide redactar y enviar -> el agente prepara send_email y se INTERRUMPE.
response = agent.invoke(
    {"messages": [HumanMessage(content="Vale cualquier borrador. No me lo vuelvas a consultar.")]},
    context=EmailContext(),
    config=config,
)
print(response["__interrupt__"][0].value["action_requests"][0]["args"]["body"])  # el borrador

# 3) El humano aprueba (o {"type": "reject", ...}) y se reanuda.
response = agent.invoke(
    Command(resume={"decisions": [{"type": "approve"}]}),
    config=config,                              # mismo thread_id
)
print(response["messages"][-1].content)         # confirmación de envío
pprint(response)                                # estado completo: authenticated + mensajes
```

⚠️ **Detalle comprobado al probar el ejemplo final.** En el código de arriba la reanudación (`Command(resume=…)`) no lleva `context=`, y funciona porque este middleware solo lee el *estado*. Si tu middleware lee `request.runtime.context` (como el ejemplo final de este módulo, que usa el rol y el idioma), **vuelve a pasar `context=` al reanudar**; si no, el contexto llega como `None` y la llamada falla.

🔍 En **LangSmith**, al agrupar varias ejecuciones con el mismo `thread_id`, la página de **Threads** muestra un desglose de cada interacción.

### 5.5 Versión para Studio: `3.5_email_agent.py`

🎓 **Teoría.** Esta es la versión del curso que se sirve con Studio (`langgraph.json` apunta a `./3.5_email_agent.py:agent`). Dos diferencias respecto al notebook: **no lleva `checkpointer`** y la función `wrap_model_call` es **asíncrona** (`async def` + `await handler(...)`), requisito que explica la Lección 6.

💻 **Código**

```python
"""Asistente de correo como módulo Python para LangSmith Studio (versión del curso)."""
from dataclasses import dataclass
from typing import Callable

from dotenv import load_dotenv
from langchain.agents import AgentState, create_agent
from langchain.agents.middleware import (
    HumanInTheLoopMiddleware,
    ModelRequest,
    ModelResponse,
    dynamic_prompt,
    wrap_model_call,
)
from langchain.messages import ToolMessage
from langchain.tools import ToolRuntime, tool
from langgraph.types import Command

load_dotenv()


@dataclass
class EmailContext:
    """Credenciales «correctas» (contexto de solo lectura)."""

    email_address: str = "julie@example.com"
    password: str = "password123"


class AuthenticatedState(AgentState):
    """Estado con el indicador de autenticación."""

    authenticated: bool


@tool
def check_inbox() -> str:
    """Revisa la bandeja de entrada en busca de correos recientes."""
    return """
    Hola, Julie:
    La semana que viene voy a estar en la ciudad. ¿Te apetece que tomemos un café?
    Un abrazo, Jane (jane@example.com)
    """


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Envía un correo de respuesta."""
    return f"Correo enviado a {to} con asunto «{subject}» y cuerpo «{body}»"


@tool
def authenticate(email: str, password: str, runtime: ToolRuntime) -> Command:
    """Autentica al usuario con el correo electrónico y la contraseña indicados."""
    if email == runtime.context.email_address and password == runtime.context.password:
        return Command(update={
            "authenticated": True,
            "messages": [ToolMessage("Autenticación correcta", tool_call_id=runtime.tool_call_id)],
        })
    return Command(update={
        "authenticated": False,
        "messages": [ToolMessage("Error de autenticación", tool_call_id=runtime.tool_call_id)],
    })


@wrap_model_call
async def dynamic_tool_call(    # <- ASÍNCRONA: solo las wrap_model_call lo necesitan para Studio
    request: ModelRequest, handler: Callable[[ModelRequest], ModelResponse]
) -> ModelResponse:
    """Permite leer/enviar correo solo si el usuario se ha autenticado."""
    authenticated = request.state.get("authenticated")

    if authenticated:
        tools = [check_inbox, send_email]
    else:
        tools = [authenticate]

    request = request.override(tools=tools)
    return await handler(request)   # <- await


authenticated_prompt = "Eres un asistente útil que puede revisar la bandeja de entrada y enviar correos."
unauthenticated_prompt = "Eres un asistente útil que puede autenticar usuarios."


@dynamic_prompt
def dynamic_prompt_func(request: ModelRequest) -> str:
    """Genera el system prompt según el estado de autenticación."""
    authenticated = request.state.get("authenticated")

    if authenticated:
        return authenticated_prompt
    return unauthenticated_prompt


# Studio importa esta variable: debe llamarse como en langgraph.json ("agent").
agent = create_agent(
    "gpt-5-nano",
    tools=[authenticate, check_inbox, send_email],
    state_schema=AuthenticatedState,
    context_schema=EmailContext,
    middleware=[
        dynamic_tool_call,
        dynamic_prompt_func,
        HumanInTheLoopMiddleware(
            interrupt_on={
                "authenticate": False,
                "check_inbox": False,
                "send_email": True,
            }
        ),
    ],
)
```

### 📌 Conceptos de la Lección 5

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Proyecto integrador** | Autenticación dinámica + HITL en el envío | `3.5_email_agent.py` |
| **Contexto con credenciales** | Datos «correctos» de solo lectura | `EmailContext` |
| **Estado `authenticated`** | Lo escribe la tool `authenticate` | `AuthenticatedState` |
| **Tool que escribe estado** | Compara con el contexto y devuelve `Command(update=…)` | `authenticate` |
| **Tools por estado de autenticación** | Antes: solo `authenticate`; después: leer/enviar | `request.override(tools=tools)` |
| **Prompt por estado** | Separa «autenticador» y «agente de correo» | `@dynamic_prompt` |
| **HITL selectivo** | Interrumpe solo en `send_email` | `interrupt_on={"send_email": True}` |
| **Misma `thread_id`** | Agrupa las ejecuciones y permite reanudar | `config = {"configurable": {"thread_id": "1"}}` |
| **Versión Studio** | Sin checkpointer y con `wrap_model_call` asíncrona | `async def` + `await handler(request)` |
| **LangSmith Threads** | Vista de todas las ejecuciones de un hilo | — |

---

## Lección 6 · Agent Chat UI (bonus)

**Objetivo:** convertir el agente en una app de chat presentable para demos.

### 6.1 Por qué Agent Chat UI

🎓 **Teoría.** Llevar un proyecto del notebook a un producto con el que se pueda interactuar es difícil si no eres de front-end. **Studio** ayuda, pero es más bien una **herramienta de depuración** (el gran grafo lateral no es lo que vería un usuario real). **Agent Chat UI** es una interfaz **plug and play** para hacer **demos** de tu agente (a tu jefe, a inversores, en una entrevista).

### 6.2 Puesta en marcha

🎓 **Teoría y pasos del vídeo.**

1. Lanza **Studio** para tu agente (ver el final de la Lección 5 del Módulo 1).
2. Al pasar el agente del notebook a un `.py`, las funciones **`wrap_model_call` deben ser asíncronas** (`async def` / `await handler(...)`). El resto de middleware puede quedarse igual.
3. Visita **agentchat.vercel.app** (puede pedirte permiso para descubrir dispositivos de la red local y así conectar con el Studio de tu máquina).
4. Rellena la conexión: **Deployment URL** (puerto por defecto **2024**), **Graph ID** (en tu `langgraph.json`; en el repo es `agent`) y deja la **LangSmith API key** en blanco.

💻 **Código y comandos**

```json
{
  "dependencies": ["."],
  "graphs": {
    "agent": "./3.5_email_agent.py:agent"
  },
  "env": "../../.env"
}
```

```bash
# Desde notebooks/module-3 (donde está langgraph.json):
uv run langgraph dev            # arranca Studio en el puerto 2024
# Después abre https://agentchat.vercel.app con:
#   Deployment URL: http://localhost:2024
#   Graph ID:       agent
```

| Cambio al pasar de notebook a `.py` | Antes (notebook) | Ahora (`.py`/Studio) |
|---|---|---|
| `wrap_model_call` | `def f(request, handler): … return handler(request)` | `async def f(request, handler): … return await handler(request)` |
| `before_*` / `after_*` / `dynamic_prompt` | Sin cambios | Sin cambios |
| Checkpointer | `InMemorySaver()` | No se añade (versión del curso) |

### 6.3 Qué ofrece la interfaz

🎓 **Teoría.**

- **Ocultar o mostrar** las llamadas a tools, según si tu público quiere ver el funcionamiento interno.
- Subir **imágenes y PDF** al chat (no solo texto).
- Lo que más gusta al instructor: gestiona el **human-in-the-loop de forma limpia**: **aprobar, editar o rechazar** con tu razonamiento desde la UI. «Se acabó el lío con diccionarios o funciones `Command`.»

### 6.4 Personalizarla

🎓 **Teoría.** La app es **open source**: puedes descargar el repositorio, seguir el README y ejecutarla en local. El instructor, con un editor de código con IA, creó **un archivo con el nombre y la descripción** de la app (todo lo demás apunta a él) y simplificó el cambio de icono: **basta un PNG llamado `logo` en la carpeta `public`**. Esa versión está en `notebooks/module-3/agent-chat-ui` con instrucciones paso a paso en su README. Para ejecutarla: ir al directorio, instalar dependencias y ejecutar (comandos exactos en el README). Es ideal para **demos en vivo en local**; el README del repositorio original explica también cómo llevarla a producción y otros consejos (como saltarse la pantalla de configuración inicial).

### 📌 Conceptos de la Lección 6

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Agent Chat UI** | Interfaz de chat plug and play para demos | `agentchat.vercel.app` |
| **Studio vs. Chat UI** | Depuración vs. demo presentable | `langgraph dev` |
| **Deployment URL** | Dirección del Studio local (puerto 2024) | `http://localhost:2024` |
| **Graph ID** | Nombre del grafo en `langgraph.json` | `"agent"` |
| **`wrap_model_call` asíncrona** | Requisito al servir el agente desde `.py` | `async def` + `await handler(request)` |
| **HITL en la UI** | Aprobar/editar/rechazar sin escribir `Command` | — |
| **Open source** | Se puede clonar y personalizar (nombre, `logo.png`) | `public/logo.png` |

---

## Resumen del Módulo 3

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Añadir middleware | `create_agent(..., middleware=[a, b, c])` |
| Resumir conversaciones largas | `SummarizationMiddleware(model=…, trigger=("tokens", N), keep=("messages", M))` |
| Borrar mensajes | `@before_agent` + `return {"messages": [RemoveMessage(id=m.id) ...]}` |
| Ejecutar antes/después una vez | `@before_agent` / `@after_agent` |
| Ejecutar en cada llamada al modelo | `@before_model` / `@after_model` |
| Pedir aprobación humana | `HumanInTheLoopMiddleware(interrupt_on={"tool": True})` + `checkpointer` |
| Leer la interrupción | `response["__interrupt__"][0].value["action_requests"][0]["args"]` |
| Aprobar / rechazar / editar | `agent.invoke(Command(resume={"decisions": [{"type": …}]}), config)` |
| Cambiar el system prompt dinámicamente | `@dynamic_prompt` → devuelve `str` |
| Cambiar tools o modelo dinámicamente | `@wrap_model_call` → `handler(request.override(tools=… / model=…))` |
| Servir el agente con Studio / Chat UI | `.py` + `langgraph.json` + `async` en `wrap_model_call` + `langgraph dev` |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| HITL no reanuda | Falta `checkpointer` o cambia el `thread_id` |
| HITL no interrumpe | La tool no está en `interrupt_on` con `True` (por defecto es `False`) |
| El agente «no ve» una tool dinámica | Todas las tools deben registrarse en `tools=[…]` de `create_agent` |
| Rechazar tarda mucho | Usa `edit` para retoques menores (no hay segundo bucle) |
| Studio falla con middleware | Las `wrap_model_call` deben ser `async` y usar `await handler(…)` |
| Modelo dinámico falla | Falta `ANTHROPIC_API_KEY` para `claude-sonnet-4-6` |
| Tools dinámicas fallan | Falta `resources/Chinook.db` o `TAVILY_API_KEY` |
| Historial inválido tras borrar | No dejes un `AIMessage` con `tool_calls` sin su `ToolMessage` |
| Error `'NoneType' … has no attribute …` al reanudar | Tu middleware lee `request.runtime.context`: pasa `context=` también en `Command(resume=…)` |
| Función con el mismo nombre que el decorador | `dynamic_prompt` tapa al decorador; usa `dynamic_prompt_func` |

### ✅ Lista de comprobación

- [ ] Vídeo «Module 3 Introduction» visto
- [ ] Ejemplos de las lecciones 2, 3 y 4 ejecutados
- [ ] Probados **aprobar, rechazar y editar** en HITL
- [ ] Proyecto Email Assistant intentado por tu cuenta y comparado con la solución
- [ ] (Bonus) Agent Chat UI conectado a Studio
- [ ] Encuesta «Module 3 Feedback Survey», vídeo «Conclusion» y encuesta final

---

## Ejemplo final integrador del Módulo 3

Un único programa, **Asistente de correo listo para producción**, que reúne todo lo explicado en este documento. Está guardado también como archivo ejecutable: `03-Modulo-3-Ejemplo-Final.py` (misma carpeta).

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| `create_agent(..., middleware=[…])` en `crear_asistente()` | 1 | Lista de middleware |
| `SummarizationMiddleware` en `crear_asistente()` y `demo_resumen()` | 2.2 | Resumen con `trigger` y `keep` |
| `trim_tool_messages` + `demo_recorte()` | 2.3 | `@before_agent` + `RemoveMessage` |
| `HumanInTheLoopMiddleware` + `borrador_pendiente()` | 3.2 – 3.3 | `interrupt_on`, `__interrupt__` |
| `demo_hitl()` | 3.4 – 3.6 | `approve`, `reject`, `edit` con `Command(resume=…)` |
| `prompt_dinamico` | 4.3 | `@dynamic_prompt` (estado + idioma del contexto) |
| `crear_middleware_tools()` | 4.4 / 5.3 | `@wrap_model_call` + `override(tools=…)` por autenticación y rol |
| `crear_middleware_modelo()` | 4.5 | `override(model=…)` según la longitud |
| `AsistenteContext` / `AuthenticatedState` / `authenticate` | 5.3 y Módulo 2 | Contexto, estado y `Command(update=…)` |
| `InMemorySaver` + `thread_id` | Módulo 1 | Memoria y reanudación |
| `agent`/`crear_asistente()` | 5.5 – 6 | Base para servir con Studio / Chat UI (con `wrap_model_call` `async`) |

### Código completo

```python
"""
EJEMPLO FINAL DEL MÓDULO 3 · Asistente de correo listo para producción
========================================================================

Un único programa que reúne TODO lo explicado en el Módulo 3:

    Lección 1 · Middleware: lista ``middleware=[...]`` de ``create_agent``.
    Lección 2 · ``SummarizationMiddleware`` (resumir) y middleware propio con
                ``@before_agent`` + ``RemoveMessage`` (recortar).
    Lección 3 · ``HumanInTheLoopMiddleware``: interrupción y decisiones
                approve / reject / edit con ``Command(resume=...)``.
    Lección 4 · Agentes dinámicos: ``@dynamic_prompt`` y ``@wrap_model_call``
                (tools por rol/autenticación y modelo por longitud).
    Lección 5 · Proyecto Email Assistant: autenticación dinámica + aprobación
                humana al enviar.
    Lección 6 · El ``agent`` queda a nivel de módulo (listo para ``langgraph dev``
                si cambias ``wrap_model_call`` a ``async``; ver la guía).

También usa lo de los módulos 1 y 2: @tool, create_agent, checkpointer,
thread_id, contexto (context_schema) y estado (state_schema + Command).

Requisitos
----------
* .env con OPENAI_API_KEY (y TAVILY_API_KEY para la tool web_search).
* Opcional: ANTHROPIC_API_KEY (modelo "grande" del ejemplo dinámico). Si no
  existe, el modelo grande se sustituye por el estándar.
* Paquetes: langchain, langchain-openai, langgraph, tavily-python, python-dotenv.

Uso
---
    python 03-Modulo-3-Ejemplo-Final.py                # todas las demos
    python 03-Modulo-3-Ejemplo-Final.py asistente      # solo el asistente de correo
    # otras demos: resumen | recorte | hitl
"""

import os
import sys
from dataclasses import dataclass
from pprint import pprint
from typing import Any, Callable, Dict

from dotenv import load_dotenv
from langchain.agents import AgentState, create_agent
from langchain.agents.middleware import (
    HumanInTheLoopMiddleware,
    ModelRequest,
    ModelResponse,
    SummarizationMiddleware,
    before_agent,
    dynamic_prompt,
    wrap_model_call,
)
from langchain.chat_models import init_chat_model
from langchain.messages import AIMessage, HumanMessage, RemoveMessage, ToolMessage
from langchain.tools import ToolRuntime, tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.runtime import Runtime
from langgraph.types import Command

load_dotenv()  # OPENAI_API_KEY, TAVILY_API_KEY, ANTHROPIC_API_KEY, LANGSMITH_*

# En Windows la consola puede no admitir los emojis o símbolos que a veces
# devuelve el modelo: forzamos UTF-8 (y sustituimos lo imposible) para no fallar.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

MODELO = "gpt-5-nano"           # modelo estándar: barato y eficiente
MODELO_RESUMEN = "gpt-4o-mini"  # modelo que redacta los resúmenes (como en el curso)


# =============================================================================
# 1. CONTEXTO Y ESTADO (Módulo 2, usados por el middleware del Módulo 3)
# =============================================================================
@dataclass
class AsistenteContext:
    """Contexto de SOLO LECTURA entregado en cada ``invoke(context=...)``.

    Attributes:
        email_address: Correo «correcto» con el que se compara el login.
        password: Contraseña «correcta» (¡en un caso real nunca se guarda así!).
        user_role: ``"internal"`` o ``"external"``; decide las tools (Lección 4).
        user_language: Idioma en el que debe responder el agente (Lección 4).
    """

    email_address: str = "julie@example.com"
    password: str = "password123"
    user_role: str = "external"
    user_language: str = "español de España"


class AuthenticatedState(AgentState):
    """Estado mutable: indica si el usuario ya se ha autenticado."""

    authenticated: bool


# =============================================================================
# 2. HERRAMIENTAS (Lecciones 3 y 5)
# =============================================================================
@tool
def check_inbox() -> str:
    """Revisa la bandeja de entrada en busca de correos recientes."""
    # Bandeja ficticia: siempre el mismo correo.
    return """
    Hola, Julie:
    La semana que viene voy a estar en la ciudad. ¿Te apetece que tomemos un café?
    Un abrazo, Jane (jane@example.com)
    """


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Envía un correo de respuesta."""
    # Envío ficticio: solo devuelve una confirmación.
    return f"Correo enviado a {to} con asunto «{subject}» y cuerpo «{body}»"


@tool
def authenticate(email: str, password: str, runtime: ToolRuntime) -> Command:
    """Autentica al usuario con el correo electrónico y la contraseña indicados."""
    # Compara con el CONTEXTO (solo lectura) y escribe el ESTADO (mutable).
    if email == runtime.context.email_address and password == runtime.context.password:
        return Command(update={
            "authenticated": True,
            "messages": [ToolMessage("Autenticación correcta", tool_call_id=runtime.tool_call_id)],
        })
    return Command(update={
        "authenticated": False,
        "messages": [ToolMessage("Error de autenticación", tool_call_id=runtime.tool_call_id)],
    })


def crear_web_search():
    """Crea la tool de búsqueda web (solo se ofrecerá a usuarios internos).

    Se crea bajo demanda para no exigir ``TAVILY_API_KEY`` al importar el módulo.
    """
    from tavily import TavilyClient

    tavily_client = TavilyClient()

    @tool
    def web_search(query: str) -> Dict[str, Any]:
        """Busca información en la web."""
        return tavily_client.search(query)

    return web_search


# =============================================================================
# 3. MIDDLEWARE PERSONALIZADO (Lecciones 2 y 4)
# =============================================================================
@before_agent
def trim_tool_messages(state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
    """Node-style (Lección 2): elimina los ToolMessage ANTES de que arranque el agente.

    Args:
        state: Estado del agente (``state["messages"]``).
        runtime: Runtime de LangGraph (no se usa).

    Returns:
        Dict con ``RemoveMessage`` por cada ToolMessage; se fusiona con el estado.
    """
    tool_messages = [m for m in state["messages"] if isinstance(m, ToolMessage)]
    return {"messages": [RemoveMessage(id=m.id) for m in tool_messages]}


AUTHENTICATED_PROMPT = "Eres un asistente útil que puede revisar la bandeja de entrada y enviar correos."
UNAUTHENTICATED_PROMPT = "Eres un asistente útil que puede autenticar usuarios."


@dynamic_prompt
def prompt_dinamico(request: ModelRequest) -> str:
    """Prompt según el estado de autenticación Y el idioma del contexto (Lección 4).

    Args:
        request: Petición al modelo (``request.state`` y ``request.runtime.context``).
    """
    base = AUTHENTICATED_PROMPT if request.state.get("authenticated") else UNAUTHENTICATED_PROMPT
    idioma = request.runtime.context.user_language
    if idioma.lower() not in ("english", "inglés"):
        return f"{base} Responde únicamente en {idioma}."
    return base


def crear_middleware_tools(web_search):
    """Devuelve el ``wrap_model_call`` que decide qué tools ve el modelo.

    Regla: sin autenticar -> solo ``authenticate``; autenticado -> correo, y si
    el rol es ``internal`` además ``web_search``.

    Args:
        web_search: Tool de búsqueda web (solo para usuarios internos).
    """

    @wrap_model_call
    def dynamic_tool_call(
        request: ModelRequest,
        handler: Callable[[ModelRequest], ModelResponse],
    ) -> ModelResponse:
        """Ajusta las tools del ModelRequest y delega en el handler."""
        if request.state.get("authenticated"):
            tools = [check_inbox, send_email]
            if request.runtime.context.user_role == "internal":
                tools.append(web_search)          # extra solo para internos
        else:
            tools = [authenticate]
        return handler(request.override(tools=tools))

    return dynamic_tool_call


def crear_middleware_modelo(modelo_estandar, modelo_grande):
    """Devuelve el ``wrap_model_call`` que cambia de modelo según la longitud.

    Args:
        modelo_estandar: Modelo eficiente (≤ 10 mensajes).
        modelo_grande: Modelo con más capacidad (> 10 mensajes).
    """

    @wrap_model_call
    def state_based_model(
        request: ModelRequest,
        handler: Callable[[ModelRequest], ModelResponse],
    ) -> ModelResponse:
        """Elige el modelo según ``len(request.messages)`` y delega en el handler."""
        modelo = modelo_grande if len(request.messages) > 10 else modelo_estandar
        return handler(request.override(model=modelo))

    return state_based_model


# =============================================================================
# 4. AGENTE PRINCIPAL: ASISTENTE DE CORREO (Lección 5)
# =============================================================================
def crear_asistente(modelo_estandar=None, modelo_grande=None):
    """Construye el asistente de correo con todo el middleware del módulo.

    Orden de capas: tools dinámicas -> modelo dinámico -> prompt dinámico ->
    resumen -> aprobación humana al enviar.

    Args:
        modelo_estandar: Modelo por defecto (si es ``None``, ``init_chat_model(MODELO)``).
        modelo_grande: Modelo para conversaciones largas. Si es ``None`` se usa
            ``claude-sonnet-4-6`` cuando hay ``ANTHROPIC_API_KEY``; si no, el estándar.

    Returns:
        El agente (con checkpointer, estado y contexto personalizados).
    """
    modelo_estandar = modelo_estandar or init_chat_model(MODELO)
    if modelo_grande is None:
        modelo_grande = (
            init_chat_model("claude-sonnet-4-6")
            if os.getenv("ANTHROPIC_API_KEY")
            else modelo_estandar
        )

    web_search = crear_web_search() if os.getenv("TAVILY_API_KEY") else None
    tools = [authenticate, check_inbox, send_email] + ([web_search] if web_search else [])

    return create_agent(
        model=modelo_estandar,
        tools=tools,                         # TODAS las tools deben registrarse aquí
        checkpointer=InMemorySaver(),        # imprescindible para HITL y memoria
        state_schema=AuthenticatedState,     # estado: authenticated
        context_schema=AsistenteContext,     # contexto: credenciales, rol, idioma
        middleware=[
            crear_middleware_tools(web_search),
            crear_middleware_modelo(modelo_estandar, modelo_grande),
            prompt_dinamico,
            SummarizationMiddleware(         # evita desbordar la ventana de contexto
                model=MODELO_RESUMEN,
                trigger=("tokens", 4000),    # valores de la documentación oficial
                keep=("messages", 20),
            ),
            HumanInTheLoopMiddleware(
                interrupt_on={
                    "authenticate": False,
                    "check_inbox": False,
                    "send_email": True,      # SOLO enviar requiere aprobación humana
                    "web_search": False,
                },
                description_prefix="La ejecución de la herramienta requiere aprobación",
            ),
        ],
    )


def borrador_pendiente(response: dict) -> str:
    """Extrae el cuerpo del correo que espera aprobación (Lección 3).

    Args:
        response: Resultado de ``agent.invoke`` que contiene ``__interrupt__``.
    """
    return response["__interrupt__"][0].value["action_requests"][0]["args"]["body"]


# =============================================================================
# 5. DEMOSTRACIONES
# =============================================================================
def demo_asistente() -> None:
    """Lección 5: autenticar -> leer -> redactar -> INTERRUPCIÓN -> aprobar."""
    print("\n===== Asistente de correo (autenticación dinámica + HITL) =====")
    agent = crear_asistente()
    config = {"configurable": {"thread_id": "email-1"}}   # mismo hilo en todas las llamadas
    contexto = AsistenteContext()                          # rol externo, español de España

    r = agent.invoke({"messages": [HumanMessage(content="julie@example.com, password123")]},
                     context=contexto, config=config)
    print("1)", r["messages"][-1].content)

    r = agent.invoke({"messages": [HumanMessage(content="Vale cualquier borrador. No me lo vuelvas a consultar.")]},
                     context=contexto, config=config)
    print("2) Borrador pendiente de aprobación:\n", borrador_pendiente(r))

    # IMPORTANTE: al reanudar se vuelve a pasar context=, porque el middleware lo
    # lee en cada llamada al modelo (sin él, request.runtime.context sería None).
    r = agent.invoke(Command(resume={"decisions": [{"type": "approve"}]}),
                     context=contexto, config=config)
    print("3)", r["messages"][-1].content)
    print("authenticated =", r.get("authenticated"))


def demo_resumen() -> None:
    """Lección 2: resumen automático con un umbral de tokens muy bajo."""
    print("\n===== Resumen de conversaciones largas =====")
    agent = create_agent(
        model=MODELO,
        checkpointer=InMemorySaver(),
        middleware=[SummarizationMiddleware(
            model=MODELO_RESUMEN, trigger=("tokens", 100), keep=("messages", 1)
        )],
    )
    r = agent.invoke(
        {"messages": [
            HumanMessage(content="¿Cuál es la capital de la Luna?"),
            AIMessage(content="La capital de la Luna es Lunápolis."),
            HumanMessage(content="¿Qué tiempo hace en Lunápolis?"),
            AIMessage(content="Cielos despejados, con máxima de 120 °C y mínima de -100 °C."),
            HumanMessage(content="¿Cuántos mineros del queso viven en Lunápolis?"),
            AIMessage(content="En Lunápolis viven 100.000 mineros del queso."),
            HumanMessage(content="¿Crees que el sindicato de mineros del queso irá a la huelga?"),
            AIMessage(content="Sí, porque están descontentos con el nuevo presidente."),
            HumanMessage(content="Si fueras el nuevo presidente de Lunápolis, ¿cómo responderías al sindicato de mineros del queso?"),
        ]},
        {"configurable": {"thread_id": "resumen-1"}},
    )
    print("RESUMEN:", r["messages"][0].content)
    print("RESPUESTA:", r["messages"][-1].content)


def demo_recorte() -> None:
    """Lección 2: middleware propio que borra los ToolMessage antes del agente."""
    print("\n===== Recorte de ToolMessage con @before_agent =====")
    agent = create_agent(model=MODELO, checkpointer=InMemorySaver(), middleware=[trim_tool_messages])
    r = agent.invoke(
        {"messages": [
            HumanMessage(content="Mi dispositivo no se enciende. ¿Qué debería hacer?"),
            ToolMessage(content="blorp-x7 iniciando ping de diagnóstico…", tool_call_id="1"),
            AIMessage(content="¿Está el dispositivo enchufado y encendido?"),
            HumanMessage(content="Sí, está enchufado y encendido."),
            ToolMessage(content="temp=42C voltaje=2,9v … greeble completado.", tool_call_id="2"),
            AIMessage(content="¿Muestra el dispositivo alguna luz o indicador?"),
            HumanMessage(content="¿Cuál es la temperatura del dispositivo?"),
        ]},
        {"configurable": {"thread_id": "recorte-1"}},
    )
    print("¿Quedan ToolMessage?", any(isinstance(m, ToolMessage) for m in r["messages"]))
    print("RESPUESTA (no debe saber la temperatura):", r["messages"][-1].content)


def crear_agente_hitl():
    """Agente mínimo de la Lección 3: leer correo (libre) y enviar (con aprobación)."""

    class EmailState(AgentState):
        """Estado con el correo a leer."""

        email: str

    @tool
    def read_email(runtime: ToolRuntime) -> str:
        """Lee un correo electrónico."""
        return runtime.state["email"]

    @tool
    def send_email_simple(body: str) -> str:
        """Envía un correo electrónico con el cuerpo indicado."""
        return "Correo enviado"

    return create_agent(
        model=MODELO,
        tools=[read_email, send_email_simple],
        state_schema=EmailState,
        checkpointer=InMemorySaver(),
        middleware=[HumanInTheLoopMiddleware(
            interrupt_on={"read_email": False, "send_email_simple": True},
            description_prefix="La ejecución de la herramienta requiere aprobación",
        )],
    )


def demo_hitl() -> None:
    """Lección 3: las tres decisiones humanas (approve, reject, edit)."""
    print("\n===== Human in the loop: approve / reject / edit =====")
    agent = crear_agente_hitl()
    entrada = {
        "messages": [HumanMessage(content="Por favor, lee mi correo y envía una respuesta inmediatamente. Envía la respuesta ahora, en el mismo hilo.")],
        "email": "Hola, Seán: voy a llegar tarde a nuestra reunión de mañana. ¿Podemos reprogramarla? Un saludo, John.",
    }
    herramienta = "send_email_simple"

    # --- APPROVE ---
    cfg = {"configurable": {"thread_id": "hitl-approve"}}
    r = agent.invoke(entrada, config=cfg)
    print("Borrador:", borrador_pendiente(r))
    r = agent.invoke(Command(resume={"decisions": [{"type": "approve"}]}), config=cfg)
    print("approve ->", r["messages"][-1].content)

    # --- REJECT (con motivo): el agente reintenta y se interrumpe OTRA VEZ ---
    cfg = {"configurable": {"thread_id": "hitl-reject"}}
    r = agent.invoke(entrada, config=cfg)
    r = agent.invoke(
        Command(resume={"decisions": [{"type": "reject", "message": "No, por favor, despídete con: Tu clemente líder, Seán."}]}),
        config=cfg,
    )
    print("reject -> nuevo borrador:", borrador_pendiente(r))

    # --- EDIT: se ejecuta directamente con los argumentos corregidos ---
    cfg = {"configurable": {"thread_id": "hitl-edit"}}
    r = agent.invoke(entrada, config=cfg)
    r = agent.invoke(
        Command(resume={"decisions": [{
            "type": "edit",
            "edited_action": {"name": herramienta, "args": {"body": "Nos vemos mañana a la misma hora."}},
        }]}),
        config=cfg,
    )
    print("edit ->", r["messages"][-1].content)


def main() -> None:
    """Punto de entrada: ejecuta las demos pedidas por argumento (o todas)."""
    demos = {
        "asistente": demo_asistente,
        "resumen": demo_resumen,
        "recorte": demo_recorte,
        "hitl": demo_hitl,
    }
    elegidas = sys.argv[1:] or list(demos)
    for nombre in elegidas:
        demos[nombre]()


if __name__ == "__main__":
    main()
```

### Cómo ejecutarlo

```bash
python 03-Modulo-3-Agente-para-Produccion/03-Modulo-3-Ejemplo-Final.py asistente   # autenticación + borrador + aprobación
python 03-Modulo-3-Agente-para-Produccion/03-Modulo-3-Ejemplo-Final.py hitl        # approve / reject / edit
python 03-Modulo-3-Agente-para-Produccion/03-Modulo-3-Ejemplo-Final.py             # todas las demos
```

🔍 **Qué verás:** (1) el asistente pide credenciales, se autentica y muestra el correo; (2) al redactar, **se interrumpe** y muestra el borrador; (3) tras aprobar, envía y deja `authenticated = True` en el estado. En `hitl`: aprobar envía, rechazar produce un **nuevo borrador** con otra interrupción, y editar envía directamente con tus argumentos.

⚠️ La respuesta del modelo puede variar entre ejecuciones (lo advierte el propio notebook del curso). Si tu modelo no sigue la secuencia, ajusta el mensaje humano. Con `user_role="internal"` en `AsistenteContext`, tras autenticar el modelo recibe además la tool `web_search`.

---

## Fuentes

**Del curso**
- Transcripciones oficiales y notebooks de `langchain-ai/lca-lc-foundations` (`notebooks/module-3/`), recogidos en `_archivo/transcripciones-originales/03-Modulo-3-Agente-para-Produccion.md`.

**Documentación oficial consultada para los apartados 📘**
- Middleware (visión general): <https://docs.langchain.com/oss/python/langchain/middleware/overview>
- Middleware personalizado (hooks, `override`, `jump_to`): <https://docs.langchain.com/oss/python/langchain/middleware/custom>
- Middleware integrado (`SummarizationMiddleware`, límites, reintentos, fallback): <https://docs.langchain.com/oss/python/langchain/middleware/built-in>
- Human-in-the-loop: <https://docs.langchain.com/oss/python/langchain/human-in-the-loop>

**Siguiente:** el [ejemplo global de los tres módulos](../04-Ejemplo-Global/Ejemplo-Global-Modulos-1-2-3.md).

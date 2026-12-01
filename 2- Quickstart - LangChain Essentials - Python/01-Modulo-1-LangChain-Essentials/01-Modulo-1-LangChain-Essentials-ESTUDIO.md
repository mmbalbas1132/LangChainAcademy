# Módulo 1 · LangChain Essentials — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** todo el código, los *prompts* y los mensajes al modelo están en **español de España**; solo los identificadores técnicos (funciones, herramientas, parámetros de API) quedan en inglés. El agente responde en español aunque la base de datos (Chinook) tenga datos en inglés.
> 📁 **Dónde ejecutar:** los fragmentos de las lecciones están en `01-Modulo-1-Ejemplo-Final.py`; ese archivo se ejecuta **desde cualquier carpeta** (calcula sus rutas desde su propia ubicación).

> **Curso:** *Quickstart - LangChain Essentials - Python* (LangChain Academy) · **Módulo 1** (único)
> **Qué es este documento:** reorganización *práctica* de `01-Modulo-1-LangChain-Essentials.md` (el documento original con las transcripciones completas).
> **Fuentes:** transcripciones oficiales del curso (`Course-Transcripts.txt`), cuadernos `L1`–`L9` del repositorio `langchain-ai/lca-langchainV1-essentials` (carpeta `python/`) y el ejemplo final de esta carpeta. No se ha añadido documentación externa (no hay apartados 📘).
> **Idioma del código:** comentarios, docstrings, *prompts* y mensajes en español de España (en los cuadernos originales los *prompts* están en inglés).
> **Requisito previo:** ninguno (es el primer curso de LangChain v1 en Python; ver `1- Introduction to LangChain - Python` para una versión más amplia).

> ℹ️ **Los dos vídeos del curso** (introducción y conclusión) no tienen código; sus resúmenes están al principio y al final de esta guía. Las transcripciones completas de las lecciones están en el original archivado.

---

## Cómo usar esta guía
**Flujo de cada lección:** `🎓 teoría → 💻 código → 🔍 qué ha pasado → 📌 conceptos`

| Icono | Significado |
|---|---|
| 🎓 | teoría (de la transcripción del vídeo) |
| 💻 | código (equivalente al cuaderno; está en el ejemplo final) |
| 🔍 | qué ha pasado / cómo leer el resultado |
| ⚠️ | trampa o aviso |
| 📘 | ampliación de la documentación oficial (en esta guía no se ha añadido ninguna) |
| 📌 | tabla de conceptos |

### Índice

| # | Lección | Qué aprenderás |
|---|---|---|
| — | [Introducción del curso](#introducción-del-curso-vídeo) | Para qué sirve LangChain y qué vas a construir |
| 1 | [Fast Agent](#lección-1--fast-agent--agente-sql-rápido) | `create_agent`, bucle ReAct, herramienta SQL y contexto de ejecución |
| 2 | [Modelos y mensajes](#lección-2--modelos-y-mensajes) | Tipos y formatos de mensaje, `usage_metadata` |
| 3 | [Streaming](#lección-3--streaming) | `values`, `messages` y `custom` |
| 4 | [Herramientas](#lección-4--herramientas) | `@tool`, `parse_docstring` y descripciones |
| 5 | [Herramientas con MCP](#lección-5--herramientas-con-mcp) | `MultiServerMCPClient` y ejecución asíncrona |
| 6 | [Memoria](#lección-6--memoria) | Runtime, checkpointer y `thread_id` |
| 7 | [Salida estructurada](#lección-7--salida-estructurada) | `response_format` |
| 8 | [Prompt dinámico](#lección-8--prompt-dinámico-middleware) | Middleware y `@dynamic_prompt` |
| 9 | [Human-in-the-loop](#lección-9--human-in-the-loop-middleware) | Interrupciones y `Command(resume=...)` |
| — | [Conclusión del curso](#conclusión-del-curso-vídeo) | Qué has aprendido |

---

## 0 · Preparación específica del módulo

| Necesidad | Para qué |
|---|---|
| Entorno de la raíz activado y `pip install -r requirements.txt` | Paquetes: `langchain`, `langchain-openai`, `langgraph`, `langchain-mcp-adapters`, `mcp`, `sqlalchemy`, `python-dotenv` |
| `OPENAI_API_KEY` en el `.env` de la raíz | Modelo del curso (`openai:gpt-5-mini` en el ejemplo final) |
| `resources/Chinook.db` y `sql_db.py` en la raíz del curso | Base de datos de ejemplo (tienda de música) y su envoltorio |
| `uvx` (viene con `uv`) | Servidor MCP de hora de la Lección 5 (si no está, el ejemplo usa uno propio) |
| `LANGSMITH_*` (opcional) | Ver las trazas de cada ejecución |

## Mapa mental del módulo

```
                    ┌───────────────  AGENTE  (create_agent) ───────────────┐
 pregunta ─────────►│  MODELO  ⇄  HERRAMIENTAS      (bucle ReAct)            │──► respuesta
   (mensajes)       │     ▲            ▲                                      │     (mensajes)
                    └─────┼────────────┼──────────────────────────────────────┘
                          │            │
  L2 mensajes ────────────┘            ├── L4 @tool            L5 MCP (servidor externo)
  L3 streaming  (salida token a token) ├── L1/L6 contexto de ejecución (get_runtime)
  L6 memoria    (checkpointer+thread)  └── L3 get_stream_writer (datos propios)
  L7 salida estructurada (response_format)
  L8/L9 middleware: @dynamic_prompt · HumanInTheLoopMiddleware
```

---

## Introducción del curso (vídeo)

🎓 **Teoría.** *(Resumen del vídeo, no hay código.)*

- LangChain es una biblioteca de código abierto muy popular para aplicaciones con LLM; según el vídeo, tuvo más de 80 millones de descargas el mes anterior.
- Su gran ventaja es la **independencia del modelo**: cada proveedor tiene su API; con LangChain cambias de proveedor o modelo sin reescribir la aplicación.
- La pieza central del curso es el **agente** de LangChain, construido sobre **LangGraph** (ejecución duradera, persistencia…) y diseñado para ser flexible gracias al **middleware**.
- Aprenderás: modelos, mensajes, memoria y herramientas; luego mejorarás el agente con middleware (prompts y modelos dinámicos), añadirás código antes y después de las llamadas al modelo y a las herramientas, y usarás **LangSmith** y **Studio**.

---
## Lección 1 · Fast Agent — agente SQL rápido

> 🔗 Plataforma: lección 1 del curso (requiere sesión) · Cuaderno: `L1_fast_agent.ipynb` · Ejemplo final: `demo_sql`

### 1.1 El agente ReAct

🎓 **Teoría.** El curso tiene tres partes: una demo de agente SQL, los fundamentos (mensajes, *streaming*, herramientas, MCP, memoria, salida estructurada) y la personalización con middleware. LangChain pone ahora el énfasis en los **agentes**, con un agente **ReAct** (*Reasoning and Acting*): el modelo recibe una petición, **razona**, usa **herramientas** para **actuar**, recibe **observaciones** y vuelve a razonar; puede terminar con un resultado final o seguir el bucle. Por debajo usa **LangGraph**, que aporta persistencia, durabilidad, *streaming*, interrupciones, trazabilidad y despliegue.

La demo da al agente **una sola herramienta** que ejecuta comandos SQL sobre la base de datos SQLite **Chinook** (una tienda de música). El agente no conoce el esquema: debe descubrirlo, escribir el SQL y comprobar los resultados. Si el SQL es erróneo, el error vuelve como mensaje y el agente se corrige.

### 1.2 Contexto de ejecución y herramienta `execute_sql`

🎓 **Teoría.** Se define un **contexto de ejecución** (*runtime context*) que lleva la instancia de la base de datos; la herramienta lo obtiene con `get_runtime`, ejecuta la consulta y **devuelve el error como texto** si falla.

💻 **Código** — `RuntimeContext` y `execute_sql` (de `L1_fast_agent.ipynb`):

```python
@dataclass
class RuntimeContext:
    """Contexto de ejecución inyectado en cada invocación (Lecciones 1, 6 y 8).

    Attributes:
        db: Base de datos a la que accede la herramienta ``execute_sql``.
        is_employee: ``True`` si quien pregunta es empleado (Lección 8); decide
            si el prompt dinámico limita las tablas accesibles.
    """

    db: SQLDatabase
    is_employee: bool = True


@tool
def execute_sql(query: str) -> str:
    """Ejecuta un comando SQLite y devuelve el resultado."""
    # get_runtime devuelve el «runtime» del agente; su contexto lleva la base de datos.
    runtime = get_runtime(RuntimeContext)
    db = runtime.context.db

    try:
        return db.run(query)
    except Exception as e:  # el error vuelve al modelo para que corrija el SQL
        return f"Error: {e}"
```

🔍 **Qué ha pasado.** `@dataclass` crea el contexto con la base de datos; `get_runtime(RuntimeContext)` devuelve el *runtime* de la ejecución en curso y su `.context` es el objeto que se pasó al invocar. El `try/except` convierte cualquier fallo de SQL en un mensaje que el modelo puede leer y corregir.

### 1.3 System prompt y creación del agente

🎓 **Teoría.** El *system prompt* da indicaciones generales y reglas. Una regla especialmente útil: si la herramienta devuelve un error, el modelo **revisa el SQL y lo intenta de nuevo**. El agente se crea con `create_agent` pasando modelo, herramientas, *system prompt* y el esquema de contexto.

💻 **Código** — prompt y constructor del agente:

```python
PLANTILLA_PROMPT = """Eres un analista de SQLite cuidadoso. Responde siempre en español de España.

Reglas:
- Piensa paso a paso.
- Cuando necesites datos, llama a la herramienta `execute_sql` con UNA sola consulta SELECT.
- Solo lectura; nada de INSERT/UPDATE/DELETE/ALTER/DROP/CREATE/REPLACE/TRUNCATE.
- Limita la salida a 5 filas salvo que el usuario pida expresamente otra cosa.
{limites_tablas}
- Si la herramienta devuelve 'Error:', revisa el SQL e inténtalo de nuevo.
- Prefiere listas de columnas explícitas; evita SELECT *.
"""


PROMPT_SISTEMA = PLANTILLA_PROMPT.format(limites_tablas="")


def crear_agente_sql(**kwargs):
    """Crea el agente SQL base de las Lecciones 1, 6 y 9.

    Args:
        **kwargs: Argumentos extra de ``create_agent`` (``checkpointer``,
            ``middleware``, ``system_prompt``…). Si no se da ``system_prompt``
            se usa el prompt estándar.

    Returns:
        El agente compilado.
    """
    kwargs.setdefault("system_prompt", PROMPT_SISTEMA)
    return create_agent(
        model=MODELO,
        tools=[execute_sql],
        context_schema=RuntimeContext,
        **kwargs,
    )
```

🔍 **Qué ha pasado.** `crear_agente_sql` fija el prompt por defecto y pasa `context_schema=RuntimeContext` para que `get_runtime` encuentre el contexto. `MODELO` (una sola línea al inicio del archivo) decide el modelo para todo el programa.

### 1.4 Ejecutar preguntas

💻 **Código** — `mostrar_pasos` y `demo_sql`:

```python
def mostrar_pasos(agent, pregunta: str, contexto: Optional[RuntimeContext] = None,
                  config: Optional[dict] = None) -> None:
    """Lanza una pregunta con ``stream_mode="values"`` e imprime cada paso.

    Args:
        agent: Agente creado con ``create_agent``.
        pregunta: Texto de la pregunta del usuario.
        contexto: Contexto de ejecución (``RuntimeContext``) o ``None``.
        config: Configuración de la invocación (por ejemplo, ``thread_id``).
    """
    for step in agent.stream(
        {"messages": [{"role": "user", "content": pregunta}]},
        config,
        context=contexto,
        stream_mode="values",
    ):
        step["messages"][-1].pretty_print()


def demo_sql(pregunta: Optional[str] = None) -> None:
    """Lección 1: agente SQL rápido (bucle ReAct con una sola herramienta).

    Args:
        pregunta: Pregunta propia; si es ``None`` se usan las del curso.
    """
    titulo("Lección 1 · Agente SQL rápido (create_agent + execute_sql)")
    db = abrir_bd()
    if db is None:
        return
    agent = crear_agente_sql()
    # El agente NO conoce el esquema: lo descubre con consultas y se autocorrige.
    preguntas = [pregunta] if pregunta else [
        "¿Qué tabla tiene el mayor número de registros?",
        "¿Qué género tiene de media las pistas más largas?",
    ]
    for p in preguntas:
        print(f"\n--- Pregunta: {p}")
        mostrar_pasos(agent, p, RuntimeContext(db=db))
```

🔍 **Qué ha pasado** *(resultados citados del vídeo; varían entre ejecuciones)*:
- «¿Qué tabla tiene el mayor número de registros?»: primero el agente pide la lista de tablas, luego cuenta filas y responde `PlaylistTrack` con 8.715 filas.
- «¿Qué género tiene de media las pistas más largas?»: la primera consulta falló por usar una tabla inexistente (`genres`); tras el error, el agente volvió a consultar las tablas y acertó (en el vídeo, «Sci-Fi & Fantasy»).
- El agente **no recuerda el esquema entre invocaciones** (la memoria llega en la Lección 6).

⚠️ `agent.stream(..., stream_mode="values")` emite el estado completo tras cada paso; `pretty_print()` solo da formato legible.

**Studio (final del vídeo).** El vídeo muestra el agente en LangSmith Studio (depurador gráfico del bucle modelo/herramientas, con vista de traza). El repositorio incluye `python/studio/` con su `langgraph.json`; se lanza con `cd studio && uv run langgraph dev`. ⚠️ Studio **no admite pasar contexto de ejecución**, por lo que el agente de esa carpeta se crea sin `context_schema` y usa la base de datos global dentro de la herramienta.

### 📌 Conceptos de la Lección 1

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Agente ReAct | Bucle razonar → actuar → observar hasta dar la respuesta final | `create_agent(model, tools, system_prompt, context_schema)` |
| Contexto de ejecución | Datos de solo lectura inyectados en cada invocación (p. ej. la base de datos) | `context_schema=RuntimeContext` + `context=RuntimeContext(db=db)` |
| `get_runtime` | Da acceso al contexto desde una herramienta | `get_runtime(RuntimeContext).context.db` |
| Autocorrección | El error vuelve como mensaje de herramienta y el modelo reintenta | `return f"Error: {e}"` |
| Streaming de pasos | Ver cada paso del bucle | `agent.stream(..., stream_mode="values")` |

---

## Lección 2 · Modelos y mensajes

> Cuaderno: `L2_messages.ipynb` · Ejemplo final: `demo_mensajes`

### 2.1 Modelos y tipos de mensaje

🎓 **Teoría.** Los modelos aportan el componente de razonamiento de ReAct; se usan **modelos de chat** y LangChain admite más de 100 proveedores (hay varias formas de indicar el modelo). Los **mensajes** son «el sistema circulatorio» de las aplicaciones con agentes y están **estandarizados entre proveedores**, así que cambiar de modelo no obliga a cambiar el código. Tipos:

| Tipo | Papel |
|---|---|
| Sistema (*system*) | Describe el rol básico del agente (p. ej. «eres un analista SQL…») |
| Humano (*user*) | Normalmente la petición inicial; también feedback o intervención humana |
| IA (*assistant*) | Cualquier mensaje producido por el modelo (incluidas las llamadas a herramientas) |
| Herramienta (*tool*) | Resultado de una llamada a una herramienta |

Los mensajes **no se pasan de nodo en nodo**: se guardan en un «bloc de notas» persistente compartido; el modelo ve todo el historial. El resultado final incluye el último mensaje de IA y todo el historial. El **system prompt** es el mensaje más importante: debe ser claro, específico y completo; conviene medirlo con evaluaciones y monitorización (LangSmith).

### 2.2 Formatos de mensaje y ToolMessage

🎓 **Teoría.** LangChain infiere el rol cuando puede: una cadena en `system_prompt` es un mensaje de sistema; una cadena en `messages` es un mensaje humano; también valen diccionarios `{"role": ..., "content": ...}` (roles `system`, `user`, `assistant`). Una herramienta genera mensajes de tipo `ToolMessage`.

💻 **Código** — `demo_mensajes` y la herramienta `check_haiku_lines`:

```python
def demo_mensajes() -> None:
    """Lección 2: tipos y formatos de mensaje, ToolMessage y metadatos."""
    titulo("Lección 2 · Modelos y mensajes")

    # 1) Mensaje humano como objeto. El último mensaje del resultado es un AIMessage.
    agent = create_agent(model=MODELO, system_prompt="Eres un comediante full stack")
    result = agent.invoke({"messages": [HumanMessage("Hola, ¿qué tal estás?")]})
    print("Respuesta:", result["messages"][-1].content)
    print("Tipo del último mensaje:", type(result["messages"][-1]).__name__)
    for msg in result["messages"]:
        print(f"  {msg.type}: {msg.content}")

    # 2) Formatos alternativos: la cadena de system_prompt es un SystemMessage;
    #    una cadena en «messages» es un HumanMessage; también valen diccionarios.
    agent = create_agent(model=MODELO, system_prompt="Eres un poeta deportivo muy escueto.")
    result = agent.invoke({"messages": "Háblame del béisbol"})
    print("\nCon cadena:", result["messages"][-1].content)
    result = agent.invoke(
        {"messages": {"role": "user", "content": "Escribe un haiku sobre los velocistas"}}
    )
    print("Con diccionario:", result["messages"][-1].content)

    # 3) Una herramienta genera mensajes de tipo ToolMessage.
    agent = create_agent(
        model=MODELO,
        tools=[check_haiku_lines],
        system_prompt="Eres un poeta deportivo que solo escribe haikus. Siempre revisas tu trabajo.",
    )
    result = agent.invoke({"messages": "Escríbeme un poema, por favor"})
    print("\nTotal de mensajes:", len(result["messages"]))
    for msg in result["messages"]:
        msg.pretty_print()

    # 4) Metadatos del último mensaje de IA.
    print("\nusage_metadata:", result["messages"][-1].usage_metadata)
    print("response_metadata:", result["messages"][-1].response_metadata)


@tool
def check_haiku_lines(text: str):
    """Comprueba si el texto del haiku tiene exactamente 3 líneas.

    Args:
        text: El haiku completo, con un salto de línea entre versos.

    Returns:
        Un mensaje que indica si el haiku es correcto o cuántas líneas tiene.
    """
    # Divide el texto en líneas, ignorando espacios y líneas vacías.
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    print(f"Comprobando el haiku, tiene {len(lines)} líneas:\n {text}")

    if len(lines) != 3:
        return f"¡Incorrecto! Este haiku tiene {len(lines)} líneas. Un haiku debe tener exactamente 3."
    return "Correcto, este haiku tiene 3 líneas."
```

🔍 **Qué ha pasado.** Con la herramienta de haikus, la lista de mensajes del vídeo fue: humano → IA (llamada a `check_haiku_lines` con el haiku en `text`) → herramienta («correcto») → IA final. `usage_metadata` da los tokens de entrada y salida (con detalles de caché y razonamiento) y `response_metadata` el proveedor y el nombre del modelo.

⚠️ `demo_mensajes` usa `check_haiku_lines` antes de que aparezca definida en el archivo: no falla porque la función se ejecuta cuando todo el módulo ya está cargado.

### 📌 Conceptos de la Lección 2

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Mensaje de sistema / humano / IA / herramienta | Los cuatro tipos de mensaje que circulan por el agente | `HumanMessage`, roles `system`/`user`/`assistant` |
| Formatos | Objeto, cadena o diccionario | `{"messages": "Háblame del béisbol"}` |
| Bloc de notas compartido | El estado guarda todos los mensajes; el modelo ve el historial | `result["messages"]` |
| Metadatos | Tokens usados y datos del proveedor | `msg.usage_metadata`, `msg.response_metadata` |
| `pretty_print` | Imprime un mensaje de forma legible | `msg.pretty_print()` |

---

## Lección 3 · Streaming

> Cuaderno: `L3_streaming.ipynb` · Ejemplo final: `demo_streaming`

### 3.1 Por qué y qué modos hay

🎓 **Teoría.** En aplicaciones interactivas la latencia puede ser alta; el *streaming* entrega los datos al usuario en cuanto están disponibles. Modos habituales:

| Modo | Qué emite |
|---|---|
| `values` | El estado completo tras cada paso del bucle (razonamiento, llamada a herramienta…) |
| `messages` | Datos **token a token** según los produce el LLM (ideal para chatbots) |
| `custom` | Datos arbitrarios emitidos desde tus herramientas con `get_stream_writer` |

Se pueden **combinar** modos (`["values", "custom"]`): entonces cada trozo es una **tupla** `(modo, contenido)`.

### 3.2 Código

💻 La herramienta `contar_filas` emite progreso con el *stream writer*; `demo_streaming` recorre `invoke`, `values`, `messages` y `custom`:

```python
@tool
def contar_filas(tabla: str) -> str:
    """Cuenta las filas de una tabla de la base de datos (emite progreso por streaming).

    Args:
        tabla: Nombre exacto de la tabla.
    """
    # Lección 3: el «stream writer» emite datos propios al modo ``custom``.
    escribir = get_stream_writer()
    db = get_runtime(RuntimeContext).context.db

    escribir(f"Buscando datos de la tabla: {tabla}")
    if tabla not in db.get_usable_table_names():  # evita inyectar SQL con el nombre
        return f"Error: la tabla «{tabla}» no existe."
    resultado = db.run(f'SELECT COUNT(*) FROM "{tabla}"')   # p. ej. "[(347,)]"
    escribir(f"Datos obtenidos de la tabla: {tabla}")
    return f"Resultado de COUNT(*) en la tabla {tabla}: {resultado}"


def demo_streaming() -> None:
    """Lección 3: modos de streaming ``values``, ``messages`` y ``custom``."""
    titulo("Lección 3 · Streaming")
    db = abrir_bd()
    if db is None:
        return

    # invoke: el resultado llega de golpe, sin streaming.
    comediante = create_agent(model=MODELO, system_prompt="Eres un comediante full stack")
    resultado = comediante.invoke({"messages": [{"role": "user", "content": "Cuéntame un chiste"}]})
    print("invoke (de golpe):", resultado["messages"][-1].content)

    # values: el estado completo tras cada paso del bucle del agente.
    print("\n--- stream_mode='values'")
    for step in comediante.stream(
        {"messages": [{"role": "user", "content": "Cuéntame un chiste de padres"}]},
        stream_mode="values",
    ):
        step["messages"][-1].pretty_print()

    # messages: token a token, con la mínima latencia (ideal para chatbots).
    print("\n--- stream_mode='messages'")
    for token, metadata in comediante.stream(
        {"messages": [{"role": "user", "content": "Escribe un poema apto para toda la familia."}]},
        stream_mode="messages",
    ):
        print(f"{token.content}", end="")
    print()

    # custom: datos propios emitidos desde una herramienta con get_stream_writer.
    # Con varios modos a la vez, cada trozo es una tupla (modo, contenido).
    print("\n--- stream_mode=['values', 'custom']")
    agent = create_agent(model=MODELO, tools=[contar_filas], context_schema=RuntimeContext)
    for modo, contenido in agent.stream(
        {"messages": [{"role": "user", "content": "¿Cuántas filas tiene la tabla Album?"}]},
        context=RuntimeContext(db=db),
        stream_mode=["values", "custom"],
    ):
        if modo == "custom":
            print("[custom]", contenido)       # progreso de la herramienta
        else:
            contenido["messages"][-1].pretty_print()
```

🔍 **Qué ha pasado.** `invoke` entrega el resultado de golpe; `values` imprime un mensaje por paso; `messages` va escribiendo token a token (el `print(..., end="")` lo muestra como en ChatGPT); con `["values","custom"]` verás intercaladas las líneas `[custom]` que emite la herramienta y los mensajes del estado.

⚠️ En el cuaderno del vídeo la herramienta de ejemplo era `get_weather` (tiempo simulado); el ejemplo final usa `contar_filas` sobre Chinook para mantener un solo hilo conductor. El nombre de la tabla se comprueba con `get_usable_table_names()` antes de usarlo en SQL.

### 📌 Conceptos de la Lección 3

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Streaming | Entregar datos mientras se generan para reducir la latencia percibida | `agent.stream(...)` |
| `values` | Estado completo tras cada paso | `stream_mode="values"` |
| `messages` | Token a token | `stream_mode="messages"` |
| `custom` | Datos propios desde una herramienta | `get_stream_writer()` → `escribir("…")` |
| Varios modos | Cada trozo es `(modo, contenido)` | `stream_mode=["values", "custom"]` |

---

## Lección 4 · Herramientas

> Cuaderno: `L4_tools.ipynb` · Ejemplo final: `demo_herramientas`

### 4.1 Cómo usa el modelo una herramienta

🎓 **Teoría.** Las herramientas son la parte de **acción** de un agente ReAct; sus resultados son **observaciones**. El LLM usa la **descripción** de la herramienta para decidir **cuándo** usarla y las descripciones de sus **argumentos** para decidir **cómo** llamarla; la función la ejecuta el nodo de herramientas. Si no se define otra cosa, la descripción se toma del *docstring*, el nombre del de la función y los parámetros y tipos de la firma (se puede comprobar en los metadatos de la traza de LangSmith).

### 4.2 Mejorar la descripción

🎓 **Teoría.** La descripción tiene un gran impacto: con una descripción básica el modelo puede **no llamar** a una calculadora (por ejemplo con números enteros) y calcular por su cuenta; los resultados varían entre ejecuciones. Con `@tool("calculator", parse_docstring=True, description=...)`:
- el **nombre** pasa a ser `calculator`;
- `parse_docstring=True` analiza las descripciones de argumentos en estilo Google del *docstring* y las pasa al modelo;
- `description=` sobrescribe la descripción del *docstring* (aquí pide usarla con cualquier número, incluso enteros).

💻 **Código** — `real_number_calculator` y `demo_herramientas`:

```python
@tool(
    "calculator",
    parse_docstring=True,
    description=(
        "Realiza operaciones aritméticas básicas con dos números reales. "
        # (En el cuaderno original falta el espacio entre las dos frases.)
        "Úsala siempre que haya operaciones con cualquier número, aunque sean enteros."
    ),
)
def real_number_calculator(
    a: float, b: float, operation: Literal["add", "subtract", "multiply", "divide"]
) -> float:
    """Realiza operaciones aritméticas básicas con dos números reales.

    Args:
        a (float): El primer número.
        b (float): El segundo número.
        operation (Literal["add", "subtract", "multiply", "divide"]):
            La operación aritmética que se realizará.

            - `"add"`: devuelve la suma de `a` y `b`.
            - `"subtract"`: devuelve el resultado de `a - b`.
            - `"multiply"`: devuelve el producto de `a` y `b`.
            - `"divide"`: devuelve el resultado de `a / b`. Falla si `b` es cero.

    Returns:
        float: El resultado numérico de la operación indicada.

    Raises:
        ValueError: Si la operación no es válida o se intenta dividir entre cero.
    """
    print("🧮  Invocando la calculadora")
    if operation == "add":
        return a + b
    elif operation == "subtract":
        return a - b
    elif operation == "multiply":
        return a * b
    elif operation == "divide":
        if b == 0:
            raise ValueError("No se permite dividir entre cero.")
        return a / b
    else:
        raise ValueError(f"Operación no válida: {operation}")


def demo_herramientas() -> None:
    """Lección 4: la descripción de la herramienta decide si el modelo la usa."""
    titulo("Lección 4 · Herramientas")

    # El LLM ve el nombre, la descripción y los argumentos (con sus tipos y
    # descripciones, extraídos del docstring por parse_docstring=True).
    print("Nombre:", real_number_calculator.name)
    print("Descripción:", real_number_calculator.description)
    print("Argumentos:", real_number_calculator.args)

    agent = create_agent(
        model=MODELO,
        tools=[real_number_calculator],
        system_prompt="Eres un asistente útil. Responde en español de España.",
    )
    for operacion in ("3.1125 * 4.1234", "3 * 4", "3.0 * 4.0"):
        result = agent.invoke(
            {"messages": [{"role": "user", "content": f"¿Cuánto es {operacion}?"}]}
        )
        print(f"{operacion} ->", result["messages"][-1].content)
```

🔍 **Qué ha pasado.** `demo_herramientas` imprime primero lo que «ve» el modelo (`name`, `description`, `args`) y después prueba tres operaciones. Con la descripción mejorada, la calculadora se invoca también con enteros como «3 * 4».

⚠️ En el cuaderno original faltaba el espacio entre las dos frases de la descripción; el ejemplo final lo corrige (hay un comentario en el código).

### 📌 Conceptos de la Lección 4

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| `@tool` | Convierte una función en herramienta del agente | `@tool` |
| Descripción | Decide si el modelo usa la herramienta | docstring o `description=` |
| `parse_docstring=True` | Pasa al modelo las descripciones de los argumentos (estilo Google) | `@tool("calculator", parse_docstring=True, …)` |
| Nombre sobrescrito | El nombre visible para el modelo | primer argumento de `@tool("calculator")` |
| `Literal` | Restringe los valores de un argumento | `operation: Literal["add", "subtract", …]` |

---

## Lección 5 · Herramientas con MCP

> Cuaderno: `L5_tools_with_mcp.ipynb` · Ejemplo final: `demo_mcp` (y `mcp-local`)

### 5.1 Qué es MCP

🎓 **Teoría.** **MCP** (*Model Context Protocol*) es una interfaz estándar y abierta entre herramientas y aplicaciones. El flujo se parece al de las herramientas normales: el modelo recibe una descripción de cada herramienta, pero la obtiene **del servidor MCP**, y la herramienta **se ejecuta en ese servidor**, no en el nodo de herramientas.

### 5.2 Conectar un servidor de hora

🎓 **Teoría.** Con `MultiServerMCPClient` (de `langchain_mcp_adapters`) se configura un servidor con transporte **stdio**; `get_tools()` carga las herramientas (en el vídeo, cinco de hora: añadir tiempo, comparar tiempo, convertir zona horaria, hora actual y tiempo relativo). Como hay comunicación con un servidor, el agente se invoca con **`ainvoke`** (asíncrono).

💻 **Código** — configuración de conexiones y demo asíncrona:

```python
def conexion_mcp(local: bool) -> Dict[str, dict]:
    """Construye la configuración de conexiones de ``MultiServerMCPClient``.

    Args:
        local: ``True`` fuerza el servidor MCP propio de este archivo.

    Returns:
        Diccionario de conexiones (nombre del servidor -> configuración stdio).
    """
    uvx = None if local else shutil.which("uvx")
    if uvx is None:
        print("(Usando el servidor MCP propio de este archivo: solo get_current_time.)")
        return {
            "time": {
                "transport": "stdio",
                "command": sys.executable,
                "args": [str(Path(__file__).resolve()), "--servidor-mcp"],
            }
        }
    # Servidor oficial de hora del curso. Se pasa la ruta absoluta de uvx (evita
    # diferencias de búsqueda del ejecutable en Windows).
    return {
        "time": {
            "transport": "stdio",
            "command": uvx,
            "args": [
                "--cache-dir",
                str(Path(tempfile.gettempdir()) / "mcp-uv-cache"),
                # mcp-server-time (mcp>=1.23.0, sin límite superior) falla con
                # mcp 2.0.0+, que renombró McpError a MCPError:
                # https://github.com/modelcontextprotocol/servers/issues/4570
                "--with",
                "mcp<2",
                "mcp-server-time",
            ],
        }
    }


async def _demo_mcp(local: bool) -> None:
    """Cuerpo asíncrono de la Lección 5 (las herramientas MCP son asíncronas)."""
    from langchain_mcp_adapters.client import MultiServerMCPClient

    mcp_client = MultiServerMCPClient(conexion_mcp(local))
    # Las descripciones de las herramientas se piden al servidor MCP.
    mcp_tools = await mcp_client.get_tools()
    print(f"Cargadas {len(mcp_tools)} herramientas MCP: {[t.name for t in mcp_tools]}")

    agent_with_mcp = create_agent(
        model=MODELO,
        tools=mcp_tools,
        system_prompt="Eres un asistente útil. Responde en español de España.",
    )
    # ainvoke (no invoke): la ejecución ocurre en el servidor MCP, vía E/S asíncrona.
    result = await agent_with_mcp.ainvoke(
        {"messages": [{"role": "user", "content": "¿Qué hora es ahora mismo en San Francisco?"}]}
    )
    for msg in result["messages"]:
        msg.pretty_print()


def demo_mcp(local: bool = False) -> None:
    """Lección 5: herramientas de un servidor MCP.

    Args:
        local: ``True`` usa el servidor MCP propio en vez del ``mcp-server-time``.
    """
    titulo("Lección 5 · Herramientas con MCP" + (" (servidor propio)" if local else ""))
    asyncio.run(_demo_mcp(local))
```

💻 **Servidor MCP propio** (se usa si no hay `uvx` o con `mcp-local`; se lanza desde el mismo archivo con `--servidor-mcp`):

```python
def servidor_mcp() -> None:
    """Arranca un servidor MCP propio por stdio (modo ``--servidor-mcp``).

    Sustituye al servidor de hora del curso (``mcp-server-time``) cuando no hay
    ``uvx`` o se pide ``mcp-local``. Solo ofrece la herramienta ``get_current_time``.
    """
    from datetime import datetime
    from zoneinfo import ZoneInfo

    from mcp.server.fastmcp import FastMCP

    servidor = FastMCP("hora-local")

    @servidor.tool()
    def get_current_time(timezone: str = "Europe/Madrid") -> str:
        """Devuelve la fecha y la hora actuales en la zona horaria IANA indicada.

        Args:
            timezone: Zona horaria IANA, por ejemplo ``America/Los_Angeles``.
        """
        try:
            ahora = datetime.now(ZoneInfo(timezone))
        except Exception as e:
            return f"Error: zona horaria no válida «{timezone}» ({e})"
        return f"{ahora:%Y-%m-%d %H:%M:%S} ({timezone})"

    servidor.run(transport="stdio")  # stdout queda reservado al protocolo MCP
```

🔍 **Qué ha pasado.** En el vídeo, preguntar la hora en San Francisco produjo una llamada a la herramienta de hora actual con la zona `America/Los_Angeles` y el modelo formateó el resultado.

⚠️ **Avisos de esta lección**
- Todo el flujo es **asíncrono** (`await` + `ainvoke`); no mezcles `invoke` con herramientas MCP.
- **Discrepancia:** el texto de preparación del curso menciona Node.js/`npx` para este laboratorio, pero el cuaderno actual del repositorio lanza el servidor con `uvx … mcp-server-time` (necesita `uv`).
- `mcp-server-time` falla con `mcp` 2.0.0 o superior (renombró `McpError` a `MCPError`); por eso se fija `--with "mcp<2"` (ver el comentario del código y <https://github.com/modelcontextprotocol/servers/issues/4570>).

### 📌 Conceptos de la Lección 5

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| MCP | Protocolo abierto para conectar herramientas externas | — |
| Servidor MCP | Aloja las herramientas y las ejecuta | `uvx mcp-server-time` o `servidor_mcp()` |
| `MultiServerMCPClient` | Cliente que conecta con uno o varios servidores | `MultiServerMCPClient({"time": {...}})` |
| Transporte `stdio` | El servidor es un subproceso que habla por entrada/salida estándar | `"transport": "stdio"` |
| Ejecución asíncrona | Obligatoria al hablar con un servidor | `await mcp_client.get_tools()`, `await agent.ainvoke(...)` |

---

## Lección 6 · Memoria

> Cuaderno: `L6_memory.ipynb` · Ejemplo final: `demo_memoria`

### 6.1 El *runtime* de LangGraph

🎓 **Teoría.** `create_agent` se ejecuta sobre el *runtime* de LangGraph, que expone: el **contexto** (`context`: información estática como el ID de usuario o la conexión a la base de datos), el **almacén** (`store`: memoria a largo plazo; no se cubre en este curso) y el **stream writer** (Lección 3). Se accede a él en herramientas (y en middleware). Los pasos para el contexto: 1) definir un esquema de contexto, 2) pasarlo al agente, 3) leerlo con `get_runtime` en la herramienta, 4) proporcionarlo al invocar con `context=`.

### 6.2 Memoria a corto plazo

🎓 **Teoría.** La memoria a corto plazo **persiste mensajes y estado entre invocaciones** (*checkpointing*). Sin memoria, tras preguntar por la última factura de Frank Harris, la pregunta «¿cuáles fueron los títulos?» confunde al agente. Con un **checkpointer** (`InMemorySaver`) y el mismo **`thread_id`** el agente recuerda la conversación; un *thread* es como una conversación.

💻 **Código** — la misma pregunta sin y con memoria:

```python
def demo_memoria() -> None:
    """Lección 6: sin memoria el agente olvida; con ``InMemorySaver`` recuerda."""
    titulo("Lección 6 · Memoria a corto plazo")
    db = abrir_bd()
    if db is None:
        return
    contexto = RuntimeContext(db=db)
    primera = "Soy Frank Harris. ¿Cuál fue el total de mi última factura?"
    seguimiento = "¿Cuáles fueron los títulos?"

    print("\n--- SIN memoria: el seguimiento no tiene de qué hablar")
    sin_memoria = crear_agente_sql()
    mostrar_pasos(sin_memoria, primera, contexto)
    mostrar_pasos(sin_memoria, seguimiento, contexto)

    print("\n--- CON memoria (checkpointer + thread_id): el seguimiento sí se entiende")
    con_memoria = crear_agente_sql(checkpointer=InMemorySaver())
    config = {"configurable": {"thread_id": "1"}}   # un hilo = una conversación
    mostrar_pasos(con_memoria, primera, contexto, config)
    mostrar_pasos(con_memoria, seguimiento, contexto, config)
```

🔍 **Qué ha pasado.** Sin memoria, la segunda pregunta no tiene contexto. Con memoria, `config = {"configurable": {"thread_id": "1"}}` identifica el hilo y el agente entiende que «los títulos» son los de la factura anterior (en el vídeo, la factura 374 de 5,94 $).

⚠️ `InMemorySaver` guarda el estado **solo en memoria del proceso**: se pierde al terminar el programa. Para persistir hay que usar otro *checkpointer*.

### 📌 Conceptos de la Lección 6

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Runtime | Objeto de LangGraph con `context`, `store` y `stream_writer` | `get_runtime(RuntimeContext)` |
| Contexto | Información estática inyectada al invocar | `context=RuntimeContext(db=db)` |
| Memoria a corto plazo | Persistir mensajes/estado entre invocaciones | `checkpointer=InMemorySaver()` |
| `thread_id` | Identifica un hilo (una conversación) | `{"configurable": {"thread_id": "1"}}` |
| Memoria a largo plazo | Almacén (`store`) del runtime; no se cubre en el curso | — |

---

## Lección 7 · Salida estructurada

> Cuaderno: `L7_structuredOutput.ipynb` · Ejemplo final: `demo_estructurada`

### 7.1 `response_format`

🎓 **Teoría.** Para integrar agentes con sistemas existentes es esencial que produzcan datos en formatos definidos. El ejemplo extrae información de contacto de una conversación grabada simulada. En Python se admiten: **modelos Pydantic** (`BaseModel`), **`TypedDict`**, **dataclasses** y **diccionarios de esquema JSON**. El resultado va en `result["structured_response"]`, aparte de los mensajes.

💻 **Código** — los dos esquemas del vídeo (`TypedDict` y Pydantic) y la demo:

```python
class ContactInfoDict(TypedDict):
    """Salida estructurada como ``TypedDict``: el resultado es un diccionario."""

    name: str
    email: str
    phone: str


class ContactInfoModel(BaseModel):
    """Salida estructurada como modelo de Pydantic: el resultado es una instancia validada."""

    name: str
    email: str
    phone: str


def demo_estructurada() -> None:
    """Lección 7: respuesta en un formato definido con ``response_format``."""
    titulo("Lección 7 · Salida estructurada")
    conversacion = (
        "Hemos hablado con John Doe. Trabaja en Example. Su número es, a ver, "
        "cinco, cinco, cinco, uno dos tres, cuatro, cinco, seis siete. ¿Lo has "
        "pillado? Y su correo era john arroba example.com. Quería pedir 50 cajas "
        "de cereales Captain Crunch."
    )
    for esquema in (ContactInfoDict, ContactInfoModel):
        agent = create_agent(model=MODELO, response_format=esquema)
        result = agent.invoke({"messages": [{"role": "user", "content": conversacion}]})
        # La respuesta estructurada va aparte de los mensajes.
        respuesta = result["structured_response"]
        print(f"{esquema.__name__} -> {type(respuesta).__name__}: {respuesta}")
```

🔍 **Qué ha pasado.** Con `TypedDict` la respuesta es un **diccionario**; con `BaseModel` es una **instancia validada** de la clase. El ejemplo final imprime el tipo de cada una.

⚠️ El ejemplo final solo demuestra `TypedDict` y Pydantic; *dataclasses* y JSON Schema se mencionan en el vídeo pero no se ejecutan.

### 📌 Conceptos de la Lección 7

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Salida estructurada | El agente responde con datos en un formato definido | `create_agent(..., response_format=Esquema)` |
| `TypedDict` | Esquema ligero; el resultado es un diccionario | `class ContactInfoDict(TypedDict)` |
| Pydantic `BaseModel` | Esquema con validación; el resultado es una instancia | `class ContactInfoModel(BaseModel)` |
| `structured_response` | Dónde está el resultado | `result["structured_response"]` |

---

## Lección 8 · Prompt dinámico (middleware)

> Cuaderno: `L8_dynamic.ipynb` · Ejemplo final: `demo_dinamico`

### 8.1 Middleware

🎓 **Teoría.** Si el `create_agent` básico no basta, se personaliza con **middleware**: código propio en puntos clave del bucle ReAct. Hay dos tipos de *hooks*: **de nodo** (se ejecutan como nodos del grafo) y **interceptores** (envuelven los nodos). Usos comunes: resumen (*summarization*), barreras de seguridad (*guardrails*), prompts dinámicos y reintentos de herramientas.

### 8.2 Prompt que cambia con el contexto

🎓 **Teoría.** A medida que crecen las tareas, el prompt debe cubrir más fases y contingencias; con **prompts dinámicos** se eligen sobre la marcha según el contexto de ejecución o el estado. En el ejemplo, el contexto lleva `is_employee` y el prompt añade límites de tablas si el usuario **no** es empleado. El decorador `@dynamic_prompt` convierte la función en middleware: se pasa en `middleware=[...]`, sin `system_prompt`.

💻 **Código** — middleware y demo:

```python
@dynamic_prompt
def dynamic_system_prompt(request: ModelRequest) -> str:
    """Genera el prompt de sistema según el contexto de ejecución (Lección 8).

    Args:
        request: Petición al modelo; ``request.runtime.context`` es el contexto.

    Returns:
        El prompt, con límites de tablas si el usuario no es empleado.
    """
    if not request.runtime.context.is_employee:
        limites_tablas = "- Limita el acceso a estas tablas: Album, Artist, Genre, Playlist, PlaylistTrack, Track."
    else:
        limites_tablas = ""
    return PLANTILLA_PROMPT.format(limites_tablas=limites_tablas)


def demo_dinamico() -> None:
    """Lección 8: el mismo agente, dos prompts distintos según ``is_employee``."""
    titulo("Lección 8 · Prompt dinámico (middleware)")
    db = abrir_bd()
    if db is None:
        return
    agent = create_agent(
        model=MODELO,
        tools=[execute_sql],
        middleware=[dynamic_system_prompt],   # sin system_prompt: lo genera el middleware
        context_schema=RuntimeContext,
    )
    pregunta = "¿Cuál es la compra más cara de Frank Harris?"
    for es_empleado in (False, True):
        print(f"\n--- is_employee={es_empleado}")
        mostrar_pasos(agent, pregunta, RuntimeContext(db=db, is_employee=es_empleado))
```

🔍 **Qué ha pasado** *(del vídeo)*: «¿Cuál es la compra más costosa de Frank Harris?» con `is_employee=False` → el modelo responde que no puede acceder a las tablas necesarias; con `True` → responde tras dos llamadas a `execute_sql` (la cifra que da la transcripción es «1386», tal como aparece en ella; los resultados varían).

⚠️ Ese límite está en el **prompt**: orienta al modelo pero **no** impide técnicamente el acceso a las tablas. Para seguridad real, restringe a nivel de base de datos o de herramienta.

### 📌 Conceptos de la Lección 8

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Middleware | Código propio en puntos del bucle ReAct | `create_agent(..., middleware=[...])` |
| *Hooks* de nodo e interceptores | Dos tipos de punto de enganche | — |
| `@dynamic_prompt` | Genera el *system prompt* en cada llamada al modelo | `@dynamic_prompt def f(request: ModelRequest) -> str` |
| `request.runtime.context` | Acceso al contexto desde el middleware | `request.runtime.context.is_employee` |

---

## Lección 9 · Human-in-the-loop (middleware)

> Cuaderno: `L9_HITL.ipynb` · Ejemplo final: `demo_hitl`

### 9.1 Interrumpir y reanudar

🎓 **Teoría.** A veces el agente necesita intervención humana. Al definir el agente indicas sobre qué llamadas a herramientas quieres retroalimentación; al llamarse una de ellas se lanza una **interrupción** que pide una respuesta humana, con decisiones permitidas: **aprobar**, **rechazar** (con mensaje) y, si se permite, **editar**. Hace falta un **checkpointer** y un **`thread_id`** para poder reanudar. Si el resultado contiene la clave `__interrupt__`, se reanuda con `Command(resume={"decisions": [...]})`.

💻 **Código** — `imprimir_interrupcion` y `demo_hitl`:

```python
def imprimir_interrupcion(result: dict) -> None:
    """Imprime en rojo la descripción de la acción que espera aprobación.

    Args:
        result: Resultado de ``agent.invoke`` que contiene ``__interrupt__``.
    """
    descripcion = result["__interrupt__"][-1].value["action_requests"][-1]["description"]
    print(f"\033[1;3;31m{80 * '-'}\033[0m")
    print(f"\033[1;3;31m Interrupción: {descripcion}\033[0m")


def demo_hitl() -> None:
    """Lección 9: pausar antes de ``execute_sql`` y reanudar con una decisión humana."""
    titulo("Lección 9 · Human-in-the-loop (middleware)")
    db = abrir_bd()
    if db is None:
        return
    contexto = RuntimeContext(db=db)
    agent = crear_agente_sql(
        system_prompt=PROMPT_HITL,
        checkpointer=InMemorySaver(),   # imprescindible para poder reanudar
        middleware=[
            HumanInTheLoopMiddleware(
                interrupt_on={"execute_sql": {"allowed_decisions": ["approve", "reject"]}},
                description_prefix="La ejecución de la herramienta requiere aprobación",
            ),
        ],
    )
    pregunta = "¿Cuáles son los nombres de todos los empleados?"

    print("\n--- Caso 1: el humano RECHAZA la llamada")
    config = {"configurable": {"thread_id": "1"}}
    result = agent.invoke({"messages": [{"role": "user", "content": pregunta}]},
                          config=config, context=contexto)
    if "__interrupt__" in result:
        imprimir_interrupcion(result)
        result = agent.invoke(
            Command(resume={"decisions": [{"type": "reject", "message": "La base de datos está fuera de línea."}]}),
            config=config,   # mismo thread_id para reanudar la conversación pausada
            context=contexto,
        )
    print(result["messages"][-1].content)

    print("\n--- Caso 2: el humano APRUEBA todas las llamadas")
    config = {"configurable": {"thread_id": "2"}}
    result = agent.invoke({"messages": [{"role": "user", "content": pregunta}]},
                          config=config, context=contexto)
    while "__interrupt__" in result:     # puede haber varias interrupciones seguidas
        imprimir_interrupcion(result)
        result = agent.invoke(
            Command(resume={"decisions": [{"type": "approve"}]}),
            config=config,
            context=contexto,   # al reanudar se vuelve a pasar el contexto
        )
    for msg in result["messages"]:
        msg.pretty_print()
```

🔍 **Qué ha pasado** *(del vídeo)*:
- **Rechazo:** tras la interrupción («la ejecución de la herramienta requiere aprobación») se rechaza con el mensaje «la base de datos está fuera de línea»; el modelo responde que lo intente más tarde.
- **Aprobación:** hubo **dos** interrupciones seguidas (dos llamadas a `execute_sql`), por eso la demo usa un `while`.

⚠️ Al reanudar hay que pasar de nuevo el mismo `config` (mismo `thread_id`) **y** el `context`.

### 📌 Conceptos de la Lección 9

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Human-in-the-loop | Pausar antes de acciones sensibles para pedir una decisión humana | `HumanInTheLoopMiddleware(interrupt_on={...})` |
| Decisiones | aprobar, rechazar (con mensaje) o editar | `{"type": "approve"}` / `{"type": "reject", "message": "…"}` |
| `__interrupt__` | Clave del resultado cuando hay una interrupción pendiente | `if "__interrupt__" in result:` |
| Reanudar | Enviar las decisiones al mismo hilo | `agent.invoke(Command(resume={"decisions": [...]}), config=config, context=contexto)` |
| Requisito | Sin checkpointer no se puede reanudar | `checkpointer=InMemorySaver()` |

---

## Conclusión del curso (vídeo)

🎓 **Teoría.** *(Resumen del vídeo, no hay código.)* Has aprendido a construir e invocar un agente con `create_agent` y a usarlo con una base de datos SQL; los mensajes y cómo comunican los elementos; *streaming* de baja latencia; herramientas y servidores MCP; y middleware para ampliar el agente. Lo más importante: construir un agente potente es más fácil con `create_agent`. Hay una copia del agente SQL en Studio y documentación y referencias en la página de recursos del curso.

---

## Resumen del Módulo 1

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Crear un agente | `create_agent(model=MODELO, tools=[...], system_prompt="...")` |
| Pasar datos de ejecución a las herramientas | `context_schema=` + `context=` y `get_runtime(...)` |
| Ver los pasos mientras se ejecuta | `agent.stream(..., stream_mode="values")` |
| Salida token a token | `stream_mode="messages"` |
| Emitir datos desde una herramienta | `get_stream_writer()` |
| Mejorar la descripción de una herramienta | `@tool("nombre", parse_docstring=True, description="...")` |
| Usar herramientas de un servidor MCP | `MultiServerMCPClient` + `await get_tools()` + `ainvoke` |
| Que el agente recuerde | `checkpointer=InMemorySaver()` + `thread_id` |
| Respuesta con formato fijo | `response_format=Esquema` → `result["structured_response"]` |
| Prompt que depende del contexto | `@dynamic_prompt` en `middleware=[...]` |
| Pedir aprobación humana | `HumanInTheLoopMiddleware(interrupt_on={...})` + `Command(resume=...)` |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| Sin memoria el agente «no sabe» de qué hablas en la pregunta de seguimiento | No hay checkpointer: añade `InMemorySaver()` y usa siempre el mismo `thread_id` |
| La herramienta no se llama (p. ej. con enteros) | La descripción no es lo bastante clara: mejórala con `description=` y `parse_docstring=True` |
| Error con herramientas MCP | Todo el flujo debe ser asíncrono (`await`, `ainvoke`); `mcp-server-time` falla con `mcp` ≥ 2 (usa `mcp<2`) |
| `uvx` no encontrado en la Lección 5 | El cuaderno lo necesita (viene con `uv`); alternativa: `mcp-local` con el servidor propio |
| La reanudación del HITL falla | Faltan el checkpointer, el `thread_id` o el `context` al reanudar |
| Studio no recibe el contexto | Studio no admite pasar contexto de ejecución: el agente de `python/studio/` no usa `context_schema` |
| Los resultados no coinciden con el vídeo | Los LLM no son deterministas y el curso avisa de que otro modelo puede dar resultados distintos |
| Un prompt «limita» tablas pero no protege | Es una orientación al modelo; la seguridad real va en la herramienta o en la base de datos |

### ✅ Lista de comprobación

- [ ] Entorno listo (ver `Configuracion-inicial-de-entornos.md` en la raíz)
- [ ] Visto el vídeo de **introducción** y el de **conclusión**
- [ ] **L1** Fast Agent: ejecutadas las preguntas y probada una propia
- [ ] **L2** Mensajes: probados los tres formatos y revisado `usage_metadata`
- [ ] **L3** Streaming: probados `values`, `messages` y `custom`
- [ ] **L4** Herramientas: comparada la calculadora con y sin descripción mejorada
- [ ] **L5** MCP: ejecutada con `uvx` o con `mcp-local`
- [ ] **L6** Memoria: comprobada la diferencia con y sin `thread_id`
- [ ] **L7** Salida estructurada: probados `TypedDict` y Pydantic
- [ ] **L8** Prompt dinámico: probados `is_employee` en `False` y `True`
- [ ] **L9** HITL: probados el rechazo y la aprobación
- [ ] (Opcional) Studio con `langgraph dev` y trazas en LangSmith

---

## Ejemplo final integrador del Módulo 1

Un único programa, **Analista SQL de la discográfica Chinook**, reúne las nueve lecciones. Como el curso tiene un único módulo, hace también de **ejemplo global**.

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| `RuntimeContext`, `execute_sql`, `crear_agente_sql`, `PLANTILLA_PROMPT` | 1 | Agente ReAct, contexto de ejecución y herramienta SQL |
| `demo_mensajes`, `check_haiku_lines` | 2 | Formatos de mensaje, `ToolMessage` y metadatos |
| `contar_filas`, `demo_streaming` | 3 | `values`, `messages` y `custom` |
| `real_number_calculator`, `demo_herramientas` | 4 | `@tool` con `parse_docstring` y `description` |
| `conexion_mcp`, `servidor_mcp`, `_demo_mcp`, `demo_mcp` | 5 | `MultiServerMCPClient`, stdio y `ainvoke` |
| `demo_memoria` | 6 | `InMemorySaver` + `thread_id` |
| `ContactInfoDict`, `ContactInfoModel`, `demo_estructurada` | 7 | `response_format` |
| `dynamic_system_prompt`, `demo_dinamico` | 8 | `@dynamic_prompt` |
| `imprimir_interrupcion`, `demo_hitl` | 9 | `HumanInTheLoopMiddleware` y `Command(resume=...)` |

### Código completo

> Idéntico a `01-Modulo-1-Ejemplo-Final.py`.

```python
"""
EJEMPLO FINAL DEL MÓDULO 1 · Analista SQL de la discográfica Chinook
======================================================================

Un único programa que reúne TODO lo explicado en el curso «Quickstart -
LangChain Essentials - Python» (un solo módulo con nueve laboratorios). Como el
curso tiene un único módulo, este ejemplo hace también de «ejemplo global».

El hilo conductor es el del propio curso: un agente que consulta la base de
datos de ejemplo Chinook (una tienda de música) con SQL.

    Lección 1 · ``create_agent`` + herramienta ``execute_sql`` + contexto de
                ejecución (``context_schema`` y ``get_runtime``)   -> demo_sql
    Lección 2 · Mensajes: formatos (objeto, cadena, diccionario), ToolMessage,
                ``usage_metadata`` y ``response_metadata``          -> demo_mensajes
    Lección 3 · Streaming: ``values``, ``messages`` y ``custom``
                (``get_stream_writer``)                              -> demo_streaming
    Lección 4 · Herramientas: ``@tool`` con ``parse_docstring`` y
                ``description``                                      -> demo_herramientas
    Lección 5 · MCP: ``MultiServerMCPClient`` por stdio, asíncrono   -> demo_mcp
    Lección 6 · Memoria a corto plazo: ``InMemorySaver`` + ``thread_id``
                                                                     -> demo_memoria
    Lección 7 · Salida estructurada: ``response_format`` (TypedDict y
                Pydantic)                                            -> demo_estructurada
    Lección 8 · Prompt dinámico: ``@dynamic_prompt`` según el contexto
                                                                     -> demo_dinamico
    Lección 9 · Human-in-the-loop: ``HumanInTheLoopMiddleware`` y
                ``Command(resume=...)``                              -> demo_hitl

Requisitos
----------
* ``.env`` con ``OPENAI_API_KEY`` (opcional: ``LANGSMITH_*`` para ver las trazas).
* Paquetes: ``langchain``, ``langchain-openai``, ``langgraph``,
  ``langchain-mcp-adapters``, ``mcp``, ``sqlalchemy``, ``python-dotenv``
  (todos en ``requirements.txt``).
* ``resources/Chinook.db`` y ``sql_db.py`` en la raíz del curso. Si falta la base
  de datos, las demos que la necesitan se omiten con un mensaje.
* Demo ``mcp``: ``uvx`` (viene con ``uv``) para usar el servidor de hora del
  curso. Si no está, se usa el servidor MCP propio de este mismo archivo.

Uso (desde cualquier carpeta)
-----------------------------
    python 01-Modulo-1-Ejemplo-Final.py                 # todas las demos
    python 01-Modulo-1-Ejemplo-Final.py lista           # muestra las demos
    python 01-Modulo-1-Ejemplo-Final.py sql memoria     # solo esas demos
    python 01-Modulo-1-Ejemplo-Final.py sql --pregunta "¿Cuántos clientes hay?"
    python 01-Modulo-1-Ejemplo-Final.py mcp-local       # MCP con el servidor propio
    python 01-Modulo-1-Ejemplo-Final.py --servidor-mcp  # (interno) arranca ese servidor
"""

import argparse
import asyncio
import shutil
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Literal, Optional

# Carpeta raíz del curso (contiene resources/ y sql_db.py). Los ejemplos viven en
# una subcarpeta, así que se calcula desde la ubicación de ESTE archivo: funciona
# igual lo ejecutes desde donde lo ejecutes.
RAIZ_CURSO = Path(__file__).resolve().parent.parent
RUTA_CHINOOK = RAIZ_CURSO / "resources" / "Chinook.db"

# ``sql_db.py`` (módulo auxiliar oficial del curso) está en la raíz del curso.
if str(RAIZ_CURSO) not in sys.path:
    sys.path.insert(0, str(RAIZ_CURSO))

from dotenv import load_dotenv  # noqa: E402
from langchain.agents import create_agent  # noqa: E402
from langchain.agents.middleware import (  # noqa: E402
    HumanInTheLoopMiddleware,
    ModelRequest,
    dynamic_prompt,
)
from langchain.tools import tool  # noqa: E402
from langchain_core.messages import HumanMessage  # noqa: E402
from langgraph.checkpoint.memory import InMemorySaver  # noqa: E402
from langgraph.config import get_stream_writer  # noqa: E402
from langgraph.runtime import get_runtime  # noqa: E402
from langgraph.types import Command  # noqa: E402
from pydantic import BaseModel  # noqa: E402
from typing_extensions import TypedDict  # noqa: E402

from sql_db import SQLDatabase  # noqa: E402

load_dotenv()  # OPENAI_API_KEY, LANGSMITH_*… (busca el .env hacia arriba)

# En Windows la consola puede no admitir los emojis o símbolos que a veces
# devuelve el modelo: forzamos UTF-8 (y sustituimos lo imposible) para no fallar.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Los servidores MCP por stdio lanzan subprocesos; en Windows hace falta el
# ProactorEventLoop (Lección 5).
if sys.platform == "win32":
    if not isinstance(asyncio.get_event_loop_policy(), asyncio.WindowsProactorEventLoopPolicy):
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

# =============================================================================
# MODELO (se cambia en UNA sola línea)
# =============================================================================
# El curso usa modelos de OpenAI y, según el laboratorio, gpt-5-nano, gpt-5-mini
# o gpt-5 (el curso avisa de que otro modelo puede dar resultados distintos).
# Aquí se usa uno solo para todo el programa.
#
# Alternativa DeepSeek (requiere ``pip install langchain-deepseek`` y
# DEEPSEEK_API_KEY en el .env):
#
#     from langchain.chat_models import init_chat_model
#     MODELO = init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)
#
# Límites con otro proveedor: la salida estructurada (demo_estructurada) y las
# llamadas a herramientas pueden comportarse distinto, y los modelos del curso
# para trazas/evaluación de LangSmith no cambian con esta constante.
MODELO = "openai:gpt-5-mini"


# =============================================================================
# 1. CONTEXTO Y HERRAMIENTA SQL (Lecciones 1, 6, 8 y 9)
# =============================================================================
@dataclass
class RuntimeContext:
    """Contexto de ejecución inyectado en cada invocación (Lecciones 1, 6 y 8).

    Attributes:
        db: Base de datos a la que accede la herramienta ``execute_sql``.
        is_employee: ``True`` si quien pregunta es empleado (Lección 8); decide
            si el prompt dinámico limita las tablas accesibles.
    """

    db: SQLDatabase
    is_employee: bool = True


@tool
def execute_sql(query: str) -> str:
    """Ejecuta un comando SQLite y devuelve el resultado."""
    # get_runtime devuelve el «runtime» del agente; su contexto lleva la base de datos.
    runtime = get_runtime(RuntimeContext)
    db = runtime.context.db

    try:
        return db.run(query)
    except Exception as e:  # el error vuelve al modelo para que corrija el SQL
        return f"Error: {e}"


@tool
def contar_filas(tabla: str) -> str:
    """Cuenta las filas de una tabla de la base de datos (emite progreso por streaming).

    Args:
        tabla: Nombre exacto de la tabla.
    """
    # Lección 3: el «stream writer» emite datos propios al modo ``custom``.
    escribir = get_stream_writer()
    db = get_runtime(RuntimeContext).context.db

    escribir(f"Buscando datos de la tabla: {tabla}")
    if tabla not in db.get_usable_table_names():  # evita inyectar SQL con el nombre
        return f"Error: la tabla «{tabla}» no existe."
    resultado = db.run(f'SELECT COUNT(*) FROM "{tabla}"')   # p. ej. "[(347,)]"
    escribir(f"Datos obtenidos de la tabla: {tabla}")
    return f"Resultado de COUNT(*) en la tabla {tabla}: {resultado}"


PLANTILLA_PROMPT = """Eres un analista de SQLite cuidadoso. Responde siempre en español de España.

Reglas:
- Piensa paso a paso.
- Cuando necesites datos, llama a la herramienta `execute_sql` con UNA sola consulta SELECT.
- Solo lectura; nada de INSERT/UPDATE/DELETE/ALTER/DROP/CREATE/REPLACE/TRUNCATE.
- Limita la salida a 5 filas salvo que el usuario pida expresamente otra cosa.
{limites_tablas}
- Si la herramienta devuelve 'Error:', revisa el SQL e inténtalo de nuevo.
- Prefiere listas de columnas explícitas; evita SELECT *.
"""

# Prompt fijo (sin límites de tablas) para las demos que no son dinámicas.
PROMPT_SISTEMA = PLANTILLA_PROMPT.format(limites_tablas="")

# Lección 9: el prompt añade qué hacer si el rechazo dice que la BD está fuera de línea.
PROMPT_HITL = PROMPT_SISTEMA + (
    "- Si la base de datos está fuera de línea, pide al usuario que lo intente "
    "más tarde, sin más comentarios.\n"
)


# =============================================================================
# 2. UTILIDADES
# =============================================================================
def titulo(texto: str) -> None:
    """Imprime un título de sección legible."""
    print(f"\n===== {texto} =====")


def abrir_bd() -> Optional[SQLDatabase]:
    """Abre Chinook.db desde ``resources/``; devuelve ``None`` si no existe."""
    if not RUTA_CHINOOK.exists():
        print(f"⚠️  Falta {RUTA_CHINOOK}: se omite esta demo (ver 00-Bienvenida).")
        return None
    # as_posix(): la URI de SQLAlchemy usa barras normales también en Windows.
    return SQLDatabase.from_uri(f"sqlite:///{RUTA_CHINOOK.as_posix()}")


def mostrar_pasos(agent, pregunta: str, contexto: Optional[RuntimeContext] = None,
                  config: Optional[dict] = None) -> None:
    """Lanza una pregunta con ``stream_mode="values"`` e imprime cada paso.

    Args:
        agent: Agente creado con ``create_agent``.
        pregunta: Texto de la pregunta del usuario.
        contexto: Contexto de ejecución (``RuntimeContext``) o ``None``.
        config: Configuración de la invocación (por ejemplo, ``thread_id``).
    """
    for step in agent.stream(
        {"messages": [{"role": "user", "content": pregunta}]},
        config,
        context=contexto,
        stream_mode="values",
    ):
        step["messages"][-1].pretty_print()


def crear_agente_sql(**kwargs):
    """Crea el agente SQL base de las Lecciones 1, 6 y 9.

    Args:
        **kwargs: Argumentos extra de ``create_agent`` (``checkpointer``,
            ``middleware``, ``system_prompt``…). Si no se da ``system_prompt``
            se usa el prompt estándar.

    Returns:
        El agente compilado.
    """
    kwargs.setdefault("system_prompt", PROMPT_SISTEMA)
    return create_agent(
        model=MODELO,
        tools=[execute_sql],
        context_schema=RuntimeContext,
        **kwargs,
    )


# =============================================================================
# 3. DEMOS
# =============================================================================
def demo_sql(pregunta: Optional[str] = None) -> None:
    """Lección 1: agente SQL rápido (bucle ReAct con una sola herramienta).

    Args:
        pregunta: Pregunta propia; si es ``None`` se usan las del curso.
    """
    titulo("Lección 1 · Agente SQL rápido (create_agent + execute_sql)")
    db = abrir_bd()
    if db is None:
        return
    agent = crear_agente_sql()
    # El agente NO conoce el esquema: lo descubre con consultas y se autocorrige.
    preguntas = [pregunta] if pregunta else [
        "¿Qué tabla tiene el mayor número de registros?",
        "¿Qué género tiene de media las pistas más largas?",
    ]
    for p in preguntas:
        print(f"\n--- Pregunta: {p}")
        mostrar_pasos(agent, p, RuntimeContext(db=db))


def demo_mensajes() -> None:
    """Lección 2: tipos y formatos de mensaje, ToolMessage y metadatos."""
    titulo("Lección 2 · Modelos y mensajes")

    # 1) Mensaje humano como objeto. El último mensaje del resultado es un AIMessage.
    agent = create_agent(model=MODELO, system_prompt="Eres un comediante full stack")
    result = agent.invoke({"messages": [HumanMessage("Hola, ¿qué tal estás?")]})
    print("Respuesta:", result["messages"][-1].content)
    print("Tipo del último mensaje:", type(result["messages"][-1]).__name__)
    for msg in result["messages"]:
        print(f"  {msg.type}: {msg.content}")

    # 2) Formatos alternativos: la cadena de system_prompt es un SystemMessage;
    #    una cadena en «messages» es un HumanMessage; también valen diccionarios.
    agent = create_agent(model=MODELO, system_prompt="Eres un poeta deportivo muy escueto.")
    result = agent.invoke({"messages": "Háblame del béisbol"})
    print("\nCon cadena:", result["messages"][-1].content)
    result = agent.invoke(
        {"messages": {"role": "user", "content": "Escribe un haiku sobre los velocistas"}}
    )
    print("Con diccionario:", result["messages"][-1].content)

    # 3) Una herramienta genera mensajes de tipo ToolMessage.
    agent = create_agent(
        model=MODELO,
        tools=[check_haiku_lines],
        system_prompt="Eres un poeta deportivo que solo escribe haikus. Siempre revisas tu trabajo.",
    )
    result = agent.invoke({"messages": "Escríbeme un poema, por favor"})
    print("\nTotal de mensajes:", len(result["messages"]))
    for msg in result["messages"]:
        msg.pretty_print()

    # 4) Metadatos del último mensaje de IA.
    print("\nusage_metadata:", result["messages"][-1].usage_metadata)
    print("response_metadata:", result["messages"][-1].response_metadata)


@tool
def check_haiku_lines(text: str):
    """Comprueba si el texto del haiku tiene exactamente 3 líneas.

    Args:
        text: El haiku completo, con un salto de línea entre versos.

    Returns:
        Un mensaje que indica si el haiku es correcto o cuántas líneas tiene.
    """
    # Divide el texto en líneas, ignorando espacios y líneas vacías.
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    print(f"Comprobando el haiku, tiene {len(lines)} líneas:\n {text}")

    if len(lines) != 3:
        return f"¡Incorrecto! Este haiku tiene {len(lines)} líneas. Un haiku debe tener exactamente 3."
    return "Correcto, este haiku tiene 3 líneas."


def demo_streaming() -> None:
    """Lección 3: modos de streaming ``values``, ``messages`` y ``custom``."""
    titulo("Lección 3 · Streaming")
    db = abrir_bd()
    if db is None:
        return

    # invoke: el resultado llega de golpe, sin streaming.
    comediante = create_agent(model=MODELO, system_prompt="Eres un comediante full stack")
    resultado = comediante.invoke({"messages": [{"role": "user", "content": "Cuéntame un chiste"}]})
    print("invoke (de golpe):", resultado["messages"][-1].content)

    # values: el estado completo tras cada paso del bucle del agente.
    print("\n--- stream_mode='values'")
    for step in comediante.stream(
        {"messages": [{"role": "user", "content": "Cuéntame un chiste de padres"}]},
        stream_mode="values",
    ):
        step["messages"][-1].pretty_print()

    # messages: token a token, con la mínima latencia (ideal para chatbots).
    print("\n--- stream_mode='messages'")
    for token, metadata in comediante.stream(
        {"messages": [{"role": "user", "content": "Escribe un poema apto para toda la familia."}]},
        stream_mode="messages",
    ):
        print(f"{token.content}", end="")
    print()

    # custom: datos propios emitidos desde una herramienta con get_stream_writer.
    # Con varios modos a la vez, cada trozo es una tupla (modo, contenido).
    print("\n--- stream_mode=['values', 'custom']")
    agent = create_agent(model=MODELO, tools=[contar_filas], context_schema=RuntimeContext)
    for modo, contenido in agent.stream(
        {"messages": [{"role": "user", "content": "¿Cuántas filas tiene la tabla Album?"}]},
        context=RuntimeContext(db=db),
        stream_mode=["values", "custom"],
    ):
        if modo == "custom":
            print("[custom]", contenido)       # progreso de la herramienta
        else:
            contenido["messages"][-1].pretty_print()


@tool(
    "calculator",
    parse_docstring=True,
    description=(
        "Realiza operaciones aritméticas básicas con dos números reales. "
        # (En el cuaderno original falta el espacio entre las dos frases.)
        "Úsala siempre que haya operaciones con cualquier número, aunque sean enteros."
    ),
)
def real_number_calculator(
    a: float, b: float, operation: Literal["add", "subtract", "multiply", "divide"]
) -> float:
    """Realiza operaciones aritméticas básicas con dos números reales.

    Args:
        a (float): El primer número.
        b (float): El segundo número.
        operation (Literal["add", "subtract", "multiply", "divide"]):
            La operación aritmética que se realizará.

            - `"add"`: devuelve la suma de `a` y `b`.
            - `"subtract"`: devuelve el resultado de `a - b`.
            - `"multiply"`: devuelve el producto de `a` y `b`.
            - `"divide"`: devuelve el resultado de `a / b`. Falla si `b` es cero.

    Returns:
        float: El resultado numérico de la operación indicada.

    Raises:
        ValueError: Si la operación no es válida o se intenta dividir entre cero.
    """
    print("🧮  Invocando la calculadora")
    if operation == "add":
        return a + b
    elif operation == "subtract":
        return a - b
    elif operation == "multiply":
        return a * b
    elif operation == "divide":
        if b == 0:
            raise ValueError("No se permite dividir entre cero.")
        return a / b
    else:
        raise ValueError(f"Operación no válida: {operation}")


def demo_herramientas() -> None:
    """Lección 4: la descripción de la herramienta decide si el modelo la usa."""
    titulo("Lección 4 · Herramientas")

    # El LLM ve el nombre, la descripción y los argumentos (con sus tipos y
    # descripciones, extraídos del docstring por parse_docstring=True).
    print("Nombre:", real_number_calculator.name)
    print("Descripción:", real_number_calculator.description)
    print("Argumentos:", real_number_calculator.args)

    agent = create_agent(
        model=MODELO,
        tools=[real_number_calculator],
        system_prompt="Eres un asistente útil. Responde en español de España.",
    )
    for operacion in ("3.1125 * 4.1234", "3 * 4", "3.0 * 4.0"):
        result = agent.invoke(
            {"messages": [{"role": "user", "content": f"¿Cuánto es {operacion}?"}]}
        )
        print(f"{operacion} ->", result["messages"][-1].content)


def servidor_mcp() -> None:
    """Arranca un servidor MCP propio por stdio (modo ``--servidor-mcp``).

    Sustituye al servidor de hora del curso (``mcp-server-time``) cuando no hay
    ``uvx`` o se pide ``mcp-local``. Solo ofrece la herramienta ``get_current_time``.
    """
    from datetime import datetime
    from zoneinfo import ZoneInfo

    from mcp.server.fastmcp import FastMCP

    servidor = FastMCP("hora-local")

    @servidor.tool()
    def get_current_time(timezone: str = "Europe/Madrid") -> str:
        """Devuelve la fecha y la hora actuales en la zona horaria IANA indicada.

        Args:
            timezone: Zona horaria IANA, por ejemplo ``America/Los_Angeles``.
        """
        try:
            ahora = datetime.now(ZoneInfo(timezone))
        except Exception as e:
            return f"Error: zona horaria no válida «{timezone}» ({e})"
        return f"{ahora:%Y-%m-%d %H:%M:%S} ({timezone})"

    servidor.run(transport="stdio")  # stdout queda reservado al protocolo MCP


def conexion_mcp(local: bool) -> Dict[str, dict]:
    """Construye la configuración de conexiones de ``MultiServerMCPClient``.

    Args:
        local: ``True`` fuerza el servidor MCP propio de este archivo.

    Returns:
        Diccionario de conexiones (nombre del servidor -> configuración stdio).
    """
    uvx = None if local else shutil.which("uvx")
    if uvx is None:
        print("(Usando el servidor MCP propio de este archivo: solo get_current_time.)")
        return {
            "time": {
                "transport": "stdio",
                "command": sys.executable,
                "args": [str(Path(__file__).resolve()), "--servidor-mcp"],
            }
        }
    # Servidor oficial de hora del curso. Se pasa la ruta absoluta de uvx (evita
    # diferencias de búsqueda del ejecutable en Windows).
    return {
        "time": {
            "transport": "stdio",
            "command": uvx,
            "args": [
                "--cache-dir",
                str(Path(tempfile.gettempdir()) / "mcp-uv-cache"),
                # mcp-server-time (mcp>=1.23.0, sin límite superior) falla con
                # mcp 2.0.0+, que renombró McpError a MCPError:
                # https://github.com/modelcontextprotocol/servers/issues/4570
                "--with",
                "mcp<2",
                "mcp-server-time",
            ],
        }
    }


async def _demo_mcp(local: bool) -> None:
    """Cuerpo asíncrono de la Lección 5 (las herramientas MCP son asíncronas)."""
    from langchain_mcp_adapters.client import MultiServerMCPClient

    mcp_client = MultiServerMCPClient(conexion_mcp(local))
    # Las descripciones de las herramientas se piden al servidor MCP.
    mcp_tools = await mcp_client.get_tools()
    print(f"Cargadas {len(mcp_tools)} herramientas MCP: {[t.name for t in mcp_tools]}")

    agent_with_mcp = create_agent(
        model=MODELO,
        tools=mcp_tools,
        system_prompt="Eres un asistente útil. Responde en español de España.",
    )
    # ainvoke (no invoke): la ejecución ocurre en el servidor MCP, vía E/S asíncrona.
    result = await agent_with_mcp.ainvoke(
        {"messages": [{"role": "user", "content": "¿Qué hora es ahora mismo en San Francisco?"}]}
    )
    for msg in result["messages"]:
        msg.pretty_print()


def demo_mcp(local: bool = False) -> None:
    """Lección 5: herramientas de un servidor MCP.

    Args:
        local: ``True`` usa el servidor MCP propio en vez del ``mcp-server-time``.
    """
    titulo("Lección 5 · Herramientas con MCP" + (" (servidor propio)" if local else ""))
    asyncio.run(_demo_mcp(local))


def demo_memoria() -> None:
    """Lección 6: sin memoria el agente olvida; con ``InMemorySaver`` recuerda."""
    titulo("Lección 6 · Memoria a corto plazo")
    db = abrir_bd()
    if db is None:
        return
    contexto = RuntimeContext(db=db)
    primera = "Soy Frank Harris. ¿Cuál fue el total de mi última factura?"
    seguimiento = "¿Cuáles fueron los títulos?"

    print("\n--- SIN memoria: el seguimiento no tiene de qué hablar")
    sin_memoria = crear_agente_sql()
    mostrar_pasos(sin_memoria, primera, contexto)
    mostrar_pasos(sin_memoria, seguimiento, contexto)

    print("\n--- CON memoria (checkpointer + thread_id): el seguimiento sí se entiende")
    con_memoria = crear_agente_sql(checkpointer=InMemorySaver())
    config = {"configurable": {"thread_id": "1"}}   # un hilo = una conversación
    mostrar_pasos(con_memoria, primera, contexto, config)
    mostrar_pasos(con_memoria, seguimiento, contexto, config)


class ContactInfoDict(TypedDict):
    """Salida estructurada como ``TypedDict``: el resultado es un diccionario."""

    name: str
    email: str
    phone: str


class ContactInfoModel(BaseModel):
    """Salida estructurada como modelo de Pydantic: el resultado es una instancia validada."""

    name: str
    email: str
    phone: str


def demo_estructurada() -> None:
    """Lección 7: respuesta en un formato definido con ``response_format``."""
    titulo("Lección 7 · Salida estructurada")
    conversacion = (
        "Hemos hablado con John Doe. Trabaja en Example. Su número es, a ver, "
        "cinco, cinco, cinco, uno dos tres, cuatro, cinco, seis siete. ¿Lo has "
        "pillado? Y su correo era john arroba example.com. Quería pedir 50 cajas "
        "de cereales Captain Crunch."
    )
    for esquema in (ContactInfoDict, ContactInfoModel):
        agent = create_agent(model=MODELO, response_format=esquema)
        result = agent.invoke({"messages": [{"role": "user", "content": conversacion}]})
        # La respuesta estructurada va aparte de los mensajes.
        respuesta = result["structured_response"]
        print(f"{esquema.__name__} -> {type(respuesta).__name__}: {respuesta}")


@dynamic_prompt
def dynamic_system_prompt(request: ModelRequest) -> str:
    """Genera el prompt de sistema según el contexto de ejecución (Lección 8).

    Args:
        request: Petición al modelo; ``request.runtime.context`` es el contexto.

    Returns:
        El prompt, con límites de tablas si el usuario no es empleado.
    """
    if not request.runtime.context.is_employee:
        limites_tablas = "- Limita el acceso a estas tablas: Album, Artist, Genre, Playlist, PlaylistTrack, Track."
    else:
        limites_tablas = ""
    return PLANTILLA_PROMPT.format(limites_tablas=limites_tablas)


def demo_dinamico() -> None:
    """Lección 8: el mismo agente, dos prompts distintos según ``is_employee``."""
    titulo("Lección 8 · Prompt dinámico (middleware)")
    db = abrir_bd()
    if db is None:
        return
    agent = create_agent(
        model=MODELO,
        tools=[execute_sql],
        middleware=[dynamic_system_prompt],   # sin system_prompt: lo genera el middleware
        context_schema=RuntimeContext,
    )
    pregunta = "¿Cuál es la compra más cara de Frank Harris?"
    for es_empleado in (False, True):
        print(f"\n--- is_employee={es_empleado}")
        mostrar_pasos(agent, pregunta, RuntimeContext(db=db, is_employee=es_empleado))


def imprimir_interrupcion(result: dict) -> None:
    """Imprime en rojo la descripción de la acción que espera aprobación.

    Args:
        result: Resultado de ``agent.invoke`` que contiene ``__interrupt__``.
    """
    descripcion = result["__interrupt__"][-1].value["action_requests"][-1]["description"]
    print(f"\033[1;3;31m{80 * '-'}\033[0m")
    print(f"\033[1;3;31m Interrupción: {descripcion}\033[0m")


def demo_hitl() -> None:
    """Lección 9: pausar antes de ``execute_sql`` y reanudar con una decisión humana."""
    titulo("Lección 9 · Human-in-the-loop (middleware)")
    db = abrir_bd()
    if db is None:
        return
    contexto = RuntimeContext(db=db)
    agent = crear_agente_sql(
        system_prompt=PROMPT_HITL,
        checkpointer=InMemorySaver(),   # imprescindible para poder reanudar
        middleware=[
            HumanInTheLoopMiddleware(
                interrupt_on={"execute_sql": {"allowed_decisions": ["approve", "reject"]}},
                description_prefix="La ejecución de la herramienta requiere aprobación",
            ),
        ],
    )
    pregunta = "¿Cuáles son los nombres de todos los empleados?"

    print("\n--- Caso 1: el humano RECHAZA la llamada")
    config = {"configurable": {"thread_id": "1"}}
    result = agent.invoke({"messages": [{"role": "user", "content": pregunta}]},
                          config=config, context=contexto)
    if "__interrupt__" in result:
        imprimir_interrupcion(result)
        result = agent.invoke(
            Command(resume={"decisions": [{"type": "reject", "message": "La base de datos está fuera de línea."}]}),
            config=config,   # mismo thread_id para reanudar la conversación pausada
            context=contexto,
        )
    print(result["messages"][-1].content)

    print("\n--- Caso 2: el humano APRUEBA todas las llamadas")
    config = {"configurable": {"thread_id": "2"}}
    result = agent.invoke({"messages": [{"role": "user", "content": pregunta}]},
                          config=config, context=contexto)
    while "__interrupt__" in result:     # puede haber varias interrupciones seguidas
        imprimir_interrupcion(result)
        result = agent.invoke(
            Command(resume={"decisions": [{"type": "approve"}]}),
            config=config,
            context=contexto,   # al reanudar se vuelve a pasar el contexto
        )
    for msg in result["messages"]:
        msg.pretty_print()


# =============================================================================
# 4. PUNTO DE ENTRADA
# =============================================================================
DEMOS: Dict[str, Callable[..., None]] = {
    "sql": demo_sql,
    "mensajes": demo_mensajes,
    "streaming": demo_streaming,
    "herramientas": demo_herramientas,
    "mcp": demo_mcp,
    "memoria": demo_memoria,
    "estructurada": demo_estructurada,
    "dinamico": demo_dinamico,
    "hitl": demo_hitl,
}


def listar_demos() -> None:
    """Muestra las demos disponibles."""
    print("Demos disponibles (sin argumentos se ejecutan todas):")
    for nombre, funcion in DEMOS.items():
        print(f"  {nombre:<13} {(funcion.__doc__ or '').strip().splitlines()[0]}")
    print("  mcp-local     Lección 5 con el servidor MCP propio (sin uvx)")


def main(argv: Optional[List[str]] = None) -> int:
    """Interpreta los argumentos y ejecuta las demos pedidas.

    Args:
        argv: Argumentos (por defecto, ``sys.argv[1:]``).

    Returns:
        Código de salida: 0 si todas las demos terminan bien, 1 si alguna falla.
    """
    parser = argparse.ArgumentParser(description="Ejemplo final · Quickstart LangChain Essentials")
    parser.add_argument("demos", nargs="*", help="Demos a ejecutar (o 'lista'); vacío = todas")
    parser.add_argument("--pregunta", help="Pregunta propia para la demo 'sql'")
    parser.add_argument("--servidor-mcp", action="store_true", help="(interno) arranca el servidor MCP propio")
    args = parser.parse_args(argv)

    if args.servidor_mcp:
        servidor_mcp()
        return 0
    if args.demos == ["lista"]:
        listar_demos()
        return 0

    pedidas = args.demos or list(DEMOS)
    desconocidas = [d for d in pedidas if d not in DEMOS and d != "mcp-local"]
    if desconocidas:
        print(f"Demo desconocida: {desconocidas}. Usa 'lista' para ver las disponibles.")
        return 2

    fallos = 0
    for nombre in pedidas:
        try:
            if nombre == "sql":
                demo_sql(args.pregunta)
            elif nombre == "mcp-local":
                demo_mcp(local=True)
            else:
                DEMOS[nombre]()
        except Exception as e:  # una demo que falla no impide ejecutar las demás
            fallos += 1
            print(f"❌ La demo «{nombre}» ha fallado: {type(e).__name__}: {e}")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
```

### Cómo ejecutarlo

Con el entorno del proyecto activado, desde **cualquier** carpeta:

| Comando | Qué hace | Coste / requisitos |
|---|---|---|
| `python 01-Modulo-1-Ejemplo-Final.py lista` | Muestra las demos | ninguno |
| `python 01-Modulo-1-Ejemplo-Final.py sql` | Lección 1 | OpenAI + `Chinook.db` |
| `python 01-Modulo-1-Ejemplo-Final.py sql --pregunta "¿Cuántos clientes hay?"` | Lección 1 con tu pregunta | OpenAI + `Chinook.db` |
| `python 01-Modulo-1-Ejemplo-Final.py mensajes streaming herramientas` | Lecciones 2, 3 y 4 | OpenAI (la 3 necesita `Chinook.db`) |
| `python 01-Modulo-1-Ejemplo-Final.py mcp` | Lección 5 con el servidor de hora del curso | OpenAI + `uvx` |
| `python 01-Modulo-1-Ejemplo-Final.py mcp-local` | Lección 5 con el servidor propio | OpenAI |
| `python 01-Modulo-1-Ejemplo-Final.py memoria estructurada dinamico hitl` | Lecciones 6 a 9 | OpenAI (menos la 7: sin base de datos) |
| `python 01-Modulo-1-Ejemplo-Final.py` | Todas las demos | OpenAI + `Chinook.db`; varias llamadas al modelo |

🔍 **Qué verás:** títulos `===== … =====` y los mensajes impresos con `pretty_print`; si una demo falla, el programa lo avisa con ❌ y sigue con las demás (código de salida 1 si hubo fallos).

⚠️ Si falta `resources/Chinook.db`, las demos que la necesitan se **omiten** con un aviso.
⚠️ El bloque de `asyncio.WindowsProactorEventLoopPolicy` del código solo actúa en Windows nativo; en WSL no hace nada.
⚠️ **Estado de validación:** el código embebido es idéntico al `.py` y todos los bloques se analizan sin errores de sintaxis; el ejemplo **no se ha ejecutado** aquí (sin claves ni `Chinook.db`): no-probado.

---

## Fuentes

- **Del curso:** transcripciones oficiales de las lecciones L1–L9 y de los vídeos de introducción y conclusión; cuadernos `L1_fast_agent.ipynb` … `L9_HITL.ipynb` del repositorio `langchain-ai/lca-langchainV1-essentials` (carpeta `python/`).
- **Documentación oficial consultada:** ninguna adicional (no hay apartados 📘).
- **Issue citado en el código:** <https://github.com/modelcontextprotocol/servers/issues/4570>
- **Siguiente:** el siguiente curso de la carpeta raíz.

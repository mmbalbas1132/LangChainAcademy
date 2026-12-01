# Módulo 1 · LangChain Essentials (Python)

> **Curso:** Quickstart - LangChain Essentials - Python (LangChain Academy)
> **Fuentes:** vídeos y notebooks de las lecciones L1–L9, transcripciones oficiales (`Course-Transcripts.txt`) y repositorio `langchain-ai/lca-langchainV1-essentials` (carpeta `python/`).
> **Nota de fidelidad:** el código es el de los notebooks del repositorio, **sin modificar**. Las explicaciones están resumidas a partir de los vídeos y notebooks; las transcripciones están traducidas al español. Nada de lo que aparece está inventado; las diferencias entre el vídeo y la versión actual del notebook se indican donde existen.

## Índice

| # | Lección | Notebook |
|---|---------|----------|
| 1 | [Fast Agent — construye un agente SQL rápido](#lección-1) | `L1_fast_agent.ipynb` |
| 2 | [Modelos y mensajes](#lección-2) | `L2_messages.ipynb` |
| 3 | [Streaming](#lección-3) | `L3_streaming.ipynb` |
| 4 | [Herramientas](#lección-4) | `L4_tools.ipynb` |
| 5 | [Herramientas con MCP](#lección-5) | `L5_tools_with_mcp.ipynb` |
| 6 | [Memoria](#lección-6) | `L6_memory.ipynb` |
| 7 | [Salida estructurada](#lección-7) | `L7_structuredOutput.ipynb` |
| 8 | [Prompt dinámico (middleware)](#lección-8) | `L8_dynamic.ipynb` |
| 9 | [Human-in-the-loop (middleware)](#lección-9) | `L9_HITL.ipynb` |
| — | Introducción y Conclusión | solo vídeo (transcripción incluida) |

---

## Introducción del curso (vídeo)
<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático.

**Sydney:** Te damos la bienvenida a LangChain Essentials. Gracias por unirte al curso. En este curso aprenderás a usar LangChain para construir una aplicación basada en agentes y, por el camino, muchos de los bloques básicos que ofrece LangChain. Pero primero, ¿por qué usar LangChain? La biblioteca de código abierto LangChain es una forma muy popular de construir aplicaciones con LLM.

El mes pasado tuvimos más de 80 millones de descargas y la mejoramos constantemente. Un gran motivo para muchos usuarios es la independencia del modelo. Cada proveedor de LLM tiene una API propia y esas APIs se actualizan con frecuencia. Con LangChain puedes construir tu aplicación y cambiar entre proveedores y modelos sin reescribir código. Hemos añadido recientemente un agente fácil de usar que es la pieza central de este curso.

Este agente está construido sobre LangGraph, lo que le da ejecución duradera, persistencia y más. El agente en sí se ha diseñado para ser extremadamente flexible. En particular, admite lo que llamamos *middleware*, que te permite personalizar tu agente según tus necesidades. Verás más sobre esto durante el curso.

En el curso empezaremos con una aplicación agéntica sencilla y construiremos sobre ella a medida que exploramos las capacidades del agente y de LangChain. Aprenderás sobre bloques básicos como modelos, mensajes, memoria y herramientas. Usarás el agente y lo mejorarás con middleware, lo que te permitirá añadir *prompts* dinámicos y selección dinámica de modelo, adaptando el prompt y el modelo a condiciones cambiantes.

Aprenderás a añadir código propio antes y después de las llamadas al modelo y a las herramientas. También usarás LangSmith y Studio, una herramienta de visibilidad diseñada específicamente para agentes con estado. Empecemos.

</details>

---

<a id="lección-1"></a>
## Lección 1 · Fast Agent — construye un agente SQL rápido

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático.

**Sydney:** Este curso se divide en tres partes principales. Primero, trabajarás con una demostración básica de agente construyendo un agente SQL en unas pocas líneas de código. Después hablaremos de los fundamentos de los agentes de LangChain, como trabajar con mensajes y el *streaming* desde los LLM. Por último, veremos las muchas formas de personalizar tu agente; en particular, usando middleware para añadir funciones predefinidas o propias.

LangChain pone ahora el énfasis en los agentes, con un nuevo agente ReAct. ReAct significa *Reasoning and Acting* (razonar y actuar). Los agentes ReAct funcionan en bucle. Empieza cuando un modelo recibe una petición. Primero razona sobre ella. Luego usa herramientas para actuar. Las herramientas devuelven observaciones. En ese punto, el LLM puede razonar de nuevo y decidir si puede responder a la petición con un resultado final, o bien tomar más acciones y continuar el bucle de llamadas a herramientas. Como verás en la demostración, este bucle puede ser eficaz durante muchos ciclos.

El nuevo agente está construido con LangGraph por debajo, que aporta persistencia y durabilidad, *streaming*, interrupciones, trazabilidad y despliegue. Lo mejor del nuevo agente ReAct es que es rápido de construir, como verás en el primer laboratorio.

Un vistazo rápido a este laboratorio, que usaremos durante todo el curso: construirás un agente que puede explorar la base de datos SQLite Chinook (de la biblioteca LangChain Community). Le darás una única herramienta que puede ejecutar comandos SQL. El agente debe descubrir el esquema, programar los comandos SQL y comprobar los resultados. Algo divertido es observar qué ocurre cuando el modelo genera comandos incorrectos. ¡Empecemos!

En este primer laboratorio construiremos un agente SQL con unas pocas líneas de código. Primero, la preparación. Importamos la abstracción de base de datos SQL de LangChain Community y cargamos la base de datos Chinook. Hacemos un poco de configuración definiendo un contexto de ejecución (*runtime context*) que tiene acceso a nuestra instancia de base de datos, de modo que el agente y las herramientas puedan acceder a ella.

Ahora definimos nuestra herramienta `execute_sql`. Fíjate en que usamos la función `get_runtime` para obtener la información del contexto de ejecución, que lleva adjunta la base de datos. Ejecutamos la consulta y devolvemos un error si lo hay.

A continuación definimos un *system prompt* que establece el comportamiento del agente. Primero le damos unas indicaciones generales y luego un par de reglas para que se ejecute bien. Una regla especialmente útil es que, si la herramienta devuelve un error, pedimos al modelo que revise el SQL generado y lo intente de nuevo.

Creamos el agente con la primitiva `create_agent` de `langchain.agents`. Le pasamos un modelo (en este caso GPT-5 de OpenAI), las herramientas (solo nuestra `execute_sql`), el *system prompt* y el esquema de contexto de ejecución usado para acceder a la base de datos.

Esta es una vista general del bucle del agente ReAct: vemos el modelo y las herramientas en un bucle, y que el modelo puede salir hacia el final cuando termina de llamar a herramientas.

Ahora ejecutamos algunas consultas. Primero, observa que el agente no tiene acceso al esquema de la base de datos, así que debe descubrirlo por su cuenta mediante consultas SQL. Esto significa que puede cometer errores. Al devolver los mensajes de error, el agente puede autocorregir sus consultas. Otras notas: invocamos el agente con `agent.stream` y usamos `pretty_print` para mostrar los mensajes y el historial de conversación de forma legible. Y el agente no recuerda el esquema entre invocaciones; veremos más adelante cómo controlarlo con memoria.

Primera pregunta: «¿Qué tabla tiene el mayor número de registros?». Vemos un mensaje humano (la pregunta), luego un mensaje de IA con la llamada a `execute_sql` pidiendo las tablas disponibles. La herramienta devuelve la lista de tablas. Después, otro mensaje de IA llama a `execute_sql` para contar las filas de cada tabla y seleccionar la de mayor número. El mensaje de la herramienta muestra la tabla `PlaylistTrack` con 8.715 filas, y el mensaje final de IA lo expresa en una frase inteligible.

Siguiente consulta: «¿Qué género tiene de media las pistas más largas?». Vemos el mensaje humano y una llamada a `execute_sql`, pero ¡vaya!, hay un error por SQL inválido: no existe la tabla `genres`. Recordemos que el agente no tiene acceso al esquema y no recuerda las tablas de la consulta anterior. Vemos entonces otra llamada pidiendo los nombres de las tablas, el resultado, y una consulta correcta sobre los géneros con las pistas más largas. El resultado muestra «Sci-Fi & Fantasy», y de nuevo el modelo lo convierte en una frase útil.

Una última consulta: pedir al agente que liste todas las tablas. Es sencilla: vemos la llamada correcta de la herramienta con las ya conocidas tablas y un listado resumido.

A continuación, prueba tus propias consultas. Vamos a probarlo en el depurador de agentes (Studio). Aquí ves la representación gráfica clásica de nuestro agente, con el bucle de modelo y herramientas. Preguntamos: «¿Conoces a un cliente llamado Frank Harris?». El modelo llama a `execute_sql`, que devuelve un resultado; luego hace otra llamada con otro resultado. Finalmente la respuesta nos da mucha información sobre Frank Harris. Hacemos una pregunta de seguimiento sobre sus compras recientes: vemos varias llamadas y ejecuciones de herramientas y un resultado final que resume sus facturas más recientes y algunas anteriores.

Una de las mejores cosas del depurador es que también puedes ver las cosas en modo traza (*trace*). En la segunda consulta vemos el modelo ejecutándose, las llamadas a herramientas y sus respuestas durante varias iteraciones, y el historial completo a la derecha.

Este es el código que acabas de ejecutar. En las siguientes secciones profundizaremos en cada elemento de este laboratorio: modelos, mensajes y prompts, *streaming*, herramientas y contexto de ejecución. También hablaremos de memoria y de salidas estructuradas. Empecemos por los modelos.

</details>

🔗 [https://academy.langchain.com/courses/take/langchain-essentials-python/lessons/69388275](https://academy.langchain.com/courses/take/langchain-essentials-python/lessons/69388275) (requiere sesión)

### 🎯 Objetivos
- Entender el bucle del agente ReAct (razonar → actuar → observar).
- Construir con `create_agent` un agente SQL sobre la base de datos Chinook en pocas líneas.
- Ver cómo el agente descubre el esquema y se autocorrige con los errores devueltos.
- Probar el agente en LangSmith Studio (depurador de agentes).

### 🎬 Qué dice el vídeo
- El curso tiene 3 partes: demo de agente SQL → fundamentos (mensajes, streaming, herramientas, MCP, memoria, salida estructurada) → personalización con middleware.
- El agente tiene **una sola herramienta** (`execute_sql`) y no conoce el esquema: lo descubre con consultas; si falla, el error vuelve como mensaje y se corrige.
- `create_agent` se apoya en LangGraph (persistencia, durabilidad, streaming, interrupciones, trazas, despliegue).
- El contexto de ejecución (`RuntimeContext`) inyecta la base de datos; la herramienta lo obtiene con `get_runtime`.
- Sin memoria, el agente **no recuerda** el esquema entre invocaciones.

### 💻 Código del notebook `L1_fast_agent.ipynb`

```python
from sql_db import SQLDatabase

db = SQLDatabase.from_uri("sqlite:///Chinook.db")
```

```python
from dataclasses import dataclass

from sql_db import SQLDatabase


# define context structure to support dependency injection
@dataclass
class RuntimeContext:
    db: SQLDatabase
```

```python
from langchain_core.tools import tool
from langgraph.runtime import get_runtime

@tool
def execute_sql(query: str) -> str:
    """Execute a SQLite command and return results."""
    runtime = get_runtime(RuntimeContext)
    db = runtime.context.db

    try:
        return db.run(query)
    except Exception as e:
        return f"Error: {e}"
```

```python
SYSTEM_PROMPT = """You are a careful SQLite analyst.

Rules:
- Think step-by-step.
- When you need data, call the tool `execute_sql` with ONE SELECT query.
- Read-only only; no INSERT/UPDATE/DELETE/ALTER/DROP/CREATE/REPLACE/TRUNCATE.
- Limit to 5 rows of output unless the user explicitly asks otherwise.
- If the tool returns 'Error:', revise the SQL and try again.
- Prefer explicit column lists; avoid SELECT *.
"""
```

```python
from langchain.agents import create_agent

agent = create_agent(
    model="openai:gpt-5-mini",
    tools=[execute_sql],
    system_prompt=SYSTEM_PROMPT,
    context_schema=RuntimeContext,
)
```

```python
from IPython.display import Image, display

display(Image(agent.get_graph(xray=True).draw_mermaid_png()))
```

```python
question = "Which table has the largest number of entries?"

for step in agent.stream(
    {"messages": question},
    context=RuntimeContext(db=db),
    stream_mode="values",
):
    step["messages"][-1].pretty_print()
```

```python
question = "Which genre on average has the longest tracks?"

for step in agent.stream(
    {"messages": question},
    context=RuntimeContext(db=db),
    stream_mode="values",
):
    step["messages"][-1].pretty_print()
```

```python
question = "Please list all of the tables"

for step in agent.stream(
    {"messages": question},
    context={"db": db},
    stream_mode="values",
):
    step["messages"][-1].pretty_print()
```

```python
question = "TRY YOUR OWN QUERY HERE"

for step in agent.stream(
    {"messages": question},
    context={"db": db},
    stream_mode="values",
):
    step["messages"][-1].pretty_print()
```

### 🔑 API y elementos clave
- `create_agent(model, tools, system_prompt, context_schema)`
- `get_runtime(RuntimeContext)` dentro de una herramienta
- `agent.stream(..., stream_mode="values", context=RuntimeContext(db=db))`
- Studio: `langgraph dev` (ver sección de preparación)

#### Studio (parte final de L1)
En el notebook la última celda queda vacía; el vídeo muestra el agente en el depurador. El repo incluye `python/studio/` con `langgraph.json`:

```json
{"dependencies": ["."], "graphs": {"agent2": "./sql_agent2.py:agent"}}
```
(el repo actual también incluye `"env": ".env"`). Se lanza con `cd studio && uv run langgraph dev`. Nota del propio repo: Studio no admite pasar contexto de ejecución, por lo que `sql_agent2.py` crea el agente **sin** `context_schema` y usa `db` global dentro de la herramienta.

---

<a id="lección-2"></a>
## Lección 2 · Modelos y mensajes

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático.

**Sydney:** Los modelos aportan el componente de razonamiento en ReAct. Usaremos modelos de chat. Una de las áreas en las que LangChain pone más esfuerzo es en admitir muchos modelos y proveedores: actualmente damos soporte a más de 100. Hay varias formas de especificar el modelo, como se ve abajo. Nuestro nuevo sitio de documentación destaca diversas integraciones de proveedores: puedes ver los modelos de chat más comunes y los proveedores destacados con una tabla de funciones. Aquí están todos los modelos de chat que admitimos.

Los mensajes son una parte crítica del sistema de construcción de agentes; son como el sistema circulatorio de las aplicaciones agénticas: así comparten información los distintos elementos. LangChain define varios tipos que siguen de cerca los tipos o roles que usan la mayoría de proveedores de modelos.

Está el mensaje de sistema (*system message*), que normalmente describe el rol básico del agente. En nuestro laboratorio era algo como «eres un analista SQL…», y luego describía qué haría y a qué comandos debía limitarse. Está el mensaje humano, que suele ser la petición inicial, pero también puede ser una retroalimentación necesaria o una intervención humana. Está el mensaje de IA: aquí se muestra proporcionando la herramienta y la llamada a la herramienta; los mensajes de IA son cualquier mensaje producido por el modelo. La herramienta responde con un mensaje de herramienta que contiene el resultado de la llamada. Y por último hay un mensaje de IA con el resultado final.

Conviene entender que estos mensajes no se pasan de nodo en nodo, sino que se almacenan en un bloc de notas persistente compartido por todos los nodos. A medida que los nodos se ejecutan, los resultados se guardan como mensajes en ese bloc. El modelo tiene así no solo los resultados de las herramientas, sino todo el historial de transacciones hasta el momento: puede consultar la pregunta original, la llamada a la herramienta y las observaciones, y razonar sobre ellas para producir un resultado. El resultado final incluye el último mensaje de IA del agente y todo el historial anterior de mensajes.

El mensaje más importante es el *system prompt*: define cómo se comporta tu agente. Lo proporcionas al crear el agente y debe ser claro, específico y completo. A medida que los agentes se han vuelto más capaces, los *system prompts* han crecido en tamaño y complejidad, por lo que su diseño cuidadoso es cada vez más importante. Al desarrollar tu prompt conviene usar evaluaciones para medir el rendimiento y monitorización para seguir los cambios en el tiempo; LangSmith puede ayudar con ambas cosas.

Pasemos al laboratorio. Aprendamos más sobre los mensajes. Los mensajes son la unidad fundamental de contexto para los modelos en LangChain. Representan las entradas y salidas de los modelos y llevan tanto el contenido como los metadatos necesarios para representar el estado de una conversación con un LLM. Son muy útiles porque están estandarizados entre proveedores, lo que permite construir aplicaciones con varios modelos y proveedores sin cambiar el código.

Primero, los mensajes humanos y de IA. Importamos el constructor de agentes de `langchain.agents` y, desde `langchain_core.messages`, `HumanMessage`. Definimos un agente sencillo con el prompt «eres un comediante full stack», lo invocamos con un mensaje humano e imprimimos el resultado: «Genial, gracias. Voy a base de café y código limpio. El front end sonríe, el back end zumba y mi caché está recién calentada». Claramente el agente asume el comportamiento de comediante que le pedimos. El último mensaje es un mensaje de IA, como esperábamos, y también podemos imprimir todo el historial accediendo a la clave `messages` del resultado: primero el mensaje humano y luego el de IA.

LangChain ofrece varios formatos para representar mensajes. Hay situaciones en que LangChain puede inferir el rol por el contexto y una simple cadena basta para crear un mensaje. Aquí la cadena se convierte en un mensaje de sistema por debajo. De igual modo, cuando invocamos el agente con una cadena, se convierte en un mensaje humano. (Debo decir que estos agentes a veces son muy creativos.) Otra forma de representar mensajes son los diccionarios: aquí invocamos explícitamente al agente con un mensaje humano, con `role` igual a `user` y el contenido después. Hay varios roles: hemos visto el mensaje de sistema, el de usuario, y un mensaje con rol `assistant`, equivalente a un mensaje de IA.

Creemos ahora una herramienta para que nuestro agente genere mensajes de herramienta. Cuando un agente llama a herramientas, tras invocarlas recibimos un mensaje de herramienta como respuesta. Veamos la herramienta `check_haiku_lines`: comprueba el número de líneas del texto entrante e imprime cuántas líneas tiene el haiku. Si el número no es tres, como exigen los haikus, devuelve un mensaje de «incorrecto»; si no, uno de «correcto». Creamos el agente (un poeta deportivo), lo invocamos pidiéndole un poema y vemos la salida de la validación, que confirma que tiene tres líneas, y el poema. El contenido del último mensaje son esas tres líneas y el total de mensajes es cuatro. Si iteramos sobre todos los mensajes del resultado y los imprimimos con `pretty_print`, vemos el mensaje humano inicial pidiendo el poema, la llamada a `check_haiku_lines` con el haiku como argumento `text`, la respuesta ya familiar y el mensaje final de IA con el haiku.

Los mensajes de LangChain contienen mucha información útil. Hasta ahora hemos usado `pretty_print` por comodidad, pero veamos toda la información disponible. En la lista de resultados hay un mensaje humano, un mensaje de IA, un mensaje de herramienta y el mensaje final de IA. En ese último mensaje de IA vemos, por ejemplo, `content` (el haiku), `usage_metadata` (tokens de entrada y salida, detalles de tokens, información de caché y diferenciación entre razonamiento y audio) y `response_metadata` (uso de tokens, proveedor del modelo, nombre del modelo, etc.).

Pruébalo por tu cuenta, y pasemos a aprender sobre el *streaming*.

</details>

🔗 [https://academy.langchain.com/courses/take/langchain-essentials-python/lessons/69388311](https://academy.langchain.com/courses/take/langchain-essentials-python/lessons/69388311) (requiere sesión)

### 🎯 Objetivos
- Saber cómo se especifican los modelos y qué proveedores se soportan (+100).
- Distinguir los tipos de mensaje: sistema, humano, IA y herramienta.
- Usar formatos alternativos (cadenas y diccionarios).
- Inspeccionar `usage_metadata` y `response_metadata`.

### 🎬 Qué dice el vídeo
- Los mensajes están **estandarizados entre proveedores**: cambiar de modelo no obliga a cambiar el código.
- Los mensajes no se pasan de nodo en nodo: se guardan en un "bloc de notas" persistente compartido; el modelo ve todo el historial.
- El *system prompt* es el mensaje más importante: claro, específico y completo; conviene medirlo con evaluaciones y monitorización (LangSmith).
- Una cadena en `system_prompt` → SystemMessage; una cadena en `messages` → HumanMessage; también valen diccionarios `{"role": ..., "content": ...}`.

### 💻 Código del notebook `L2_messages.ipynb`

```python
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage

agent = create_agent(
    model="openai:gpt-5-nano", 
    system_prompt="You are a full-stack comedian"
)
```

```python
human_msg = HumanMessage("Hello, how are you?")

result = agent.invoke({"messages": [human_msg]})
```

```python
print(result["messages"][-1].content)
```

```python
print(type(result["messages"][-1]))
```

```python
for msg in result["messages"]:
    print(f"{msg.type}: {msg.content}\n")
```

```python
agent = create_agent(
    model="openai:gpt-5-nano",
    system_prompt="You are a terse sports poet.",  # This is a SystemMessage under the hood
)
```

```python
result = agent.invoke({"messages": "Tell me about baseball"})   # This is a HumanMessage under the hood
print(result["messages"][-1].content)
```

```python
result = agent.invoke(
    {"messages": {"role": "user", "content": "Write a haiku about sprinters"}}
)
print(result["messages"][-1].content)
```

```python
from langchain_core.tools import tool

@tool
def check_haiku_lines(text: str):
    """Check if the given haiku text has exactly 3 lines.

    Returns None if it's correct, otherwise an error message.
    """
    # Split the text into lines, ignoring leading/trailing spaces
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    print(f"checking haiku, it has {len(lines)} lines:\n {text}")

    if len(lines) != 3:
        return f"Incorrect! This haiku has {len(lines)} lines. A haiku must have exactly 3 lines."
    return "Correct, this haiku has 3 lines."
```

```python
agent = create_agent(
    model="openai:gpt-5",
    tools=[check_haiku_lines],
    system_prompt="You are a sports poet who only writes Haiku. You always check your work.",
)
```

```python
result = agent.invoke({"messages": "Please write me a poem"})
```

```python
result["messages"][-1].content
```

```python
print(len(result["messages"]))
```

```python
for i, msg in enumerate(result["messages"]):
    msg.pretty_print()
```

```python
result
```

```python
result["messages"][-1]
```

```python
result["messages"][-1].usage_metadata
```

```python
result["messages"][-1].response_metadata
```

```python
agent = create_agent(
    model="openai:gpt-5",
    tools=[check_haiku_lines],
    system_prompt="Your SYSTEM prompt here",
)
```

```python
for i, msg in enumerate(result["messages"]):
    msg.pretty_print()
```

### 🔑 API y elementos clave
- `HumanMessage`, roles `system`/`user`/`assistant`
- `msg.pretty_print()`, `msg.usage_metadata`, `msg.response_metadata`
- Herramienta `check_haiku_lines` para generar ToolMessages

---

<a id="lección-3"></a>
## Lección 3 · Streaming

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático.

**Sydney:** Las aplicaciones interactivas, como chatbots o agentes de atención al cliente, pueden sufrir una latencia muy alta. Para entregar los datos al usuario en cuanto estén disponibles se puede usar *streaming*. Hay varios modos de *streaming* de uso frecuente con los agentes de LangChain. `messages` y `values` son los dos más frecuentes. `messages` emite los datos token a token, según los produce el LLM. `values` devuelve los datos después de cada paso: tras el paso de razonamiento, tras la llamada a la herramienta, y así sucesivamente. También puedes emitir datos desde herramientas que crees tú y hacer *streaming* de varias fuentes a la vez. Veámoslo en acción.

Importamos `create_agent` y reutilizamos el ejemplo del comediante full stack. Primero podemos invocar el agente sin *streaming* con `.invoke`: el resultado final aparece de golpe, no token a token. Le pedimos un chiste y responde: «¿Por qué los programadores prefieren el modo oscuro? Porque la luz atrae a los bichos (*bugs*)». Es más gracioso de lo que pensaba.

Pasemos al *streaming*. En nuestros ejemplos hemos usado hasta ahora el modo `values`, que emite los datos tras cada paso del bucle del agente: esperamos actualizaciones tras una llamada al modelo y luego tras una llamada a herramienta, en bucle. Hacemos *stream* con el prompt «cuéntame un chiste de padres»: vemos el mensaje humano en el primer paso y luego el mensaje de IA con ese buen chiste.

El modo `messages` emite los datos token a token, con la menor latencia posible para el usuario final. Es perfecto para aplicaciones interactivas como chatbots, donde quieres ver al agente avanzar. Invocamos el agente con `stream` pidiéndole un poema amistoso y vemos llegar los tokens segundo a segundo. El modo `messages` probablemente os resulte familiar si habéis usado herramientas como ChatGPT o Claude para conversar.

Una de las cosas más geniales de LangChain es que también puedes hacer *streaming* desde las herramientas. Usemos el modo `custom` con una herramienta `get_weather`: obtenemos el *stream writer* y podemos emitir datos arbitrarios. Aquí simulamos la búsqueda y obtención de datos meteorológicos de una ciudad y devolvemos el resultado. Creamos un agente meteorológico básico con GPT-5 mini y hacemos *stream* de la pregunta «¿qué tiempo hace en SF?» con dos modos a la vez, `values` y `custom`. Deberíamos ver actualizaciones tras cada paso del agente y además el *stream* personalizado procedente del *stream writer*.

Vemos entrar el mensaje humano inicial, luego las actualizaciones personalizadas y después más actualizaciones de la lista general de mensajes del modo `values`. Ten en cuenta que al hacer *stream* con dos modos (`values` y `custom`) se emiten tuplas con primero el modo del *stream* y luego su contenido: `values` y los datos de mensajes, `custom` y los datos personalizados. También podemos probar solo con el modo `custom`.

Prueba distintos modos por tu cuenta con diferentes consultas. A continuación aprenderemos más sobre las herramientas.

</details>

🔗 [https://academy.langchain.com/courses/take/langchain-essentials-python/lessons/69388314](https://academy.langchain.com/courses/take/langchain-essentials-python/lessons/69388314) (requiere sesión)

### 🎯 Objetivos
- Reducir la latencia percibida con streaming.
- Diferenciar los modos `values`, `messages` y `custom`.
- Emitir datos propios desde una herramienta con `get_stream_writer`.

### 🎬 Qué dice el vídeo
- `values`: estado completo tras cada paso del bucle.
- `messages`: token a token (ideal para chatbots).
- `custom`: datos arbitrarios emitidos desde herramientas; se pueden combinar modos (`["values","custom"]`) y entonces cada chunk es una tupla `(modo, contenido)`.

### 💻 Código del notebook `L3_streaming.ipynb`

```python
from langchain.agents import create_agent
```

```python
agent = create_agent(
    model="openai:gpt-5",
    system_prompt="You are a full-stack comedian",
)
```

```python
result = agent.invoke({"messages": [{"role": "user", "content": "Tell me a joke"}]})
print(result["messages"][1].content)
```

```python
# Stream = values
for step in agent.stream(
    {"messages": [{"role": "user", "content": "Tell me a Dad joke"}]},
    stream_mode="values",
):
    step["messages"][-1].pretty_print()
```

```python
for token, metadata in agent.stream(
    {"messages": [{"role": "user", "content": "Write me a family friendly poem."}]},
    stream_mode="messages",
):
    print(f"{token.content}", end="")
```

```python
from langchain.agents import create_agent
from langgraph.config import get_stream_writer


def get_weather(city: str) -> str:
    """Get weather for a given city."""
    writer = get_stream_writer()
    # stream any arbitrary data
    writer(f"Looking up data for city: {city}")
    writer(f"Acquired data for city: {city}")
    return f"It's always sunny in {city}!"


agent = create_agent(
    model="openai:gpt-5-mini",
    tools=[get_weather],
)

for chunk in agent.stream(
    {"messages": [{"role": "user", "content": "What is the weather in SF?"}]},
    stream_mode=["values", "custom"],
):
    print(chunk)
```

```python
for chunk in agent.stream(
    {"messages": [{"role": "user", "content": "What is the weather in SF?"}]},
    stream_mode=["custom"],
):
    print(chunk)
```

```python
for chunk in agent.stream(
    {"messages": [{"role": "user", "content": "What is the weather in SF?"}]},
    stream_mode=["values", "custom"],
):
    if chunk[0] == "custom":
        print(chunk[1])
```

### 🔑 API y elementos clave
- `stream_mode="values" | "messages" | "custom"`
- `get_stream_writer()`

---

<a id="lección-4"></a>
## Lección 4 · Herramientas

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático.

**Sydney:** Aprendamos más sobre las herramientas. Las herramientas son la parte de acción de un agente ReAct; sus resultados son observaciones. Puedes definir tus propias herramientas o usar bibliotecas existentes. Aquí un ejemplo rápido: una herramienta `multiply` que multiplica dos números A y B y devuelve el resultado. El LLM usa la descripción de la herramienta para decidir cuándo usarla y la descripción de sus argumentos para determinar el contenido de la llamada. La función en sí la ejecuta el nodo de herramientas.

Las herramientas permiten a los agentes actuar en el mundo real. Descripciones cuidadas ayudan a tu agente a descubrir cómo usarlas y cómo llamarlas con eficacia. LangChain admite muchos formatos y conjuntos de herramientas; aquí cubriremos algunos casos comunes, pero consulta la documentación para más información.

En este ejemplo básico definimos una calculadora de números reales que realiza operaciones aritméticas básicas: suma, resta, multiplicación y división. El *docstring* y los tipos de los argumentos, inferidos de la firma de la función, los usa el LLM para decidir cuándo y cómo llamar a la herramienta. Importamos la primitiva `create_agent` y construimos nuestro agente matemático. Lo invocamos con un problema matemático y vemos que llama a la calculadora y produce el resultado. Podemos comprobarlo en los metadatos de LangSmith (observabilidad). En la traza vemos que se llamó a `real_number_calculator`. En la pestaña de metadatos vemos que la descripción de la función se infirió del *docstring*, el nombre de la herramienta se infirió del nombre de la función y los parámetros con sus tipos se infirieron de la firma: `a` y `b` son números y la operación es uno de los valores permitidos. También vemos con qué argumentos se llamó.

La descripción de la herramienta puede tener un gran impacto. Puede que no se invoque tu calculadora porque las entradas son enteros: el LLM hace la cuenta por sí mismo sin la herramienta. Con dos números reales tampoco se invoca a veces. Mejoremos este comportamiento con una descripción más detallada. Aunque una descripción básica suele bastar, LangChain admite descripciones mejoradas; el siguiente ejemplo usa un método. Sobrescribimos el nombre de la herramienta para que sea simplemente `calculator`; añadimos `parse_docstring=True`, que significa que se analizarán las descripciones de argumentos en estilo Google del *docstring* y se adjuntarán a los metadatos que se pasan al LLM; y añadimos un argumento `description` que sobrescribe la descripción tomada del *docstring*, pidiendo usar la herramienta siempre que haya operaciones con cualquier número, incluso enteros. Creamos el agente, lo invocamos con la misma pregunta y ahora sí se invoca la calculadora.

En la segunda traza vemos que la calculadora se llamó con los argumentos esperados. En los metadatos de la herramienta, la descripción es la que especificamos en el decorador, el nombre es `calculator` (también del decorador) y las descripciones de los parámetros se infirieron del *docstring* y los tipos de la firma. Y por último, si invocamos el agente con «¿cuánto es 3 por 4?», ahora se llama a la calculadora y se obtiene el resultado correcto.

Siéntete libre de probar tus propias herramientas. A continuación aprenderemos sobre llamadas a herramientas con MCP.

</details>

🔗 [https://academy.langchain.com/courses/take/langchain-essentials-python/lessons/69388318](https://academy.langchain.com/courses/take/langchain-essentials-python/lessons/69388318) (requiere sesión)

### 🎯 Objetivos
- Definir herramientas con `@tool`.
- Entender cómo el LLM usa el nombre, la descripción y los tipos de los argumentos.
- Mejorar la descripción con `parse_docstring=True` y `description=`.

### 🎬 Qué dice el vídeo
- El LLM decide **cuándo** y **cómo** llamar a una herramienta a partir de su descripción y firma.
- Con una descripción básica, el modelo puede ignorar la calculadora (p. ej. con enteros) y calcular por su cuenta; los resultados varían entre ejecuciones.
- `@tool("calculator", parse_docstring=True, description=...)` sobrescribe nombre y descripción y pasa las descripciones de argumentos (estilo Google) al modelo.
- Los metadatos de la herramienta se pueden comprobar en la traza de LangSmith.

### 💻 Código del notebook `L4_tools.ipynb`

```python
from typing import Literal

from langchain.tools import tool


@tool
def real_number_calculator(
    a: float, b: float, operation: Literal["add", "subtract", "multiply", "divide"]
) -> float:
    """Perform basic arithmetic operations on two real numbers."""
    print("🧮 Invoking calculator tool")
    # Perform the specified operation
    if operation == "add":
        return a + b
    elif operation == "subtract":
        return a - b
    elif operation == "multiply":
        return a * b
    elif operation == "divide":
        if b == 0:
            raise ValueError("Division by zero is not allowed.")
        return a / b
    else:
        raise ValueError(f"Invalid operation: {operation}")
```

```python
from langchain.agents import create_agent

agent = create_agent(
    model="openai:gpt-5",
    tools=[real_number_calculator],
    system_prompt="You are a helpful assistant",
)
```

```python
result = agent.invoke(
    {"messages": [{"role": "user", "content": "what is 3.1125 * 4.1234"}]}
)
print(result["messages"][-1].content)
```

```python
result = agent.invoke({"messages": [{"role": "user", "content": "what is 3 * 4"}]})
print(result["messages"][-1].content)
```

```python
result = agent.invoke({"messages": [{"role": "user", "content": "what is 3.0 * 4.0"}]})
print(result["messages"][-1].content)
```

```python
from typing import Literal

from langchain.tools import tool


@tool(
    "calculator",
    parse_docstring=True,
    description=(
        "Perform basic arithmetic operations on two real numbers."
        "Use this whenever you have operations on any numbers, even if they are integers."
    ),
)
def real_number_calculator(
    a: float, b: float, operation: Literal["add", "subtract", "multiply", "divide"]
) -> float:
    """Perform basic arithmetic operations on two real numbers.

    Args:
        a (float): The first number.
        b (float): The second number.
        operation (Literal["add", "subtract", "multiply", "divide"]):
            The arithmetic operation to perform.

            - `"add"`: Returns the sum of `a` and `b`.
            - `"subtract"`: Returns the result of `a - b`.
            - `"multiply"`: Returns the product of `a` and `b`.
            - `"divide"`: Returns the result of `a / b`. Raises an error if `b` is zero.

    Returns:
        float: The numerical result of the specified operation.

    Raises:
        ValueError: If an invalid operation is provided or division by zero is attempted.
    """
    print("🧮  Invoking calculator tool")
    # Perform the specified operation
    if operation == "add":
        return a + b
    elif operation == "subtract":
        return a - b
    elif operation == "multiply":
        return a * b
    elif operation == "divide":
        if b == 0:
            raise ValueError("Division by zero is not allowed.")
        return a / b
    else:
        raise ValueError(f"Invalid operation: {operation}")
```

```python
from langchain.agents import create_agent

agent = create_agent(
    model="openai:gpt-5-mini",
    tools=[real_number_calculator],
    system_prompt="You are a helpful assistant",
)
```

```python
result = agent.invoke({"messages": [{"role": "user", "content": "what is 3.0 * 4.0"}]})
print(result["messages"][-1].content)
```

```python
result = agent.invoke({"messages": [{"role": "user", "content": "what is 3 * 4"}]})
print(result["messages"][-1].content)
```

```python

@tool
def your_tool(
    a: float, b: float, 
) -> float:
    """Perform your favorite operation

    Args:
        a (float): operator a description
        b (float): operator b description

    Returns:
        float: description
    """
    pass
```

```python
from langchain.agents import create_agent

agent = create_agent(
    model="openai:gpt-5-mini",
    tools=[your_tool],
    system_prompt="You are a helpful assistant",
)
```

### 🔑 API y elementos clave
- `@tool(...)` con `Literal` para operaciones
- `parse_docstring=True`

---

<a id="lección-5"></a>
## Lección 5 · Herramientas con MCP

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático.

**Sydney:** MCP, o *Model Context Protocol*, crea una interfaz estándar abierta entre herramientas y otras aplicaciones. El funcionamiento básico es similar al flujo estándar de herramientas en LangChain: al modelo se le proporciona una descripción de la herramienta como antes, pero ahora se hace mediante señalización con el servidor MCP para obtener las descripciones. Y, en lugar de ejecutarse la herramienta en el nodo de herramientas, la ejecución tiene lugar en el servidor MCP cuando el agente lo solicita.

Veamos MCP en el laboratorio. El *Model Context Protocol* proporciona una forma estandarizada de conectar agentes de IA con herramientas y fuentes de datos externas. Conectémonos a un servidor MCP usando los adaptadores MCP de LangChain. Primero importamos el cliente multiservidor (`MultiServerMCPClient`) de `langchain_mcp_adapters`. Establecemos el cliente con un servidor de hora: usa entrada/salida estándar (*stdio*) como transporte y se conecta a este servidor MCP de hora abierto. Cargamos las herramientas MCP y vemos que hay cinco disponibles, todas relacionadas con la hora y operaciones de tiempo: añadir tiempo, comparar tiempo, convertir zona horaria, hora actual y tiempo relativo. Después creamos un agente con esas herramientas.

Para consultar la hora actual en San Francisco llamamos al agente con `ainvoke`; usamos asíncrono porque nos comunicamos con un servidor. Vemos el mensaje humano, una llamada a la herramienta de hora actual con la zona horaria `America/Los_Angeles` (supongo que inferida de nuestra consulta sobre San Francisco y de su formato), y luego el resultado, que el modelo formatea muy bien: las 12:25, hora del Pacífico, el 8 de octubre.

A continuación aprenderemos sobre la memoria de los agentes.

</details>

🔗 [https://academy.langchain.com/courses/take/langchain-essentials-python/lessons/69388326](https://academy.langchain.com/courses/take/langchain-essentials-python/lessons/69388326) (requiere sesión)

### 🎯 Objetivos
- Entender qué es MCP y en qué se diferencia del flujo normal de herramientas.
- Conectar un servidor MCP de hora con `MultiServerMCPClient`.
- Usar las herramientas MCP en un agente (asíncrono).

### 🎬 Qué dice el vídeo
- MCP es un estándar abierto entre herramientas y aplicaciones: las descripciones se obtienen del servidor MCP y **la ejecución ocurre en el servidor**, no en el nodo de herramientas.
- El cliente carga 5 herramientas de hora (añadir tiempo, comparar tiempo, convertir zona horaria, hora actual, tiempo relativo).
- Se usa `ainvoke` (asíncrono) por la comunicación con el servidor.
- Requisito del curso: `uvx` (uv) para lanzar el servidor en la versión actual del notebook; el texto de preparación del curso menciona Node.js/npx — ver nota.

### 💻 Código del notebook `L5_tools_with_mcp.ipynb`

```python
import sys

# MCP's Windows subprocess fallback needs a real stderr file handle.
# Jupyter replaces sys.stderr with an object whose fileno() is unsupported.
if sys.platform == "win32":
    sys.stderr = sys.__stderr__

from langchain_mcp_adapters.client import MultiServerMCPClient
import shutil
import tempfile
from pathlib import Path

# Use the official Python MCP time server. The npm server previously used here
# does not install on Windows. Resolving uvx gives subprocess an absolute path,
# which also avoids the Windows uvx.exe/command lookup difference.
uvx = shutil.which("uvx")
if uvx is None:
    raise RuntimeError("uvx was not found. Install uv from https://docs.astral.sh/uv/.")

mcp_client = MultiServerMCPClient(
    {
        "time": {
            "transport": "stdio",
            "command": uvx,
            "args": [
                "--cache-dir",
                str(Path(tempfile.gettempdir()) / "mcp-uv-cache"),
                # mcp-server-time (mcp>=1.23.0, no upper bound) breaks against
                # mcp 2.0.0+, which renamed McpError to MCPError:
                # https://github.com/modelcontextprotocol/servers/issues/4570
                "--with",
                "mcp<2",
                "mcp-server-time",
            ],
        }
    },
)

# Load tools from the MCP server
mcp_tools = await mcp_client.get_tools()
print(f"Loaded {len(mcp_tools)} MCP tools: {[t.name for t in mcp_tools]}")
```

```python
from langchain.agents import create_agent

agent_with_mcp = create_agent(
    model="openai:gpt-5",
    tools=mcp_tools,
    system_prompt="You are a helpful assistant",
)
```

```python
result = await agent_with_mcp.ainvoke(
    {"messages": [{"role": "user", "content": "What's the time in SF right now?"}]}
)
for msg in result["messages"]:
    msg.pretty_print()
```

### 🔑 API y elementos clave
- `MultiServerMCPClient({...})`, `await mcp_client.get_tools()`
- `await agent.ainvoke(...)`

---

<a id="lección-6"></a>
## Lección 6 · Memoria

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático.

**Orador/a:** Quizá hayas notado al usar el agente que no recordaba las peticiones pasadas. Podemos solucionarlo añadiendo memoria a nuestro sistema, que viene integrada en los agentes de LangChain a través de LangGraph. La memoria persiste los mensajes y el estado entre llamadas al agente. Dediquemos un par de minutos a hablar también del contexto de ejecución (*runtime context*), que usaremos en el laboratorio de memoria.

`create_agent` de LangChain se ejecuta sobre el *runtime* de LangGraph. LangGraph expone un objeto *runtime* con esta información: el contexto (`context`), que es información estática como el ID de usuario, conexiones a bases de datos u otras dependencias que quieras inyectar al invocar el agente. El *runtime* también tiene un almacén (`store`), una instancia de `BaseStore` que puede usarse para memoria a largo plazo. Hoy cubriremos la memoria a corto plazo mediante *checkpointing*, pero el almacén es otra gran herramienta para conversaciones largas. Por último, el objeto *runtime* expone el *stream writer* que vimos en la lección del modo de *streaming* `custom`. Puedes acceder a la información del *runtime* en las herramientas y también mediante middleware personalizado del agente. En nuestro ejemplo de memoria usaremos el *runtime* para inyectar la dependencia de la base de datos.

Repasemos cómo acceder al contexto de ejecución. Primero especificas un esquema de contexto, que define la estructura del contexto almacenado en el *runtime* del agente. Luego proporcionas el esquema al agente. En una llamada a herramienta puedes usar la función `get_runtime` para obtener ese contexto y acceder, en este caso, a la base de datos. Por último, al invocar el agente debes proporcionar la base de datos u otro contexto relevante en el argumento `context`. Es un mecanismo general para pasar información estática de ejecución a herramientas, prompts y más.

Con eso, vamos al laboratorio de memoria. La memoria es muy importante para los agentes, especialmente los que mantienen conversaciones largas que pueden interrumpirse o pausarse. Quieres que recuerden el estado de la conversación para que las interacciones sean productivas. En LangChain la memoria puede ser a corto o a largo plazo. Hoy hablaremos de la de corto plazo, que consiste en persistir mensajes o el estado del agente entre invocaciones. Usamos la configuración conocida: conectamos con la base de datos Chinook y especificamos el contexto de ejecución con la instancia de base de datos. Definimos la ya familiar `execute_sql`, que accede a la base de datos, ejecuta consultas y captura errores. Definimos un *system prompt* recordando que, si la herramienta devuelve un error, queremos que revise la consulta. Recordemos también que el agente no conoce de forma inherente el esquema de la base de datos solo con el *system prompt*, así que tendrá que descubrirlo sobre la marcha.

Creamos el agente con GPT-5, nuestra herramienta `execute_sql`, el prompt y el contexto de ejecución. Primera consulta: «Soy Frank Harris. ¿Cuál fue el total de mi última factura?». Vemos el primer mensaje humano, una llamada a `execute_sql` que nos informa de las tablas de facturas, otra llamada, su resultado y, finalmente, que la factura más reciente de Frank Harris sumó 5,94.

Recordemos que aún no hemos habilitado la memoria a corto plazo. Veamos qué pasa con consultas repetidas. Repetimos la pregunta y vemos la misma interacción con dos llamadas a `execute_sql` y un resultado final: la última factura de Frank Harris fue de 5,94 $. Ahora hacemos una pregunta de seguimiento: «¿Cuáles fueron los títulos?» (se sobreentiende que de esa factura). Invocamos al agente y se confunde bastante; no sabe qué le preguntamos.

Resolvamos el problema añadiendo memoria a corto plazo para que recuerde el historial de la conversación entre invocaciones. Importamos `InMemorySaver` de `langgraph.checkpoint.memory`, que nos ayuda a añadir *checkpointing*, una forma de memoria a corto plazo. Hay un detalle importante: al invocar el agente pasamos un parámetro de configuración `thread_id`. Esto permite seguir el estado de un hilo (*thread*) dado; un hilo es como una conversación. Invocamos con la primera pregunta y vemos el mismo resultado esperado: la factura 374 sumó 5,94. Ahora la pregunta de seguimiento en ese mismo hilo: «¿Cuáles fueron los títulos?». Y, sorprendentemente, el agente recuerda la conversación anterior: hace una llamada a `execute_sql` y vemos los títulos de esa factura, más un buen resumen en el mensaje final.

La memoria es esencial al construir agentes. Prueba tus propias consultas con memoria integrada. A continuación veremos la salida estructurada.

</details>

🔗 [https://academy.langchain.com/courses/take/langchain-essentials-python/lessons/69388329](https://academy.langchain.com/courses/take/langchain-essentials-python/lessons/69388329) (requiere sesión)

### 🎯 Objetivos
- Entender el *runtime* (context, store, stream writer).
- Ver el problema de la ausencia de memoria.
- Añadir memoria a corto plazo con un *checkpointer* y `thread_id`.

### 🎬 Qué dice el vídeo
- Memoria a corto plazo = persistir mensajes/estado entre invocaciones (checkpointing); a largo plazo = `store` del *runtime* (no se cubre aquí).
- Sin memoria, "¿cuáles fueron los títulos?" confunde al agente; con `InMemorySaver` y el mismo `thread_id` recuerda la conversación.
- Un *thread* es como una conversación.

### 💻 Código del notebook `L6_memory.ipynb`

```python
from sql_db import SQLDatabase

db = SQLDatabase.from_uri("sqlite:///Chinook.db")
```

```python
from dataclasses import dataclass

@dataclass
class RuntimeContext:
    db: SQLDatabase
```

```python
from langchain_core.tools import tool
from langgraph.runtime import get_runtime

@tool
def execute_sql(query: str) -> str:
    """Execute a SQLite command and return results."""
    runtime = get_runtime(RuntimeContext)
    db = runtime.context.db

    try:
        return db.run(query)
    except Exception as e:
        return f"Error: {e}"
```

```python
SYSTEM_PROMPT = """You are a careful SQLite analyst.

Rules:
- Think step-by-step.
- When you need data, call the tool `execute_sql` with ONE SELECT query.
- Read-only only; no INSERT/UPDATE/DELETE/ALTER/DROP/CREATE/REPLACE/TRUNCATE.
- Limit to 5 rows unless the user explicitly asks otherwise.
- If the tool returns 'Error:', revise the SQL and try again.
- Prefer explicit column lists; avoid SELECT *.
"""
```

```python
from langchain.agents import create_agent

agent = create_agent(
    model="openai:gpt-5",
    tools=[execute_sql],
    system_prompt=SYSTEM_PROMPT,
    context_schema=RuntimeContext,
)
```

```python
question = "This is Frank Harris, What was the total on my last invoice?"
steps = []

for step in agent.stream(
    {"messages": [{"role": "user", "content": question}]},
    stream_mode="values",
    context=RuntimeContext(db=db),
):
    step["messages"][-1].pretty_print()
    steps.append(step)
```

```python
question = "What were the titles?"

for step in agent.stream(
    {"messages": [{"role": "user", "content": question}]},
    context=RuntimeContext(db=db),
    stream_mode="values",
):
    step["messages"][-1].pretty_print()
```

```python
from langgraph.checkpoint.memory import InMemorySaver
```

```python
from langchain.agents import create_agent
from langchain_core.messages import SystemMessage

agent = create_agent(
    model="openai:gpt-5",
    tools=[execute_sql],
    system_prompt=SYSTEM_PROMPT,
    context_schema=RuntimeContext,
    checkpointer=InMemorySaver(),
)
```

```python
question = "This is Frank Harris, What was the total on my last invoice?"
steps = []

for step in agent.stream(
    {"messages": [{"role": "user", "content": question}]},
    {"configurable": {"thread_id": "1"}},
    context=RuntimeContext(db=db),
    stream_mode="values",
):
    step["messages"][-1].pretty_print()
    steps.append(step)
```

```python
question = "What were the titles?"
steps = []

for step in agent.stream(
    {"messages": [{"role": "user", "content": question}]},
    {"configurable": {"thread_id": "1"}},
    context=RuntimeContext(db=db),
    stream_mode="values",
):
    step["messages"][-1].pretty_print()
    steps.append(step)
```

```python
question = "Your Question Here?"
steps = []

for step in agent.stream(
    {"messages": [{"role": "user", "content": question}]},
    {"configurable": {"thread_id": "1"}},
    context=RuntimeContext(db=db),
    stream_mode="values",
):
    step["messages"][-1].pretty_print()
    steps.append(step)
```

### 🔑 API y elementos clave
- `InMemorySaver()` → `create_agent(..., checkpointer=...)`
- `{"configurable": {"thread_id": "1"}}`

---

<a id="lección-7"></a>
## Lección 7 · Salida estructurada

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático.

**Orador/a:** Una función potente del agente integrado de LangChain es su capacidad de producir salida estructurada. Si los agentes van a trabajar con sistemas informáticos existentes, es esencial que puedan producir datos en formatos definidos. Veamos cómo se hace en el laboratorio, donde experimentaremos con cómo los agentes pueden generar salida estructurada.

En este caso queremos que nuestro agente genere información de contacto estructurada a partir de una conversación grabada. Creamos un agente sencillo con un formato de respuesta especificado como el `TypedDict` `ContactInfo`. Tenemos una conversación grabada simulada con los datos de contacto de John Doe incrustados en el texto. Invocamos al agente y vemos que la respuesta estructurada adjunta al resultado final coincide con la estructura del `TypedDict` definido arriba.

En Python, los agentes admiten varios tipos de datos para la salida estructurada: modelos Pydantic (`BaseModel`), `TypedDict`, *dataclasses* y diccionarios de esquema JSON sin procesar. Veamos otro ejemplo: esta vez definimos `ContactInfo` como un `BaseModel` de Pydantic, creamos el agente y lo invocamos con el mismo prompt. La respuesta estructurada adopta ahora la forma de una instancia de `ContactInfo` con nombre, correo y teléfono validados.

A continuación pasaremos a cambiar los prompts dinámicamente.

</details>

🔗 [https://academy.langchain.com/courses/take/langchain-essentials-python/lessons/69388337](https://academy.langchain.com/courses/take/langchain-essentials-python/lessons/69388337) (requiere sesión)

### 🎯 Objetivos
- Obtener respuestas en un formato definido con `response_format`.
- Conocer los tipos admitidos.

### 🎬 Qué dice el vídeo
- Imprescindible para integrar agentes con sistemas existentes.
- Tipos admitidos en Python: Pydantic `BaseModel`, `TypedDict`, `dataclasses` y esquema JSON (dict).
- El resultado se lee en `result["structured_response"]`.

### 💻 Código del notebook `L7_structuredOutput.ipynb`

```python
from typing_extensions import TypedDict

from langchain.agents import create_agent


class ContactInfo(TypedDict):
    name: str
    email: str
    phone: str


agent = create_agent(model="openai:gpt-5-mini", response_format=ContactInfo)

recorded_conversation = """We talked with John Doe. He works over at Example. His number is, let's see, 
five, five, five, one two three, four, five, six seven. Did you get that?
And, his email was john at example.com. He wanted to order 50 boxes of Captain Crunch."""

result = agent.invoke(
    {"messages": [{"role": "user", "content": recorded_conversation}]}
)

result["structured_response"]
```

```python
from langchain.agents import create_agent
from pydantic import BaseModel


class ContactInfo(BaseModel):
    name: str
    email: str
    phone: str


agent = create_agent(model="openai:gpt-5-mini", response_format=ContactInfo)

recorded_conversation = """ We talked with John Doe. He works over at Example. His number is, let's see, 
five, five, five, one two three, four, five, six seven. Did you get that?
And, his email was john at example.com. He wanted to order 50 boxes of Captain Crunch."""

result = agent.invoke(
    {"messages": [{"role": "user", "content": recorded_conversation}]}
)

result["structured_response"]
```

### 🔑 API y elementos clave
- `create_agent(model=..., response_format=ContactInfo)`

---

<a id="lección-8"></a>
## Lección 8 · Prompt dinámico (middleware)

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático.

**Orador/a:** Enhorabuena: a estas alturas has aprendido mucho sobre las funciones más básicas de un agente, y un agente de este tipo es capaz de resolver muchos problemas. Sin embargo, si descubres que el `create_agent` básico no satisface tus necesidades, es muy fácil personalizarlo. Hablaremos de personalización mediante middleware, prompts dinámicos y *human-in-the-loop*.

El middleware te permite insertar código específico de tu agente en puntos clave del bucle ReAct. LangChain ofrece dos tipos principales de *hooks*: los *node hooks* (en morado en el diagrama) y los *interceptor hooks* (en blanco, envolviendo los nodos). Casos de uso comunes: resumen (*summarization*), barreras de seguridad (*guardrails*), prompts dinámicos y reintentos de herramientas. En un laboratorio próximo verás cómo usar envoltorios de llamada al modelo para elegir prompts dinámicamente, y cómo usar el *hook* posterior al modelo para añadir *human-in-the-loop* o *guardrails* a un flujo agéntico.

Veamos la selección dinámica de prompts. A medida que aumentan el alcance y la duración de las tareas que los agentes pueden manejar, el prompt debe ampliarse para cubrir todas las fases, pasos y contingencias de una tarea. Puedes abordarlo con prompts dinámicos: pueden seleccionarse sobre la marcha usando el contexto de ejecución o el estado actual del agente.

Conectamos con la base de datos Chinook y definimos un contexto de ejecución, esta vez con un indicador extra `is_employee`. Definimos la herramienta `execute_sql` y ahora definimos una plantilla de *system prompt*, igual que los anteriores salvo por una adición: `table_limits`. Rellenaremos los límites de acceso a tablas según el indicador `is_employee` del contexto. Definimos la función del *system prompt* dinámico: si el usuario de la aplicación no es empleado, añadimos límites de tablas (restringimos el acceso a ciertas tablas); si es empleado, no especificamos límites. La función devuelve la plantilla formateada con esos límites. Fíjate en que el decorador convierte esta función en middleware de prompt dinámico, de modo que al construir el agente con `create_agent` pasamos la función directamente en el argumento `middleware`. Todo lo demás es básicamente igual: modelo, herramientas y esquema de contexto.

Primera pregunta: «¿Cuál es la compra más costosa de Frank Harris?». Invocamos con `is_employee` a `False`: tras el mensaje humano, el modelo responde que no puede acceder a las tablas que necesita para responder. Probamos de nuevo con otro nivel de acceso, la misma pregunta pero con `is_employee` a `True`: el modelo responde. Vemos el mensaje humano, dos llamadas a `execute_sql` con sus respuestas y un mensaje final que dice que la compra más cara de Frank Harris fue de «1386» (cifra tal como aparece en la transcripción) en 2010.

Pasemos a nuestra última lección: *human-in-the-loop*.

</details>

🔗 [https://academy.langchain.com/courses/take/langchain-essentials-python/lessons/69388340](https://academy.langchain.com/courses/take/langchain-essentials-python/lessons/69388340) (requiere sesión)

### 🎯 Objetivos
- Entender los *hooks* de middleware (nodo e interceptor).
- Construir un *system prompt* dinámico a partir del contexto de ejecución.

### 🎬 Qué dice el vídeo
- Casos de uso del middleware: resumen, *guardrails*, prompts dinámicos, reintentos de herramientas.
- El decorador `@dynamic_prompt` convierte la función en middleware; se pasa en `middleware=[...]`.
- Ejemplo: `is_employee=False` limita las tablas accesibles; `True` no pone límites.

### 💻 Código del notebook `L8_dynamic.ipynb`

```python
from sql_db import SQLDatabase

db = SQLDatabase.from_uri("sqlite:///Chinook.db")
```

```python
from dataclasses import dataclass


@dataclass
class RuntimeContext:
    is_employee: bool
    db: SQLDatabase
```

```python
from langchain_core.tools import tool
from langgraph.runtime import get_runtime

@tool
def execute_sql(query: str) -> str:
    """Execute a SQLite command and return results."""
    runtime = get_runtime(RuntimeContext)
    db = runtime.context.db

    try:
        return db.run(query)
    except Exception as e:
        return f"Error: {e}"
```

```python
SYSTEM_PROMPT_TEMPLATE = """You are a careful SQLite analyst.

Rules:
- Think step-by-step.
- When you need data, call the tool `execute_sql` with ONE SELECT query.
- Read-only only; no INSERT/UPDATE/DELETE/ALTER/DROP/CREATE/REPLACE/TRUNCATE.
- Limit to 5 rows unless the user explicitly asks otherwise.
{table_limits}
- If the tool returns 'Error:', revise the SQL and try again.
- Prefer explicit column lists; avoid SELECT *.
"""
```

```python
from langchain.agents.middleware.types import ModelRequest, dynamic_prompt


@dynamic_prompt
def dynamic_system_prompt(request: ModelRequest) -> str:
    if not request.runtime.context.is_employee:
        table_limits = "- Limit access to these tables: Album, Artist, Genre, Playlist, PlaylistTrack, Track."
    else:
        table_limits = ""

    return SYSTEM_PROMPT_TEMPLATE.format(table_limits=table_limits)
```

```python
from langchain.agents import create_agent

agent = create_agent(
    model="openai:gpt-5",
    tools=[execute_sql],
    middleware=[dynamic_system_prompt],
    context_schema=RuntimeContext,
)
```

```python
question = "What is the most costly purchase by Frank Harris?"

for step in agent.stream(
    {"messages": [{"role": "user", "content": question}]},
    context=RuntimeContext(is_employee=False, db=db),
    stream_mode="values",
):
    step["messages"][-1].pretty_print()
```

```python
question = "What is the most costly purchase by Frank Harris?"

for step in agent.stream(
    {"messages": [{"role": "user", "content": question}]},
    context=RuntimeContext(is_employee=True, db=db),
    stream_mode="values",
):
    step["messages"][-1].pretty_print()
```

### 🔑 API y elementos clave
- `@dynamic_prompt` + `ModelRequest`
- `request.runtime.context`

---

<a id="lección-9"></a>
## Lección 9 · Human-in-the-loop (middleware)

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático.

**Sydney:** A menudo los agentes necesitan intervención humana para resolver situaciones. Esto se logra con *human-in-the-loop*. Al definir un agente puedes especificar sobre qué llamadas a herramientas quieres retroalimentación humana. Cuando se llama a una de esas herramientas, se lanza una interrupción que pide una respuesta humana. Puedes configurar varias respuestas permitidas, como aprobaciones, rechazos e incluso permitir ediciones. Vamos al laboratorio.

Bienvenido a tu laboratorio final: *human-in-the-loop* con middleware. Primero conectamos con la base de datos Chinook, definimos el contexto de ejecución y la herramienta `execute_sql`. Definimos el *system prompt* conocido. Luego usamos la primitiva `create_agent` para crear un agente con el middleware `HumanInTheLoopMiddleware`. Este middleware permite especificar las herramientas en las que quieres interrumpir (aquí `execute_sql`) y un conjunto de decisiones permitidas; en este caso queremos que el humano pueda aprobar o rechazar las llamadas a `execute_sql`. En otros casos también se pueden permitir ediciones.

Hacemos la pregunta «¿cuáles son los nombres de todos los empleados?». Lo hacemos sobre un hilo (*thread*) para poder seguir los *checkpoints* cuando se interrumpe el bucle. Invocamos al agente con la pregunta y comprobamos si el resultado tiene la clave `__interrupt__`. Siempre que exista, podemos reanudar con ciertas decisiones. En este primer caso rechazamos la llamada a la herramienta con el mensaje de que la base de datos está fuera de línea. Vemos una interrupción («la ejecución de la herramienta requiere aprobación»), y luego la respuesta del modelo: «Parece que la base de datos está fuera de línea. Inténtalo de nuevo más tarde». Ese es el contenido del último mensaje de IA.

Probemos de nuevo, esta vez aprobando todas las llamadas entrantes. Con la misma configuración, comprobando la clave de interrupción, vemos una interrupción («la ejecución de la herramienta requiere aprobación») y luego otra más. Veamos ahora el historial de mensajes: primero el mensaje humano, luego dos llamadas a `execute_sql` (lo que cuadra con las dos interrupciones anteriores) y el resultado final. El modelo lo resume de forma agradable e incluso pregunta si queremos más información.

Enhorabuena por terminar tu último laboratorio. Ahora cerremos el curso.

</details>

🔗 [https://academy.langchain.com/courses/take/langchain-essentials-python/lessons/69388347](https://academy.langchain.com/courses/take/langchain-essentials-python/lessons/69388347) (requiere sesión)

### 🎯 Objetivos
- Interrumpir la ejecución en llamadas a herramientas concretas.
- Reanudar con decisiones humanas (aprobar / rechazar; también editar).

### 🎬 Qué dice el vídeo
- `HumanInTheLoopMiddleware(interrupt_on={"execute_sql": {"allowed_decisions": ["approve","reject"]}})`.
- Requiere `checkpointer` y un `thread_id` para poder reanudar.
- Si el resultado contiene `__interrupt__`, se reanuda con `Command(resume={"decisions": [...]})`.

### 💻 Código del notebook `L9_HITL.ipynb`

```python
from sql_db import SQLDatabase

db = SQLDatabase.from_uri("sqlite:///Chinook.db")
```

```python
from dataclasses import dataclass

@dataclass
class RuntimeContext:
    db: SQLDatabase
```

```python
from langchain_core.tools import tool
from langgraph.runtime import get_runtime


@tool
def execute_sql(query: str) -> str:
    """Execute a SQLite command and return results."""
    runtime = get_runtime(RuntimeContext)
    db = runtime.context.db
    
    try:
        return db.run(query)
    except Exception as e:
        return f"Error: {e}"
```

```python
SYSTEM_PROMPT = """You are a careful SQLite analyst.

Rules:
- Think step-by-step.
- When you need data, call the tool `execute_sql` with ONE SELECT query.
- Read-only only; no INSERT/UPDATE/DELETE/ALTER/DROP/CREATE/REPLACE/TRUNCATE.
- Limit to 5 rows unless the user explicitly asks otherwise.
- If the tool returns 'Error:', revise the SQL and try again.
- Prefer explicit column lists; avoid SELECT *.
- If the database is offline, ask user to try again later without further comment.
"""
```

```python
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langgraph.checkpoint.memory import InMemorySaver

agent = create_agent(
    model="openai:gpt-5",
    tools=[execute_sql],
    system_prompt=SYSTEM_PROMPT,
    checkpointer=InMemorySaver(),
    context_schema=RuntimeContext,
    middleware=[
        HumanInTheLoopMiddleware(
            interrupt_on={"execute_sql": {"allowed_decisions": ["approve", "reject"]}},
        ),
    ],
)
```

```python
from langgraph.types import Command

question = "What are the names of all the employees?"

config = {"configurable": {"thread_id": "1"}}

result = agent.invoke(
    {"messages": [{"role": "user", "content": question}]},
    config=config,
    context=RuntimeContext(db=db)
)

if "__interrupt__" in result:
    description = result['__interrupt__'][-1].value['action_requests'][-1]['description']
    print(f"\033[1;3;31m{80 * '-'}\033[0m")
    print(
        f"\033[1;3;31m Interrupt:{description}\033[0m"
    )

    result = agent.invoke(
        Command(
            resume={
                "decisions": [{"type": "reject", "message": "the database is offline."}]
            }
        ),
        config=config,  # Same thread ID to resume the paused conversation
        context=RuntimeContext(db=db),
    )
    print(f"\033[1;3;31m{80 * '-'}\033[0m")

print(result["messages"][-1].content)
```

```python
config = {"configurable": {"thread_id": "2"}}

result = agent.invoke(
    {"messages": [{"role": "user", "content": question}]},
    config=config,
    context=RuntimeContext(db=db)
)

while "__interrupt__" in result:
    description = result['__interrupt__'][-1].value['action_requests'][-1]['description']
    print(f"\033[1;3;31m{80 * '-'}\033[0m")
    print(
        f"\033[1;3;31m Interrupt:{description}\033[0m"
    )
    
    result = agent.invoke(
        Command(
            resume={"decisions": [{"type": "approve"}]}
        ),
        config=config,  # Same thread ID to resume the paused conversation
        context=RuntimeContext(db=db),
    )

for msg in result["messages"]:
    msg.pretty_print()
```

### 🔑 API y elementos clave
- `from langgraph.types import Command`
- Decisiones: `{"type":"approve"}` / `{"type":"reject","message":"..."}`

---

## Conclusión del curso (vídeo)
<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático.

**Sydney:** ¡Enhorabuena! Ya estás listo/a para tomar estos fundamentos de LangChain y construir tus propias aplicaciones. Has aprendido a construir e invocar un agente con la primitiva `create_agent` y a usarlo para hablar con una base de datos SQL. Conoces los mensajes y cómo se usan para comunicarse entre los elementos del sistema. Has usado *streaming* para baja latencia, has construido herramientas y te has comunicado con servidores MCP. Has aprendido sobre middleware y lo has usado para ampliar tu agente. Quizá lo más importante: has aprendido que construir un agente potente es más fácil que nunca con `create_agent`.

Hay una copia del agente SQL con algunas de las funciones que añadiste disponible en el depurador (Studio); puedes echarle un vistazo. Si quieres aprender más, hay buena documentación y referencias en la página de recursos. Tengo muchas ganas de ver lo que construyes.

</details>

---

## Resumen

| Lección | Tema | Idea central |
|---|---|---|
| 1 | Fast Agent | `create_agent` + una herramienta SQL = agente ReAct funcional |
| 2 | Mensajes | Sistema/Humano/IA/Herramienta; estandarizados entre proveedores |
| 3 | Streaming | `values`, `messages`, `custom` |
| 4 | Herramientas | La descripción decide si el modelo usa la herramienta |
| 5 | MCP | Herramientas ejecutadas en un servidor MCP |
| 6 | Memoria | `InMemorySaver` + `thread_id` |
| 7 | Salida estructurada | `response_format` (Pydantic, TypedDict, dataclass, JSON schema) |
| 8 | Prompt dinámico | `@dynamic_prompt` según el contexto |
| 9 | HITL | `HumanInTheLoopMiddleware` + `Command(resume=...)` |

## ✅ Checklist
- [ ] Entorno listo (ver `00-Bienvenida-y-preparacion.md`)
- [ ] Ejecutadas L1–L9 y probada al menos una consulta propia en cada una
- [ ] Probado Studio con `langgraph dev`
- [ ] Comprobada la descripción de una herramienta en una traza de LangSmith (opcional)

## ➡️ Siguiente
Curso 3 · *Quickstart - LangChain Essentials - TypeScript* (misma materia en TypeScript) o curso 4 · *Introduction to LangGraph - Python*.

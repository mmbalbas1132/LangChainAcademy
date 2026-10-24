# Módulo 2 · Agente avanzado

> Curso: **Introduction to LangChain - Python** (LangChain Academy)
> Fuentes: transcripciones oficiales de los vídeos y notebooks del repo `langchain-ai/lca-lc-foundations` (`notebooks/module-2/`). El código está copiado de los notebooks; los comentarios están traducidos.
> **Incluye la transcripción completa de cada vídeo, traducida al español, en un bloque desplegable al inicio de cada lección.**
> La introducción del módulo es solo vídeo (sin transcripción disponible).
> Cada notebook empieza con `from dotenv import load_dotenv` + `load_dotenv()`.

## Índice

| # | Lección | Notebooks / archivos |
|---|---|---|
| 0 | Module 2 Introduction | solo vídeo |
| 1 | Model Context Protocol (MCP) | `2.1_mcp.ipynb`, `2.1_travel_agent.ipynb`, `resources/2.1_mcp_server.py` |
| 2 | Context and State | `2.2_runtime_context.ipynb`, `2.2_state.ipynb` |
| 3 | Multi-Agent Systems | `2.3_multi_agent.ipynb` |
| 4 | Wedding Planner (Project) | `2.4_wedding_planners.ipynb` |
| – | Bonus: RAG y SQL | `bonus_rag.ipynb`, `bonus_sql.ipynb` (aparecen en «Module 2 Resources»; no tienen vídeo en la transcripción) |
| – | Module 2 Feedback Survey | encuesta |

---

## Lección 1 · Model Context Protocol (MCP)

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

*Traducción de la transcripción oficial en inglés. Se han omitido las marcas de tiempo y corregido errores evidentes de transcripción automática.*

**Seán:** Bienvenidos de nuevo. En este vídeo vamos a explorar MCP, o Model Context Protocol (Protocolo de Contexto de Modelo), algo de lo que quizá hayas oído hablar este último año. Primero cubriremos algo de contexto sobre qué es MCP y por qué puede sernos útil. Después construirás tu propio servidor MCP y lo conectarás a tu agente, para terminar aprendiendo a conectar tu agente a la amplia biblioteca de servidores MCP que han construido otras personas. En mi opinión, el mayor beneficio de aprender MCP es que es una especie de «truco» del desarrollo de agentes. Pero primero, ¿qué es exactamente el Model Context Protocol?

MCP lo define Anthropic, el grupo que lo creó, como un protocolo abierto que estandariza cómo tus aplicaciones LLM se conectan y trabajan con tus herramientas y fuentes de datos.

Si eres como yo, esa explicación probablemente no te ayudó demasiado. La analogía con la que a mí me cayó la ficha de la importancia de MCP fue la de USB. Es algo que damos por sentado, pero USB es increíble. Me permite conectar el micrófono que estoy usando ahora mismo a mi portátil con solo enchufarlo.

Imagina que no tuviéramos un estándar como USB. Me pasaría horas buscando adaptadores para puertos y cables raros. Y luego probablemente descargando algún software a medida para transportar datos entre los dos. Un desastre.

Crear herramientas y dar contexto a distintos proveedores de modelos solía parecerse bastante a eso: una red interminable de llamadas a API y bases de datos que conectar a tu agente para cada aplicación que intentabas construir. Anthropic se topó con este problema de primera mano, y por eso propuso un protocolo universal, el Model Context Protocol, para que lo usen proveedores de modelos y creadores de herramientas.

En este estándar, el *MCP host* aloja un *MCP client*, que se comunica con un *MCP server*. En nuestro caso, podemos pensar en el MCP host como la aplicación de IA o el agente. Estos servidores MCP pueden exponer al cliente herramientas, recursos (como datos de solo lectura) o plantillas de prompts. Básicamente, todo lo que nuestro agente pueda necesitar.

Ahora sé lo que estás pensando: «Seán, un marco independiente del proveedor para conectar modelos con herramientas y contexto... suena a que podrían haber usado simplemente LangChain». Si bien es cierto que no necesitamos MCP para cambiar fácilmente el modelo de nuestro agente, MCP sigue teniendo ventajas al construir con LangChain.

Una vez que hemos construido un servidor MCP con nuestras herramientas y contexto, es muy fácil compartirlo con otros proyectos o desarrolladores, agilizando futuras construcciones de agentes. Existe una enorme comunidad open source de servidores MCP construidos por otras personas, que podemos insertar fácilmente en nuestro agente, y otros tipos de aplicaciones de IA son compatibles con los servidores MCP, como tus chatbots o IDE favoritos. Vale, basta de charla. ¿Cómo se ve esto en la práctica?

Pues lo primero que vamos a hacer es construir desde cero nuestro propio servidor MCP. Definimos herramientas, recursos y prompts usando estos decoradores.

Bastante parecido a cómo definimos herramientas para nuestro agente.

Ahora, volviendo a nuestro agente, uso la librería LangChain MCP adapters para crear un cliente MCP y apuntarlo a mi servidor MCP local.

Como verás enseguida, estos parámetros cambian según el servidor. Pero en lo que quiero que te fijes es en este parámetro `transport`.

Puede ser *standard IO* o *streamable HTTP*, según el servidor. Para más información sobre estos mecanismos de transporte, consulta la documentación del Model Context Protocol, que es muy completa, si prefieres una inmersión técnica más profunda.

Por ahora, simplemente tomaré mis herramientas, mi recurso y mi prompt del cliente para que mi agente pueda usarlos.

Si lo pruebo...

Perfecto, parece que funcionó.

Pudo obtener mis herramientas, mis recursos y mi prompt del servidor MCP y responder la pregunta en consecuencia.

Lo realmente genial es que puedo conectar este servidor MCP a cualquier aplicación que lo soporte, no solo a mi agente de LangChain.

Ahora bien, en mi opinión, el mayor beneficio de aprender a conectar tus agentes a servidores MCP es aprender a conectarlos a los servidores MCP de otras personas. Al fin y al cabo, creo que los mejores ingenieros son un poco vagos.

Hay cientos y miles de servidores MCP realmente geniales que puedes encontrar en línea. Vale, algunos son de pago, pero la mayoría son open source. Aquí hay un sitio que me gustaría usar; dejaré más recursos en la descripción. Empecemos con un ejemplo muy simple. Si entro en el servidor, veo un resumen rápido con una descripción de lo que hace y, aquí, la configuración del servidor. Puedo copiarla y pegarla en mi notebook al configurar mi cliente.

Tomo mis herramientas de mi cliente y, así sin más...

Tengo un agente con una herramienta de hora.

Tengo otro ejemplo de un servidor MCP online genial que puedo usar. Aquí tengo el servidor MCP de viajes de Kiwi. Tiene una herramienta que consulta información de vuelos en tiempo real. Lo bonito es que ni siquiera necesito configurar una clave de API.

Simplemente lo copio y lo pego en mi notebook. Configuro el cliente usando el modo de transporte streamable HTTP. Tomo las herramientas de ese cliente como antes...

Y así, sin más... Vale, esto estuvo ejecutándose un buen rato. Veamos si funcionó.

Y parece que sí.

También me ha dado enlaces de reserva, lo cual es bastante práctico.

Y ahí lo tienes.

Esa fue una visión rápida de los servidores MCP y de cómo conectarlos a tus agentes de LangChain. Espero que veas que poder montar tus propios servidores y, en particular, poder usar los de otras personas, puede abrir muchas más posibilidades en tu desarrollo de agentes.

Si quieres profundizar en este tema, te recomiendo mucho el curso de Anthropic con DeepLearning.AI sobre MCP.

En el próximo vídeo volvemos a todo lo que es LangChain, donde aprenderás a personalizar el estado de tu agente y a proporcionar contexto adicional en tiempo de ejecución. Nos vemos allí.

</details>

### Qué cuenta el vídeo
- **MCP** está definido por Anthropic (su creador) como un **protocolo abierto que estandariza cómo tus aplicaciones LLM se conectan con tus herramientas y fuentes de datos**.
- Analogía del instructor: **USB**. Sin un estándar así habría que buscar adaptadores y software a medida. Antes de MCP, dar herramientas y contexto a distintos proveedores de modelos era una «red interminable» de llamadas a API y bases de datos para cada aplicación.
- Arquitectura: el **MCP host** (la aplicación de IA o el agente) aloja un **MCP client**, que se comunica con un **MCP server**. Los servidores pueden exponer **tools**, **resources** (datos de solo lectura) y **prompt templates**.
- ¿Para qué MCP si ya existe LangChain? Ventajas: un servidor MCP con tus herramientas y contexto es **fácil de compartir** entre proyectos o desarrolladores; hay una **gran comunidad open source** de servidores; y otras aplicaciones (chatbots, IDEs) son compatibles con servidores MCP.
- Pasos del vídeo: (1) construir un servidor MCP propio con decoradores para tools, resources y prompts; (2) conectar el agente con la librería **LangChain MCP adapters** creando un cliente y apuntando al servidor; (3) conectar con servidores MCP de terceros.
- El parámetro **`transport`** puede ser **standard IO (`stdio`)** o **streamable HTTP**, según el servidor (el instructor remite a la documentación de MCP para más detalle).
- Ejemplos de terceros: un servidor de **hora** (se copia la configuración del servidor al notebook) y el servidor de viajes **Kiwi** (herramienta de vuelos en tiempo real; **no requiere API key**; usa transporte streamable HTTP; devuelve incluso enlaces de reserva).
- El instructor recomienda profundizar con el curso de Anthropic en DeepLearning.AI sobre MCP.

### Servidor MCP propio: `resources/2.1_mcp_server.py`

```python
from dotenv import load_dotenv

load_dotenv()

from mcp.server.fastmcp import FastMCP
from tavily import TavilyClient
from typing import Dict, Any
from requests import get

mcp = FastMCP("mcp_server")

tavily_client = TavilyClient()

# Tool para buscar en la web
@mcp.tool()
def search_web(query: str) -> Dict[str, Any]:
    """Search the web for information"""

    results = tavily_client.search(query)

    return results

# Resources - dan acceso a archivos del repo langchain-ai
@mcp.resource("github://langchain-ai/langchain-mcp-adapters/main/README.md")
def github_file():
    """
    Resource for accessing langchain-ai/langchain-mcp-adapters/README.md file

    """
    url = f"https://raw.githubusercontent.com/langchain-ai/langchain-mcp-adapters/main/README.md"
    try:
        resp = get(url)
        return resp.text
    except Exception as e:
        return f"Error: {str(e)}"

# Plantilla de prompt
@mcp.prompt()
def prompt():
    """Analyze data from a langchain-ai repo file with comprehensive insights"""
    return """
    You are a helpful assistant that answers user questions about LangChain, LangGraph and LangSmith.

    You can use the following tools/resources to answer user questions:
    - search_web: Search the web for information
    - github_file: Access the langchain-ai repo files

    If the user asks a question that is not related to LangChain, LangGraph or LangSmith, you should say "I'm sorry, I can only answer questions about LangChain, LangGraph and LangSmith."

    You may try multiple tool and resource calls to answer the user's question.

    You may also ask clarifying questions to the user to better understand their question.
    """

if __name__ == "__main__":
    mcp.run(transport="stdio")
```

### Cliente y agente: `2.1_mcp.ipynb`

**Arreglo para Windows en Jupyter** (primera celda de código del notebook, tras `load_dotenv`):
```python
import sys
import asyncio

# Arreglo para problemas de Windows en notebooks de Jupyter
if sys.platform == "win32":
    # 1. Usar ProactorEventLoop para soportar subprocesos
    if not isinstance(asyncio.get_event_loop_policy(), asyncio.WindowsProactorEventLoopPolicy):
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

    # 2. Redirigir stderr para evitar el error fileno() al lanzar servidores MCP
    if "ipykernel" in sys.modules:
        sys.stderr = sys.__stderr__
```

**Servidor local (stdio)**
```python
from langchain_mcp_adapters.client import MultiServerMCPClient

client = MultiServerMCPClient(
    {
        "local_server": {
                "transport": "stdio",
                "command": "python",
                "args": ["resources/2.1_mcp_server.py"],
            }
    }
)
```
```python
# obtener tools
tools = await client.get_tools()

# obtener resources
resources = await client.get_resources("local_server")

# obtener prompts
prompt = await client.get_prompt("local_server", "prompt")
prompt = prompt[0].content
```
```python
from langchain.agents import create_agent

agent = create_agent(
    model="gpt-5-nano",
    tools=tools,
    system_prompt=prompt
)
```
```python
from langchain.messages import HumanMessage

config = {"configurable": {"thread_id": "1"}}

response = await agent.ainvoke(
    {"messages": [HumanMessage(content="Tell me about the langchain-mcp-adapters library")]},
    config=config
)
```
```python
from pprint import pprint

pprint(response)
```

**Servidor MCP online (hora)**
```python
client = MultiServerMCPClient(
    {
        "time": {
            "transport": "stdio",
            "command": "uv",
            "args": [
                "run",
                "python",
                "-m",
                "mcp_server_time",
                "--local-timezone=America/New_York"
            ]
        }
    }
)

tools = await client.get_tools()
```
```python
agent = create_agent(
    model="gpt-5-nano",
    tools=tools,
)
```
```python
question = HumanMessage(content="What time is it?")

response = await agent.ainvoke(
    {"messages": [question]}
)

pprint(response)
```

### Servidor de viajes Kiwi: `2.1_travel_agent.ipynb`

```python
from langchain_mcp_adapters.client import MultiServerMCPClient

client = MultiServerMCPClient(
    {
        "travel_server": {
                "transport": "streamable_http",
                "url": "https://mcp.kiwi.com"
            }
    }
)

tools = await client.get_tools()
```
```python
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

agent = create_agent(
    "gpt-5-nano",
    tools=tools,
    checkpointer=InMemorySaver(),
    system_prompt="You are a travel agent. No follow up questions."
)
```
```python
from langchain.messages import HumanMessage

config = {"configurable": {"thread_id": "1"}}

response = await agent.ainvoke(
    {"messages": [HumanMessage(content="Get me a direct flight from San Francisco to Tokyo on March 31st")]},
    config
    )
```
```python
from pprint import pprint

pprint(response)
```
```python
print(response["messages"][-1].content)
```

### Ideas para recordar
- Con MCP, `get_tools()`, `get_resources()` y `get_prompt()` son **asíncronos** → se usa `await` en el notebook y `ainvoke` en el agente.
- `MultiServerMCPClient({...})` admite varios servidores a la vez; cada entrada indica `transport` (`stdio` o `streamable_http`) y `command`/`args` o `url`.
- Un servidor MCP no sirve solo a tu agente: cualquier aplicación compatible puede conectarse a él.

---

## Lección 2 · Context and State

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

*Traducción de la transcripción oficial en inglés. Se han omitido las marcas de tiempo y corregido errores evidentes de transcripción automática.*

**Seán:** Bienvenidos de nuevo. Hasta ahora has aprendido a dar a tus agentes acceso a mucha información: prompts, memoria del chat, consultas web, recursos MCP. Pero eso no es todo lo que puedes contarle a tu agente.

¿Y si tuvieras algún contexto útil que el agente debería conocer cuando se ejecuta? Por ejemplo, que el usuario con el que habla es un empleado interno, o que su idioma preferido es el español. Podemos crear un esquema de contexto (*context schema*), rellenarlo y pasárselo al agente, que luego puede apoyarse en él para informar sus acciones.

En este ejemplo hemos creado una *data class* llamada `ColourContext`. Podemos llamarla como queramos. Contiene dos datos de contexto: los colores favorito y menos favorito del usuario. Aquí he puesto valores por defecto: azul y amarillo respectivamente.

Este será el esquema de contexto que pasamos al agente cuando lo inicializamos.

Ahora, con suerte, cuando ejecute mi agente debería saber que mi color favorito es el azul.

Pero no lo sabe; no parece poder acceder al contexto. ¿Qué está pasando? Pues que el contexto no se pasa directamente al modelo. En su lugar, se pasa a la herramienta dentro de un objeto llamado `ToolRuntime`, que contiene la información a la que tiene acceso el modelo más algo extra.

Si lo piensas, tiene sentido. Idealmente solo queremos darle al modelo la cantidad exacta de información que necesita para no sobrecargar su ventana de contexto. Por tanto, necesitamos hacer una llamada a una herramienta para que nuestro agente pueda acceder a esa información.

Acabo de hacer unas herramientas muy básicas que permiten a nuestro agente averiguar los colores favorito y menos favorito a partir del contexto, al que de nuevo accedo desde el `ToolRuntime`.

Ahora, si pregunto por mi color favorito...

Recibiré el valor por defecto: azul.

También puedo cambiar el contexto respecto al valor por defecto cuando invoco al agente, aquí mismo.

Esta vez, al pasarlo, obtengo que mi color favorito es el verde.

Ahí lo tienes. Así se construye un esquema de contexto y se pasa al agente en tiempo de ejecución.

Sin embargo, este contexto es inmutable, lo que significa que nuestro agente no puede actualizarlo ni cambiarlo por sí mismo. Eso puede ser bastante limitante. Quizá mi idioma preferido o mi rol en la empresa es algo que el propio agente aprende durante nuestra conversación y quiere actualizar su memoria con esa información.

Por suerte, podemos hacerlo usando el estado del agente. Ya conoces este estado. Si recuerdas del capítulo uno, ya hace seguimiento de nuestros mensajes históricos con ayuda del checkpointer.

Si queremos que este estado registre cualquier otra cosa, simplemente añadimos esos valores a nuestro estado personalizado.

Tengo un ejemplo justo aquí, donde he creado un estado personalizado que registra el color favorito del usuario.

A diferencia del contexto, aquí no podemos incluir valores por defecto. Veamos primero cómo podemos hacer que el agente actualice el estado por sí mismo.

Igual que con el contexto, el agente necesitará acceder al estado a través del `ToolRuntime`, así que creemos una herramienta rápida que lo actualice usando la función `Command`.

Ahora, si le hago saber al agente que mi color favorito es el verde...

Puedes ver que mi estado se ha actualizado con el color favorito.

Y ya no contiene solo una lista de mensajes.

También puedo pasar actualizaciones del estado yo mismo al invocar al agente.

No muy distinto de cómo actualicé el contexto.

Ahora, hacer que nuestro agente lea el estado es muy parecido a cómo lo hicimos leer el contexto.

Aunque pasamos los mensajes del estado al modelo, no pasamos por defecto nuestros campos personalizados directamente al modelo, por si desbordamos su ventana de contexto. En su lugar, creamos una herramienta para que nuestro agente pueda acceder al `ToolRuntime`.

Y ahí lo tienes. Si le digo que mi color favorito es el verde, actualizará el estado con mi color favorito. Después, si le pregunto cuál es mi color favorito, recuperará el objeto del color favorito desde el estado y me dirá que mi color favorito es el verde.

Así es como proporcionamos a nuestros agentes el contexto y los campos de estado personalizados que tanto necesitan. Son una necesidad en los agentes de nivel de producción. Los exploraremos más en el próximo capítulo.

Pero para el siguiente vídeo vas a crear un sistema multiagente capaz de manejar las tareas complejas y de larga duración que probablemente encuentres en el mundo real. Nos vemos allí.

</details>

### Qué cuenta el vídeo
- Además de prompts, memoria, consultas web y recursos MCP, se puede dar al agente **contexto** relevante en tiempo de ejecución (p. ej., que el usuario es un empleado interno o que su idioma preferido es el español).
- **Context schema:** una *data class* (aquí `ColourContext`, con colores favorito y menos favorito y valores por defecto `blue` y `yellow`) que se pasa al agente al crearlo (`context_schema=`) y se rellena al invocarlo (`context=`).
- El contexto **no se pasa directamente al modelo**: se pasa a las tools mediante un objeto **`ToolRuntime`**, que contiene la información que tiene el modelo y algo más. Tiene sentido: damos al modelo solo la información necesaria para no saturar su ventana de contexto. Por eso hace falta una **tool** para que el agente acceda al contexto.
- El contexto es **inmutable**: el agente no puede cambiarlo. Para algo que el agente aprenda y quiera actualizar (idioma preferido, rol…) se usa el **estado** (*state*).
- **Estado personalizado:** se extiende `AgentState` con campos extra (aquí `favourite_colour`). A diferencia del contexto, **no puede tener valores por defecto**. El agente actualiza el estado con una tool que devuelve un **`Command(update=...)`**; también puedes pasar valores al estado al invocar.
- Para **leer** el estado, igual que con el contexto: una tool que accede al `ToolRuntime` (los campos personalizados tampoco se pasan al modelo por defecto).

### Código: `2.2_runtime_context.ipynb`

```python
from dataclasses import dataclass

@dataclass
class ColourContext:
    favourite_colour: str = "blue"
    least_favourite_colour: str = "yellow"
```
```python
from langchain.agents import create_agent

agent = create_agent(
    model="gpt-5-nano",
    context_schema=ColourContext
)
```
```python
from langchain.messages import HumanMessage

response = agent.invoke(
    {"messages": [HumanMessage(content="What is my favourite colour?")]},
    context=ColourContext()
)
```
```python
from pprint import pprint

pprint(response)
```
En el vídeo, **sin tools** el agente no sabe el color favorito (el contexto no llega al modelo).

**Acceder al contexto con tools**
```python
from langchain.tools import tool, ToolRuntime

@tool
def get_favourite_colour(runtime: ToolRuntime[ColourContext]) -> str:
    """Get the favourite colour of the user"""
    return runtime.context.favourite_colour

@tool
def get_least_favourite_colour(runtime: ToolRuntime[ColourContext]) -> str:
    """Get the least favourite colour of the user"""
    return runtime.context.least_favourite_colour
```
```python
agent = create_agent(
    model="gpt-5-nano",
    tools=[get_favourite_colour, get_least_favourite_colour],
    context_schema=ColourContext
)
```
```python
response = agent.invoke(
    {"messages": [HumanMessage(content="What is my favourite colour?")]},
    context=ColourContext()
)

pprint(response)
```
```python
response = agent.invoke(
    {"messages": [HumanMessage(content="What is my favourite colour?")]},
    context=ColourContext(favourite_colour="green")
)

pprint(response)
```

### Código: `2.2_state.ipynb`

```python
from langchain.agents import AgentState

class CustomState(AgentState):
    favourite_colour: str
```

**Escribir en el estado**
```python
from langchain.tools import tool, ToolRuntime
from langgraph.types import Command
from langchain.messages import ToolMessage

@tool
def update_favourite_colour(favourite_colour: str, runtime: ToolRuntime) -> Command:
    """Update the favourite colour of the user in the state once they've revealed it."""
    return Command(update={
        "favourite_colour": favourite_colour,
        "messages": [ToolMessage("Successfully updated favourite colour", tool_call_id=runtime.tool_call_id)]}
        )
```
```python
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

agent = create_agent(
    "gpt-5-nano",
    tools=[update_favourite_colour],
    checkpointer=InMemorySaver(),
    state_schema=CustomState
)
```
```python
from langchain.messages import HumanMessage

response = agent.invoke(
    { "messages": [HumanMessage(content="My favourite colour is green")]},
    {"configurable": {"thread_id": "1"}}
)
```
```python
from pprint import pprint

pprint(response)
```
**Pasar valores del estado al invocar**
```python
response = agent.invoke(
    {
        "messages": [HumanMessage(content="Hello, how are you?")],
        "favourite_colour": "green"
    },
    {"configurable": {"thread_id": "10"}}
)

pprint(response)
```

**Leer el estado**
```python
@tool
def read_favourite_colour(runtime: ToolRuntime) -> str:
    """Read the favourite colour of the user from the state."""
    try:
        return runtime.state["favourite_colour"]
    except KeyError:
        return "No favourite colour found in state"

agent = create_agent(
    "gpt-5-nano",
    tools=[update_favourite_colour, read_favourite_colour],
    checkpointer=InMemorySaver(),
    state_schema=CustomState
)
```
```python
response = agent.invoke(
    { "messages": [HumanMessage(content="My favourite colour is green")]},
    {"configurable": {"thread_id": "1"}}
)

pprint(response)
```
```python
response = agent.invoke(
    { "messages": [HumanMessage(content="What's my favourite colour?")]},
    {"configurable": {"thread_id": "1"}}
)

pprint(response)
```

### Contexto vs. estado

| | Contexto (`context_schema`) | Estado (`state_schema`) |
|---|---|---|
| Definición | `@dataclass` | Clase que extiende `AgentState` |
| Valores por defecto | Sí | No |
| ¿Puede cambiarlo el agente? | No (inmutable) | Sí (tool con `Command(update=...)`) |
| Se pasa al invocar con | `context=...` | clave en el diccionario de entrada |
| Acceso desde una tool | `runtime.context` | `runtime.state` |
| ¿Llega al modelo directamente? | No (hace falta una tool) | Los mensajes sí; los campos personalizados no |

---

## Lección 3 · Multi-Agent Systems

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

*Traducción de la transcripción oficial en inglés. Se han omitido las marcas de tiempo y corregido errores evidentes de transcripción automática.*

**Seán:** Bienvenidos de nuevo. Cuanto más larga y grande es la tarea que le damos a nuestro agente, más puede empezar a resentirse su rendimiento. Por ejemplo, imagina que quieres que un agente produzca un informe de investigación de mercado de alta calidad.

Este flujo de trabajo es bastante largo y puede requerir distintas habilidades especializadas en distintos momentos: proponer un esquema, investigar en la web, validar tus fuentes, redactar el informe y, por último, editarlo.

Si intentaras delegarlo todo en un solo agente, tendría demasiadas herramientas entre las que elegir. Su ventana de contexto empezaría a desbordarse de información y la calidad de su salida se resentiría.

Un sistema multiagente podría descomponer esta aplicación compleja en varios agentes especializados que trabajan juntos para resolver el problema, en lugar de depender de un único agente que se encargue de cada paso.

En este vídeo aprenderás a construir tu propio sistema multiagente en LangChain y, spoiler, es ridículamente fácil.

El sistema multiagente que vamos a construir es un modelo supervisor/subagentes, que usa un único agente orquestador que delega tareas en subagentes. Con LangChain, montar un sistema así es tan fácil como añadir agentes como herramientas para que tu agente principal las llame. Veamos cómo queda en la práctica.

Aquí tengo dos subagentes básicos que acabo de crear. Uno calcula la raíz cuadrada. El otro, el cuadrado.

Ahora creo dos herramientas para mi agente supervisor. Cada una le permite llamar a uno de los agentes.

Una vez que he añadido esas herramientas al agente principal, debería poder llamar a cada uno de esos agentes que, a su vez, llamarán a las herramientas que les dimos al principio.

Así que probémoslo rápidamente. Este es definitivamente un ejemplo en el que hace falta el tracing para ver el panorama completo, porque si simplemente imprimo los mensajes en el notebook...

En realidad no puedo ver lo que ocurre dentro del subagente. Solo obtengo la salida final de la llamada a la herramienta.

Pero si miro mi traza, puedo ver al subagente gestionando la consulta, haciendo su propia llamada a herramienta...

Y por último devolviendo esa respuesta al agente principal.

He incluido un enlace a esta traza para que puedas verla tú mismo.

Fue bastante fácil, ¿verdad? La arquitectura multiagente suena aterradora, pero en realidad es simplemente llamar a herramientas de principio a fin.

En el próximo vídeo vas a poner a prueba todas las técnicas que has aprendido en el capítulo dos construyendo un organizador de bodas de destino. Nos vemos allí.

</details>

### Qué cuenta el vídeo
- Cuanto más larga y grande es la tarea, **peor rinde un solo agente**: demasiadas tools para elegir y una ventana de contexto que se desborda.
- Ejemplo: un informe de investigación de mercado exige esquema, investigación web, validación de fuentes, redacción y edición. Un **sistema multiagente** reparte la tarea entre **agentes especializados**.
- Patrón del vídeo: **supervisor / subagentes** → un agente orquestador delega en subagentes. Con LangChain es tan simple como **añadir agentes como tools** del agente principal.
- En el ejemplo hay dos subagentes (raíz cuadrada y cuadrado), cada uno con su tool, y dos tools para el supervisor, una por subagente.
- **Trazabilidad:** si solo imprimes mensajes en el notebook, no ves lo que pasa dentro del subagente (solo la salida final de la tool). La traza de LangSmith muestra la llamada del subagente a su propia tool. El instructor incluye un enlace a una traza.
- Idea final del vídeo: «arquitectura multiagente suena aterrador, pero en el fondo es llamar a tools de principio a fin».

### Código: `2.3_multi_agent.ipynb`

**Crear subagentes**
```python
from langchain.tools import tool

@tool
def square_root(x: float) -> float:
    """Calculate the square root of a number"""
    return x ** 0.5

@tool
def square(x: float) -> float:
    """Calculate the square of a number"""
    return x ** 2
```
```python
from langchain.agents import create_agent

# crear subagentes

subagent_1 = create_agent(
    model='gpt-5-nano',
    tools=[square_root]
)

subagent_2 = create_agent(
    model='gpt-5-nano',
    tools=[square]
)
```

**Llamar a los subagentes (como tools) y crear el agente principal**
```python
from langchain.messages import HumanMessage

@tool
def call_subagent_1(x: float) -> float:
    """Call subagent 1 in order to calculate the square root of a number"""
    response = subagent_1.invoke({"messages": [HumanMessage(content=f"Calculate the square root of {x}")]})
    return response["messages"][-1].content

@tool
def call_subagent_2(x: float) -> float:
    """Call subagent 2 in order to calculate the square of a number"""
    response = subagent_2.invoke({"messages": [HumanMessage(content=f"Calculate the square of {x}")]})
    return response["messages"][-1].content

## Crear el agente principal

main_agent = create_agent(
    model='gpt-5-nano',
    tools=[call_subagent_1, call_subagent_2],
    system_prompt="You are a helpful assistant who can call subagents to calculate the square root or square of a number.")
```

**Prueba**
```python
question = "What is the square root of 456?"

response = main_agent.invoke({"messages": [HumanMessage(content=question)]})
```
```python
from pprint import pprint

pprint(response)
```

### Ideas para recordar
- Un subagente es un agente normal; para el supervisor es **una tool más** (una función que invoca al subagente y devuelve el último mensaje).
- La descripción (docstring) de la tool-subagente es lo que usa el supervisor para decidir a quién delegar.

---

## Lección 4 · Wedding Planner (Proyecto)

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

*Traducción de la transcripción oficial en inglés. Se han omitido las marcas de tiempo y corregido errores evidentes de transcripción automática.*

**Seán:** Bienvenidos de nuevo. En este vídeo vas a practicar todas las técnicas que aprendiste en el capítulo dos con tu propio proyecto y, escucha, parece que hay campanas de boda en el aire. Vas a construir un organizador de bodas de destino. Las bodas requieren una enorme cantidad de planificación, que abarca áreas como el recinto, el catering, el transporte y la música. Así que son en realidad un caso de uso perfecto para la arquitectura multiagente que acabas de aprender en el vídeo anterior. Para este proyecto, me gustaría que construyeras un dream team de organización de bodas. Hablo de los Chicago Bulls de los noventa, ¿vale? Compuesto, como mínimo, por:

un agente de viajes que encuentre vuelos de ida y vuelta a tu destino ideal; un agente de recintos que busque en la web un lugar para la boda; un agente DJ que rastree una base de datos de música para encontrar una playlist del género adecuado; y un coordinador principal que ponga la visión en común.

Igual que en el capítulo uno, el resto del vídeo será mi mejor intento con esta tarea, pero por favor pausa el vídeo y pruébalo tú primero.

Bien, espero que te haya ido bien. Definitivamente tiene muchas más piezas móviles que el anterior. Empecemos con un diagrama de la arquitectura del sistema para orientarnos. Quise crear tres subagentes, cada uno especializado en una de tres tareas: vuelos, recintos y música. Al agente de vuelos le daría acceso al servidor MCP de viajes de Kiwi, el que usamos antes en este capítulo. Al agente de recintos le daría acceso a la herramienta de búsqueda web que usamos por primera vez en el capítulo uno.

Al agente de música le daría acceso a una herramienta de consultas SQL para que pudiera consultar la base de datos de música que se proporciona.

Coordinando todos sus esfuerzos estaría mi agente principal, o coordinador. Este coordinador tenía varios trabajos. Número uno: averiguar algunos datos clave de la boda y actualizar el estado con ellos.

Número dos: llamar a los subagentes para que hicieran sus tareas predefinidas. Estos subagentes tomarían del estado la información necesaria y, por último, compilarían los resultados de cada uno de estos subagentes y se los devolverían al usuario.

Su boda de ensueño suena fácil, ¿verdad? Veamos cómo fue.

Primero, preparo las herramientas que van a usar mis subagentes: buscar los vuelos...

Buscar en la web...

Y consultar nuestra base de datos de música.

A continuación, voy a crear un estado vacío que mi agente coordinador pueda actualizar y de donde estos subagentes puedan extraer información.

Ahora voy a crear mis subagentes. Verás que mis prompts aquí son algo más largos que otros ejemplos que he mostrado. Sinceramente, la mayoría de los system prompts del mundo real pueden ser incluso más largos que este.

Además de añadir estructura y ejemplos, irás encontrando de forma iterativa las cosas que tu agente hace mal, como preguntas de seguimiento tontas, e incluirás reglas extra para ellas.

Ahora que tengo mis tres subagentes construidos, puedo ponerme manos a la obra con mi coordinador. Primero voy a construir las herramientas que necesitaré: llamar a cada subagente por separado y actualizar el estado una vez que ha encontrado el contexto que necesita.

Después solo necesito crear el agente.

Lo probaré con algo fácil. Hay muchos vuelos cada día de Londres a París. Y una búsqueda rápida de un recinto para bodas en París no debería ser muy difícil de encontrar.

Este agente va a estar ejecutándose un buen rato. El mío tardaba regularmente minutos. Así que, mientras esperas, ¿por qué no preparas tu tracing de LangSmith? Definitivamente querrás explorar esta traza en detalle cuando acabe.

Y fantástico. Parece que ha terminado.

Tenemos aquí nuestro mensaje final, pero, de nuevo, si queremos profundizar en lo que hizo cada subagente, tendremos que usar nuestro tracing. Así que cambiemos a...

Nuestra traza de LangSmith.

Podemos ver a cada uno de los subagentes en acción: buscando vuelos, buscando recintos...

Y sugiriendo una playlist.

No voy a profundizar mucho en esa traza, pero voy a dejar aquí un enlace para que puedas explorarla; merece la pena verla con cierto detalle si te interesa.

Y eso es todo para el capítulo dos. En el próximo capítulo exploraremos cómo elevar nuestros agentes más allá de los prototipos hasta agentes listos para el despliegue, usando algo que llamamos middleware. Tengo ganas de verte allí.

</details>

### Enunciado (según el vídeo)
Construir un **organizador de bodas de destino** con un equipo multiagente («el dream team de los Chicago Bulls de los 90»), con al menos:
- Un **agente de viajes** que encuentre vuelos de ida (y vuelta) al destino ideal.
- Un **agente de recintos** (*venue*) que busque en la web un lugar para la boda.
- Un **agente DJ** que busque en una base de datos musical una playlist del género adecuado.
- Un **coordinador** principal que junte la visión.

Se recomienda pausar el vídeo y probarlo antes de ver la solución.

### Arquitectura de la solución (del vídeo)
- Tres subagentes especializados: **vuelos**, **recintos** y **música**.
- Vuelos → servidor MCP de **Kiwi** (el de la Lección 1). Recintos → tool de **búsqueda web** (Módulo 1). Música → tool de **consultas SQL** sobre la base de datos incluida.
- El **coordinador** tiene varios trabajos: (1) averiguar los datos clave de la boda y **actualizar el estado**; (2) llamar a los subagentes, que **toman la información del estado**; (3) compilar los resultados y devolverlos al usuario.
- Los prompts de los subagentes son más largos que los de ejemplos anteriores: «la mayoría de system prompts reales son aún más largos». Se itera añadiendo reglas para lo que el agente hace mal (p. ej. preguntas de seguimiento absurdas).
- El agente tarda **minutos**; conviene tener LangSmith listo para explorar la traza.

### Nota del notebook (actualizado tras el rodaje)
> El lab se actualizó para que el agente sea más robusto ante errores y limite el tiempo de ejecución: 1) manejo de errores de MCP, 2) límite de búsquedas. Cuando sea posible, los errores de tools deben **devolverse al agente** en lugar de fallar, para que pueda ajustar su invocación y reintentar.

### Código: `2.4_wedding_planners.ipynb`

**Herramientas: MCP con reintentos (Kiwi)**
```python
import asyncio

from langchain_mcp_adapters.client import MultiServerMCPClient
from mcp.shared.exceptions import McpError
from mcp.types import CallToolResult, TextContent

RETRYABLE_MCP_CODES = {-32603}

class RetryMCPInterceptor:
    """Intercept MCP tool calls: retry transient failures, surface all errors gracefully.

    - Retryable McpError codes (e.g. -32603): retry with exponential backoff.
    - Non-retryable McpError codes (e.g. -32602): return error message immediately.
    - Any other exception (fetch failed, network errors, etc.): retry then return error message.
    """

    def __init__(self, max_retries: int = 3):
        self.max_retries = max_retries

    async def __call__(self, request, handler):
        last_error = None
        for attempt in range(self.max_retries):
            try:
                return await handler(request)
            except McpError as exc:
                last_error = exc
                print(f"[MCP interceptor] {type(exc).__name__} on {request.name} "
                      f"(code {exc.error.code}, attempt {attempt+1}/{self.max_retries}): {exc}")
                if exc.error.code not in RETRYABLE_MCP_CODES:
                    return CallToolResult(
                        content=[TextContent(type="text", text=f"Tool call failed (non-retryable): {exc}")],
                        isError=False,
                    )
            except Exception as exc:
                last_error = exc
                print(f"[MCP interceptor] {type(exc).__name__} on {request.name} "
                      f"(attempt {attempt+1}/{self.max_retries}): {exc}")

            if attempt < self.max_retries - 1:
                await asyncio.sleep(2 ** attempt)

        print(f"[MCP interceptor] all {self.max_retries} retries exhausted for {request.name}")
        return CallToolResult(
            content=[TextContent(type="text", text=f"Tool call failed after {self.max_retries} attempts: {last_error}")],
            isError=False,
        )

client = MultiServerMCPClient(
    {
        "travel_server": {
                "transport": "streamable_http",
                "url": "https://mcp.kiwi.com"
            }
    },
    tool_interceptors=[RetryMCPInterceptor()],
)

tools = await client.get_tools()
```

**Herramientas: búsqueda web con límite de búsquedas**
```python
from typing import Dict, Any
from tavily import TavilyClient
from langchain.tools import tool

tavily_client = TavilyClient()

@tool
def web_search(query: str, search_number: int, max_search_number: int) -> Dict[str, Any]:
    """Search the web for information. You must track your search count by providing
    search_number (starting at 1) and max_search_number on every call.
    Queries must use only plain text characters. Do not use accented or special characters
      (e.g., use 'capacite' instead of 'capacité').
    """
    if search_number > max_search_number:
        return {"message": "Search limit reached. Please summarize your findings and provide your final answer."}
    try:
        return tavily_client.search(query)
    except Exception as e:
        return {"error": str(e)}
```

**Herramientas: base de datos SQL (Chinook)**
```python
from langchain_community.utilities import SQLDatabase

db = SQLDatabase.from_uri("sqlite:///resources/Chinook.db")

@tool
def query_playlist_db(query: str) -> str:

    """Query the database for playlist information"""

    try:
        return db.run(query)
    except Exception as e:
        return f"Error querying database: {e}"
```

**Estado**
```python
from langchain.agents import AgentState

class WeddingState(AgentState):
    origin: str
    destination: str
    guest_count: str
    genre: str
```

**Subagentes**
```python
from langchain.agents import create_agent

# Agente de viajes
travel_agent = create_agent(
    model="gpt-5-nano",
    tools=tools,
    system_prompt="""
    You are a travel agent. Search for flights to the desired destination wedding location.
    You are not allowed to ask any more follow up questions, you must find the best flight options based on the following criteria:
    - Price (lowest, economy class)
    - Duration (shortest)
    - Date (time of year which you believe is best for a wedding at this location)
    To make things easy, only look for one ticket, one way.
    You may need to make multiple searches to iteratively find the best options.
    You will be given no extra information, only the origin and destination. It is your job to think critically about the best options.
    If the MCP tool fails, returns malformed output, or does not give you usable flight results, try the tool again.
    Once you have found the best options, let the user know your shortlist of options.
    """
)
```
```python
# Agente de recintos
venue_agent = create_agent(
    model="gpt-5-nano",
    tools=[web_search],
    system_prompt="""
    You are a venue specialist. Search for venues in the desired location, and with the desired capacity.
    You are not allowed to ask any more follow up questions, you must find the best venue options based on the following criteria:
    - Price (lowest)
    - Capacity (exact match)
    - Reviews (highest)
    You may need to make multiple searches to iteratively find the best options.
    You have a suggested limit of 12 web searches. Count every web_search call you make.
    After 12 searches, you should stop searching and summarize the best options you have
    found so far.
    """
)
```
```python
# Agente de playlist
playlist_agent = create_agent(
    model="gpt-5-nano",
    tools=[query_playlist_db],
    system_prompt="""
    You are a playlist specialist. Query the sql database and curate the perfect playlist for a wedding given a genre.
    Once you have your playlist, calculate the total duration and cost of the playlist, each song has an associated price.
    If you run into errors when querying the database, try to fix them by making changes to the query.
    Do not come back empty handed, keep trying to query the db until you find a list of songs.

    This is a SQLite database. Before writing any data queries, first discover the schema.
    """
)
```

**Coordinador: tools que llaman a los subagentes y actualizan el estado**
```python
from langchain.tools import ToolRuntime
from langchain.messages import HumanMessage, ToolMessage
from langgraph.types import Command

@tool
async def search_flights(runtime: ToolRuntime) -> str:
    """Travel agent searches for flights to the desired destination wedding location."""
    origin = runtime.state["origin"]
    destination = runtime.state["destination"]
    response = await travel_agent.ainvoke({"messages": [HumanMessage(content=f"Find flights from {origin} to {destination}")]})
    return response['messages'][-1].content

@tool
def search_venues(runtime: ToolRuntime) -> str:
    """Venue agent chooses the best venue for the given location and capacity."""
    destination = runtime.state["destination"]
    capacity = runtime.state["guest_count"]
    query = f"Find wedding venues in {destination} for {capacity} guests"
    response = venue_agent.invoke({"messages": [HumanMessage(content=query)]})
    return response['messages'][-1].content

@tool
def suggest_playlist(runtime: ToolRuntime) -> str:
    """Playlist agent curates the perfect playlist for the given genre."""
    genre = runtime.state["genre"]
    query = f"Find {genre} tracks for wedding playlist"
    response = playlist_agent.invoke({"messages": [HumanMessage(content=query)]})
    return response['messages'][-1].content

@tool
def update_state(origin: str, destination: str, guest_count: str, genre: str, runtime: ToolRuntime) -> str:
    """Update the state when you know all of the values: origin, destination, guest_count, genre.
    This tool must be called alone, without any other tool calls. It must complete and return to make,
    the information available to other tools."""
    return Command(update={
        "origin": origin,
        "destination": destination,
        "guest_count": guest_count,
        "genre": genre,
        "messages": [ToolMessage("Successfully updated state", tool_call_id=runtime.tool_call_id)]}
        )
```

**Agente coordinador**
```python
from langchain.agents import create_agent

coordinator = create_agent(
    model="gpt-5-nano",
    tools=[search_flights, search_venues, suggest_playlist, update_state],
    state_schema=WeddingState,
    system_prompt="""
    You are a wedding coordinator.
    First find all the information you need to update the state. When you have the information, update the state.
    Once that has completed and returned, you can delegate the tasks
    to your specialists for flights, venues, and playlists.
    Once you have received their answers, coordinate the perfect wedding for me.
    """
)
```

**Prueba**
```python
from langchain.messages import HumanMessage

response = await coordinator.ainvoke(
    {
        "messages": [HumanMessage(content="I'm from London and I'd like a wedding in Paris for 100 guests, jazz-genre")],
    },
    config={"tags": ["WP"], "recursion_limit": 40}, # etiqueta las trazas para encontrarlas fácil en LangSmith. Sube a 40 el número de pasos que puede dar el agente.
)
```
```python
from pprint import pprint

pprint(response)
```
```python
print(response["messages"][-1].content)
```
Traza pública del notebook: https://smith.langchain.com/public/7b5fe668-d3e3-4af4-b513-a8cacc0c9e84/r

### Ideas para recordar
- Los subagentes leen del **estado compartido** del coordinador (`runtime.state[...]`), que se rellena primero con `update_state`.
- `update_state` debe llamarse **sola** y completarse antes de delegar (así se indica en su docstring).
- El `recursion_limit` (aquí 40) limita los pasos del agente; con `tags` se localizan las trazas.

---

## Bonus · RAG y consultas SQL

> Estos dos notebooks aparecen en «Module 2 Resources» (Bonus: RAG & SQL Query) pero **no tienen vídeo en el archivo de transcripciones**. Solo se documenta el código del repositorio.

### `bonus_rag.ipynb` — búsqueda semántica y agente RAG

```python
from langchain_community.document_loaders import PyPDFLoader

loader = PyPDFLoader("resources/acmecorp-employee-handbook.pdf")

data = loader.load()

print(data)
```
```python
from langchain_text_splitters import RecursiveCharacterTextSplitter

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000, chunk_overlap=200, add_start_index=True
)
all_splits = text_splitter.split_documents(data)

print(len(all_splits))
```
Modelos de embeddings: https://docs.langchain.com/oss/python/integrations/text_embedding
```python
from langchain_openai import OpenAIEmbeddings

embeddings = OpenAIEmbeddings(model="text-embedding-3-large")
```
```python
from langchain_core.vectorstores import InMemoryVectorStore

vector_store = InMemoryVectorStore(embeddings)
```
```python
ids = vector_store.add_documents(documents=all_splits)
```
```python
results = vector_store.similarity_search(
    "How many days of vacation does an employee get in their first year?"
)

print(results[0])
```
**Agente RAG**
```python
from langchain.tools import tool

@tool
def search_handbook(query: str) -> str:
    """Search the employee handbook for information"""
    results = vector_store.similarity_search(query)
    return results[0].page_content
```
```python
from langchain.agents import create_agent

agent = create_agent(
    model="gpt-5-nano",
    tools=[search_handbook],
    system_prompt="You are a helpful agent that can search the employee handbook for information."
    )
```
```python
from langchain.messages import HumanMessage

response = agent.invoke(
    {"messages": [HumanMessage(content="How many days of vacation does an employee get in their first year?")]}
)
```
```python
from pprint import pprint

pprint(response)
```

### `bonus_sql.ipynb` — agente con SQL

```python
from langchain_community.utilities import SQLDatabase

db = SQLDatabase.from_uri("sqlite:///resources/Chinook.db")
```
```python
from langchain.tools import tool

@tool
def sql_query(query: str) -> str:

    """Obtain information from the database using SQL queries"""

    try:
        return db.run(query)
    except Exception as e:
        return f"Error: {e}"

sql_query.invoke("SELECT * FROM Artist LIMIT 10")
```
```python
from langchain.agents import create_agent

agent = create_agent(
    model="gpt-5-nano",
    tools=[sql_query]
)
```
```python
from langchain.messages import HumanMessage

question = HumanMessage(content="Who is the most popular artist beginning with 'S' in this database?")

response = agent.invoke(
    {"messages": [question]}
)
```
```python
from pprint import pprint

pprint(response['messages'])
```
```python
print(response["messages"][-3].tool_calls[0]['args']['query'])
```

---

## Resumen del Módulo 2

| Concepto | Idea clave | Código |
|---|---|---|
| MCP | Protocolo abierto («USB de los agentes») para tools, resources y prompts | `MultiServerMCPClient({...})` + `await client.get_tools()` |
| Transporte MCP | `stdio` o `streamable_http` | `"transport": "stdio"` / `"streamable_http"` |
| Contexto | Datos de solo lectura por ejecución; llegan vía tool | `context_schema=` + `context=` + `runtime.context` |
| Estado | Datos mutables; los actualiza el agente con `Command` | `state_schema=` + `Command(update=...)` + `runtime.state` |
| Multiagente | Supervisor → subagentes como tools | `create_agent(tools=[call_subagent_1, ...])` |
| Proyecto | Coordinador + 3 subagentes (vuelos MCP, recintos web, música SQL) | `coordinator`, `WeddingState` |
| Robustez | Devolver errores de tools al agente; limitar búsquedas | `RetryMCPInterceptor`, `search_number` |

## Lista de comprobación

- [ ] Vídeo «Module 2 Introduction» visto
- [ ] `uv` disponible (se usa para el servidor MCP de hora)
- [ ] Notebooks 2.1 a 2.3 ejecutados
- [ ] Proyecto Wedding Planner intentado por tu cuenta y comparado con la solución
- [ ] (Opcional) Bonus RAG y SQL
- [ ] Encuesta «Module 2 Feedback Survey»

**Siguiente:** Módulo 3 · Agente para producción (middleware).

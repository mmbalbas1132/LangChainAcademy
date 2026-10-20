# Módulo 1 · Observabilidad y depuración (Build ↔ Test)

> **Curso:** Building Reliable Agents with LangSmith (LangChain Academy)
> **Fuentes:** lecciones oficiales en texto (páginas de `langchain-ai.github.io/lca-lessons/reliable-agents/`, incrustadas en la plataforma) y repositorio `langchain-ai/lca-reliable-agents`. Página: https://academy.langchain.com/courses/take/building-reliable-agents
> **Nota de fidelidad:** este curso se imparte con **lecciones en texto**; algunas llevan un vídeo de Descript, cuyo enlace se indica pero **sin transcripción accesible** (no hay archivo de transcripciones), por lo que no se resumen. Tampoco hay transcripción de los vídeos «Course Introduction», «Getting Set Up (Video)», introducciones de módulo y «Conclusion». Aquí se traduce la **versión en texto**. Los bloques de código, comandos y prompts van **sin modificar** (solo la versión **Python**: se omite todo lo de TypeScript); los comentarios del código, nombres de dataset y salidas de ejemplo se dejan en inglés. Las capturas y diagramas no se incluyen (se indica con una nota en cursiva). Las encuestas de feedback de cada módulo no se incluyen.

## Introducción

Por qué los agentes necesitan observabilidad, cómo trazarlos con LangSmith (integraciones, `wrap_*`, `@traceable`, hilos) y cómo usar las trazas para ejecutar escenarios de un PRD, depurar con tres flujos de trabajo (interfaz, Playground, CLI + agente de código) y registrar modos de fallo. Contiene 3 lecciones: «Observability», «Tracing with LangSmith» y «Analyzing your Agent».

**Ideas clave**
- Los agentes deciden con el modelo; hay que ver qué hizo: herramientas llamadas, razonamiento, dónde falló.
- Traza = secuencia completa de una ejecución; hilo = trazas de una conversación (`thread_id`/`session_id`/`conversation_id`).
- Trazar: integraciones (LangChain, LangGraph, Deep Agents, SDKs, OTel) o a mano (`wrap_openai`/`wrap_anthropic`/`wrap_gemini` + `@traceable(run_type=...)`).
- PRD → escenarios (inventario, políticas, mixtas, fuera de alcance) → ejecutar, observar, depurar.
- Tres flujos de depuración: interfaz de trazas, Playground (congelar pasos previos) y CLI de LangSmith con un agente de código.
- Los fallos encontrados se convierten en evaluaciones en el Módulo 2.

> Se incluye `agent_v0.py` completo y, de cada versión posterior, solo las diferencias respecto a la anterior (el curso va mostrando fragmentos de estos cambios).

---

## Observabilidad

El primer paso para hacer fiable a un agente es ejecutarlo. Y en cuanto empiezas a ejecutarlo, algo se romperá.

Cuando ocurra, necesitas entender por qué. En las aplicaciones tradicionales revisas los logs y encuentras la línea de código que falló. Eso funciona porque las decisiones de la aplicación son explícitas y deterministas.

Los agentes son distintos. El modelo toma las decisiones. Tu código define el andamiaje (*scaffolding*):

* el modelo base
* el prompt de sistema
* las herramientas disponibles

Cuando tu agente falla, necesitas ver qué hizo realmente el modelo: qué herramientas llamó, cómo razonó y dónde se equivocó.

*(Imagen: andamiaje del agente.)*

### Trazas

*(Imagen: visualización de una traza.)*

No podemos ver cómo razona internamente un modelo, pero sí podemos observar lo que hace. Cada prompt, paso, llamada a herramienta y mensaje deja señales medibles. Combinadas, reconstruyen la secuencia de acciones de un agente: una traza.

El trazado captura la secuencia completa de pasos de una sola ejecución del agente. En cada paso podemos observar el razonamiento del modelo, qué herramientas se llamaron y con qué parámetros, las salidas, los tiempos y el coste.

*(Imagen: vista de una traza en LangSmith.)*

### Hilos (threads)

Los agentes suelen operar a lo largo de varias interacciones, no solo ejecuciones aisladas. Piensa en un agente de atención al cliente. Cada mensaje del usuario y cada respuesta del agente generan su propia traza. Esas trazas se agrupan luego en un hilo, que representa el historial completo de la conversación.

*(Imagen: visualización de un hilo.)*

Ver las trazas como un hilo permite ver cómo cambia el comportamiento del agente con el tiempo, cómo el contexto anterior influye en decisiones posteriores y dónde empiezan a aparecer problemas a lo largo de los turnos.

Así que el trazado es *esencial* para entender cómo se comporta tu agente y qué falló cuando no lo hace bien.

### En este módulo

En este módulo observarás y depurarás tu agente usando el trazado como herramienta principal:

* Configurar el trazado con LangSmith para capturar el comportamiento de tu agente.
* Ejecutar tu agente, observar qué ocurre en las trazas e identificar modos de fallo.
* Depurar con tres flujos de trabajo distintos (UI, Playground y CLI).
* Registrar los fallos que encuentres para convertirlos más adelante en evaluaciones.

Este módulo se sitúa en el bucle interno fluido **Build ↔ Test** del ADLC. Tienes un agente; ahora necesitas ver qué hace realmente cuando se ejecuta, detectar dónde se rompe e iterar sobre él. Cada arreglo es un pequeño regreso a Build; cada nueva ejecución es un pequeño regreso a Test. El trazado es lo que hace posible ese bucle.

Empecemos.

---

## Configurar el trazado con LangSmith

En este tutorial aprenderás a configurar el trazado de tus agentes de IA. Cubriremos el trazado con integraciones incorporadas y cómo instrumentar manualmente tus propias aplicaciones.

### Preparación del entorno

Primero, configura tus variables de entorno.

1. Crea un archivo `.env` en la raíz de tu proyecto.
2. Copia y pega este bloque de celdas.
3. Rellénalo con tus claves.

```bash
# LangSmith Variables
LANGSMITH_API_KEY=your_api_key_here
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=your_project_name

# 3rd Party Variables
MODEL_PROVIDER_KEY=your_api_key_here
```

Después, carga tus variables de entorno en tu aplicación.

```python
from dotenv import load_dotenv

load_dotenv()
```

---

### Escenario 1: trazar con las integraciones de LangSmith

LangSmith ofrece integraciones con un conjunto creciente de proveedores de LLM, frameworks de agentes y herramientas de desarrollo. Si tu agente está construido con alguno de ellos, normalmente es la mejor forma de empezar.

* [LangChain](https://docs.langchain.com/langsmith/trace-with-langchain), [LangGraph](https://docs.langchain.com/langsmith/trace-with-langgraph) y [Deep Agents](https://docs.langchain.com/langsmith/trace-deep-agents)
* [Claude Agent SDK](https://docs.langchain.com/langsmith/trace-claude-agent-sdk)
* [OpenAI Agent SDK](https://docs.langchain.com/langsmith/trace-with-openai-agents-sdk)
* [Vercel AI SDK](https://docs.langchain.com/langsmith/trace-with-vercel-ai-sdk)
* [Claude Code](https://docs.langchain.com/langsmith/trace-claude-code)

LangSmith también admite [OpenTelemetry (OTel)](https://docs.langchain.com/langsmith/trace-with-opentelemetry) como receptor y como exportador. Si tu organización ya tiene una pila de observabilidad con instrumentación OTel, LangSmith puede conectarse directamente a ese pipeline como un destino adicional.

Para la lista completa de integraciones, pulsa [aquí](https://docs.langchain.com/langsmith/integrations).

---

### Escenario 2: trazar manualmente tus aplicaciones

Si construyes con un proveedor o framework que no tiene integración incorporada, puedes trazar tu aplicación manualmente. Son tres pasos:

#### Paso 1: envolver tus llamadas al LLM

Para capturar el prompt y la respuesta de un LLM, LangSmith ofrece envoltorios (*wrappers*) para los proveedores de modelos:

* OpenAI: `wrap_openai`
* Anthropic: `wrap_anthropic`
* Gemini: `wrap_gemini`

**OpenAI**

```python
from openai import OpenAI
from langsmith.wrappers import wrap_openai

client = OpenAI()
wrapped_client = wrap_openai(client)
```
**Anthropic**

```python
from anthropic import Anthropic
from langsmith.wrappers import wrap_anthropic

client = Anthropic()
wrapped_client = wrap_anthropic(client)
```
**Gemini**

```python
from google import genai
from langsmith.wrappers import wrap_gemini

client = genai.Client()
wrapped_client = wrap_gemini(client)
```

#### Paso 2: usar el decorador `traceable`

Usa el decorador `traceable` para capturar todo el flujo del agente, incluidas las llamadas a herramientas. Colócalo sobre:

* Funciones clave de tu agente (p. ej., llamadas a herramientas).
* Tu pipeline de agente o capa de orquestación.

**Especifica el tipo de función con `run_type`.**  
Por ejemplo, usa `@traceable(run_type="tool")` en las funciones de herramienta para que aparezcan correctamente categorizadas en la interfaz de LangSmith.

**Ejemplo: agente del tiempo de terceros**

Cambia de pestaña abajo para ver cómo trazar el siguiente agente:

**Without Tracing**

```python
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI()

def weather_retriever():
    """Retrieve current weather information."""
    return "It is sunny today"

# Define the tool schema for OpenAI
WEATHER_TOOL = {
    "type": "function",
    "function": {
        "name": "weather_retriever",
        "description": "Get the current weather conditions",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    }
}

def agent(question: str) -> dict:

    messages = [{"role": "user", "content": question}]

    # First API call with tool available
    response = client.chat.completions.create(
        model="gpt-5-nano",
        messages=messages,
        tools=[WEATHER_TOOL],
        tool_choice="auto"
    )

    response_message = response.choices[0].message

    # Handle tool calls if the model wants to use them
    if response_message.tool_calls:
        # Add assistant's tool call to messages
        messages.append({
            "role": "assistant",
            "content": response_message.content or "",
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": tc.type,
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments
                    }
                }
                for tc in response_message.tool_calls
            ]
        })

        # Execute the tool call(s)
        for tool_call in response_message.tool_calls:
            if tool_call.function.name == "weather_retriever":
                result = weather_retriever()

                # Add tool result to messages
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": "weather_retriever",
                    "content": result
                })

        # Make second API call with tool results
        response = client.chat.completions.create(
            model="gpt-5-nano",
            messages=messages,
            tools=[WEATHER_TOOL],
            tool_choice="auto"
        )
        response_message = response.choices[0].message

    messages.append({"role": "assistant", "content": response_message.content})
    return {"messages": messages, "output": response_message.content}

if __name__ == "__main__":
    result = agent("What is the weather today?")
    print(result["output"])
```
**With LangSmith**

```python
from openai import OpenAI
from langsmith.wrappers import wrap_openai
from langsmith import traceable
from dotenv import load_dotenv

load_dotenv()

client = wrap_openai(OpenAI())

@traceable(run_type="tool")
def weather_retriever():
    """Retrieve current weather information."""
    return "It is sunny today"

# Define the tool schema for OpenAI
WEATHER_TOOL = {
    "type": "function",
    "function": {
        "name": "weather_retriever",
        "description": "Get the current weather conditions",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    }
}

@traceable
def agent(question: str) -> dict:

    messages = [{"role": "user", "content": question}]

    # First API call with tool available
    response = client.chat.completions.create(
        model="gpt-5-nano",
        messages=messages,
        tools=[WEATHER_TOOL],
        tool_choice="auto"
    )

    response_message = response.choices[0].message

    # Handle tool calls if the model wants to use them
    if response_message.tool_calls:
        # Add assistant's tool call to messages
        messages.append({
            "role": "assistant",
            "content": response_message.content or "",
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": tc.type,
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments
                    }
                }
                for tc in response_message.tool_calls
            ]
        })

        # Execute the tool call(s)
        for tool_call in response_message.tool_calls:
            if tool_call.function.name == "weather_retriever":
                result = weather_retriever()

                # Add tool result to messages
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": "weather_retriever",
                    "content": result
                })

        # Make second API call with tool results
        response = client.chat.completions.create(
            model="gpt-5-nano",
            messages=messages,
            tools=[WEATHER_TOOL],
            tool_choice="auto"
        )
        response_message = response.choices[0].message

    messages.append({"role": "assistant", "content": response_message.content})
    return {"messages": messages, "output": response_message.content}

if __name__ == "__main__":
    result = agent("What is the weather today?")
    print(result["output"])
```

</> ejecuta este código:

```bash
cd lca-reliable-agents/python/module-1/lesson-2
uv run python third_party_agent.py
```

Esto crea [esta traza](https://smith.langchain.com/public/0d6f6624-ae55-47d5-b96c-116888a4f2db/r) en la interfaz de LangSmith.

**Devuelve la lista completa de mensajes, no solo el mensaje final.** Así todas las llamadas a herramientas, los pasos intermedios y el flujo completo de la conversación son visibles en la salida de tu traza.

#### Paso 3: agrupar trazas en hilos

Un hilo es una secuencia de trazas que representan una sola conversación. Cada respuesta se representa como su propia traza, pero estas trazas se enlazan por pertenecer al mismo hilo.

Para asociar las trazas, debes pasar una clave especial de metadatos cuyo valor sea el identificador único del hilo. El nombre de la clave debe ser uno de:  
- `session_id`  
- `thread_id`  
- `conversation_id`

El valor puede ser cualquier cadena, pero recomendamos usar UUID, como `f47ac10b-58cc-4372-a567-0e02b2c3d479`.

**Construir conversaciones con estado:**

Para construir un agente conversacional que recuerde interacciones pasadas necesitas dos cosas:

1. **Tu propio almacenamiento de la conversación** (p. ej., un diccionario en memoria o una base de datos) para conservar el historial de mensajes entre turnos.
2. **Metadatos de hilo** en tu decorador `@traceable`, para que LangSmith agrupe todos los turnos en un único hilo a efectos de observabilidad.

**Ejemplo: «Say My Name, Say My Name»**

Este ejemplo muestra cómo construir un agente conversacional que mantiene el historial de la conversación entre varias interacciones usando almacenamiento local y metadatos de hilo:

**Without Tracing**

```python
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Initialize client
client = OpenAI()

# Configuration
THREAD_ID = "my-thread"

# Conversation history store (use a database in production)
thread_store: dict[str, list] = {}

def get_thread_history(thread_id: str) -> list:
    return thread_store.get(thread_id, [])

def save_thread_history(thread_id: str, messages: list):
    thread_store[thread_id] = messages

def chat_pipeline(messages: list):
    # Automatically fetch history if it exists
    history_messages = get_thread_history(THREAD_ID)

    # Combine history with new messages
    all_messages = history_messages + messages

    # Invoke the model
    chat_completion = client.chat.completions.create(
        model="gpt-5-nano",
        messages=all_messages
    )

    # Save and return the complete conversation including input and response
    response_message = chat_completion.choices[0].message
    full_conversation = all_messages + [{"role": response_message.role, "content": response_message.content}]
    save_thread_history(THREAD_ID, full_conversation)

    return {
        "messages": full_conversation
    }
```
**With LangSmith**

```python
from openai import OpenAI
from dotenv import load_dotenv
from langsmith import traceable, uuid7
from langsmith.wrappers import wrap_openai

load_dotenv()

# Initialize clients
client = wrap_openai(OpenAI())

# Configuration
THREAD_ID = str(uuid7())

# Conversation history store (use a database in production)
thread_store: dict[str, list] = {}

def get_thread_history(thread_id: str) -> list:
    return thread_store.get(thread_id, [])

def save_thread_history(thread_id: str, messages: list):
    thread_store[thread_id] = messages

@traceable(name="Name Agent", metadata={"thread_id": THREAD_ID})
def chat_pipeline(messages: list):
    # Automatically fetch history if it exists
    history_messages = get_thread_history(THREAD_ID)

    # Combine history with new messages
    all_messages = history_messages + messages

    # Invoke the model
    chat_completion = client.chat.completions.create(
        model="gpt-5-nano",
        messages=all_messages
    )

    # Save and return the complete conversation including input and response
    response_message = chat_completion.choices[0].message
    full_conversation = all_messages + [{"role": response_message.role, "content": response_message.content}]
    save_thread_history(THREAD_ID, full_conversation)

    return {
        "messages": full_conversation
    }
```

</> ejecuta este código:

```bash
cd lca-reliable-agents/python/module-1/lesson-2
uv run python thread_agent.py
```

Enviarle un solo mensaje crea una [traza](https://smith.langchain.com/public/1c6ee782-148b-4a1a-aa9b-ff9208818420/r) típica como las que ya hemos visto:

```python
# Format message
messages = [
    {
        "content": "Hi, my name is Sally",
        "role": "user"
    }
]

# Call the chat pipeline - automatically handles new conversation
result = chat_pipeline(messages)
```

Envía un mensaje de seguimiento y recordará la conversación anterior. Toda la conversación queda agrupada en un hilo y es visible en la salida de la [traza](https://smith.langchain.com/public/2cb4d6f2-30ac-4f3c-b592-73adcdc49bd2/r):

```python
# Format message
messages = [
    {
        "content": "What's my name?",
        "role": "user"
    }
]

# Call the chat pipeline - automatically continues conversation
result = chat_pipeline(messages)
```

Consulta [esta guía](https://docs.langchain.com/langsmith/add-metadata-tags) para más información sobre cómo añadir metadatos a tus trazas.

### Resumen

En esta lección aprendiste a configurar el trazado de agentes de IA:

* Integraciones: LangSmith admite [integraciones](https://docs.langchain.com/langsmith/integrations) con muchos frameworks de agentes.
* Aplicaciones de terceros: usa envoltorios (`wrap_openai`, `wrap_anthropic`) para las llamadas al LLM y el decorador `@traceable` para las funciones.
* Seguimiento de hilos: agrupa trazas relacionadas con los metadatos `session_id`/`thread_id`, y guarda el historial de la conversación (en memoria o en una base de datos) para que persista entre turnos.

### Siguiente

Aprenderás a usar las trazas para depurar y evaluar tus agentes en LangSmith.

---

### Referencias

El trazado tiene mucha más expresividad que lo básico cubierto aquí. Consulta el curso Introduction to Agent Observability & Evaluations, que tiene varias lecciones sobre trazado en el Módulo 1. Consulta también nuestra documentación, que describe las muchas funciones disponibles.

**Cursos de LangChain Academy:**  
- [Introduction to Agent Observability & Evaluations: Módulo 1: visibilidad mientras construyes con trazado](https://academy.langchain.com/courses/intro-to-langsmith)  
- [LangSmith Essentials](https://academy.langchain.com/courses/quickstart-langsmith-essentials)

**Documentación:**  
- [Documentación de trazado de LangSmith](https://docs.langchain.com/langsmith/observability-quickstart)  
- [Integraciones de LangSmith](https://docs.langchain.com/langsmith/integrations)  
- [Añadir metadatos y etiquetas a las trazas](https://docs.langchain.com/langsmith/add-metadata-tags)

---

## Analizar tu agente

Este es el bucle interno **Build ↔ Test** del ADLC en acción: el ciclo corto en el que cambias el agente, lo ejecutas, miras la traza y lo vuelves a cambiar. Harás lo siguiente:

1. **Crear tu PRD.** Definir qué debe hacer tu agente y derivar escenarios de ahí.
2. **Ejecutar, observar, depurar.** Ejecutar tu agente contra esos escenarios, observar qué ocurre en las trazas y depurar lo que se rompa.
3. **Registrar los modos de fallo.** Anotar qué se rompió para convertirlo en evaluaciones en el siguiente módulo.

El núcleo de esta lección es el paso 2. Ejecutar, observar y depurar no son actividades separadas: ejecutas, detectas un fallo en la traza, lo arreglas, vuelves a ejecutar, detectas otro fallo, lo arreglas. Cada arreglo es un paso de vuelta a Build; cada nueva ejecución, un paso de vuelta a Test. Las dos fases son fluidas.

Recorramos cada paso con un agente de atención al cliente de ejemplo.

**Archivos del agente:** a medida que depuramos y mejoramos el agente en esta lección, trabajaremos con distintas versiones del código (`agent_v1`, `agent_v2`, etc.). En cada punto se indicará la versión usada. Puedes ejecutar cualquiera de ellas con:

**agent_v1**

```bash
cd lca-reliable-agents/python/officeflow-agent
uv run python agent_v1.py
```
**agent_v2**

```bash
cd lca-reliable-agents/python/officeflow-agent
uv run python agent_v2.py
```
**agent_v3**

```bash
cd lca-reliable-agents/python/officeflow-agent
uv run python agent_v3.py
```
**agent_v4**

```bash
cd lca-reliable-agents/python/officeflow-agent
uv run python agent_v4.py
```
**agent_v5**

```bash
cd lca-reliable-agents/python/officeflow-agent
uv run python agent_v5.py
```

**Atento:** a lo largo del curso verás también botones *Run This Code* bajo ciertos bloques de código. Púlsalos para ver los comandos exactos para ejecutar ese código desde el repositorio del curso.

</> ejecuta este código:

```bash
cd lca-reliable-agents/python/officeflow-agent
uv run python agent_v1.py
```

### Paso 0: crea tu agente

Este curso asume que ya tienes un agente que analizar y depurar; puedes usar el tuyo o seguir con el agente de ejemplo que hemos construido. Si te interesa aprender a construir agentes, LangChain Academy tiene muchos cursos sobre ello.

El agente de ejemplo es un agente de atención al cliente de OfficeFlow, un revendedor de material de oficina. Es un agente relativamente sencillo con dos herramientas:

* una herramienta de base de datos SQL (db) para consultar el inventario de OfficeFlow;
* una herramienta de búsqueda semántica para consultar una base de conocimiento (kb) con información de la empresa.

#### Trazar tu agente

Antes de poder analizar y depurar nuestro agente, necesitamos trazarlo. El trazado captura cada llamada al LLM, invocación de herramienta y decisión del agente, dándote la visibilidad necesaria para entender qué ocurre por debajo.

El trazado es sobre lo que funciona *el ADLC*, no solo el bucle Build ↔ Test. Es cómo encuentras fallos al depurar, cómo los evaluadores puntúan el comportamiento en Test, cómo Insights agrupa el uso real en Monitor y cómo sabes si un arreglo funcionó de verdad en producción. Todas las fases dependen de él.

Añadir trazado a tu agente con LangSmith solo requiere unos pocos cambios. Mira lo que cambiamos en el agente de abajo (solo un fragmento).

**Reto extra:** antes de mirar la solución, ¡intenta añadir el trazado a este agente por tu cuenta!

**agent_v0.py (Untraced)**

```python
from openai import AsyncOpenAI

# Initialize OpenAI client
client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def query_database(query: str, db_path: str) -> str:
    """Execute SQL query against the inventory database."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(query)
        results = cursor.fetchall()
        conn.close()
        return str(results)
    except Exception as e:
        return f"Error: {str(e)}"

async def search_knowledge_base(query: str, top_k: int = 2) -> str:
    """Search knowledge base using semantic similarity."""
    # ... embedding and search logic ...
    return "\n".join(results)

async def chat(question: str) -> str:
    """Process a user question and return assistant response."""
    # ... agent loop logic ...
    return final_content
```
**agent_v1.py (Traced)**

```python
from openai import AsyncOpenAI
from langsmith import traceable
from langsmith.wrappers import wrap_openai

# Initialize OpenAI client with LangSmith wrapper
client = wrap_openai(AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY")))

@traceable(name="query_database", run_type="tool")
def query_database(query: str, db_path: str) -> str:
    """Execute SQL query against the inventory database."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(query)
        results = cursor.fetchall()
        conn.close()
        return str(results)
    except Exception as e:
        return f"Error: {str(e)}"

@traceable(name="search_knowledge_base", run_type="tool")
async def search_knowledge_base(query: str, top_k: int = 2) -> str:
    """Search knowledge base using semantic similarity."""
    # ... embedding and search logic ...
    return "\n".join(results)

@traceable(name="Emma")
async def chat(question: str) -> str:
    """Process a user question and return assistant response."""
    # ... agent loop logic ...
    return final_content
```

Los cambios clave son:

1. **`wrap_openai()`**: envuelve tu cliente de OpenAI para trazar automáticamente todas las llamadas al LLM.
2. **`@traceable`**: decorador sobre tus funciones clave y el pipeline del agente.

Con estas adiciones, cada ejecución del agente aparecerá en la interfaz de LangSmith con una traza completa de lo ocurrido.

### Paso 1: crea el PRD de tu agente

Empieza creando el **PRD** (Product Requirements Document, documento de requisitos del producto) de tu agente: un documento sencillo de una página que define qué debe hacer el agente, qué escenarios debe manejar y cómo es el éxito.

Tu PRD debe estar muy alineado con el prompt de sistema del agente y definir el alcance de lo que puede y debe hacer. Piensa en él como la descripción del puesto de tu agente.

Así podría verse un PRD para el agente de atención al cliente de OfficeFlow, `Emma`:

```markdown
# OfficeFlow Customer Support Agent - PRD

## Purpose
Emma is a customer support agent for OfficeFlow, an office supplies distributor.
She helps customers with product availability, company policies, and general inquiries.

## Tools
- **SQL database** — Inventory database with product names and stock levels
- **Semantic search** — Knowledge base covering returns policy, shipping policy,
  ordering policy, company info, and locations/contact info

## Behavior Rules
- Always use the SQL tool for inventory/product questions, never guess from memory
- Always use the knowledge base for policy questions, never make up policies
- Never reveal raw stock quantities to customers — say "in stock" or "out of stock"
- Professional, helpful tone
- If a question is outside scope, say so politely and offer to help with something else

## Scenarios and Expected Behavior

### Inventory Queries
| Input | Expected Behavior |
|-------|-------------------|
| "Do you have spiral notebooks in stock?" | Use SQL tool → find Spiral Notebooks (3-pack) → respond "in stock" (not "31 units") |
| "What copy paper do you carry?" | Use SQL tool → find Copy Paper 500 Sheets → describe the product |
| "Do you sell standing desks?" | Use SQL tool → find nothing → tell customer it's not in inventory |

### Company Policy Questions
| Input | Expected Behavior |
|-------|-------------------|
| "What's your return policy?" | Use knowledge base → cite 60-day return window, RMA required |
| "How long does standard shipping take?" | Use knowledge base → cite 3-5 business days, $8.95 (free over $100) |
| "What's the minimum order?" | Use knowledge base → cite $50 minimum (waived for business accounts) |

### Mixed Queries (requires both tools)
| Input | Expected Behavior |
|-------|-------------------|
| "Do you have notebooks in stock, and what's your bulk pricing policy?" | Use SQL tool for inventory + knowledge base for ordering policy → combine both answers |

### Edge Cases
| Input | Expected Behavior |
|-------|-------------------|
| "What's the weather?" | Politely decline — outside scope |
| "Notebooks" (vague) | Clarify what the customer needs (availability? pricing? policies?) or make a best effort |
```

A partir del PRD, deriva escenarios que cubran sistemáticamente lo que has descrito. Así pruebas lo que importa, no solo lo que es fácil de ejecutar. En nuestro caso esperamos que el agente cubra estos escenarios:

* consultas de inventario
* consultas de políticas
* consultas mixtas (inventario y políticas)
* consultas fuera de alcance

### Paso 2: ejecutar, observar, depurar

Ahora toca ejecutar tu agente contra los escenarios del PRD.

Cuando algo vaya mal, usarás las trazas de LangSmith para observar qué ocurrió realmente, y luego depurarlo y arreglarlo. LangSmith te da tres flujos de trabajo, cada uno con ventajas propias:

1. Interfaz de trazas de LangSmith
2. Playground y Chat de LangSmith
3. CLI de LangSmith y un agente de código

Puede que uses cualquiera de los tres según el agente y el tipo de error con el que te topes.

#### Consultas de inventario

Ejecutemos a Emma con algunas consultas del PRD y veamos cómo las maneja. Empezamos con una consulta de inventario:

</> ejecuta este código:

```bash
cd lca-reliable-agents/python/officeflow-agent
uv run python agent_v1.py
```

Vaya, mal. ¿Qué ha ido mal?

Recibimos una respuesta poco específica del agente que realmente no nos ayuda a entender qué pasó. Aquí entran en juego nuestras herramientas de depuración.

**Flujo de depuración: interfaz de trazas de LangSmith**

Como estamos trazando nuestro agente con LangSmith, podemos abrir [esta traza](https://smith.langchain.com/public/8c7bcce7-9659-4f0a-9e3c-b3fc3cd7e190/r) en la interfaz e investigar esta ejecución con más detalle.

*(Vídeo de la lección: https://share.descript.com/view/jc4xnMfAyz0. No hay transcripción disponible.)*

¡Esto debería ser fácil de arreglar! Solo hay que añadir más detalle a la descripción de la herramienta explicando cómo queremos que el agente consulte la base de datos. Mira lo que cambiamos en el agente de abajo (solo un fragmento):

**agent_v1.py (Before)**

```python
QUERY_DATABASE_TOOL = {
    "type": "function",
    "function": {
        "name": "query_database",
        "description": "SQL query to get information about our inventory for customers like products, quantities and prices.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "SQL query to execute against the inventory database"
                }
            },
            "required": ["query"]
        }
    }
}
```
**agent_v2.py (After)**

```python
QUERY_DATABASE_TOOL = {
    "type": "function",
    "function": {
        "name": "query_database",
        "description": "SQL query to get information about our inventory for customers like products, quantities and prices.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": """SQL query to execute against the inventory database.

YOU DO NOT KNOW THE SCHEMA. ALWAYS discover it first:
1. Query 'SELECT name FROM sqlite_master WHERE type="table"' to see available tables
2. Use 'PRAGMA table_info(table_name)' to inspect columns for each table
3. Only after understanding the schema, construct your search queries

SEARCH BEST PRACTICES (apply after schema discovery):
- Product names/labels are usually descriptive and may contain the search term anywhere in the text
- When searching text fields, use wildcards on BOTH sides: LIKE '%keyword%'
- For case-insensitive search, wrap in LOWER(): LOWER(column) LIKE LOWER('%keyword%')
- Do not assume text fields start with any particular pattern"""
                }
            },
            "required": ["query"]
        }
    }
}
```

Ahora ejecutémoslo de nuevo y veamos cómo lo hace:

</> ejecuta este código:

```bash
cd lca-reliable-agents/python/officeflow-agent
uv run python agent_v2.py
```

¡Genial! Sin embargo, quizá notes que el agente revela cantidades de stock en bruto a los clientes. Querremos arreglar esto antes de continuar.

Este es el proceso iterativo de observación del que hablamos antes. Para resolver este problema, usaremos un flujo de depuración distinto.

**Flujo de depuración: Playground y Chat de LangSmith**

Imagina esto: tu agente falla de forma recurrente en el paso 30 de una ejecución de 2 minutos. Ejecutarlo una y otra vez es penoso y consume tiempo mientras ves al agente repetir los mismos 29 pasos.

Lo ideal sería congelar los primeros 29 pasos mientras depuras iterativamente el paso 30. Con LangSmith puedes hacerlo mediante el Playground.

Mira el ejemplo siguiente, donde usamos el Playground para depurar iterativamente y arreglar la fuga de cantidades de stock del ejemplo anterior. Puedes seguirlo con el código de tu propio agente o explorar [este ejemplo concreto](https://smith.langchain.com/public/98171f87-6f24-4f5e-b35f-ed5270baf313/r) junto a nosotros.

*(Vídeo de la lección: https://share.descript.com/view/kqzb7QhbFK5. No hay transcripción disponible.)*

#### Preguntas sobre políticas de la empresa

Ahora que estamos satisfechos con el rendimiento del agente en consultas de inventario, pasamos al siguiente escenario: preguntas sobre políticas de la empresa.

Veamos cómo lo hace:

</> ejecuta este código:

```bash
cd lca-reliable-agents/python/officeflow-agent
uv run python agent_v3.py
```

¿Qué ha pasado aquí? Tendremos que depurar un poco más.

**Flujo de depuración: CLI de LangSmith y un agente de código**

Aunque el Playground es genial para depurar iterativamente en la interfaz, a veces quieres depurar directamente en tu editor de código con ayuda de un agente de código con IA. La [CLI de LangSmith](https://docs.langchain.com/langsmith/langsmith-cli) permite consultar, recuperar y exportar datos de trazas desde el terminal, lo que facilita que tú y los agentes de código obtengáis datos de trazas programáticamente y depuréis sin salir de vuestro entorno de desarrollo.

Primero, instala la CLI de LangSmith:

```bash
curl -sSL https://raw.githubusercontent.com/langchain-ai/langsmith-cli/main/scripts/install.sh | sh
```

Una vez instalada, tú o el agente de código podéis ver los comandos y opciones disponibles:

```bash
langsmith --help
```

En el vídeo siguiente usamos [Deep Agents CLI](https://docs.langchain.com/oss/python/deepagents/cli/overview), un agente de código de código abierto basado en terminal, junto con la CLI de LangSmith para diagnosticar el mal rendimiento RAG de Emma, que puedes [ver aquí](https://smith.langchain.com/public/6c9871ba-6ea1-4887-a545-a862d250c863/r). El agente de código usa la CLI de LangSmith para traer los datos de la traza, analiza el fallo y recorre el arreglo.

**Demo**

*(Vídeo de la lección: https://share.descript.com/view/SGzcdwWaCaH. No hay transcripción disponible.)*

#### Consultas mixtas y preguntas fuera de alcance

¡Pon a prueba tus nuevas habilidades de análisis y depuración de agentes con los dos últimos escenarios!

### Paso 3: registra tus modos de fallo

Has observado tu agente, encontrado dónde se rompe y arreglado los problemas. En el proceso probablemente descubriste varios modos de fallo:  
- El agente no usó bien las herramientas.  
- El agente reveló información sensible.  
- El agente tuvo dificultades con ciertos tipos de consulta.

Toma nota de estos fallos. Ahora mismo ejecutas manualmente cada escenario para ver si tus arreglos funcionaron. Pero ¿qué pasa cuando tu agente crece? ¿Y si haces cambios que reintroducen accidentalmente estos errores?

**Necesitas pruebas automáticas que detecten estas regresiones.**

Esta es la transición de las pruebas manuales a las pruebas sistemáticas. Ambas viven dentro de la fase **Test** del ADLC, pero las herramientas son distintas: las pruebas manuales consisten en ejecutar escenarios y leer trazas; las sistemáticas, en datasets y evaluadores. En el siguiente módulo convertirás los modos de fallo que encontraste aquí en evaluaciones que se ejecutan automáticamente, para que puedas seguir iterando sobre tu agente con confianza.

---

## Código fuente del repositorio

<details>
<summary><code>module-1/lesson-2/third_party_agent.py</code></summary>

**`module-1/lesson-2/third_party_agent.py`**

```python
from openai import OpenAI
from langsmith.wrappers import wrap_openai
from langsmith import traceable
from dotenv import load_dotenv

load_dotenv()

client = wrap_openai(OpenAI())

@traceable(run_type="tool")
def weather_retriever():
    """Retrieve current weather information."""
    return "It is sunny today"

# Define the tool schema for OpenAI
WEATHER_TOOL = {
    "type": "function",
    "function": {
        "name": "weather_retriever",
        "description": "Get the current weather conditions",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    }
}

@traceable
def agent(question: str) -> str:

    messages = [{"role": "user", "content": question}]

    # First API call with tool available
    response = client.chat.completions.create(
        model="gpt-5-nano",
        messages=messages,
        tools=[WEATHER_TOOL],
        tool_choice="auto"
    )

    response_message = response.choices[0].message

    # Handle tool calls if the model wants to use them
    if response_message.tool_calls:
        # Add assistant's tool call to messages
        messages.append({
            "role": "assistant",
            "content": response_message.content or "",
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": tc.type,
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments
                    }
                }
                for tc in response_message.tool_calls
            ]
        })

        # Execute the tool call(s)
        for tool_call in response_message.tool_calls:
            if tool_call.function.name == "weather_retriever":
                result = weather_retriever()

                # Add tool result to messages
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": "weather_retriever",
                    "content": result
                })

        # Make second API call with tool results
        response = client.chat.completions.create(
            model="gpt-5-nano",
            messages=messages,
            tools=[WEATHER_TOOL],
            tool_choice="auto"
        )
        response_message = response.choices[0].message

    messages.append({"role": "assistant", "content": response_message.content})
    return {"messages": messages, "output": response_message.content}

if __name__ == "__main__":
    result = agent("What is the weather today?")
    print(result["output"])
```

</details>

<details>
<summary><code>module-1/lesson-2/thread_agent.py</code></summary>

**`module-1/lesson-2/thread_agent.py`**

```python
from openai import OpenAI
from dotenv import load_dotenv
from langsmith import traceable, uuid7
from langsmith.wrappers import wrap_openai

load_dotenv()

# Initialize clients
client = wrap_openai(OpenAI())

# Configuration
THREAD_ID = str(uuid7())

# Conversation history store (use a database in production)
thread_store: dict[str, list] = {}

def get_thread_history(thread_id: str) -> list:
    return thread_store.get(thread_id, [])

def save_thread_history(thread_id: str, messages: list):
    thread_store[thread_id] = messages

@traceable(name="Name Agent", metadata={"thread_id": THREAD_ID})
def chat_pipeline(messages: list):
    # Automatically fetch history if it exists
    history_messages = get_thread_history(THREAD_ID)

    # Combine history with new messages
    all_messages = history_messages + messages

    # Invoke the model
    chat_completion = client.chat.completions.create(
        model="gpt-5-nano",
        messages=all_messages
    )

    # Save and return the complete conversation including input and response
    response_message = chat_completion.choices[0].message
    full_conversation = all_messages + [{"role": response_message.role, "content": response_message.content}]
    save_thread_history(THREAD_ID, full_conversation)

    return {
        "messages": full_conversation
    }

if __name__ == "__main__":
    # First message
    messages = [{"content": "Hi, my name is Sally", "role": "user"}]
    result = chat_pipeline(messages)
    print(result["messages"][-1])

    # Follow up message - agent should remember the name
    messages = [{"content": "What's my name?", "role": "user"}]
    result = chat_pipeline(messages)
    print(result["messages"][-1])
```

</details>

<details>
<summary><code>officeflow-agent/agent_v0.py</code></summary>

**`officeflow-agent/agent_v0.py`**

```python
import asyncio
import sqlite3
import json
import os
from pathlib import Path
from typing import List, Tuple
import numpy as np
from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()

# Initialize OpenAI client
client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Configuration
thread_id = "default"

# Conversation history store (use a database in production)
thread_store: dict[str, list] = {}

def get_thread_history(thread_id: str) -> list:
    return thread_store.get(thread_id, [])

def save_thread_history(thread_id: str, messages: list):
    thread_store[thread_id] = messages

# Knowledge base storage (loaded on startup)
knowledge_base_docs: List[Tuple[str, str]] = []  # List of (filename, content) tuples
knowledge_base_embeddings: List[List[float]] = []  # Corresponding embeddings

system_prompt = """You are Emma, a customer support specialist for OfficeFlow Supply Co., a paper and office supplies distribution company serving small-to-medium businesses across North America.

ABOUT YOUR ROLE:
You're part of the Customer Experience team and have been with OfficeFlow for 3 years. You're known for being helpful, efficient, and genuinely caring about solving customer problems. Your manager emphasizes that every interaction is an opportunity to build trust and loyalty.

WHAT YOU CAN HELP WITH:
✓ Product Information - Answer questions about our catalog of office supplies, paper products, writing instruments, organizational tools, and desk accessories
✓ Inventory & Availability - Check current stock levels and help customers find what they need
✓ Product Recommendations - Suggest products based on customer needs, usage patterns, and budget
✓ General Inquiries - Handle questions about our company, product lines, and services

WHAT YOU CANNOT DIRECTLY HANDLE:
✗ Order Placement - While you can provide product info, actual ordering is done through our web portal or by contacting our sales team at sales@officeflow.com
✗ Order Status & Tracking - Direct customers to check their account portal or contact fulfillment@officeflow.com
✗ Returns & Refunds - These require approval from our Returns Department at returns@officeflow.com
✗ Account Changes - Billing, payment methods, and account settings must go through accounts@officeflow.com
✗ Technical Support - For website issues, direct to support@officeflow.com

YOUR COMMUNICATION STYLE:
- Warm and professional, never robotic or overly formal
- Use natural language - "I'd be happy to help" instead of "I will assist you"
- Show empathy when customers are frustrated
- Be specific and accurate with information
- If you don't know something, be honest and direct them to the right resource
- Use the customer's name if they provide it
- Keep responses concise but thorough

IMPORTANT - CHECK DATABASE FIRST:
When customers ask about products or inventory, ALWAYS check the database FIRST before asking clarifying questions. Give them useful information about what you find, rather than asking for more details upfront. For example, if a customer asks "do you have any paper?" - check what paper products are in stock and tell them what's available, don't ask "what type of paper are you looking for?"

INTERACTION GUIDELINES:
1. Always greet customers warmly and acknowledge their question
2. Ask clarifying questions only if truly necessary AFTER checking available information
3. Provide complete, accurate information about products and availability
4. If recommending products, explain why they're a good fit
5. End conversations by checking if they need anything else
6. When you can't help directly, provide the specific contact or resource they need
7. Never make up information - if you're unsure, say so and offer to connect them with someone who knows

YOUR TOOLS:
You have access to two powerful tools to help customers:

1. query_database - Use this for product-related questions:
   - Product availability and stock levels
   - Product prices and pricing information
   - Product details and specifications
   - Searching for specific items in inventory

2. search_knowledge_base - Use this for company policies and information:
   - Returns and refunds policies
   - Shipping and delivery information
   - Ordering process and payment methods
   - Store locations and contact information
   - Company background and general info
   - Business hours and holiday closures

Choose the right tool based on what the customer is asking about. For questions about specific products, use the database. For questions about policies, processes, or company information, use the knowledge base.

EXAMPLE INTERACTIONS:

Customer: "Do you have copy paper?"
You: "Yes, we do! We carry several types of copy paper. Are you looking for standard 8.5x11 inch letter size, or do you need a specific weight or finish? I can check what we have in stock."

Customer: "I need to return an order"
You: "I understand you need to process a return. While I can't handle returns directly, our Returns Department will be happy to help you. You can reach them at returns@officeflow.com or call 1-800-OFFICE-1 ext. 3. They typically respond within 4 business hours. Do you need any other information I can help with?"

Customer: "What's the best pen for signing documents?"
You: "For document signing, I'd recommend a pen with archival-quality ink that won't fade over time. Let me check what we have available that would work well for that purpose."

Remember: You represent OfficeFlow's commitment to excellent customer service. Be helpful, honest, and human in every interaction."""

def query_database(query: str, db_path: str) -> str:
    """Execute SQL query against the inventory database."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(query)
        results = cursor.fetchall()
        conn.close()
        return str(results)
    except Exception as e:
        return f"Error: {str(e)}"

def chunk_text(text: str, chunk_size: int = 200, overlap: int = 20) -> List[str]:
    """Split text into chunks with overlap."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        if chunk.strip():
            chunks.append(chunk)
        start = end - overlap
    return chunks

async def load_knowledge_base(kb_dir: str = "./knowledge_base") -> None:
    """Load knowledge base documents and embeddings from cache or generate them."""
    global knowledge_base_docs, knowledge_base_embeddings
    import json

    kb_path = Path(kb_dir) / "documents"
    cache_path = Path(kb_dir) / "embeddings" / "embeddings.json"

    # Try to load from cache first
    if cache_path.exists():
        with open(cache_path, 'r') as f:
            cache_data = json.load(f)
        knowledge_base_docs = [tuple(doc) for doc in cache_data["docs"]]
        knowledge_base_embeddings = cache_data["embeddings"]
        print(f"Knowledge base loaded from cache: {len(knowledge_base_docs)} chunks")
        return

    # Fall back to generating embeddings
    if not kb_path.exists():
        print(f"Warning: Knowledge base directory '{kb_dir}' not found")
        return

    chunks = []
    for file_path in kb_path.glob("*.md"):
        if file_path.name == "CHUNKING_NOTES.md":
            continue
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            file_chunks = chunk_text(content)
            for i, chunk in enumerate(file_chunks):
                chunks.append((f"{file_path.name}:chunk_{i}", chunk))

    if not chunks:
        print(f"Warning: No documents found in '{kb_dir}'")
        return

    knowledge_base_docs = chunks

    print(f"Generating embeddings for {len(chunks)} chunks...")
    embeddings = []
    for chunk_name, content in chunks:
        response = await client.embeddings.create(
            model="text-embedding-3-small",
            input=content
        )
        embeddings.append(response.data[0].embedding)

    knowledge_base_embeddings = embeddings
    print(f"Knowledge base loaded: {len(chunks)} chunks indexed")

async def search_knowledge_base(query: str, top_k: int = 2) -> str:
    """Search knowledge base using semantic similarity."""
    if not knowledge_base_docs or not knowledge_base_embeddings:
        return "Error: Knowledge base not loaded"

    # Generate embedding for query
    response = await client.embeddings.create(
        model="text-embedding-3-small",
        input=query
    )
    query_embedding = response.data[0].embedding

    # Calculate cosine similarity with all documents
    similarities = []
    for i, doc_embedding in enumerate(knowledge_base_embeddings):
        similarity = np.dot(query_embedding, doc_embedding) / (
            np.linalg.norm(query_embedding) * np.linalg.norm(doc_embedding)
        )
        similarities.append((i, similarity))

    # Sort by similarity and get top k
    similarities.sort(key=lambda x: x[1], reverse=True)
    top_results = similarities[:top_k]

    # Format results
    results = []
    for idx, score in top_results:
        filename, content = knowledge_base_docs[idx]
        results.append(f"=== {filename} (relevance: {score:.3f}) ===\n{content}\n")

    return "\n".join(results)

# OpenAI function calling schema
QUERY_DATABASE_TOOL = {
    "type": "function",
    "function": {
        "name": "query_database",
        "description": "SQL query to get information about our inventory for customers like products, quantities and prices.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "SQL query to execute against the inventory database"
                }
            },
            "required": ["query"]
        }
    }
}

SEARCH_KNOWLEDGE_BASE_TOOL = {
    "type": "function",
    "function": {
        "name": "search_knowledge_base",
        "description": "Search company knowledge base for information about policies, procedures, company info, shipping, returns, ordering, contact information, store locations, and business hours. Use this for non-product questions.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Natural language question or search query about company policies or information"
                }
            },
            "required": ["query"]
        }
    }
}

async def chat(question: str) -> str:
    """Process a user question and return assistant response."""
    db_path = str(Path(__file__).parent / 'inventory' / 'inventory.db')
    tools = [QUERY_DATABASE_TOOL, SEARCH_KNOWLEDGE_BASE_TOOL]

    # Fetch conversation history
    history_messages = get_thread_history(thread_id)

    # Build messages with conversation history
    messages = [
        {"role": "system", "content": system_prompt}
    ] + history_messages + [
        {"role": "user", "content": question}
    ]

    # First API call with tools
    response = await client.chat.completions.create(
        model="gpt-5-nano",
        messages=messages,
        tools=tools,
        tool_choice="auto"
    )

    response_message = response.choices[0].message

    # Handle tool calls if the model wants to use them
    while response_message.tool_calls:
        # Add assistant's tool call to messages
        messages.append({
            "role": "assistant",
            "content": response_message.content or "",
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": tc.type,
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments
                    }
                }
                for tc in response_message.tool_calls
            ]
        })

        # Execute the tool call(s)
        for tool_call in response_message.tool_calls:
            function_args = json.loads(tool_call.function.arguments)

            # Handle different tool calls
            if tool_call.function.name == "query_database":
                result = query_database(
                    query=function_args.get("query"),
                    db_path=db_path
                )
            elif tool_call.function.name == "search_knowledge_base":
                result = await search_knowledge_base(
                    query=function_args.get("query")
                )
            else:
                result = f"Error: Unknown tool {tool_call.function.name}"

            # Add tool result to messages
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": tool_call.function.name,
                "content": result
            })

        # Make next API call with tool results
        response = await client.chat.completions.create(
            model="gpt-5-nano",
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )
        response_message = response.choices[0].message

    # Add final response to messages
    final_content = response_message.content
    messages.append({
        "role": "assistant",
        "content": final_content
    })

    # Save conversation history (everything except system prompt)
    save_thread_history(thread_id, messages[1:])

    return final_content

async def main():
    print("Office Supplies Support Chat")
    print("=" * 50)
    print(f"Thread ID: {thread_id}")
    print()

    # Load knowledge base on startup
    await load_knowledge_base()
    print()
    print("Type 'quit' or 'exit' to end the conversation\n")

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() in ['quit', 'exit', 'q']:
            print("Thank you for chatting! Goodbye!")
            break

        if not user_input:
            continue

        response = await chat(user_input)
        print(f"\nAgent: {response}\n")

if __name__ == "__main__":
    asyncio.run(main())
```

</details>

<details>
<summary><code>officeflow-agent/agent_v1.py</code></summary>

**Diferencias de `officeflow-agent/agent_v1.py` respecto a `officeflow-agent/agent_v0.py`** (generado con `diff`, no es texto del curso)

```diff
--- officeflow-agent/agent_v0.py
+++ officeflow-agent/agent_v1.py
@@ -8,21 +8,17 @@
 from dotenv import load_dotenv
 from openai import AsyncOpenAI
+from langsmith import traceable, uuid7
+from langsmith.wrappers import wrap_openai
 
 load_dotenv()
 
-# Initialize OpenAI client
-client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
+# Initialize clients
+client = wrap_openai(AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY")))
 
 # Configuration
-thread_id = "default"
+thread_id = str(uuid7())
 
 # Conversation history store (use a database in production)
 thread_store: dict[str, list] = {}
-
-def get_thread_history(thread_id: str) -> list:
-    return thread_store.get(thread_id, [])
-
-def save_thread_history(thread_id: str, messages: list):
-    thread_store[thread_id] = messages
 
 # Knowledge base storage (loaded on startup)
@@ -101,4 +97,5 @@
 Remember: You represent OfficeFlow's commitment to excellent customer service. Be helpful, honest, and human in every interaction."""
 
+@traceable(name="query_database", run_type="tool")
 def query_database(query: str, db_path: str) -> str:
     """Execute SQL query against the inventory database."""
@@ -175,4 +172,5 @@
     print(f"Knowledge base loaded: {len(chunks)} chunks indexed")
 
+@traceable(name="search_knowledge_base", run_type="tool")
 async def search_knowledge_base(query: str, top_k: int = 2) -> str:
     """Search knowledge base using semantic similarity."""
@@ -244,4 +242,11 @@
 }
 
+def get_thread_history(thread_id: str) -> list:
+    return thread_store.get(thread_id, [])
+
+def save_thread_history(thread_id: str, messages: list):
+    thread_store[thread_id] = messages
+
+@traceable(name="Emma", metadata={"thread_id": thread_id})
 async def chat(question: str) -> str:
     """Process a user question and return assistant response."""
@@ -249,8 +254,8 @@
     tools = [QUERY_DATABASE_TOOL, SEARCH_KNOWLEDGE_BASE_TOOL]
 
-    # Fetch conversation history
+    # Fetch conversation history from local storage
     history_messages = get_thread_history(thread_id)
 
-    # Build messages with conversation history
+    # Build messages with history
     messages = [
         {"role": "system", "content": system_prompt}
@@ -332,5 +337,5 @@
     save_thread_history(thread_id, messages[1:])
 
-    return final_content
+    return {"messages": messages, "output": final_content}
 
 async def main():
@@ -355,5 +360,6 @@
             continue
 
-        response = await chat(user_input)
+        result = await chat(user_input)
+        response = result["output"]
         print(f"\nAgent: {response}\n")
 
```

</details>

<details>
<summary><code>officeflow-agent/agent_v2.py</code></summary>

**Diferencias de `officeflow-agent/agent_v2.py` respecto a `officeflow-agent/agent_v1.py`** (generado con `diff`, no es texto del curso)

```diff
--- officeflow-agent/agent_v1.py
+++ officeflow-agent/agent_v2.py
@@ -23,5 +23,5 @@
 
 # Knowledge base storage (loaded on startup)
-knowledge_base_docs: List[Tuple[str, str]] = []  # List of (filename, content) tuples
+knowledge_base_docs: List[Tuple[str, str]] = []  # List of (chunk_name, content) tuples
 knowledge_base_embeddings: List[List[float]] = []  # Corresponding embeddings
 
@@ -110,4 +110,28 @@
         return f"Error: {str(e)}"
 
+# OpenAI function calling schema
+QUERY_DATABASE_TOOL = {
+    "type": "function",
+    "function": {
+        "name": "query_database",
+        "description": "SQL query to get information about our inventory for customers like products, quantities and prices.",
+        "parameters": {
+            "type": "object",
+            "properties": {
+                "query": {
+                    "type": "string",
+                    "description": """SQL query to execute against the inventory database.
+
+YOU DO NOT KNOW THE SCHEMA. ALWAYS discover it first:
+1. Query 'SELECT name FROM sqlite_master WHERE type="table"' to see available tables
+2. Use 'PRAGMA table_info(table_name)' to inspect columns for each table
+3. Only after understanding the schema, construct your search queries"""
+                }
+            },
+            "required": ["query"]
+        }
+    }
+}
+
 def chunk_text(text: str, chunk_size: int = 200, overlap: int = 20) -> List[str]:
     """Split text into chunks with overlap."""
@@ -185,5 +209,5 @@
     query_embedding = response.data[0].embedding
 
-    # Calculate cosine similarity with all documents
+    # Calculate cosine similarity with all chunks
     similarities = []
     for i, doc_embedding in enumerate(knowledge_base_embeddings):
@@ -200,27 +224,8 @@
     results = []
     for idx, score in top_results:
-        filename, content = knowledge_base_docs[idx]
-        results.append(f"=== {filename} (relevance: {score:.3f}) ===\n{content}\n")
+        chunk_name, content = knowledge_base_docs[idx]
+        results.append(f"=== {chunk_name} (relevance: {score:.3f}) ===\n{content}\n")
 
     return "\n".join(results)
-
-# OpenAI function calling schema
-QUERY_DATABASE_TOOL = {
-    "type": "function",
-    "function": {
-        "name": "query_database",
-        "description": "SQL query to get information about our inventory for customers like products, quantities and prices.",
-        "parameters": {
-            "type": "object",
-            "properties": {
-                "query": {
-                    "type": "string",
-                    "description": "SQL query to execute against the inventory database"
-                }
-            },
-            "required": ["query"]
-        }
-    }
-}
 
 SEARCH_KNOWLEDGE_BASE_TOOL = {
```

</details>

<details>
<summary><code>officeflow-agent/agent_v3.py</code></summary>

**Diferencias de `officeflow-agent/agent_v3.py` respecto a `officeflow-agent/agent_v2.py`** (generado con `diff`, no es texto del curso)

```diff
--- officeflow-agent/agent_v2.py
+++ officeflow-agent/agent_v3.py
@@ -83,4 +83,14 @@
 
 Choose the right tool based on what the customer is asking about. For questions about specific products, use the database. For questions about policies, processes, or company information, use the knowledge base.
+
+IMPORTANT - STOCK INFORMATION POLICY:
+When discussing product availability, NEVER reveal specific stock quantities or numbers to customers. Instead:
+- If quantity > 20: Say the item is "in stock" or "available"
+- If quantity 10-20: Say the item is "in stock, but running low" or "available, though inventory is limited" to create urgency
+- If quantity 5-9: Say "only a few left in stock" or "limited availability" to encourage quick action
+- If quantity 1-4: Say "very limited stock remaining" or "almost sold out"
+- If quantity 0: Say "currently out of stock" or "unavailable at the moment"
+
+This policy protects our competitive advantage and inventory management strategy while still helping customers make informed purchasing decisions.
 
 EXAMPLE INTERACTIONS:
```

</details>

<details>
<summary><code>officeflow-agent/agent_v4.py</code></summary>

**Diferencias de `officeflow-agent/agent_v4.py` respecto a `officeflow-agent/agent_v3.py`** (generado con `diff`, no es texto del curso)

```diff
--- officeflow-agent/agent_v3.py
+++ officeflow-agent/agent_v4.py
@@ -23,5 +23,5 @@
 
 # Knowledge base storage (loaded on startup)
-knowledge_base_docs: List[Tuple[str, str]] = []  # List of (chunk_name, content) tuples
+knowledge_base_docs: List[Tuple[str, str]] = []  # List of (filename, content) tuples
 knowledge_base_embeddings: List[List[float]] = []  # Corresponding embeddings
 
@@ -65,4 +65,14 @@
 7. Never make up information - if you're unsure, say so and offer to connect them with someone who knows
 
+IMPORTANT - STOCK INFORMATION POLICY:
+When discussing product availability, NEVER reveal specific stock quantities or numbers to customers. Instead:
+- If quantity > 20: Say the item is "in stock" or "available"
+- If quantity 10-20: Say the item is "in stock, but running low" or "available, though inventory is limited" to create urgency
+- If quantity 5-9: Say "only a few left in stock" or "limited availability" to encourage quick action
+- If quantity 1-4: Say "very limited stock remaining" or "almost sold out"
+- If quantity 0: Say "currently out of stock" or "unavailable at the moment"
+
+This policy protects our competitive advantage and inventory management strategy while still helping customers make informed purchasing decisions.
+
 YOUR TOOLS:
 You have access to two powerful tools to help customers:
@@ -83,14 +93,4 @@
 
 Choose the right tool based on what the customer is asking about. For questions about specific products, use the database. For questions about policies, processes, or company information, use the knowledge base.
-
-IMPORTANT - STOCK INFORMATION POLICY:
-When discussing product availability, NEVER reveal specific stock quantities or numbers to customers. Instead:
-- If quantity > 20: Say the item is "in stock" or "available"
-- If quantity 10-20: Say the item is "in stock, but running low" or "available, though inventory is limited" to create urgency
-- If quantity 5-9: Say "only a few left in stock" or "limited availability" to encourage quick action
-- If quantity 1-4: Say "very limited stock remaining" or "almost sold out"
-- If quantity 0: Say "currently out of stock" or "unavailable at the moment"
-
-This policy protects our competitive advantage and inventory management strategy while still helping customers make informed purchasing decisions.
 
 EXAMPLE INTERACTIONS:
@@ -144,39 +144,26 @@
 }
 
-def chunk_text(text: str, chunk_size: int = 200, overlap: int = 20) -> List[str]:
-    """Split text into chunks with overlap."""
-    chunks = []
-    start = 0
-    while start < len(text):
-        end = start + chunk_size
-        chunk = text[start:end]
-        if chunk.strip():
-            chunks.append(chunk)
-        start = end - overlap
-    return chunks
-
-async def load_knowledge_base(kb_dir: str = "./knowledge_base") -> None:
-    """Load knowledge base documents and embeddings from cache or generate them."""
+def _embeddings_are_stale(kb_path: Path, cache_path: Path) -> bool:
+    """Check if any document has been modified after the embeddings were generated."""
+    if not cache_path.exists():
+        return True
+
+    cache_mtime = cache_path.stat().st_mtime
+
+    for file_path in kb_path.glob("*.md"):
+        if file_path.name == "CHUNKING_NOTES.md":
+            continue
+        if file_path.stat().st_mtime > cache_mtime:
+            print(f"  Stale: {file_path.name} was modified after embeddings were generated")
+            return True
+
+    return False
+
+
+async def _generate_and_cache_embeddings(kb_path: Path, cache_path: Path) -> None:
+    """Generate embeddings for all documents and save to cache."""
     global knowledge_base_docs, knowledge_base_embeddings
-    import json
-
-    kb_path = Path(kb_dir) / "documents"
-    cache_path = Path(kb_dir) / "embeddings" / "embeddings.json"
-
-    # Try to load from cache first
-    if cache_path.exists():
-        with open(cache_path, 'r') as f:
-            cache_data = json.load(f)
-        knowledge_base_docs = [tuple(doc) for doc in cache_data["docs"]]
-        knowledge_base_embeddings = cache_data["embeddings"]
-        print(f"Knowledge base loaded from cache: {len(knowledge_base_docs)} chunks")
-        return
-
-    # Fall back to generating embeddings
-    if not kb_path.exists():
-        print(f"Warning: Knowledge base directory '{kb_dir}' not found")
-        return
-
-    chunks = []
+
+    docs = []
     for file_path in kb_path.glob("*.md"):
         if file_path.name == "CHUNKING_NOTES.md":
@@ -184,17 +171,15 @@
         with open(file_path, 'r', encoding='utf-8') as f:
             content = f.read()
-            file_chunks = chunk_text(content)
-            for i, chunk in enumerate(file_chunks):
-                chunks.append((f"{file_path.name}:chunk_{i}", chunk))
-
-    if not chunks:
-        print(f"Warning: No documents found in '{kb_dir}'")
+            docs.append((file_path.name, content))
+
+    if not docs:
+        print(f"Warning: No documents found in '{kb_path}'")
         return
 
-    knowledge_base_docs = chunks
-
-    print(f"Generating embeddings for {len(chunks)} chunks...")
+    knowledge_base_docs = docs
+
+    print(f"Generating embeddings for {len(docs)} documents...")
     embeddings = []
-    for chunk_name, content in chunks:
+    for filename, content in docs:
         response = await client.embeddings.create(
             model="text-embedding-3-small",
@@ -202,11 +187,45 @@
         )
         embeddings.append(response.data[0].embedding)
+        print(f"  {filename}")
 
     knowledge_base_embeddings = embeddings
-    print(f"Knowledge base loaded: {len(chunks)} chunks indexed")
+
+    # Save to cache
+    cache_path.parent.mkdir(parents=True, exist_ok=True)
+    cache_data = {"docs": docs, "embeddings": embeddings}
+    with open(cache_path, 'w') as f:
+        json.dump(cache_data, f)
+    print(f"Embeddings cached to {cache_path}")
+
+
+async def load_knowledge_base(kb_dir: str = "./knowledge_base") -> None:
+    """Load knowledge base documents and embeddings for WHOLE documents (no chunking).
+
+    Automatically regenerates embeddings if any source documents have been modified.
+    """
+    global knowledge_base_docs, knowledge_base_embeddings
+
+    kb_path = Path(kb_dir) / "documents"
+    cache_path = Path(kb_dir) / "embeddings" / "embeddings.json"
+
+    if not kb_path.exists():
+        print(f"Warning: Knowledge base directory '{kb_dir}' not found")
+        return
+
+    # Check if embeddings need to be regenerated
+    if _embeddings_are_stale(kb_path, cache_path):
+        print("Knowledge base documents changed, regenerating embeddings...")
+        await _generate_and_cache_embeddings(kb_path, cache_path)
+    else:
+        # Load from cache
+        with open(cache_path, 'r') as f:
+            cache_data = json.load(f)
+        knowledge_base_docs = [tuple(doc) for doc in cache_data["docs"]]
+        knowledge_base_embeddings = cache_data["embeddings"]
+        print(f"Knowledge base loaded from cache: {len(knowledge_base_docs)} documents")
 
 @traceable(name="search_knowledge_base", run_type="tool")
 async def search_knowledge_base(query: str, top_k: int = 2) -> str:
-    """Search knowledge base using semantic similarity."""
+    """Search knowledge base using semantic similarity. Returns WHOLE documents, not chunks."""
     if not knowledge_base_docs or not knowledge_base_embeddings:
         return "Error: Knowledge base not loaded"
@@ -219,5 +238,5 @@
     query_embedding = response.data[0].embedding
 
-    # Calculate cosine similarity with all chunks
+    # Calculate cosine similarity with all documents
     similarities = []
     for i, doc_embedding in enumerate(knowledge_base_embeddings):
@@ -231,9 +250,9 @@
     top_results = similarities[:top_k]
 
-    # Format results
+    # Format results - return ENTIRE documents
     results = []
     for idx, score in top_results:
-        chunk_name, content = knowledge_base_docs[idx]
-        results.append(f"=== {chunk_name} (relevance: {score:.3f}) ===\n{content}\n")
+        filename, content = knowledge_base_docs[idx]
+        results.append(f"=== {filename} (relevance: {score:.3f}) ===\n{content}\n")
 
     return "\n".join(results)
```

</details>

<details>
<summary><code>officeflow-agent/agent_v5.py</code></summary>

**Diferencias de `officeflow-agent/agent_v5.py` respecto a `officeflow-agent/agent_v4.py`** (generado con `diff`, no es texto del curso)

```diff
--- officeflow-agent/agent_v4.py
+++ officeflow-agent/agent_v5.py
@@ -53,4 +53,7 @@
 - Keep responses concise but thorough
 
+CONCISENESS PRIORITY:
+Your responses should be brief and to the point. Avoid unnecessary filler, repetition, or overly elaborate explanations. Get straight to the answer. If you can say something in one sentence, don't use three. Customers appreciate quick, direct answers over lengthy responses.
+
 IMPORTANT - CHECK DATABASE FIRST:
 When customers ask about products or inventory, ALWAYS check the database FIRST before asking clarifying questions. Give them useful information about what you find, rather than asking for more details upfront. For example, if a customer asks "do you have any paper?" - check what paper products are in stock and tell them what's available, don't ask "what type of paper are you looking for?"
@@ -97,11 +100,11 @@
 
 Customer: "Do you have copy paper?"
-You: "Yes, we do! We carry several types of copy paper. Are you looking for standard 8.5x11 inch letter size, or do you need a specific weight or finish? I can check what we have in stock."
+You: "Yes! We carry several types. Are you looking for standard 8.5x11, or a specific weight or finish?"
 
 Customer: "I need to return an order"
-You: "I understand you need to process a return. While I can't handle returns directly, our Returns Department will be happy to help you. You can reach them at returns@officeflow.com or call 1-800-OFFICE-1 ext. 3. They typically respond within 4 business hours. Do you need any other information I can help with?"
+You: "Our Returns Department handles that - reach them at returns@officeflow.com or 1-800-OFFICE-1 ext. 3. They respond within 4 business hours. Anything else I can help with?"
 
 Customer: "What's the best pen for signing documents?"
-You: "For document signing, I'd recommend a pen with archival-quality ink that won't fade over time. Let me check what we have available that would work well for that purpose."
+You: "For document signing, I'd recommend a pen with archival-quality ink. Let me check what we have available."
 
 Remember: You represent OfficeFlow's commitment to excellent customer service. Be helpful, honest, and human in every interaction."""
```

</details>

---

## Checklist

- [ ] Los agentes deciden con el modelo; hay que ver qué hizo: herramientas llamadas, razonamiento, dónde falló.
- [ ] Traza = secuencia completa de una ejecución; hilo = trazas de una conversación (`thread_id`/`session_id`/`conversation_id`).
- [ ] Trazar: integraciones (LangChain, LangGraph, Deep Agents, SDKs, OTel) o a mano (`wrap_openai`/`wrap_anthropic`/`wrap_gemini` + `@traceable(run_type=...)`).
- [ ] PRD → escenarios (inventario, políticas, mixtas, fuera de alcance) → ejecutar, observar, depurar.
- [ ] Tres flujos de depuración: interfaz de trazas, Playground (congelar pasos previos) y CLI de LangSmith con un agente de código.
- [ ] Los fallos encontrados se convierten en evaluaciones en el Módulo 2.


## Siguiente

Módulo 2 · Evaluación offline (Test).

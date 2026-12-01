# Bienvenida y preparación · Introduction to LangGraph (Python)

> **Fuentes:** página del curso (https://academy.langchain.com/courses/take/intro-to-langgraph), texto "Getting Set Up", vídeo guía de preparación (transcripción traducida) y repositorio `langchain-ai/langchain-academy`.
> **Nota de fidelidad:** el vídeo "Course Overview" (3 min) y los vídeos de introducción de cada módulo no tienen transcripción en el archivo oficial.

## Estructura del curso

| Módulo | Tema |
|---|---|
| 0 | Bienvenida |
| 1 | Introducción |
| 2 | Estado y memoria |
| 3 | UX y Human-in-the-Loop |
| 4 | Construyendo tu asistente |
| 5 | Memoria a largo plazo |
| 6 | Despliegue |

## Preparación (texto oficial "Getting Set Up")

- Python >3.11 y <3.14 (3.11, 3.12 o 3.13).
- Clonar el repo e instalar:

```bash
git clone https://github.com/langchain-ai/langchain-academy.git
cd langchain-academy
python3 -m venv lc-academy-env
source lc-academy-env/bin/activate
pip install -r requirements.txt
jupyter notebook
```

- Variables de entorno: `LANGSMITH_API_KEY`, `LANGSMITH_TRACING_V2=true`, `LANGSMITH_PROJECT="langchain-academy"` (endpoint EU: `https://eu.api.smith.langchain.com`), `OPENAI_API_KEY` (sin capa gratuita; se pueden usar otros modelos) y `TAVILY_API_KEY` (módulo 4).
- Studio: `langgraph dev` dentro de `module-x/studio`; UI en `https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024`, API en http://127.0.0.1:2024 (docs en `/docs`).
- `.env` por carpeta `studio`:

```bash
for i in {1..5}; do
  cp module-$i/studio/.env.example module-$i/studio/.env
  echo "OPENAI_API_KEY=\"$OPENAI_API_KEY\"" > module-$i/studio/.env
done
echo "TAVILY_API_KEY=\"$TAVILY_API_KEY\"" >> module-4/studio/.env
```

- La comunidad de Slack no es soporte oficial; clientes: support@langchain.dev.

## Notebook del módulo 0

```python
%%capture --no-stderr
%pip install --quiet -U langchain_openai langchain_core langchain_community langchain-tavily
```

```python
import os, getpass

def _set_env(var: str):
    if not os.environ.get(var):
        os.environ[var] = getpass.getpass(f"{var}: ")

_set_env("OPENAI_API_KEY")
```

```python
from langchain_openai import ChatOpenAI
gpt4o_chat = ChatOpenAI(model="gpt-4o", temperature=0)
gpt35_chat = ChatOpenAI(model="gpt-3.5-turbo-0125", temperature=0)
```

```python
from langchain_core.messages import HumanMessage

# Create a message
msg = HumanMessage(content="Hello world", name="Lance")

# Message list
messages = [msg]

# Invoke the model with a list of messages 
gpt4o_chat.invoke(messages)
```

```python
gpt4o_chat.invoke("hello world")
```

```python
gpt35_chat.invoke("hello world")
```

```python
_set_env("TAVILY_API_KEY")
```

```python
from langchain_tavily import TavilySearch  # updated at 1.0

tavily_search = TavilySearch(max_results=3)

data = tavily_search.invoke({"query": "What is LangGraph?"})
search_docs = data.get("results", data)
```

```python
search_docs
```

## Vídeo guía de preparación

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Te damos la bienvenida a LangChain Academy. Estamos muy contentos de que estés aquí y hayas decidido hacer el curso, y nos hace mucha ilusión ofrecer este como nuestro primer curso de LangChain Academy centrado en LangGraph. Soy Lance y seré el instructor. Quiero dar primero algo de contexto sobre el curso, que quizá ya hayas oído en la introducción conmigo y con Harrison, pero quiero reiterarlo aquí. Hablaré de la estructura del curso y luego entraremos en la mecánica de cómo prepararlo todo.

El contexto general es que LangChain busca facilitar la construcción de aplicaciones con LLM. Los agentes son una de las aplicaciones de LLM más populares y hay mucho interés en lo que se puede hacer con ellos para automatizar distintos tipos de tareas, pero son difíciles de construir y desplegar de forma fiable. Esa fue una gran motivación para construir LangGraph, un framework para construir agentes y aplicaciones multiagente. Es independiente del paquete LangChain y su filosofía central es ayudar a los desarrolladores a añadir más precisión y control a los flujos de trabajo de agentes.

Hablemos de la estructura. Está organizado en una serie de módulos. Los ampliaremos con el tiempo, así que aquí no detallo todos los módulos para que esto no se quede obsoleto. La idea principal es que son módulos; empezamos con cuatro y cada módulo se centra en un tema concreto relacionado con LangGraph. En el repositorio verás una carpeta por módulo, con una serie de *notebooks* que contienen código y acompañan a los vídeos, accesibles desde la web del curso. Los notebooks son autónomos: se pueden ejecutar sin ver el vídeo y tienen sentido porque incluyen explicaciones, aunque lo mejor es hacerlos con los vídeos. Cada módulo también contiene una carpeta `studio` con un conjunto de grafos para ejecutar con LangGraph Studio. Lo veremos en detalle más adelante, no te preocupes ahora.

Ahora te guío por la instalación desde cero. Estoy en el GitHub de LangChain Academy. Primero copio la URL del repositorio, voy al terminal, lo clono y creo en el escritorio una carpeta nueva llamada LangChain Academy. Lo abro en un IDE (yo uso Cursor) y miro el README. Normalmente creo un entorno e instalo las dependencias necesarias; ya estoy en mi nuevo entorno e instalo las dependencias del curso, que están muy bien detalladas. Tardará un poco. El curso está estructurado en módulos; al abrir cada carpeta verás varios notebooks, y cada notebook acompaña a un vídeo. Para ejecutar los notebooks lanzamos Jupyter Notebook, que se abre en el navegador. Voy al módulo uno y abro el primer notebook; así es como interactuamos con ellos.

Hablemos ahora de las APIs externas. Usaremos OpenAI: asegúrate de tener una clave de OpenAI (puedes registrarte aquí si no la tienes) y de definirla en tu entorno. También usaremos LangSmith, la plataforma de LangChain para trazabilidad, observabilidad y evaluación. Es muy útil para muchas cosas y la usamos de vez en cuando en el curso; es gratuita. Crea una clave de API y defínela en tu entorno junto con `LANGCHAIN_TRACING_V2`, como se muestra. La tercera es una API de búsqueda para LLM y RAG que me ha parecido muy buena (Tavily): es gratuita, fácil de registrar y la usamos en algunas lecciones del módulo cuatro, así que no la necesitamos todavía. Hay otras herramientas de búsqueda y puedes usarlas modificando el código, pero Tavily es fácil. Define tu clave `TAVILY_API_KEY`; es todo lo que necesitas.

Quiero presentar brevemente LangGraph Studio. Desde la grabación original de estos vídeos hemos mejorado Studio y lo hemos hecho ejecutable en Mac, Windows o Linux; antes solo estaba disponible en Mac y requería Docker. Hemos eliminado esas dependencias, así que ahora es mucho más fácil. Studio es un IDE a medida para ver y probar agentes de LangGraph. Funciona levantando un servidor de desarrollo local, que se puede lanzar en la carpeta `studio` de cualquier módulo; esa carpeta contiene los grafos que se cargan en Studio y solo hay que ejecutar `langgraph dev`. Verás una salida en el terminal y navegas a la interfaz de Studio en el navegador. Estoy en la carpeta studio del módulo uno, con el entorno activo (donde simplemente he hecho `pip install` de los requisitos), ejecuto `langgraph dev`, veo que arranca correctamente y en el navegador aparece el panel de Studio, fácil de usar: se pueden explorar los distintos grafos de ese directorio. Más adelante lo veremos trabajando; esto solo muestra cómo levantarlo en Mac, Windows o Linux, en la carpeta `studio` de cualquier módulo.

Esto es el paso final del README. Ahora hablemos de lo básico. He añadido la carpeta del módulo cero, con un único notebook, `basics`: ejecutas Jupyter Notebook, abres módulo cero y `basics`. Ya hemos hablado de algunos fundamentos y has hecho la configuración básica; ahora repaso los componentes fundamentales del curso.

Usaremos mucho los modelos de chat (*chat models*): reciben una secuencia de mensajes como entrada y devuelven mensajes de chat como salida. LangChain no aloja modelos propios, se apoya en integraciones de terceros, y hay una buena lista disponible. Por defecto usaremos `ChatOpenAI` porque es popular y de buen rendimiento, aunque se pueden usar otros modelos. En la introducción hablamos de configurar la clave de OpenAI; hay una pequeña celda de código, que verás en algunos notebooks, que comprueba que existe y, si no, te la pide.

Algunos parámetros estándar de los modelos de chat: `model` es el nombre del modelo; `temperature` es la temperatura de muestreo: cuanto más baja, más determinista (mejor para hechos o salidas focalizadas); cuanto más alta, cerca de 1, mejor para tareas creativas o respuestas variadas. Depende de ti; yo suelo usar 0 porque en muchas de mis aplicaciones me interesan respuestas factuales. Ya instalaste `langchain-openai` con el `pip install` inicial; ejecutamos esto y tenemos acceso a varios modelos. Instanciamos un GPT-4o y un GPT-3.5 Turbo.

Todos los modelos de chat de LangChain tienen una interfaz común con algunos métodos por defecto (hay un enlace para explorarlos). Trabajaremos sobre todo con `stream` e `invoke`, dos formas de pasar entradas al modelo y obtener salida: `stream` devuelve tokens o fragmentos, e `invoke` llama al modelo y devuelve la respuesta completa.

Los modelos de chat reciben mensajes. Los mensajes tienen un rol (quién dice el mensaje) y una propiedad `content` con el contenido. Hablaremos mucho más de esto luego. Como ejemplo sencillo, importo `HumanMessage` de LangChain core y creo un mensaje «Hello world» de nombre Lance. Creo una lista de mensajes e invoco el modelo de chat directamente con ella y obtengo un `AIMessage` («Hola, ¿en qué puedo ayudarte hoy?»), con metadatos como el uso de tokens. Es una forma muy básica de instanciar un modelo de chat y ejecutarlo sobre un conjunto de mensajes. También puedes pasar una cadena directamente al modelo y, por debajo, LangChain creará un mensaje humano; es un atajo cómodo. Por lo general en el curso crearé mensajes completos y usaremos listas de mensajes, pero recuerda que se puede ejecutar solo con una cadena. También podemos ejecutar 3.5 para mostrarlo. Son dos LLM buenos: con 20 $ al mes tienes acceso a la serie 4; el 3.5 está en el nivel gratuito. Ambos son buenos modelos.

Una nota menor: la interfaz (por ejemplo `stream` e `invoke`) es consistente para todos los modelos de chat. Si ejecutáramos, por ejemplo, `from langchain_anthropic import ChatAnthropic` e instanciáramos un modelo de Anthropic, los métodos serían los mismos, así que en su mayor parte puedes ejecutar el código de los notebooks con otros modelos de chat. Digo «en su mayor parte» porque, según el modelo, puede haber diferencias en el uso de herramientas, las salidas estructuradas, o requisitos extraños sobre el orden de los mensajes. Si quieres que todo funcione sin más, usa OpenAI. Si quieres probar otros modelos, adelante: puede haber pequeños errores por idiosincrasias en la llamada a herramientas, salidas estructuradas u orden de mensajes. Entiendo que puedas tener una fuerte preferencia por otros modelos.

Por último, algo del README inicial: usamos búsqueda en el módulo cuatro para nuestro asistente final y en una lección sobre paralelización; usamos Tavily por defecto. Tavily es un motor de búsqueda optimizado para LLM y RAG, eficiente, rápido, con resultados buenos y persistentes, fácil de registrar y con un nivel gratuito generoso. Si prefieres no usarlo, puedes cambiar esa herramienta de búsqueda: solo aparece en dos lecciones del módulo cuatro. Si te parece bien, define la clave de API; el ejemplo de uso es importar Tavily search results de LangChain community, instanciarlo e invocarlo con una pregunta. Lo ejecuto y obtengo documentos con contenido, una respuesta en lenguaje natural y el enlace del que procede. Tavily es una herramienta de búsqueda que siempre me ha gustado, con un buen nivel gratuito. También usamos Wikipedia, que es gratuita; si quieres usar exclusivamente Wikipedia, perfecto, u otras herramientas de búsqueda.

Esto cubre el uso básico de modelos de chat, mensajes y herramientas de búsqueda. Ahora nos sumergimos en los módulos, que profundizarán en todas estas ideas.

</details>

> Notas: la transcripción menciona al principio "cuatro módulos" (el curso actual tiene seis) y el uso de `LangGraph Platform/Cloud` (hoy LangSmith Deployment); dice además que Studio se ejecuta en Mac/Windows/Linux sin Docker.

## Siguiente

Módulo 1 · Introducción.

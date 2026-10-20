# Módulo 1 · Observabilidad: visibilidad mientras construyes

> **Curso:** Introduction to Agent Observability & Evaluations (antes "Introduction to LangSmith") · LangChain Academy
> **Fuentes:** vídeos de las lecciones (transcripciones oficiales `Course-Transcripts.txt`), texto "Getting Set Up" y repositorio `langchain-ai/intro-to-langsmith`. Página: https://academy.langchain.com/courses/intro-to-langsmith
> **Nota de fidelidad:** el código es el de los notebooks del repositorio, **sin modificar** (solo celdas de código). Los notebooks son plantillas para completar en clase: contienen comentarios `# TODO` y celdas que el vídeo rellena (p. ej. pegar el fragmento de la interfaz), y se muestran tal cual están en el repo. Los resúmenes salen de las transcripciones y del código; las transcripciones están traducidas. Los vídeos «Course Overview», «LangSmith Background», «Getting Set Up (Video Guide)» y las «Module N Introduction» no tienen transcripción propia en el archivo oficial, salvo la guía de configuración (Módulo 0), que sí; las lecciones **sin notebook** en el repo (Analyzing Results, Polly, Annotation Queues, Automations, Monitoring, Dashboards) son solo interfaz de LangSmith y aquí solo hay resumen + transcripción.

## Índice

| Lección | Notebook |
|---|---|
| L1 · Tracing Basics | `tracing_basics.ipynb` |
| L2 · Types of Runs | `types_of_runs.ipynb` |
| L3 · Alternative Ways to Trace | `alternative_tracing_methods.ipynb` |
| L4 · Conversational Threads | `conversational_threads.ipynb` |

## L1 · Tracing Basics

**Ideas clave**
- Un *run* es un paso; una *traza* es el árbol de runs de una invocación; un *proyecto* agrupa trazas.
- `@traceable` traza una función; `langsmith_extra` y los metadatos permiten añadir contexto por llamada.
- Con LangChain/LangGraph el trazado es automático al activar las variables de entorno.

### Código del notebook (`notebooks/module_1/tracing_basics.ipynb`)

```python
# You can set them inline
import os
os.environ["OPENAI_API_KEY"] = ""
os.environ["LANGSMITH_API_KEY"] = ""
os.environ["LANGSMITH_TRACING"] = "true"
os.environ["LANGSMITH_PROJECT"] = "langsmith-academy"
```

```python
# Or you can use a .env file
from dotenv import load_dotenv
load_dotenv(dotenv_path="../../.env", override=True)
```

```python
# TODO: Import traceable
from openai import OpenAI
from typing import List
import nest_asyncio
from utils import get_vector_db_retriever

MODEL_PROVIDER = "openai"
MODEL_NAME = "gpt-4o-mini"
APP_VERSION = 1.0
RAG_SYSTEM_PROMPT = """You are an assistant for question-answering tasks. 
Use the following pieces of retrieved context to answer the latest question in the conversation. 
If you don't know the answer, just say that you don't know. 
Use three sentences maximum and keep the answer concise.
"""

openai_client = OpenAI()
nest_asyncio.apply()
retriever = get_vector_db_retriever()

# TODO: Set up tracing for each function
def retrieve_documents(question: str):
    return retriever.invoke(question)   # NOTE: This is a LangChain vector db retriever, so this .invoke() call will be traced automatically


def generate_response(question: str, documents):
    formatted_docs = "\n\n".join(doc.page_content for doc in documents)
    messages = [
        {
            "role": "system",
            "content": RAG_SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": f"Context: {formatted_docs} \n\n Question: {question}"
        }
    ]
    return call_openai(messages)


def call_openai(
    messages: List[dict], model: str = MODEL_NAME, temperature: float = 0.0
) -> str:
    return openai_client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
    )


def langsmith_rag(question: str):
    documents = retrieve_documents(question)
    response = generate_response(question, documents)
    return response.choices[0].message.content
```

```python
question = "How can I trace with the @traceable decorator?"
ai_answer = langsmith_rag(question)
print(ai_answer)
```

```python
from langsmith import traceable

@traceable(
    # TODO: Add Metadata
    # metadata={"vectordb": "sklearn"}
)
def retrieve_documents(question: str):
    return retriever.invoke(question)

@traceable
def generate_response(question: str, documents):
    formatted_docs = "\n\n".join(doc.page_content for doc in documents)
    messages = [
        {
            "role": "system",
            "content": RAG_SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": f"Context: {formatted_docs} \n\n Question: {question}"
        }
    ]
    return call_openai(messages)

@traceable(
    # TODO: Add Metadata
    # metadata={"model_name": MODEL_NAME, "model_provider": MODEL_PROVIDER}
)
def call_openai(
    messages: List[dict], model: str = MODEL_NAME, temperature: float = 0.0
) -> str:
    return openai_client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
    )

@traceable
def langsmith_rag(question: str):
    documents = retrieve_documents(question)
    response = generate_response(question, documents)
    return response.choices[0].message.content
```

```python
question = "How do I add Metadata to a Run with @traceable?"
ai_answer = langsmith_rag(question)
print(ai_answer)
```

```python
question = "How do I add metadata at runtime?"
ai_answer = langsmith_rag(question, langsmith_extra={"metadata": {"runtime_metadata": "foo"}})
print(ai_answer)
```

<details>
<summary><code>notebooks/module_1/utils.py</code></summary>

**`notebooks/module_1/utils.py`**

```python
import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders.sitemap import SitemapLoader
from langchain_community.vectorstores import SKLearnVectorStore
from langchain_openai import OpenAIEmbeddings

RAG_PROMPT = """You are an assistant for question-answering tasks. 
Use the following pieces of retrieved context to answer the latest question in the conversation. 
If you don't know the answer, just say that you don't know. 
The pre-existing conversation may provide important context to the question.
Use three sentences maximum and keep the answer concise.

Conversation: {conversation}
Context: {context} 
Question: {question}
Answer:"""

def get_vector_db_retriever():
    persist_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "resources", "union.parquet")
    embd = OpenAIEmbeddings()

    # If vector store exists, then load it
    if os.path.exists(persist_path):
        vectorstore = SKLearnVectorStore(
            embedding=embd,
            persist_path=persist_path,
            serializer="parquet"
        )
        return vectorstore.as_retriever(lambda_mult=0)

    # Otherwise, index LangSmith documents and create new vector store
    ls_docs_sitemap_loader = SitemapLoader(
        web_path="https://docs.langchain.com/sitemap.xml",
        filter_urls=["https://docs.langchain.com/langsmith/"],
        continue_on_failure=True)
    ls_docs = ls_docs_sitemap_loader.load()

    text_splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
        chunk_size=500, chunk_overlap=0
    )
    doc_splits = text_splitter.split_documents(ls_docs)

    vectorstore = SKLearnVectorStore.from_documents(
        documents=doc_splits,
        embedding=embd,
        persist_path=persist_path,
        serializer="parquet"
    )
    vectorstore.persist()
    return vectorstore.as_retriever(lambda_mult=0)
```

</details>

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo, corregido errores evidentes de reconocimiento automático y omitido los pasajes tachados con `~` (restos de edición del propio archivo).

**Nick:** En este vídeo veremos cómo configurar la observabilidad en tu aplicación LLM. Empezaremos presentando algunos conceptos de trazado de alto nivel que usamos en LangSmith. Después nos meteremos en el código de nuestra aplicación RAG y configuraremos el trazado con el paquete de LangSmith. A partir de ahí veremos la interfaz de LangSmith y exactamente qué tipos de información podemos enviar en las trazas.

En el nivel más alto tenemos un **proyecto**. Un proyecto equivale casi uno a uno a cualquier aplicación en la que trabajes. En nuestro caso, nuestro proyecto es nuestra aplicación RAG. En un proyecto tenemos una colección de **trazas**. Puedes pensar en cada traza como una invocación de tu aplicación. Esto significa que cada vez que un usuario ejecuta nuestra aplicación, publicaremos una nueva traza en LangSmith.

Si una traza es una ejecución de extremo a extremo de tu aplicación, cada unidad de trabajo o lógica dentro de tu traza es un **run**. En nuestra aplicación RAG tenemos dos runs principales: la función de recuperar documentos y la de generar respuesta. Es importante señalar que los runs son un concepto anidado y recursivo. Para cualquier traza, en el nivel superior hay un run raíz que se corresponde uno a uno con la traza. Debajo de ese run raíz tenemos nuestros runs de recuperar documentos y generar respuesta. Es importante ver que incluso estos runs tienen sus propios sub-runs anidados con información aún más específica para una pieza de lógica concreta.

Cada uno de estos runs contiene varios atributos de run, y ahí vive toda la información útil. Por ejemplo, miremos un run de recuperar documentos. Para cada run veremos la entrada y la salida. Para nuestro run de recuperar documentos, la entrada es la pregunta del usuario y la salida son los documentos relevantes recuperados.

También podemos pasar **metadatos** personalizados a un run. Pueden ser, por ejemplo, el proveedor de la base de datos o la versión de tu aplicación que publicó este run. Lo veremos un poco más adelante, pero los metadatos son muy útiles en LangSmith porque puedes filtrar por claves y valores concretos para centrarte en un grupo particular de runs que te interesa.

Más adelante en este módulo hablaremos también un poco más de los tipos de run. También hay mucha telemetría útil ligada a un run: la latencia, el recuento de tokens y el feedback personalizado que se proporcione. En nuestro caso, un feedback podría darlo el usuario sobre si el documento recuperado es realmente bueno.

Vamos al notebook de fundamentos del trazado, que encontrarás en el módulo uno del repo de GitHub de este curso. En este notebook veremos la misma aplicación RAG que mostramos en el vídeo de preparación, y mostraremos cómo configurar el trazado con el decorador `traceable`.

Lo primero es definir tus variables de entorno, las mismas que definimos en el notebook de preparación; puedes ponerlas en línea o cargarlas desde un `.env`.

Hagamos un repaso rápido de nuestra aplicación RAG existente. Si quieres más detalles, puedes volver a ver el vídeo de preparación, donde entramos en lo que hace cada función. A alto nivel tenemos una función `langsmith_rag` de nivel superior, que inicia nuestro flujo RAG. Esta llama a `retrieve_documents`, que obtendrá documentos de una base de datos vectorial. Esos documentos se pasan a nuestra función `generate_response`, que llamará a OpenAI y generará nuestra chat completion, que finalmente se devuelve al usuario. Para configurar el trazado usaremos el decorador `traceable`, que en mi opinión es una de las formas más fáciles de configurar el trazado en tu aplicación.

Lo primero que necesitamos es importar este decorador del paquete de LangSmith. Para configurar el trazado, todo lo que necesitamos es añadir el decorador `traceable` a cada una de nuestras funciones. Hagámoslo.

Lo que `traceable` hace por debajo es que, cuando ejecutamos una función con el decorador, creamos un árbol de runs al llamarla. También detectamos si es un run raíz —es decir, una traza nueva— o si ya existe un run padre y este nuevo run es una llamada de función anidada. Si vemos que la función llamada está decorada con `traceable` y que la función padre también lo está, insertamos este nuevo run en el árbol de runs del padre, y así construimos nuestro árbol de runs para que imite la forma de nuestras llamadas de función anidadas.

Por defecto, decorar una función como `traceable` significa que enviamos en *streaming* el nombre de la función y también las entradas. Cuando la función devuelve o si lanza un error, aplicamos la salida como una actualización a la traza. Es importante señalar que todo esto ocurre en un hilo en segundo plano, así que no se añade latencia a tu aplicación.

Ahora que hemos añadido `traceable` a cada función de nuestra aplicación RAG, ejecutémosla.

Genial. Veámoslo en LangSmith. Si vamos al panel de proyectos de trazado en LangSmith, veremos un nuevo proyecto llamado `langsmith-academy`. Al entrar vemos todas las trazas dentro de `langsmith-academy`. Entremos en la última traza. Aquí tenemos una vista cercana de nuestro árbol de runs, que describe claramente cada paso de nuestra aplicación. Para cada run, incluido el run de nivel raíz, vemos las entradas y salidas. En el nivel raíz esto significa que vemos la pregunta de entrada que se pasa y la salida que finalmente sale del LLM. Observa que esto se ha renderizado bastante bien. Si queremos ver la salida en bruto, también podemos ver el payload que realmente pasamos a LangSmith. Entremos en el run de recuperar documentos para ver la entrada y salida de este paso concreto.

Vemos que hemos recuperado cuatro documentos que, con suerte, ayudan a responder la pregunta del usuario. Más adelante, en el run de generar respuesta, vemos que pasamos la pregunta del usuario junto con esos cuatro documentos como entrada. Y finalmente llamamos a OpenAI y devolvemos la respuesta al usuario.

Ahora mismo nuestro árbol de runs es aún pequeño, pero con aplicaciones más complejas puedes imaginar cómo puede crecer bastante rápido. Puedo colapsar rápidamente mi árbol para mirar solo los runs de nivel superior. También puedo mirar opcionalmente distintas estadísticas, incluida la latencia. En este caso vemos que el cuello de botella está casi por completo en el paso de generar respuesta. Podemos ver una visualización en cascada (*waterfall*) de este tiempo.

Esto es muy útil cuando iteramos sobre la arquitectura de nuestra aplicación, para intentar reducir o paralelizar partes costosas. También mencioné antes que el filtrado está integrado en LangSmith en varios sitios. Uno donde podemos filtrar es dentro de una traza. Un flujo muy común es filtrar sobre un valor de metadatos concreto.

Veamos qué metadatos obtenemos por defecto en nuestros runs. Vemos que pudimos trazar con el decorador `traceable`. También vemos información sobre nuestro entorno de ejecución, incluida la versión del SDK de LangSmith que usamos y la versión de Python. Puede ser muy útil cuando intentamos depurar errores raros de conflictos de versiones.

Ahora añadamos metadatos personalizados a nuestra aplicación para enviar más información con esta traza. Los metadatos son solo un diccionario de pares clave-valor que se pueden adjuntar a los runs. Usos habituales de los metadatos incluyen pasar el proveedor y el modelo usado, y la versión de la aplicación que generó el run.

Añadamos metadatos a nuestra aplicación. Para la función `retrieve_documents`, un metadato útil podría ser el nombre de la base de datos vectorial que usamos. Pasemos una clave llamada `vectordb` y pongamos el valor `sklearn`. Para nuestra función `call_openai`, pasemos el nombre del modelo y el proveedor del modelo que usamos. Genial. Ejecutémoslo otra vez.

Vemos que nuestra aplicación responde bastante bien esta vez, lo cual es divertido. Veamos cómo se ve en LangSmith. Si entro en esta última traza, al pulsar en `retrieve_documents` veo esta nueva clave `vectordb` con el valor `sklearn`. También veo en `call_openai` el `model_name` y el `model_provider`. Ahora filtremos a los runs donde esta clave `model_provider` tiene siempre el valor `openai`. Como vemos, esto filtra a solo este run de `call_openai`.

Hasta ahora solo hemos pasado metadatos de forma estática en los decoradores `traceable`. También conviene señalar que puedes pasar metadatos en tiempo de ejecución. Cuando llamamos a una función decorada con `traceable`, podemos pasar un segundo campo `langsmith_extra` que recibe un diccionario donde una de las claves es `metadata`. Aquí puedes pasar metadatos de tu elección en tiempo de ejecución. Ejecutémoslo y veamos cómo se ve en LangSmith. De vuelta en LangSmith, si pulso en esta última traza, veo que tenemos este nuevo metadato que pasamos en tiempo de ejecución.

Por último, quiero señalar que es muy fácil compartir runs con tus compañeros. Puede ser muy útil cuando un compañero tiene más experiencia con una parte concreta de la aplicación. Si me confunde algún comportamiento, puedo pulsar este botón de compartir, que me da un enlace para compartir con un compañero con más experiencia, y podrá mirar directamente ese run.

Para recapitular, en este vídeo hemos aprendido sobre proyectos, trazas y runs, y cómo configurar el trazado para una aplicación LLM de Python. También hemos añadido metadatos personalizados a nuestros runs, tanto de forma estática como en tiempo de ejecución. Gracias por seguir el vídeo.

</details>

## L2 · Types of Runs

**Ideas clave**
- Tipos de run: `llm`, `retriever`, `tool`, `chain`, `prompt`, `parser`.
- `ls_provider` y `ls_model_name` en los metadatos activan el cálculo de coste/tokens; el streaming se agrega con `reduce_chunks`.

### Código del notebook (`notebooks/module_1/types_of_runs.ipynb`)

```python
# You can set them inline!
import os
os.environ["OPENAI_API_KEY"] = ""
os.environ["LANGSMITH_API_KEY"] = ""
os.environ["LANGSMITH_TRACING"] = "true"
os.environ["LANGSMITH_PROJECT"] = "langsmith-academy"
```

```python
# Or you can use a .env file
from dotenv import load_dotenv
load_dotenv(dotenv_path="../../.env", override=True)
```

```python
from langsmith import traceable

inputs = [
  {"role": "system", "content": "You are a helpful assistant."},
  {"role": "user", "content": "I'd like to book a table for two."},
]

output = {
  "choices": [
      {
          "message": {
              "role": "assistant",
              "content": "Sure, what time would you like to book the table for?"
          }
      }
  ]
}

# Can also use one of:
# output = {
#     "message": {
#         "role": "assistant",
#         "content": "Sure, what time would you like to book the table for?"
#     }
# }
#
# output = {
#     "role": "assistant",
#     "content": "Sure, what time would you like to book the table for?"
# }
#
# output = ["assistant", "Sure, what time would you like to book the table for?"]

@traceable(
  # TODO: Add an run_type="llm", and metadata for ls_provider, and ls_model_name
)
def chat_model(messages: list):
  return output

chat_model(inputs)
```

```python
def _reduce_chunks(chunks: list):
    all_text = "".join([chunk["choices"][0]["message"]["content"] for chunk in chunks])
    return {"choices": [{"message": {"content": all_text, "role": "assistant"}}]}

@traceable(
    run_type="llm",
    metadata={"ls_provider": "my_provider", "ls_model_name": "my_model"},
    # TODO: Add a reduce_fn
)
def my_streaming_chat_model(messages: list):
    for chunk in ["Hello, " + messages[1]["content"]]:
        yield {
            "choices": [
                {
                    "message": {
                        "content": chunk,
                        "role": "assistant",
                    }
                }
            ]
        }

list(
    my_streaming_chat_model(
        [
            {"role": "system", "content": "You are a helpful assistant. Please greet the user."},
            {"role": "user", "content": "polly the parrot"},
        ],
    )
)
```

```python
from langsmith import traceable

def _convert_docs(results):
  return [
      {
          "page_content": r,
          "type": "Document", # This is the wrong format! The key should be type
          "metadata": {"foo": "bar"}
      }
      for r in results
  ]

@traceable(
    # TODO: Add an run_type="retriever"
)
def retrieve_docs(query):
  # Retriever returning hardcoded dummy documents.
  # In production, this could be a real vector datatabase or other document index.
  contents = ["Document contents 1", "Document contents 2", "Document contents 3"]
  return _convert_docs(contents)

retrieve_docs("User query")
```

```python
from langsmith import traceable
from openai import OpenAI
from typing import List, Optional
import json

openai_client = OpenAI()

@traceable(
  # TODO: Add an run_type="tool"
)
def get_current_temperature(location: str, unit: str):
    return 65 if unit == "Fahrenheit" else 17

@traceable(run_type="llm")
def call_openai(
    messages: List[dict], tools: Optional[List[dict]]
) -> str:
  return openai_client.chat.completions.create(
    model="gpt-4o-mini",
    messages=messages,
    temperature=0,
    tools=tools
  )

@traceable(run_type="chain")
def ask_about_the_weather(inputs, tools):
  response = call_openai(inputs, tools)
  tool_call_args = json.loads(response.choices[0].message.tool_calls[0].function.arguments)
  location = tool_call_args["location"]
  unit = tool_call_args["unit"]
  tool_response_message = {
    "role": "tool",
    "content": json.dumps({
        "location": location,
        "unit": unit,
        "temperature": get_current_temperature(location, unit),
    }),
    "tool_call_id": response.choices[0].message.tool_calls[0].id
  }
  inputs.append(response.choices[0].message)
  inputs.append(tool_response_message)
  output = call_openai(inputs, None)
  return output

tools = [
    {
      "type": "function",
      "function": {
        "name": "get_current_temperature",
        "description": "Get the current temperature for a specific location",
        "parameters": {
          "type": "object",
          "properties": {
            "location": {
              "type": "string",
              "description": "The city and state, e.g., San Francisco, CA"
            },
            "unit": {
              "type": "string",
              "enum": ["Celsius", "Fahrenheit"],
              "description": "The temperature unit to use. Infer this from the user's location."
            }
          },
          "required": ["location", "unit"]
        }
      }
    }
]
inputs = [
  {"role": "system", "content": "You are a helpful assistant."},
  {"role": "user", "content": "What is the weather today in New York City?"},
]

ask_about_the_weather(inputs, tools)
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo, corregido errores evidentes de reconocimiento automático y omitido los pasajes tachados con `~` (restos de edición del propio archivo).

**Nick:** En este vídeo veremos los distintos tipos de run que puedes crear al trazar en LangSmith. Al construir aplicaciones LLM es muy importante tener una buena idea de lo que ocurre por debajo. El primer paso para lograr esa observabilidad es el registro (*logging*), y el logging es un buen comienzo, pero todos hemos vivido lo que es intentar leer una enorme traza de pila sin formato para encontrar la causa raíz de un error. Puede ser especialmente difícil con aplicaciones LLM porque hay mucho texto que leer. Hemos dedicado mucho tiempo a la UX de las trazas en LangSmith para que distintos componentes de tu aplicación se rendericen de formas específicas. Veamos cómo usar el decorador `traceable` para crear estos distintos tipos de run y las ventajas de usabilidad de cada uno.

Hay varios tipos de run en LangSmith. Recorrámoslos. Los runs **LLM** implican invocar un LLM o modelo de chat. Los runs **retriever** implican obtener documentos o datos suplementarios de alguna fuente externa. El run **tool** se usa cada vez que un modelo crea una llamada a herramienta como salida. **Chain** es nuestro tipo de run por defecto, que significa simplemente un paso arbitrario de ejecución en nuestra aplicación; la mayoría de los runs con hijos anidados son Chains y sirven para agrupar varios sub-runs en un proceso más grande. Los runs **prompt** suelen implicar crear un prompt a partir de una plantilla, y los runs **parser** sirven para convertir una salida no estructurada en un esquema estructurado. Vamos al notebook de tipos de run.

En este notebook veremos algunos de estos tipos de run. Veremos cómo pasar información a LangSmith para que estos runs se procesen y rendericen, y las funcionalidades asociadas a cada tipo. Primero, añadimos nuestras variables de entorno como hemos hecho siempre, en línea o desde un `.env`.

El primer tipo es el run LLM. En este código hemos simulado (*mocked*) las entradas y salidas de un modelo de chat. Si tenemos una función decorada con `traceable` y tipo de run LLM cuyas entradas y salidas siguen estos formatos concretos, LangSmith podrá renderizar bien los mensajes de entrada y salida en la interfaz.

Veamos más de cerca los formatos requeridos. Recibimos mensajes de entrada en una lista, y cada mensaje de entrada necesita un `role` que especifica quién envía el mensaje, además de una cadena `content`. Tenemos varias opciones para dar formato a la salida de la función. Podemos envolver un objeto de salida completo, que incluye esta clave `choices`. También podemos quitar la clave `choices` y devolver solo el mensaje. También es aceptable quitar este envoltorio `message` y devolver solo un diccionario con un role y el content. Y también vale devolver una lista de dos elementos donde el primero es el rol y el segundo el contenido.

Aquí tenemos una invocación ficticia de un modelo de chat que hemos decorado con `traceable`. Ejecutémosla dos veces. Primero, sin especificar tipo de run, lo que significa que será Chain por defecto. Ahora especificando un tipo de run LLM.

Pasemos a LangSmith y comparemos estas trazas lado a lado. Entremos en la traza más reciente. Es la que se envió con tipo de run LLM, y lo vemos de inmediato reflejado en este icono. Ahora busquemos y pulsemos la opción de comparar, y seleccionemos la segunda traza más reciente. Se abre una vista de comparación donde miramos lado a lado la traza más reciente y la anterior. Vemos iconos distintos para los distintos tipos de run. Cuando fijamos el tipo de run a LLM, obtenemos esta salida de mensaje de IA bien renderizada; cuando el tipo por defecto sigue siendo Chain, nuestra salida renderizada sigue pareciendo JSON en bruto.

Esto es sobre todo una cuestión estética, pero hay una parte más importante en especificar un tipo de run LLM. Si cierro la comparación y vuelvo a nuestra traza más reciente con tipo de run LLM, vemos que hay aquí un botón que permite abrir el playground. Pulsémoslo. Nos lleva directamente a la interfaz del playground de LangSmith. Cubriremos el playground mucho más a fondo en un módulo posterior, pero como adelanto: el playground es un entorno de iteración tipo sandbox dentro de LangSmith donde puedes iterar rápidamente y probar nuevos prompts. Al especificar tu tipo de run como LLM, puedes saltar inmediatamente de una traza a este playground y tenerlo precargado con todos los mensajes existentes de tu run. Ten en cuenta que esta vez no usamos un modelo real en nuestra función, así que por defecto se usó GPT-5.4, o la opción que aparezca arriba en esta lista.

Volvamos a nuestro proyecto de trazado. Si entramos en nuestra penúltima traza, donde el tipo de run sigue siendo Chain, vemos que el botón del playground no está disponible, y no podemos acceder al playground aunque nuestro formato de respuesta fuera exactamente el mismo.

Ahora hagamos un cambio más en nuestro decorador `traceable`: añadiremos metadatos con dos campos específicos, `ls_provider` y `ls_model_name`. Proporcionar estos dos campos permite a LangSmith identificar qué modelo usas y atribuir tokens y coste a este run. Veámoslo. Miremos nuestra nueva traza: vemos que estos valores de metadatos se enviaron correctamente. Ahora también podemos saltar directamente al playground y ver que nuestro modelo elegido viene rellenado por defecto para probar.

Nuestro siguiente tema es cómo gestionar el trazado para aplicaciones LLM con *streaming*. En muchas aplicaciones LLM las salidas llegan en forma de flujo, y tenemos que manejarlo al trazar para poder seguir aprovechando las ventajas de renderizado del tipo de run LLM. Aquí hemos simulado una función llamada `my_streaming_chat_model`. Esencialmente nos devuelve (*yield*) una cadena corta, pero como lista de objetos, lo que imita cómo suelen llegar las salidas en streaming en chunks individuales. Ejecutémosla una vez tal cual.

Arriba del fragmento hay una función llamada `reduce_chunks`. Lo que hace es tomar la lista de chunks devuelta por el stream y darles formato en uno de los formatos de salida válidos para los runs LLM que vimos antes. Añadamos esta función reductora como argumento en el decorador `traceable`. Ahora ejecutémoslo de nuevo y comparemos estos dos de streaming. Entrando en la traza más reciente y comparándola otra vez con la segunda más reciente, vemos la diferencia de renderizado. Este reductor nos permite renderizar un mensaje de IA algo más ordenado, aunque nuestra salida llegara en formato streaming.

Ahora miremos más de cerca la recuperación (*retrieval*). Muchas aplicaciones LLM necesitan buscar documentos en bases de datos vectoriales, y los retrievers son el mecanismo para recuperarlos. Como los documentos son tan importantes y fundamentales, LangSmith los renderiza en un formato especial para que sean más fáciles de ver. Para ello necesitamos pasar los documentos según una especificación concreta, igual que hicimos con las entradas y salidas de los runs LLM. Primero añadamos un tipo de run `retriever` para distinguir fácilmente este run de otros por su icono.

Aquí devolvemos un diccionario con tres claves: `page_content`, `doc_type` y `metadata`. Y esto está mal a propósito: la clave debería ser `type` y no `doc_type`. Corrijámoslo, pongamos esa clave como `type`, y ejecutémoslo. Mirando ahora en LangSmith mi última traza, puedo ver documentos que se pueden ver de uno en uno. Es muy útil para depurar aplicaciones RAG, pues esta interfaz es mucho más fácil de leer que el JSON en bruto.

El último tipo de run que quiero mostrar hoy es el run Tool. Algunos proveedores de modelos ofrecen una interfaz de llamada a funciones o herramientas, incluido OpenAI. Lo que tenemos aquí es una función simulada llamada `ask_about_the_weather`, que tiene acceso a una herramienta llamada `get_current_temperature`. `ask_about_the_weather` invoca `call_openai` con esta herramienta enlazada al modelo, lo que da al LLM la discreción de invocar o no la herramienta. Aquí nuestra herramienta solo devuelve una respuesta ficticia a nuestro modelo de chat y luego le pide que genere la salida final. Decoremos esta función de herramienta con el tipo de run Tool.

Preguntemos ahora por el tiempo en Nueva York pasando estos mensajes de entrada. En LangSmith vemos que nuestra primera llamada al LLM reconoce que tenemos acceso a una herramienta llamada `get_current_temperature`. Esta herramienta se invoca entonces realmente. Y finalmente vemos este mensaje de herramienta en el historial de mensajes de chat, que da la salida de la llamada a herramienta y ayuda a generar nuestra respuesta final del LLM.

Para recapitular, acabamos de ver cómo trazar distintos tipos de run, cómo se renderizan y algunas funcionalidades asociadas. Gracias por ver el vídeo.

</details>

## L3 · Alternative Ways to Trace

**Ideas clave**
- Alternativas a `@traceable`: gestor de contexto `trace`, `wrap_openai`, `RunTree`.
- Cada una da más control manual sobre entradas/salidas y el árbol.

### Código del notebook (`notebooks/module_1/alternative_tracing_methods.ipynb`)

```python
# You can set them inline
import os
os.environ["OPENAI_API_KEY"] = ""
os.environ["LANGSMITH_API_KEY"] = ""
os.environ["LANGSMITH_TRACING"] = "true"
os.environ["LANGSMITH_PROJECT"] = "langsmith-academy"  # If you don't set this, traces will go to the Default project
```

```python
# Or you can use a .env file
from dotenv import load_dotenv
load_dotenv(dotenv_path="../../.env", override=True)
```

```python
import nest_asyncio
import operator
from langchain_core.documents import Document
from langchain_core.messages import HumanMessage, AnyMessage, get_buffer_string
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END
from IPython.display import Image, display
from typing import List
from typing_extensions import TypedDict, Annotated
from utils import get_vector_db_retriever, RAG_PROMPT

nest_asyncio.apply()

retriever = get_vector_db_retriever()
llm = ChatOpenAI(model_name="gpt-4o-mini", temperature=0)

# Define Graph state
class GraphState(TypedDict):
    question: str
    messages: Annotated[List[AnyMessage], operator.add]
    documents: List[Document]

# Define Nodes
def retrieve_documents(state: GraphState):
    messages = state.get("messages", [])
    question = state["question"]
    documents = retriever.invoke(f"{get_buffer_string(messages)} {question}")
    return {"documents": documents}

def generate_response(state: GraphState):
    question = state["question"]
    messages = state["messages"]
    documents = state["documents"]
    formatted_docs = "\n\n".join(doc.page_content for doc in documents)
    
    rag_prompt_formatted = RAG_PROMPT.format(context=formatted_docs, conversation=messages, question=question)
    generation = llm.invoke([HumanMessage(content=rag_prompt_formatted)])
    return {"documents": documents, "messages": [HumanMessage(question), generation]}

# Define Graph
graph_builder = StateGraph(GraphState)
graph_builder.add_node("retrieve_documents", retrieve_documents)
graph_builder.add_node("generate_response", generate_response)
graph_builder.add_edge(START, "retrieve_documents")
graph_builder.add_edge("retrieve_documents", "generate_response")
graph_builder.add_edge("generate_response", END)

simple_rag_graph = graph_builder.compile()
display(Image(simple_rag_graph.get_graph().draw_mermaid_png()))
```

```python
question = "How do I set up tracing if I'm using LangChain?"
simple_rag_graph.invoke({"question": question}, config={"metadata": {"foo": "bar"}})
```

```python
from langsmith import traceable, trace
from openai import OpenAI
from typing import List
import nest_asyncio
from utils import get_vector_db_retriever

MODEL_PROVIDER = "openai"
MODEL_NAME = "gpt-4o-mini"
APP_VERSION = 1.0
RAG_SYSTEM_PROMPT = """You are an assistant for question-answering tasks. 
Use the following pieces of retrieved context to answer the latest question in the conversation. 
If you don't know the answer, just say that you don't know. 
Use three sentences maximum and keep the answer concise.
"""

openai_client = OpenAI()
nest_asyncio.apply()
retriever = get_vector_db_retriever()

"""
retrieve_documents
- Returns documents fetched from a vectorstore based on the user's question
"""
@traceable
def retrieve_documents(question: str):
    documents = retriever.invoke(question)
    return documents

"""
generate_response
- Calls `call_openai` to generate a model response after formatting inputs
"""
# TODO: Remove traceable, and use with trace()
@traceable
def generate_response(question: str, documents):
    # NOTE: Our documents came in as a list of objects, but we just want to log a string
    formatted_docs = "\n\n".join(doc.page_content for doc in documents)

    # TODO: Use with trace()
    # with trace(
    #     name="Generate Response",
    #     run_type="chain", 
    #     inputs={"question": question, "formatted_docs": formatted_docs},
    #     metadata={"foo": "bar"},
    # ) as ls_trace:
    messages = [
        {
            "role": "system",
            "content": RAG_SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": f"Context: {formatted_docs} \n\n Question: {question}"
        }
    ]
    response = call_openai(messages)
    # TODO: End your trace and write outputs to LangSmith
    # ls_trace.end(outputs={"output": response})
    return response

"""
call_openai
- Returns the chat completion output from OpenAI
"""
@traceable
def call_openai(
    messages: List[dict], model: str = MODEL_NAME, temperature: float = 0.0
) -> str:
    response = openai_client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
    )
    return response

"""
langsmith_rag
- Calls `retrieve_documents` to fetch documents
- Calls `generate_response` to generate a response based on the fetched documents
- Returns the model response
"""
@traceable
def langsmith_rag(question: str):
    documents = retrieve_documents(question)
    response = generate_response(question, documents)
    return response.choices[0].message.content
```

```python
question = "How do I trace with tracing context?"
ai_answer = langsmith_rag(question)
print(ai_answer)
```

```python
# TODO: Import wrap_openai
# from langsmith.wrappers import wrap_openai
import openai
from typing import List
import nest_asyncio
from utils import get_vector_db_retriever

MODEL_PROVIDER = "openai"
MODEL_NAME = "gpt-4o-mini"
APP_VERSION = 1.0
RAG_SYSTEM_PROMPT = """You are an assistant for question-answering tasks. 
Use the following pieces of retrieved context to answer the latest question in the conversation. 
If you don't know the answer, just say that you don't know. 
Use three sentences maximum and keep the answer concise.
"""

# TODO: Wrap the OpenAI Client
openai_client = openai.Client()

nest_asyncio.apply()
retriever = get_vector_db_retriever()

@traceable(run_type="chain")
def retrieve_documents(question: str):
    return retriever.invoke(question)

@traceable(run_type="chain")
def generate_response(question: str, documents):
    formatted_docs = "\n\n".join(doc.page_content for doc in documents)
    messages = [
        {
            "role": "system",
            "content": RAG_SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": f"Context: {formatted_docs} \n\n Question: {question}"
        }
    ]
    # TODO: We don't need to use @traceable on a nested function call anymore,
    # wrap_openai takes care of this for us
    return call_openai(messages)

@traceable(run_type="llm")
def call_openai(
    messages: List[dict],
) -> str:
    return openai_client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
    )

@traceable(run_type="chain")
def langsmith_rag_with_wrap_openai(question: str):
    documents = retrieve_documents(question)
    response = generate_response(question, documents)
    return response.choices[0].message.content
```

```python
question = "How do I trace with wrap_openai?"
ai_answer = langsmith_rag_with_wrap_openai(question)
print(ai_answer)
```

```python
messages = [
    {
        "role": "user",
        "content": "What color is the sky?"
    }
]

openai_client.chat.completions.create(
    model=MODEL_NAME,
    messages=messages,
    langsmith_extra={"metadata": {"foo": "bar"}},
)
```

```python
import os
os.environ["OPENAI_API_KEY"] = ""
os.environ["LANGSMITH_API_KEY"] = ""
os.environ["LANGSMITH_PROJECT"] = "langsmith-academy"
```

```python
from dotenv import load_dotenv
# I have my env variables defined in a .env file
load_dotenv(dotenv_path="../../.env", override=True)
```

```python
import os
os.environ["LANGSMITH_TRACING"] = "false"

from langsmith import utils
utils.tracing_is_enabled() # This should return false
```

```python
from langsmith import RunTree
from openai import OpenAI
from typing import List
import nest_asyncio
from utils import get_vector_db_retriever

openai_client = OpenAI()
nest_asyncio.apply()
retriever = get_vector_db_retriever()

def retrieve_documents(parent_run: RunTree, question: str):
    # Create a child run
    child_run = parent_run.create_child(
        name="Retrieve Documents",
        run_type="retriever",
        inputs={"question": question},
    )
    documents = retriever.invoke(question)
    # Post the output of our child run
    child_run.end(outputs={"documents": documents})
    child_run.post()
    return documents

def generate_response(parent_run: RunTree, question: str, documents):
    formatted_docs = "\n\n".join(doc.page_content for doc in documents)
    rag_system_prompt = """You are an assistant for question-answering tasks. 
    Use the following pieces of retrieved context to answer the latest question in the conversation. 
    If you don't know the answer, just say that you don't know. 
    Use three sentences maximum and keep the answer concise.
    """
    # Create a child run
    child_run = parent_run.create_child(
        name="Generate Response",
        run_type="chain",
        inputs={"question": question, "documents": documents},
    )
    messages = [
        {
            "role": "system",
            "content": rag_system_prompt
        },
        {
            "role": "user",
            "content": f"Context: {formatted_docs} \n\n Question: {question}"
        }
    ]
    openai_response = call_openai(child_run, messages)
    # Post the output of our child run
    child_run.end(outputs={"openai_response": openai_response})
    child_run.post()
    return openai_response

def call_openai(
    parent_run: RunTree, messages: List[dict], model: str = "gpt-4o-mini", temperature: float = 0.0
) -> str:
    # Create a child run
    child_run = parent_run.create_child(
        name="OpenAI Call",
        run_type="llm",
        inputs={"messages": messages},
    )
    openai_response = openai_client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
    )
    # Post the output of our child run
    child_run.end(outputs={"openai_response": openai_response})
    child_run.post()
    return openai_response

def langsmith_rag(question: str):
    # Create a root RunTree
    root_run_tree = RunTree(
        name="Chat Pipeline",
        run_type="chain",
        inputs={"question": question}
    )

    # Pass our RunTree into the nested function calls
    documents = retrieve_documents(root_run_tree, question)
    response = generate_response(root_run_tree, question, documents)
    output = response.choices[0].message.content

    # Post our final output
    root_run_tree.end(outputs={"generation": output})
    root_run_tree.post()
    return output
```

```python
question = "How can I trace with RunTree?"
ai_answer = langsmith_rag(question)
print(ai_answer)
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo, corregido errores evidentes de reconocimiento automático y omitido los pasajes tachados con `~` (restos de edición del propio archivo).

**Nick:** Hasta ahora en este curso hemos usado el decorador `traceable` para añadir trazado a nuestra aplicación y registrar estas trazas en LangSmith. En este vídeo quiero hablar de algunas formas alternativas de configurar el trazado en tu aplicación y de cuándo podríamos querer usar estas técnicas. Vamos al notebook de métodos alternativos de trazado.

Como hemos visto, el decorador `traceable` es la forma por defecto de configurar el trazado. Tiene ventajas: por un lado, no necesitas hacer muchos cambios en tu código; solo añadir un decorador a las funciones que quieres trazar. El decorador gestionará por defecto el árbol de runs por ti y detectará cuándo haces llamadas de función anidadas para construir automáticamente tu árbol. También trazamos automáticamente las entradas y salidas de cada función de tu árbol de runs. Trazar con `traceable` es muy fácil de configurar, pero hay casos en que podría ser incluso más fácil, y casos en que querrás un control más granular y detallado de lo que trazas. Hablemos de algunos de esos otros enfoques.

El primer enfoque es si ya usas LangChain o LangGraph, nuestros paquetes de código abierto, para construir tu aplicación. Cuando usas LangChain o LangGraph, todos los componentes de LangChain que uses y todos los nodos que definas en LangGraph se trazan automáticamente en LangSmith. Todo lo que necesitas es definir estas variables de entorno que ya hemos estado definiendo. En concreto, tu `LANGCHAIN_API_KEY` y `LANGCHAIN_TRACING_V2` a true.

En la siguiente celda he definido esa misma aplicación RAG que hemos usado hasta ahora, pero con primitivas de LangGraph en lugar de código Python en bruto. No te preocupes demasiado por la implementación aquí. LangGraph es muy potente, y si te interesa saber más, tenemos un módulo de LangChain Academy de introducción a LangGraph. Conviene señalar también que los distintos nodos de nuestro grafo usan componentes de LangChain, así que tanto los nodos de LangGraph como los componentes de las librerías de LangChain se trazarán automáticamente. Creemos nuestro grafo. Vemos que hemos construido un pipeline RAG muy simple.

También quiero señalar que puedes pasar metadatos a las ejecuciones de LangGraph especificándolos en un argumento adicional `config` que recibe `invoke`. Hagámoslo aquí: pasamos metadatos donde la clave es `foo` y el valor `bar`. Ejecutemos el grafo.

Genial. Veámoslo en LangSmith. Mirando nuestra traza, vemos un árbol de runs muy parecido al que hemos visto hasta ahora con `traceable` para nuestra aplicación RAG. También vemos los metadatos que acabamos de incluir. Esto fue una invocación de LangGraph, y vemos nuestros dos nodos `retrieve_documents` y `generate_response`, y dentro de ellos nuestra llamada al `VectorStoreRetriever` y nuestra llamada a `ChatOpenAI`. Una vez más, observa que no añadimos `traceable` en ninguna parte de esta aplicación ni trazamos de otra manera. Todo esto se hizo por defecto, solo definiendo nuestras variables de entorno y aprovechando LangChain y LangGraph.

Ese fue un ejemplo de que a veces ni siquiera necesitas `traceable` para configurar el trazado. El siguiente escenario está más del otro lado: necesitas un control más granular que el que ofrece `traceable`. El **gestor de contexto de trazado** (*tracing context manager*) es algo que puedes usar en Python. Es muy útil cuando quieres registrar una traza para un bloque de código concreto que quizá no está en una función, o que es solo un subconjunto de la lógica de una función. Como dijimos, `traceable` gestiona por defecto el árbol de llamadas de funciones por ti y también registra automáticamente las entradas y salidas de esa función. Pero a veces lo que quieres registrar está dentro de la propia función. Veamos un ejemplo donde podemos usar nuestro gestor de contexto para registrar una entrada y salida concretas de nuestra elección.

Aquí tenemos la misma aplicación RAG que antes, con `traceable` sobre cada función. Ejecutémosla una vez tal cual. Genial. Ahora, para esta función concreta, `generate_response`, supongamos que no queremos registrar los documentos que entran como lista de objetos, sino trazar la cadena formateada que realmente se pasa a nuestro modelo de chat. Primero quitemos este decorador `traceable`. Vamos a añadir un gestor de contexto para trazar a un nivel más granular dentro de la propia llamada de función.

Repasemos los argumentos de nuestro gestor de contexto. Primero, creamos un nombre para esta traza. También especificamos un tipo de run, que para nosotros es simplemente `chain`. Vemos que tomamos como entradas tanto la pregunta como la cadena de documentos formateada, en vez de la lista de documentos que entró en la función. Estas entradas son crucialmente distintas de las que habríamos obtenido con `traceable`. Observa que no especificamos salidas aquí porque todavía no las tenemos; las aplicaremos después. Y por último, también podemos pasar metadatos con este gestor de contexto, como hacemos aquí con el argumento `metadata`.

Con este contexto, ahora podemos indentar esta lógica para que quede bajo nuestro contexto de trazado. Damos formato a los mensajes igual que antes y llamamos a OpenAI. Cuando obtenemos la respuesta de OpenAI, podemos registrarla con `ls_trace.end`. Esto terminará nuestro contexto de trazado y además aplicará nuestra salida a LangSmith para que aparezca en la traza. Probemos a ejecutarlo.

De vuelta en LangSmith, miremos nuestras dos trazas lado a lado. Veo que en mi paso de generar respuesta ahora he pasado la pregunta y la cadena de documentos formateada, mientras que antes teníamos nuestra lista de objetos de documento. También obtenemos la salida, que es la chat completion. Obtuvimos esta completion después, y se aplicó a LangSmith cuando llamamos a `ls_trace.end`. Vemos que con nuestro gestor de contexto pudimos tener un control más granular sobre exactamente qué entradas y salidas registrábamos y cuándo las registrábamos. Y mirando los metadatos, vemos que hemos pasado `foo bar` otra vez.

El último método que quiero compartir se llama `wrap_openai`. `wrap_openai` es algo que hicimos específicamente para usuarios que ya tienen código que llama directamente al SDK de OpenAI. Todos los demás métodos que hemos comentado también funcionarían. Podrías usar `@traceable`, en cuyo caso tendrías que mover esa llamada a OpenAI a una función concreta que tome esas entradas y salidas de cierta manera. También podríamos migrar a un componente de LangChain, o usar nuestro gestor de contexto alrededor de esas llamadas para asegurar que se registran con el formato correcto. Sin embargo, creemos que es mucho más fácil y quirúrgico envolver el cliente de OpenAI con nuestro envoltorio `wrap_openai`. Es muy útil porque ahora cualquier llamada a OpenAI a través de tu cliente se trazará automáticamente en LangSmith.

Veamos nuestro código. Antes teníamos esta función separada llamada `call_openai`, que se trazaba con `traceable`. Ejecutémosla una vez tal cual. Ahora importemos nuestro envoltorio `wrap_openai` de los wrappers de LangSmith. Y envolvamos también nuestro cliente de OpenAI con ese envoltorio. Genial. Quitemos esa función por completo y llamemos directamente a nuestro endpoint de chat completions. Ten en cuenta que perdemos este decorador `traceable`, que especificaba el tipo de run como LLM. Ejecutémoslo de nuevo.

Ahora, al mirar en LangSmith, vemos que seguimos teniendo este run `ChatOpenAI` de tipo LLM, aunque hicimos nuestra llamada a través del SDK de OpenAI sin `traceable`. Las entradas y salidas también se renderizan. Por último, quiero señalar que envolver el cliente de OpenAI también nos da la posibilidad de pasar campos adicionales mediante `langsmith_extra`, incluidos metadatos en nuestro run. Ejecutemos esta completion y echemos un vistazo rápido a LangSmith. Mirando nuestra última completion y pasando a la pestaña de atributos para ver nuestros metadatos, vemos que pudimos pasar `foo bar` otra vez con `langsmith_extra`.

Para recapitular, repasemos de nuevo nuestros métodos de trazado. `traceable` es la forma por defecto de configurar el trazado: gestiona tu árbol de runs y traza automáticamente las entradas y salidas de cada función por ti. Con LangChain o LangGraph obtienes el trazado de serie y gratis. También puedes usar un gestor de contexto de trazado cuando quieres más control sobre exactamente qué trazas y qué entradas y salidas registras. `wrap_openai` también permite añadir trazado a tu código de forma muy quirúrgica, de modo que si ya usas el SDK de OpenAI, o quieres usarlo directamente, solo necesitas envolver el cliente. Hay otra técnica llamada **Run Tree**, que no cubriremos en este vídeo, pero que es una interfaz aún más controlable y granular para el trazado. Un ejemplo de cuándo es útil: cuando necesitas obtener el ID del run de tu traza para usarlo en tu aplicación de otra manera, sea para añadir feedback de usuario mediante el SDK o para registrar ese ID de run en otro servicio. Gracias por seguirlo.

</details>

## L4 · Conversational Threads

**Ideas clave**
- Un hilo (*thread*) agrupa trazas de una conversación mediante `thread_id`, `session_id` o `conversation_id` en los metadatos.

### Código del notebook (`notebooks/module_1/conversational_threads.ipynb`)

```python
# You can set them inline
import os
os.environ["OPENAI_API_KEY"] = ""
os.environ["LANGSMITH_API_KEY"] = ""
os.environ["LANGSMITH_TRACING"] = "true"
os.environ["LANGSMITH_PROJECT"] = "langsmith-academy"  # If you don't set this, traces will go to the Default project
```

```python
# Or you can use a .env file
from dotenv import load_dotenv
load_dotenv(dotenv_path="../../.env", override=True)
```

```python
import uuid
thread_id = uuid.uuid4()
```

```python
from langsmith import traceable
from openai import OpenAI
from typing import List
import nest_asyncio
from utils import get_vector_db_retriever

openai_client = OpenAI()
nest_asyncio.apply()
retriever = get_vector_db_retriever()

@traceable(run_type="chain")
def retrieve_documents(question: str):
    return retriever.invoke(question)

@traceable(run_type="chain")
def generate_response(question: str, documents):
    formatted_docs = "\n\n".join(doc.page_content for doc in documents)
    rag_system_prompt = """You are an assistant for question-answering tasks. 
    Use the following pieces of retrieved context to answer the latest question in the conversation. 
    If you don't know the answer, just say that you don't know. 
    Use three sentences maximum and keep the answer concise.
    """
    messages = [
        {
            "role": "system",
            "content": rag_system_prompt
        },
        {
            "role": "user",
            "content": f"Context: {formatted_docs} \n\n Question: {question}"
        }
    ]
    return call_openai(messages)

@traceable(run_type="llm")
def call_openai(
    messages: List[dict], model: str = "gpt-4o-mini", temperature: float = 0.0
) -> str:
    return openai_client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
    )

@traceable(run_type="chain")
def langsmith_rag(question: str):
    documents = retrieve_documents(question)
    response = generate_response(question, documents)
    return response.choices[0].message.content
```

```python
question = "How do I add metadata to a Trace?"
ai_answer = langsmith_rag(question, langsmith_extra={"metadata": {"thread_id": thread_id}})
print(ai_answer)
```

```python
question = "How can I add tags to a Trace?"
ai_answer = langsmith_rag(question, langsmith_extra={"metadata": {"thread_id": thread_id}})
print(ai_answer)
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo, corregido errores evidentes de reconocimiento automático y omitido los pasajes tachados con `~` (restos de edición del propio archivo).

**Nick:** En este vídeo quiero explicar el concepto de **hilos conversacionales (threads)** y por qué es especialmente relevante para aplicaciones LLM. También entraremos en LangSmith para ver cómo mostramos los hilos conversacionales y cómo puedes usar este concepto para seguir las interacciones completas entre un usuario y tu aplicación.

Para muchas aplicaciones construidas con LLM habrá algún tipo de interfaz de chat. Es algo en lo que la IA generativa destaca. Veamos una de nuestras propias aplicaciones de producción, Chat LangChain. Puedes pensar en Chat LangChain como una interfaz tipo ChatGPT donde los usuarios pueden hacer preguntas sobre LangChain, LangGraph y LangSmith. Como la mayoría de interfaces de chat, hay un ida y vuelta entre el usuario y Chat LangChain, así que los usuarios pueden hacer preguntas de seguimiento. Aunque cada pregunta del usuario publica una traza nueva, estas trazas tienen más sentido vistas en conjunto. Esto es porque el historial del chat tiene contexto importante para las preguntas de seguimiento, y a menudo es útil poder ver todas las trazas ligadas a una conversación con la aplicación, en vez de mirar cada traza por separado.

Con ese fin tenemos este concepto de hilos conversacionales. Puedes pensar en los threads como una abstracción de nivel superior en la que un thread contiene una serie de trazas, donde cada traza es una invocación de tu app. Veamos cómo configurar threads en nuestro propio código para registrar trazas en LangSmith ligadas bajo un único thread.

Primero, como siempre, importamos nuestras variables de entorno y nos aseguramos de tener el trazado configurado en LangSmith. Como acabamos de decir, cada invocación de tu app es su propia traza, y estas trazas se enlazan en serie por ser parte del mismo thread. Para enlazar estas trazas usamos el campo de metadatos de nuestras trazas. En concreto, necesitamos pasar una de tres claves: `session_id`, `thread_id` o `conversation_id`. El valor será un UUID que será el identificador único de tu thread. Creemos un ID de thread con la librería UUID de Python.

Aquí tenemos la misma aplicación RAG que hemos usado a lo largo de este curso. Definámosla. Antes en este curso mostramos cómo usar el campo `langsmith_extra` para pasar metadatos dinámicamente a una traza. Aquí pasaremos una sola clave, `thread_id`, con nuestro UUID generado. Haremos dos preguntas a través de nuestra aplicación, para imitar una interacción en que un usuario hace primero una pregunta y luego una de seguimiento. Observa que en ambas preguntas hemos pasado el mismo ID de thread en los metadatos.

Veamos LangSmith. Vemos que las dos trazas más recientes de nuestro proyecto corresponden a esas dos preguntas que acabamos de hacer. Si entro en la traza más reciente, veo un botón de thread en la esquina superior derecha. Esto es porque en nuestros metadatos ahora tenemos este campo `thread_id`. Pulsemos este botón de thread. Me ha llevado a la vista de thread (turnos) para esta traza en concreto. Aquí vemos el historial completo de la conversación con todas las trazas asociadas a este `thread_id`.

También vemos el número total de tokens que hemos usado, además de nuestras métricas de latencia media y extrema. También tenemos una vista unificada de las distintas trazas, y vemos el ida y vuelta entre el humano y nuestra aplicación con las entradas y las salidas de la aplicación. Cambiar a la vista de trazas nos da la posibilidad de entrar en una sola traza, para ver exactamente qué ocurrió en cada turno. Esencialmente tenemos una vista de trazas apiladas que nos permite sumergirnos en cada turno de esta interacción. También puedes ir a esta vista de threads sin pasar antes por una traza. Volvamos a nuestro proyecto de trazado `langsmith-academy`. Aquí, bajo la pestaña Threads, vemos una tabla con todos los threads de nuestro proyecto.

Esta vista puede ser muy útil si quieres depurar una interacción completa entre un usuario y tu aplicación que haya ocupado varias trazas. Una buena forma de empezar es filtrar a un thread concreto.

Esa es una visión general de los hilos conversacionales, y con esto cerramos nuestro primer módulo de LangSmith. Nos vemos en el módulo dos.

</details>

---

## Tabla resumen

| Lección | Idea central |
|---|---|
| L1 · Tracing Basics | Un *run* es un paso; una *traza* es el árbol de runs de una invocación; un *proyecto* agrupa trazas. |
| L2 · Types of Runs | Tipos de run: `llm`, `retriever`, `tool`, `chain`, `prompt`, `parser`. |
| L3 · Alternative Ways to Trace | Alternativas a `@traceable`: gestor de contexto `trace`, `wrap_openai`, `RunTree`. |
| L4 · Conversational Threads | Un hilo (*thread*) agrupa trazas de una conversación mediante `thread_id`, `session_id` o `conversation_id` en los metadatos. |

## Checklist

- [ ] L1 · Tracing Basics
- [ ] L2 · Types of Runs
- [ ] L3 · Alternative Ways to Trace
- [ ] L4 · Conversational Threads

## Siguiente

Módulo 2 · Pruebas (Test).

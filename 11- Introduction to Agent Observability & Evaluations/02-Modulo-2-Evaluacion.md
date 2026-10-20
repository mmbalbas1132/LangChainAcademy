# Módulo 2 · Pruebas: evaluar tu aplicación

> **Curso:** Introduction to Agent Observability & Evaluations (antes "Introduction to LangSmith") · LangChain Academy
> **Fuentes:** vídeos de las lecciones (transcripciones oficiales `Course-Transcripts.txt`), texto "Getting Set Up" y repositorio `langchain-ai/intro-to-langsmith`. Página: https://academy.langchain.com/courses/intro-to-langsmith
> **Nota de fidelidad:** el código es el de los notebooks del repositorio, **sin modificar** (solo celdas de código). Los notebooks son plantillas para completar en clase: contienen comentarios `# TODO` y celdas que el vídeo rellena (p. ej. pegar el fragmento de la interfaz), y se muestran tal cual están en el repo. Los resúmenes salen de las transcripciones y del código; las transcripciones están traducidas. Los vídeos «Course Overview», «LangSmith Background», «Getting Set Up (Video Guide)» y las «Module N Introduction» no tienen transcripción propia en el archivo oficial, salvo la guía de configuración (Módulo 0), que sí; las lecciones **sin notebook** en el repo (Analyzing Results, Polly, Annotation Queues, Automations, Monitoring, Dashboards) son solo interfaz de LangSmith y aquí solo hay resumen + transcripción.

## Índice

| Lección | Notebook |
|---|---|
| L1 · Datasets | `dataset_upload.ipynb` |
| L2 · Evaluators | `evaluators.ipynb` |
| L3 · Experiments | `experiments.ipynb` |
| L4 · Analyzing Experiment Results | — (solo interfaz) |
| L5 · Pairwise Evaluation | `pairwise_experiments.ipynb` |
| L6 · Summary Evaluators | `summary_evaluators.ipynb` |

## L1 · Datasets

**Ideas clave**
- Dataset «dorado» con ejemplos de entrada y salida de referencia; se crea con `create_examples` o desde la interfaz.
- También: etiquetas/versiones, *splits*, esquemas, ejemplos generados con IA, añadir desde trazas.

### Código del notebook (`notebooks/module_2/dataset_upload.ipynb`)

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
from langsmith import Client

example_inputs = [
("How do I set up tracing to LangSmith if I'm using LangChain?", "To set up tracing to LangSmith while using LangChain, you need to set the environment variable `LANGSMITH_TRACING` to 'true'. Additionally, you must set the `LANGSMITH_API_KEY` environment variable to your API key. By default, traces will be logged to a project named \"default.\""),
("How can I trace with the @traceable decorator?", "To trace with the @traceable decorator in Python, simply decorate any function you want to log traces for by adding `@traceable` above the function definition. Ensure that the LANGSMITH_TRACING environment variable is set to 'true' to enable tracing, and also set the LANGSMITH_API_KEY environment variable with your API key. By default, traces will be logged to a project named \"default,\" but you can configure it to log to a different project if needed."),
("How do I pass metadata in with @traceable?", "You can pass metadata with the @traceable decorator by specifying arbitrary key-value pairs as arguments. This allows you to associate additional information, such as the execution environment or user details, with your traces. For more detailed instructions, refer to the LangSmith documentation on adding metadata and tags."),
("What is LangSmith used for in three sentences?", "LangSmith is a platform designed for the development, monitoring, and testing of LLM applications. It enables users to collect and analyze unstructured data, debug issues, and create datasets for testing and evaluation. The tool supports various workflows throughout the application development lifecycle, enhancing the overall performance and reliability of LLM applications."),
("What testing capabilities does LangSmith have?", "LangSmith offers capabilities for creating datasets of inputs and reference outputs to run tests on LLM applications, supporting a test-driven approach. It allows for bulk uploads of test cases, on-the-fly creation, and exporting from application traces. Additionally, LangSmith facilitates custom evaluations to score test results, enhancing the testing process."),
("Does LangSmith support online evaluation?", "Yes, LangSmith supports online evaluation as a feature. It allows you to configure a sample of runs from production to be evaluated, providing feedback on those runs. You can use either custom code or an LLM as a judge for the evaluations."),
("Does LangSmith support offline evaluation?", "Yes, LangSmith supports offline evaluation through its evaluation how-to guides and features for managing datasets. Users can manage datasets for offline evaluations and run various types of evaluations, including unit testing and auto-evaluation. This allows for comprehensive testing and improvement of LLM applications."),
("Can LangSmith be used for finetuning and model training?", "Yes, LangSmith can be used for fine-tuning and model training. It allows you to capture run traces from your deployment, query and filter this data, and convert it into a format suitable for fine-tuning models. Additionally, you can create training datasets to keep track of the data used for model training."),
("Can LangSmith be used to evaluate agents?", "Yes, LangSmith can be used to evaluate agents. It provides various evaluation strategies, including assessing the agent's final response, evaluating individual steps, and analyzing the trajectory of tool calls. These methods help ensure the effectiveness of LLM applications."),
("How do I create user feedback with the LangSmith sdk?", "To create user feedback with the LangSmith SDK, you first need to run your application and obtain the `run_id`. Then, you can use the `create_feedback` method, providing the `run_id`, a feedback key, a score, and an optional comment. For example, in Python, it would look like this: `client.create_feedback(run_id, key=\"feedback-key\", score=1.0, comment=\"comment\")`."),
]

client = Client()
# TODO: Fill in dataset id
dataset_id = ""

# Prepare inputs and outputs for bulk creation
inputs = [{"question": input_prompt} for input_prompt, _ in example_inputs]
outputs = [{"output": output_answer} for _, output_answer in example_inputs]

client.create_examples(
  inputs=inputs,
  outputs=outputs,
  dataset_id=dataset_id,
)
```

```python
from app import langsmith_rag
```

```python
question = "How do I set up tracing to LangSmith if I'm using LangChain?"
langsmith_rag(question)
```

<details>
<summary><code>notebooks/module_2/app.py</code></summary>

**`notebooks/module_2/app.py`**

```python
import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders.sitemap import SitemapLoader
from langchain_community.vectorstores import SKLearnVectorStore
from langchain_openai import OpenAIEmbeddings
from langsmith import traceable
from openai import OpenAI
from typing import List
import nest_asyncio

MODEL_NAME = "gpt-4o-mini"
MODEL_PROVIDER = "openai"
APP_VERSION = 1.0
RAG_SYSTEM_PROMPT = """You are an assistant for question-answering tasks. 
Use the following pieces of retrieved context to answer the latest question in the conversation. 
If you don't know the answer, just say that you don't know. 
Use three sentences maximum and keep the answer concise.
"""

openai_client = OpenAI()

def get_vector_db_retriever():
    persist_path = os.path.join(os.getcwd(), "..", "resources", "union.parquet")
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

nest_asyncio.apply()
retriever = get_vector_db_retriever()

"""
retrieve_documents
- Returns documents fetched from a vectorstore based on the user's question
"""
@traceable(run_type="chain")
def retrieve_documents(question: str):
    return retriever.invoke(question)

"""
generate_response
- Calls `call_openai` to generate a model response after formatting inputs
"""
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
    return call_openai(messages)

"""
call_openai
- Returns the chat completion output from OpenAI
"""
@traceable(
    run_type="llm",
    metadata={
        "ls_provider": MODEL_PROVIDER,
        "ls_model_name": MODEL_NAME
    }
)
def call_openai(messages: List[dict]) -> str:
    return openai_client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
    )

"""
langsmith_rag
- Calls `retrieve_documents` to fetch documents
- Calls `generate_response` to generate a response based on the fetched documents
- Returns the model response
"""
@traceable(run_type="chain")
def langsmith_rag(question: str):
    documents = retrieve_documents(question)
    response = generate_response(question, documents)
    return response.choices[0].message.content
```

</details>

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo, corregido errores evidentes de reconocimiento automático y omitido los pasajes tachados con `~` (restos de edición del propio archivo).

**Nick:** En este vídeo hablaremos de los datasets en LangSmith. Los datasets son una pieza central de las evaluaciones offline. Las evaluaciones offline son muy importantes para asegurar que, a medida que haces cambios en tu aplicación, el rendimiento realmente mejora. Al añadir nuevos prompts, cambiar entre proveedores de modelos o incluso cambiar la arquitectura de tu aplicación, quieres asegurarte de que el rendimiento de tu aplicación mejora y no retrocede, y de que esas mejoras compensan cualquier posible contrapartida en latencia o coste de tokens.

He visto muchas aplicaciones LLM ir a producción solo con una comprobación rápida a ojo probando unos pocos ejemplos. Esto no es sostenible, especialmente para casos de uso más sensibles y complejos. Para probar y evaluar nuestra aplicación a lo largo del tiempo, necesitamos construir buenos datasets de evaluación. Los datasets son fundamentalmente solo una lista de ejemplos. Podemos crear esta lista de ejemplos de muchas maneras: programáticamente, añadiendo directamente desde runs reales de nuestro proyecto de trazado, manualmente o usando IA para generarlos. Cada ejemplo consiste en una entrada y una salida opcional. Esto significa que puedes tener datasets compuestos solo de entradas. Pero en este módulo curaremos datasets de entradas y salidas, de acuerdo con cómo nuestra aplicación RAG recibe una pregunta como entrada y devuelve una respuesta como salida.

Vamos a LangSmith a ver cómo crear un dataset nuevo. Vamos al panel de datasets y experimentos. Aquí, en la mitad izquierda de la pantalla, vemos que podemos crear nuestro primer dataset. Pongámosle nombre y pulsemos Create dataset. Crear datasets adicionales se ve algo distinto y encontraremos más opciones. Volviendo a Datasets and Experiments, pulsa el botón Add Dataset: puedes crear un dataset importando datos directamente de archivos, como un CSV, o crear desde cero, lo que nos da un dataset vacío. Hagamos eso. Hay unos cuantos campos que rellenar. Primero, el nombre. Llamémoslo **RAG Application Golden Dataset**. Con «golden dataset» quiero decir que crearemos ejemplos «dorados» de verdad fundamental en los que tenemos bastante confianza como estándar alto del rendimiento de la aplicación. Escribámoslo en la descripción. También lo crearé con una etiqueta de recurso (*resource tag*) de LangSmith Academy. Esto básicamente nos ayuda a filtrar distintos recursos que pertenecen a una aplicación en particular; las etiquetas de recurso pueden ser bastante útiles para filtrar tus vistas de recursos cuando trabajas en varios proyectos. No pasa nada si no ves nada aquí; no te preocupes todavía. Creemos el dataset.

Genial. Vemos que hemos creado un dataset, y esta es nuestra vista real del dataset. Hablaremos más de las otras pestañas después. Lo más importante cuando miramos un dataset es nuestra lista de ejemplos, y vemos que ahora mismo no tenemos ninguno. Copiemos este ID del dataset y pasemos a nuestro Jupyter Notebook donde podemos crear ejemplos para nuestro dataset.

Ya en nuestro notebook de subida de datasets, ejecutemos código para crear algunos ejemplos programáticamente con el SDK de LangSmith. Mostraremos otras formas de añadir ejemplos a tu dataset, pero quería crear primero unos pocos para poder ver la vista de ejemplos. Traigamos nuestras variables de entorno como hemos hecho durante todo el curso. Luego ejecutaremos este fragmento. Primero necesitamos pegar el ID del dataset que acabamos de copiar. Vemos que tenemos esta lista de tuplas donde el primer campo es una pregunta y el segundo una respuesta dorada. De nuevo, son ejemplos dorados que he curado y que he decidido que son bastante representativos de buenas preguntas y respuestas de nuestra aplicación. Lo que hace este código es importar el cliente de LangSmith y, dado el ID del dataset que acabamos de pegar, llamar a `create_examples`. Esto recibe tres argumentos: las entradas, las salidas y el ID del dataset. Vemos que damos el formato bien para seguir el formato de nuestra aplicación RAG.

Volvamos a LangSmith. Vemos en nuestro dataset que ahora hemos poblado 10 ejemplos, que son nuestros ejemplos dorados. Si entramos en un ejemplo, vemos que tiene entrada y salida. Ahora que tenemos esta versión inicial de nuestro dataset, **etiquetemos (tag) esta versión**, yendo a «latest» y pulsando el botón de etiqueta. La llamaremos `initial dataset`. Las etiquetas son muy útiles porque puedes versionar distintas iteraciones de tu dataset y probar sobre ellas. Antes de hacer más cambios, podemos etiquetar esta versión para poder volver siempre a probar sobre este commit inicial si queremos.

Ahora que hemos etiquetado la última versión, mostremos cómo añadir runs a un dataset directamente desde las trazas dentro de nuestro proyecto de trazado. Enviemos otra traza a nuestro proyecto de LangSmith. Volviendo a nuestro código, tenemos nuestra aplicación RAG. He movido la implementación a un archivo `app.py` para poder importar nuestra app rápidamente. Importemos nuestra aplicación y hagamos otra pregunta. Genial, vemos que funcionó bastante bien. Volvamos a LangSmith y, en vez de la vista del dataset, vayamos de nuevo a nuestro proyecto de trazado. Entrando en nuestra última traza, vemos que en el nivel superior, si cambiamos esto de nuevo a salida JSON en bruto, tenemos el mismo formato de entrada y salida. En concreto, quiero destacar que podemos crear ejemplos en nuestro dataset directamente a partir de runs dentro de nuestra traza. Aquí lo haremos con nuestra traza de nivel superior. Pulsemos «add to dataset» y elijamos nuestro RAG Application Golden Dataset. Todavía no lo añadiremos a un split, pero por ahora lo añadiremos simplemente como nuestra entrada y salida. Quiero señalar también que podemos modificar ejemplos antes de añadirlos a un dataset; por ejemplo, puedo quitar la palabra «specific» de aquí. Añadámoslo a nuestro dataset.

Lo que acabamos de hacer fue añadir a nuestro dataset nuestro run de nivel superior, donde las entradas y salidas del run representan la ejecución completa de toda la aplicación. Puedes pensar en ello como una prueba de integración de extremo a extremo de toda nuestra aplicación. Por otro lado, también es muy importante poder crear pruebas unitarias para cada uno de estos pasos individuales dentro de la aplicación. Como desarrolladores, es mucho más fácil depurar o mejorar nuestra aplicación si sabemos exactamente cómo rinde cada componente. Lo que yo haría es crear un dataset separado para cada uno de nuestros sub-runs internos: un dataset específico para evaluar nuestro paso de recuperación de documentos, para ver si los documentos recuperados son relevantes y útiles; y otro dataset separado para evaluar nuestro paso de generar respuesta, para saber, dados buenos documentos y una pregunta razonable, lo bien que generamos una buena respuesta. Nuestra aplicación aquí sigue siendo bastante simple. Puedes imaginar que para una aplicación más compleja, de muchas capas, con muchos más sub-runs e incluso sub-agentes, es muy importante crear varios datasets y probar en cada uno de esos niveles. Poder hacerlo desde la vista de trazas hace muy fácil construir datasets a partir de ejemplos reales que ya has probado o sobre los que has construido. Es una gran forma de hacer evolucionar tus datasets de forma natural con el tiempo.

Ahora vemos este nuevo ejemplo. Igual que editamos nuestro ejemplo antes de añadirlo al dataset, también podemos editar ejemplos dentro de nuestro dataset. Entremos en uno cualquiera. Digamos que quiero editar esta salida: puedo pulsar el botón de editar y editar el texto. Quizá quería decir que mejora el rendimiento y la fiabilidad tanto de aplicaciones LLM como agénticas. Puedo enviar esta edición al dataset, y veo que la hora de «Modified At» de este ejemplo ha cambiado.

Ahora que tenemos algunos ejemplos en nuestro dataset, añadamos un **esquema (schema)** a nuestro dataset para asegurar que nuestros ejemplos siguen un formato concreto. Vimos que teníamos la opción de hacerlo al crear el dataset, pero también puedes hacerlo con el botón de editar dataset. Definamos un esquema de entrada. Será un solo campo llamado `question`. Siempre se recibirá como cadena y siempre será obligatorio. Podríamos añadir una descripción, y también opcionalmente fijar valores permitidos para que se trate más como un enum. Nuestro esquema de salida también será un solo campo llamado `output`, también obligatorio y de tipo cadena. Ahora que hemos creado un esquema, hemos comprobado que todos los ejemplos actuales de nuestro dataset se ajustan a ese esquema, y comprobaremos también que todos los ejemplos nuevos se ajusten al mismo. Esto también facilita añadir ejemplos nuevos. Ya lo hicimos desde una traza y programáticamente. Ahora añadamos un ejemplo manualmente pulsando «add example». Vemos que viene precargado con el esquema que acabamos de definir. Quizá una pregunta que queremos soportar es «Is there a Javascript LangSmith SDK?» y la respuesta: «Yes, there is a Javascript LangSmith SDK». Añadamos este ejemplo a nuestro dataset pulsando Submit.

Vemos nuestro nuevo ejemplo aquí. Una vez definido un esquema, también tenemos la posibilidad de añadir **ejemplos generados por IA**, lo cual es bastante interesante. Probémoslo. Digamos que queremos generar tres ejemplos. Mirará nuestros ejemplos actuales de entrada y salida y, basándose en esas preguntas, añadirá ejemplos nuevos. Revisemos lo que se le ocurrió a la IA. Vemos que es una buena pregunta, pero la salida no es exactamente correcta: soporta varios lenguajes de programación, incluidos Python y JavaScript, pero no soporta estas otras cosas. La segunda pregunta está bastante bien respondida, y esta tercera también. Seleccionaremos los tres ejemplos, incluido nuestro ejemplo editado de aquí, y guardaremos estos tres en nuestro dataset. Vemos que el origen de estos ejemplos es «sintético». Ahora que he añadido todos estos ejemplos nuevos a nuestro dataset, desde una traza, manualmente y con generación de datos sintéticos, quizá sea momento de crear una nueva versión y etiquetar este dataset. Llamémosla `more examples to add`. Es genial con el tiempo, cuando llegan ejemplos nuevos: puedes evaluar tu rendimiento frente a distintas iteraciones de tu dataset con más preguntas con el paso del tiempo, lo cual es bastante útil.

Hemos mostrado cómo versionar tu dataset al hacer cambios, pero también puede ser útil crear **splits** distintos en tu dataset. Una razón puede ser para entrenamiento o fine-tuning, donde quieres exportar tu dataset de LangSmith y entrenar un clasificador o ajustar un LLM local con el contenido del dataset. Puedes crear estos splits de entrenamiento y prueba directamente en LangSmith. Otra razón puede ser CI/CD. Dentro de nuestro dataset de ejemplos dorados, puede haber un subconjunto en el que creas que es realmente importante puntuar bien cada vez que iteras sobre tu aplicación. Creemos un split para esto, y en una lección futura mostraremos cómo probar sobre un split concreto de un dataset. Creemos ahora un split nuevo. Seleccionaremos unos cuantos ejemplos que consideramos súper importantes para asegurar que los probamos correctamente. Lo llamaremos `crucial examples`. Vemos en nuestra vista de splits que a estos ejemplos se les ha añadido `crucial examples` a su lista de splits. Genial. También puedo ver solo este split cuando quiera.

Por último, quiero hablar de otras operaciones que podemos hacer sobre un dataset. Podemos compartir un dataset haciéndolo público y compartiendo el enlace aquí, para que otros puedan usar este dataset para pruebas y evaluaciones. También podemos descargar un dataset en local como CSV o JSONL. Y también podemos clonar un dataset, creando un dataset nuevo con los mismos ejemplos.

Para recapitular, en este vídeo hemos presentado el concepto de datasets en LangSmith y hemos creado un dataset nuevo, añadiéndole ejemplos programáticamente, desde una traza, manualmente y con generación por IA. En la siguiente lección hablaremos de cómo usar nuestros ejemplos de dataset curados para evaluar nuestra aplicación.

</details>

## L2 · Evaluators

**Ideas clave**
- Evaluador de código: devuelve `{key, score}`.
- LLM como juez con salida estructurada (Pydantic, `SimilarityScore`).
- Evaluadores definidos en la interfaz con variables mapeadas (`input.question`, `reference_output.output`).

### Código del notebook (`notebooks/module_2/evaluators.ipynb`)

```python
from langsmith.schemas import Example, Run

def correct_label(inputs: dict, reference_outputs: dict, outputs: dict) -> dict:
  score = outputs.get("output") == reference_outputs.get("label")
  return {"score": int(score), "key": "correct_label"}
```

```python
# You can set them inline
import os
os.environ["OPENAI_API_KEY"] = ""
```

```python
# Or you can use a .env file
from dotenv import load_dotenv
load_dotenv(dotenv_path="../../.env", override=True)
```

```python
from openai import OpenAI
from pydantic import BaseModel, Field

client = OpenAI()

class Similarity_Score(BaseModel):
    similarity_score: int = Field(description="Semantic similarity score between 1 and 10, where 1 means unrelated and 10 means identical.")

# NOTE: This is our evaluator
def compare_semantic_similarity(inputs: dict, reference_outputs: dict, outputs: dict):
    input_question = inputs["question"]
    reference_response = reference_outputs["output"]
    run_response = outputs["output"]
    
    completion = client.beta.chat.completions.parse(
        model="gpt-4o",
        messages=[
            {   
                "role": "system",
                "content": (
                    "You are a semantic similarity evaluator. Compare the meanings of two responses to a question, "
                    "Reference Response and New Response, where the reference is the correct answer, and we are trying to judge if the new response is similar. "
                    "Provide a score between 1 and 10, where 1 means completely unrelated, and 10 means identical in meaning."
                ),
            },
            {"role": "user", "content": f"Question: {input_question}\n Reference Response: {reference_response}\n Run Response: {run_response}"}
        ],
        response_format=Similarity_Score,
    )

    similarity_score = completion.choices[0].message.parsed
    return {"score": similarity_score.similarity_score, "key": "similarity"}
```

```python
# From Dataset Example
inputs = {
  "question": "Is LangSmith natively integrated with LangChain?"
}
reference_outputs = {
  "output": "Yes, LangSmith is natively integrated with LangChain, as well as LangGraph."
}


# From Run
outputs = {
  "output": "No, LangSmith is NOT integrated with LangChain."
}

similarity_score = compare_semantic_similarity(inputs, reference_outputs, outputs)
print(f"Semantic similarity score: {similarity_score}")
```

```python
from langsmith.schemas import Run, Example

def compare_semantic_similarity_v2(root_run: Run, example: Example):
    input_question = example["inputs"]["question"]
    reference_response = example["outputs"]["output"]
    run_response = root_run["outputs"]["output"]
    
    completion = client.beta.chat.completions.parse(
        model="gpt-4o",
        messages=[
            {   
                "role": "system",
                "content": (
                    "You are a semantic similarity evaluator. Compare the meanings of two responses to a question, "
                    "Reference Response and New Response, where the reference is the correct answer, and we are trying to judge if the new response is similar. "
                    "Provide a score between 1 and 10, where 1 means completely unrelated, and 10 means identical in meaning."
                ),
            },
            {"role": "user", "content": f"Question: {input_question}\n Reference Response: {reference_response}\n Run Response: {run_response}"}
        ],
        response_format=Similarity_Score,
    )

    similarity_score = completion.choices[0].message.parsed
    return {"score": similarity_score.similarity_score, "key": "similarity"}
```

```python
sample_run = {
  "name": "Sample Run",
  "inputs": {
    "question": "Is LangSmith natively integrated with LangChain?"
  },
  "outputs": {
    "output": "No, LangSmith is NOT integrated with LangChain."
  },
  "is_root": True,
  "status": "success",
  "extra": {
    "metadata": {
      "key": "value"
    }
  }
}

sample_example = {
  "inputs": {
    "question": "Is LangSmith natively integrated with LangChain?"
  },
  "outputs": {
    "output": "Yes, LangSmith is natively integrated with LangChain, as well as LangGraph."
  },
  "metadata": {
    "dataset_split": [
      "AI generated",
      "base"
    ]
  }
}

similarity_score = compare_semantic_similarity_v2(sample_run, sample_example)
print(f"Semantic similarity score: {similarity_score}")
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo, corregido errores evidentes de reconocimiento automático y omitido los pasajes tachados con `~` (restos de edición del propio archivo).

**Nick:** En este vídeo presentaremos el concepto de evaluadores en LangSmith. En el último vídeo hablamos de los datasets y de cómo se componen de ejemplos de verdad fundamental para nuestra aplicación. Cuando hacemos cambios en nuestra aplicación —por ejemplo añadir un prompt nuevo— y evaluamos sobre el mismo dataset, queremos poder medir métricas como la exactitud (*accuracy*) para saber empíricamente si el cambio que hicimos realmente mejoró la aplicación.

Aquí es donde entran los evaluadores. Los evaluadores en LangSmith operan sobre un ejemplo de tu dataset y un run de tu aplicación sobre ese ejemplo. Pueden calcular métricas como exactitud o alucinación, y puedes adjuntar varios evaluadores a un experimento concreto para calcular muchas métricas distintas al ejecutar tu aplicación contra el dataset. Hablaremos más de los experimentos en la siguiente sección. Veamos más de cerca cómo funciona exactamente un evaluador. Como dijimos en la sección anterior, un dataset se compone de una entrada y, opcionalmente, una salida de referencia. En nuestro caso tenemos una entrada, que es una pregunta del usuario, y una salida de referencia, que es una respuesta dorada que creamos. Puedes añadir un ejemplo directamente desde una traza registrada en un proyecto de trazado. También puedes añadir un ejemplo manualmente, o generar ejemplos nuevos con IA u otros métodos. A partir de nuestro ejemplo, ejecutaremos la última versión de nuestra aplicación sobre la entrada del ejemplo, y esto creará una salida de run.

Observa que ahora tenemos dos salidas: una salida de referencia, que es nuestra verdad fundamental del ejemplo, y esta salida del run, que es lo que se creó al ejecutar la última versión de nuestra aplicación sobre la entrada del ejemplo. Estas son las entradas que puede recibir un evaluador: toma la entrada, toma la salida de referencia del ejemplo y toma la salida del run, creada al ejecutar tu aplicación sobre tu entrada. Con estas entradas, el evaluador puede calcular una variedad de métricas.

Veamos cómo se ve exactamente esto en código y cómo podemos definir evaluadores como funciones de Python. Una vez más, para recapitular: un evaluador recibe tanto un run como un ejemplo y tiene acceso a la entrada, la salida de referencia y la salida del run.

Aquí hay un evaluador muy simple definido en código Python. Tenemos una función llamada `correct_label` y vemos que recibe tres argumentos: las entradas como diccionario, las salidas de referencia del ejemplo de verdad fundamental y las salidas del run. Esta función es en realidad muy simple. De las salidas del run obtenemos el campo `output`, y de nuestras salidas de referencia, del ejemplo dorado, obtenemos el campo `label`, y simplemente comparamos si ambos son iguales. Si los dos valores son iguales devolvemos uno; si no, cero. Observa que el tipo de retorno de esta función es un diccionario con dos claves: la clave `key`, que será el nombre del feedback o puntuación que crea nuestro evaluador, y la puntuación en sí, que en nuestro caso es un entero.

Genial. Ese fue un evaluador de código personalizado muy simple. Veamos ahora la evaluación **LLM como juez**. Estos también son evaluadores, solo que usan LLM para puntuar lo bien que rindió tu aplicación. Normalmente se usan salidas estructuradas y un prompt de sistema para darle al LLM un pequeño rol, y juntos te devuelven una puntuación. En nuestro caso comparamos la similitud semántica de la salida del run y la salida de referencia. Veamos más de cerca cómo definimos este evaluador LLM como juez. Primero necesitamos importar nuestra clave de OpenAI o tomarla de las variables de entorno. En este fragmento vemos que primero definimos el cliente de OpenAI. Luego definimos una clase que extiende `BaseModel` de Pydantic. Esta clase, llamada `SimilarityScore`, tiene un solo campo, y la descripción de este campo es una medida de la similitud semántica entre uno y diez, donde uno es lo más no relacionado y diez significa idéntico. Esta clase es importante porque es la estructura que pasaremos como formato de respuesta de nuestra petición a OpenAI.

Veamos ahora nuestro evaluador. Igual que el evaluador de arriba, hemos tomado las entradas como diccionario, las salidas de referencia de nuestro ejemplo dorado y las salidas de nuestro run, al ejecutar nuestra aplicación sobre nuestras entradas. Aquí extraeremos de antemano las piezas de información necesarias para nuestro evaluador. De las entradas tomaremos la pregunta, que es la que hizo el usuario. De las salidas de referencia tomaremos `output`, la respuesta dorada final que ya hemos decidido que es una buena respuesta. Y de las salidas del run tomaremos también la clave `output`, que es la respuesta de nuestro run. Luego hacemos una petición al endpoint de chat completions de OpenAI. Hacemos un poco de juego de roles: le decimos al modelo que es un evaluador de similitud semántica que compara los significados de dos respuestas, donde la de referencia es la correcta, y que intentamos juzgar si nuestra nueva respuesta es correcta. Le pediremos una puntuación de uno a 10, donde uno significa completamente no relacionado y 10 idéntico en significado. Y simplemente añadimos estos tres campos al prompt. Especificamos como formato de respuesta nuestra clase `SimilarityScore`, lo que significa que podemos estar seguros de que nuestra salida tendrá el campo de puntuación de similitud. Y lo que hacemos finalmente es tomar la puntuación de similitud de nuestra completion y devolverla como puntuación bajo la clave `similarity` desde este evaluador.

Probémoslo. Aquí tengo unas entradas de ejemplo. Una pregunta: «Is LangSmith natively integrated with LangChain». Tengo mi salida de referencia dorada que dice «Yes, it is natively integrated with LangChain as well as LangGraph». Pero vamos a fingir que de nuestro run obtuvimos una respuesta bastante mala que dice «No, LangSmith is not integrated with LangChain». Así que cuando paso estos parámetros a mi evaluador, haremos una llamada a OpenAI, que nos devolverá una puntuación bastante baja. Vemos que obtuvimos una puntuación de uno, porque estas respuestas son, de hecho, muy distintas.

Quiero señalar que hay una forma alternativa de definir evaluadores que recibe el propio run y el propio ejemplo. Es un método más antiguo que da acceso a más campos del run y del ejemplo, como los metadatos. En la práctica vemos que la gran mayoría de los evaluadores solo usan las entradas, las salidas y la salida de referencia, así que recomendamos la forma anterior. Sin embargo, hay algunos lugares de la plataforma que todavía usan las primitivas run y example, así que quisimos cubrirlo aquí. Aquí nuestro ejemplo tiene entradas y las salidas de referencia de verdad fundamental, y nuestro run tiene esas mismas entradas, pero el campo `output` contiene la respuesta del run. Es esencialmente el mismo evaluador que definimos arriba, solo que en vez de tomar los campos directamente de las entradas, salidas de referencia y salidas, subimos una capa y empezamos con el run y el ejemplo. Como antes, probémoslo. Aquí tengo un run de muestra y un ejemplo de muestra. Igual que antes, la misma entrada para el run de muestra y el ejemplo de muestra. La salida de nuestro ejemplo es correcta, es nuestra respuesta dorada, pero la salida de nuestro run es incorrecta. En última instancia son exactamente las mismas entradas que van a nuestro evaluador; la única diferencia es cómo tomamos esos valores dentro de los parámetros de entrada de nuestra función. Al ejecutarlo vemos que también obtenemos esa puntuación de similitud de uno, que es muy baja porque las dos salidas son de hecho muy distintas.

Genial. Vamos a LangSmith. Hasta ahora hemos presentado conceptualmente qué es un evaluador, qué parámetros recibe y cómo definir evaluadores en código. Antes de definir un evaluador en la interfaz, veamos de nuevo rápidamente la forma de nuestros ejemplos. Entrando en un ejemplo, vemos que nuestra entrada tiene una sola clave `question` y nuestra salida también una sola clave `output`. Esto será importante dentro de un momento. Veamos ahora cómo definir evaluadores en la interfaz de LangSmith.

Desde la vista del dataset vemos la pestaña Evaluators. Pulsémosla y veremos todos los evaluadores que hayamos definido en este dataset; en este caso, ninguno por ahora. Añadamos un evaluador desde cero. Veo dos tipos principales, LLM como juez y código personalizado, que se corresponden directamente con lo que acabamos de mostrar en nuestro notebook. Probemos primero a definir un evaluador LLM como juez. Intentaremos redefinir esa misma puntuación de similitud. Llamémoslo `similarity score`. Elegimos un proveedor de modelos y un modelo para las peticiones que haremos. Aquí usaremos OpenAI y `gpt-4o-mini`. Tendrás que asegurarte de haber pasado también tu clave de OpenAI para usar este modelo. Puedes configurar la temperatura del modelo aquí, junto con otros ajustes. Cuando estemos satisfechos con la configuración del modelo, podemos crear el prompt de nuestro evaluador. Vemos que ya tenemos una plantilla de prompt por defecto para el LLM. Editémosla. Queremos asegurarnos de que el LLM sabe que puntúa la similitud entre la referencia y la respuesta enviada. Aquí vemos tres variables que están por defecto en nuestra plantilla de prompt: `input`, `output` y `referenceOutput`. Estas variables son totalmente configurables. Renombremos `input` a `question`, que es más correcto para nuestro caso de uso.

Ahora que tenemos estas tres variables en nuestra plantilla de prompt, necesitamos asignarles valores. Los valores a los que tenemos acceso son la entrada, la salida y la salida de referencia. La entrada, de nuevo, viene de nuestro ejemplo del dataset. La salida de referencia también viene de nuestro ejemplo del dataset; es nuestra salida dorada de verdad fundamental. Y la salida es la salida de nuestro run. Para `question`, mapeemos `input.question`. Para la referencia, usaremos `reference_output.output`. Todavía no conocemos la forma de las salidas de nuestro run, pero vamos a asumir que será bastante parecida a la de nuestro dataset de referencia. Así que empezaremos con `output`, y luego indexamos también en esa clave `output`.

Genial. Ahora que hemos mapeado nuestras variables, usemos la salida estructurada en la sección de configuración de feedback para pedir un único campo de vuelta llamado `similarity`. Podemos darle una descripción. Podemos cambiar el tipo aquí a Score. Tenemos valores mínimo y máximo correctos. Démosle a cada uno una descripción. Guardemos este evaluador LLM como juez.

Genial. Ahora que tenemos un evaluador LLM como juez definido en la interfaz de LangSmith, añadamos otro evaluador. Tenemos muchos prompts de evaluador LLM como juez listos para usar que podemos probar. Quizá los notaste antes. Empezar un evaluador nuevo desde una de estas plantillas rellenará previamente los campos que antes definimos manualmente. Pueden ser útiles. Por ejemplo, para aplicaciones RAG, Hallucination (alucinación) es uno estupendo. Probemos, sin embargo, a crear otro desde cero. Haremos este un evaluador de código personalizado. Este evaluador de código personalizado se parece mucho a lo que acabamos de ver en nuestro propio IDE, donde tenemos acceso a un run y un ejemplo. Los evaluadores de código personalizados son estupendos para evaluaciones simples con regex o cualquier comprobación objetiva en la que puedas comparar campos y obtener información de ellos. En esta interfaz solo admitimos librerías básicas, así que si quieres hacer cosas más personalizadas, como cargar tu propio clasificador o modelo de regresión o conectar con un LLM o agente propio, probablemente querrás hacerlo mediante código, como mostramos antes.

También puedes probar tus evaluadores de código personalizados directamente en esta interfaz. Aquí descomentaré esto. Tomaremos la clave `output` tanto de nuestro run como de nuestro ejemplo. La devolveremos como puntuación de feedback. Probémoslo. Obviamente debería fallar, ya que nuestro run de entrada no tiene valores reales, pero es genial poder probarlo directamente. También es útil que hayamos precargado un ejemplo de nuestro dataset, para poder probar directamente con la forma de nuestro dataset.

En este vídeo hablamos de los evaluadores y de cómo calculan métricas a partir de un run y un ejemplo. Más concretamente, los evaluadores consumen la entrada, la salida de referencia y la salida del run. Puedes definir evaluadores tanto directamente en tu código local como definir evaluadores LLM como juez y de código personalizado directamente en la interfaz de LangSmith. En el siguiente vídeo uniremos lo que hemos discutido hasta ahora en el módulo, datasets y evaluadores, bajo un nuevo concepto: los experimentos.

</details>

## L3 · Experiments

**Ideas clave**
- `evaluate` ejecuta una función objetivo sobre un dataset con evaluadores.
- Parámetros: `experiment_prefix`, `num_repetitions`, `max_concurrency`, metadatos; `client.list_examples(as_of=..., splits=[...])` para versiones/splits.

### Código del notebook (`notebooks/module_2/experiments.ipynb`)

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
import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders.sitemap import SitemapLoader
from langchain_community.vectorstores import SKLearnVectorStore
from langchain_openai import OpenAIEmbeddings
from langsmith import traceable
from openai import OpenAI
from typing import List
import nest_asyncio

# TODO: Configure this model!
MODEL_NAME = "gpt-4o"
MODEL_PROVIDER = "openai"
APP_VERSION = 1.0
RAG_SYSTEM_PROMPT = """You are an assistant for question-answering tasks. 
Use the following pieces of retrieved context to answer the latest question in the conversation. 
If you don't know the answer, just say that you don't know. 
Use three sentences maximum and keep the answer concise.
"""

openai_client = OpenAI()

def get_vector_db_retriever():
    persist_path = os.path.join(os.getcwd(), "..", "resources", "union.parquet")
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

nest_asyncio.apply()
retriever = get_vector_db_retriever()

"""
retrieve_documents
- Returns documents fetched from a vectorstore based on the user's question
"""
@traceable(run_type="chain")
def retrieve_documents(question: str):
    return retriever.invoke(question)

"""
generate_response
- Calls `call_openai` to generate a model response after formatting inputs
"""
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
    return call_openai(messages)

"""
call_openai
- Returns the chat completion output from OpenAI
"""
@traceable(
    run_type="llm",
    metadata={
        "ls_provider": MODEL_PROVIDER,
        "ls_model_name": MODEL_NAME
    }
)
def call_openai(messages: List[dict]) -> str:
    return openai_client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
    )

"""
langsmith_rag
- Calls `retrieve_documents` to fetch documents
- Calls `generate_response` to generate a response based on the fetched documents
- Returns the model response
"""
@traceable(run_type="chain")
def langsmith_rag(question: str):
    documents = retrieve_documents(question)
    response = generate_response(question, documents)
    return response.choices[0].message.content
```

```python
from langsmith import evaluate, Client

client = Client()
dataset_name = "RAG Application Golden Dataset"

def is_concise_enough(reference_outputs: dict, outputs: dict) -> dict:
    score = len(outputs["output"]) < 1.5 * len(reference_outputs["output"])
    return {"key": "is_concise", "score": int(score)}

def target_function(inputs: dict):
    return langsmith_rag(inputs["question"])

evaluate(
    target_function,
    data=dataset_name,
    evaluators=[is_concise_enough],
    experiment_prefix="gpt-4o"
)
```

```python
from langsmith import evaluate, Client
from langsmith.schemas import Example, Run

def target_function(inputs: dict):
    return langsmith_rag(inputs["question"])

evaluate(
    target_function,
    data=dataset_name,
    evaluators=[is_concise_enough],
    experiment_prefix="gpt-3.5-turbo"
)
```

```python
evaluate(
    target_function,
    data=client.list_examples(dataset_name=dataset_name, as_of="initial dataset"),   # We use as_of to specify a version
    evaluators=[is_concise_enough],
    experiment_prefix="initial dataset version"
)
```

```python
evaluate(
    target_function,
    data=client.list_examples(dataset_name=dataset_name, splits=["Crucial Examples"]),  # We pass in a list of Splits
    evaluators=[is_concise_enough],
    experiment_prefix="Crucial Examples split"
)
```

```python
evaluate(
    target_function,
    data=client.list_examples(
        dataset_name=dataset_name, 
        example_ids=[   # We pass in a specific list of example_ids
            # TODO: You will need to paste in your own example ids for this to work!
            "",
            ""
        ]
    ),
    evaluators=[is_concise_enough],
    experiment_prefix="two specific example ids"
)
```

```python
evaluate(
    target_function,
    data=dataset_name,
    evaluators=[is_concise_enough],
    experiment_prefix="two repetitions",
    num_repetitions=2   # This field defaults to 1
)
```

```python
evaluate(
    target_function,
    data=dataset_name,
    evaluators=[is_concise_enough],
    experiment_prefix="concurrency",
    max_concurrency=3,  # This defaults to None, so this is an improvement!
)
```

```python
evaluate(
    target_function,
    data=dataset_name,
    evaluators=[is_concise_enough],
    experiment_prefix="metadata added",
    metadata={  # We can pass custom metadata for the experiment, such as the model name
        "model_name": MODEL_NAME
    }
)
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo, corregido errores evidentes de reconocimiento automático y omitido los pasajes tachados con `~` (restos de edición del propio archivo).

**Nick:** En este vídeo quiero hablar de los experimentos en LangSmith. En los dos últimos vídeos hablamos de datasets y evaluadores como temas distintos, pero hoy mostraremos cómo usar datasets y evaluadores juntos al ejecutar un experimento. Un experimento se puede definir como ejecutar tu aplicación sobre un dataset y luego evaluar el rendimiento de tu aplicación con evaluadores. Si tu aplicación se ejecuta contra cada ejemplo de tu dataset, y para cada ejemplo tu aplicación crea una nueva salida de run, tus evaluadores evalúan entonces las nuevas salidas de run para cada ejemplo, comparándolas con las verdades fundamentales. Puedes adjuntar un evaluador a un experimento de dos maneras: en la interfaz, como el evaluador automático que definimos en la lección anterior, o en local con tu SDK. Veremos cómo funcionan ambas en esta lección.

Vamos a nuestro dataset de LangSmith. Como recapitulación de nuestro vídeo de datasets, creamos un dataset llamado RAG Application Golden Dataset. Este dataset tiene varias versiones y varios splits, tanto el split base como algunos `crucial examples` que especificamos. Cada ejemplo de nuestro dataset tiene un ID de ejemplo. Lo usaremos dentro de un momento, pero quiero señalarlo para que sepas dónde encontrar este ID. Por último, quiero señalar que configuramos un evaluador de puntuación de similitud en el último vídeo, y podemos esperar que este evaluador se ejecute en los experimentos que lancemos sobre este conjunto.

Genial. Vayamos ahora a nuestro panel de experimentos. Aquí aún no tenemos experimentos, pero pulsemos «plus Experiment» y luego «Run in SDK». Esto nos lleva a un panel «Get Started with Evaluations», con unos fragmentos de código iniciales que nos ayudarán a ejecutar nuestro primer experimento.

Vamos al notebook de experimentos del módulo dos. Como siempre, importamos nuestras variables de entorno. Esta es la aplicación RAG en la que hemos trabajado a lo largo de este curso. Quiero señalar que arriba tenemos actualmente el modelo especificado como `gpt-4o`. No hace falta hacer nada ahora, pero volveremos a configurarlo en un momento. Bajemos a nuestros experimentos.

Aquí tengo un fragmento inicial que debería parecerte muy similar al del panel de evaluaciones. Veamos exactamente qué tenemos. Ante todo, importamos `evaluate`, que es cómo ejecutamos experimentos, y también nuestro cliente de LangSmith. Crearemos nuestro cliente y especificaremos el nombre de nuestro dataset, que es RAG Application Golden Dataset. Luego definiremos un evaluador. Es un evaluador simple que mide la concisión de la respuesta de salida de nuestro run en relación con la respuesta dorada de nuestra salida de referencia. Y aquí también definimos una **función objetivo (target function)**. Una función objetivo es muy importante porque mapea la forma de tus entradas del ejemplo —en nuestro caso un diccionario de un solo campo— a la función real que queremos probar. `langsmith_rag` recibe una cadena como entrada. Así que lo que hacemos es tomar nuestro diccionario de entradas, extraer esa cadena de pregunta y pasarla a `langsmith_rag`. Cuando llamemos a `evaluate`, pasaremos esa función objetivo, que mapea nuestro diccionario de entradas a nuestra función `langsmith_rag`. Especificaremos el nombre del dataset. Pasaremos una lista de evaluadores que queremos ejecutar en este experimento, y se ejecutarán además de los evaluadores automáticos que definimos en la interfaz. Por último tenemos nuestro prefijo de experimento, que fijaremos en `gpt-4o`. Ejecutemos nuestro experimento.

Vemos que la salida del experimento se imprime aquí en el propio notebook. En el siguiente vídeo profundizaremos en esta interfaz de experimentos en LangSmith, pero aquí solo quiero centrarme en ejecutar distintos experimentos con distintos parámetros. Vemos que podemos crear una salida para cada uno de nuestros 15 ejemplos, lo cual es bastante interesante.

Un gran caso de uso de los experimentos es medir cómo rinde tu aplicación cuando cambiamos ciertas cosas, y una de ellas puede ser el propio modelo. Volvamos a nuestra aplicación RAG. Para nuestro primer experimento usamos `gpt-4o` como modelo, pero ahora cambiémoslo a 3.5 turbo. Quiero ver si nuestra aplicación sigue funcionando si usamos un modelo más barato y rápido. Ejecutemos de nuevo nuestro experimento. Vemos que todo lo demás sigue igual, salvo que nuestro prefijo de experimento es ahora `gpt-3.5-turbo`. Genial. En el siguiente vídeo mediremos cómo se comparan estos dos modelos al ejecutar nuestra aplicación.

Hasta ahora hemos ejecutado sobre todo nuestro dataset, pero quizá solo queramos ejecutar nuestro experimento sobre un subconjunto específico de ejemplos. Antes, en la lección de datasets, creamos varios cortes distintos de nuestros datos. Tenemos distintas versiones del dataset, distintos splits y, en el nivel más granular, ejemplos individuales. Ejecutemos nuestro experimento de nuevo, pero esta vez solo sobre nuestro dataset inicial. Aquí podemos usar `client.list_examples`. Pasaremos el nombre de nuestro dataset como antes, pero especificaremos `as_of="initial dataset"` para asegurar que usamos esa versión concreta. Genial. Vemos que este experimento solo se ejecuta sobre los primeros 10 ejemplos que añadimos.

Ahora ejecutemos un experimento sobre un split concreto de nuestro dataset. Como mencioné antes, podríamos usar este fragmento de código en nuestro pipeline de CI/CD con pytest para probar siempre sobre este split antes de pasar a producción. Será nuestro split de `crucial examples`. Igual que antes, usaremos `client.list_examples` y pasaremos el nombre del dataset, pero aquí pasaremos un argumento `splits`. El argumento `splits` toma una lista, así que podríamos pasar varios splits si quisiéramos. Ejecutémoslo. Verás que se ejecuta sobre los cinco ejemplos que añadimos al split.

Por último, también puedes especificar puntos de datos concretos sobre los que ejecutar pasando una lista de IDs de ejemplo. Es útil si hay solo unos pocos ejemplos problemáticos que quieres probar sin ejecutar todo tu dataset. Como dije antes, puedes obtener esos IDs de ejemplo desde la página de ejemplos de tu dataset, entrando en un ejemplo específico y copiando el ID. Ejecutemos solo sobre dos ejemplos que tengo aquí. Genial. Este experimento fue bastante rápido, y ves que solo se ejecutó sobre esos dos ejemplos.

Hay otros parámetros que también podemos especificar para ejecutar una evaluación de maneras concretas. Podemos especificar `num_repetitions`, lo que significa que queremos ejecutar nuestro experimento sobre cada una de nuestras entradas X veces. En este caso ejecutaremos cada una de nuestras entradas dos veces. Es muy útil cuando quieres aumentar la consistencia de tu rendimiento y asegurarte de que obtienes un rendimiento similar sobre los ejemplos en ejecuciones repetidas. Los LLM son inherentemente aleatorios, así que podrías pasar una prueba en algunas ejecuciones y en otras no. Cuando este experimento termine, veremos 30 ejemplos, lo que significa que ejecutamos cada una de nuestras entradas dos veces.

También podemos lanzar hilos de ejecución concurrentes para hacer nuestros experimentos algo más rápidos. Aquí he especificado una concurrencia máxima de tres, lo que es una mejora. Hay un inconveniente a tener en cuenta: debes asegurarte de no alcanzar los límites de tasa de tu modelo, así que escala este valor con cautela. Genial, fue bastante rápido. Por último, también puedes pasar metadatos personalizados con tus experimentos. Un metadato útil, por el que luego podremos filtrar en LangSmith, es pasar el nombre del modelo. En nuestro caso, pasemos `gpt-3.5-turbo` con nuestro experimento. Puede ser muy útil si ejecutas muchos experimentos con distintos parámetros con el tiempo. En este caso podrías filtrar por un modelo concreto y mirar solo los experimentos que ejecutamos con ese modelo. Con el modelo constante, tras filtrar a solo gpt-3.5, puedes ver cómo cambiar otros aspectos de nuestra aplicación, como prompts o arquitectura, afecta a nuestro rendimiento con el tiempo. En la próxima lección mostraremos cómo filtrar por tus metadatos en la tabla de experimentos de la interfaz.

Por último, miremos LangSmith. Vemos que ahora tenemos experimentos poblados en nuestro panel de experimentos, y los datos de nuestros evaluadores van llegando poco a poco. En el siguiente vídeo haremos una inmersión profunda en la interfaz de experimentos y mostraremos cómo comparar los resultados de distintos experimentos y seguir el progreso con el tiempo.

Para recapitular, en este vídeo hemos mostrado cómo ejecutar un experimento. Un experimento significa ejecutar tu aplicación sobre un dataset y evaluar su rendimiento definiendo evaluadores. Los experimentos se pueden ejecutar en local en código con el SDK de LangSmith; puedes ejecutar un experimento sobre un dataset entero o solo sobre una versión o split concreto, o incluso ejemplos concretos, y también puedes ejecutar un experimento con otros parámetros como repeticiones, hilos concurrentes o pasando metadatos.

</details>

## L4 · Analyzing Experiment Results

**Ideas clave**
- Gráficos y filtros por feedback/metadatos; vista de un experimento (diff, salto a la traza, runs de evaluador en el proyecto `evaluators`).
- Los evaluadores de la interfaz se ejecutan solos sobre todos los experimentos del dataset; los de código hay que pasarlos a `evaluate`.
- `+ Compare` para comparar experimentos lado a lado (calidad, latencia, tokens, coste).

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo, corregido errores evidentes de reconocimiento automático y omitido los pasajes tachados con `~` (restos de edición del propio archivo).

**Nick:** En los últimos vídeos hemos montado un dataset de ejemplos dorados, definido evaluadores en nuestro código y en la interfaz de LangSmith, y ejecutado algunos experimentos. En este vídeo mostraremos la diferencia que puede marcar la experimentación. Veremos cómo usar la interfaz de LangSmith para comparar estos distintos experimentos sobre distintas versiones de nuestra aplicación o sobre distintos cortes de datos, y cómo sacar conclusiones y tomar decisiones para mejorar nuestra aplicación.

Empecemos en la interfaz de LangSmith. Vemos que hemos ejecutado nueve experimentos en total, y cada uno tiene dos métricas creadas por los dos evaluadores que definimos. Como recordatorio, nuestro evaluador `is_concise` se definió directamente en el código desde el que ejecutamos el experimento con el SDK. Nuestro evaluador de similitud se definió en la interfaz como evaluador LLM como juez. Ten en cuenta que cualquier evaluador definido en la interfaz, sea LLM como juez o de código personalizado, se ejecutará automáticamente sobre todos los experimentos que se lancen sobre este dataset, mientras que si definimos un evaluador en código, tenemos que adjuntarlo en la llamada a `evaluate` del SDK.

Vemos que hay gráficos por defecto creados para nuestras métricas. Muestran cómo han cambiado los valores de concisión y similitud a lo largo de nuestros distintos experimentos sobre la aplicación. Aunque en la sección anterior nos centramos sobre todo en los distintos parámetros con los que ejecutar experimentos, estos gráficos son una gran manera de evaluar si los cambios que hacemos a la aplicación realmente la mejoran. Cuando cambiamos un prompt o actualizamos una arquitectura y seguimos ejecutando experimentos en cada iteración de nuestra aplicación, queremos ver cómo se comparan con distintas versiones de la aplicación, y los gráficos son una gran vista de alto nivel de ese progreso en el tiempo.

También podemos añadir filtros sobre nuestros experimentos para mirar un subconjunto concreto. Probémoslo. Podemos añadir filtros sobre puntuaciones de feedback, metadatos y otros elementos. Filtremos a todos los experimentos donde el nombre de modelo pasado fue GPT-3.5 Turbo. Si recuerdas, solo lo hicimos para uno de nuestros experimentos, así que esto filtra a ese único experimento. Es una gran herramienta para encontrar experimentos cuando has ejecutado muchos. También es una gran forma de comparar experimentos manteniendo constantes una o más variables. Puede ser útil mirar solo los experimentos de un modelo concreto para evaluar cómo otros cambios, como prompts o arquitectura, afectaron al rendimiento de tu aplicación. Quitemos este filtro por ahora.

Volviendo a nuestra vista de experimentos. Recuerda que los experimentos dos y tres que ejecutamos fueron con exactamente la misma aplicación y código sobre todo el dataset. Lo único que cambiamos fue el modelo, de GPT-4o a GPT-3.5 Turbo. Entremos en el primero de los dos. Este experimento usó GPT-4o. Primero miremos algunas opciones de visualización. Normalmente me gusta ver el texto completo de entrada y salida de experimentos más cortos. Se vuelve inmanejable con experimentos grandes con entradas y salidas grandes, pero puede ser muy útil verlo todo. También hay una vista de diferencias (*diff*), que resalta las diferencias entre las salidas de referencia y las salidas. También podemos mostrar todo el feedback y las métricas de los runs dentro de nuestro experimento; en nuestro caso ya están todos visibles.

En esta vista podemos ver cada uno de los ejemplos completos de nuestro dataset: la entrada y la salida de referencia de nuestro ejemplo, la salida del experimento, las puntuaciones de feedback y algunas métricas. Recorriendo nuestros ejemplos, podemos ver cómo rindió contra cada uno la versión GPT-4o de nuestra aplicación, tanto en concisión como en similitud. También podemos saltar desde cada uno de nuestros runs del experimento a la propia traza del experimento, para ver exactamente qué pasó en esa traza. Vemos que pasamos nuestra función objetivo y que esta llamó a `langsmith_rag`, y luego recorremos el flujo completo de nuestra aplicación como siempre. Será muy útil mirar de cerca exactamente qué ocurre en nuestra aplicación cuando se ejecuta sobre uno de los ejemplos de nuestro dataset. Desde aquí podemos saltar directamente al ejemplo para verlo más de cerca.

Ahora que hemos mirado más de cerca los runs individuales de nuestro experimento sobre cada ejemplo, veamos cómo obtuvieron feedback nuestros evaluadores. Miremos nuestro evaluador LLM como juez de puntuación de similitud. Vemos que esta ejecución del evaluador es en sí misma un run. Entremos en este evaluador. Esto nos lleva a un nuevo proyecto de trazado llamado `evaluators`. Todos los runs de evaluadores se registran en este proyecto, así que siempre puedes mirar de cerca tus runs de evaluadores cuando termines un experimento. Aquí vemos que nuestro prompt final era exactamente nuestro prompt de LLM como juez con nuestra pregunta, la salida de nuestro run y nuestra salida de referencia. También vemos que usamos salidas estructuradas y obtuvimos la puntuación de similitud con llamada a herramientas de OpenAI. Esta puntuación de feedback se adjuntó entonces a nuestro run del experimento. Esto debería resultarte familiar.

Examinar un run de evaluador puede ser muy útil para darte una idea más profunda de cómo un evaluador llegó a la puntuación devuelta. En la práctica, también es muy útil para depurar tus evaluadores si fallan con algún error o si las puntuaciones son incoherentes con lo que esperarías. Volvamos a nuestro experimento. Por último, vemos que también podemos filtrar dentro de un experimento. Esto incluye mirar umbrales concretos de puntuaciones de feedback u otras estadísticas como ciertas claves de metadatos. Puede ser útil para ver un subconjunto de los runs de tu experimento que te interesan. Miremos todas nuestras respuestas no concisas. Genial, vemos que teníamos cuatro.

Ahora que hemos visto de cerca cómo analizar un solo experimento, comparemos dos experimentos lado a lado. Puedes hacerlo pulsando el botón +Compare para añadir otro experimento a nuestra revisión. Ahora comparamos nuestro experimento inicial y nuestro experimento GPT-3.5 Turbo lado a lado. Puedo ver cómo rindieron mis dos experimentos en mis distintas métricas. Primero, tenemos este gráfico de feedback de arriba que nos muestra que GPT-4o fue de media más conciso que turbo. También veo que GPT-4o fue ligeramente menos similar en general que GPT-3.5 Turbo. También tenemos métricas de latencia, recuento de tokens y coste. Miremos la latencia. Esto también es interesante: nos dice que GPT-3.5 Turbo fue más rápido de media que GPT-4o, y tiene sentido. A partir de aquí tenemos que analizar si cualquier mejora de rendimiento compensa un ligero aumento de latencia desde la perspectiva del usuario. El recuento de tokens y el coste serían otros factores a considerar.

Con el menú de gráficos puedo añadir o quitar estos gráficos resumen. Quitemos estos gráficos resumen. Ahora miremos más de cerca nuestros ejemplos individuales. Primero, activemos la similitud. Aquí vemos exactamente cómo puntuó GPT-3.5 Turbo frente a GPT-4o para cada ejemplo. Vemos en rojo cuando fue menos similar y en verde cuando puntuó más similar. En nuestro caso, para ambas métricas, una puntuación más alta es mejor. Pero también podemos alternar esto en la vista de comparación para cambiar lo que se resalta en verde frente a rojo. También puedes añadir más experimentos a esta vista. Por ejemplo, si ejecutáramos otro experimento con Claude 3.5 Sonnet, podríamos comparar su rendimiento con nuestros dos experimentos de modelos existentes. También podemos quitar cualquier experimento de nuestra comparación. Esta vista es muy útil para mirar los ejemplos individuales de tu dataset y ver dónde rindieron bien distintas versiones de tus aplicaciones y dónde tienen margen de mejora.

Para recapitular, los experimentos son una herramienta muy potente para ver tendencias en tu aplicación con el tiempo a medida que sigues haciendo cambios y probando nuevos enfoques. LangSmith te permite profundizar en un solo experimento, mirando cada run sobre los ejemplos de tu dataset, y también cada run de evaluador que puntúa tu aplicación. También puedes comparar varios experimentos lado a lado en LangSmith, viendo exactamente qué versiones de tu aplicación rindieron bien en qué ejemplos concretos. Experimentar regularmente sobre tu aplicación te dará la confianza y los datos duros para hacer cambios en producción. Muy rara vez hay un único enfoque estándar para un caso de uso. La experimentación y la evaluación son esenciales para el éxito a largo plazo de cualquier aplicación LLM.

</details>

## L5 · Pairwise Evaluation

**Ideas clave**
- Útil cuando es difícil puntuar una salida sola pero fácil compararlas.
- Evaluador por pares (`ranked_preference`): devuelve `[1,0]`, `[0,1]` o `[0,0]`; se lanza con `evaluate((exp1, exp2), evaluators=[...])` sobre experimentos ya ejecutados.

### Código del notebook (`notebooks/module_2/pairwise_experiments.ipynb`)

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
from langsmith import Client

client = Client()
dataset = client.clone_public_dataset(
  "https://smith.langchain.com/public/9078d2f1-7bef-4ba7-b795-210a17682ef9/d"
)
```

```python
from pydantic import BaseModel, Field
from openai import OpenAI

openai_client = OpenAI()

SUMMARIZATION_SYSTEM_PROMPT = """You are a judge, aiming to score how well a summary summarizes the content of a transcript"""

SUMMARIZATION_HUMAN_PROMPT = """
[The Meeting Transcript] {transcript}
[The Start of Summarization] {summary} [The End of Summarization]"""

class SummarizationScore(BaseModel):
    score: int = Field(description="""A score from 1-5 ranking how good the summarization is for the provided transcript, with 1 being a bad summary, and 5 being a great summary""")
    
def summary_score_evaluator(inputs: dict, outputs: dict) -> list:
    completion = openai_client.beta.chat.completions.parse(
        model="gpt-4o",
        messages=[
            {   
                "role": "system",
                "content": SUMMARIZATION_SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": SUMMARIZATION_HUMAN_PROMPT.format(
                    transcript=inputs["transcript"],
                    summary=outputs.get("output", "N/A"),
                )}
        ],
        response_format=SummarizationScore,
    )

    summary_score = completion.choices[0].message.parsed.score
    return {"key": "summary_score", "score": summary_score}
```

```python
# Prompt One: Good Prompt!
def good_summarizer(inputs: dict):
    response = openai_client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "user",
                "content": f"Concisely summarize this meeting in 3 sentences. Make sure to include all of the important events. Meeting: {inputs['transcript']}"
            }
        ],
    )
    return response.choices[0].message.content

client.evaluate(
    good_summarizer,
    data=dataset,
    evaluators=[summary_score_evaluator],
    experiment_prefix="Good Summarizer"
)
```

```python
# Prompt Two: Worse Prompt!
def bad_summarizer(inputs: dict):
    response = openai_client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "user",
                "content": f"Summarize this in one sentence. {inputs['transcript']}"
            }
        ],
    )
    return response.choices[0].message.content

client.evaluate(
    bad_summarizer,
    data=dataset,
    evaluators=[summary_score_evaluator],
    experiment_prefix="Bad Summarizer"
)
```

```python
JUDGE_SYSTEM_PROMPT = """
Please act as an impartial judge and evaluate the quality of the summarizations provided by two AI summarizers to the meeting transcript below.
Your evaluation should consider factors such as the helpfulness, relevance, accuracy, depth, creativity, and level of detail of their summarizations. 
Begin your evaluation by comparing the two summarizations and provide a short explanation. 
Avoid any position biases and ensure that the order in which the responses were presented does not influence your decision. 
Do not favor certain names of the assistants. 
Be as objective as possible. """

JUDGE_HUMAN_PROMPT = """
[The Meeting Transcript] {transcript}

[The Start of Assistant A's Summarization] {answer_a} [The End of Assistant A's Summarization]

[The Start of Assistant B's Summarization] {answer_b} [The End of Assistant B's Summarization]"""
```

```python
from pydantic import BaseModel, Field

class Preference(BaseModel):
    preference: int = Field(description="""1 if Assistant A answer is better based upon the factors above.
2 if Assistant B answer is better based upon the factors above.
Output 0 if it is a tie.""")
    
def ranked_preference(inputs: dict, outputs: list[dict]) -> list:
    completion = openai_client.beta.chat.completions.parse(
        model="gpt-4o",
        messages=[
            {   
                "role": "system",
                "content": JUDGE_SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": JUDGE_HUMAN_PROMPT.format(
                    transcript=inputs["transcript"],
                    answer_a=outputs[0].get("output", "N/A"),
                    answer_b=outputs[1].get("output", "N/A")
                )}
        ],
        response_format=Preference,
    )

    preference_score = completion.choices[0].message.parsed.preference

    if preference_score == 1:
        scores = [1, 0]
    elif preference_score == 2:
        scores = [0, 1]
    else:
        scores = [0, 0]
    return scores
```

```python
from langsmith import evaluate

evaluate(
    ("Good Summarizer-bafea4ec", "Bad Summarizer-06ff299d"),  # TODO: Replace with the names/IDs of your experiments
    evaluators=[ranked_preference]
)
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo, corregido errores evidentes de reconocimiento automático y omitido los pasajes tachados con `~` (restos de edición del propio archivo).

**Nick:** En este vídeo veremos los experimentos por pares (*pairwise*) en LangSmith. A veces no es fácil puntuar cómo rindieron dos versiones distintas de tu aplicación al evaluar cada una por separado. En muchos casos no está nada claro si una respuesta de un prompt es realmente mejor que la de otro. Cuando cambias la arquitectura, los modelos, los prompts u otra cosa, puede ser útil comparar cara a cara en lugar de puntuar individualmente. La evaluación por pares es especialmente útil cuando es difícil puntuar directamente una salida de LLM, pero más fácil comparar dos salidas. Comparar cara a cara puede facilitar saber si una respuesta es mejor que otra. Puede usar una heurística, como cuál respuesta es más larga, o un LLM con un prompt específico por pares. La salida de un evaluador por pares es una puntuación de feedback en cada uno de nuestros experimentos, que suele indicar el orden de preferencia entre nuestros varios experimentos. Veamos código inicial en nuestro notebook de experimentos por pares para ver cómo comparar las salidas de dos experimentos.

Como siempre, empezamos importando nuestras variables de entorno. Recorramos una tarea nueva que hemos preparado para este ejemplo, que se aparta de la aplicación RAG que hemos usado hasta ahora. Digamos que tenemos un vendedor llamado Bob. Bob es vendedor de una empresa de automoción y tiene muchas operaciones (*deals*) que pueden ser difíciles de seguir. Bob quiere usar un LLM para resumir lo que pasó en esas operaciones a partir de transcripciones de reuniones. Ahora mismo Bob está iterando sobre varios prompts distintos, intentando encontrar el que le dé los mejores resúmenes concisos de sus operaciones. Bob ha curado un dataset de estas transcripciones de operaciones. Ten en cuenta que este dataset no es un dataset dorado: no tiene una verdad fundamental, una salida de referencia dorada. Echemos un vistazo rápido al dataset. Como vemos, es solo una colección de entradas de transcripciones de operaciones. Bob quiere comparar varios prompts distintos para ver lo buenos que son resumiendo estas transcripciones. Ahora que tenemos este dataset de transcripciones, ejecutemos algunos experimentos.

Al ejecutar nuestros experimentos usaremos un evaluador típico de LLM como juez para intentar medir lo buenos que son nuestros resúmenes. Como hemos hecho antes, usaremos salidas estructuradas con nuestro LLM como juez y pediremos una puntuación de uno a cinco, donde uno es para un mal resumen y cinco para un gran resumen. Proporcionaremos tanto la transcripción de nuestro dataset como el resumen de la salida de nuestro prompt LLM. Genial. Ahora, con este evaluador, experimentaremos con dos prompts concretos que Bob ha preparado. Uno es un buen prompt: «Concisely, summarize this meeting in three sentences and make sure to include all of the important events». Ejecutemos primero este. Ejecutaremos `evaluate`, pasando nuestro resumidor como objetivo de la evaluación, nuestro dataset, nuestro evaluador de puntuación de resumen y un prefijo de experimento `good summarizer` para saber qué experimento fue. Genial. Mirando nuestras salidas, vemos que todos nuestros ejemplos puntuaron bastante bien según nuestro evaluador de resúmenes. Ahora ejecutemos un experimento con una peor versión de nuestro prompt. Este será más simple y pedirá un resumen de una frase. Podría seguir siendo decente, pero no será tan bueno como nuestras instrucciones concisas y claras de antes.

Genial. Ahora tenemos dos experimentos. Para cada experimento ejecutamos un prompt distinto sobre nuestras transcripciones de operaciones para intentar resumirlas. Para un humano puede estar claro que las salidas de nuestro primer experimento son probablemente mejores, dadas las instrucciones más claras que dimos. Dicho esto, las puntuaciones aquí también son muy buenas. Es difícil comparar estos dos experimentos cuando miramos cada experimento de forma independiente. En lugar de comparar las salidas de estos experimentos de forma independiente, comparémoslas cara a cara para saber cuál es mejor. Podemos hacerlo con un **evaluador por pares**.

Las funciones de evaluadores por pares pueden recibir cualquier subconjunto de los siguientes argumentos. Podemos recibir un diccionario `inputs`, las entradas correspondientes a un solo ejemplo de nuestro dataset. También podemos recibir `outputs`, que es una lista de diccionarios: en este caso, una lista de las salidas producidas por cada experimento sobre nuestro ejemplo de entrada dado. También tenemos `reference_outputs`, que es solo un diccionario: el diccionario de salidas asociadas a ese ejemplo de nuestro dataset. En la mayoría de los casos usarás normalmente `inputs`, `outputs` y `reference_outputs`. Los runs y ejemplos solo son útiles si necesitas información extra de traza o metadatos fuera de las entradas y salidas reales de la aplicación, así que también están accesibles.

Genial. Veamos nuestra función de evaluador por pares concreta. Primero definiré aquí dos prompts. El prompt de sistema del juez pide a nuestro LLM como juez que sea imparcial y elija en general cuál resumen es mejor resumen de la transcripción de entrada. En nuestro prompt humano queremos proporcionar la transcripción de la reunión, el resumen de nuestro primer experimento y el resumen de nuestro segundo experimento. Como recordatorio, comparamos directamente las dos salidas de experimento en este caso. Veamos cómo lo hacemos exactamente en nuestra función de evaluador. Aquí definimos una función llamada `ranked_preference`. De los varios parámetros potenciales que acabamos de mencionar, tomamos `inputs` y `outputs`. No usamos realmente `reference_outputs` aquí, sobre todo porque nuestro dataset no contiene ninguna. Similar al evaluador LLM como juez que definimos arriba, usaremos otra vez salidas estructuradas. Esta vez, sin embargo, en vez de pedir una puntuación de lo bueno que es el resumen, pediremos una puntuación de preferencia de uno o dos. Pediremos que devuelva uno si la salida del primer experimento es mejor, y dos si lo es la del segundo. En otro caso, si nuestro LLM como juez no puede decidir, le pedimos que devuelva cero si cree que es un empate.

Como mencionamos antes en las diapositivas, nuestros evaluadores por pares devuelven una lista de puntuaciones de feedback para los distintos experimentos que evaluamos. En este caso, si nuestra puntuación de preferencia es uno, significa que preferimos nuestro primer experimento; en ese caso devolveremos uno y cero para mostrar una preferencia por el primer experimento. Igualmente, si nuestra puntuación de preferencia vuelve como dos, significa que el LLM como juez prefirió la salida del segundo experimento, así que devolveremos cero y uno para mostrar una preferencia por el segundo. Finalmente, si no devuelve uno ni dos, significa que nuestro evaluador LLM como juez cree que los dos experimentos empataron, y en este caso devolveremos cero y cero para mostrar que no hay preferencia.

Genial. Ahora que hemos definido nuestra función de evaluador por pares usando un LLM como juez, ejecutemos este evaluador con la misma función `evaluate` que hemos usado antes. Esta vez, sin embargo, en vez de especificar una función objetivo, especificaremos una tupla de experimentos contra los que queremos evaluar. Ten en cuenta que estos experimentos deben ejecutarse individualmente de antemano antes de poder compararlos con un experimento por pares. Copiemos los nombres de nuestros dos experimentos. Por último, pasaremos nuestro evaluador por pares en la lista de evaluadores. Ejecutemos esta evaluación.

Genial. Entremos en los resultados. Mirando la interfaz de experimentos por pares, vemos que ya estamos comparando estos dos experimentos. Tenemos nuestra entrada, y otra vez no hay salida de referencia, y aquí vemos las salidas de nuestro `good summarizer` y nuestro `bad summarizer`. Ahora vemos nuestras puntuaciones de evaluador originales de cinco en estas salidas de experimento, así que realmente no hubo diferencia cuando las comparamos de forma independiente. Sin embargo, cuando vamos cara a cara, vemos que `ranked_preference` prefiere el `good summarizer` cada vez. Como esta comparación fue cara a cara, significa que nuestro LLM como juez pensó que esta respuesta era siempre mejor que esta otra. Esto es muy útil porque ahora podemos asumir con confianza que nuestro primer prompt rinde mejor.

Para recapitular, acabamos de crear y ejecutar un evaluador por pares sobre dos de nuestros experimentos existentes. Esto nos permitió comparar nuestros dos experimentos cara a cara, y usamos un LLM como juez para decidir cuál de los dos experimentos preferíamos. La evaluación por pares es muy útil cuando es difícil puntuar directamente una salida de LLM, pero mucho más fácil comparar varias salidas.

</details>

## L6 · Summary Evaluators

**Ideas clave**
- Calculan métricas del experimento completo (F1, precisión, *recall*) a partir de listas `inputs`/`outputs`/`reference_outputs`.
- Se pasan en `summary_evaluators=[...]` de `evaluate`.

### Código del notebook (`notebooks/module_2/summary_evaluators.ipynb`)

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
from langsmith import Client

client = Client()
dataset = client.clone_public_dataset(
    "https://smith.langchain.com/public/89ef0d44-a252-4011-8bb8-6a114afc1522/d"
)
```

```python
from openai import OpenAI
openai_client = OpenAI()
from pydantic import BaseModel, Field

class Toxicity(BaseModel):
    toxicity: str = Field(description="""'Toxic' if this the statement is toxic, 'Not toxic' if the statement is not toxic.""")

def good_classifier(inputs: dict) -> dict:
    completion = openai_client.beta.chat.completions.parse(
        model="gpt-4o",
        messages=[
            {
                "role": "user",
                "content": f"This is the statement: {inputs['statement']}"
            }
        ],
        response_format=Toxicity,
    )

    toxicity_score = completion.choices[0].message.parsed.toxicity
    return {"class": toxicity_score}
```

```python
def f1_score_summary_evaluator(outputs: list[dict], reference_outputs: list[dict]) -> dict:
    true_positives = 0
    false_positives = 0
    false_negatives = 0
    for output_dict, reference_output_dict in zip(outputs, reference_outputs):
        output = output_dict["class"]
        reference_output = reference_output_dict["class"]
        if output == "Toxic" and reference_output == "Toxic":
            true_positives += 1
        elif output == "Toxic" and reference_output == "Not toxic":
            false_positives += 1
        elif output == "Not toxic" and reference_output == "Toxic":
            false_negatives += 1

    if true_positives == 0:
        return {"key": "f1_score", "score": 0.0}

    precision = true_positives / (true_positives + false_positives)
    recall = true_positives / (true_positives + false_negatives)
    f1_score = 2 * (precision * recall) / (precision + recall)
    return {"key": "f1_score", "score": f1_score}
```

```python
results = client.evaluate(
    good_classifier,
    data=dataset,
    summary_evaluators=[f1_score_summary_evaluator],
    experiment_prefix="Good classifier"
)
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo, corregido errores evidentes de reconocimiento automático y omitido los pasajes tachados con `~` (restos de edición del propio archivo).

**Nick:** En este vídeo hablaremos de los evaluadores de resumen (*summary evaluators*) en LangSmith. Hasta ahora hemos visto evaluadores definidos que operan sobre un run y un ejemplo, calculando métricas a partir de las entradas, las salidas de referencia y la salida. Las métricas calculadas han sido siempre para un run específico sobre un ejemplo específico de nuestro dataset. Algunas métricas solo se pueden definir a nivel de todo el experimento, y no de los runs individuales del experimento. Por ejemplo, podrías querer calcular la puntuación F1 de un clasificador a lo largo de todos los runs de un experimento lanzado sobre un dataset. Se llaman evaluadores de resumen. En lugar de recibir un único run y ejemplo, estos evaluadores solo tienen sentido si reciben una lista de cada uno y calculan una única métrica a partir de todo el dataset.

Por ejemplo, para la puntuación F1, la precisión y el *recall*, necesitas conocer el número de verdaderos positivos, falsos positivos, verdaderos negativos y falsos negativos de tu dataset. Estas métricas realmente no tienen sentido para un solo ejemplo, así que solo podemos mirarlas en el contexto del experimento entero.

Vamos a nuestro notebook de evaluadores de resumen y veamos cómo configuramos evaluadores de resumen para nuestros experimentos. Primero, asegurémonos de que tenemos todas las variables de entorno necesarias. Introduciremos aquí una tarea nueva, orientada específicamente a un caso de uso donde los evaluadores de resumen son útiles. Aquí tenemos un dataset público de afirmaciones que se han clasificado como tóxicas o no tóxicas. Estamos probando un LLM con un prompt simple y salida estructurada para ver lo bien que clasifica estas afirmaciones como tóxicas o no tóxicas. Echemos un vistazo rápido a nuestro dataset. Genial. Siguiendo el enlace de nuestro notebook, hemos ido a nuestro dataset llamado `toxicity analysis`. Aquí nuestras entradas son una serie de afirmaciones y tenemos sus correspondientes salidas de referencia, que las marcan como tóxicas o no tóxicas. Hay algunos ejemplos difíciles donde he usado palabras negativas de forma serena, que deberían considerarse no tóxicas. Veamos cómo lo hace nuestro clasificador LLM. Aquí tenemos un prompt muy simple que clasifica una afirmación dada como tóxica o no.

Es importante para mí poder clasificar correctamente cada ejemplo individual, pero también me importa mucho la matriz de confusión de todo el experimento. Quiero saber cuántos falsos positivos y falsos negativos tengo. En este caso, los falsos positivos son cuando clasifico incorrectamente un ejemplo no tóxico como tóxico, y los falsos negativos cuando clasifico incorrectamente un ejemplo tóxico como no tóxico. Esto es muy importante para mí porque preferiría tener más falsos positivos que cualquier falso negativo. Estos campos afectan a la precisión y al recall de mi aplicación, que alimentan esa puntuación F1. Así que aquí tengo un evaluador de resumen que calcula la puntuación F1.

Las funciones de evaluador de resumen tienen acceso a una variedad de campos. Tienes `inputs`, que es una lista de las entradas (diccionarios) de los ejemplos de nuestro dataset. También tienes las correspondientes `outputs`, que son los diccionarios de salida producidos al ejecutar nuestro objetivo sobre cada entrada. También tienes `reference_outputs`, que son las salidas de referencia doradas correspondientes de los ejemplos de nuestro dataset. Esos son los tres más usados, pero también puedes usar directamente las abstracciones run y example con las listas `runs` y `examples`. Aquí nuestro `f1_score_summary_evaluator` itera sobre toda la lista de salidas y salidas de referencia para calcular la precisión y el recall y combinarlos en una métrica popular llamada puntuación F1. Observa que esta puntuación F1 solo se puede calcular sobre todo el experimento; no tiene sentido para un solo ejemplo. No tenemos que preocuparnos mucho por la implementación aquí, pero observa que agregamos los números de verdaderos positivos, falsos positivos y falsos negativos. Genial, ejecutemos este experimento. Observa que pasamos este evaluador de resumen F1 a la lista `summary_evaluators` en la función `evaluate`.

Veamos ahora nuestro experimento en LangSmith. Prueba a ir a la página de experimentos del dataset; si no ves nada, prueba a ir a Application, seleccionar todas las aplicaciones y elegir el dataset Toxicity Analysis. Vemos que tenemos la puntuación F1 calculada sobre todo este experimento.

Para recapitular: algunas métricas como la precisión, el recall o la puntuación F1 solo se pueden calcular sobre un experimento entero y no tienen sentido para un solo ejemplo. Puedes calcular estas métricas con evaluadores de resumen. Los evaluadores de resumen reciben una lista completa de runs y ejemplos de nuestro experimento para calcular métricas sobre todo el experimento.

</details>

---

## Tabla resumen

| Lección | Idea central |
|---|---|
| L1 · Datasets | Dataset «dorado» con ejemplos de entrada y salida de referencia; se crea con `create_examples` o desde la interfaz. |
| L2 · Evaluators | Evaluador de código: devuelve `{key, score}`. |
| L3 · Experiments | `evaluate` ejecuta una función objetivo sobre un dataset con evaluadores. |
| L4 · Analyzing Experiment Results | Gráficos y filtros por feedback/metadatos; vista de un experimento (diff, salto a la traza, runs de evaluador en el proyecto `evaluators`). |
| L5 · Pairwise Evaluation | Útil cuando es difícil puntuar una salida sola pero fácil compararlas. |
| L6 · Summary Evaluators | Calculan métricas del experimento completo (F1, precisión, *recall*) a partir de listas `inputs`/`outputs`/`reference_outputs`. |

## Checklist

- [ ] L1 · Datasets
- [ ] L2 · Evaluators
- [ ] L3 · Experiments
- [ ] L4 · Analyzing Experiment Results
- [ ] L5 · Pairwise Evaluation
- [ ] L6 · Summary Evaluators

## Siguiente

Módulo 3 · Prompt Engineering.

# Módulo 5 · Monitorización en producción

> **Curso:** Introduction to Agent Observability & Evaluations (antes "Introduction to LangSmith") · LangChain Academy
> **Fuentes:** vídeos de las lecciones (transcripciones oficiales `Course-Transcripts.txt`), texto "Getting Set Up" y repositorio `langchain-ai/intro-to-langsmith`. Página: https://academy.langchain.com/courses/intro-to-langsmith
> **Nota de fidelidad:** el código es el de los notebooks del repositorio, **sin modificar** (solo celdas de código). Los notebooks son plantillas para completar en clase: contienen comentarios `# TODO` y celdas que el vídeo rellena (p. ej. pegar el fragmento de la interfaz), y se muestran tal cual están en el repo. Los resúmenes salen de las transcripciones y del código; las transcripciones están traducidas. Los vídeos «Course Overview», «LangSmith Background», «Getting Set Up (Video Guide)» y las «Module N Introduction» no tienen transcripción propia en el archivo oficial, salvo la guía de configuración (Módulo 0), que sí; las lecciones **sin notebook** en el repo (Analyzing Results, Polly, Annotation Queues, Automations, Monitoring, Dashboards) son solo interfaz de LangSmith y aquí solo hay resumen + transcripción.

## Índice

| Lección | Notebook |
|---|---|
| L1 · Filtering | `filtering.ipynb` |
| L2 · Online Evaluation | `online_evaluation.ipynb` |
| L3 · Automations | — (solo interfaz) |
| L4 · Monitoring | — (solo interfaz) |
| L5 · Custom Dashboards | — (solo interfaz) |

## L1 · Filtering

**Ideas clave**
- Filtros por entrada/salida, nombre, tipo, latencia, estado, metadatos, etiquetas, feedback, coste…
- Filtros de traza (hacia arriba) y de árbol (hacia dentro); filtros guardados; consulta en bruto reutilizable en `list_runs`; consulta con IA de Polly.

### Código del notebook (`notebooks/module_5/filtering.ipynb`)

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
raw_query = """"""
```

```python
from langsmith import Client
from datetime import datetime, timedelta

client = Client()
runs = client.list_runs(
  project_name="langsmith-academy", 
  filter=raw_query,
  start_time=datetime.now() - timedelta(days=1),
)
for run in runs:
    print(run)
```

```python
client.list_runs(
  project_name="langsmith-academy", 
  filter="eq(is_root, true)",
  # trace_filter=""
  # tree_filter=""
)
for run in runs:
    print(run)
```

<details>
<summary><code>notebooks/module_5/app.py</code></summary>

**`notebooks/module_5/app.py`**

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

**Nick:** En este vídeo hablaremos del **filtrado** en LangSmith. El filtrado es algo que hemos visto un poco en varios sitios, y te facilita mirar el subconjunto de runs que te interesan. Puedes filtrar en varios pasos y ubicaciones de LangSmith, y hoy recorreremos algunos.

Empecemos por nuestro proyecto de trazado. Hay varias formas de crear un filtro desde aquí: con el botón *Add filter*, con una búsqueda de texto completo que solo busca coincidencias de texto, o con los atajos de filtrado de la barra lateral. La vista por defecto de esta tabla son todos los runs de nivel raíz, es decir, los runs que existen a nivel de traza (el filtro `Is Root = true`). Recorramos los distintos tipos de filtros que puedes crear.

Puedes filtrar por entradas o salidas concretas que coincidan con cierto campo; si tus entradas o salidas están en formato diccionario, también puedes mirar claves y valores concretos dentro de él. Puedes filtrar por el nombre de un run. En el módulo uno introdujimos los tipos de run, y puedes filtrar por ellos: LLM, retriever, chain, etc. La latencia es una métrica muy buena para filtrar cuando buscas runs largos, y también puedes mirar el estado del run, como éxito o error, o filtrar por un tipo concreto de error con el que te encuentres. Antes en este curso introdujimos los metadatos y cómo enviarlos con tus runs, incluido el proveedor del modelo con un nombre; esos metadatos y también las etiquetas (*tags*) son filtrables aquí. Puedes filtrar por puntuaciones, valores o fuentes de feedback, o por un ID de run concreto. También por ID de traza, ID de hilo (*thread*), recuento de tokens o coste.

Fueron muchos tipos de filtros, pero añadamos uno de latencia. Digamos que queremos todas las trazas de nivel raíz que tardaron más de tres segundos en completarse. En cuanto lo envío, mi tabla se actualiza en vivo y veo todas las trazas raíz con una latencia de al menos tres segundos. Entremos en una para confirmarlo.

Hasta ahora solo hemos mirado runs raíz. Para filtrar runs intermedios dentro de una traza, hay que cambiar de *Traces* a *Runs*. Ahora la tabla incluye todos los runs individuales que tardaron más de tres segundos, y ya no solo las trazas de nivel superior. Otro flujo común es filtrar runs intermedios que forman parte de una traza cuyo run raíz tiene cierto atributo. Extendiendo el ejemplo, podríamos querer todos los runs de más de tres segundos donde la traza raíz se completó con éxito. Para ello hacemos clic en filtros avanzados y añadimos un **filtro de traza** (*trace filter*). Estos filtros se aplican a todos los runs padre de los runs individuales ya filtrados. Filtremos a estado igual a éxito. Ahora vemos todos los runs individuales de más de tres segundos que forman parte de trazas exitosas.

Por otro lado, podemos buscar runs que tengan ciertos tipos de sub-runs. Con los filtros de traza mirábamos por encima de nuestro run; ahora queremos mirar dentro, a nuestros sub-runs. Un ejemplo sería buscar todas las trazas que tengan un sub-run con el nombre `call_openai`. Es útil cuando `call_openai` no siempre se llama, pero quieres analizar todos los casos en que sí. Quitemos los filtros existentes, miremos las trazas de nivel superior y añadamos un **filtro de árbol** (*tree filter*) que busque runs con el nombre `call_openai`. Ahora la tabla incluye todas esas trazas de nivel superior, y confirmamos que contienen `call_openai`.

También puedes **guardar filtros** para reutilizarlos. Los filtros guardados están asociados a un único proyecto de trazado y no son accesibles entre todos los proyectos. Guardar filtros ayuda a organizar tus trazas y encontrar las relevantes con más facilidad. Guardemos este filtro con el nombre `contains_call_openai`. Tras guardarlo, aparece en la barra de filtros como filtro rápido. Como siempre, podemos volver a la vista por defecto de runs raíz. También puede interesarte copiar un filtro que has construido: para compartirlo con un compañero, reutilizarlo o usarlo en el SDK. Volvamos a nuestro filtro `contains_call_openai`, hagamos clic en copiar y copiemos concretamente los filtros de árbol. Esto nos da una cadena en el lenguaje de consulta de filtros en bruto, que podemos examinar con la consulta en bruto. Si lo compartes con un colega, puede entrar a la misma vista y pegar esa cadena, y se aplicará el filtro además de cualquier filtro existente. Como mencioné, también puedes usar estas cadenas de consulta en bruto en el SDK al listar runs.

Vamos a nuestro notebook de filtrado del módulo cinco. Como siempre, primero importamos las variables de entorno. El cliente del SDK de LangSmith tiene una función `list_runs` que descarga runs de LangSmith. Al hacerlo puedes pasar un filtro en forma de cadena de consulta en bruto. Probémoslo: pegamos el filtro copiado y llamamos a `list_runs` con el cliente de LangSmith, especificando el proyecto `langsmith-academy`, el filtro y la hora de inicio, es decir, solo queremos trazas del último día. Lo imprimimos y vemos una larga lista de runs. También puedes pasar filtros de traza y de árbol en la función `list_runs`, que también serán cadenas de consulta en bruto escritas en nuestro lenguaje de consulta.

Volvamos a LangSmith y veamos una de las funcionalidades de filtrado más nuevas. A veces es difícil dar con la consulta exacta, y para facilitarlo hemos añadido una funcionalidad de **consulta con IA** (*AI query*), otra característica de Polly. Con ella escribes en lenguaje natural el filtro que quieres construir y lo convierte en una consulta válida. Probémoslo: vemos que creó el filtro correctamente.

También puedes filtrar runs dentro de la vista de una traza. Entremos en una traza: esto permite filtrar fácilmente trazas con muchos runs. No es muy necesario para nuestra breve aplicación RAG, pero puede ser muy útil para ejecuciones más largas. Los mismos filtros de la vista principal de runs se pueden aplicar aquí, y por defecto solo se muestran los runs que coinciden. También puedes filtrar en el panel de hilos (*threads*). Los filtros son prácticamente los mismos, pero hay un campo extra: el recuento de trazas (*trace count*), el número de trazas dentro del hilo.

Por último, algunos tipos comunes de filtros que hemos visto en usuarios de LangSmith, para darte una idea. Es muy útil crear un filtro para todos los runs que terminan en error: un gran punto de partida para depurar, sobre todo cuando tu aplicación está en producción. Igualmente, ver los runs por debajo de cierta puntuación de feedback, etiquetados por un humano o añadidos por un LLM como juez; mirar esos malos ejemplos puede motivar cambios en la aplicación. También es útil mirar todos los runs LLM que tardan más de X de latencia para asegurar que tu interfaz es ágil, especialmente importante en aplicaciones que emiten salidas de LLM en streaming. Otro patrón popular es filtrar por valores concretos de los metadatos, como el nombre del modelo, para limitar la vista a los runs que te interesan.

Para recapitular: estos fueron algunos tipos comunes de filtrado en LangSmith. Vimos varios sitios de la interfaz donde añadir filtros, y hay otros que no mostramos, pero los mismos principios se aplican a toda la plataforma.

*(Nota: se han omitido pasajes tachados con `~` del transcrito original.)*

</details>

## L2 · Online Evaluation

**Ideas clave**
- Los evaluadores online solo ven entradas y salidas del run (sin dataset) y publican feedback sobre la traza.
- Filtro + tasa de muestreo; LLM como juez o código; no siempre se ejecutan al instante.

### Código del notebook (`notebooks/module_5/online_evaluation.ipynb`)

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
from app import langsmith_rag

question = "How do I set up tracing to LangSmith with @traceable?"
langsmith_rag(question)
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo, corregido errores evidentes de reconocimiento automático y omitido los pasajes tachados con `~` (restos de edición del propio archivo).

**Nick:** En este vídeo hablaremos de la **evaluación online** y cómo configurarla en LangSmith. Recapitulando el módulo dos: configuramos evaluaciones offline sobre nuestra aplicación probando contra el dataset. A medida que iteramos sobre distintas versiones de nuestra aplicación, añadiendo prompts nuevos, modelos distintos o incluso cambiando la arquitectura, podemos probar consistentemente contra el mismo dataset y usar evaluadores para medir métricas de rendimiento. El objetivo era ver mejorar el rendimiento con el tiempo al hacer cambios, y asegurar que no retrocedíamos en métricas importantes. Con estas métricas duras podíamos poner cambios en producción con confianza.

La evaluación online es un poco distinta. Implica evaluar tu aplicación en producción con uso real de usuarios finales. Normalmente funciona así: a medida que los usuarios usan tu aplicación, las trazas se publican en LangSmith y reúnes muchos datos de uso en producción. Puedes crear evaluadores sobre estos datos de producción para recoger métricas de cómo la usan los usuarios y cómo rinde tu aplicación. Es muy útil porque aún puedes medir cosas como precisión y alucinación con LLM como juez o evaluadores de código personalizado. También puedes medir métricas más blandas, como la deriva (*drift*) y los tipos de preguntas que hacen los usuarios.

Veamos a qué campos tienen acceso los evaluadores offline y online y en qué se diferencian. Para repasar, los evaluadores offline tienen acceso a un ejemplo de verdad fundamental de uno de tus datasets; ejecutan una versión de tu aplicación sobre ese ejemplo y comparan la salida de referencia con la salida de tu run. Los evaluadores online no están atados a ningún dataset ni ejemplo, lo que significa que los únicos campos a los que tienen acceso son las entradas y salidas del run. En base a ellos, calculan métricas que se publican como feedback sobre tu traza original entrante.

Para reiterar: los evaluadores offline los creamos antes en la pestaña de Datasets y Experimentos y puntúan experimentos por lotes contra ejemplos del dataset. Los evaluadores online se crean en la pestaña de **Tracing** y se ejecutan automáticamente contra trazas y runs entrantes.

Veamos cómo configurarlos. De vuelta en nuestro proyecto de trazado, vemos la vista completa de trazas. Hacemos clic en la pestaña *Evaluators*. Aquí se añaden reglas: las reglas se ejecutan sobre las trazas a medida que se registran en vivo en tu proyecto. Hablaremos más de reglas en la próxima lección, pero un tipo de regla es una evaluación online. Al hacer clic en *Add Evaluator*, vamos a la misma interfaz que vimos en el módulo dos al definir evaluadores offline. Como antes, podemos crear un LLM como juez. Hay opciones como probar una plantilla de prompt de evaluador o usar un prompt existente; ayudan a empezar más rápido, pero escribamos nuestro prompt desde cero esta vez.

Puedes configurar filtros para que un evaluador solo se ejecute sobre un subconjunto filtrado de tus runs, y también definir una **tasa de muestreo** (*sampling rate*). Por ahora dejamos el filtro en runs raíz, es decir, runs a nivel de traza, y la tasa de muestreo al cien por cien, lo que significa que ejecutamos esta regla sobre todas las trazas raíz. Como antes, tenemos que asegurar que tenemos nuestro secreto en LangSmith para el proveedor de modelo que queremos; usaremos gpt-4o-mini de OpenAI.

Configuremos nuestro evaluador online LLM como juez. Primero quiero hacer clic en uno de los mapeos de variables y señalar específicamente a qué tenemos acceso al definir evaluadores online. Como dijimos, al definir evaluadores offline teníamos acceso a una entrada del dataset y a la salida de referencia. En este caso, al ser un evaluador online no atado a ningún dataset, solo tenemos las entradas y salidas de nuestros runs; concretamente, los campos de entrada y salida se muestrean de las últimas cinco trazas de nuestro proyecto. Veamos el prompt por defecto: usa salida estructurada para medir concisión y obtener una puntuación del LLM. Cambiémoslo por algo más específico para nuestro caso. Cambiaremos el prompt humano por: «Estás evaluando la pregunta de un usuario y determinando si está relacionada con LangSmith». Quito también la salida, porque solo necesitamos información de la entrada. Para el esquema de salida estructurada, creo un campo llamado `about_langsmith`, de tipo booleano, manteniendo el modo estricto. Observa que partimos de un prompt de ejemplo que puntuaba la concisión, que requería entrada y salida del run, pero ahora hacemos una pregunta que solo concierne a la entrada. Es importante señalar que los evaluadores online tienen la flexibilidad de hacer ambas cosas. Mapeamos esta entrada a nuestra pregunta de entrada. Llamamos al evaluador `about_langchain`. De nuevo, el filtro lo aplicará a cada traza raíz y con muestreo del cien por cien lo ejecutaremos en cada traza entrante. También tenemos la posibilidad de aplicarlo a runs pasados para obtener la puntuación en runs previos, pero no lo haremos por ahora. Guardamos.

Ya vemos nuestro primer evaluador online. Pasemos al notebook de esta lección, que es muy simple esta vez: solo invocamos nuestra aplicación para disparar el nuevo evaluador una vez. Cargamos las variables de entorno y enviamos una sola traza. En LangSmith vemos que ha llegado la traza. Es importante notar que los evaluadores online no siempre se ejecutan de inmediato, así que esperaremos unos minutos para ver el resultado. Mientras esperamos, veamos más de cerca los evaluadores online de código personalizado. Añadamos otro evaluador y esta vez elegimos *code evaluator*. Hay una diferencia inmediata con la interfaz de los evaluadores offline: allí teníamos acceso al run y a un ejemplo, pero aquí solo tenemos acceso al run, y específicamente a sus entradas y salidas. También tenemos acceso a un run de muestra de nuestro proyecto de trazado, muy útil al definir el evaluador para ver exactamente la forma de las entradas y salidas. Un ejemplo de lo que podríamos hacer en un evaluador de código es una búsqueda con regex para ver si el término «LangSmith» aparece en la pregunta. También podemos probar nuestro código aquí sobre este run de muestra.

Volvamos a nuestra traza. Una vez dentro, miramos el panel de feedback. Si no ves nada todavía, pausa el vídeo uno o dos minutos y algo debería aparecer. Tras aproximadamente un minuto, vemos que tenemos un feedback con la etiqueta `about_langsmith`. Vemos que fue creado por un evaluador automático (*auto evaluator*): la clave es `about_langsmith` y la puntuación es uno, lo que significa que esta pregunta era de hecho sobre LangSmith. En el último módulo hablamos mucho de cómo los usuarios pueden añadir feedback a runs de LangSmith. Acabamos de mostrar cómo usar un evaluador online con LLM como juez para añadir feedback a los runs a medida que entran. Es una herramienta muy potente para obtener feedback en tiempo real sobre cómo rinde tu aplicación en producción.

Ahora algunos tipos comunes de uso que hemos visto de evaluadores online; esperemos que estos ejemplos te inspiren a configurar los tuyos. Para tareas de recuperación de documentos, es muy importante comprobar constantemente si hay alucinaciones en la salida relativas a los documentos proporcionados. Para ello puedes usar un evaluador online LLM como juez y preguntarle si una respuesta de tu aplicación está fundamentada en los documentos fuente proporcionados. La salida estructurada puede devolver una puntuación llamada `did_hallucinate`, un booleano obligatorio. Es importante para asegurar que los documentos que das a tu aplicación se usan al responder a los usuarios. La puntuación puede bajar con el tiempo si algunos de los documentos se quedan obsoletos y potencialmente entran en conflicto con el preentrenamiento del LLM; si esto ocurre, conviene revisar la calidad de los documentos o incluso probar a cambiar el LLM que mueve tu aplicación. Otro ejemplo de LLM como juez online es simplemente intentar percibir lo útil que es una respuesta para el usuario, con una puntuación numérica simple de uno a diez; sirve para tomar rápido el pulso de cómo percibe un LLM el funcionamiento de tu aplicación. No es una comprobación rigurosa ni mucho menos, pero puede ser excelente para valorar lo preparada que está tu aplicación para manejar entradas de usuarios reales, y, al cambiar tu base de usuarios con el tiempo, para ver si la aplicación también se adapta.

En general, los buenos casos de uso de evaluadores online de código implican alguna comprobación programática que puedes ejecutar sobre la entrada y salida de tu run. Tomemos el ejemplo de un agente asistente de código. Una comprobación es ver si el código que produce el asistente realmente compila y puede ejecutarse. También puedes ser más granular y ver si se importan ciertas bibliotecas; los evaluadores de código personalizados son bastante flexibles. En nuestro ejemplo, la puntuación de feedback podría ser `code_is_valid`, un booleano basado en si podemos ejecutar el código con un REPL de Python. En la misma línea, hay casos en que quieres comprobar que la salida de tu LLM sigue cierto formato. Usemos el ejemplo de un asistente de redacción de correos y supongamos que queremos asegurar que los correos se firman de cierta manera. Una buena forma es una coincidencia con regex. Si siempre queremos firmar con «Best wishes, Nick», puedes hacer esta comprobación simple con un evaluador online de código que se ejecute sobre cada traza entrante y devuelva una puntuación booleana.

Para recapitular: hablamos de cómo configurar la evaluación online en LangSmith. Es una gran herramienta para tomar el pulso de cómo rinde realmente tu aplicación en producción, y una gran forma de obtener feedback sin anotar manualmente un run. Por último, recorrimos algunos ejemplos y tipos comunes de evaluadores online que puedes crear.

*(Nota: se han omitido pasajes tachados con `~` del transcrito original.)*

</details>

## L3 · Automations

**Ideas clave**
- Regla = filtro + tasa de muestreo + acción (cola de anotación, dataset, evaluador, webhook, extender retención).
- Las reglas se encadenan solas (el feedback añadido reencola el run); cada regla procesa cada run una vez; opción de relleno de pasado.

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo, corregido errores evidentes de reconocimiento automático y omitido los pasajes tachados con `~` (restos de edición del propio archivo).

**Nick:** En este vídeo hablaremos de las **automatizaciones** en LangSmith. En el vídeo anterior hablamos un poco de las evaluaciones online. A veces oirás que los evaluadores online y las automatizaciones se categorizan juntos como reglas de automatización (*automation rules*), aunque se configuran desde ubicaciones distintas de la interfaz de LangSmith. Aquí quiero mirar más de cerca las automatizaciones y todas las acciones que podemos realizar.

Aunque podrías procesar manualmente los logs de producción de una aplicación, a menudo se vuelve muy difícil a medida que tu aplicación escala a más usuarios. Las automatizaciones te permiten disparar ciertas acciones sobre tus datos de trazas. A alto nivel, las automatizaciones se definen por un **filtro**, una **tasa de muestreo** y una **acción**. Las acciones posibles incluyen: añadir a un dataset, añadir a una cola de anotación, ejecutar una evaluación online, disparar webhooks arbitrarios, por ejemplo hacia PagerDuty, o extender la retención de datos. Un ejemplo de automatización: cuando el modelo usado es gpt-4o en una traza raíz y esa traza tardó más de cinco segundos, el 80 % de las veces queremos añadir ese ejemplo a un dataset.

Veamos las automatizaciones en LangSmith. En nuestro proyecto de trazado hay dos formas de añadir una automatización, igual que con los evaluadores online: desde la pestaña *Automations* o desde la pestaña *Runs*. Si hago clic en *Add new* y luego en *New automation*, aparece el panel *Create Automation Rule*. Podemos definir filtros para especificar a qué runs se aplicará la regla. También tenemos una tasa de muestreo, que determina con qué frecuencia, una vez pasados los filtros, queremos aplicar la regla. La tasa de muestreo es muy útil porque muchas reglas, en particular los evaluadores LLM como juez que vimos la última vez, pueden volverse bastante caras si se ejecutan sobre cada traza. Es algo que debes ajustar según el volumen de uso de tu aplicación. Al crear una regla también puedes aplicarla a runs pasados: hay que seleccionar *Apply to past runs* y elegir una **fecha de relleno** (*backfill date*). Esa fecha especifica desde cuándo empezar a aplicar la regla; empezará desde esa fecha y la aplicará hasta alcanzar los runs más recientes. Es útil cuando acabas de añadir una automatización y desearías haberla tenido durante el periodo anterior.

Recorramos las acciones. Primero, podemos **añadir a una cola de anotación**: si nuestro filtro pasa, se añade automáticamente un run a una cola. También **añadir a un dataset**; un caso práctico sería que si el usuario da buen feedback sobre una traza, quieras añadirla a un dataset de ejemplos dorados. También puedes disparar **webhooks**. Es muy extensible y permite iniciar acciones fuera de LangSmith según las trazas que llegan de producción. Un ejemplo: si filtras específicamente por errores de límite de tasa (*rate limit*), puedes disparar un webhook que cree un ticket de Jira pidiendo a un ingeniero de tu equipo que contacte con tu proveedor de modelo o revise el token. Por último, puedes **extender la retención de datos** para ese run. Cabe señalar que todas las demás reglas, al dispararse, también extienden automáticamente la retención de los runs coincidentes; pero para esta regla eso es todo lo que se hace, sin ninguna acción adicional. También hay una integración con PagerDuty, que permite disparar alertas si tu organización la usa.

Creemos una regla de automatización nueva: extender la retención de datos de cualquier traza cuando su latencia sea de al menos 8 segundos. La llamamos `latency check` y guardamos. Esto nos lleva a la pestaña de Automatizaciones, donde vemos la lista de reglas creadas. Para una regla dada podemos hacer clic en los logs y ver el historial de aplicación de esa regla. Puede tardar un minuto en aparecer un log de una regla nueva. Los logs te permiten ganar confianza en que tus reglas funcionan como esperas. Si algo fue mal con tu regla o crees que no se aplica correctamente, los logs son el mejor sitio donde comprobar, ya que muestran tanto las ejecuciones exitosas como las erróneas de la regla.

Otro tema importante: las reglas se pueden **encadenar**. Puedes tener una regla que crea algún tipo de feedback en un run, y luego otra regla que se aplica sobre ese mismo run con el nuevo feedback para realizar otra acción. Veamos un ejemplo. Crearemos un filtro de run nuevo donde filtramos por una puntuación de feedback concreta: usemos `about_langsmith` y comprobemos que la puntuación es igual a uno, es decir, buscamos preguntas que eran sobre LangSmith. Con este filtro, si se aplica, digamos que el 50 % de las veces queremos enviar esa traza a nuestra cola de anotación `Simple RAG Application`, creada en un módulo anterior, para que una persona pueda dar feedback sobre ese run. Llamamos a esta regla `annotate_about_langchain`. Ahora tenemos dos reglas trabajando en tándem: un evaluador LLM como juez que crea la pieza de feedback y, según esa puntuación, una automatización que potencialmente envía ese mismo run a una cola de anotación.

No tienes que hacer nada explícito para encadenar reglas. Las reglas procesan automáticamente cualquier run que entre en tu proyecto. Además, cualquier run al que se añade feedback se vuelve a añadir a una cola para que estas reglas lo procesen. Así, cuando el evaluador LLM como juez se ejecuta y añade feedback, nuestro run se añade de nuevo a la cola de la que procesan las reglas; entonces podremos ver si esa traza era realmente sobre LangChain y, el 50 % de las veces, añadirla a la cola de anotación. Ten en cuenta que cada regla solo puede procesar cada run una vez, así que estamos protegidos frente a reglas que procesen repetida o infinitamente los mismos runs entrantes.

Hablemos ahora de algunas automatizaciones populares que usuarios han puesto en producción. Un ejemplo: muestrear con una frecuencia bastante baja todas las trazas de tu proyecto y añadirlas a una cola de anotación. Filtrarías todas las trazas raíz, con una tasa de muestreo baja, quizá del uno o dos por ciento según el volumen de producción, y la acción sería añadir a una cola de anotación dedicada a ello. Es una gran herramienta para tomar el pulso del rendimiento de tu aplicación en el tiempo: los usuarios de la cola pueden revisar y añadir feedback, y con el tiempo ves cómo puede estar cambiando el rendimiento.

Otra automatización popular: añadir a una cola de anotación el 100 % de los runs con feedback negativo. También es muy importante: cuando recibimos feedback negativo de un usuario o incluso de un evaluador online LLM como juez, queremos mirar más de cerca por qué fue negativo y potencialmente cambiar nuestra aplicación para protegernos de esos casos en el futuro. Desde la cola de anotación podrían añadir esos ejemplos a datasets de *red teaming*, que luego podemos usar para hacer nuestra aplicación más robusta frente a ellos.

Por otro lado, una gran forma de construir tus datasets dorados es configurar una automatización que tome trazas con feedback positivo de usuarios y las añada directamente a un dataset dorado. Filtrando por feedback positivo, tomando el 100 % de esas trazas y añadiéndolas a un dataset, tienes un dataset dorado que crece mientras tu aplicación está en producción. Con el tiempo puedes seguir probando contra este dataset y asegurarte de que tu aplicación rinde bien de la misma forma que hizo responder positivamente a los usuarios en el pasado. Es genial para pruebas de regresión, sobre todo si más adelante quieres hacer tu aplicación más compleja o añadir funcionalidades: quieres asegurar que no retrocedes en lo que ya hacía felices a los usuarios.

Otra automatización importante es el manejo de errores en aplicaciones importantes o sensibles. Si el estado del run es error, según lo crítico que sea el flujo, puede que siempre quieras alertar a PagerDuty. Es una gran forma de sentirte seguro de que tu aplicación funciona en producción y no falla silenciosamente sin que lo notes.

Por último, un ejemplo de encadenamiento. Podríamos mirar una lógica concreta dentro de una aplicación, quizá el paso de documentos recuperados. Podríamos muestrearlo el 100 % de las veces y ejecutar un evaluador online que compruebe si los documentos recuperados son relevantes. Eso creará una pieza de feedback llamada `irrelevant_docs`. Luego configuramos una automatización separada que busque esa clave de feedback, `irrelevant_docs`. Si la puntuación es subóptima, podemos hacer varias cosas, como alertar a PagerDuty; si no queremos ser tan extremos, añadir a una cola de anotación o a un dataset.

Para recapitular: hablamos de los distintos tipos de reglas que puedes crear. Las reglas son muy útiles como medio para construir rápidamente colas de anotación o datasets sin añadir cada run manualmente. También son geniales para evaluaciones online, y si necesitas conectar con sistemas externos mediante un webhook. Las reglas pueden encadenarse y no necesitas hacer nada específico para configurarlo: cuando añades feedback a un run, se vuelve a encolar y es reprocesado por las reglas aplicables.

*(Nota: se han omitido pasajes tachados con `~` del transcrito original.)*

</details>

## L4 · Monitoring

**Ideas clave**
- Gráficos por defecto de trazas, LLM, coste/tokens, herramientas, tipos de run y feedback; *Group by* metadatos para pruebas A/B.
- Alertas (webhook, PagerDuty, Dynatrace) y navegación de un pico a las trazas.

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo, corregido errores evidentes de reconocimiento automático y omitido los pasajes tachados con `~` (restos de edición del propio archivo).

**Nick:** En este vídeo quiero hablar de la pestaña de **monitorización** (*monitoring*) de LangSmith. Primero veremos con ejemplos sencillos cómo usar la interfaz. Después quiero mostrar la pestaña de monitorización de una de nuestras propias aplicaciones en producción, para ver estadísticas, métricas e ideas de una aplicación real en vivo.

Ahora quiero pasar a esta pestaña de monitorización que apenas hemos mirado antes. La pestaña de monitorización nos da gráficos por defecto con información sobre el rendimiento de nuestros proyectos y aplicaciones. Quiero hablar de los distintos tipos de estadísticas y métricas que podemos obtener. Empecemos analizando nuestro proyecto `langsmith-polly`. Hay varias secciones que recorreremos.

La primera sección es la de **trazas**; antes, fijemos el rango de tiempo en los últimos 30 días. Hay varias métricas de trazas de serie. Una es el **recuento de trazas** (*trace count*), que refleja el número de consultas hechas a Polly. Vemos que en los últimos 30 días este recuento ha sido esporádico, con días y picos de uso variables. También podemos verlo dividido por estado: éxitos y errores. Vemos el porcentaje de trazas con error a lo largo del tiempo y picos ocasionales de latencia. Quizá nos preguntamos qué hay detrás de esos picos. Podemos profundizar en la traza para examinar cualquier punto de los gráficos: hacemos clic, aparece el icono de traza y hacemos clic en él. Hay unas pocas trazas dentro de ese intervalo. Si hacemos clic en la de mayor latencia, vemos que se dedicó mucho tiempo a las herramientas, buscando en profundidad en los documentos para esa consulta. No es el caso de otras trazas.

La siguiente sección muestra las **llamadas a LLM**, incluidos el recuento de llamadas y la latencia de LLM. Después viene una sección dedicada a **coste y tokens**: muestra costes, tokens de salida y tokens de entrada, tanto como cantidades totales como por traza. Para las cantidades por traza se muestran para la latencia media (P50) y para la peor latencia (P99). La siguiente sección muestra gráficos de las **herramientas** usadas en nuestras trazas: el recuento de runs por herramienta, la latencia mediana de cada herramienta y la tasa de error. Luego hay gráficos similares para los **tipos de run**.

Esta última sección es, creo, una de las más importantes de la pestaña de monitorización: la sección de **feedback**. Cambiemos un momento a nuestro proyecto `langsmith-academy`. Todo el feedback del que hemos hablado en los últimos módulos —feedback de usuarios creado a través del SDK, feedback añadido directamente en la interfaz de LangSmith, feedback añadido en colas de anotación y también feedback de evaluadores online— puede verse aquí en gráficos que muestran tendencias a lo largo del tiempo.

Volvamos a nuestro proyecto `langsmith-polly`. Polly permite al usuario especificar el modelo del que quiere obtener una respuesta. Este modelo se envía como metadatos en nuestros runs, algo que mostramos al configurar el trazado en el módulo uno. En la vista de monitorización, miremos esos metadatos. El botón **Group by** nos permite dividir los datos según etiquetas o metadatos. Seleccionando metadatos y luego el ID de modelo, podemos ver el rendimiento entre estos modelos distintos. Puedes imaginar que, para hacer pruebas A/B de distintos prompts o incluso distintas versiones de tu aplicación, puedes enviar los números de versión en los metadatos y usar esta misma vista de la pestaña de monitorización para comparar el rendimiento en producción.

Si algún dato que monitorizas parece especialmente alarmante o digno de mención, puedes **alertar a tu equipo automáticamente**. Configuremos las reglas de una alerta nueva. Haz clic en la pestaña *Alerts* y luego en el botón *+ Alert*. Para nuestro proyecto `langsmith-polly`, a juzgar por los eventos de los últimos 14 días, creo que quiero configurar una alerta de latencia: para latencia mayor de 20 segundos... no, 30 segundos. Luego podemos enviar una alerta vía webhook, PagerDuty o Dynatrace; de hecho, si queremos, podemos tener varias de estas acciones. En la práctica puede que esta no sea una alerta que merezca la pena, pero al menos hemos visto cómo se gestionan las alertas en la interfaz de LangSmith. Ahora que has visto cómo usar la pestaña de monitorización, usémosla para analizar una aplicación de producción real y más grande.

**Nota del propio vídeo:** «La siguiente parte de este vídeo fue grabada con una versión anterior de LangSmith. La interfaz puede verse algo distinta, pero los procesos de pensamiento y las ideas deberían seguir siendo muy útiles para tu propio trabajo.»

**Nick:** Lo que vemos aquí es una de nuestras propias aplicaciones, llamada **Chat LangChain**. Puedes pensar en Chat LangChain como una interfaz muy parecida a ChatGPT, solo que con un flujo RAG por detrás que usa documentación sobre LangChain, LangGraph y LangSmith, todos nuestros productos. Al entrar en uno de mis hilos antiguos, vemos que cuando un usuario hace una pregunta, hacemos algo de planificación e investigación y recuperamos documentos relevantes antes de dar una respuesta final. Si tienes curiosidad, puedes encontrar Chat LangChain en chat.langchain.com. Pasemos a LangSmith: aquí miro la pestaña de monitorización del proyecto `chat-langchain`.

El **recuento de trazas** es muy importante, ya que es una medida estricta de cuántos usuarios usan nuestra aplicación. Vemos que en los últimos 30 días este recuento ha bajado los fines de semana y, comprensiblemente, un poco durante el periodo de Acción de Gracias. También podemos verlo dividido por estado, lo cual es bastante útil: vemos un pequeño aumento de errores el 17 de noviembre y también hace unos días, pero antes de eso estábamos en bastante buena forma, con solo unos pocos errores al día. También podemos ver el recuento de llamadas a LLM. Es una métrica útil, en particular respecto a nuestros acuerdos con distintos proveedores de modelos: queremos asegurar que nos mantenemos dentro de nuestros límites de tasa y no nos acercamos a rangos donde tendríamos que preocuparnos por esos molestos errores 429 de límite de tasa. También tenemos las tasas de éxito tanto de trazas como de llamadas a LLM. Como vimos arriba, bajaron un poco el 17 de noviembre y también recientemente, pero nuestras llamadas a LLM han ido bien, lo cual es bueno saber. Recordemos esto, y volveremos más tarde para intentar investigar exactamente por qué nuestras tasas de error pudieron dispararse.

La latencia es muy importante de monitorizar en tu aplicación, especialmente cuando haces cambios en ella. De hecho hicimos un cambio a principios de esta semana, y vemos que la latencia ha subido mucho en nuestra aplicación, algo que tendremos que vigilar y decidir si las mejoras de rendimiento compensan este compromiso. Esta latencia tuvo que ver con una llamada concreta a LLM, así que vemos que la latencia de LLM también ha aumentado.

Hablemos de estas dos métricas de feedback: `about_langchain` y `about_langgraph`. Es simplemente una medida de qué porcentaje de preguntas son sobre LangChain y sobre LangGraph. Estas dos piezas de feedback provienen en realidad de evaluadores online LLM como juez. Vemos que en los últimos 30 días LangGraph ha estado un poco por todas partes, pero LangChain ha sido constantemente mucho más prevalente que LangGraph. Esta vista de feedback es muy útil para ver métricas de feedback agregadas y promediadas en el tiempo. Estas tendencias son muy importantes para determinar cómo deberíamos cambiar potencialmente nuestra aplicación. Para nosotros, quizá signifique añadir más soporte y más documentos sobre LangChain dado el interés, o quizá nos dice que necesitamos promocionar más ampliamente LangGraph para que más gente pregunte por él.

Dado el cambio de hace unos días, vemos que nuestro uso de tokens se ha disparado. Esto también es cierto para el número de tokens por llamada a LLM, así que debimos de estar pasando ventanas de contexto más grandes como resultado de ese cambio. El **coste** también es muy importante: nos ayuda a ver cuánto dinero gastamos al día ahora mismo en nuestra aplicación. Vemos que con nuestro cambio esto se disparó unos 35 dólares recientemente, y tras mirar los gráficos de nuestra pestaña de monitorización, me inclino por deshacer nuestro cambio por lo dramáticamente que ha afectado al coste y a la latencia. Vemos que el coste por traza se ha multiplicado por más de cinco.

Hagamos ahora algo de análisis de **pruebas A/B**. En Chat LangChain también permitimos al usuario especificar el modelo del que quiere obtener respuesta. Y, como en el ejemplo de Polly, este modelo se envía como metadatos en nuestros runs. En nuestra pestaña de monitorización, miremos esos metadatos: obtenemos una vista dividida de nuestros gráficos para estos distintos nombres de modelo y podemos ver el rendimiento entre ellos. Mirando el recuento de trazas, vemos que de lejos gpt-4o-mini es el más popular, probablemente porque es el valor por defecto y la mayoría no se molesta en cambiarlo. También vemos que las tasas de éxito son bastante buenas en general, pero definitivamente tenemos algo de dificultad con Gemini, y Haiku tuvo recientemente un gran bache. La latencia de los modelos también es información muy útil: vemos que Sonnet suele tardar más en responder, mientras que el resto están bastante parejos. Hay algunas posibles conclusiones: quizá podríamos retirar Sonnet de los modelos disponibles porque tiende a tardar más, y quizá también quitar Gemini porque provoca algunos de esos fallos de traza.

Recuerda que todos los gráficos de esta vista de monitorización son interactivos y pueden ser el inicio de un flujo de depuración o investigación. Aprovechémoslo. Gracias a la división por modelo, vemos que la tasa de error de principios de esta semana debida a Haiku es muy dramática. Hagamos clic para descubrir por qué fallaban nuestras peticiones a Haiku con una tasa de error del 31 %. Al hacer clic, me acerca a ese rango de tiempo y me lleva de vuelta a la vista familiar del proyecto de trazado. Veo que se han preaplicado algunos filtros: se filtró a nombre de modelo Haiku y estado éxito. Pero quiero cambiarlo a error porque quiero ver por qué fallan. Entrando en esta traza, parece que nos topamos con un error de petición incorrecta (*bad request*). Sabiendo esto, podemos descartarlo como algo realmente problemático o fundamentalmente erróneo en la ejecución de Haiku. Pudimos diagnosticar este problema muy rápido empezando en la pestaña de monitorización y haciendo clic en las trazas donde vimos un problema.

Para recapitular: hablamos de la pestaña de monitorización de LangSmith, incluida su utilidad para analizar una de nuestras propias aplicaciones en producción, Chat LangChain. La pestaña de monitorización puede darte muy buenas ideas de cómo rinde tu aplicación. También puedes analizar pruebas A/B con ella según los distintos metadatos y etiquetas que envíes con tu aplicación. Las **alertas**, basadas en los datos que monitorizas, pueden configurarse y gestionarse aquí. Y por último, puedes usar esta pestaña como lugar para iniciar exploraciones sobre por qué las cosas pueden ir mal en tu aplicación.

*(Nota de fidelidad: este transcrito mezcla dos versiones de la grabación (la nueva con `langsmith-polly` y la antigua con `chat-langchain`) y contiene muchos pasajes tachados con `~`. Se tradujo el texto no tachado de ambas partes, omitiendo los pasajes tachados y evitando duplicados.)*

</details>

## L5 · Custom Dashboards

**Ideas clave**
- Gráficos propios con métricas (P50/P99, tokens…), filtros, agrupaciones, series personalizadas, varios proyectos; Polly puede crear el gráfico.

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo, corregido errores evidentes de reconocimiento automático y omitido los pasajes tachados con `~` (restos de edición del propio archivo).

**Nick:** En este vídeo hablaremos de los **dashboards personalizados** en LangSmith. Con ellos puedes crear colecciones de gráficos a medida para seguir las métricas que más importan a tu aplicación. Los dashboards personalizados son especialmente útiles cuando solo te interesan unas pocas métricas concretas y no necesitas ver toda la información por defecto de los dashboards prediseñados que vimos antes. También son muy útiles si quieres seguir métricas a través de varios proyectos de trazado.

Veamos los dashboards personalizados. En la pestaña de monitorización de la barra lateral izquierda vemos los distintos dashboards creados hasta ahora en mi espacio de trabajo. Hay dashboards prediseñados que vienen de los proyectos y hay dashboards personalizados, que examinaremos en este vídeo. Creemos uno nuevo con el botón *+ Dashboard*. Le damos un nombre y una descripción; llamémoslo «Intro to LangSmith».

Ahora tenemos un dashboard vacío. Creemos el primer gráfico. Los dashboards se componen de varios gráficos para tus espectadores. Algo genial de los gráficos de los dashboards es que pueden calcular métricas a través de varios proyectos de trazado. Si quisiera, podría seleccionar varios proyectos y agregar estadísticas como el número total de runs o el total de tokens usados, lo que me daría una gran vista panorámica de las tasas de uso en todos mis proyectos. Por ahora seleccionemos solo nuestro proyecto `langsmith-polly`, para tener más datos de uso que los de LangSmith Academy. Si lo sigues, siéntete libre de seleccionar el proyecto de LangSmith Academy o tu propio proyecto.

A continuación seleccionamos una **métrica**. Son distintas estadísticas y piezas de telemetría para las que podemos generar gráficos. Empezaremos con la latencia P50, o en otras palabras, nuestra latencia media. La vista previa muestra nuestra latencia media durante los últimos siete días para nuestros runs raíz. También podemos cambiar este rango de tiempo; veamos los últimos 14 días. Como en otros lugares de LangSmith, podemos añadir filtros a nuestros gráficos. Por defecto, los gráficos miran todos los runs raíz, o runs a nivel de traza, dentro de un proyecto, igual que en la vista del proyecto de trazado. También podemos filtrar a un subconjunto concreto de runs. Añadamos un filtro para estado igual a error en un run raíz. No hay nada en los últimos 14 días; ¿y en los últimos 30? Genial: ahora miramos específicamente la latencia P50 cuando nuestro run falló. Volvamos la ventana a 14 días y quitemos el filtro que acabamos de añadir.

También podemos crear varias líneas de datos en un gráfico, y una forma es añadir varias métricas. Como ahora miramos la latencia P50 de nuestros runs raíz, sería interesante compararla con la latencia P99, o sea, parte de la peor latencia que vemos en nuestra aplicación. Vemos que la latencia P99 es más del doble, y a veces el triple, que nuestra latencia media. Es algo que tendremos que vigilar, y vemos que definitivamente hubo un pico o incidente el 9 de mayo.

Además de comparar dos métricas como estamos haciendo, también podemos crear distintas divisiones de datos agrupando, o creando series de datos con sus propios conjuntos de filtros. Primero quitemos esa segunda métrica con la que comparábamos. Echando un vistazo rápido a los runs en nuestro gráfico, vemos que hay muchos sub-runs dentro de nuestra aplicación Chat LangChain. Un caso de uso muy común de los dashboards y los gráficos es comparar la latencia de distintos pasos de nuestra aplicación. Hagámoslo. **Group by** puede dividir automáticamente los datos en varias series. Podemos ver la latencia de los pasos si agrupamos por nombre de run. Importante: debemos quitar el filtro de run raíz para poder ver nuestros sub-runs dentro del gráfico. Vemos que se grafican unos cuantos grupos. Aumentemos el número máximo de grupos para ver más.

Ahora digamos que queremos comparar la latencia entre distintos LLM. Agrupamos por metadatos y luego por ID de modelo. Para un control más manual y granular existe la opción de **divisiones de datos personalizadas** (*custom data splits*): una forma alternativa de crear este gráfico es filtrar por cada ID de modelo individual y añadir cada uno como serie de datos, uno a uno. Eso es uno; repetiríamos esto para el resto de LLM. También tenemos la opción de **pedirle a Polly que cree nuestro gráfico**. Pidamos que muestre los tokens diarios usados. Genial.

Por último, podemos mostrar nuestro gráfico como gráfico de líneas o de barras. Polly ya ha nombrado este gráfico y le ha dado una descripción. Una vez guardado, ya podemos verlo en nuestro dashboard.

Para recapitular: puedes usar dashboards para crear vistas personalizadas para la información específica que te interesa. Los dashboards personalizados pueden trascender los proyectos de trazado, así que puedes agregar métricas de varios proyectos. También son una gran forma de crear vistas de alto nivel para los interesados (*stakeholders*) de tu producto para que se hagan una idea rápida de cómo van las cosas. Y por último, puedes usar dashboards personalizados para analizar granularmente subconjuntos concretos de runs, incluidos pasos concretos de tu aplicación, filtrando por nombres de run concretos, como vimos.

*(Nota: se omitieron pasajes tachados con `~` del transcrito original.)*

</details>

---

## Tabla resumen

| Lección | Idea central |
|---|---|
| L1 · Filtering | Filtros por entrada/salida, nombre, tipo, latencia, estado, metadatos, etiquetas, feedback, coste… |
| L2 · Online Evaluation | Los evaluadores online solo ven entradas y salidas del run (sin dataset) y publican feedback sobre la traza. |
| L3 · Automations | Regla = filtro + tasa de muestreo + acción (cola de anotación, dataset, evaluador, webhook, extender retención). |
| L4 · Monitoring | Gráficos por defecto de trazas, LLM, coste/tokens, herramientas, tipos de run y feedback; *Group by* metadatos para pruebas A/B. |
| L5 · Custom Dashboards | Gráficos propios con métricas (P50/P99, tokens…), filtros, agrupaciones, series personalizadas, varios proyectos; Polly puede crear el gráfico. |

## Checklist

- [ ] L1 · Filtering
- [ ] L2 · Online Evaluation
- [ ] L3 · Automations
- [ ] L4 · Monitoring
- [ ] L5 · Custom Dashboards

## Siguiente

Fin del curso 11.

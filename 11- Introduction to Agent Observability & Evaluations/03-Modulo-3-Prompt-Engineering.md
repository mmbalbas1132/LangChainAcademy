# Módulo 3 · Prompt Engineering

> **Curso:** Introduction to Agent Observability & Evaluations (antes "Introduction to LangSmith") · LangChain Academy
> **Fuentes:** vídeos de las lecciones (transcripciones oficiales `Course-Transcripts.txt`), texto "Getting Set Up" y repositorio `langchain-ai/intro-to-langsmith`. Página: https://academy.langchain.com/courses/intro-to-langsmith
> **Nota de fidelidad:** el código es el de los notebooks del repositorio, **sin modificar** (solo celdas de código). Los notebooks son plantillas para completar en clase: contienen comentarios `# TODO` y celdas que el vídeo rellena (p. ej. pegar el fragmento de la interfaz), y se muestran tal cual están en el repo. Los resúmenes salen de las transcripciones y del código; las transcripciones están traducidas. Los vídeos «Course Overview», «LangSmith Background», «Getting Set Up (Video Guide)» y las «Module N Introduction» no tienen transcripción propia en el archivo oficial, salvo la guía de configuración (Módulo 0), que sí; las lecciones **sin notebook** en el repo (Analyzing Results, Polly, Annotation Queues, Automations, Monitoring, Dashboards) son solo interfaz de LangSmith y aquí solo hay resumen + transcripción.

## Índice

| Lección | Notebook |
|---|---|
| L1 · Playground | `playground_experiments.ipynb` |
| L2 · Prompt Hub | `prompt_hub.ipynb` |
| L3 · Lifecycle | `prompt_engineering_lifecycle.ipynb` |
| L4 · Polly | — (solo interfaz) |

## L1 · Playground

**Ideas clave**
- Itera prompts/plantillas con variables; cambia de modelo y proveedor, hiperparámetros, esquema de salida y herramientas.
- Comparación A/B con `+ Prompt`, repeticiones, y experimentos sobre un dataset desde el playground.

### Código del notebook (`notebooks/module_3/playground_experiments.ipynb`)

```python
# You can set them inline
import os
os.environ["LANGSMITH_API_KEY"] = ""
```

```python
# Or you can use a .env file
from dotenv import load_dotenv
load_dotenv(dotenv_path="../../.env", override=True)
```

```python
from langsmith import Client

example_inputs = [
("What color is the sky?", "The sky is blue"),
("What color is grass?", "Grass is green"),
("What color is dirt?", "Dirt is brown"),
]

client = Client()
dataset_name = "Sample Questions"

dataset = client.create_dataset(
  dataset_name=dataset_name, description="Sample questions about color",
)

inputs = [{"question": input_prompt} for input_prompt, _ in example_inputs]
outputs = [{"output": output_answer} for _, output_answer in example_inputs]

client.create_examples(
  inputs=inputs,
  outputs=outputs,
  dataset_id=dataset.id,
)
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo, corregido errores evidentes de reconocimiento automático y omitido los pasajes tachados con `~` (restos de edición del propio archivo).

**Nick:** En este vídeo hablaremos del entorno *playground* de LangSmith, que se usa para la ingeniería de prompts. Cuando pensamos en prompts, normalmente los imaginamos como cadenas de texto fijas que le dicen al LLM exactamente qué hacer. Sin embargo, muchas veces hay entradas que se pasan para crear un prompt para un usuario concreto, así que gran parte de lo que haremos en LangSmith gira en torno a las **plantillas de prompt**, que tienen variables que el usuario rellena en tiempo de ejecución. Pasar de cadenas fijas a plantillas de prompt da más flexibilidad. El playground de LangSmith está hecho específicamente para iterar rápidamente sobre distintos prompts y plantillas.

Esta es la interfaz del playground. Puedes llegar a ella desde la barra lateral izquierda. A la izquierda tenemos la sección de prompting con una breve lista de mensajes. Es una plantilla de prompt de chat. Ahora mismo es solo un prompt de sistema que da al LLM el rol de chatbot y la pregunta humana. Fíjate en que la pregunta es una variable de plantilla, y podemos introducirla en la sección de entrada (*Inputs*) a la derecha. Al ejecutar el prompt se genera una salida, que aparece en la sección de salida. Hay un desplegable para elegir una plantilla de prompt de partida; se conecta con el LangChain Prompt Hub, donde hay muchas plantillas. Pero construyamos nuestro prompt desde cero.

Hagamos una pregunta no tan simple: «¿Cuál es el sentido de la vida?». Puedo pulsar *Start* para ejecutar el prompt, o usar el atajo Comando+Enter. Vemos que nuestro LLM da por defecto una respuesta bastante decente. A la izquierda también podemos añadir mensajes para imitar la conversación completa entre un usuario y un LLM. Añadamos esta salida como nuevo mensaje de salida y probemos con una pregunta de seguimiento. Genial. Ahora quitemos estos mensajes extra y démosle al LLM algo de personalidad (*persona*) y ejecutemos de nuevo. Vemos que cambiar el prompt de sistema cambia drásticamente la salida.

Hasta ahora hemos usado el modelo gpt-4o-mini de OpenAI, y he podido hacerlo porque cargué mi clave secreta de OpenAI. En el playground también puedo probar rápidamente distintos modelos de distintos proveedores. Si hago clic aquí, puedo cambiar el proveedor y el modelo de esta interacción. Aquí también se configuran hiperparámetros del modelo, como la temperatura, el máximo de tokens de salida, etc. También puedes guardar estas configuraciones para uso posterior. Es especialmente útil si usas algo como Azure OpenAI, donde necesitas especificar un endpoint: puedes guardarlo en una configuración y cargarlo rápidamente en el futuro.

Por ahora usemos Anthropic, claude-sonnet-4-6. Vemos que Sonnet tarda más en responder que 4o-mini, y que junto a la respuesta aparecen métricas, incluido el uso total de tokens y la latencia. Ahora quizá quiero comparar directamente el rendimiento de Sonnet con el de gpt-4o-mini. Puedo hacerlo con el botón **+ Prompt**, que duplica mi prompt. Ahora tengo el prompt A y el prompt B en esta sección grande de prompts arriba del todo. A uno de ellos le puedo volver a poner OpenAI gpt-4o-mini. Veamos cómo rinden los dos proveedores lado a lado contra el mismo prompt. Aunque es un ejemplo de juguete, probar tu tarea con distintos modelos y prompts es una gran manera de comparar rendimiento. Ajustemos el prompt de Sonnet para intentar mejorar un poco las cosas. Bien: está más cerca de lo que queremos, una respuesta corta y directa. Digamos que prefiero el primer prompt; puedo eliminar el segundo y volver a la interfaz más compacta.

Otra cosa que se puede hacer en el playground es ejecutar con distintas opciones. Hasta ahora las respuestas llegaban en *streaming*, pero también podemos ejecutarlas sin streaming desactivándolo en las opciones de ejecución. Una vez desactivado el streaming, también podemos ejecutar con **repeticiones**. Las repeticiones son muy útiles para mejorar la consistencia y verificar que respondes correctamente a una pregunta siempre. Es útil si tienes una temperatura alta o un prompt algo delicado o complejo y quieres asegurarte de que rinde de forma consistente contra cierta entrada. Ejecutemos con dos repeticiones. Ahora vemos dos salidas para nuestro prompt.

Algunos modelos de chat permiten funciones extra, como esquemas de salida o llamada a herramientas. Añadamos un **esquema de salida** (*output schema*). Un esquema de salida asegura que la respuesta del modelo sigue cierto formato. Si usas un modelo que no soporta ni impone JSON Schema de serie, compararemos la salida del modelo con el esquema Pydantic que hayas definido. Llamemos a este esquema `extract_meaning`, con la descripción «extraer el sentido de la vida». Definamos el esquema: la propiedad se llamará `meaning`, será obligatoria y de tipo cadena. Aquí podría fijar valores permitidos, lo que equivaldría a obtener un enum, pero en este caso quiero una respuesta libre. No permitiremos propiedades adicionales, solo este campo. Y por último activaremos el modo estricto (*strict*), que solo está soportado con modelos de OpenAI, y que básicamente asegura que lo devuelto coincida con la definición de la función. Ejecutemos sin repeticiones. Vemos que hemos identificado `meaning`.

Además de un esquema de salida, puedo usar la llamada a herramientas para imitar cómo respondería mi prompt si tuviera acceso a ciertas herramientas. Quitemos el esquema de salida y añadamos una herramienta nueva llamada `find_meaning`, que toma un único argumento llamado `thesis_on_life`; haremos como si tuviéramos una función Python que, dadas reflexiones sobre la vida, puede encontrar el sentido. Otra vez sin propiedades adicionales y con modo estricto. Al ejecutar, vemos que nuestro LLM decide llamar a la herramienta e invoca `find_meaning` con esa `thesis_on_life`. Ten en cuenta que el LLM no tiene por qué llamar a la herramienta. Hagamos una pregunta distinta sin relación con la herramienta: la respuesta es normal. Depende de la discreción del LLM llamar o no a las herramientas que le has proporcionado. Para información más concreta sobre llamada a herramientas, te recomiendo ver cómo gestiona tu proveedor de modelos la llamada a funciones.

Hasta ahora hemos visto cómo usar el playground para probar un solo prompt cada vez. Ahora veremos cómo ejecutar un experimento directamente en el playground sobre un dataset entero de ejemplos. Lo primero es crear un dataset sobre el que ejecutar los experimentos. Importemos las variables de entorno en nuestro notebook de experimentos del playground. Ejecutamos este fragmento de código que crea un dataset muy simple llamado `sample questions`: solo tres preguntas muy sencillas para ilustrar cómo ejecutar sobre un dataset en el playground. Volvamos a la interfaz de LangSmith y restablezcamos el playground a los valores por defecto. Vamos al botón *Set up evaluation* y elegimos `sample questions`. Ten en cuenta que también puedes evaluar solo sobre un *split* del dataset, pero el nuestro no tiene ahora splits.

Aparece una vista de tabla abajo, con cada entrada y cada salida de referencia. Ejecutemos tal cual con gpt-4o-mini y el prompt de sistema por defecto, «You are a chatbot», pasando la pregunta del usuario. La pregunta es una variable de plantilla, y se canaliza a este campo de entrada. Vemos que el primer intento fue bastante robusto. Editemos un poco el prompt de sistema y ejecutemos otra vez. Obtenemos algo más cercano a lo que esperábamos. Si entramos en este experimento, nos lleva a la página de experimentos; el nombre del experimento indica que se generó desde el playground, y vemos aquí nuestra salida de referencia y la salida generada desde el playground.

Para recapitular: hemos recorrido la funcionalidad del playground de LangSmith. Puedes pensar en el playground como un entorno de pruebas (*sandbox*) para iterar rápidamente sobre prompts de LLM. También hemos mostrado cómo ejecutar experimentos sobre datasets desde el playground, muy útil cuando quieres probar un único paso de tu aplicación.

</details>

## L2 · Prompt Hub

**Ideas clave**
- Versionado de plantillas (mensajes + configuración de modelo + esquema) con commits.
- Traer un prompt al código con el fragmento que genera la interfaz (opciones `include_model` y `secrets_from_env`, según el vídeo) y subirlo con `client.push_prompt`.

### Código del notebook (`notebooks/module_3/prompt_hub.ipynb`)

```python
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
prompt
```

```python
hydrated_prompt = prompt.invoke({"question": "Are you a captain yet?", "language": "Spanish"})
hydrated_prompt
```

```python
from openai import OpenAI
from langsmith.client import convert_prompt_to_openai_format

openai_client = OpenAI()

# NOTE: We can use this utility from LangSmith to convert our hydrated prompt to openai format
converted_messages = convert_prompt_to_openai_format(hydrated_prompt)["messages"]

openai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=converted_messages,
    )
```

```python
prompt
```

```python
prompt.invoke({"question": "Are you a captain yet?", "language": "Spanish"})
```

```python
from openai import OpenAI
from langsmith.client import convert_prompt_to_openai_format

openai_client = OpenAI()

hydrated_prompt = prompt.invoke({"question": "What is the world like?", "language": "English"})
# NOTE: We can use this utility from LangSmith to convert our hydrated prompt to openai format
converted_messages = convert_prompt_to_openai_format(hydrated_prompt)["messages"]

openai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=converted_messages,
    )
```

```python
from langchain_core.prompts import ChatPromptTemplate
from langsmith import Client

client=Client()

french_prompt = """You are an assistant for question-answering tasks. 
Use the following pieces of retrieved context to answer the latest question in the conversation.

Your users can only speak French, make sure you only answer your users with French.

Conversation: {conversation}
Context: {context} 
Question: {question}
Answer:"""

french_prompt_template = ChatPromptTemplate.from_template(french_prompt)
client.push_prompt("french-rag-prompt", object=french_prompt_template)
```

```python
from langchain_core.prompts import ChatPromptTemplate
from langsmith import Client
from langchain_openai import ChatOpenAI

client=Client()
model = ChatOpenAI(model="gpt-4o-mini")

french_prompt = """You are an assistant for question-answering tasks. 
Use the following pieces of retrieved context to answer the latest question in the conversation.

Your users can only speak French, make sure you only answer your users with French.

Conversation: {conversation}
Context: {context} 
Question: {question}
Answer:"""
french_prompt_template = ChatPromptTemplate.from_template(french_prompt)
chain = french_prompt_template | model
client.push_prompt("french-runnable-sequence", object=chain)
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo, corregido errores evidentes de reconocimiento automático y omitido los pasajes tachados con `~` (restos de edición del propio archivo).

**Nick:** En este vídeo hablaremos del **Prompt Hub** de LangSmith. El Prompt Hub es una solución para versionar, almacenar e iterar sobre tus prompts con el tiempo. La mayoría de los desarrolladores de LLM comparten la experiencia de escribir los prompts directamente en el código. Quizá los metes en un archivo de configuración, que es algo mejor, pero sigue sin haber una buena solución para versionar los prompts a medida que iteras sobre tu aplicación.

El Prompt Hub de LangSmith es un gran lugar para guardar estas plantillas de prompt. Como parte de una plantilla puedes guardar una lista de mensajes, normalmente un mensaje de sistema y, típicamente, al menos un mensaje humano que se pasa al chatbot. Son plantillas, así que no solo puedes tener cadenas fijas, sino también variables de plantilla que el usuario introduce en tiempo de ejecución. La plantilla también guarda una configuración de modelo, con la información del proveedor, el modelo en sí y otros hiperparámetros como la temperatura. Las plantillas también pueden guardar opcionalmente un esquema de salida que quieres obtener del modelo. Con todo esto tenemos un esquema de versionado que permite hacer *commits* sobre la misma plantilla de prompt de chat y actualizarla con el tiempo. Puedes usar la plantilla para iterar rápidamente en el playground, y también traerla a tu propio código vía el SDK. Veamos cómo.

Para empezar, vamos al Prompt Hub en LangSmith, en la barra lateral izquierda. Creemos un prompt nuevo, de estilo chat, que toma una lista de mensajes (nota: el material transcrito marca como editado el texto sobre los prompts de estilo instrucción). Esto nos lleva a la interfaz del playground. Primero lo ponemos en gpt-4o-mini. Añadimos un prompt de sistema con una personalidad algo pirata y también una variable de plantilla. También podemos añadir un esquema de salida; añadamos uno que simplemente recoja lo que responda el LLM. Ahora que hemos iterado un poco, lo guardamos en el prompt hub con el botón de guardar. Lo llamamos `pirate-friend`. Vemos que los prompts nuevos son privados por defecto: privado significa que solo los usuarios de nuestro espacio de trabajo pueden verlo; público, que cualquiera puede.

Volvamos al prompt hub y veamos qué información tenemos al guardar el prompt. Primero, la plantilla estructurada en sí, con el prompt de sistema, la pregunta y la salida estructurada. También tenemos guardada la configuración del modelo de chat: el proveedor, OpenAI, el modelo gpt-4o-mini y todos los hiperparámetros. En cualquier momento podemos hacer público este prompt para que cualquiera lo use, o usar *Permissions* para un acceso más granular. También podemos hacer un *fork* si queremos usarlo como punto de partida pero crear un prompt nuevo basado en él.

Una de las partes más geniales del prompt hub es que podemos usar este prompt localmente en nuestro código. Copiemos este fragmento de código. Ahora vamos a nuestro notebook del prompt hub del módulo tres. Como siempre, cargamos las variables de entorno. Traemos nuestro prompt del hub pegando el fragmento copiado de la interfaz. Vemos que importa `Client` de `langsmith` y trae el nombre del prompt; por ahora hay que quitar estas dos líneas. Vemos que tenemos un prompt estructurado, que incluye la plantilla en sí y el esquema de la salida estructurada. Invoquemos este prompt con las dos entradas, `question` y `language`. Al imprimirlo vemos un valor de prompt de chat ya hidratado: el mensaje de sistema dice que solo hables español y el mensaje humano se ha rellenado con la pregunta.

Convirtamos ahora estos mensajes al formato de OpenAI con un conversor importado de LangSmith, que traduce nuestra interfaz de mensajes al formato aceptado por OpenAI. Pasamos estos mensajes al endpoint de chat completions del cliente de OpenAI y obtenemos una respuesta. La respuesta vino en español; mi español no es muy bueno, pero parece que todavía no somos capitán.

Traigamos el prompt otra vez, pero con la opción adicional `include_model=True`. Por razones de seguridad, esto significa que debemos especificar nuestra clave de OpenAI; o, si traemos un prompt de confianza, usar `secrets_from_env=True` para permitir que se acceda a la clave desde nuestras variables de entorno locales. Con `include_model=True` traemos también la configuración del modelo con el prompt. Obtenemos además un *runnable binding*, un objeto de LangChain que permite ejecutar el prompt con la misma configuración de modelo que guardamos. Ten en cuenta que no es obligatorio; es funcionalidad extra si puedes usar LangChain. Si invocamos el prompt encadenado, vemos que obtenemos la salida como mensaje de IA usando nuestro modelo guardado.

Ahora supongamos que quiero iterar sobre este prompt. Volvamos al prompt hub y pulsemos el botón del playground. Esto nos lleva de nuevo a la interfaz y podemos iterar. Cambiemos el prompt para decir que somos un pirata del futuro, concretamente del año 2500. Pulsemos el botón *Commit*, que crea un commit nuevo sobre nuestro prompt existente. Al volver al prompt, en este panel veo los commits: el anterior y el que acabo de hacer hace unos segundos. En él veo la última versión del prompt y ahora también puedo traer ese último commit con su código hash.

De vuelta en el notebook, traigamos ese commit concreto: otra vez pegamos y quitamos las dos líneas. Igual que antes, hidratamos el prompt con la pregunta «What is the world like» y el idioma, inglés. Convertimos los mensajes al formato OpenAI y los pasamos al endpoint de chat completions. Vemos que responde como un pirata y habla del año 2500, lo que significa que usamos la última versión del prompt.

Otra funcionalidad: empujar prompts programáticamente al prompt hub con el SDK. Puedes traer prompts, pero también subirlos (*push*). Aquí he definido un prompt RAG simple. El único ajuste es que menciona que los usuarios solo pueden hablar francés, así que el modelo debe responder siempre en francés. Con este prompt creamos una plantilla de prompt de chat y usamos `push_prompt` del cliente de LangSmith para subirla al prompt hub. También se puede subir un prompt como parte de una secuencia ejecutable (*runnable sequence*), lo que permite guardar también el modelo. Aquí hemos hecho esencialmente lo mismo, solo que especificando un modelo de chat con ChatOpenAI y gpt-4o-mini. Creamos una secuencia ejecutable con la plantilla de prompt y el modelo, y la subimos también al hub. Veamos estos prompts en LangSmith: en el prompt `french-rag` vemos nuestra plantilla de prompt de chat. En la secuencia ejecutable vemos también guardada la configuración del modelo.

Para recapitular: hemos visto cómo guardar prompts en el prompt hub. Estos prompts guardados incluyen una lista de mensajes con plantillas, opcionalmente la configuración del modelo y, también opcionalmente, una salida estructurada. Puedes traerlos directamente a tu código y también subirlos desde tu código con el SDK. En el próximo vídeo veremos un caso práctico del playground y el prompt hub usando como ejemplo nuestra aplicación RAG.

</details>

## L3 · Lifecycle

**Ideas clave**
- Flujo completo: de una traza al playground, iterar, probar con repeticiones y dataset, guardar en el hub y traerlo al código.
- El código queda ligado al último commit del prompt.

### Código del notebook (`notebooks/module_3/prompt_engineering_lifecycle.ipynb`)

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

```python
from langsmith import Client

example_dataset = [
    (
        "How do I set up tracing to LangSmith with @traceable?",
        """ 2. Log a trace​\nOnce you've set up your environment, you can call LangChain runnables as normal.\nLangSmith will infer the proper tracing config:\n\nHow to log and view traces to LangSmith | 🦜️🛠️ LangSmith\n\n2. Log a trace​\nOnce you've set up your environment, wrap or decorate the custom functions/SDKs you want to trace.\nLangSmith will then infer the proper tracing config:\n\nSkip to main contentGo to API DocsSearchRegionUSEUGo to AppQuick startObservabilityConceptual GuideHow-to GuidesTracingAnnotate code for tracingToggle tracing on and offUpload files with tracesLog traces to specific projectSet a sampling rate for tracesAdd metadata and tags to tracesImplement distributed tracingAccess the current run (span) within a traced functionLog multimodal tracesLog retriever tracesLog custom LLM tracesPrevent logging of sensitive data in tracesQuery tracesShare or unshare a trace publiclyCompare tracesTrace generator functionsTrace with LangChain (Python and JS/TS)Trace with LangGraph (Python and JS/TS)Trace with Instructor (Python only)Trace with the Vercel AI SDK (JS/TS only)Trace without setting environment variablesTrace using the LangSmith REST APICalculate token-based costs for tracesTroubleshoot trace nesting[Beta] Bulk Exporting Trace DataTrace JS functions in serverless environmentsMonitoring and automationsTutorialsAdd observability to your LLM applicationEvaluationPrompt EngineeringDeployment (LangGraph Cloud)AdministrationSelf-hostingReferenceObservabilityHow-to GuidesTracingAnnotate code for tracingOn this pageAnnotate code for tracing\nThere are several ways to log traces to LangSmith.\ntipIf you are using LangChain (either Python or JS/TS), you can skip this section and go directly to the LangChain-specific instructions.\nUse @traceable / traceable​\nLangSmith makes it easy to log traces with minimal changes to your existing code with the @traceable decorator in Python and traceable function in TypeScript.\nnoteThe LANGSMITH_TRACING environment variable must be set to 'true' in order for traces to be logged to LangSmith, even when using @traceable or traceable. This allows you to toggle tracing on and off without changing your code.Additionally, you will need to set the LANGSMITH_API_KEY environment variable to your API key (see Setup for more information).By default, the traces will be logged to a project named default.\nTo log traces to a different project, see this section. \n\n""",
        "To set up tracing to LangSmith using the `@traceable` decorator in Python, first ensure that you have the `LANGSMITH_TRACING` environment variable set to 'true' and the `LANGSMITH_API_KEY` set to your API key. Then, you can simply decorate your functions like this:\n\n```python\nfrom langsmith import traceable\n\n@traceable\ndef my_function():\n    # Your code here\n    pass\n```\n\nThis will log traces for `my_function` automatically once the necessary environment variables are configured."
    ),
    (
        "How can I use the tracing context manager?",
        """Use the trace context manager (Python only)​\nIn Python, you can use the trace context manager to log traces to LangSmith. This is useful in situations where:\n\nYou want to log traces for a specific block of code.\nYou want control over the inputs, outputs, and other attributes of the trace.\nIt is not feasible to use a decorator or wrapper.\nAny or all of the above.\n\nIn some environments, it is not possible to set environment variables. In these cases, you can set the tracing configuration programmatically.\nRecently changed behaviorDue to a number of asks for finer-grained control of tracing using the trace context manager,\nwe changed the behavior of with trace to honor the LANGSMITH_TRACING environment variable in version 0.1.95 of the Python SDK. You can find more details in the release notes.\nThe recommended way to disable/enable tracing without setting environment variables is to use the with tracing_context context manager, as shown in the example below.\nPythonTypeScriptThe recommended way to do this in Python is to use the tracing_context context manager. This works for both code annotated with traceable and code within the trace context manager.\n\nSkip to main contentGo to API DocsSearchRegionUSEUGo to AppQuick startObservabilityConceptual GuideHow-to GuidesTracingAnnotate code for tracingToggle tracing on and offUpload files with tracesLog traces to specific projectSet a sampling rate for tracesAdd metadata and tags to tracesImplement distributed tracingAccess the current run (span) within a traced functionLog multimodal tracesLog retriever tracesLog custom LLM tracesPrevent logging of sensitive data in tracesQuery tracesShare or unshare a trace publiclyCompare tracesTrace generator functionsTrace with LangChain (Python and JS/TS)Trace with LangGraph (Python and JS/TS)Trace with Instructor (Python only)Trace with the Vercel AI SDK (JS/TS only)Trace without setting environment variablesTrace using the LangSmith REST APICalculate token-based costs for tracesTroubleshoot trace nesting[Beta] Bulk Exporting Trace DataTrace JS functions in serverless environmentsMonitoring and automationsTutorialsAdd observability to your LLM applicationEvaluationPrompt EngineeringDeployment (LangGraph Cloud)AdministrationSelf-hostingReferenceObservabilityHow-to GuidesTracingTroubleshoot trace nestingOn this pageTroubleshoot trace nesting\nWhen tracing with the LangSmith SDK, LangGraph, and LangChain, tracing should automatically propagate the correct context so that code executed within a parent trace will be rendered in the expected location in the UI.\nIf you see a child run go to a separate trace (and appear on the top level), it may be caused by one of the following known \"edge cases\".\nPython​\nThe following outlines common causes for \"split\" traces when building with python.\nContext propagation using asyncio​\nWhen using async calls (especially with streaming) in Python versions < 3.11, you may encounter issues with trace nesting. This is because Python's asyncio only added full support for passing context in version 3.11.\nWhy​\nLangChain and LangSmith SDK use contextvars to propagate tracing information implicitly. In Python 3.11 and above, this works seamlessly. However, in earlier versions (3.8, 3.9, 3.10), asyncio tasks lack proper contextvar support, which can lead to disconnected traces.\nTo resolve​\n\nContext propagation using threading​\nIt's common to start tracing and want to apply some parallelism on child tasks all within a single trace. Python's stdlib ThreadPoolExecutor by default breaks tracing.\nWhy​\nPython's contextvars start empty within new threads. Here are two approaches to handle maintain trace contiguity:\nTo resolve​\n\n\nUsing LangSmith's ContextThreadPoolExecutor\nLangSmith provides a ContextThreadPoolExecutor that automatically handles context propagation:\nfrom langsmith.utils import ContextThreadPoolExecutorfrom langsmith import traceable@traceabledef outer_func():    with ContextThreadPoolExecutor() as executor:        inputs = [1, 2]        r = list(executor.map(inner_func, inputs))@traceabledef inner_func(x):    print(x)outer_func()\n\n\nManually providing the parent run tree\nAlternatively, you can manually pass the parent run tree to the inner function:\nfrom langsmith import traceable, get_current_run_treefrom concurrent.futures import ThreadPoolExecutor@traceabledef outer_func():    rt = get_current_run_tree()    with ThreadPoolExecutor() as executor:        r = list(            executor.map(                lambda x: inner_func(x, langsmith_extra={\"parent\": rt}), [1, 2]            )        )@traceabledef inner_func(x):    print(x)outer_func()\nIn this approach, we use get_current_run_tree() to obtain the current run tree and pass it to the inner function using the langsmith_extra parameter. \n\n """,
        "You can use the tracing context manager by wrapping the code you want to trace with the `with trace_context:` statement. Here's a simple example:\n\n```python\nfrom langsmith import trace_context\n\nwith trace_context:\n    # Your traceable code here\n    print(\"Tracing this block of code.\")\n``` \n\nThis will log traces to LangSmith for the specified code block."
    ),
    (
        "How can I use RunTree?",
        """PythonTypeScriptimport openaifrom langsmith.run_trees import RunTree# This can be a user input to your appquestion = \"Can you summarize this morning's meetings?\"# Create a top-level runpipeline = RunTree(  name=\"Chat Pipeline\",  run_type=\"chain\",  inputs={\"question\": question})# This can be retrieved in a retrieval stepcontext = \"During this morning's meeting, we solved all world conflict.\"messages = [  { \"role\": \"system\", \"content\": \"You are a helpful assistant. Please respond to the user's request only based on the given context.\" },  { \"role\": \"user\", \"content\": f\"Question: {question}\\nContext: {context}\"}]# Create a child runchild_llm_run = pipeline.create_child(  name=\"OpenAI Call\",  run_type=\"llm\",  inputs={\"messages\": messages},)# Generate a completionclient = openai.Client()chat_completion = client.chat.completions.create(  model=\"gpt-4o-mini\", messages=messages)# End the runs and log themchild_llm_run.end(outputs=chat_completion)child_llm_run.postRun()pipeline.end(outputs={\"answer\": chat_completion.choices[0].message.content})pipeline.postRun()import OpenAI from \"openai\";import { RunTree } from \"langsmith\";// This can be a user input to your appconst question = \"Can you summarize this morning's meetings?\";const pipeline = new RunTree({  name: \"Chat Pipeline\",  run_type: \"chain\",  inputs: { question }});await pipeline.postRun();// This can be retrieved in a retrieval stepconst context = \"During this morning's meeting, we solved all world conflict.\";const messages = [  { role: \"system\", content: \"You are a helpful assistant. Please respond to the user's request only based on the given context.\" },  { role: \"user\", content: `Question: ${question}Context: ${context}` }];// Create a child runconst childRun = await pipeline.createChild({  name: \"OpenAI Call\",\n\nPythonTypeScriptimport openaifrom langsmith.run_trees import RunTree# This can be a user input to your appquestion = \"Can you summarize this morning's meetings?\"# Create a top-level runpipeline = RunTree(  name=\"Chat Pipeline\",  run_type=\"chain\",  inputs={\"question\": question})await pipeline.postRun();# This can be retrieved in a retrieval stepcontext = \"During this morning's meeting, we solved all world conflict.\"messages = [  { \"role\": \"system\", \"content\": \"You are a helpful assistant. Please respond to the user's request only based on the given context.\" },  { \"role\": \"user\", \"content\": f\"Question: {question}\\nContext: {context}\"}]# Create a child runchild_llm_run = pipeline.create_child(  name=\"OpenAI Call\",  run_type=\"llm\",  inputs={\"messages\": messages},)# Generate a completionclient = openai.Client()chat_completion = client.chat.completions.create(  model=\"gpt-3.5-turbo\", messages=messages)# End the runs and log themchild_llm_run.end(outputs=chat_completion)child_llm_run.postRun()pipeline.end(outputs={\"answer\": chat_completion.choices[0].message.content})pipeline.postRun()import OpenAI from \"openai\";import { RunTree } from \"langsmith\";// This can be a user input to your appconst question = \"Can you summarize this morning's meetings?\";const pipeline = new RunTree({  name: \"Chat Pipeline\",  run_type: \"chain\",  inputs: { question }});// This can be retrieved in a retrieval stepconst context = \"During this morning's meeting, we solved all world conflict.\";const messages = [  { role: \"system\", content: \"You are a helpful assistant. Please respond to the user's request only based on the given context.\" },  { role: \"user\", content: `Question: ${question}Context: ${context}` }];// Create a child runconst childRun = await pipeline.createChild({  name: \"OpenAI\n\nAlternatively, you can convert LangChain's RunnableConfig to a equivalent RunTree object by using RunTree.fromRunnableConfig or pass the RunnableConfig as the first argument of traceable-wrapped function.\n\nRunTree({  run_type: \"llm\",  name: \"OpenAI Call RunTree\",  inputs: { messages },  tags: [\"my-tag\"],  extra: {metadata: {\"my-key\": \"my-value\"}}})await rt.postRun();const chatCompletion = await client.chat.completions.create({  model: \"gpt-3.5-turbo\",  messages: messages,});// End and submit the runawait rt.end(chatCompletion)await rt.patchRun()from langchain_openai import ChatOpenAIfrom langchain_core.prompts import ChatPromptTemplatefrom langchain_core.output_parsers import StrOutputParserprompt = ChatPromptTemplate.from_messages([(\"system\", \"You are a helpful AI.\"),(\"user\", \"{input}\")])chat_model = ChatOpenAI()output_parser = StrOutputParser()# Tags and metadata can be configured with RunnableConfigchain = (prompt | chat_model | output_parser).with_config({\"tags\": [\"top-level-tag\"], \"metadata\": {\"top-level-key\": \"top-level-value\"}})# Tags and metadata can also be passed at runtimechain.invoke({\"input\": \"What is the meaning of life?\"}, {\"tags\": [\"shared-tags\"], \"metadata\": {\"shared-key\": \"shared-value\"}})import { ChatOpenAI } from \"@langchain/openai\";import { ChatPromptTemplate } from \"@langchain/core/prompts\";import { StringOutputParser } from \"@langchain/core/output_parsers\";const prompt = ChatPromptTemplate.fromMessages([[\"system\", \"You are a helpful AI.\"],[\"user\", \"{input}\"]])const model = new ChatOpenAI({ modelName: \"gpt-3.5-turbo\" });const outputParser = new StringOutputParser();// Tags and metadata can be configured with RunnableConfigconst chain = (prompt.pipe(model).pipe(outputParser)).withConfig({\"tags\": [\"top-level-tag\"], \"metadata\": {\"top-level-key\": \"top-level-value\"}});// Tags and metadata can also be \n\n""",
        "You can use `RunTree` by creating a pipeline where you define its name, type, and inputs. For example:\n\n```python\nfrom langsmith.run_trees import RunTree\n\npipeline = RunTree(name=\"My Pipeline\", run_type=\"chain\", inputs={\"question\": \"Your question here\"})\n```\n\nYou can then create child runs and manage them accordingly within the pipeline."
    ),
]

client = Client()
dataset_name = "Technical Questions"

# Create dataset
dataset = client.create_dataset(
    dataset_name=dataset_name, description="Technical questions about LangSmith"
)

# Prepare inputs and outputs
inputs = [{"question": q, "context": c} for q, c, _ in example_dataset]
outputs = [{"output": o} for _, _, o in example_dataset]

# Create examples in the dataset
client.create_examples(
    inputs=inputs,
    outputs=outputs,
    dataset_id=dataset.id,
)
```

```python
import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders.sitemap import SitemapLoader
from langchain_community.vectorstores import SKLearnVectorStore
from langchain_openai import OpenAIEmbeddings
from langsmith import traceable
from langsmith.client import convert_prompt_to_openai_format
from openai import OpenAI
from typing import List
import nest_asyncio

MODEL_NAME = "gpt-4o-mini"
MODEL_PROVIDER = "openai"
APP_VERSION = 1.0

# TODO: Remove this hard-coded prompt and replace it with Prompt Hub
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
    # TODO: Let's use our prompt pulled from Prompt Hub instead of manually formatting here!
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
    # formatted_prompt = prompt.invoke({"context":formatted_docs, "question": question})
    # messages = convert_prompt_to_openai_format(formatted_prompt)["messages"]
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
question = "How do I set up tracing to LangSmith with @traceable?"
langsmith_rag(question)
```

<details>
<summary><code>notebooks/module_3/app.py</code></summary>

**`notebooks/module_3/app.py`**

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

**Nick:** En este vídeo tomaremos lo aprendido sobre el Playground y el Prompt Hub y lo uniremos con un ejemplo real usando nuestra aplicación RAG. Empecemos directamente en el notebook: es el notebook del ciclo de vida de la ingeniería de prompts. Como siempre, importamos primero las variables de entorno. He movido nuestra aplicación RAG a un archivo `app.py`, así que podemos importarla y hacerle una pregunta: «How do I set up tracing in LangSmith with @traceable?».

Volveremos a este notebook en un momento. Por ahora vayamos a LangSmith y entremos en nuestro proyecto de trazado `langsmith-academy`. Aquí vemos la última traza enviada. Al entrar, vemos otra vez todo el árbol de runs, uno de cuyos componentes es el run `call_openai`. Como recordatorio, registramos este run con tipo de run LLM porque es nuestra invocación de chat real a OpenAI. Desde aquí hacemos clic para ir al playground.

Al saltar al playground, vemos que se ha precargado la información de esta traza: mi prompt de sistema y un mensaje humano que consiste en el contexto y la pregunta. Y a la derecha veo mi salida actual. Primero abstraigamos las variables de contexto y pregunta (convirtámoslas en variables de plantilla). Si lo ejecuto de nuevo, puedo iterar sobre esta pregunta con este contexto. La generación es muy parecida. Una cosa que he notado es que, aunque es una respuesta correcta, no ayuda realmente al usuario: si preguntó cómo configurar el trazado con `traceable`, sería muy útil darle también un ejemplo de código. Iteremos un poco el prompt, añadiendo un fragmento que diga: «siempre que sea posible, proporciona un ejemplo de código Python para ayudar al usuario a empezar». Ejecutemos con el mismo contexto y la misma pregunta. Vemos que conseguí el ejemplo de código, así que quizá este prompt es mejor para este ejemplo. Para estar más seguros, ejecutemos con unas cuantas repeticiones. Al ir pasando por cada repetición, veo que en todas, aunque el código es algo distinto, hay un ejemplo de código, justo lo que quería. En este punto me siento bastante bien con el prompt, pero para estar seguros probémoslo sobre un dataset.

De vuelta en el código, tenemos un fragmento que crea un dataset de preguntas técnicas. Ten en cuenta que este dataset está orientado específicamente al run `call_openai` dentro de nuestro árbol de runs: es un dataset construido para probar el prompt que damos en el paso `call_openai`. Dada una pregunta y unos documentos formateados como cadena, ¿cómo conseguimos la mejor respuesta posible? Es distinto del dataset de pruebas de extremo a extremo con el que trabajamos antes en este curso. Especificamos el nombre `technical questions`, usamos el cliente de LangSmith para crear el dataset y preparamos entradas y salidas de modo que las entradas se componen de la pregunta y el contexto, y la salida es solo la respuesta a la pregunta.

Volvamos a LangSmith y probemos sobre el dataset `technical questions` que acabamos de crear. De vuelta en el playground, seleccionamos ese dataset. Vemos que las entradas contienen un contexto y la pregunta, y que la salida contiene solo la salida de referencia dorada. Probablemente querríamos definir algún evaluador de similitud, pero por ahora basta compararlas lado a lado, ya que solo tenemos tres ejemplos. Ejecutemos sin repeticiones. Vemos que para nuestro ejemplo del run tree damos un ejemplo de código; también para el gestor de contexto, y también para el decorador `traceable`. Tras probar con repeticiones y ahora también sobre este dataset con distintos ejemplos, estoy bastante seguro de que nuestro prompt funciona bien para este caso.

Como hicimos antes, ahora que estamos contentos con el prompt, lo guardamos. Creamos un prompt nuevo llamado `rag_with_code` y lo mantenemos privado por ahora. Una vez guardado, usémoslo en nuestro código: bajamos hasta el final y copiamos este fragmento. De vuelta en el notebook, traemos el prompt. En concreto, no queremos el proveedor del modelo aquí: queremos que el usuario de nuestra aplicación pueda usar el modelo que quiera. Así que por ahora trabajamos solo con la plantilla de prompt de chat. Editemos ahora el código de nuestra aplicación: quitamos este prompt de sistema RAG. En nuestro paso de generar respuesta, en lugar de formatear los mensajes manualmente, quitamos eso y descomentamos estas dos líneas de código. La primera invoca el prompt traído con las variables de contexto y pregunta, y esto lo formatea. Después tomamos esa lista de mensajes, la pasamos por esta utilidad conversora, que nos devuelve una lista de mensajes en formato OpenAI, y la pasamos a nuestra función `call_openai`, que finalmente conecta con el cliente de OpenAI. Probemos este prompt nuevo. Vemos en la salida un ejemplo de código simple.

Ahora que nuestro código está conectado al prompt hub, si vuelvo a la interfaz de LangSmith y sigo editando e iterando sobre este prompt, haciendo commits nuevos, mi código reflejaría el último commit, lo cual es bastante potente: ya no tengo que cambiar mi código cada vez que actualizo el prompt.

Para recapitular: hemos recorrido un ejemplo de extremo a extremo donde usamos el playground y el prompt hub para ayudar a iterar sobre un prompt concreto dentro de nuestra aplicación.

</details>

## L4 · Polly

**Ideas clave**
- Polly es el asistente de LangSmith (agente LLM) para escribir/editar prompts, herramientas y esquemas, y para responder dudas sobre la plataforma.
- Puede editar solo una parte seleccionada del prompt y optimizarlo con un botón.

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo, corregido errores evidentes de reconocimiento automático y omitido los pasajes tachados con `~` (restos de edición del propio archivo).

**Nick:** En este vídeo hablaremos de **Polly** en LangSmith. A pesar de la importancia del prompting para el éxito de las aplicaciones LLM, las herramientas para la ingeniería de prompts siguen siendo limitadas. Polly es nuestra respuesta. Polly usa un agente LLM para ayudarte a mejorar tus prompts, lo cual es bastante meta.

Vayamos a LangSmith y echemos un vistazo rápido. Estamos en la interfaz del playground. Accedemos a Polly haciendo clic en el icono del pájaro en la esquina inferior derecha. Polly es nuestro asistente de LangSmith. Puede ser una forma útil de experimentar y desarrollar prompts, herramientas y esquemas de salida. Además, Polly puede responder preguntas sobre LangSmith, explicar conceptos y ayudar con depuración, trazado, datasets, evaluaciones y más. Se puede acceder a ella desde casi cualquier lugar de LangSmith, pero por ahora veamos cómo ayuda a desarrollar prompts en el playground.

Reescribamos nuestro prompt `pirate-friend` usando Polly. Hay una interfaz de chat donde los usuarios pueden pedir al agente que escriba, actualice o comente prompts existentes. Primero fijamos el LLM del agente en lo último de OpenAI. Pidamos al agente que dé a nuestro chatbot la personalidad de un pirata. Vemos que el prompt se ha actualizado en el playground. Hay un botón dedicado en la interfaz del playground que hace que Polly optimice tu prompt.

Además de pedir ediciones directamente, también puedes pedir feedback de forma genérica. Si no estás seguro de la calidad de un prompt, simplemente pregunta: «¿Cómo mejorarías este prompt?». Vemos que el agente ofrece sugerencias de algunas actualizaciones, y luego podemos seguir con órdenes para hacer las actualizaciones que queramos. También puedes editar el prompt manualmente en el playground. Añadamos una personalidad más específica: que nuestro pirata perdió una pierna luchando contra un enorme Kraken.

Volviendo a Polly, quiero mostrar que también podemos pedir a nuestro agente LLM que edite solo una parte concreta del prompt. Veamos si podemos cambiar este ejemplo para que hable de una batalla. Vemos que el ejemplo ahora trata de una batalla feroz con cañones rugientes y mástiles astillados. También quiero que el agente genere una variable de plantilla dentro del ejemplo: en este caso, el nombre del pirata. Hagamos ahora la pregunta, y llamemos a nuestro pirata Polly. Vemos que nuestro prompt de sistema es una mezcla del prompt que Polly generó y nuestras propias ediciones, y que respondimos correctamente a la pregunta.

Si tienes varios usuarios escribiendo prompts e iterando juntos sobre tu aplicación, es importante añadir formas sencillas de mantener la consistencia. Igual que ejecutamos comprobaciones de estilo y rendimiento sobre nuestro código antes de subirlo a GitHub, podemos querer hacer lo mismo con los prompts: estandarizar la complejidad del lenguaje, la longitud del prompt, la gramática, el formato, etc. Puedes intentar especificarlos individualmente a Polly o, como vimos antes, pulsar el botón *Optimize my prompt* para que Polly mejore el prompt con buenas prácticas. Conviene también guardar sobre la marcha si te gusta lo que tienes en algún punto.

Para recapitular: Polly empodera a los usuarios en su ciclo de vida de ingeniería de prompts. Podemos aprovechar los LLM para ayudarnos a escribir mejores prompts según nuestros propios requisitos específicos.

*(Nota: el transcrito original contiene pasajes tachados con `~` sobre el lienzo (canvas) del prompt, la vista de diferencias (diff) y las «acciones rápidas» (quick actions) reutilizables en todo el espacio de trabajo. Se han omitido de la traducción por ser restos de edición del vídeo.)*

</details>

---

## Tabla resumen

| Lección | Idea central |
|---|---|
| L1 · Playground | Itera prompts/plantillas con variables; cambia de modelo y proveedor, hiperparámetros, esquema de salida y herramientas. |
| L2 · Prompt Hub | Versionado de plantillas (mensajes + configuración de modelo + esquema) con commits. |
| L3 · Lifecycle | Flujo completo: de una traza al playground, iterar, probar con repeticiones y dataset, guardar en el hub y traerlo al código. |
| L4 · Polly | Polly es el asistente de LangSmith (agente LLM) para escribir/editar prompts, herramientas y esquemas, y para responder dudas sobre la plataforma. |

## Checklist

- [ ] L1 · Playground
- [ ] L2 · Prompt Hub
- [ ] L3 · Lifecycle
- [ ] L4 · Polly

## Siguiente

Módulo 4 · Feedback y anotación.

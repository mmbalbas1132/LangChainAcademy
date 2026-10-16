# Módulo 4 · Construyendo tu asistente

> **Curso:** Introduction to LangGraph - Python (LangChain Academy)
> **Fuentes:** vídeos, notebooks del repositorio `langchain-ai/langchain-academy` (carpeta `module-4/`), transcripciones oficiales (`Course-Transcripts.txt`) y página del curso (https://academy.langchain.com/courses/take/intro-to-langgraph).
> **Nota de fidelidad:** el código es el de los notebooks del repositorio, **sin modificar**. Los resúmenes salen de los vídeos y notebooks; las transcripciones están traducidas al español. Si algo no estaba disponible (p. ej. vídeos de introducción sin transcripción) se indica expresamente.

## Introducción

Paralelización, subgrafos, map-reduce y el asistente de investigación. El vídeo de introducción del módulo no tiene transcripción en el archivo oficial.

## Índice

| Lección | Tema | Notebook |
|---|---|---|
| L1 | Parallelization | `module-4/parallelization.ipynb` |
| L2 | Sub-graphs | `module-4/sub-graph.ipynb` |
| L3 | Map-reduce | `module-4/map-reduce.ipynb` |
| L4 | Research Assistant | `module-4/research-assistant.ipynb` |

---

## L1 · Parallelization

**Objetivos**
- Ejecutar nodos en paralelo (fan-out / fan-in).

**Qué dice el vídeo**

Se ejecutan nodos en paralelo y se combinan sus resultados con reductores.

**Ideas clave**
- Los reductores permiten escribir en la misma clave desde ramas paralelas.

**Código del notebook**

```python
%%capture --no-stderr
%pip install -U  langgraph langchain-tavily wikipedia langchain_openai langchain_community langgraph_sdk
```

```python
import os, getpass

def _set_env(var: str):
    if not os.environ.get(var):
        os.environ[var] = getpass.getpass(f"{var}: ")

_set_env("OPENAI_API_KEY")
```

```python
from IPython.display import Image, display

from typing import Any, List
from typing_extensions import TypedDict

from langgraph.graph import StateGraph, START, END

class State(TypedDict):
    # Note, no reducer function. 
    state: List[str]

class ReturnNodeValue:
    def __init__(self, node_secret: str):
        self._value = node_secret

    def __call__(self, state: State) -> Any:
        print(f"Adding {self._value} to {state['state']}")
        return {"state": [self._value]}

# Add nodes
builder = StateGraph(State)

# Initialize each node with node_secret 
builder.add_node("a", ReturnNodeValue("I'm A"))
builder.add_node("b", ReturnNodeValue("I'm B"))
builder.add_node("c", ReturnNodeValue("I'm C"))
builder.add_node("d", ReturnNodeValue("I'm D"))

# Flow
builder.add_edge(START, "a")
builder.add_edge("a", "b")
builder.add_edge("b", "c")
builder.add_edge("c", "d")
builder.add_edge("d", END)
graph = builder.compile()

display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
graph.invoke({"state": []})
```

```python
builder = StateGraph(State)

# Initialize each node with node_secret 
builder.add_node("a", ReturnNodeValue("I'm A"))
builder.add_node("b", ReturnNodeValue("I'm B"))
builder.add_node("c", ReturnNodeValue("I'm C"))
builder.add_node("d", ReturnNodeValue("I'm D"))

# Flow
builder.add_edge(START, "a")
builder.add_edge("a", "b")
builder.add_edge("a", "c")
builder.add_edge("b", "d")
builder.add_edge("c", "d")
builder.add_edge("d", END)
graph = builder.compile()

display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
from langgraph.errors import InvalidUpdateError
try:
    graph.invoke({"state": []})
except InvalidUpdateError as e:
    print(f"An error occurred: {e}")
```

```python
import operator
from typing import Annotated

class State(TypedDict):
    # The operator.add reducer fn makes this append-only
    state: Annotated[list, operator.add]

# Add nodes
builder = StateGraph(State)

# Initialize each node with node_secret 
builder.add_node("a", ReturnNodeValue("I'm A"))
builder.add_node("b", ReturnNodeValue("I'm B"))
builder.add_node("c", ReturnNodeValue("I'm C"))
builder.add_node("d", ReturnNodeValue("I'm D"))

# Flow
builder.add_edge(START, "a")
builder.add_edge("a", "b")
builder.add_edge("a", "c")
builder.add_edge("b", "d")
builder.add_edge("c", "d")
builder.add_edge("d", END)
graph = builder.compile()

display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
graph.invoke({"state": []})
```

```python
builder = StateGraph(State)

# Initialize each node with node_secret 
builder.add_node("a", ReturnNodeValue("I'm A"))
builder.add_node("b", ReturnNodeValue("I'm B"))
builder.add_node("b2", ReturnNodeValue("I'm B2"))
builder.add_node("c", ReturnNodeValue("I'm C"))
builder.add_node("d", ReturnNodeValue("I'm D"))

# Flow
builder.add_edge(START, "a")
builder.add_edge("a", "b")
builder.add_edge("a", "c")
builder.add_edge("b", "b2")
builder.add_edge(["b2", "c"], "d")
builder.add_edge("d", END)
graph = builder.compile()

display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
graph.invoke({"state": []})
```

```python
def sorting_reducer(left, right):
    """ Combines and sorts the values in a list"""
    if not isinstance(left, list):
        left = [left]

    if not isinstance(right, list):
        right = [right]
    
    return sorted(left + right, reverse=False)

class State(TypedDict):
    # sorting_reducer will sort the values in state
    state: Annotated[list, sorting_reducer]

# Add nodes
builder = StateGraph(State)

# Initialize each node with node_secret 
builder.add_node("a", ReturnNodeValue("I'm A"))
builder.add_node("b", ReturnNodeValue("I'm B"))
builder.add_node("b2", ReturnNodeValue("I'm B2"))
builder.add_node("c", ReturnNodeValue("I'm C"))
builder.add_node("d", ReturnNodeValue("I'm D"))

# Flow
builder.add_edge(START, "a")
builder.add_edge("a", "b")
builder.add_edge("a", "c")
builder.add_edge("b", "b2")
builder.add_edge(["b2", "c"], "d")
builder.add_edge("d", END)
graph = builder.compile()

display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
graph.invoke({"state": []})
```

```python
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(model="gpt-4o", temperature=0)
```

```python
class State(TypedDict):
    question: str
    answer: str
    context: Annotated[list, operator.add]
```

```python
import os, getpass
def _set_env(var: str):
    if not os.environ.get(var):
        os.environ[var] = getpass.getpass(f"{var}: ")
_set_env("TAVILY_API_KEY")
```

```python
from langchain_core.messages import HumanMessage, SystemMessage

from langchain_community.document_loaders import WikipediaLoader
from langchain_tavily import TavilySearch  # updated since filming

def search_web(state):
    
    """ Retrieve docs from web search """

    # Search
    tavily_search = TavilySearch(max_results=3)
    data = tavily_search.invoke({"query": state['question']})
    search_docs = data.get("results", data)

     # Format
    formatted_search_docs = "\n\n---\n\n".join(
        [
            f'<Document href="{doc["url"]}">\n{doc["content"]}\n</Document>'
            for doc in search_docs
        ]
    )

    return {"context": [formatted_search_docs]} 

def search_wikipedia(state):
    
    """ Retrieve docs from wikipedia """

    # Search
    search_docs = WikipediaLoader(query=state['question'], 
                                  load_max_docs=2).load()

     # Format
    formatted_search_docs = "\n\n---\n\n".join(
        [
            f'<Document source="{doc.metadata["source"]}" page="{doc.metadata.get("page", "")}">\n{doc.page_content}\n</Document>'
            for doc in search_docs
        ]
    )

    return {"context": [formatted_search_docs]} 

def generate_answer(state):
    
    """ Node to answer a question """

    # Get state
    context = state["context"]
    question = state["question"]

    # Template
    answer_template = """Answer the question {question} using this context: {context}"""
    answer_instructions = answer_template.format(question=question, 
                                                       context=context)    
    
    # Answer
    answer = llm.invoke([SystemMessage(content=answer_instructions)]+[HumanMessage(content=f"Answer the question.")])
      
    # Append it to state
    return {"answer": answer}

# Add nodes
builder = StateGraph(State)

# Initialize each node with node_secret 
builder.add_node("search_web",search_web)
builder.add_node("search_wikipedia", search_wikipedia)
builder.add_node("generate_answer", generate_answer)

# Flow
builder.add_edge(START, "search_wikipedia")
builder.add_edge(START, "search_web")
builder.add_edge("search_wikipedia", "generate_answer")
builder.add_edge("search_web", "generate_answer")
builder.add_edge("generate_answer", END)
graph = builder.compile()

display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
result = graph.invoke({"question": "How were Nvidia's Q2 2025 earnings"})
result['answer'].content
```

```python
if 'google.colab' in str(get_ipython()):
    raise Exception("Unfortunately LangSmith Studio is currently not supported on Google Colab")
```

```python
from langgraph_sdk import get_client
client = get_client(url="http://127.0.0.1:2024")
```

```python
thread = await client.threads.create()
input_question = {"question": "How were Nvidia Q2 2025 earnings?"}
async for event in client.runs.stream(thread["thread_id"], 
                                      assistant_id="parallelization", 
                                      input=input_question, 
                                      stream_mode="values"):
    # Check if answer has been added to state  
    if event.data is not None:
        answer = event.data.get('answer', None)
        if answer:
            print(answer['content'])
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** En el módulo tres profundizamos en los flujos de *human-in-the-loop*. Hablamos de tres casos de uso populares: la aprobación humana de ciertas acciones de un agente, como el uso de herramientas; la depuración mediante cosas como el viaje en el tiempo, donde puedes volver atrás y reproducir o bifurcar estados anteriores; y la edición del estado. Ahora pasamos a un nuevo módulo que une estos temas con otros relacionados con la controlabilidad y los flujos multiagente. Construiremos todo esto en un asistente de investigación multiagente bastante interesante que reunirá todos los aspectos del curso. Para empezar hablaremos de algunos temas de controlabilidad, y empezamos por la **paralelización**.

La idea principal: expandir (*fan-out*) y reunir (*fan-in*) es algo que a menudo queremos hacer en los grafos. Defino un grafo muy simple, un flujo lineal A, B, C, D. Tengo una única clave de estado y, si lo ejecuto, al ir de A a B a C a D simplemente sobrescribimos el estado en cada nodo; es simple y ya lo hemos comentado. Ahora digamos que queremos ejecutar, por ejemplo, B y C en el mismo paso. Construimos un grafo que lo haga: solo hay que crear una arista de A a B y de A a C, y luego de B a D, de C a D, y de D a `END`. Esto hace *fan-out* y *fan-in*: expandimos desde A. Lo dibujamos: ejecutamos A como un paso, B y C juntos en el mismo paso del grafo, y D como un tercer paso. Lo ejecuto capturando los posibles errores para destacar algo interesante. Ocurre un error: la clave de estado «solo puede recibir un valor por paso». B y C intentan actualizar el estado en el mismo paso, lo cual es ambiguo: ambos escriben simultáneamente en el mismo canal o clave del estado, y el grafo no sabe cuál conservar. Esto trae un punto importante sobre la paralelización: si ejecutas ciertos nodos en el mismo paso (es decir, en paralelo) y escriben en el mismo canal o clave, necesitas un *reducer* capaz de agregar esas actualizaciones. Hablamos mucho de los *reducers* personalizados y de los *reducers* en general. Hagamos algo simple: definimos el estado con un *reducer* que simplemente añade las actualizaciones a una lista, y dibujamos el mismo grafo: *fan-out* y luego *fan-in*. Ahora los nodos B y C actualizarán esa clave de estado, pero como tenemos un *reducer*, todas las actualizaciones se añadirán a la lista. Lo probamos: obtenemos una lista de elementos y podemos ejecutar B y C en paralelo porque, aunque escriben en el mismo canal o clave, tenemos un *reducer* que maneja esas actualizaciones y las añade a la lista. Punto clave: cuando haces operaciones de nodos en paralelo y escribes en la misma clave o canal de tu estado, ten mucho cuidado y asegúrate de usar un *reducer* capaz de manejar esas actualizaciones simultáneas.

Veamos otra arquitectura común en paralelización. Dibujamos un grafo modificado ligeramente con dos ramas: una con dos pasos y la otra solo con uno. Aunque B y C se ejecutarán aproximadamente a la vez (son el primer paso de cada rama), esperaremos a ejecutar D hasta que todo en la otra rama esté completado. Vemos el estado final de la lista: primero A escribe en el estado, luego B, luego C y después B2. Aunque ejecutamos C, no ejecutamos D: esperamos a que todo en la otra rama termine, porque B, B2 y C se ejecutan como parte del mismo paso global. Así que B, C y B2 se actualizan antes de que D actualice el estado. Es importante recordar que, con paralelización, estas ramas paralelas de tu grafo se ejecutan como parte del mismo paso y esperamos a que todas terminen antes de ejecutar D, donde confluyen. Miramos el estado tras ejecutar el grafo: A, B, C, B2 y luego D. Podrías preguntar por qué C viene antes que B2, si se ejecutan como parte del mismo paso. La respuesta: el orden de las actualizaciones lo fija el grafo; LangGraph decide cómo ordenar esas actualizaciones dentro del mismo paso y no tienes control sobre ello. Pero ¿y si queremos personalizarlo? Es fácil con un *reducer* personalizado: definimos un *reducer* que simplemente ordene los valores de nuestro estado tras cada actualización: realizamos la concatenación y luego ordenamos los valores de la lista. Recordemos que el orden anterior era B, C y luego B2; definimos el mismo grafo, lo ejecutamos y ahora vemos A, B, B2, C, D, porque nuestro *reducer* ordena los valores a medida que se añaden. Aunque por defecto no tenemos la capacidad de controlar el orden de estas actualizaciones dentro del mismo paso, aquí sí, si suministramos un *reducer* que controle o gestione el orden de esas actualizaciones.

Juntemos todo en un ejemplo realista que usaremos también más adelante, un pequeño precursor. Defino un LLM (OpenAI, como siempre, pero puedes usar el modelo que quieras) y un grafo muy simple. Mi estado tendrá `question`, `answer` y `context`; verás que `context` es una lista y tengo el operador de suma (`add`), lo que significa que añadiremos a ella: una pista de que `context` es probablemente donde voy a escribir desde mis nodos paralelos. Defino dos herramientas de búsqueda distintas. Una, `search_web`, con `tavily_search`: un servicio de búsqueda muy útil; defines tu `TAVILY_API_KEY`, y lo usamos con una pregunta del estado del grafo, obtenemos documentos y los formateamos y escribimos de vuelta en `context` del estado, como lista (de nuevo, nuestra clave es una lista). Hacemos lo mismo con Wikipedia: definimos `WikipediaLoader`, lo llamamos con la pregunta y formateamos la salida directamente en `context`. Estos dos nodos escribirán en la misma clave de nuestro estado, y está bien porque nuestra clave tiene un *reducer* y los ejecutamos en paralelo. Luego pasamos a `answer`, que toma el contexto y responde la pregunta basándose en él. Dibujamos el grafo: empezamos, buscamos en la web, buscamos en Wikipedia (en paralelo), escribimos ambos resultados en la misma clave `context`, y la generación de respuesta toma de `context` y de `question`, formatea un prompt con ellos, lo pasa a un LLM, obtiene una respuesta y la escribe de vuelta en el estado. Lo ejecuto fácilmente: preguntamos sobre Nvidia, la empresa de GPU, y vemos el resultado. Es un buen caso de uso práctico de paralelización: por ejemplo, recuperar información de varias fuentes y agregarla en una clave concreta (aquí `context`) para usarla luego en la generación de respuestas con un LLM.

Interactuemos con este grafo mediante la API de LangGraph. Tenemos nuestro grafo con paralelización desplegado localmente en Studio. Podemos interactuar mediante el SDK; solo aplicamos la URL y el `assistant_id`. Pasamos preguntas como antes, creamos un nuevo hilo. Y recuerda que cada evento que ejecutamos con `stream` tiene un objeto `data`, que es el estado. Mientras iteramos por nuestro grafo y produce actualizaciones de estado, obtenemos `answer` y solo devolvemos `answer`; es lo único que nos importa (no devolvemos actualizaciones intermedias; podríamos imprimir lo que se añade a `context`, pero imprimimos solo la respuesta final). Lo ejecutamos y ahí está la respuesta. También podemos verlo en Studio para ver algunas salidas intermedias. Aquí está nuestro grafo; abro las entradas y pregunto «¿Cómo fueron los resultados de Nvidia en 2024?». Vemos que vamos a cada una de nuestras fuentes: hacemos la búsqueda web y buscamos en Wikipedia. Genial: obtenemos mucha información en nuestro contexto y la respuesta final.

</details>

---

## L2 · Sub-graphs

**Objetivos**
- Componer grafos como subgrafos.

**Qué dice el vídeo**

Se usan subgrafos con claves de estado solapadas y esquema de salida.

**Ideas clave**
- Los subgrafos comparten claves con el padre.

**Código del notebook**

```python
%%capture --no-stderr
%pip install -U  langgraph
```

```python
import os, getpass

def _set_env(var: str):
    if not os.environ.get(var):
        os.environ[var] = getpass.getpass(f"{var}: ")

_set_env("LANGSMITH_API_KEY")
os.environ["LANGSMITH_TRACING"] = "true"
os.environ["LANGSMITH_PROJECT"] = "langchain-academy"
```

```python
from operator import add
from typing_extensions import TypedDict
from typing import List, Optional, Annotated

# The structure of the logs
class Log(TypedDict):
    id: str
    question: str
    docs: Optional[List]
    answer: str
    grade: Optional[int]
    grader: Optional[str]
    feedback: Optional[str]
```

```python
from IPython.display import Image, display
from langgraph.graph import StateGraph, START, END

# Failure Analysis Sub-graph
class FailureAnalysisState(TypedDict):
    cleaned_logs: List[Log]
    failures: List[Log]
    fa_summary: str
    processed_logs: List[str]

class FailureAnalysisOutputState(TypedDict):
    fa_summary: str
    processed_logs: List[str]

def get_failures(state):
    """ Get logs that contain a failure """
    cleaned_logs = state["cleaned_logs"]
    failures = [log for log in cleaned_logs if "grade" in log]
    return {"failures": failures}

def generate_summary(state):
    """ Generate summary of failures """
    failures = state["failures"]
    # Add fxn: fa_summary = summarize(failures)
    fa_summary = "Poor quality retrieval of Chroma documentation."
    return {"fa_summary": fa_summary, "processed_logs": [f"failure-analysis-on-log-{failure['id']}" for failure in failures]}

fa_builder = StateGraph(state_schema=FailureAnalysisState,output_schema=FailureAnalysisOutputState)
fa_builder.add_node("get_failures", get_failures)
fa_builder.add_node("generate_summary", generate_summary)
fa_builder.add_edge(START, "get_failures")
fa_builder.add_edge("get_failures", "generate_summary")
fa_builder.add_edge("generate_summary", END)

graph = fa_builder.compile()
display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
# Summarization subgraph
class QuestionSummarizationState(TypedDict):
    cleaned_logs: List[Log]
    qs_summary: str
    report: str
    processed_logs: List[str]

class QuestionSummarizationOutputState(TypedDict):
    report: str
    processed_logs: List[str]

def generate_summary(state):
    cleaned_logs = state["cleaned_logs"]
    # Add fxn: summary = summarize(generate_summary)
    summary = "Questions focused on usage of ChatOllama and Chroma vector store."
    return {"qs_summary": summary, "processed_logs": [f"summary-on-log-{log['id']}" for log in cleaned_logs]}

def send_to_slack(state):
    qs_summary = state["qs_summary"]
    # Add fxn: report = report_generation(qs_summary)
    report = "foo bar baz"
    return {"report": report}

qs_builder = StateGraph(QuestionSummarizationState,output_schema=QuestionSummarizationOutputState)
qs_builder.add_node("generate_summary", generate_summary)
qs_builder.add_node("send_to_slack", send_to_slack)
qs_builder.add_edge(START, "generate_summary")
qs_builder.add_edge("generate_summary", "send_to_slack")
qs_builder.add_edge("send_to_slack", END)

graph = qs_builder.compile()
display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
# Entry Graph
class EntryGraphState(TypedDict):
    raw_logs: List[Log]
    cleaned_logs: Annotated[List[Log], add] # This will be USED BY in BOTH sub-graphs
    fa_summary: str # This will only be generated in the FA sub-graph
    report: str # This will only be generated in the QS sub-graph
    processed_logs:  Annotated[List[int], add] # This will be generated in BOTH sub-graphs
```

```python
# Entry Graph
class EntryGraphState(TypedDict):
    raw_logs: List[Log]
    cleaned_logs: List[Log]
    fa_summary: str # This will only be generated in the FA sub-graph
    report: str # This will only be generated in the QS sub-graph
    processed_logs:  Annotated[List[int], add] # This will be generated in BOTH sub-graphs

def clean_logs(state):
    # Get logs
    raw_logs = state["raw_logs"]
    # Data cleaning raw_logs -> docs 
    cleaned_logs = raw_logs
    return {"cleaned_logs": cleaned_logs}

entry_builder = StateGraph(EntryGraphState)
entry_builder.add_node("clean_logs", clean_logs)
entry_builder.add_node("question_summarization", qs_builder.compile())
entry_builder.add_node("failure_analysis", fa_builder.compile())

entry_builder.add_edge(START, "clean_logs")
entry_builder.add_edge("clean_logs", "failure_analysis")
entry_builder.add_edge("clean_logs", "question_summarization")
entry_builder.add_edge("failure_analysis", END)
entry_builder.add_edge("question_summarization", END)

graph = entry_builder.compile()

from IPython.display import Image, display

# Setting xray to 1 will show the internal structure of the nested graph
display(Image(graph.get_graph(xray=1).draw_mermaid_png()))
```

```python
# Dummy logs
question_answer = Log(
    id="1",
    question="How can I import ChatOllama?",
    answer="To import ChatOllama, use: 'from langchain_community.chat_models import ChatOllama.'",
)

question_answer_feedback = Log(
    id="2",
    question="How can I use Chroma vector store?",
    answer="To use Chroma, define: rag_chain = create_retrieval_chain(retriever, question_answer_chain).",
    grade=0,
    grader="Document Relevance Recall",
    feedback="The retrieved documents discuss vector stores in general, but not Chroma specifically",
)

raw_logs = [question_answer,question_answer_feedback]
graph.invoke({"raw_logs": raw_logs})
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Estamos construyendo hacia un asistente de investigación multiagente que reúne todos los módulos de este curso. Para construirlo acabamos de cubrir la paralelización, un tema importante de controlabilidad, y ahora cubriremos los **subgrafos** (*sub-graphs*), otro tema importante de controlabilidad. Los subgrafos permiten crear y gestionar estados distintos en partes distintas de tu grafo, algo muy útil para sistemas multiagente, como equipos de agentes que tienen su propio estado.

Consideremos un ejemplo de juguete: un sistema que acepta *logs* y hace dos cosas separadas: los resume y encuentra modos de fallo en ellos. Quiero realizar estas dos operaciones en dos subgrafos separados. Lo clave es entender cómo se conecta o comunica el grafo padre (en mi caso, el grafo de entrada) con los dos subgrafos en cuanto a estado, y de igual modo cómo se comunican los subgrafos de vuelta con el grafo padre. En resumen, esto se hace con **claves solapadas** (*overlapping keys*). Ese es el concepto clave. En el ejemplo de abajo, mi grafo de entrada o padre tiene una clave `docs`; quiero que ambos subgrafos tengan acceso a `docs`, así que solo añado esa clave al estado de cada subgrafo. Quiero que mi padre también acceda a los informes de cada subgrafo para poder devolverlos al final; solo necesito tener las claves de informe presentes en el estado del padre. Los subgrafos pueden tener sus propias claves de estado, como `summary` o `failures`, que no nos interesan en el estado global del padre; pero mientras las claves que quiero comunicar entre el padre y los subgrafos estén presentes en ambos sitios, pueden hablar eficazmente. En este caso, `docs` quiero comunicarlo a mis subgrafos: basta con que la clave se solape. Y quiero que el informe de resumen y el informe de fallos sean accesibles para mi padre: basta con que esas claves se solapen. Esa es la idea clave en la construcción de subgrafos, y la recorremos en detalle.

Hagámoslo concreto. Primero defino cómo es un *log*: un `TypedDict`, simple. Ahora defino mis subgrafos. Aquí está mi subgrafo de análisis de fallos, con algo de estado, y especifico un esquema de salida para el estado (veremos por qué es interesante luego, aunque ya lo comentamos en una sección anterior). Esto simplemente fija el esquema de salida del subgrafo: solo contendrá la información que realmente me interesa devolver al usuario al final. El estado contiene toda la información interna que quiero tener disponible en este subgrafo. Lo dibujamos: es muy simple. Obtenemos los fallos, generamos un resumen, terminamos; son funciones de juguete, no importa, solo ilustran los conceptos (una función de juguete que toma los *logs* y aísla los fallos, y luego mira los fallos y genera un resumen). Ese es nuestro subgrafo de análisis de fallos. También tenemos el subgrafo de resumen: de nuevo definimos nuestro estado de resumen y nuestro estado de salida de resumen; tenemos `generate_summary` (otro nodo de juguete: «se generó un resumen», escribe en `summary`) y `send_to_slack` (otra función de juguete que envía a Slack). Lo dibujamos.

Para añadir estos subgrafos a nuestro grafo padre, primero definimos el estado del grafo padre. Verás algo interesante: aquí está nuestra entrada, aquí están los `cleaned_logs`, que se pasarán a nuestros subgrafos; esto es lo que queremos devolver al usuario. Este resumen de análisis de fallos se produce en el subgrafo de análisis de fallos; este informe se produce en el subgrafo de resumen de preguntas; `processed_logs` los producen ambos subgrafos, así que aquí quiero un *reducer* porque ambos subgrafos escriben en la misma clave `processed_logs`. Ahora algo raro: ¿por qué `cleaned_logs` tiene un *reducer*? Es solo la entrada de cada subgrafo. Volvamos a mirar los subgrafos: ambos usan `cleaned_logs`, que es simplemente una lista de *logs*, lo cual tiene sentido: recibimos los *logs* en nuestro grafo de entrada y se los pasamos a ambos subgrafos. Pero ¿por qué hace falta el *reducer* aquí? El punto interesante es que el estado de salida de ambos subgrafos contendrá todas sus claves, aunque no se hayan modificado. No estamos modificando ni devolviendo explícitamente `cleaned_logs`, no lo actualizamos explícitamente, pero está presente en el estado de cada subgrafo y cada subgrafo lo devolverá a nuestro grafo de entrada. Por eso, a menos que haya un *reducer*, puede producirse una colisión en nuestra clave o canal de estado. Hay una forma muy simple de abordarlo: usar los esquemas de estado de salida. Si volvemos a nuestros subgrafos, definimos este estado de salida, que no contiene `cleaned_logs`; igual aquí arriba, no contiene `cleaned_logs`. Y como usamos este esquema de salida que no contiene `cleaned_logs`, no esperamos ningún problema. Por supuesto, ambos devuelven `processed_logs`: ambos escribirán en esa clave concreta, pero está bien porque `processed_logs` tiene un *reducer*. Así hay que pensarlo: al definir el estado de salida y el estado global del grafo de entrada, `cleaned_logs` no necesita un *reducer* porque no está presente en el esquema de salida de cada subgrafo. Añadimos un nodo simple `clean_logs` y lo juntamos todo: empezamos, vamos a `clean_logs`, ejecutamos ambos subgrafos en paralelo y terminamos. Lo probamos con dos *logs* ficticios: lo pasamos y todo funciona.

Una de las ventajas de los subgrafos es que hacen tus trazas mucho más legibles, en particular si tienes grafos grandes con muchos subcomponentes importantes. Lo muestro en LangSmith: miro la traza de este subgrafo y se ve algo agradable de inmediato: los dos subgrafos están encapsulados y son plegables. Puedo abrirlos y ver qué ocurre por debajo, los distintos pasos de este subgrafo, y lo mismo con el segundo, pero están contenidos de forma ordenada. Si imaginas un sistema complejo con muchos componentes, puedes colapsar fácilmente los subgrafos comunes y abrirlos para profundizar, y cerrarlos cuando quieres mirar otras partes del sistema. Hace tus trazas mucho más legibles cuando trabajas con grafos grandes y complejos.

</details>

---

## L3 · Map-reduce

**Objetivos**
- Aplicar map-reduce con la API `Send`.

**Qué dice el vídeo**

Se reparte el trabajo entre ramas dinámicas y se combinan los resultados.

**Ideas clave**
- `Send` crea ramas dinámicas.

**Código del notebook**

```python
%%capture --no-stderr
%pip install -U langchain_openai langgraph
```

```python
import os, getpass

def _set_env(var: str):
    if not os.environ.get(var):
        os.environ[var] = getpass.getpass(f"{var}: ")

_set_env("OPENAI_API_KEY")
```

```python
_set_env("LANGSMITH_API_KEY")
os.environ["LANGSMITH_TRACING"] = "true"
os.environ["LANGSMITH_PROJECT"] = "langchain-academy"
```

```python
from langchain_openai import ChatOpenAI

# Prompts we will use
subjects_prompt = """Generate a list of 3 sub-topics that are all related to this overall topic: {topic}."""
joke_prompt = """Generate a joke about {subject}"""
best_joke_prompt = """Below are a bunch of jokes about {topic}. Select the best one! Return the ID of the best one, starting 0 as the ID for the first joke. Jokes: \n\n  {jokes}"""

# LLM
model = ChatOpenAI(model="gpt-4o", temperature=0)
```

```python
import operator
from typing import Annotated
from typing_extensions import TypedDict
from pydantic import BaseModel

class Subjects(BaseModel):
    subjects: list[str]

class BestJoke(BaseModel):
    id: int
    
class OverallState(TypedDict):
    topic: str
    subjects: list
    jokes: Annotated[list, operator.add]
    best_selected_joke: str
```

```python
def generate_topics(state: OverallState):
    prompt = subjects_prompt.format(topic=state["topic"])
    response = model.with_structured_output(Subjects).invoke(prompt)
    return {"subjects": response.subjects}
```

```python
from langgraph.types import Send
def continue_to_jokes(state: OverallState):
    return [Send("generate_joke", {"subject": s}) for s in state["subjects"]]
```

```python
class JokeState(TypedDict):
    subject: str

class Joke(BaseModel):
    joke: str

def generate_joke(state: JokeState):
    prompt = joke_prompt.format(subject=state["subject"])
    response = model.with_structured_output(Joke).invoke(prompt)
    return {"jokes": [response.joke]}
```

```python
def best_joke(state: OverallState):
    jokes = "\n\n".join(state["jokes"])
    prompt = best_joke_prompt.format(topic=state["topic"], jokes=jokes)
    response = model.with_structured_output(BestJoke).invoke(prompt)
    return {"best_selected_joke": state["jokes"][response.id]}
```

```python
from IPython.display import Image
from langgraph.graph import END, StateGraph, START

# Construct the graph: here we put everything together to construct our graph
graph = StateGraph(OverallState)
graph.add_node("generate_topics", generate_topics)
graph.add_node("generate_joke", generate_joke)
graph.add_node("best_joke", best_joke)
graph.add_edge(START, "generate_topics")
graph.add_conditional_edges("generate_topics", continue_to_jokes, ["generate_joke"])
graph.add_edge("generate_joke", "best_joke")
graph.add_edge("best_joke", END)

# Compile the graph
app = graph.compile()
Image(app.get_graph().draw_mermaid_png())
```

```python
# Call the graph: here we call it to generate a list of jokes
for s in app.stream({"topic": "animals"}):
    print(s)
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Estamos construyendo hacia un asistente de investigación multiagente que reúne todos los módulos del curso. Para construirlo hemos discutido varios temas de controlabilidad de LangGraph: la paralelización, los subgrafos. Ahora hablaremos un poco de **MapReduce**. Como antes, usaremos LangSmith para el trazado. Expliquemos qué es MapReduce: es un método eficiente de descomposición de tareas y procesamiento en paralelo, con dos fases. Una es la fase *map*: tomar una tarea, dividirla en un conjunto de subtareas y hacerlas todas en paralelo. Luego la fase *reduce*: agregar los resultados de todas esas subtareas paralelizadas y reunirlos de nuevo. Esa es la intuición principal.

Un ejemplo de juguete: en la fase *map* crearemos un conjunto de chistes sobre un tema; en la fase *reduce* elegiremos el mejor. Es un ejemplo muy simple. Preparamos algunos prompts: uno para generar una lista de temas (sujetos) relacionados con un tema que proporciona el usuario; otro para crear un chiste para cada sujeto; un tercero para elegir el mejor de la lista. Esa es la configuración del problema. Hablemos de cómo organizaremos el estado. `Subjects` y `BestJoke` son dos esquemas que usaremos, y veremos más adelante por qué es muy útil; `BaseModel` (Pydantic) se usará con nuestro LLM para producir salidas estructuradas que se ajusten a estos esquemas: uno será una lista de sujetos y otro será el `id` o índice del mejor chiste de la lista resultante de chistes. Lo más interesante es el estado global (`OverallState`): contendrá el tema (`topic`) proporcionado por el usuario, los `subjects` (la lista de sujetos que produciremos usando ese esquema) y —el que hay que observar— `jokes`: tiene un *reducer* que añade a la lista. Lo que ocurre es que haremos *fan-out* o *map* a un conjunto de nodos que producirán chistes y todos escribirán en esta misma lista, que será la agregación de los chistes de todos los nodos *map* individuales; luego usaremos esa lista para seleccionar el mejor.

Repasemos las piezas individuales. `generate_topics`: tomamos el estado, cogemos el tema del estado, formamos un prompt y lo ejecutamos con nuestro modelo. Usamos el método `with_structured_output`, muy cómodo: permite producir una salida estructurada de un LLM (hablamos de ello antes) que se ajusta a un esquema especificado; este esquema `Subjects` que definimos arriba será una lista de cadenas. Restringe la salida a un tipo concreto, importante aquí porque queremos que la respuesta sea una lista. Lo ejecutamos. Ahora viene el verdadero trabajo: tenemos esta lista `subjects` que vive en el estado. La **API `Send`** de LangGraph es la pieza mágica. Tenemos la lista en el estado; solo hay que iterar por ella y, para cada sujeto de la lista, usar `Send` para enviarlo a un nodo concreto. Tenemos el nodo `generate_joke`, que definiremos enseguida: puede recibir ese sujeto y hacer algo de trabajo sobre él; en particular, generar un chiste, y lo escribimos de vuelta en la clave `jokes`, que añade a nuestra lista con el *reducer* `add`. La API `Send` es muy cómoda al menos por dos razones. Una: esta lista puede ser arbitrariamente larga: puede haber cualquier número de sujetos y automáticamente generará un nodo `generate_joke` por cada elemento de la lista y lo ejecutará. Es muy flexible en cuántos puedes levantar en tu grafo; no tenemos que crear manualmente todas esas aristas, las genera automáticamente según el tamaño de la lista de sujetos. La otra: podemos pasar cosas arbitrarias. La clave `subjects` está en el estado de `generate_joke`, que definiremos en breve, pero ese estado puede contener lo que queramos y simplemente lo canalizamos aquí. No necesita ajustarse a lo que vemos como estado global. Así, el nodo `generate_joke` al que hacemos *map* puede tener el estado que queramos y podemos escribirle arbitrariamente mediante la API `Send`. Lo mostramos: definimos el nodo `generate_joke` con su propio `JokeState`; en este caso solo contiene el sujeto, que escribimos aquí, pero podría ser cualquier cosa, lo cual es muy útil. Puedes desacoplar el estado de tu nodo *mapeado* del estado global del grafo, y lo haremos cuando construyamos nuestro asistente final. De nuevo usaremos salidas estructuradas: hacemos que el LLM produzca un chiste, que será una cadena, según el prompt (el prompt de chiste formateado con el sujeto que pasamos). Obtenemos el chiste y lo devolvemos. Fíjate en algo sutil: devolvemos `jokes`, escribiendo de vuelta en esta clave del estado global, y lo pasamos como lista para que se añada a nuestra lista global de chistes. Eso es todo. Esas son las claves del paso *map*, que usa la API `Send`: el nodo `generate_joke` tiene su propio estado y se duplica arbitrariamente mediante `Send` según la longitud de la lista de sujetos.

La fase *reduce*, la selección del mejor chiste, es muy simple. Ya tenemos `jokes` escrito en el estado como lista; la unimos en una sola cadena y la pasamos a nuestro `best_joke_prompt`, y pedimos a un LLM que elija el mejor. Responderá con el índice (recuerda que el esquema `BestJoke` es un entero que indica un valor de índice). Devuelve un índice y ya está: indexamos la lista `jokes` con el id del mejor y lo devolvemos. Muy simple.

Compilamos y vemos qué pasa. Generamos nuestros temas (una lista). Ahora la línea discontinua indica una arista condicional: aplicamos `add_conditional_edges` desde `generate_topics` con `continue_to_jokes`, que va a `generate_joke`. Esta función `continue_to_jokes` está definida aquí: es la arista que usa la API `Send`; envía desde `generate_topics` a `generate_joke` y levantará un número de nodos `generate_joke` según la longitud de la lista para la que queremos generar chistes. Eso es lo nuevo a reconocer: es efectivamente el paso *map*, y luego todos van a `best_joke`, que, como vimos, recibe la lista de chistes producida por el paso *map*, elige el mejor y actualiza el estado. Lo vemos ejecutarse: generamos los temas, hay una lista de temas, aquí están los chistes y aquí el mejor chiste.

Es un gran ejemplo para mirar en LangSmith. Aquí está la traza, y la recorremos paso a paso. Primero `generate_topics`: león, elefante, delfín, pingüino, dada la entrada «animals». Expando `continue_to_jokes` (recuerda, la arista condicional con la API `Send`): se pasa esta lista de sujetos y se crean una serie de llamadas al nodo `generate_joke` pasando cada uno de los sujetos de la lista. Es muy bueno porque automatiza esa paralelización por nosotros. Vemos que se ejecutan esos cuatro nodos `generate_joke`, y generan un chiste sobre el tema pasado (león, etc.); hace una llamada a herramienta para estructurar la salida según lo que especificamos (un chiste, una cadena). Cada uno está dispuesto de forma idéntica con temas distintos. Luego tenemos `best_joke`; miramos la llamada: aquí está nuestro prompt, aquí varios chistes sobre animales, aquí el índice del que más le gusta, y el grafo devuelve el chiste con id 2 de esta lista como el mejor, y terminamos.

Veámoslo en Studio como ilustración adicional. Es el mismo grafo; paso el tema «animals». Generamos una lista de sujetos. Recorrámoslo: lista de sujetos, a cada sujeto se le ejecuta este paso *map*, generando un chiste para cada uno: cuatro chistes generados, uno por sujeto. Luego esta fase *reduce* selecciona el mejor; en este caso selecciona un chiste concreto. Puedo incluso reejecutarlo con una pausa: creo una interrupción, un hilo nuevo, vuelvo a mi grafo MapReduce y añado la interrupción. «Animals», generar temas: ahora estamos en pausa. Miremos con cuidado qué pasa: generamos nuestros sujetos, aquí están los cuatro sujetos, y la API `Send` levanta automáticamente cuatro nodos de chiste, uno por sujeto. Es muy bueno: lo hace todo por nosotros; no dibujamos eso en el grafo, la API `Send` se encarga. Continuamos: todos generan chistes en paralelo, muy rápido, evidentemente, y generamos el mejor chiste, elige el mejor y terminamos. Una buena forma de ver MapReduce funcionando visualmente; te animo a jugar con `map_reduce.py` en el repositorio.

</details>

---

## L4 · Research Assistant

**Objetivos**
- Reunir todo en un asistente de investigación multiagente.

**Qué dice el vídeo**

El asistente de investigación combina paralelización, subgrafos y map-reduce con búsqueda (Tavily).

**Ideas clave**
- Requiere `TAVILY_API_KEY`.

**Código del notebook**

```python
%%capture --no-stderr
%pip install --quiet -U langgraph langchain_openai langchain_community langchain_core tavily-python wikipedia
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
llm = ChatOpenAI(model="gpt-4o", temperature=0)
```

```python
_set_env("LANGSMITH_API_KEY")
os.environ["LANGSMITH_TRACING"] = "true"
os.environ["LANGSMITH_PROJECT"] = "langchain-academy"
```

```python
from typing import List
from typing_extensions import TypedDict
from pydantic import BaseModel, Field

class Analyst(BaseModel):
    affiliation: str = Field(
        description="Primary affiliation of the analyst.",
    )
    name: str = Field(
        description="Name of the analyst."
    )
    role: str = Field(
        description="Role of the analyst in the context of the topic.",
    )
    description: str = Field(
        description="Description of the analyst focus, concerns, and motives.",
    )
    @property
    def persona(self) -> str:
        return f"Name: {self.name}\nRole: {self.role}\nAffiliation: {self.affiliation}\nDescription: {self.description}\n"

class Perspectives(BaseModel):
    analysts: List[Analyst] = Field(
        description="Comprehensive list of analysts with their roles and affiliations.",
    )

class GenerateAnalystsState(TypedDict):
    topic: str # Research topic
    max_analysts: int # Number of analysts
    human_analyst_feedback: str # Human feedback
    analysts: List[Analyst] # Analyst asking questions
```

```python
from IPython.display import Image, display
from langgraph.graph import START, END, StateGraph
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

analyst_instructions="""You are tasked with creating a set of AI analyst personas. Follow these instructions carefully:

1. First, review the research topic:
{topic}
        
2. Examine any editorial feedback that has been optionally provided to guide creation of the analysts: 
        
{human_analyst_feedback}
    
3. Determine the most interesting themes based upon documents and / or feedback above.
                    
4. Pick the top {max_analysts} themes.

5. Assign one analyst to each theme."""

def create_analysts(state: GenerateAnalystsState):
    
    """ Create analysts """
    
    topic=state['topic']
    max_analysts=state['max_analysts']
    human_analyst_feedback=state.get('human_analyst_feedback', '')
        
    # Enforce structured output
    structured_llm = llm.with_structured_output(Perspectives)

    # System message
    system_message = analyst_instructions.format(topic=topic,
                                                            human_analyst_feedback=human_analyst_feedback, 
                                                            max_analysts=max_analysts)

    # Generate question 
    analysts = structured_llm.invoke([SystemMessage(content=system_message)]+[HumanMessage(content="Generate the set of analysts.")])
    
    # Write the list of analysis to state
    return {"analysts": analysts.analysts}

def human_feedback(state: GenerateAnalystsState):
    """ No-op node that should be interrupted on """
    pass

def should_continue(state: GenerateAnalystsState):
    """ Return the next node to execute """

    # Check if human feedback
    human_analyst_feedback=state.get('human_analyst_feedback', None)
    if human_analyst_feedback:
        return "create_analysts"
    
    # Otherwise end
    return END

# Add nodes and edges 
builder = StateGraph(GenerateAnalystsState)
builder.add_node("create_analysts", create_analysts)
builder.add_node("human_feedback", human_feedback)
builder.add_edge(START, "create_analysts")
builder.add_edge("create_analysts", "human_feedback")
builder.add_conditional_edges("human_feedback", should_continue, ["create_analysts", END])

# Compile
memory = MemorySaver()
graph = builder.compile(interrupt_before=['human_feedback'], checkpointer=memory)

# View
display(Image(graph.get_graph(xray=1).draw_mermaid_png()))
```

```python
# Input
max_analysts = 3 
topic = "The benefits of adopting LangGraph as an agent framework"
thread = {"configurable": {"thread_id": "1"}}

# Run the graph until the first interruption
for event in graph.stream({"topic":topic,"max_analysts":max_analysts,}, thread, stream_mode="values"):
    # Review
    analysts = event.get('analysts', '')
    if analysts:
        for analyst in analysts:
            print(f"Name: {analyst.name}")
            print(f"Affiliation: {analyst.affiliation}")
            print(f"Role: {analyst.role}")
            print(f"Description: {analyst.description}")
            print("-" * 50)
```

```python
# Get state and look at next node
state = graph.get_state(thread)
state.next
```

```python
# We now update the state as if we are the human_feedback node
graph.update_state(thread, {"human_analyst_feedback": 
                            "Add in someone from a startup to add an entrepreneur perspective"}, as_node="human_feedback")
```

```python
# Continue the graph execution
for event in graph.stream(None, thread, stream_mode="values"):
    # Review
    analysts = event.get('analysts', '')
    if analysts:
        for analyst in analysts:
            print(f"Name: {analyst.name}")
            print(f"Affiliation: {analyst.affiliation}")
            print(f"Role: {analyst.role}")
            print(f"Description: {analyst.description}")
            print("-" * 50)
```

```python
# If we are satisfied, then we simply supply no feedback
further_feedack = None
graph.update_state(thread, {"human_analyst_feedback": 
                            further_feedack}, as_node="human_feedback")
```

```python
# Continue the graph execution to end
for event in graph.stream(None, thread, stream_mode="updates"):
    print("--Node--")
    node_name = next(iter(event.keys()))
    print(node_name)
```

```python
final_state = graph.get_state(thread)
analysts = final_state.values.get('analysts')
```

```python
final_state.next
```

```python
for analyst in analysts:
    print(f"Name: {analyst.name}")
    print(f"Affiliation: {analyst.affiliation}")
    print(f"Role: {analyst.role}")
    print(f"Description: {analyst.description}")
    print("-" * 50)
```

```python
import operator
from typing import  Annotated
from langgraph.graph import MessagesState

class InterviewState(MessagesState):
    max_num_turns: int # Number turns of conversation
    context: Annotated[list, operator.add] # Source docs
    analyst: Analyst # Analyst asking questions
    interview: str # Interview transcript
    sections: list # Final key we duplicate in outer state for Send() API

class SearchQuery(BaseModel):
    search_query: str = Field(None, description="Search query for retrieval.")
```

```python
question_instructions = """You are an analyst tasked with interviewing an expert to learn about a specific topic. 

Your goal is boil down to interesting and specific insights related to your topic.

1. Interesting: Insights that people will find surprising or non-obvious.
        
2. Specific: Insights that avoid generalities and include specific examples from the expert.

Here is your topic of focus and set of goals: {goals}
        
Begin by introducing yourself using a name that fits your persona, and then ask your question.

Continue to ask questions to drill down and refine your understanding of the topic.
        
When you are satisfied with your understanding, complete the interview with: "Thank you so much for your help!"

Remember to stay in character throughout your response, reflecting the persona and goals provided to you."""

def generate_question(state: InterviewState):
    """ Node to generate a question """

    # Get state
    analyst = state["analyst"]
    messages = state["messages"]

    # Generate question 
    system_message = question_instructions.format(goals=analyst.persona)
    question = llm.invoke([SystemMessage(content=system_message)]+messages)
        
    # Write messages to state
    return {"messages": [question]}
```

```python
def _set_env(var: str):
    if not os.environ.get(var):
        os.environ[var] = getpass.getpass(f"{var}: ")

_set_env("TAVILY_API_KEY")
```

```python
# Web search tool
from langchain_tavily import TavilySearch  # updated 1.0

tavily_search = TavilySearch(max_results=3)
```

```python
# Wikipedia search tool
from langchain_community.document_loaders import WikipediaLoader
```

```python
from langchain_core.messages import get_buffer_string

# Search query writing
search_instructions = SystemMessage(content=f"""You will be given a conversation between an analyst and an expert. 

Your goal is to generate a well-structured query for use in retrieval and / or web-search related to the conversation.
        
First, analyze the full conversation.

Pay particular attention to the final question posed by the analyst.

Convert this final question into a well-structured web search query""")

def search_web(state: InterviewState):
    
    """ Retrieve docs from web search """

    # Search query
    structured_llm = llm.with_structured_output(SearchQuery)
    search_query = structured_llm.invoke([search_instructions]+state['messages'])
    
    # Search
    #search_docs = tavily_search.invoke(search_query.search_query) # updated 1.0
    data = tavily_search.invoke({"query": search_query.search_query})
    search_docs = data.get("results", data)
    

     # Format
    formatted_search_docs = "\n\n---\n\n".join(
        [
            f'<Document href="{doc["url"]}"/>\n{doc["content"]}\n</Document>'
            for doc in search_docs
        ]
    )

    return {"context": [formatted_search_docs]} 

def search_wikipedia(state: InterviewState):
    
    """ Retrieve docs from wikipedia """

    # Search query
    structured_llm = llm.with_structured_output(SearchQuery)
    search_query = structured_llm.invoke([search_instructions]+state['messages'])
    
    # Search
    search_docs = WikipediaLoader(query=search_query.search_query, 
                                  load_max_docs=2).load()

     # Format
    formatted_search_docs = "\n\n---\n\n".join(
        [
            f'<Document source="{doc.metadata["source"]}" page="{doc.metadata.get("page", "")}"/>\n{doc.page_content}\n</Document>'
            for doc in search_docs
        ]
    )

    return {"context": [formatted_search_docs]} 

answer_instructions = """You are an expert being interviewed by an analyst.

Here is analyst area of focus: {goals}. 
        
You goal is to answer a question posed by the interviewer.

To answer question, use this context:
        
{context}

When answering questions, follow these guidelines:
        
1. Use only the information provided in the context. 
        
2. Do not introduce external information or make assumptions beyond what is explicitly stated in the context.

3. The context contain sources at the topic of each individual document.

4. Include these sources your answer next to any relevant statements. For example, for source # 1 use [1]. 

5. List your sources in order at the bottom of your answer. [1] Source 1, [2] Source 2, etc
        
6. If the source is: <Document source="assistant/docs/llama3_1.pdf" page="7"/>' then just list: 
        
[1] assistant/docs/llama3_1.pdf, page 7 
        
And skip the addition of the brackets as well as the Document source preamble in your citation."""

def generate_answer(state: InterviewState):
    
    """ Node to answer a question """

    # Get state
    analyst = state["analyst"]
    messages = state["messages"]
    context = state["context"]

    # Answer question
    system_message = answer_instructions.format(goals=analyst.persona, context=context)
    answer = llm.invoke([SystemMessage(content=system_message)]+messages)
            
    # Name the message as coming from the expert
    answer.name = "expert"
    
    # Append it to state
    return {"messages": [answer]}

def save_interview(state: InterviewState):
    
    """ Save interviews """

    # Get messages
    messages = state["messages"]
    
    # Convert interview to a string
    interview = get_buffer_string(messages)
    
    # Save to interviews key
    return {"interview": interview}

def route_messages(state: InterviewState, 
                   name: str = "expert"):

    """ Route between question and answer """
    
    # Get messages
    messages = state["messages"]
    max_num_turns = state.get('max_num_turns',2)

    # Check the number of expert answers 
    num_responses = len(
        [m for m in messages if isinstance(m, AIMessage) and m.name == name]
    )

    # End if expert has answered more than the max turns
    if num_responses >= max_num_turns:
        return 'save_interview'

    # This router is run after each question - answer pair 
    # Get the last question asked to check if it signals the end of discussion
    last_question = messages[-2]
    
    if "Thank you so much for your help" in last_question.content:
        return 'save_interview'
    return "ask_question"

section_writer_instructions = """You are an expert technical writer. 
            
Your task is to create a short, easily digestible section of a report based on a set of source documents.

1. Analyze the content of the source documents: 
- The name of each source document is at the start of the document, with the <Document tag.
        
2. Create a report structure using markdown formatting:
- Use ## for the section title
- Use ### for sub-section headers
        
3. Write the report following this structure:
a. Title (## header)
b. Summary (### header)
c. Sources (### header)

4. Make your title engaging based upon the focus area of the analyst: 
{focus}

5. For the summary section:
- Set up summary with general background / context related to the focus area of the analyst
- Emphasize what is novel, interesting, or surprising about insights gathered from the interview
- Create a numbered list of source documents, as you use them
- Do not mention the names of interviewers or experts
- Aim for approximately 400 words maximum
- Use numbered sources in your report (e.g., [1], [2]) based on information from source documents
        
6. In the Sources section:
- Include all sources used in your report
- Provide full links to relevant websites or specific document paths
- Separate each source by a newline. Use two spaces at the end of each line to create a newline in Markdown.
- It will look like:

### Sources
[1] Link or Document name
[2] Link or Document name

7. Be sure to combine sources. For example this is not correct:

[3] https://ai.meta.com/blog/meta-llama-3-1/
[4] https://ai.meta.com/blog/meta-llama-3-1/

There should be no redundant sources. It should simply be:

[3] https://ai.meta.com/blog/meta-llama-3-1/
        
8. Final review:
- Ensure the report follows the required structure
- Include no preamble before the title of the report
- Check that all guidelines have been followed"""

def write_section(state: InterviewState):

    """ Node to answer a question """

    # Get state
    interview = state["interview"]
    context = state["context"]
    analyst = state["analyst"]
   
    # Write section using either the gathered source docs from interview (context) or the interview itself (interview)
    system_message = section_writer_instructions.format(focus=analyst.description)
    section = llm.invoke([SystemMessage(content=system_message)]+[HumanMessage(content=f"Use this source to write your section: {context}")]) 
                
    # Append it to state
    return {"sections": [section.content]}

# Add nodes and edges 
interview_builder = StateGraph(InterviewState)
interview_builder.add_node("ask_question", generate_question)
interview_builder.add_node("search_web", search_web)
interview_builder.add_node("search_wikipedia", search_wikipedia)
interview_builder.add_node("answer_question", generate_answer)
interview_builder.add_node("save_interview", save_interview)
interview_builder.add_node("write_section", write_section)

# Flow
interview_builder.add_edge(START, "ask_question")
interview_builder.add_edge("ask_question", "search_web")
interview_builder.add_edge("ask_question", "search_wikipedia")
interview_builder.add_edge("search_web", "answer_question")
interview_builder.add_edge("search_wikipedia", "answer_question")
interview_builder.add_conditional_edges("answer_question", route_messages,['ask_question','save_interview'])
interview_builder.add_edge("save_interview", "write_section")
interview_builder.add_edge("write_section", END)

# Interview 
memory = MemorySaver()
interview_graph = interview_builder.compile(checkpointer=memory).with_config(run_name="Conduct Interviews")

# View
display(Image(interview_graph.get_graph().draw_mermaid_png()))
```

```python
# Pick one analyst
analysts[0]
```

```python
from IPython.display import Markdown
messages = [HumanMessage(f"So you said you were writing an article on {topic}?")]
thread = {"configurable": {"thread_id": "1"}}
interview = interview_graph.invoke({"analyst": analysts[0], "messages": messages, "max_num_turns": 2}, thread)
Markdown(interview['sections'][0])
```

```python
import operator
from typing import List, Annotated
from typing_extensions import TypedDict

class ResearchGraphState(TypedDict):
    topic: str # Research topic
    max_analysts: int # Number of analysts
    human_analyst_feedback: str # Human feedback
    analysts: List[Analyst] # Analyst asking questions
    sections: Annotated[list, operator.add] # Send() API key
    introduction: str # Introduction for the final report
    content: str # Content for the final report
    conclusion: str # Conclusion for the final report
    final_report: str # Final report
```

```python
from langgraph.types import Send # updated in 1.0
def initiate_all_interviews(state: ResearchGraphState):
    """ This is the "map" step where we run each interview sub-graph using Send API """    

    # Check if human feedback
    human_analyst_feedback=state.get('human_analyst_feedback')
    if human_analyst_feedback:
        # Return to create_analysts
        return "create_analysts"

    # Otherwise kick off interviews in parallel via Send() API
    else:
        topic = state["topic"]
        return [Send("conduct_interview", {"analyst": analyst,
                                           "messages": [HumanMessage(
                                               content=f"So you said you were writing an article on {topic}?"
                                           )
                                                       ]}) for analyst in state["analysts"]]

report_writer_instructions = """You are a technical writer creating a report on this overall topic: 

{topic}
    
You have a team of analysts. Each analyst has done two things: 

1. They conducted an interview with an expert on a specific sub-topic.
2. They write up their finding into a memo.

Your task: 

1. You will be given a collection of memos from your analysts.
2. Think carefully about the insights from each memo.
3. Consolidate these into a crisp overall summary that ties together the central ideas from all of the memos. 
4. Summarize the central points in each memo into a cohesive single narrative.

To format your report:
 
1. Use markdown formatting. 
2. Include no pre-amble for the report.
3. Use no sub-heading. 
4. Start your report with a single title header: ## Insights
5. Do not mention any analyst names in your report.
6. Preserve any citations in the memos, which will be annotated in brackets, for example [1] or [2].
7. Create a final, consolidated list of sources and add to a Sources section with the `## Sources` header.
8. List your sources in order and do not repeat.

[1] Source 1
[2] Source 2

Here are the memos from your analysts to build your report from: 

{context}"""

def write_report(state: ResearchGraphState):
    # Full set of sections
    sections = state["sections"]
    topic = state["topic"]

    # Concat all sections together
    formatted_str_sections = "\n\n".join([f"{section}" for section in sections])
    
    # Summarize the sections into a final report
    system_message = report_writer_instructions.format(topic=topic, context=formatted_str_sections)    
    report = llm.invoke([SystemMessage(content=system_message)]+[HumanMessage(content=f"Write a report based upon these memos.")]) 
    return {"content": report.content}

intro_conclusion_instructions = """You are a technical writer finishing a report on {topic}

You will be given all of the sections of the report.

You job is to write a crisp and compelling introduction or conclusion section.

The user will instruct you whether to write the introduction or conclusion.

Include no pre-amble for either section.

Target around 100 words, crisply previewing (for introduction) or recapping (for conclusion) all of the sections of the report.

Use markdown formatting. 

For your introduction, create a compelling title and use the # header for the title.

For your introduction, use ## Introduction as the section header. 

For your conclusion, use ## Conclusion as the section header.

Here are the sections to reflect on for writing: {formatted_str_sections}"""

def write_introduction(state: ResearchGraphState):
    # Full set of sections
    sections = state["sections"]
    topic = state["topic"]

    # Concat all sections together
    formatted_str_sections = "\n\n".join([f"{section}" for section in sections])
    
    # Summarize the sections into a final report
    
    instructions = intro_conclusion_instructions.format(topic=topic, formatted_str_sections=formatted_str_sections)    
    intro = llm.invoke([instructions]+[HumanMessage(content=f"Write the report introduction")]) 
    return {"introduction": intro.content}

def write_conclusion(state: ResearchGraphState):
    # Full set of sections
    sections = state["sections"]
    topic = state["topic"]

    # Concat all sections together
    formatted_str_sections = "\n\n".join([f"{section}" for section in sections])
    
    # Summarize the sections into a final report
    
    instructions = intro_conclusion_instructions.format(topic=topic, formatted_str_sections=formatted_str_sections)    
    conclusion = llm.invoke([instructions]+[HumanMessage(content=f"Write the report conclusion")]) 
    return {"conclusion": conclusion.content}

def finalize_report(state: ResearchGraphState):
    """ The is the "reduce" step where we gather all the sections, combine them, and reflect on them to write the intro/conclusion """
    # Save full final report
    content = state["content"]
    if content.startswith("## Insights"):
        content = content.strip("## Insights")
    if "## Sources" in content:
        try:
            content, sources = content.split("\n## Sources\n")
        except:
            sources = None
    else:
        sources = None

    final_report = state["introduction"] + "\n\n---\n\n" + content + "\n\n---\n\n" + state["conclusion"]
    if sources is not None:
        final_report += "\n\n## Sources\n" + sources
    return {"final_report": final_report}

# Add nodes and edges 
builder = StateGraph(ResearchGraphState)
builder.add_node("create_analysts", create_analysts)
builder.add_node("human_feedback", human_feedback)
builder.add_node("conduct_interview", interview_builder.compile())
builder.add_node("write_report",write_report)
builder.add_node("write_introduction",write_introduction)
builder.add_node("write_conclusion",write_conclusion)
builder.add_node("finalize_report",finalize_report)

# Logic
builder.add_edge(START, "create_analysts")
builder.add_edge("create_analysts", "human_feedback")
builder.add_conditional_edges("human_feedback", initiate_all_interviews, ["create_analysts", "conduct_interview"])
builder.add_edge("conduct_interview", "write_report")
builder.add_edge("conduct_interview", "write_introduction")
builder.add_edge("conduct_interview", "write_conclusion")
builder.add_edge(["write_conclusion", "write_report", "write_introduction"], "finalize_report")
builder.add_edge("finalize_report", END)

# Compile
memory = MemorySaver()
graph = builder.compile(interrupt_before=['human_feedback'], checkpointer=memory)
display(Image(graph.get_graph(xray=1).draw_mermaid_png()))
```

```python
# Inputs
max_analysts = 3 
topic = "The benefits of adopting LangGraph as an agent framework"
thread = {"configurable": {"thread_id": "1"}}

# Run the graph until the first interruption
for event in graph.stream({"topic":topic,
                           "max_analysts":max_analysts}, 
                          thread, 
                          stream_mode="values"):
    
    analysts = event.get('analysts', '')
    if analysts:
        for analyst in analysts:
            print(f"Name: {analyst.name}")
            print(f"Affiliation: {analyst.affiliation}")
            print(f"Role: {analyst.role}")
            print(f"Description: {analyst.description}")
            print("-" * 50)
```

```python
# We now update the state as if we are the human_feedback node
graph.update_state(thread, {"human_analyst_feedback": 
                                "Add in the CEO of gen ai native startup"}, as_node="human_feedback")
```

```python
# Check
for event in graph.stream(None, thread, stream_mode="values"):
    analysts = event.get('analysts', '')
    if analysts:
        for analyst in analysts:
            print(f"Name: {analyst.name}")
            print(f"Affiliation: {analyst.affiliation}")
            print(f"Role: {analyst.role}")
            print(f"Description: {analyst.description}")
            print("-" * 50)
```

```python
# Confirm we are happy
graph.update_state(thread, {"human_analyst_feedback": 
                            None}, as_node="human_feedback")
```

```python
# Continue
for event in graph.stream(None, thread, stream_mode="updates"):
    print("--Node--")
    node_name = next(iter(event.keys()))
    print(node_name)
```

```python
from IPython.display import Markdown
final_state = graph.get_state(thread)
report = final_state.values.get('final_report')
Markdown(report)
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático. Las referencias a "LangGraph Platform/Cloud" y a versiones antiguas del software son del vídeo original (la plataforma hoy se llama LangSmith Deployment).

**Lance:** Juntemos los hilos de la memoria, el *human-in-the-loop* y la controlabilidad en un sistema multiagente realista e interesante, capaz de hacer investigación abierta. La investigación suele ser laboriosa y a menudo se delega en analistas; la IA puede ayudar mucho. Pero los LLM en bruto suelen ser poco adecuados para flujos de trabajo o toma de decisiones del mundo real porque (A) quizá quieras proporcionar fuentes específicas para la investigación y (B) quizá quieras un formato de salida específico, por ejemplo informes que realmente ayuden a tomar decisiones de alta calidad. Así que construiremos un sistema que pueda hacer todo eso y automatizarlo para nosotros, con cualquier tarea que le demos.

Primero, la selección de fuentes: daremos al sistema acceso a fuentes arbitrarias. Para esto usaremos varias herramientas de búsqueda web, pero puedes personalizarlo. Usaremos un proceso de planificación: tomaremos un tema dado por el usuario, lo dividiremos en un conjunto de subtemas y asignaremos un analista de IA a cada subtema. Usaremos *human-in-the-loop* para refinar esos subtemas. Luego orquestaremos un diálogo entre cada uno de nuestros analistas y un experto que tiene acceso a las fuentes. Será una especie de juego de roles IA-IA en el que el analista hace preguntas y el experto las responde, una conversación de varios turnos que capturaremos. Reuniremos todas esas conversaciones en un proceso paralelizado (las ejecutaremos todas en paralelo) y usaremos MapReduce para juntar los resultados al final. Por último lo sintetizaremos en un informe final. El flujo será así: creamos analistas según el tema proporcionado por el usuario, la retroalimentación humana los refina, luego lanzamos la investigación automatizada: cada analista investiga en paralelo con un experto con acceso a fuentes externas, y la fase *reduce* junta todos esos resultados independientes en un informe final. Ese es el flujo global.

Preparemos todo. Defino un LLM. Usaremos LangSmith para el trazado como antes, registrando en este proyecto. Construyamos primero el grafo de generación de analistas y veremos que el *human-in-the-loop* es muy útil aquí. Este es nuestro esquema de analista: cada analista tendrá una afiliación, un rol y una descripción de en qué quiere centrarse. Esta es la lista de analistas y este es el estado que usaremos solo para este subgrafo para experimentar con él de forma aislada. Aquí hay unas instrucciones para crear nuestros analistas, y aquí el tema global; aquí la retroalimentación humana opcional, que llegará mediante *human-in-the-loop*; «define los temas más interesantes según el tema y crea este número de analistas». Aquí entra la salida estructurada: llamamos al LLM con `with_structured_output` y pasamos `Perspectives`. Recuerda que el esquema `Perspectives` es simplemente una lista de analistas. Así, el LLM producirá una lista de analistas que se centrarán en subtemas de nuestro tema, y cada analista se ajusta a este esquema, lo cual será muy útil como veremos. `human_feedback` es un nodo sin operación (*no-op*) donde intercalaremos la retroalimentación humana, y `should_continue` es donde miramos si hay retroalimentación humana en el estado: si la hay, volvemos a `create_analysts`; si no, terminamos. Asegurémonos de que todo está definido. Ahí está nuestro grafo: empezamos, creamos nuestros analistas, vamos a `human_feedback` y paramos aquí (ver el `interrupt_before` en el nodo `human_feedback`, a la espera de retroalimentación). Si pasamos alguna retroalimentación, volvemos a recrear los analistas y empezamos de nuevo. Es importante porque queremos asegurarnos de que los analistas que creamos tienen las áreas de enfoque correctas antes de que comience toda la fase pesada de investigación. Es muy intuitivo, es como pensarías cualquier investigación con un analista o equipo de analistas: te aseguras de que su alcance está bien definido antes de que hagan todo el trabajo. Probémoslo: creamos tres analistas, con un tema relacionado con LangGraph, un hilo nuevo, y lo lanzamos. Crea tres analistas iniciales que se ajustan a nuestro esquema. Obtenemos el estado y vemos que el siguiente nodo es `human_feedback`: estamos a la espera de retroalimentación humana. Aquí hago la actualización de estado, pasándola como retroalimentación humana para ejecutarla como ese nodo. Digamos «añade a alguien desde una perspectiva de emprendedor de startup»; actualizo el estado y continúo pasando `None` con un `thread_id`. El estado se ha actualizado como el nodo de retroalimentación humana. Lo ejecuto: ahora tengo tres analistas nuevos; Alex Johnson es el fundador de una startup tecnológica. Sin más retroalimentación, terminamos, obtenemos el estado final, confirmamos que hemos terminado e imprimimos los analistas finales: Alex Johnson es el emprendedor, hay un académico y una perspectiva de una gran empresa tecnológica. Es el primer paso de nuestro grafo, la fase de generación de analistas con retroalimentación humana.

Hablemos de la **entrevista**. Será entre cada analista que acabamos de crear y un experto. Este experto es un sistema con acceso a las fuentes que le damos para responder preguntas. Este es el estado que usaremos para las entrevistas, y este es el esquema que usaremos para hacer consultas de búsqueda con nuestro experto; volveremos a ellos en un rato. Primero, recorramos el proceso. Cada analista necesita la capacidad de hacer preguntas. Aquí hay un prompt que usamos para producir preguntas de alta calidad, que puedes ajustar, aunque es solo un punto de partida: les damos instrucciones sobre preguntas interesantes y específicas, sus objetivos y —una nota interesante— les indicamos que respondan «Thank you so much for your help» cuando terminan, cuando su comprensión está finalizada. Lo formateamos tomando el analista del estado; la *persona* del analista es la concatenación de la identidad y los objetivos del analista, que pasamos para que, al crear preguntas, el analista sepa quién es y cuál es su perspectiva. Es un aspecto importante del proceso. Cogemos todos los mensajes del estado (veremos por qué es interesante enseguida), añadimos el mensaje de sistema y hacemos una pregunta. Eso es todo.

Ahora la generación de respuestas. Puedes seleccionar las distintas fuentes que quieras: sitios web, documentos indexados, búsqueda web, búsqueda en Wikipedia. Por ahora usaremos Tavily para la búsqueda web y también Wikipedia. Configuro la herramienta de búsqueda web Tavily y una herramienta de Wikipedia. Esta es una pequeña consulta que uso para producir consultas de búsqueda de alta calidad, con instrucciones: «mira la conversación y destílala en una única consulta». Hay `search_web` y `search_wikipedia`: dos nodos distintos que usamos para buscar en las distintas fuentes, configurados de forma muy similar. Paso el esquema de consulta de búsqueda que definimos aquí arriba, lo que asegura que solo devolvemos una cadena de consulta, sin preámbulo ni nada más. Usaremos ese esquema, pasaremos estas instrucciones de búsqueda junto con la conversación y las destilaremos en una consulta; luego consultamos nuestra fuente (búsqueda de Tavily o de Wikipedia) con esa consulta y producimos documentos que escribimos en la clave `context`. Verás algo interesante: esta clave `context` tiene un *reducer*, `operator.add`, y es una lista. Agregaremos fuentes de ambos nodos, `search_web` y `search_wikipedia`, a la misma clave, devolviéndolas como listas para que simplemente se añadan. Es muy cómodo: en un minuto veremos que podemos ejecutarlos en paralelo porque usamos una clave `context` con un *reducer* que permite añadir todas nuestras fuentes a una lista común.

Luego viene la respuesta. Simplemente pasamos los contextos registrados en el estado. Es como un prompt de RAG o generación aumentada por recuperación: pasamos contexto al LLM y le decimos que responda la pregunta, con un montón de instrucciones (puedes leerlas: preservar las fuentes cuando puedas, etc.). En cualquier caso, es `generate_answer`: cogemos el contexto, formateamos nuestras instrucciones con los contextos, y la *persona* del analista; producimos nuestra respuesta, que será un mensaje de IA con nombre `expert`, y lo devolvemos a nuestros mensajes globales. Cuando termina la entrevista, la guardamos. Aquí entra la lógica: contamos el número de veces que responde nuestro experto (cada respuesta del experto tendrá `name == "expert"`), y el número máximo de turnos (`max_num_turns`) se fija en el estado; si no está fijado, por defecto son dos, pero puedes ajustarlo, así que puedes permitir que estas conversaciones sean bastante largas. Continuará hasta ese máximo de turnos, o si «Thank you very much for your help» aparece en la última pregunta del analista, también terminamos (recuerda que instruimos a nuestros analistas a responder eso cuando estén satisfechos). Esas son las dos condiciones en las que terminamos nuestra entrevista. La parte final: una vez terminada la entrevista, lo escribimos todo en una sección de nuestro informe final; hay unas instrucciones para ello y tenemos el prompt `write_section`. Me aseguro de que el estado está definido, ejecuto esto y esto, tengo mis herramientas de búsqueda, y aquí está nuestro grafo completo.

Repasemos lo que acabamos de ver. Empezamos (ya hemos creado nuestros analistas). Nuestro analista hará una pregunta; esa pregunta irá a buscar en Wikipedia y en la web. Recuerda que en ambos usamos este pequeño truco: tomamos el historial de mensajes y lo destilamos en una consulta de búsqueda de alta calidad; luego consultamos nuestras fuentes con esa consulta y devolvemos los resultados al contexto. Hacer una pregunta, buscar, los resultados se escriben en el contexto, vamos a responder la pregunta, que usará el contexto, y luego llegamos a la arista condicional que dice si continuar o no. Si se cumple una de dos cosas, el experto ya respondió (recuerda el indicador del número de turnos, `max_num_turns`; si se ha superado, terminamos) o si nuestro analista dijo «thank you very much», terminamos. Continuará hasta que se cumpla una de esas dos. Luego tenemos esta entrevista (un conjunto de mensajes), la guardamos en el estado y escribimos una sección basada en la entrevista. Eso es todo lo que ocurre en el proceso de entrevista.

Probémoslo con un analista. Creo un nuevo hilo y lanzo el proceso. Fijo el máximo número de turnos en dos, traigo mi `thread_id`, paso mi mensaje inicial («estás escribiendo un artículo sobre el tema…») y lo lanzo con este analista concreto. Termina. Aquí está la sección que escribimos y que resume la conversación; está bastante bien. Profundicemos un poco y miremos LangSmith para ver qué ocurrió por debajo. Esto es `conduct_interview`, lo que acabamos de ejecutar. Colapso todo. ¿Qué ocurrió? Primero, hacer una pregunta; lo abrimos y vemos el prompt: este es nuestro prompt para que los analistas hagan preguntas. Esta es la entrada que añadimos como usuario para iniciar la entrevista, y esta es la primera pregunta de nuestro analista: «Soy un analista investigando LangGraph. Proporciona una breve descripción de qué es LangGraph y cómo decides usarlo». Muy bien. Luego usamos nuestras herramientas para buscar en la web. Y aquí hay un truco: recuerda que creamos esas consultas de búsqueda a partir de la pregunta. Volvamos a mirar la pregunta: es bastante larga; no queremos pasar todo eso a una herramienta de búsqueda, por eso usamos ese pequeño truco de crear primero una buena consulta de búsqueda: «overview of LangGraph, agent benefits, frameworks or startups». Una consulta compacta. Por eso hacemos ese paso de redacción de la consulta antes de usar realmente las herramientas de búsqueda. Se usa Tavily para obtener resultados de la web, que podemos revisar luego. Buscamos en Wikipedia, igual, con una consulta de búsqueda. Ahora vamos a `answer_question`; lo abrimos. Veamos el prompt: aquí pasamos instrucciones («eres un experto al que entrevista un analista») y aquí el contexto que obtuvimos de la búsqueda, que el experto usará para responder la pregunta. Aquí están los documentos en bruto obtenidos con las herramientas de búsqueda: todo el contexto externo de la búsqueda que pasamos al experto, y el experto nos da una respuesta rica. Esa es la salida final del experto. Esto vuelve a `ask_question`, busca de nuevo, responde; y solo permitimos dos respuestas en este caso, así que el experto responde dos veces y terminamos. Guardamos la entrevista en bruto (esa pila de mensajes) y escribimos nuestra sección final: un LLM la escribe, destilando toda la conversación en una buena sección final, exactamente lo que vemos aquí. Ese es el flujo de entrevista. Una vez que lo entiendes, todo lo demás es fácil, porque este es el núcleo del trabajo. La gran idea: creamos un analista de IA, un experto de IA, el experto tiene acceso a fuentes, y les dejamos conversar. Lo único que falta es añadir control para paralelizar esto para todos nuestros analistas. Volvemos al notebook; LangSmith es muy bueno para mirar por debajo y entender en detalle lo que ocurre, pero esa es la gran idea.

Obtenemos este buen resumen. Ahora la parte final: paralelizaremos todas esas entrevistas con MapReduce y definimos un estado global del grafo. `initiate_all_interviews` es una arista condicional que usaremos, y sigue lo que vimos antes: si hay retroalimentación humana, recreamos los analistas; si no, podemos usar MapReduce con la API `Send` para lanzar todas esas entrevistas en paralelo. Ya hablamos de la API `Send`: decimos básicamente «realiza una entrevista» y este es el estado que vamos a pasar; para cada analista de nuestro conjunto de analistas, pasamos el tema y el mensaje inicial, y lanzamos esa entrevista. Una vez recibidas todas las entrevistas, cada una resumida en una buena sección, tenemos un último prompt, el *reduce prompt*, que toma esas secciones individuales y las destila en un informe final: «eres un redactor técnico que crea un informe sobre el tema global; tienes un equipo de analistas que acaban de hacer estas entrevistas; recibirás la colección de memorandos o secciones; piénsalos, resúmelos», más instrucciones de formato (Markdown, etc.). Y unos pasos menores para escribir una conclusión, una introducción y juntarlo todo.

Hacemos varias cosas interesantes. Primero, creamos la entrevista como un subgrafo, porque el constructor de la entrevista tiene su propio estado, con ese historial interno de mensajes; no queremos eso como parte del estado global del grafo, así que lo encapsulamos como subgrafo. Es el concepto uno. El concepto dos es que usamos MapReduce, como mostramos aquí, para iniciar todas esas entrevistas en paralelo. Todo se muestra en el grafo final: primero, *human-in-the-loop* para crear tus analistas (concepto uno); segundo, encapsular esta entrevista como un subgrafo con su propio estado interno, su propio historial interno de mensajes y sus propias fuentes internas, que no queremos como parte del estado global; encapsularlo como subgrafo y usar paralelización dentro del subgrafo para hacer la búsqueda web y la búsqueda en Wikipedia a la vez; y MapReduce para paralelizar estas entrevistas entre todos nuestros analistas. Atamos así un montón de conceptos, y luego la fase *reduce* final, donde escribimos el informe basándonos en todas las secciones: una destilación reducida de esas secciones, escribimos una conclusión, una introducción, lo juntamos todo y terminamos.

Ejecutemos todo. Obtenemos nuestros tres analistas iniciales. Añadimos retroalimentación: «añade al CEO de una startup nativa de IA generativa». Lo añadimos como retroalimentación humana y reejecutamos: tres analistas nuevos. Actualizamos el estado para indicar que estamos satisfechos y vamos a terminar. Las entrevistas se realizan en paralelo, escribimos la introducción, la conclusión, finalizamos todo y podemos mirar el informe, sacándolo del estado: «Beneficios de adoptar LangGraph». Una buena introducción, un cuerpo de informe rico, un montón de fuentes bien formateadas, conclusión y lista de fuentes. No está mal. Veamos LangSmith: esta es nuestra ejecución final, 50.000 tokens, 30 céntimos, 35 segundos. Por supuesto, puedes ajustar estas cosas: reducir el número de fuentes, el contenido devuelto por cada fuente, el número de entrevistadores; es muy personalizable. Colapso todo: ahí está el flujo completo, cada entrevista realizada, todas en paralelo. Esto es como lo que vimos antes: cada entrevista, la escritura del informe (puedes profundizar), que destila todas esas secciones en un informe final, la introducción, la conclusión, la finalización que lo ata todo, y la salida renderizada abajo es nuestro informe final. LangSmith es muy útil para mirar la latencia total y el uso total de tokens. Lo bueno: cada entrevista tardó unos 23–24 segundos y la latencia total es de solo 35 segundos; claramente se ejecutaron en paralelo. Si no, se ejecutarían secuencialmente y la latencia sería unas tres veces mayor.

De vuelta en mi IDE, digamos que quiero ejecutarlo en Studio: módulo cuatro, carpeta `studio`, `research_assistant`; es lo mismo, todo lo que hemos hecho en el notebook está capturado aquí. Quiero mostrar una cosa en la arista condicional `initiate_all_interviews`: para la retroalimentación humana puse una palabra clave específica; si estamos satisfechos, simplemente escribimos «approve» y avanzamos. Es menos ambiguo que dejar algo vacío. Tengo una palabra clave de aprobación específica, y es la única diferencia que veremos al trabajar con esto en Studio. Voy a Studio: aquí está el grafo completo: fase de *human-in-the-loop*, retroalimentación humana, entrevistas, etc. Lo lanzo. Fijo un tema («los beneficios de usar LangGraph como framework de agentes»), tres analistas, y arranco. Se crean los analistas y nos detenemos, por supuesto, en la fase de *human-in-the-loop*. Añado un poco de retroalimentación: «añade a un CEO de una startup de IA generativa». Se regeneran; tenemos a este tipo, Alex, nuestro chico de la startup. Ahora escribo «approve» y se lanzan las entrevistas. Vemos las distintas fases y terminamos. Aquí está el informe final. Cuando tienes estos flujos más grandes, es muy agradable tenerlos en Studio porque puedes volver por el historial y mirar lo que pasó en cada nodo. Esto es lo que escribió la conclusión, esto es el contenido en bruto del informe, y puedo volver a mirar todas las distintas entrevistas: estas son las secciones finales escritas de cada entrevista, etc.

De vuelta en el notebook, para cerrar: hemos creado un sistema multiagente bastante bueno que puede automatizar la investigación. La investigación es una tarea tediosa y que consume mucho tiempo; la IA tiene mucho potencial para ayudar, y este es un sistema práctico que podría adaptarse a todo tipo de casos de uso de investigación. Es una buena ilustración de los conceptos de LangGraph, que reúne todo: memoria, *human-in-the-loop* y controlabilidad, combinados en un sistema multiagente ordenado, interesante y personalizable.

</details>

---

## Archivos de Studio del módulo 4

- `module-4/studio/langgraph.json`

- `module-4/studio/map_reduce.py`

- `module-4/studio/parallelization.py`

- `module-4/studio/research_assistant.py`

- `module-4/studio/sub_graphs.py`

---

## Resumen

| Lección | Idea central |
|---|---|
| L1 | Los reductores permiten escribir en la misma clave desde ramas paralelas. |
| L2 | Los subgrafos comparten claves con el padre. |
| L3 | `Send` crea ramas dinámicas. |
| L4 | Requiere `TAVILY_API_KEY`. |

## Checklist

- [ ] L1 — Parallelization
- [ ] L2 — Sub-graphs
- [ ] L3 — Map-reduce
- [ ] L4 — Research Assistant

## Siguiente

Módulo 5 · Memoria a largo plazo.

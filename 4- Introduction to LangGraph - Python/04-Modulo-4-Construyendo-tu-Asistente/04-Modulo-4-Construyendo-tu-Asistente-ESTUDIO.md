# Módulo 4 · Construyendo tu asistente — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** todos los *system prompts*, mensajes de ejemplo y mensajes de salida de este documento y de su ejemplo final están en **español de España**, y los prompts piden al modelo que responda en ese idioma. Los **nombres** de funciones, nodos y claves del estado (`search_web`, `generate_answer`, `context`, `conduct_interview`, `human_analyst_feedback`…) se mantienen en inglés porque son identificadores técnicos. Los textos de despedida de la entrevista y los títulos del informe (`## Ideas clave`, `## Fuentes`) se han traducido: son datos que el código busca, y las constantes del ejemplo final los mantienen coherentes.

> 📁 **Dónde ejecutar:** los fragmentos de las lecciones asumen que los ejecutas desde la **carpeta raíz del curso** con el entorno activado; los notebooks originales se sustituyen por *scripts* de Python. El ejemplo final (`04-Modulo-4-Ejemplo-Final.py`) funciona **lanzado desde cualquier carpeta**. Guía de preparación: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> **Curso:** *Introduction to LangGraph - Python* (LangChain Academy) · **Módulo 4**
> **Qué es este documento:** reorganización *práctica* de `04-Modulo-4-Construyendo-tu-Asistente.md` (que se conserva intacto en `_archivo/transcripciones-originales/`, con las transcripciones completas y el código original en inglés).
> **Fuentes:** transcripciones oficiales, notebooks de `langchain-ai/langchain-academy` (`module-4/`) y, donde se indica con 📘, la documentación oficial de LangChain/LangGraph. El vídeo de introducción del módulo no tiene transcripción.
> **Idioma del código:** comentarios, docstrings, *prompts* y mensajes al modelo en español de España (en el curso original están en inglés).
> **Requisito previo:** [Módulo 3](../03-Modulo-3-UX-y-Human-in-the-Loop/03-Modulo-3-UX-y-Human-in-the-Loop-ESTUDIO.md) (*breakpoints*, `update_state` y `as_node`) y [Módulo 2](../02-Modulo-2-Estado-y-Memoria/02-Modulo-2-Estado-y-Memoria-ESTUDIO.md) (reductores y esquemas de salida).

---

## Cómo usar esta guía

Cada lección sigue el mismo ritmo: `🎓 teoría → 💻 código inmediato → 🔍 lectura del resultado → 📌 tabla de conceptos`.

| Icono | Significado |
|---|---|
| 🎓 | Teoría basada en la transcripción del vídeo |
| 💻 | Código listo para copiar, comentado y con docstrings |
| 🔍 | Qué ha pasado / cómo leer el resultado |
| ⚠️ | Trampa frecuente o precaución |
| 📘 | **Ampliación oficial**: dato verificado en la documentación oficial (o comprobado ejecutándolo) que **no** aparece en el vídeo |
| 🖱️ | Paso en la interfaz de LangSmith Studio |
| 📌 | Tabla de conceptos de la lección |

> ⚠️ **De notebook a script.** Se han quitado `%pip install`, `getpass`/`_set_env` (las claves vienen del `.env` con `load_dotenv()`), `display(Image(...draw_mermaid_png()))` (se sustituye por `print(graph.get_graph().draw_mermaid())`), la comprobación de Colab y los `input()` interactivos. Lo que el notebook ejecuta con `await` (el SDK) se envuelve en una función `async` y se lanza con `asyncio.run(...)`. Los fragmentos de una misma lección **se acumulan**: cada bloque dice de cuál depende.

### Índice

| # | Lección | Qué aprenderás |
|---|---|---|
| 1 | [Parallelization](#lección-1--parallelization) | *Fan-out* / *fan-in*, reductores en ramas paralelas, orden de las actualizaciones |
| 2 | [Sub-graphs](#lección-2--sub-graphs) | Estados distintos por subgrafo, claves solapadas, `output_schema` |
| 3 | [Map-reduce](#lección-3--map-reduce) | La API `Send` y las ramas dinámicas |
| 4 | [Research Assistant](#lección-4--research-assistant) | Asistente multiagente: analistas, entrevistas en paralelo e informe final |
| – | [Resumen](#resumen-del-módulo-4) | Chuleta, trampas y checklist |
| – | [Ejemplo final integrador](#ejemplo-final-integrador-del-módulo-4) | Un programa con todo lo visto |

---

## 0 · Preparación específica del Módulo 4

| Necesidad | Para qué |
|---|---|
| Todo lo de los Módulos 1–3 (entorno, `.env`, `OPENAI_API_KEY`) | Base |
| **`TAVILY_API_KEY`** (cuenta gratuita en <https://tavily.com>) | Búsqueda web de las lecciones 1 y 4 |
| `langchain-tavily`, `langchain-community` y `wikipedia` (en `requirements.txt`) | Herramientas de búsqueda (Tavily y Wikipedia) |
| Acceso a internet | Wikipedia y Tavily son servicios en línea |
| (Opcional) `LANGSMITH_API_KEY` | Ver las trazas: subgrafos plegables y entrevistas en paralelo |

Las lecciones 1 (parte de ramas), 2 y las demos `paralelo` y `subgrafos` del ejemplo final **no necesitan modelo ni claves**.

⚠️ **Coste.** El asistente de investigación completo hace muchas llamadas: en el vídeo, una ejecución con tres analistas consumió **unos 50.000 tokens (≈ 0,30 USD) y 35 segundos**. Se puede abaratar bajando `MAX_ANALISTAS`, `MAX_TURNOS` o el número de resultados por búsqueda.

📘 **Aviso (comprobado ejecutándolo con `langchain-community 0.4.2`).** Al importar `langchain_community` aparece un `DeprecationWarning` que dice que **«`langchain-community` se está retirando y ya no recibe mantenimiento activo»**, con una guía de migración hacia paquetes de integración independientes (<https://github.com/langchain-ai/langchain-community/issues/674>). `WikipediaLoader` **sigue funcionando** y es el que usa el curso; aquí se mantiene.

⚠️ **Python.** El curso pide Python >3.11 y <3.14 (ver la [Bienvenida](../00-Bienvenida-y-preparacion.md)). Los paquetes de este módulo (`wikipedia`, `langchain-community`, `langchain-tavily`) **no se han probado en Python 3.14** en este trabajo; las pruebas se hicieron con Python 3.13.

---

## Mapa mental del módulo

```
 CONTROLABILIDAD ────────────────────────────────────────────────────────────────────────────
   PARALELIZACIÓN (L.1) ... varias aristas desde un nodo ⇒ mismos pasos en paralelo
                            └─ misma clave escrita por varias ramas ⇒ necesita REDUCTOR
   SUBGRAFOS (L.2) ........ cada parte con su estado; se comunican por CLAVES SOLAPADAS
                            └─ output_schema = lo único que vuelve al padre
   MAP-REDUCE (L.3) ....... Send(nodo, estado) ⇒ nº de ramas decidido por los DATOS
 ────────────────────────────────────────────────────────────────────────────────────────────
                                         │
                                         ▼
 ASISTENTE DE INVESTIGACIÓN (L.4)
   tema ─► [crear analistas] ─► ⏸ feedback humano (M.3) ─► Send × analistas ─► [entrevista (subgrafo)] ─┐
                  ▲__________________│ (si hay feedback)       │   pregunta → web ‖ Wikipedia → respuesta│
                                                              │   → sección                              │
   informe final ◄─ intro ‖ cuerpo ‖ conclusión ◄─────────────┴──────── reduce: junta las secciones ◄───┘
```

---

## Lección 1 · Parallelization

**Objetivo:** ejecutar nodos en paralelo (*fan-out* / *fan-in*) y combinar sus resultados con reductores.

### 1.1 Un flujo lineal (punto de partida)

🎓 **Teoría.** Expandir (*fan-out*) y reunir (*fan-in*) es algo que a menudo se quiere hacer en los grafos. Se parte de un grafo lineal **A → B → C → D** con **una única clave de estado** sin reductor: cada nodo simplemente **sobrescribe** el estado.

💻 **Código** — `module-4/parallelization.ipynb`

```python
"""Lección 1.1 · Flujo lineal A→B→C→D: cada nodo sobrescribe el estado."""
from typing import Any, List

from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict


class State(TypedDict):
    """Estado con una lista SIN función reductora."""

    state: List[str]


class ReturnNodeValue:
    """Nodo que añade un valor fijo («su secreto») a la lista y muestra lo que había."""

    def __init__(self, node_secret: str):
        self._value = node_secret

    def __call__(self, state: State) -> Any:
        print(f"Añadiendo {self._value} a {state['state']}")
        return {"state": [self._value]}


# Añadir nodos
builder = StateGraph(State)

# Inicializar cada nodo con su valor
builder.add_node("a", ReturnNodeValue("Soy A"))
builder.add_node("b", ReturnNodeValue("Soy B"))
builder.add_node("c", ReturnNodeValue("Soy C"))
builder.add_node("d", ReturnNodeValue("Soy D"))

# Flujo
builder.add_edge(START, "a")
builder.add_edge("a", "b")
builder.add_edge("b", "c")
builder.add_edge("c", "d")
builder.add_edge("d", END)
graph = builder.compile()
print(graph.get_graph().draw_mermaid())

print(graph.invoke({"state": []}))  # → {'state': ['Soy D']}: el último nodo sobrescribe
```

### 1.2 *Fan-out* y *fan-in*: el error de escritura concurrente

🎓 **Teoría.** Para ejecutar B y C **en el mismo paso** basta con crear una arista de A a B y otra de A a C, y luego de B a D y de C a D. El dibujo muestra A como un paso, **B y C juntos en el mismo paso** y D como tercero. Pero al ejecutarlo se produce un error: la clave de estado **«solo puede recibir un valor por paso»**. B y C escriben a la vez en la misma clave, y el grafo **no sabe cuál conservar**.

> **Regla:** si varios nodos del **mismo paso** (paralelos) escriben en la **misma clave**, esa clave necesita un ***reducer*** que agregue las actualizaciones.

💻 **Código** — depende de 1.1 (reutiliza `State` y `ReturnNodeValue`)

```python
"""Lección 1.2 · Fan-out/fan-in sin reductor ⇒ InvalidUpdateError."""
from langgraph.errors import InvalidUpdateError

builder = StateGraph(State)
builder.add_node("a", ReturnNodeValue("Soy A"))
builder.add_node("b", ReturnNodeValue("Soy B"))
builder.add_node("c", ReturnNodeValue("Soy C"))
builder.add_node("d", ReturnNodeValue("Soy D"))

# Flujo: A se expande a B y C (fan-out) y ambos confluyen en D (fan-in)
builder.add_edge(START, "a")
builder.add_edge("a", "b")
builder.add_edge("a", "c")
builder.add_edge("b", "d")
builder.add_edge("c", "d")
builder.add_edge("d", END)
graph = builder.compile()

try:
    graph.invoke({"state": []})
except InvalidUpdateError as e:
    print(f"Se produjo un error: {e}")
```

🔍 **Qué verás:** `At key 'state': Can receive only one value per step. Use an Annotated key to handle multiple values.` (el mensaje de la librería está en inglés; es texto de LangGraph, no del curso).

📘 **Ampliación oficial (documentación de la API de grafos).** Cuando una arista tiene varios destinos, «todos esos nodos de destino se ejecutarán en paralelo como parte del siguiente *superstep*» (traducción nuestra); y cada clave del estado tiene **su propia función reductora independiente**.

### 1.3 La solución: un reductor que añade

🎓 **Teoría.** Se define la clave con un reductor, `Annotated[list, operator.add]`: todas las actualizaciones se **añaden** a la lista. Ahora B y C pueden escribir a la vez en la misma clave.

💻 **Código** — depende de 1.1

```python
"""Lección 1.3 · El mismo grafo con operator.add como reductor."""
import operator
from typing import Annotated


class State(TypedDict):
    """El reductor ``operator.add`` hace que la lista solo pueda crecer (añadir)."""

    state: Annotated[list, operator.add]


builder = StateGraph(State)
builder.add_node("a", ReturnNodeValue("Soy A"))
builder.add_node("b", ReturnNodeValue("Soy B"))
builder.add_node("c", ReturnNodeValue("Soy C"))
builder.add_node("d", ReturnNodeValue("Soy D"))

builder.add_edge(START, "a")
builder.add_edge("a", "b")
builder.add_edge("a", "c")
builder.add_edge("b", "d")
builder.add_edge("c", "d")
builder.add_edge("d", END)
graph = builder.compile()

print(graph.invoke({"state": []}))  # → {'state': ['Soy A', 'Soy B', 'Soy C', 'Soy D']}
```

🔍 **Cómo leerlo:** B y C se ejecutan en el mismo paso y ambas se **añaden** a la lista; D recibe el estado con A, B y C.

### 1.4 Ramas de distinta longitud

🎓 **Teoría.** Con dos ramas, una de **dos pasos** (B → B2) y otra de uno (C), B y C se ejecutan a la vez (son el primer paso de cada rama), pero **D espera a que termine todo en la otra rama**: `add_edge(["b2", "c"], "d")` (con una **lista** de orígenes) hace que D solo se ejecute cuando **todos** hayan terminado. En el estado final el orden es A, B, C, B2, D. ¿Por qué C antes que B2 si «van juntos»? **El orden de las actualizaciones dentro del mismo paso lo decide LangGraph y no se puede controlar** por defecto.

💻 **Código** — depende de 1.3

```python
"""Lección 1.4 · Ramas desiguales: D espera a que terminen B2 y C."""
builder = StateGraph(State)
builder.add_node("a", ReturnNodeValue("Soy A"))
builder.add_node("b", ReturnNodeValue("Soy B"))
builder.add_node("b2", ReturnNodeValue("Soy B2"))
builder.add_node("c", ReturnNodeValue("Soy C"))
builder.add_node("d", ReturnNodeValue("Soy D"))

builder.add_edge(START, "a")
builder.add_edge("a", "b")
builder.add_edge("a", "c")
builder.add_edge("b", "b2")
builder.add_edge(["b2", "c"], "d")  # lista de orígenes: D espera a TODOS
builder.add_edge("d", END)
graph = builder.compile()

print(graph.invoke({"state": []}))  # → ['Soy A', 'Soy B', 'Soy C', 'Soy B2', 'Soy D']
```

### 1.5 Controlar el orden con un reductor propio

🎓 **Teoría.** Si quieres controlar el orden, escribe un **reductor propio**: aquí concatena y **ordena** los valores tras cada actualización. El resultado pasa a ser A, B, B2, C, D.

💻 **Código** — depende de 1.4

```python
"""Lección 1.5 · Un reductor propio que ordena los valores."""


def sorting_reducer(left, right):
    """Combina y ordena los valores de una lista.

    Args:
        left: valor actual (lista o elemento suelto).
        right: valor nuevo (lista o elemento suelto).

    Returns:
        La lista combinada y ordenada.
    """
    if not isinstance(left, list):
        left = [left]
    if not isinstance(right, list):
        right = [right]

    return sorted(left + right, reverse=False)


class State(TypedDict):
    """``sorting_reducer`` ordena los valores del estado."""

    state: Annotated[list, sorting_reducer]


builder = StateGraph(State)
builder.add_node("a", ReturnNodeValue("Soy A"))
builder.add_node("b", ReturnNodeValue("Soy B"))
builder.add_node("b2", ReturnNodeValue("Soy B2"))
builder.add_node("c", ReturnNodeValue("Soy C"))
builder.add_node("d", ReturnNodeValue("Soy D"))

builder.add_edge(START, "a")
builder.add_edge("a", "b")
builder.add_edge("a", "c")
builder.add_edge("b", "b2")
builder.add_edge(["b2", "c"], "d")
builder.add_edge("d", END)
graph = builder.compile()

print(graph.invoke({"state": []}))  # → ['Soy A', 'Soy B', 'Soy B2', 'Soy C', 'Soy D']
```

### 1.6 Un caso realista: dos fuentes de búsqueda en paralelo

🎓 **Teoría.** Un pequeño precursor del asistente final: un LLM y un grafo simple con `question`, `answer` y `context`. `context` es una **lista con `operator.add`** (pista de que se escribirá desde nodos paralelos). Hay dos nodos de búsqueda distintos: **`search_web`** (Tavily, con la clave `TAVILY_API_KEY`) y **`search_wikipedia`** (`WikipediaLoader`); ambos formatean los documentos y los escriben en `context` **como lista**. Después, **`generate_answer`** toma `context` y `question`, forma un prompt y llama al LLM. El grafo: `START → (search_web | search_wikipedia) → generate_answer → END`. Es un buen caso práctico: recuperar información de varias fuentes y agregarla en una clave para usarla luego en la generación de respuestas.

💻 **Código** — necesita `OPENAI_API_KEY`, `TAVILY_API_KEY` e internet

```python
"""Lección 1.6 · Búsqueda web + Wikipedia en paralelo hacia la misma clave `context`."""
import operator
from typing import Annotated

from langchain_community.document_loaders import WikipediaLoader
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langchain_tavily import TavilySearch  # nombre actual del paquete (actualizado desde el vídeo)
from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict

llm = ChatOpenAI(model="gpt-4o", temperature=0)


class State(TypedDict):
    """Estado: pregunta, respuesta y el contexto que escriben las dos búsquedas."""

    question: str
    answer: str
    context: Annotated[list, operator.add]


def search_web(state: State) -> dict:
    """Recupera documentos de la búsqueda web."""
    tavily_search = TavilySearch(max_results=3)
    data = tavily_search.invoke({"query": state["question"]})
    search_docs = data.get("results", data)

    # Formato
    formatted_search_docs = "\n\n---\n\n".join(
        [f'<Document href="{doc["url"]}">\n{doc["content"]}\n</Document>' for doc in search_docs]
    )
    return {"context": [formatted_search_docs]}


def search_wikipedia(state: State) -> dict:
    """Recupera documentos de Wikipedia."""
    search_docs = WikipediaLoader(query=state["question"], load_max_docs=2).load()

    # Formato
    formatted_search_docs = "\n\n---\n\n".join(
        [
            f'<Document source="{doc.metadata["source"]}" page="{doc.metadata.get("page", "")}">\n'
            f"{doc.page_content}\n</Document>"
            for doc in search_docs
        ]
    )
    return {"context": [formatted_search_docs]}


def generate_answer(state: State) -> dict:
    """Responde la pregunta usando el contexto reunido."""
    context = state["context"]
    question = state["question"]

    answer_template = "Responde a la pregunta {question} usando este contexto: {context}"
    answer_instructions = answer_template.format(question=question, context=context)

    answer = llm.invoke([SystemMessage(content=answer_instructions)] + [HumanMessage(content="Responde a la pregunta.")])
    return {"answer": answer}  # se guarda el mensaje de IA completo


builder = StateGraph(State)
builder.add_node("search_web", search_web)
builder.add_node("search_wikipedia", search_wikipedia)
builder.add_node("generate_answer", generate_answer)

builder.add_edge(START, "search_wikipedia")
builder.add_edge(START, "search_web")
builder.add_edge("search_wikipedia", "generate_answer")
builder.add_edge("search_web", "generate_answer")
builder.add_edge("generate_answer", END)
graph = builder.compile()
print(graph.get_graph().draw_mermaid())

result = graph.invoke({"question": "¿Cómo fueron los resultados de Nvidia en el segundo trimestre de 2025?"})
print(result["answer"].content)
```

🔍 **Qué ha pasado:** las dos búsquedas se ejecutan en el mismo paso y escriben en `context` (que tiene reductor); `generate_answer` espera a ambas y responde con todo el contexto.

⚠️ **Trampas**

- `TavilySearch` devuelve un diccionario con la clave `results`; por eso el código hace `data.get("results", data)`. (El curso marca esta línea como «actualizada desde el vídeo»: el vídeo usaba la herramienta antigua.)
- **`context` es una lista y los nodos devuelven una lista de un elemento** (`[formatted_search_docs]`), para que `operator.add` la concatene.
- Sin `TAVILY_API_KEY`, la búsqueda web falla.

### 1.7 Con la API de LangGraph y en Studio

🎓 **Teoría.** El grafo de paralelización se despliega en local en Studio (grafo **`parallelization`**) y se usa con el SDK dando la URL y el `assistant_id`. Cada evento de `stream` tiene un objeto `data` que es el estado; el curso imprime solo `answer`. En Studio se ven además las salidas intermedias: la búsqueda web, la de Wikipedia, el contexto y la respuesta.

💻 **Código** — necesita el servidor en marcha (ver [«Archivos de Studio»](#archivos-de-studio-del-módulo-4)) con las claves del modelo y de Tavily

```python
"""Lección 1.7 · El grafo `parallelization` con el SDK de LangGraph."""
import asyncio

from langgraph_sdk import get_client


async def paralelizacion_sdk() -> None:
    """Lanza el grafo y muestra solo la respuesta final."""
    client = get_client(url="http://127.0.0.1:2024")
    thread = await client.threads.create()
    input_question = {"question": "¿Cómo fueron los resultados de Nvidia en el segundo trimestre de 2025?"}
    async for event in client.runs.stream(
        thread["thread_id"], assistant_id="parallelization", input=input_question, stream_mode="values"
    ):
        # Comprueba si ya se ha añadido `answer` al estado
        if event.data is not None:
            answer = event.data.get("answer", None)
            if answer:
                print(answer["content"])


asyncio.run(paralelizacion_sdk())
```

### 📌 Conceptos de la Lección 1

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Fan-out / fan-in** | Expandir un nodo a varios y reunirlos después | `add_edge("a","b")` + `add_edge("a","c")`; `add_edge("b","d")` + `add_edge("c","d")` |
| **Paso (*super-step*)** | Los nodos paralelos se ejecutan en el mismo paso | — |
| **`InvalidUpdateError`** | Dos nodos del mismo paso escriben la misma clave sin reductor | `Can receive only one value per step` |
| **Reductor** | Función que agrega las escrituras concurrentes de una clave | `Annotated[list, operator.add]` |
| **Esperar a varias ramas** | Lista de orígenes: el destino espera a todos | `add_edge(["b2", "c"], "d")` |
| **Orden dentro de un paso** | No es controlable por defecto; sí con un reductor propio | `sorting_reducer` |
| **Devolver listas** | En claves con `operator.add`, el nodo devuelve una lista | `return {"context": [texto]}` |
| **Búsqueda en paralelo** | Varias fuentes escribiendo en `context` | `TavilySearch`, `WikipediaLoader` |

---

## Lección 2 · Sub-graphs

**Objetivo:** componer grafos como subgrafos con estados distintos que se comunican con el padre mediante claves solapadas.

### 2.1 Qué son y cómo se comunican: claves solapadas

🎓 **Teoría.** Los **subgrafos** permiten crear y gestionar **estados distintos en partes distintas** del grafo; son muy útiles para sistemas multiagente, como equipos de agentes con su propio estado. El ejemplo de juguete: un sistema que acepta *logs* y hace dos cosas separadas, **resumirlos** y **encontrar modos de fallo**, cada una en un subgrafo. Lo clave es **cómo se comunican** el grafo padre y los subgrafos: con **claves solapadas** (*overlapping keys*). Si el padre tiene una clave que ambos subgrafos necesitan (en el vídeo, `docs`; en el código, `cleaned_logs`), basta con añadirla al estado de cada subgrafo. Si el padre quiere recoger un informe de un subgrafo, basta con que la clave del informe esté en ambos estados. Las claves internas de un subgrafo (`summary`, `failures`…) no tienen por qué estar en el padre.

📘 **Ampliación oficial (documentación de subgrafos).** Hay dos formas de usarlos: **llamar al subgrafo dentro de una función de nodo** (cuando padre e hijo tienen esquemas **sin claves comunes**) o **añadir el subgrafo compilado directamente como nodo** con `add_node` (cuando comparten claves), que es lo que hace el curso. Los subgrafos con estado **heredan el *checkpointer* del padre**, y el padre debe compilarse con uno para que funcionen las capacidades de persistencia del subgrafo.

### 2.2 Los logs y el subgrafo de análisis de fallos

💻 **Código** — `module-4/sub-graph.ipynb`

```python
"""Lección 2.2 · Estructura de un log y subgrafo de análisis de fallos."""
from operator import add
from typing import Annotated, List, Optional

from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict


class Log(TypedDict):
    """Estructura de los logs."""

    id: str
    question: str
    docs: Optional[List]
    answer: str
    grade: Optional[int]
    grader: Optional[str]
    feedback: Optional[str]


# Subgrafo de análisis de fallos
class FailureAnalysisState(TypedDict):
    """Estado interno del subgrafo: toda la información que necesita."""

    cleaned_logs: List[Log]
    failures: List[Log]
    fa_summary: str
    processed_logs: List[str]


class FailureAnalysisOutputState(TypedDict):
    """Esquema de SALIDA: solo lo que queremos devolver al grafo padre."""

    fa_summary: str
    processed_logs: List[str]


def get_failures(state: FailureAnalysisState) -> dict:
    """Obtiene los logs que contienen un fallo."""
    cleaned_logs = state["cleaned_logs"]
    failures = [log for log in cleaned_logs if "grade" in log]
    return {"failures": failures}


def generate_summary(state: FailureAnalysisState) -> dict:
    """Genera un resumen de los fallos (función de juguete: aquí iría un resumidor real)."""
    failures = state["failures"]
    fa_summary = "Recuperación de baja calidad de la documentación de Chroma."
    return {
        "fa_summary": fa_summary,
        "processed_logs": [f"failure-analysis-on-log-{failure['id']}" for failure in failures],
    }


fa_builder = StateGraph(state_schema=FailureAnalysisState, output_schema=FailureAnalysisOutputState)
fa_builder.add_node("get_failures", get_failures)
fa_builder.add_node("generate_summary", generate_summary)
fa_builder.add_edge(START, "get_failures")
fa_builder.add_edge("get_failures", "generate_summary")
fa_builder.add_edge("generate_summary", END)

graph = fa_builder.compile()
print(graph.get_graph().draw_mermaid())
```

🔍 **Cómo leerlo:** el esquema de salida **fija lo único que devuelve el subgrafo**; el estado interno (`cleaned_logs`, `failures`…) queda para uso propio. Los nodos son funciones de juguete que ilustran los conceptos.

### 2.3 El subgrafo de resumen de preguntas

💻 **Código** — depende de 2.2

```python
"""Lección 2.3 · Subgrafo de resumen de preguntas."""


class QuestionSummarizationState(TypedDict):
    """Estado interno del subgrafo de resumen."""

    cleaned_logs: List[Log]
    qs_summary: str
    report: str
    processed_logs: List[str]


class QuestionSummarizationOutputState(TypedDict):
    """Esquema de SALIDA: solo el informe y los logs procesados."""

    report: str
    processed_logs: List[str]


def generate_summary(state: QuestionSummarizationState) -> dict:
    """Resume las preguntas (función de juguete)."""
    cleaned_logs = state["cleaned_logs"]
    summary = "Las preguntas se centran en el uso de ChatOllama y del almacén vectorial Chroma."
    return {"qs_summary": summary, "processed_logs": [f"summary-on-log-{log['id']}" for log in cleaned_logs]}


def send_to_slack(state: QuestionSummarizationState) -> dict:
    """«Envía» el resumen a Slack (función de juguete)."""
    qs_summary = state["qs_summary"]
    report = "foo bar baz"
    return {"report": report}


qs_builder = StateGraph(QuestionSummarizationState, output_schema=QuestionSummarizationOutputState)
qs_builder.add_node("generate_summary", generate_summary)
qs_builder.add_node("send_to_slack", send_to_slack)
qs_builder.add_edge(START, "generate_summary")
qs_builder.add_edge("generate_summary", "send_to_slack")
qs_builder.add_edge("send_to_slack", END)

graph = qs_builder.compile()
print(graph.get_graph().draw_mermaid())
```

### 2.4 El grafo padre: el reductor de `processed_logs` y por qué `cleaned_logs` no lo necesita

🎓 **Teoría.** Estado del padre: la entrada (`raw_logs`), `cleaned_logs` (que se pasa a los subgrafos), y lo que se devuelve al usuario: `fa_summary` (solo lo produce el subgrafo de fallos), `report` (solo el de resumen) y **`processed_logs`, que producen ambos**, así que necesita un **reductor** (los dos escriben en la misma clave).

La pregunta del vídeo: ¿por qué en una primera versión `cleaned_logs` también tenía reductor, si es solo la entrada de los subgrafos? Porque **el estado de salida de un subgrafo contiene todas sus claves, aunque no las haya modificado**: sin esquema de salida, ambos subgrafos devolverían `cleaned_logs` al padre y **colisionarían**. La solución es sencilla: usar **esquemas de salida** que **no incluyan `cleaned_logs`** (lo que ya hacen `FailureAnalysisOutputState` y `QuestionSummarizationOutputState`). Entonces `cleaned_logs` no necesita reductor, mientras que `processed_logs` sí, porque ambos subgrafos lo escriben.

💻 **Código** — depende de 2.2 y 2.3 (los dos `*_builder`)

```python
"""Lección 2.4 · Grafo padre con los dos subgrafos ejecutándose en paralelo."""


# Grafo de entrada: versión 1 (la primera del notebook); ``cleaned_logs`` lleva reductor
class EntryGraphState(TypedDict):
    """Estado del padre (versión con reductor también en ``cleaned_logs``)."""

    raw_logs: List[Log]
    cleaned_logs: Annotated[List[Log], add]  # esta clave la USAN los dos subgrafos
    fa_summary: str  # solo se genera en el subgrafo de análisis de fallos
    report: str  # solo se genera en el subgrafo de resumen de preguntas
    processed_logs: Annotated[List[int], add]  # se genera en AMBOS subgrafos


# Versión 2: gracias a los esquemas de salida, ``cleaned_logs`` ya NO necesita reductor
class EntryGraphState(TypedDict):  # noqa: F811 (se redefine a propósito, como en el notebook)
    """Estado del padre (versión final)."""

    raw_logs: List[Log]
    cleaned_logs: List[Log]
    fa_summary: str  # solo se genera en el subgrafo de análisis de fallos
    report: str  # solo se genera en el subgrafo de resumen de preguntas
    processed_logs: Annotated[List[int], add]  # se genera en AMBOS subgrafos


def clean_logs(state: EntryGraphState) -> dict:
    """Limpia los logs de entrada (aquí, los devuelve tal cual)."""
    raw_logs = state["raw_logs"]
    # Limpieza de datos: raw_logs -> docs
    cleaned_logs = raw_logs
    return {"cleaned_logs": cleaned_logs}


entry_builder = StateGraph(EntryGraphState)
entry_builder.add_node("clean_logs", clean_logs)
entry_builder.add_node("question_summarization", qs_builder.compile())  # un subgrafo compilado ES un nodo
entry_builder.add_node("failure_analysis", fa_builder.compile())

entry_builder.add_edge(START, "clean_logs")
entry_builder.add_edge("clean_logs", "failure_analysis")
entry_builder.add_edge("clean_logs", "question_summarization")
entry_builder.add_edge("failure_analysis", END)
entry_builder.add_edge("question_summarization", END)

graph = entry_builder.compile()

# xray=1 muestra también la estructura interna de los grafos anidados
print(graph.get_graph(xray=1).draw_mermaid())
```

### 2.5 Ejecutarlo con logs de prueba

💻 **Código** — depende de 2.4

```python
"""Lección 2.5 · Ejecutar el grafo con dos logs ficticios."""
question_answer = Log(
    id="1",
    question="¿Cómo puedo importar ChatOllama?",
    answer="Para importar ChatOllama, usa: 'from langchain_community.chat_models import ChatOllama.'",
)

question_answer_feedback = Log(
    id="2",
    question="¿Cómo uso el almacén vectorial Chroma?",
    answer="Para usar Chroma, define: rag_chain = create_retrieval_chain(retriever, question_answer_chain).",
    grade=0,
    grader="Document Relevance Recall",
    feedback="Los documentos recuperados hablan de almacenes vectoriales en general, pero no de Chroma en concreto",
)

raw_logs = [question_answer, question_answer_feedback]
print(graph.invoke({"raw_logs": raw_logs}))
```

🔍 **Qué verás:** `fa_summary` y `report` rellenos, y `processed_logs` con entradas de **ambos** subgrafos (`failure-analysis-on-log-2`, `summary-on-log-1`, `summary-on-log-2`, en el orden que decida LangGraph).

📘 **Comprobación (ejecutada con `langgraph 1.2.17`).** Si **quitas los `output_schema`** de los dos subgrafos y dejas `cleaned_logs` sin reductor en el padre, el resultado es un `InvalidUpdateError` en la clave `cleaned_logs`: justo el problema que explica el vídeo. Con los esquemas de salida (o con el reductor), funciona. El ejemplo final lo demuestra (`python 04-Modulo-4-Ejemplo-Final.py subgrafos`).

### 2.6 Trazas más legibles

🎓 **Teoría.** Una ventaja de los subgrafos: **hacen las trazas de LangSmith mucho más legibles**. Los dos subgrafos aparecen encapsulados y **plegables**; se pueden abrir para ver los pasos internos y cerrarlos para mirar otras partes del sistema. Con sistemas grandes y complejos es especialmente útil. *(Necesita `LANGSMITH_API_KEY` y `LANGSMITH_TRACING=true`.)*

### 📌 Conceptos de la Lección 2

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Subgrafo** | Grafo compilado usado como nodo de otro, con su propio estado | `add_node("nombre", sub_builder.compile())` |
| **Claves solapadas** | La comunicación padre↔subgrafo: las claves comunes se comparten | Mismo nombre en ambos estados |
| **Claves internas** | Solo existen en el subgrafo (`failures`, `qs_summary`) | — |
| **`output_schema`** | Limita lo que devuelve el subgrafo (evita colisiones) | `StateGraph(Estado, output_schema=Salida)` |
| **Reductor en el padre** | Necesario si dos subgrafos escriben la misma clave | `Annotated[List[int], add]` |
| **`xray`** | Muestra la estructura interna del grafo anidado | `graph.get_graph(xray=1)` |
| **Trazas** | Los subgrafos se ven plegables en LangSmith | — |
| 📘 **Dos formas** | Subgrafo como nodo (claves comunes) o llamado desde un nodo (esquemas distintos) | — |

---

## Lección 3 · Map-reduce

**Objetivo:** repartir el trabajo entre ramas creadas dinámicamente con la API `Send` y combinar los resultados.

### 3.1 Qué es y el ejemplo de juguete

🎓 **Teoría.** **MapReduce** es un método eficiente de **descomposición de tareas y procesamiento en paralelo**, en dos fases: ***map***, que toma una tarea, la divide en subtareas y las hace todas en paralelo; y ***reduce***, que agrega los resultados de todas esas subtareas.

El ejemplo del curso: en la fase *map* se crea un conjunto de **chistes** sobre un tema; en la fase *reduce* se **elige el mejor**. Se preparan tres *prompts*: uno para generar una lista de subtemas relacionados con el tema del usuario, otro para crear un chiste de cada subtema y otro para elegir el mejor. Los esquemas Pydantic `Subjects` (lista de cadenas) y `BestJoke` (el índice del mejor) fijan la **salida estructurada** del LLM. El estado global tiene `topic`, `subjects` y **`jokes` con `operator.add`**: todos los nodos *map* escribirán en esa misma lista, que será la agregación de todos los chistes.

💻 **Código** — `module-4/map-reduce.ipynb`

```python
"""Lección 3.1 · Prompts, esquemas de salida estructurada y estado global del map-reduce."""
import operator
from typing import Annotated

from langchain_openai import ChatOpenAI
from pydantic import BaseModel
from typing_extensions import TypedDict

# Prompts que usaremos
SUBJECTS_PROMPT = "Genera una lista de 3 subtemas relacionados con este tema general: {topic}."
JOKE_PROMPT = "Genera un chiste sobre {subject}. Escríbelo en español de España."
BEST_JOKE_PROMPT = (
    "A continuación hay varios chistes sobre {topic}. ¡Elige el mejor! Devuelve el ID del mejor, "
    "empezando por 0 como ID del primer chiste. Chistes: \n\n  {jokes}"
)

# LLM
model = ChatOpenAI(model="gpt-4o", temperature=0)


class Subjects(BaseModel):
    """Salida estructurada: lista de subtemas."""

    subjects: list[str]


class BestJoke(BaseModel):
    """Salida estructurada: índice del mejor chiste (0 = el primero)."""

    id: int


class OverallState(TypedDict):
    """Estado global: ``jokes`` recibe lo que escriban TODAS las ramas «map»."""

    topic: str
    subjects: list
    jokes: Annotated[list, operator.add]
    best_selected_joke: str
```

### 3.2 La fase *map* con `Send`

🎓 **Teoría.** `generate_topics` toma el tema del estado, forma el *prompt* y lo ejecuta con **`with_structured_output(Subjects)`**: la salida del LLM se restringe a un esquema, aquí una lista. Lo que viene es el verdadero trabajo: tenemos la lista `subjects` en el estado y la **API `Send`** es la pieza clave: se itera por la lista y, **para cada sujeto, se envía a un nodo concreto** (`generate_joke`). Ventajas, al menos dos:

1. La lista puede tener **cualquier longitud**: LangGraph crea automáticamente un nodo `generate_joke` por cada elemento. No hace falta crear a mano las aristas.
2. Se pueden **pasar cosas arbitrarias**: el nodo `generate_joke` tiene **su propio estado** (`JokeState`, que aquí solo contiene el sujeto), **desacoplado del estado global**. Lo volveremos a usar en el asistente final.

El nodo `generate_joke` devuelve `jokes` **como lista** para que se añada a la lista global con el reductor. Sutileza: escribe en una clave del **estado global** (`jokes`), aunque su entrada sea `JokeState`.

📘 **Ampliación oficial (documentación de la API de grafos).** «El número de objetos puede no conocerse de antemano (es decir, el número de aristas puede no conocerse)» y «`Send` toma dos argumentos: el primero es el nombre del nodo y el segundo es el estado que se le pasa» (traducción nuestra).

💻 **Código** — depende de 3.1

```python
"""Lección 3.2 · Fase «map»: generar subtemas y lanzar un nodo por subtema con Send."""
from langgraph.types import Send


def generate_topics(state: OverallState) -> dict:
    """Pide al modelo una lista de subtemas del tema dado (salida estructurada)."""
    prompt = SUBJECTS_PROMPT.format(topic=state["topic"])
    response = model.with_structured_output(Subjects).invoke(prompt)
    return {"subjects": response.subjects}


def continue_to_jokes(state: OverallState) -> list[Send]:
    """Arista condicional: un ``Send`` por cada subtema, hacia el nodo ``generate_joke``."""
    return [Send("generate_joke", {"subject": s}) for s in state["subjects"]]


class JokeState(TypedDict):
    """Estado PROPIO del nodo «map»: no tiene por qué parecerse al global."""

    subject: str


class Joke(BaseModel):
    """Salida estructurada: un chiste."""

    joke: str


def generate_joke(state: JokeState) -> dict:
    """Genera un chiste sobre el subtema recibido y lo escribe en la lista global ``jokes``."""
    prompt = JOKE_PROMPT.format(subject=state["subject"])
    response = model.with_structured_output(Joke).invoke(prompt)
    return {"jokes": [response.joke]}
```

### 3.3 La fase *reduce* y el grafo completo

🎓 **Teoría.** La fase *reduce* es muy simple: `jokes` ya está en el estado como lista; se une en una sola cadena, se pasa al *prompt* `BEST_JOKE_PROMPT` y se pide a un LLM que elija el mejor, que responde con el **índice** (`BestJoke` es un entero). Se devuelve `state["jokes"][response.id]`. En el grafo, la **línea discontinua** del dibujo indica la arista condicional: `add_conditional_edges("generate_topics", continue_to_jokes, ["generate_joke"])`; el tercer argumento declara a qué nodos puede ir.

💻 **Código** — depende de 3.2

```python
"""Lección 3.3 · Fase «reduce» y grafo completo."""
from langgraph.graph import END, START, StateGraph


def best_joke(state: OverallState) -> dict:
    """Fase «reduce»: elige el mejor chiste de la lista."""
    jokes = "\n\n".join(state["jokes"])
    prompt = BEST_JOKE_PROMPT.format(topic=state["topic"], jokes=jokes)
    response = model.with_structured_output(BestJoke).invoke(prompt)
    return {"best_selected_joke": state["jokes"][response.id]}


# Construimos el grafo: aquí juntamos todo
graph = StateGraph(OverallState)
graph.add_node("generate_topics", generate_topics)
graph.add_node("generate_joke", generate_joke)
graph.add_node("best_joke", best_joke)
graph.add_edge(START, "generate_topics")
graph.add_conditional_edges("generate_topics", continue_to_jokes, ["generate_joke"])
graph.add_edge("generate_joke", "best_joke")
graph.add_edge("best_joke", END)

# Compilamos el grafo
app = graph.compile()
print(app.get_graph().draw_mermaid())

# Llamamos al grafo: aquí se genera la lista de chistes
for s in app.stream({"topic": "animales"}):
    print(s)
```

🔍 **Qué verás:** primero `generate_topics` con la lista de subtemas; después **una actualización de `generate_joke` por subtema** (un nodo por cada elemento, en paralelo); por último `best_joke` con el chiste elegido. Con otro tema o con otra lista, el número de ramas cambia solo.

⚠️ **Trampas**

- `Send` se importa de **`langgraph.types`**.
- El nodo *map* recibe **el estado que le pasas en `Send`**, no el estado global: por eso su anotación es `JokeState`.
- Si el nodo *map* devuelve un valor suelto en vez de una lista, el reductor `operator.add` fallará: devuelve `[valor]`.

### 3.4 Trazas y Studio

🎓 **Teoría.** En **LangSmith** se ve cada paso: `generate_topics` produce la lista de sujetos; la arista condicional con `Send` crea tantas llamadas a `generate_joke` como sujetos; cada una hace una llamada al modelo con salida estructurada (una cadena); y `best_joke` recibe todos los chistes y devuelve el índice elegido. **Automatiza la paralelización**. 🖱️ **En Studio** (grafo `map_reduce`, archivo `map_reduce.py` del curso): con el tema «animals» se ve la lista de sujetos, un chiste por sujeto y el mejor. Con una **interrupción** antes de `generate_joke` se ve cómo `Send` levanta automáticamente un nodo por sujeto («no lo dibujamos en el grafo, la API `Send` se encarga»).

### 📌 Conceptos de la Lección 3

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **MapReduce** | Dividir en subtareas en paralelo (*map*) y agregar (*reduce*) | — |
| **`Send(nodo, estado)`** | Crea una rama por elemento, con estado propio | `Send("generate_joke", {"subject": s})` |
| **Aristas dinámicas** | El nº de ramas depende de los datos, no del dibujo | `add_conditional_edges(origen, funcion, [destino])` |
| **Estado del nodo *map*** | Puede ser distinto del global (`JokeState`) | `def generate_joke(state: JokeState)` |
| **Reductor de la agregación** | Junta lo que escriben todas las ramas | `jokes: Annotated[list, operator.add]` |
| **Salida estructurada** | El LLM devuelve un objeto que cumple un esquema | `model.with_structured_output(Subjects)` |
| **Fase *reduce*** | Un nodo que consume la lista agregada | `best_joke` |

---

## Lección 4 · Research Assistant

**Objetivo:** reunir paralelización, subgrafos, map-reduce y *human-in-the-loop* en un **asistente de investigación multiagente**.

### 4.1 El plan

🎓 **Teoría.** La investigación suele ser laboriosa y se delega en analistas; la IA puede ayudar, pero los LLM en bruto suelen ser poco adecuados para flujos de trabajo reales porque (A) quizá quieras **fuentes específicas** y (B) un **formato de salida** concreto (informes útiles para decidir). Se construye un sistema que automatiza todo eso:

1. **Selección de fuentes:** acceso a fuentes arbitrarias (aquí, búsqueda web con Tavily y Wikipedia; es personalizable).
2. **Planificación:** se divide el tema en subtemas y se asigna **un analista de IA a cada subtema**; con ***human-in-the-loop*** se refinan antes de empezar el trabajo pesado.
3. **Entrevistas:** cada analista conversa con un **experto con acceso a las fuentes** (un juego de roles IA–IA de varios turnos).
4. **Paralelización y *map-reduce*:** todas las entrevistas se ejecutan **en paralelo** y sus resultados se juntan al final.
5. **Informe final:** síntesis de las secciones en un informe.

Los conceptos del módulo, atados: HITL para crear los analistas; **subgrafo** para la entrevista (con su historial de mensajes y sus fuentes internas, que no queremos en el estado global); **paralelización** dentro del subgrafo (web y Wikipedia a la vez); **map-reduce** con `Send` entre analistas.

### 4.2 Crear los analistas con feedback humano

🎓 **Teoría.** Cada analista tiene **afiliación, nombre, rol y descripción**; el esquema `Perspectives` es la lista de analistas, y `llm.with_structured_output(Perspectives)` hace que el LLM los devuelva ya estructurados. Este grafo tiene su propio estado (`GenerateAnalystsState`) para experimentar **aislado**. Los nodos: `create_analysts` (con *prompt* de instrucciones; incluye el feedback humano opcional), **`human_feedback`** (nodo vacío donde se interrumpe) y `should_continue`: **si hay feedback, vuelve a `create_analysts`; si no, termina**. Se compila con **`interrupt_before=['human_feedback']`**: es importante asegurarse de que los analistas tienen los enfoques correctos **antes** de la fase pesada.

💻 **Código** — `module-4/research-assistant.ipynb`

```python
"""Lección 4.2 · Esquema de analista y grafo que los crea con feedback humano."""
from typing import List

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field
from typing_extensions import TypedDict

llm = ChatOpenAI(model="gpt-4o", temperature=0)


class Analyst(BaseModel):
    """Un analista de IA."""

    affiliation: str = Field(description="Afiliación principal del analista.")
    name: str = Field(description="Nombre del analista.")
    role: str = Field(description="Rol del analista en el contexto del tema.")
    description: str = Field(description="Descripción del enfoque, las preocupaciones y los motivos del analista.")

    @property
    def persona(self) -> str:
        """Presentación del analista que se inserta en los prompts."""
        return (f"Nombre: {self.name}\nRol: {self.role}\nAfiliación: {self.affiliation}\n"
                f"Descripción: {self.description}\n")


class Perspectives(BaseModel):
    """Salida estructurada: la lista de analistas."""

    analysts: List[Analyst] = Field(description="Lista completa de analistas con sus roles y afiliaciones.")


class GenerateAnalystsState(TypedDict):
    """Estado del grafo que crea a los analistas."""

    topic: str  # tema de la investigación
    max_analysts: int  # número de analistas
    human_analyst_feedback: str  # feedback humano
    analysts: List[Analyst]  # analistas que harán las preguntas


ANALYST_INSTRUCTIONS = """Tu tarea es crear un conjunto de perfiles de analistas de IA. Sigue estas instrucciones con cuidado:

1. Primero, revisa el tema de la investigación:
{topic}

2. Examina el feedback editorial que se haya proporcionado (opcional) para guiar la creación de los analistas:

{human_analyst_feedback}

3. Determina los temas más interesantes a partir de los documentos y/o del feedback anteriores.

4. Elige los {max_analysts} temas principales.

5. Asigna un analista a cada tema. Escribe todos los campos en español de España."""


def create_analysts(state: GenerateAnalystsState) -> dict:
    """Crea los analistas."""
    topic = state["topic"]
    max_analysts = state["max_analysts"]
    human_analyst_feedback = state.get("human_analyst_feedback", "")

    # Obliga a una salida estructurada
    structured_llm = llm.with_structured_output(Perspectives)

    # Mensaje de sistema
    system_message = ANALYST_INSTRUCTIONS.format(
        topic=topic, human_analyst_feedback=human_analyst_feedback, max_analysts=max_analysts)

    # Genera los analistas
    analysts = structured_llm.invoke(
        [SystemMessage(content=system_message)] + [HumanMessage(content="Genera el conjunto de analistas.")])

    # Escribe la lista de analistas en el estado
    return {"analysts": analysts.analysts}


def human_feedback(state: GenerateAnalystsState) -> None:
    """Nodo vacío (no-op) en el que se interrumpe."""


def should_continue(state: GenerateAnalystsState):
    """Devuelve el siguiente nodo a ejecutar."""
    # ¿Hay feedback humano?
    human_analyst_feedback = state.get("human_analyst_feedback", None)
    if human_analyst_feedback:
        return "create_analysts"

    # Si no, termina
    return END


# Añadir nodos y aristas
builder = StateGraph(GenerateAnalystsState)
builder.add_node("create_analysts", create_analysts)
builder.add_node("human_feedback", human_feedback)
builder.add_edge(START, "create_analysts")
builder.add_edge("create_analysts", "human_feedback")
builder.add_conditional_edges("human_feedback", should_continue, ["create_analysts", END])

# Compilar
memory = MemorySaver()
graph = builder.compile(interrupt_before=["human_feedback"], checkpointer=memory)
print(graph.get_graph(xray=1).draw_mermaid())
```

💻 **Código** — depende de lo anterior. Ejecuta, da feedback y aprueba (el feedback del curso: «añade a alguien de una startup…»).

```python
"""Lección 4.2b · Ejecutar, dar feedback humano y aprobar."""


def mostrar_analistas(analysts: list) -> None:
    """Imprime los analistas de forma legible."""
    for analyst in analysts:
        print(f"Nombre: {analyst.name}")
        print(f"Afiliación: {analyst.affiliation}")
        print(f"Rol: {analyst.role}")
        print(f"Descripción: {analyst.description}")
        print("-" * 50)


# Entrada
max_analysts = 3
topic = "Los beneficios de adoptar LangGraph como framework de agentes"
thread = {"configurable": {"thread_id": "1"}}

# Ejecuta el grafo hasta la primera interrupción
for event in graph.stream({"topic": topic, "max_analysts": max_analysts}, thread, stream_mode="values"):
    analysts = event.get("analysts", "")
    if analysts:
        mostrar_analistas(analysts)

# ¿Dónde estamos?
state = graph.get_state(thread)
print(state.next)  # → ('human_feedback',)

# Actualizamos el estado COMO SI fuéramos el nodo human_feedback
graph.update_state(
    thread,
    {"human_analyst_feedback": "Añade a alguien de una startup para aportar la perspectiva de un emprendedor"},
    as_node="human_feedback",
)

# Continuamos: vuelve a create_analysts con el feedback
for event in graph.stream(None, thread, stream_mode="values"):
    analysts = event.get("analysts", "")
    if analysts:
        mostrar_analistas(analysts)

# Si estamos satisfechos, simplemente no damos feedback
further_feedack = None
graph.update_state(thread, {"human_analyst_feedback": further_feedack}, as_node="human_feedback")

# Continuamos hasta el final
for event in graph.stream(None, thread, stream_mode="updates"):
    print("--Nodo--")
    node_name = next(iter(event.keys()))
    print(node_name)

final_state = graph.get_state(thread)
analysts = final_state.values.get("analysts")
print(final_state.next)  # → ()
mostrar_analistas(analysts)
```

🔍 **Cómo leerlo:** la primera pasada crea los tres analistas y para en `human_feedback` (`next = ('human_feedback',)`). Tras el feedback («añade a alguien de una startup»), `should_continue` ve que hay feedback y vuelve a `create_analysts`; salen analistas nuevos (el vídeo muestra, p. ej., a un fundador de startup, un académico y alguien de una gran tecnológica). Con `None` (sin feedback) el grafo termina. Los modelos pueden dar analistas distintos cada vez.

⚠️ El feedback se **pasa con `update_state(..., as_node="human_feedback")`**, justo la técnica de la [Lección 3 del Módulo 3](../03-Modulo-3-UX-y-Human-in-the-Loop/03-Modulo-3-UX-y-Human-in-the-Loop-ESTUDIO.md#lección-3--editar-el-estado-y-feedback-humano).

📘 **Aviso (comprobado ejecutándolo con `langgraph 1.2.17`).** Como `Analyst` es un **modelo de Pydantic guardado en el estado**, al leer un checkpoint aparece el aviso *«Deserializing unregistered type … from checkpoint. This will be blocked in a future version»* (se puede bloquear ya con `LANGGRAPH_STRICT_MSGPACK=true`). Por ahora es **solo un aviso** y el código del curso funciona; el ejemplo final lo evita registrando el tipo (`MemorySaver(serde=JsonPlusSerializer(allowed_msgpack_modules=[(__name__, "Analyst")]))`, comprobado: el aviso desaparece). En `langgraph dev` el aviso también aparece; la referencia de `langgraph.json` muestra una opción `serde.allowed_msgpack_modules`, pero **no se ha probado cómo fijarla en Studio**.

### 4.3 La entrevista: estado y preguntas del analista

🎓 **Teoría.** La entrevista es entre **cada analista** y **un experto con acceso a las fuentes**. Su estado es un `MessagesState` ampliado: `max_num_turns`, `context` (**con `operator.add`**, para las fuentes), `analyst`, `interview` (la transcripción) y `sections`, la clave que se **duplica en el estado externo** para la API `Send`. Hay también un esquema `SearchQuery` para las consultas de búsqueda.

Cada analista **hace preguntas** con un *prompt* de calidad (preguntas **interesantes y específicas**, con sus objetivos) y se le indica que diga una frase de despedida cuando termine («Thank you so much for your help!» en el original; **«¡Muchas gracias por tu ayuda!»** aquí). Se le pasa su **persona** (identidad y objetivos) para que mantenga el personaje, y todos los mensajes del estado.

💻 **Código** — depende de 4.2

```python
"""Lección 4.3 · Estado de la entrevista y generación de preguntas."""
import operator
from typing import Annotated

from langgraph.graph import MessagesState


class InterviewState(MessagesState):
    """Estado de la entrevista (interno del subgrafo)."""

    max_num_turns: int  # número de turnos de la conversación
    context: Annotated[list, operator.add]  # documentos fuente
    analyst: Analyst  # analista que hace las preguntas
    interview: str  # transcripción de la entrevista
    sections: list  # clave final que duplicamos en el estado externo para la API Send


class SearchQuery(BaseModel):
    """Salida estructurada: consulta de búsqueda."""

    search_query: str = Field(None, description="Consulta de búsqueda para la recuperación.")


FRASE_FIN_ENTREVISTA = "¡Muchas gracias por tu ayuda!"  # el analista la dice cuando ya ha entendido el tema
CLAVE_FIN_ENTREVISTA = "Muchas gracias por tu ayuda"    # trozo que se busca en la última pregunta
QUESTION_INSTRUCTIONS = """Eres un analista encargado de entrevistar a un experto para aprender sobre un tema concreto.

Tu objetivo es extraer ideas interesantes y específicas relacionadas con tu tema.

1. Interesantes: ideas que a la gente le resulten sorprendentes o poco obvias.

2. Específicas: ideas que eviten generalidades e incluyan ejemplos concretos del experto.

Este es tu tema de enfoque y el conjunto de objetivos: {goals}

Empieza presentándote con un nombre acorde con tu perfil y haz después tu pregunta.

Sigue preguntando para profundizar y afinar tu comprensión del tema.

Cuando estés satisfecho con tu comprensión, termina la entrevista con: "{fin}"

Recuerda mantener el personaje durante toda tu respuesta, reflejando el perfil y los objetivos que se te han dado. Responde siempre en español de España."""


def generate_question(state: InterviewState) -> dict:
    """Nodo que genera una pregunta."""
    analyst = state["analyst"]
    messages = state["messages"]

    # Genera la pregunta
    system_message = QUESTION_INSTRUCTIONS.format(goals=analyst.persona, fin=FRASE_FIN_ENTREVISTA)
    question = llm.invoke([SystemMessage(content=system_message)] + messages)

    # Escribe los mensajes en el estado
    return {"messages": [question]}
```

### 4.4 La entrevista: búsqueda en paralelo, respuesta del experto y sección

🎓 **Teoría.** El experto puede usar las fuentes que quieras (sitios web, documentos indexados, búsqueda web, Wikipedia); aquí, **Tavily y Wikipedia**. Truco importante: la pregunta del analista suele ser **larga**, y no conviene pasársela entera a un buscador; por eso primero se **destila la conversación en una única consulta compacta** (`SearchQuery`, salida estructurada, solo la cadena) y **con esa consulta** se busca. Los dos nodos (`search_web`, `search_wikipedia`) escriben en `context` **como lista**, así se pueden ejecutar **en paralelo**.

Luego, `generate_answer` es como un *prompt* de **RAG**: se pasa el contexto al LLM con unas pautas (usar **solo** el contexto, **citar las fuentes** como [1], [2] y listarlas al final); el mensaje de la respuesta recibe **`name = "expert"`**. `route_messages` decide si seguir: **termina** si el experto ya respondió `max_num_turns` veces (2 por defecto) o si la última pregunta contiene la frase de despedida. `save_interview` convierte los mensajes en texto y `write_section` redacta la sección del informe a partir de las fuentes. El grafo: `START → ask_question → (search_web ‖ search_wikipedia) → answer_question → (ask_question | save_interview) → write_section → END`.

💻 **Código** — depende de 4.3. Necesita `TAVILY_API_KEY` e internet.

```python
"""Lección 4.4 · Búsqueda, respuesta del experto, guardado y sección; grafo de la entrevista."""
from langchain_community.document_loaders import WikipediaLoader
from langchain_core.messages import get_buffer_string
from langchain_tavily import TavilySearch  # nombre actual del paquete (actualizado desde el vídeo)

# Herramienta de búsqueda web
tavily_search = TavilySearch(max_results=3)

# Redacción de la consulta de búsqueda
SEARCH_INSTRUCTIONS = SystemMessage(content="""Se te dará una conversación entre un analista y un experto.

Tu objetivo es generar una consulta bien estructurada para usar en una recuperación de documentos y/o una búsqueda web relacionada con la conversación.

Primero, analiza la conversación completa.

Presta especial atención a la última pregunta formulada por el analista.

Convierte esa última pregunta en una consulta de búsqueda web bien estructurada.""")


def search_web(state: InterviewState) -> dict:
    """Recupera documentos de la búsqueda web."""
    # Consulta de búsqueda
    structured_llm = llm.with_structured_output(SearchQuery)
    search_query = structured_llm.invoke([SEARCH_INSTRUCTIONS] + state["messages"])

    # Búsqueda
    data = tavily_search.invoke({"query": search_query.search_query})
    search_docs = data.get("results", data)

    # Formato
    formatted_search_docs = "\n\n---\n\n".join(
        [f'<Document href="{doc["url"]}"/>\n{doc["content"]}\n</Document>' for doc in search_docs]
    )
    return {"context": [formatted_search_docs]}


def search_wikipedia(state: InterviewState) -> dict:
    """Recupera documentos de Wikipedia."""
    # Consulta de búsqueda
    structured_llm = llm.with_structured_output(SearchQuery)
    search_query = structured_llm.invoke([SEARCH_INSTRUCTIONS] + state["messages"])

    # Búsqueda
    search_docs = WikipediaLoader(query=search_query.search_query, load_max_docs=2).load()

    # Formato
    formatted_search_docs = "\n\n---\n\n".join(
        [
            f'<Document source="{doc.metadata["source"]}" page="{doc.metadata.get("page", "")}"/>\n'
            f"{doc.page_content}\n</Document>"
            for doc in search_docs
        ]
    )
    return {"context": [formatted_search_docs]}


ANSWER_INSTRUCTIONS = """Eres un experto al que entrevista un analista.

Este es el área de enfoque del analista: {goals}.

Tu objetivo es responder a una pregunta planteada por el entrevistador.

Para responder, usa este contexto:

{context}

Al responder, sigue estas pautas:

1. Usa solo la información proporcionada en el contexto.

2. No introduzcas información externa ni hagas suposiciones más allá de lo que el contexto indica de forma explícita.

3. El contexto contiene las fuentes al principio de cada documento.

4. Incluye esas fuentes en tu respuesta junto a las afirmaciones relevantes. Por ejemplo, para la fuente nº 1 usa [1].

5. Enumera tus fuentes en orden al final de tu respuesta. [1] Fuente 1, [2] Fuente 2, etc.

6. Si la fuente es: <Document source="assistant/docs/llama3_1.pdf" page="7"/>' entonces escribe solo:

[1] assistant/docs/llama3_1.pdf, página 7

y omite también los corchetes y el preámbulo «Document source» en tu cita.

Responde siempre en español de España."""


def generate_answer(state: InterviewState) -> dict:
    """Nodo que responde una pregunta."""
    analyst = state["analyst"]
    messages = state["messages"]
    context = state["context"]

    # Responde la pregunta
    system_message = ANSWER_INSTRUCTIONS.format(goals=analyst.persona, context=context)
    answer = llm.invoke([SystemMessage(content=system_message)] + messages)

    # Nombra el mensaje como procedente del experto
    answer.name = "expert"

    # Lo añade al estado
    return {"messages": [answer]}


def save_interview(state: InterviewState) -> dict:
    """Guarda la entrevista."""
    messages = state["messages"]

    # Convierte la entrevista en una cadena
    interview = get_buffer_string(messages)

    # Guarda en la clave ``interview``
    return {"interview": interview}


def route_messages(state: InterviewState, name: str = "expert") -> str:
    """Enruta entre pregunta y respuesta."""
    messages = state["messages"]
    max_num_turns = state.get("max_num_turns", 2)

    # Cuenta las respuestas del experto
    num_responses = len([m for m in messages if isinstance(m, AIMessage) and m.name == name])

    # Termina si el experto ha respondido el máximo de turnos
    if num_responses >= max_num_turns:
        return "save_interview"

    # Este enrutador se ejecuta tras cada pareja pregunta–respuesta:
    # miramos la última pregunta para ver si señala el final de la conversación
    last_question = messages[-2]

    if CLAVE_FIN_ENTREVISTA in last_question.content:
        return "save_interview"
    return "ask_question"


SECTION_WRITER_INSTRUCTIONS = """Eres un redactor técnico experto.

Tu tarea es crear una sección breve y fácil de digerir de un informe, a partir de un conjunto de documentos fuente.

1. Analiza el contenido de los documentos fuente:
- El nombre de cada documento fuente está al principio del documento, en la etiqueta <Document.

2. Crea una estructura de informe con formato markdown:
- Usa ## para el título de la sección
- Usa ### para los encabezados de subsección

3. Escribe el informe siguiendo esta estructura:
a. Título (encabezado ##)
b. Resumen (encabezado ###)
c. Fuentes (encabezado ###)

4. Haz que tu título sea atractivo según el área de enfoque del analista:
{focus}

5. Para la sección de resumen:
- Plantea el resumen con un contexto o antecedentes generales relacionados con el área de enfoque del analista
- Destaca lo novedoso, interesante o sorprendente de las ideas obtenidas en la entrevista
- Crea una lista numerada de los documentos fuente, a medida que los uses
- No menciones los nombres de los entrevistadores ni de los expertos
- Apunta a unas 400 palabras como máximo
- Usa fuentes numeradas en tu informe (p. ej., [1], [2]) basadas en la información de los documentos fuente

6. En la sección de fuentes:
- Incluye todas las fuentes usadas en tu informe
- Proporciona enlaces completos a los sitios web relevantes o rutas concretas de documentos
- Separa cada fuente con un salto de línea. Usa dos espacios al final de cada línea para crear un salto de línea en Markdown.
- Tendrá este aspecto:

### Fuentes
[1] Enlace o nombre del documento
[2] Enlace o nombre del documento

7. Asegúrate de combinar las fuentes. Por ejemplo, esto no es correcto:

[3] https://ai.meta.com/blog/meta-llama-3-1/
[4] https://ai.meta.com/blog/meta-llama-3-1/

No debe haber fuentes redundantes. Debe ser simplemente:

[3] https://ai.meta.com/blog/meta-llama-3-1/

8. Revisión final:
- Asegúrate de que el informe sigue la estructura requerida
- No incluyas preámbulo antes del título del informe
- Comprueba que se han seguido todas las pautas
- Escribe en español de España"""


def write_section(state: InterviewState) -> dict:
    """Nodo que redacta la sección del informe."""
    context = state["context"]
    analyst = state["analyst"]

    # Redacta la sección con las fuentes recopiladas durante la entrevista
    system_message = SECTION_WRITER_INSTRUCTIONS.format(focus=analyst.description)
    section = llm.invoke(
        [SystemMessage(content=system_message)]
        + [HumanMessage(content=f"Usa esta fuente para escribir tu sección: {context}")]
    )

    # Lo añade al estado
    return {"sections": [section.content]}


# Añadir nodos y aristas
interview_builder = StateGraph(InterviewState)
interview_builder.add_node("ask_question", generate_question)
interview_builder.add_node("search_web", search_web)
interview_builder.add_node("search_wikipedia", search_wikipedia)
interview_builder.add_node("answer_question", generate_answer)
interview_builder.add_node("save_interview", save_interview)
interview_builder.add_node("write_section", write_section)

# Flujo
interview_builder.add_edge(START, "ask_question")
interview_builder.add_edge("ask_question", "search_web")
interview_builder.add_edge("ask_question", "search_wikipedia")
interview_builder.add_edge("search_web", "answer_question")
interview_builder.add_edge("search_wikipedia", "answer_question")
interview_builder.add_conditional_edges("answer_question", route_messages, ["ask_question", "save_interview"])
interview_builder.add_edge("save_interview", "write_section")
interview_builder.add_edge("write_section", END)

# Entrevista
memory = MemorySaver()
interview_graph = interview_builder.compile(checkpointer=memory).with_config(run_name="Realizar entrevistas")
print(interview_graph.get_graph().draw_mermaid())
```

⚠️ **Trampas**

- `context` **debe llevar reductor** (`operator.add`): los dos nodos de búsqueda lo escriben a la vez.
- El *prompt* de respuesta se escribe para que el experto use **solo** el contexto; sin buenas fuentes, la respuesta será pobre.
- El *prompt* de redacción sigue las pautas del curso (≈ 400 palabras, fuentes numeradas, sin repetir fuentes): si cambias de modelo, revisa que cumple el formato, porque `finalizar` (más abajo) se apoya en los encabezados.

### 4.5 Probar la entrevista con un analista

💻 **Código** — depende de 4.2b y 4.4

```python
"""Lección 4.5 · Una entrevista completa con el primer analista."""
# Elegimos un analista de los generados en 4.2b
print(analysts[0])

messages = [HumanMessage(f"Entonces, ¿estabas escribiendo un artículo sobre {topic}?")]
thread = {"configurable": {"thread_id": "1"}}
interview = interview_graph.invoke({"analyst": analysts[0], "messages": messages, "max_num_turns": 2}, thread)
print(interview["sections"][0])
```

🔍 **Qué verás:** una **sección en markdown** (título `##`, `### Resumen` con citas [1], [2] y `### Fuentes`). En LangSmith (`Realizar entrevistas`): pregunta del analista → consulta de búsqueda **compacta** (por eso se redacta antes de buscar) → Tavily y Wikipedia → respuesta del experto con todo el contexto → de nuevo pregunta/respuesta (solo 2 turnos) → guardado de la entrevista y redacción de la sección. **Este es el núcleo del sistema**: un analista de IA, un experto de IA con acceso a fuentes, y una conversación entre ambos.

### 4.6 El grafo completo: *map* (`Send`) y *reduce* (informe)

🎓 **Teoría.** Falta paralelizar las entrevistas entre todos los analistas. El estado global (`ResearchGraphState`) tiene el tema, el número de analistas, el feedback, los analistas, **`sections` con `operator.add`** (la clave de la API `Send`), la introducción, el cuerpo, la conclusión y el informe final.

- **Fase *map*:** `initiate_all_interviews` es una **arista condicional**: si hay feedback humano, vuelve a `create_analysts`; si no, usa **`Send`** para lanzar **una entrevista por analista** (`conduct_interview`), pasando a cada una su analista y el mensaje inicial.
- **Subgrafo:** la entrevista se añade como nodo **ya compilado** (`interview_builder.compile()`): tiene su propio estado (mensajes, fuentes…) que no queremos en el estado global. De su estado solo vuelve al padre la clave solapada `sections`.
- **Fase *reduce*:** `write_report` toma las secciones y las **destila en un cuerpo de informe** (con las fuentes consolidadas); **en paralelo** `write_introduction` y `write_conclusion` escriben la introducción y la conclusión; `finalize_report` (con *fan-in*: `add_edge([...], "finalize_report")`) lo junta todo.

💻 **Código** — depende de 4.2 y 4.4

```python
"""Lección 4.6 · Estado global, fase «map» con Send y fase «reduce» (informe)."""
from langgraph.types import Send


class ResearchGraphState(TypedDict):
    """Estado global del asistente de investigación."""

    topic: str  # tema de la investigación
    max_analysts: int  # número de analistas
    human_analyst_feedback: str  # feedback humano
    analysts: List[Analyst]  # analistas que hacen las preguntas
    sections: Annotated[list, operator.add]  # clave de la API Send
    introduction: str  # introducción del informe final
    content: str  # cuerpo del informe final
    conclusion: str  # conclusión del informe final
    final_report: str  # informe final


def initiate_all_interviews(state: ResearchGraphState):
    """Fase «map»: lanza cada entrevista del subgrafo con la API Send."""
    # ¿Hay feedback humano?
    human_analyst_feedback = state.get("human_analyst_feedback")
    if human_analyst_feedback:
        # Volvemos a create_analysts
        return "create_analysts"

    # Si no, lanzamos las entrevistas en paralelo con Send()
    topic = state["topic"]
    return [
        Send("conduct_interview", {
            "analyst": analyst,
            "messages": [HumanMessage(content=f"Entonces, ¿estabas escribiendo un artículo sobre {topic}?")],
        })
        for analyst in state["analysts"]
    ]


TITULO_RESUMEN = "## Ideas clave"    # cabecera que pide el prompt del informe (y que ``finalizar`` busca)
TITULO_FUENTES = "## Fuentes"        # idem para la lista de fuentes
REPORT_WRITER_INSTRUCTIONS = """Eres un redactor técnico que crea un informe sobre este tema general:

{topic}

Tienes un equipo de analistas. Cada analista ha hecho dos cosas:

1. Ha entrevistado a un experto sobre un subtema concreto.
2. Ha redactado sus hallazgos en un memorando.

Tu tarea:

1. Recibirás una colección de memorandos de tus analistas.
2. Piensa con cuidado en las ideas de cada memorando.
3. Consolídalas en un resumen general claro que enlace las ideas centrales de todos los memorandos.
4. Resume los puntos centrales de cada memorando en una única narración cohesionada.

Para dar formato a tu informe:

1. Usa formato markdown.
2. No incluyas preámbulo.
3. No uses subencabezados.
4. Empieza tu informe con un único encabezado de título: {titulo_resumen}
5. No menciones los nombres de ningún analista en tu informe.
6. Conserva las citas de los memorandos, que estarán anotadas entre corchetes, por ejemplo [1] o [2].
7. Crea una lista final y consolidada de fuentes y añádela a una sección de fuentes con el encabezado `{titulo_fuentes}`.
8. Enumera las fuentes en orden y sin repetirlas.

[1] Fuente 1
[2] Fuente 2

Aquí están los memorandos de tus analistas con los que construir tu informe:

{context}

Escribe en español de España."""


def write_report(state: ResearchGraphState) -> dict:
    """Resume todas las secciones en el cuerpo del informe."""
    sections = state["sections"]
    topic = state["topic"]

    # Junta todas las secciones
    formatted_str_sections = "\n\n".join([f"{section}" for section in sections])

    # Las resume en un informe final
    system_message = REPORT_WRITER_INSTRUCTIONS.format(
        topic=topic, context=formatted_str_sections, titulo_resumen=TITULO_RESUMEN, titulo_fuentes=TITULO_FUENTES)
    report = llm.invoke([SystemMessage(content=system_message)]
                        + [HumanMessage(content="Escribe un informe basado en estos memorandos.")])
    return {"content": report.content}


INTRO_CONCLUSION_INSTRUCTIONS = """Eres un redactor técnico que está terminando un informe sobre {topic}

Se te darán todas las secciones del informe.

Tu trabajo es escribir una sección de introducción o de conclusión clara y atractiva.

El usuario te indicará si debes escribir la introducción o la conclusión.

No incluyas preámbulo en ninguna de las dos.

Apunta a unas 100 palabras, avanzando (introducción) o recapitulando (conclusión) con claridad todas las secciones del informe.

Usa formato markdown.

Para la introducción, crea un título atractivo y usa el encabezado # para el título.

Para la introducción, usa ## Introducción como encabezado de sección.

Para la conclusión, usa ## Conclusión como encabezado de sección.

Estas son las secciones sobre las que reflexionar para escribir: {formatted_str_sections}

Escribe en español de España."""


def write_introduction(state: ResearchGraphState) -> dict:
    """Escribe la introducción a partir de todas las secciones."""
    sections = state["sections"]
    topic = state["topic"]
    formatted_str_sections = "\n\n".join([f"{section}" for section in sections])

    instructions = INTRO_CONCLUSION_INSTRUCTIONS.format(topic=topic, formatted_str_sections=formatted_str_sections)
    intro = llm.invoke([instructions] + [HumanMessage(content="Escribe la introducción del informe")])
    return {"introduction": intro.content}


def write_conclusion(state: ResearchGraphState) -> dict:
    """Escribe la conclusión a partir de todas las secciones."""
    sections = state["sections"]
    topic = state["topic"]
    formatted_str_sections = "\n\n".join([f"{section}" for section in sections])

    instructions = INTRO_CONCLUSION_INSTRUCTIONS.format(topic=topic, formatted_str_sections=formatted_str_sections)
    conclusion = llm.invoke([instructions] + [HumanMessage(content="Escribe la conclusión del informe")])
    return {"conclusion": conclusion.content}


def finalize_report(state: ResearchGraphState) -> dict:
    """Fase «reduce»: junta las secciones, la introducción y la conclusión (y deja las fuentes al final)."""
    content = state["content"]
    # OJO: el curso usa ``content.strip("## Insights")``; ver el aviso ⚠️ de debajo (aquí, ``removeprefix``).
    content = content.removeprefix(TITULO_RESUMEN)
    if TITULO_FUENTES in content:
        try:
            content, sources = content.split(f"\n{TITULO_FUENTES}\n")
        except ValueError:
            sources = None
    else:
        sources = None

    final_report = state["introduction"] + "\n\n---\n\n" + content + "\n\n---\n\n" + state["conclusion"]
    if sources is not None:
        final_report += f"\n\n{TITULO_FUENTES}\n" + sources
    return {"final_report": final_report}


# Añadir nodos y aristas
builder = StateGraph(ResearchGraphState)
builder.add_node("create_analysts", create_analysts)
builder.add_node("human_feedback", human_feedback)
builder.add_node("conduct_interview", interview_builder.compile())  # el subgrafo ES un nodo
builder.add_node("write_report", write_report)
builder.add_node("write_introduction", write_introduction)
builder.add_node("write_conclusion", write_conclusion)
builder.add_node("finalize_report", finalize_report)

# Lógica
builder.add_edge(START, "create_analysts")
builder.add_edge("create_analysts", "human_feedback")
builder.add_conditional_edges("human_feedback", initiate_all_interviews, ["create_analysts", "conduct_interview"])
builder.add_edge("conduct_interview", "write_report")
builder.add_edge("conduct_interview", "write_introduction")
builder.add_edge("conduct_interview", "write_conclusion")
builder.add_edge(["write_conclusion", "write_report", "write_introduction"], "finalize_report")
builder.add_edge("finalize_report", END)

# Compilar
memory = MemorySaver()
graph = builder.compile(interrupt_before=["human_feedback"], checkpointer=memory)
print(graph.get_graph(xray=1).draw_mermaid())
```

⚠️ **Fallo del curso que se ha corregido: `strip("## Insights")`.** El notebook original hace `content = content.strip("## Insights")` para quitar el título «## Insights» del principio. Pero `str.strip(cadena)` **no quita un prefijo**: quita del principio **y del final** cualquier carácter que esté en el conjunto `# I n s i g h t s`. Si el informe termina con una letra de ese conjunto (p. ej., una URL acabada en `…/langgraph`), **se recorta el final**. Se comprobó ejecutándolo:

```python
contenido = "## Ideas clave\n\nTexto.\n\n## Fuentes\n[1] https://langchain-ai.github.io/langgraph"
print(repr("## Insights\n\nTexto.\n\n## Sources\n[1] https://langchain-ai.github.io/langgraph".strip("## Insights")))
# → '\n\nTexto.\n\n## Sources\n[1] https://langchain-ai.github.io/langgrap'   ← ¡falta la «h» final!
print(repr(contenido.removeprefix("## Ideas clave")))
# → '\n\nTexto.\n\n## Fuentes\n[1] https://langchain-ai.github.io/langgraph'   ← correcto
```

Por eso esta guía y el ejemplo final usan `removeprefix` (**corrección nuestra**, no del curso).

### 4.7 Ejecutar el asistente completo

💻 **Código** — depende de 4.6. Necesita `TAVILY_API_KEY`; **cuesta tokens** (ver la preparación).

```python
"""Lección 4.7 · Analistas → feedback → entrevistas en paralelo → informe final."""
# Entradas
max_analysts = 3
topic = "Los beneficios de adoptar LangGraph como framework de agentes"
thread = {"configurable": {"thread_id": "1"}}

# Ejecuta el grafo hasta la primera interrupción
for event in graph.stream({"topic": topic, "max_analysts": max_analysts}, thread, stream_mode="values"):
    analysts = event.get("analysts", "")
    if analysts:
        mostrar_analistas(analysts)

# Feedback humano, como si fuéramos el nodo human_feedback
graph.update_state(thread, {"human_analyst_feedback": "Añade al CEO de una startup nativa de IA generativa"},
                   as_node="human_feedback")

# Comprobamos
for event in graph.stream(None, thread, stream_mode="values"):
    analysts = event.get("analysts", "")
    if analysts:
        mostrar_analistas(analysts)

# Confirmamos que estamos conformes
graph.update_state(thread, {"human_analyst_feedback": None}, as_node="human_feedback")

# Continuamos: entrevistas en paralelo, introducción, conclusión, informe final
for event in graph.stream(None, thread, stream_mode="updates"):
    print("--Nodo--")
    node_name = next(iter(event.keys()))
    print(node_name)

final_state = graph.get_state(thread)
report = final_state.values.get("final_report")
print(report)
```

🔍 **Qué verás:** primero los analistas iniciales; tras el feedback, analistas nuevos (incluido el CEO de una startup); después las **entrevistas en paralelo** (un `conduct_interview` por analista), `write_report`, `write_introduction`, `write_conclusion` y `finalize_report`; y el informe en markdown: introducción, cuerpo, conclusión y fuentes. Los modelos varían entre ejecuciones.

🎓 **En LangSmith (vídeo):** una ejecución típica fue de **unos 50.000 tokens, ≈ 0,30 USD y 35 segundos**; cada entrevista tardó unos 23–24 s y la latencia total fue de solo 35 s: **se ejecutaron en paralelo** (si no, sería unas tres veces mayor). Se puede ajustar: menos fuentes, menos contenido por fuente, menos analistas.

### 4.8 En Studio: la palabra «approve»

🎓 **Teoría.** En el grafo de Studio (`research_assistant.py`) cambia un detalle de la arista condicional `initiate_all_interviews`: en lugar de «sin feedback = aprobar», se usa una **palabra clave específica**: se escribe **«approve»** para aprobar y avanzar («es menos ambiguo que dejar algo vacío»). Es la **única diferencia** respecto al notebook. 🖱️ **Pasos:** lanzar el grafo con un tema y 3 analistas; se detiene en `human_feedback`; escribir feedback («añade a un CEO de una startup de IA generativa»); se regeneran los analistas; escribir **`approve`** y se lanzan las entrevistas; al final aparece el informe. En Studio se puede volver atrás por el historial y ver qué escribió cada nodo (la conclusión, el contenido en bruto, las secciones de cada entrevista).

> El ejemplo final acepta **las dos convenciones** a la vez (`aprueba(feedback)`: vacío o `approve`), con la constante `PALABRA_APROBACION`. Esto es una **adaptación nuestra** para que el mismo código sirva en el *script* y en Studio.

### 📌 Conceptos de la Lección 4

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Analista** | Perfil de IA con afiliación, rol y enfoque | `class Analyst(BaseModel)` |
| **Salida estructurada** | El LLM devuelve objetos que cumplen un esquema | `llm.with_structured_output(Perspectives)` |
| **HITL con nodo vacío** | Interrumpir y editar el estado como ese nodo | `interrupt_before=["human_feedback"]` + `as_node` |
| **Entrevista (subgrafo)** | Analista ↔ experto con su propio estado | `add_node("conduct_interview", interview_builder.compile())` |
| **Consulta compacta** | Destilar la conversación antes de buscar | `with_structured_output(SearchQuery)` |
| **Búsqueda en paralelo** | Web y Wikipedia escriben en la misma clave con reductor | `context: Annotated[list, operator.add]` |
| **Experto tipo RAG** | Responde solo con el contexto y cita fuentes | `generate_answer`, `answer.name = "expert"` |
| **Condiciones de fin** | Máximo de turnos o despedida del analista | `route_messages` |
| **Map** | Una entrevista por analista | `Send("conduct_interview", {...})` |
| **Reduce** | Informe: cuerpo + intro + conclusión (en paralelo) | `write_report`, `write_introduction`, `write_conclusion`, `finalize_report` |
| **Clave duplicada** | `sections` está en ambos estados para que vuelva al padre | `sections: Annotated[list, operator.add]` |
| ⚠️ **`strip` ≠ `removeprefix`** | `strip("## Insights")` recorta caracteres de ambos extremos | `content.removeprefix(...)` |
| 📘 **Aviso de serialización** | Los modelos Pydantic en el estado piden registrarse | `JsonPlusSerializer(allowed_msgpack_modules=...)` |

---

## Archivos de Studio del Módulo 4

El curso trae cuatro archivos en `module-4/studio/`. El original que se conserva en `_archivo/` **solo lista sus nombres** (no incluye su código):

| Archivo original | Qué contiene (según los vídeos) |
|---|---|
| `parallelization.py` | El grafo de búsqueda en paralelo de la Lección 1 (grafo `parallelization`, el que usa el SDK) |
| `map_reduce.py` | El grafo de chistes de la Lección 3 |
| `research_assistant.py` | El asistente completo de la Lección 4 (con la palabra «approve») |
| `langgraph.json` | Declara los grafos servidos |

💻 **Cómo servir el ejemplo final de este módulo** (adaptación nuestra; ver el recuadro de pruebas). El ejemplo deja los grafos como variables de módulo, **sin *checkpointer*** (Studio aporta el suyo). Un `langgraph.json` colocado en esta carpeta (`04-Modulo-4-Construyendo-tu-Asistente/`) podría ser:

```json
{
  "graphs": {
    "parallelization": "./04-Modulo-4-Ejemplo-Final.py:graph_parallelization",
    "map_reduce": "./04-Modulo-4-Ejemplo-Final.py:graph_map_reduce",
    "research_assistant": "./04-Modulo-4-Ejemplo-Final.py:graph_research_assistant"
  },
  "env": "../../.env",
  "dependencies": ["."]
}
```

Luego, desde esa carpeta: `langgraph dev` y, en otra terminal, `python 04-Modulo-4-Ejemplo-Final.py sdk`. Las variables de módulo solo se crean si hay clave del modelo en el entorno.

> **Qué se ha probado y qué no:** con un modelo **simulado** (sin proveedor real ni claves reales), `langgraph dev` arrancó con este `langgraph.json` y el archivo real del ejemplo final, sirvió los tres grafos (`parallelization`, `map_reduce`, `research_assistant`) y el SDK los ejecutó: la respuesta de `parallelization`, el mejor chiste de `map_reduce` y el flujo completo de `research_assistant` (interrupción en `human_feedback`, `update_state` con «approve» y informe final). **No se ha probado** con claves reales de OpenAI/Tavily, ni la interfaz web de Studio en un navegador. La ruta `"env": "../../.env"` es una suposición nuestra para esta estructura de carpetas.

⚠️ **Trampas de Studio y del SDK**

- **Ejecuta `langgraph dev` donde esté el `langgraph.json`**, y que el `.env` tenga **también `TAVILY_API_KEY`**.
- Para el asistente de investigación en Studio, **escribe «approve»** para aprobar los analistas (ver 4.8).
- Si el puerto 2024 está ocupado, `langgraph dev` elige otro y lo avisa: pásalo al SDK (`python 04-Modulo-4-Ejemplo-Final.py sdk http://127.0.0.1:PUERTO`).
- Studio **no funciona en Google Colab**.

---

## Resumen del Módulo 4

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Ejecutar dos nodos en el mismo paso | `add_edge("a","b")` y `add_edge("a","c")` |
| Esperar a varias ramas | `add_edge(["b2","c"], "d")` |
| Permitir que ramas paralelas escriban la misma clave | `Annotated[list, operator.add]` (o un reductor propio) |
| Controlar el orden de las actualizaciones | Reductor propio (p. ej. `sorted(left + right)`) |
| Usar un grafo como nodo | `builder.add_node("sub", sub_builder.compile())` |
| Que el subgrafo solo devuelva algunas claves | `StateGraph(Estado, output_schema=Salida)` |
| Una rama por elemento de una lista | `[Send("nodo", {"clave": x}) for x in lista]` en una arista condicional |
| Declarar los destinos de esa arista | `add_conditional_edges(origen, funcion, ["nodo"])` |
| Que el LLM devuelva un objeto | `llm.with_structured_output(Esquema)` |
| Parar para revisar y volver a un nodo | `interrupt_before=["human_feedback"]` + `update_state(..., as_node=...)` |
| Quitar un prefijo de texto | `texto.removeprefix("…")` (no `strip`) |
| Ver el interior de los subgrafos | `graph.get_graph(xray=1)` |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| `InvalidUpdateError` en un abanico | Dos ramas escriben la misma clave sin reductor: usa `Annotated[..., reductor]` |
| `InvalidUpdateError` con subgrafos | Ambos devuelven una clave común (`cleaned_logs`): usa `output_schema` o un reductor |
| La lista de contexto sale mal | El nodo devolvió un valor suelto: devuelve una lista (`[texto]`) |
| El orden de las ramas «cambia» | No es controlable por defecto: usa un reductor que ordene |
| El nodo *map* no recibe el estado global | Recibe solo lo que pasas en `Send` |
| Informe con el final recortado | `str.strip("## Insights")` quita caracteres, no un prefijo: usa `removeprefix` |
| La entrevista no termina | Falta la frase de despedida o `max_num_turns` es alto; el router mira `messages[-2]` |
| Búsqueda web vacía o con error | Falta `TAVILY_API_KEY`; `TavilySearch` devuelve un dict: usa `data.get("results", data)` |
| Aviso `Deserializing unregistered type` | Modelos Pydantic en el estado: registra el tipo en el serializador |
| Aviso de `langchain-community` | Está en retirada; `WikipediaLoader` sigue funcionando |
| Studio no avanza tras los analistas | Hay que escribir «approve» (o dejar el feedback vacío en el *script*) |
| Gasto de tokens elevado | Baja analistas, turnos y resultados por búsqueda |

### ✅ Lista de comprobación

- [ ] Vídeo «Module 4 Introduction» visto en la plataforma (sin transcripción)
- [ ] L1 Paralelización: error de escritura concurrente visto, `operator.add` y reductor que ordena ejecutados
- [ ] L1: búsqueda web + Wikipedia en paralelo (con `TAVILY_API_KEY`)
- [ ] L2 Subgrafos: claves solapadas entendidas y colisión de `cleaned_logs` reproducida sin `output_schema`
- [ ] L3 Map-reduce: `Send` probado y número de ramas variable comprobado
- [ ] L4: analistas con feedback humano (`as_node`) y entrevista de un analista
- [ ] L4: asistente completo ejecutado (y, si tienes LangSmith, la traza paralela revisada)
- [ ] (Opcional) Los tres grafos en Studio · Encuesta del módulo
- [ ] Ejemplo final ejecutado (`paralelo`, `subgrafos`, `mapreduce`, `analistas`, `investigacion`, `sdk`)

---

## Ejemplo final integrador del Módulo 4

Un único programa, **Asistente de investigación multiagente**, que reúne todo lo explicado en este documento. Está guardado también como archivo ejecutable: `04-Modulo-4-Ejemplo-Final.py` (misma carpeta).

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| `EstadoSinReductor`, `EstadoSumador`, `EstadoOrdenado`, `sorting_reducer`, `construir_letras()`, `demo_paralelo()` | 1.1 – 1.5 | Lineal, abanico sin reductor (`InvalidUpdateError`), `operator.add`, ramas desiguales, reductor que ordena |
| `buscar_en_web()`, `buscar_en_wikipedia()`, `construir_paralelizacion()`, `demo_busqueda()` | 1.6 | Dos búsquedas en paralelo hacia `context` |
| `Log`, `FailureAnalysis*`, `QuestionSummarization*`, `EntryGraphState`, `construir_padre()`, `demo_subgrafos()` | 2 | Subgrafos, claves solapadas y `output_schema` (incluida la colisión sin él) |
| `construir_mapreduce()`, `demo_mapreduce()` | 3 | `Send` y salida estructurada |
| `Analyst`, `Perspectives`, `construir_analistas()`, `ronda_de_feedback()`, `demo_analistas()` | 4.2 | Analistas con feedback humano |
| `InterviewState`, `construir_entrevista()`, `demo_entrevista()` | 4.3 – 4.5 | Entrevista analista–experto como subgrafo |
| `ResearchGraphState`, `construir_investigacion()`, `finalizar()`, `demo_investigacion()` | 4.6 – 4.7 | *Map* con `Send`, *reduce* y corrección de `strip` |
| `aprueba()`, `PALABRA_APROBACION` | 4.8 | Aprobar con «approve» o con feedback vacío |
| `crear_memoria()` | 4.2 📘 | Registrar `Analyst` en el serializador |
| `graph_parallelization`, `graph_map_reduce`, `graph_research_assistant`, `demo_sdk()` | «Archivos de Studio» | Grafos para `langgraph dev` y SDK |

### Código completo

```python
"""
EJEMPLO FINAL DEL MÓDULO 4 · Asistente de investigación multiagente
====================================================================

Un único programa que reúne TODO lo explicado en el Módulo 4 de «Introduction to
LangGraph - Python»: primero se practican las piezas de *controlabilidad* (paralelización,
subgrafos, map-reduce) y después se construye el **asistente de investigación** que las une
con el *human-in-the-loop* del Módulo 3.

    Lección 1 · Parallelization ..... *fan-out* / *fan-in*, ``InvalidUpdateError``, ``operator.add``,
                                      ramas desiguales y reductor que ordena (``demo_paralelo``);
                                      búsqueda web + Wikipedia en paralelo (``demo_busqueda``).
    Lección 2 · Sub-graphs .......... claves solapadas y ``output_schema`` (``demo_subgrafos``).
    Lección 3 · Map-reduce .......... API ``Send`` y salida estructurada (``demo_mapreduce``).
    Lección 4 · Research Assistant .. analistas con feedback humano (``demo_analistas``), entrevista
                                      analista–experto como subgrafo (``demo_entrevista``) y asistente
                                      completo con map-reduce (``demo_investigacion``).

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY`` para las demos con modelo y,
  además, ``TAVILY_API_KEY`` para las que buscan en la web (``busqueda``, ``entrevista``,
  ``investigacion``). Las demos ``paralelo`` y ``subgrafos`` NO necesitan modelo ni claves.
* Paquetes: langgraph, langchain, langchain-openai, langchain-tavily, langchain-community,
  wikipedia, pydantic, python-dotenv (y langgraph-sdk para ``sdk``).
* La búsqueda en Wikipedia necesita acceso a internet.

Uso
---
    python 04-Modulo-4-Ejemplo-Final.py                         # demos baratas (sin modelo)
    python 04-Modulo-4-Ejemplo-Final.py paralelo subgrafos      # solo las que no usan modelo
    python 04-Modulo-4-Ejemplo-Final.py mapreduce analistas     # con OPENAI_API_KEY
    python 04-Modulo-4-Ejemplo-Final.py investigacion           # asistente completo (cuesta tokens)
    python 04-Modulo-4-Ejemplo-Final.py todas                   # todas las demos
    python 04-Modulo-4-Ejemplo-Final.py sdk [URL]               # contra un servidor langgraph dev
"""

import asyncio
import operator
import os
import sys
from typing import Annotated, Any, List, Optional

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, get_buffer_string
from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from langgraph.errors import InvalidUpdateError
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.types import Send
from pydantic import BaseModel, Field
from typing_extensions import TypedDict

load_dotenv()  # Busca el .env hacia arriba desde esta carpeta

# En Windows la consola puede no admitir ciertos símbolos: forzamos UTF-8.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# -----------------------------------------------------------------------------
# MODELO (se cambia en UNA sola línea)
# -----------------------------------------------------------------------------
# Por defecto, el del curso: OpenAI gpt-4o (con temperature=0).
# Alternativa con DeepSeek (requiere ``pip install langchain-deepseek`` y DEEPSEEK_API_KEY):
#     MODELO = "deepseek:deepseek-chat"
# Límites: no está probado con DeepSeek; este módulo usa salida estructurada
# (``with_structured_output``), cuyo soporte depende del proveedor.
MODELO = "openai:gpt-4o"

URL_LOCAL = "http://127.0.0.1:2024"  # servidor de ``langgraph dev``
PALABRA_APROBACION = "approve"       # feedback que significa «los analistas están bien» (como en Studio)
TEMA_POR_DEFECTO = "Los beneficios de adoptar LangGraph como framework de agentes"
MAX_ANALISTAS = 3                    # número de analistas (como en el curso)
MAX_TURNOS = 2                       # turnos de la entrevista (respuestas del experto), como en el curso
FRASE_FIN_ENTREVISTA = "¡Muchas gracias por tu ayuda!"  # el analista la dice cuando ya ha entendido el tema
CLAVE_FIN_ENTREVISTA = "Muchas gracias por tu ayuda"    # trozo que se busca en la última pregunta
TITULO_RESUMEN = "## Ideas clave"    # cabecera que pide el prompt del informe (y que ``finalizar`` busca)
TITULO_FUENTES = "## Fuentes"        # idem para la lista de fuentes


def obtener_modelo():
    """Crea el modelo de chat definido en ``MODELO``.

    Returns:
        Un modelo de chat de LangChain.
    """
    return init_chat_model(MODELO, temperature=0)


def hay_clave() -> bool:
    """Indica si existe la clave del proveedor del modelo configurado.

    Returns:
        ``True`` si la variable de entorno del proveedor está definida y no está vacía.
    """
    return bool(os.getenv(f"{MODELO.split(':')[0].upper()}_API_KEY"))


def hay_tavily() -> bool:
    """Indica si existe ``TAVILY_API_KEY`` (necesaria para la búsqueda web).

    Returns:
        ``True`` si la variable de entorno está definida y no está vacía.
    """
    return bool(os.getenv("TAVILY_API_KEY"))


def crear_memoria() -> MemorySaver:
    """Crea un ``MemorySaver`` que admite guardar objetos ``Analyst`` (modelos de Pydantic) en el estado.

    Sin esto, ``langgraph 1.2.17`` avisa («Deserializing unregistered type … This will be blocked in a future
    version») cada vez que lee un ``Analyst`` guardado en un checkpoint.

    Returns:
        Un *checkpointer* en memoria con ``Analyst`` en la lista de tipos permitidos.
    """
    return MemorySaver(serde=JsonPlusSerializer(allowed_msgpack_modules=[(__name__, "Analyst")]))


def pedir_texto(pregunta: str, por_defecto: str) -> str:
    """Pregunta algo al usuario; si no hay terminal interactiva, usa el valor por defecto.

    Args:
        pregunta: texto que se muestra al usuario.
        por_defecto: respuesta que se usa cuando el programa no se ejecuta en una terminal.

    Returns:
        La respuesta escrita por el usuario o ``por_defecto``.
    """
    if sys.stdin is not None and sys.stdin.isatty():
        return input(f"{pregunta} ")
    print(f"{pregunta} (modo no interactivo: se responde «{por_defecto}»)")
    return por_defecto


# =============================================================================
# LECCIÓN 1 · PARALELIZACIÓN (fan-out / fan-in)
# =============================================================================
class EstadoSinReductor(TypedDict):
    """Estado con una lista SIN reductor: cada escritura sobrescribe la anterior."""

    state: List[str]


class EstadoSumador(TypedDict):
    """Estado con ``operator.add``: las escrituras de ramas paralelas se concatenan."""

    state: Annotated[list, operator.add]


def sorting_reducer(left, right) -> list:
    """Reductor propio: concatena y ORDENA los valores (para controlar el orden de las ramas paralelas).

    Args:
        left: valor actual (lista o elemento suelto).
        right: valor nuevo (lista o elemento suelto).

    Returns:
        La lista combinada y ordenada.
    """
    if not isinstance(left, list):
        left = [left]
    if not isinstance(right, list):
        right = [right]
    return sorted(left + right, reverse=False)


class EstadoOrdenado(TypedDict):
    """Estado cuyo reductor ordena los valores tras cada actualización."""

    state: Annotated[list, sorting_reducer]


class ReturnNodeValue:
    """Nodo que añade un valor fijo («su secreto») a la lista ``state`` e imprime lo que había."""

    def __init__(self, node_secret: str):
        """Guarda el valor que este nodo escribirá.

        Args:
            node_secret: texto que se añadirá a la lista.
        """
        self._value = node_secret

    def __call__(self, state) -> Any:
        """Imprime el estado recibido y devuelve la actualización.

        Args:
            state: estado del grafo (diccionario con la clave ``state``).

        Returns:
            Diccionario con la lista de un único elemento.
        """
        print(f"Añadiendo {self._value} a {state['state']}")
        return {"state": [self._value]}


def construir_letras(esquema, nodos: list[str], aristas: list):
    """Construye un grafo de nodos ``ReturnNodeValue`` («Soy A», «Soy B»…) con las aristas indicadas.

    Args:
        esquema: clase de estado (``EstadoSinReductor``, ``EstadoSumador``…).
        nodos: nombres de nodo en minúsculas; el valor que escriben es «Soy <NOMBRE>».
        aristas: pares ``(origen, destino)``; el origen puede ser una lista (espera a todos).

    Returns:
        El grafo compilado.
    """
    builder = StateGraph(esquema)
    for nombre in nodos:
        builder.add_node(nombre, ReturnNodeValue(f"Soy {nombre.upper()}"))
    for origen, destino in aristas:
        builder.add_edge(origen, destino)
    return builder.compile()


LINEAL = [(START, "a"), ("a", "b"), ("b", "c"), ("c", "d"), ("d", END)]
ABANICO = [(START, "a"), ("a", "b"), ("a", "c"), ("b", "d"), ("c", "d"), ("d", END)]
RAMAS_DESIGUALES = [(START, "a"), ("a", "b"), ("a", "c"), ("b", "b2"), (["b2", "c"], "d"), ("d", END)]


def demo_paralelo() -> None:
    """Lección 1 · Paralelización: reductores, error de escritura concurrente y ramas desiguales."""
    print("\n===== Lección 1 · Paralelización (sin modelo) =====")
    print("\n--- 1. Flujo lineal A→B→C→D: cada nodo sobrescribe el estado ---")
    print(construir_letras(EstadoSinReductor, ["a", "b", "c", "d"], LINEAL).invoke({"state": []}))

    print("\n--- 2. Fan-out/fan-in (B y C en el mismo paso) SIN reductor ---")
    grafo = construir_letras(EstadoSinReductor, ["a", "b", "c", "d"], ABANICO)
    try:
        grafo.invoke({"state": []})
    except InvalidUpdateError as error:
        print(f"Se produjo un error (esperado): {str(error).splitlines()[0]}")

    print("\n--- 3. El mismo grafo con operator.add ---")
    print(construir_letras(EstadoSumador, ["a", "b", "c", "d"], ABANICO).invoke({"state": []}))

    print("\n--- 4. Ramas desiguales: D espera a que terminen B2 y C ---")
    print(construir_letras(EstadoSumador, ["a", "b", "b2", "c", "d"], RAMAS_DESIGUALES).invoke({"state": []}))

    print("\n--- 5. Reductor propio que ordena (controlamos el orden) ---")
    print(construir_letras(EstadoOrdenado, ["a", "b", "b2", "c", "d"], RAMAS_DESIGUALES).invoke({"state": []}))


class EstadoBusqueda(TypedDict):
    """Estado del grafo de búsqueda en paralelo: ``context`` acumula lo que escriben ambas búsquedas."""

    question: str
    answer: Any
    context: Annotated[list, operator.add]


def buscar_en_web(consulta: str) -> str:
    """Busca en la web con Tavily y devuelve los resultados formateados.

    Args:
        consulta: texto de la búsqueda.

    Returns:
        Documentos en formato ``<Document href=...>`` separados por ``---``.
    """
    from langchain_tavily import TavilySearch  # se importa aquí: solo hace falta con búsqueda real

    tavily_search = TavilySearch(max_results=3)
    data = tavily_search.invoke({"query": consulta})
    search_docs = data.get("results", data)
    return "\n\n---\n\n".join(
        f'<Document href="{doc["url"]}">\n{doc["content"]}\n</Document>' for doc in search_docs
    )


def buscar_en_wikipedia(consulta: str) -> str:
    """Busca en Wikipedia (2 documentos como máximo) y devuelve los resultados formateados.

    Args:
        consulta: texto de la búsqueda.

    Returns:
        Documentos en formato ``<Document source=... page=...>`` separados por ``---``.
    """
    from langchain_community.document_loaders import WikipediaLoader  # solo hace falta con búsqueda real

    search_docs = WikipediaLoader(query=consulta, load_max_docs=2).load()
    return "\n\n---\n\n".join(
        f'<Document source="{doc.metadata["source"]}" page="{doc.metadata.get("page", "")}">\n'
        f"{doc.page_content}\n</Document>"
        for doc in search_docs
    )


def construir_paralelizacion(llm):
    """Grafo con dos búsquedas en paralelo que escriben en la misma clave ``context``.

    ``START → (search_web | search_wikipedia) → generate_answer → END``.

    Args:
        llm: modelo de chat de LangChain.

    Returns:
        El grafo compilado (sin *checkpointer*; apto para Studio).
    """

    def search_web(state: EstadoBusqueda) -> dict:
        """Recupera documentos de la búsqueda web."""
        return {"context": [buscar_en_web(state["question"])]}

    def search_wikipedia(state: EstadoBusqueda) -> dict:
        """Recupera documentos de Wikipedia."""
        return {"context": [buscar_en_wikipedia(state["question"])]}

    def generate_answer(state: EstadoBusqueda) -> dict:
        """Responde la pregunta usando el contexto reunido."""
        instrucciones = f"Responde a la pregunta {state['question']} usando este contexto: {state['context']}"
        answer = llm.invoke([SystemMessage(content=instrucciones)] + [HumanMessage(content="Responde a la pregunta.")])
        return {"answer": answer}

    builder = StateGraph(EstadoBusqueda)
    builder.add_node("search_web", search_web)
    builder.add_node("search_wikipedia", search_wikipedia)
    builder.add_node("generate_answer", generate_answer)
    builder.add_edge(START, "search_wikipedia")
    builder.add_edge(START, "search_web")
    builder.add_edge("search_wikipedia", "generate_answer")
    builder.add_edge("search_web", "generate_answer")
    builder.add_edge("generate_answer", END)
    return builder.compile()


def demo_busqueda() -> None:
    """Lección 1 · Dos fuentes en paralelo hacia una misma clave con reductor."""
    print("\n===== Lección 1 · Búsqueda web + Wikipedia en paralelo (con modelo y Tavily) =====")
    grafo = construir_paralelizacion(obtener_modelo())
    resultado = grafo.invoke({"question": "¿Cómo fueron los resultados de Nvidia en el segundo trimestre de 2025?"})
    print(resultado["answer"].content)


# =============================================================================
# LECCIÓN 2 · SUBGRAFOS (claves solapadas y esquemas de salida)
# =============================================================================
class Log(TypedDict):
    """Un registro (log) de preguntas y respuestas de un sistema RAG."""

    id: str
    question: str
    docs: Optional[List]
    answer: str
    grade: Optional[int]
    grader: Optional[str]
    feedback: Optional[str]


class FailureAnalysisState(TypedDict):
    """Estado interno del subgrafo de análisis de fallos."""

    cleaned_logs: List[Log]
    failures: List[Log]
    fa_summary: str
    processed_logs: List[str]


class FailureAnalysisOutputState(TypedDict):
    """Lo ÚNICO que devuelve el subgrafo de análisis de fallos al padre."""

    fa_summary: str
    processed_logs: List[str]


class QuestionSummarizationState(TypedDict):
    """Estado interno del subgrafo de resumen de preguntas."""

    cleaned_logs: List[Log]
    qs_summary: str
    report: str
    processed_logs: List[str]


class QuestionSummarizationOutputState(TypedDict):
    """Lo ÚNICO que devuelve el subgrafo de resumen de preguntas al padre."""

    report: str
    processed_logs: List[str]


class EntryGraphState(TypedDict):
    """Estado del grafo padre; ``processed_logs`` lo escriben AMBOS subgrafos, así que lleva reductor."""

    raw_logs: List[Log]
    cleaned_logs: List[Log]
    fa_summary: str        # solo lo genera el subgrafo de análisis de fallos
    report: str            # solo lo genera el subgrafo de resumen de preguntas
    processed_logs: Annotated[List[str], operator.add]  # lo generan los dos


def get_failures(state: FailureAnalysisState) -> dict:
    """Aísla los logs que contienen un fallo (los que tienen ``grade``)."""
    return {"failures": [log for log in state["cleaned_logs"] if "grade" in log]}


def generate_failure_summary(state: FailureAnalysisState) -> dict:
    """Genera un resumen de los fallos (función de juguete, como en el curso)."""
    failures = state["failures"]
    fa_summary = "Recuperación de baja calidad de la documentación de Chroma."
    return {
        "fa_summary": fa_summary,
        "processed_logs": [f"failure-analysis-on-log-{failure['id']}" for failure in failures],
    }


def generate_question_summary(state: QuestionSummarizationState) -> dict:
    """Resume las preguntas (función de juguete, como en el curso)."""
    cleaned_logs = state["cleaned_logs"]
    summary = "Las preguntas se centran en el uso de ChatOllama y del almacén vectorial Chroma."
    return {"qs_summary": summary, "processed_logs": [f"summary-on-log-{log['id']}" for log in cleaned_logs]}


def send_to_slack(state: QuestionSummarizationState) -> dict:
    """«Envía» el resumen a Slack (función de juguete, como en el curso)."""
    return {"report": "foo bar baz"}


def clean_logs(state: EntryGraphState) -> dict:
    """Limpia los logs de entrada (aquí, los devuelve tal cual)."""
    return {"cleaned_logs": state["raw_logs"]}


def construir_subgrafo_fallos(con_output_schema: bool = True):
    """Subgrafo de análisis de fallos: ``START → get_failures → generate_summary → END``.

    Args:
        con_output_schema: si es ``True``, solo devuelve ``fa_summary`` y ``processed_logs``.

    Returns:
        El subgrafo compilado.
    """
    if con_output_schema:
        builder = StateGraph(state_schema=FailureAnalysisState, output_schema=FailureAnalysisOutputState)
    else:
        builder = StateGraph(FailureAnalysisState)
    builder.add_node("get_failures", get_failures)
    builder.add_node("generate_summary", generate_failure_summary)
    builder.add_edge(START, "get_failures")
    builder.add_edge("get_failures", "generate_summary")
    builder.add_edge("generate_summary", END)
    return builder.compile()


def construir_subgrafo_resumen(con_output_schema: bool = True):
    """Subgrafo de resumen de preguntas: ``START → generate_summary → send_to_slack → END``.

    Args:
        con_output_schema: si es ``True``, solo devuelve ``report`` y ``processed_logs``.

    Returns:
        El subgrafo compilado.
    """
    if con_output_schema:
        builder = StateGraph(QuestionSummarizationState, output_schema=QuestionSummarizationOutputState)
    else:
        builder = StateGraph(QuestionSummarizationState)
    builder.add_node("generate_summary", generate_question_summary)
    builder.add_node("send_to_slack", send_to_slack)
    builder.add_edge(START, "generate_summary")
    builder.add_edge("generate_summary", "send_to_slack")
    builder.add_edge("send_to_slack", END)
    return builder.compile()


def construir_padre(con_output_schema: bool = True):
    """Grafo padre: limpia los logs y ejecuta los dos subgrafos EN PARALELO.

    Args:
        con_output_schema: si es ``False``, los subgrafos devuelven TODAS sus claves
            (incluida ``cleaned_logs``) y el padre falla por escritura concurrente.

    Returns:
        El grafo compilado.
    """
    entry_builder = StateGraph(EntryGraphState)
    entry_builder.add_node("clean_logs", clean_logs)
    entry_builder.add_node("question_summarization", construir_subgrafo_resumen(con_output_schema))
    entry_builder.add_node("failure_analysis", construir_subgrafo_fallos(con_output_schema))
    entry_builder.add_edge(START, "clean_logs")
    entry_builder.add_edge("clean_logs", "failure_analysis")
    entry_builder.add_edge("clean_logs", "question_summarization")
    entry_builder.add_edge("failure_analysis", END)
    entry_builder.add_edge("question_summarization", END)
    return entry_builder.compile()


def demo_subgrafos() -> None:
    """Lección 2 · Subgrafos con claves solapadas; el ``output_schema`` evita la colisión de ``cleaned_logs``."""
    print("\n===== Lección 2 · Subgrafos (sin modelo) =====")
    logs = [
        Log(id="1", question="¿Cómo puedo importar ChatOllama?",
            answer="Para importar ChatOllama: 'from langchain_community.chat_models import ChatOllama'."),
        Log(id="2", question="¿Cómo uso el almacén vectorial Chroma?",
            answer="Para usar Chroma, define: rag_chain = create_retrieval_chain(retriever, question_answer_chain).",
            grade=0, grader="Document Relevance Recall",
            feedback="Los documentos recuperados hablan de almacenes vectoriales en general, no de Chroma."),
    ]
    padre = construir_padre()
    print("Nodos del grafo (con xray=1 se ven también los de los subgrafos):", list(padre.get_graph(xray=1).nodes))
    print("\nResultado con output_schema en los subgrafos:")
    for clave, valor in padre.invoke({"raw_logs": logs}).items():
        print(f"  {clave}: {valor}")

    print("\nSin output_schema, ambos subgrafos devuelven 'cleaned_logs' y el padre no sabe cuál conservar:")
    try:
        construir_padre(con_output_schema=False).invoke({"raw_logs": logs})
    except InvalidUpdateError as error:
        print(f"  Error (esperado): {str(error).splitlines()[0]}")


# =============================================================================
# LECCIÓN 3 · MAP-REDUCE CON LA API Send
# =============================================================================
SUBJECTS_PROMPT = "Genera una lista de 3 subtemas relacionados con este tema general: {topic}."
JOKE_PROMPT = "Genera un chiste sobre {subject}. Escríbelo en español de España."
BEST_JOKE_PROMPT = (
    "A continuación hay varios chistes sobre {topic}. ¡Elige el mejor! Devuelve el ID del mejor, "
    "empezando por 0 como ID del primer chiste. Chistes: \n\n  {jokes}"
)


class Subjects(BaseModel):
    """Salida estructurada: lista de subtemas."""

    subjects: list[str]


class BestJoke(BaseModel):
    """Salida estructurada: índice del mejor chiste."""

    id: int


class Joke(BaseModel):
    """Salida estructurada: un chiste."""

    joke: str


class OverallState(TypedDict):
    """Estado global del map-reduce: ``jokes`` recibe lo que escriben TODAS las ramas «map»."""

    topic: str
    subjects: list
    jokes: Annotated[list, operator.add]
    best_selected_joke: str


class JokeState(TypedDict):
    """Estado propio del nodo «map»: no tiene por qué parecerse al estado global."""

    subject: str


def construir_mapreduce(model):
    """Map-reduce: genera subtemas, un chiste por subtema en paralelo (``Send``) y elige el mejor.

    Args:
        model: modelo de chat de LangChain con soporte de ``with_structured_output``.

    Returns:
        El grafo compilado.
    """

    def generate_topics(state: OverallState) -> dict:
        """Pide al modelo una lista de subtemas del tema dado."""
        prompt = SUBJECTS_PROMPT.format(topic=state["topic"])
        response = model.with_structured_output(Subjects).invoke(prompt)
        return {"subjects": response.subjects}

    def continue_to_jokes(state: OverallState) -> list[Send]:
        """Arista condicional con ``Send``: lanza un nodo ``generate_joke`` por cada subtema."""
        return [Send("generate_joke", {"subject": s}) for s in state["subjects"]]

    def generate_joke(state: JokeState) -> dict:
        """Fase «map»: un chiste sobre el subtema recibido (escribe en la lista global ``jokes``)."""
        prompt = JOKE_PROMPT.format(subject=state["subject"])
        response = model.with_structured_output(Joke).invoke(prompt)
        return {"jokes": [response.joke]}

    def best_joke(state: OverallState) -> dict:
        """Fase «reduce»: elige el mejor chiste de la lista."""
        jokes = "\n\n".join(state["jokes"])
        prompt = BEST_JOKE_PROMPT.format(topic=state["topic"], jokes=jokes)
        response = model.with_structured_output(BestJoke).invoke(prompt)
        return {"best_selected_joke": state["jokes"][response.id]}

    graph = StateGraph(OverallState)
    graph.add_node("generate_topics", generate_topics)
    graph.add_node("generate_joke", generate_joke)
    graph.add_node("best_joke", best_joke)
    graph.add_edge(START, "generate_topics")
    graph.add_conditional_edges("generate_topics", continue_to_jokes, ["generate_joke"])
    graph.add_edge("generate_joke", "best_joke")
    graph.add_edge("best_joke", END)
    return graph.compile()


def demo_mapreduce() -> None:
    """Lección 3 · Map-reduce con ``Send``: el número de ramas depende de los datos."""
    print("\n===== Lección 3 · Map-reduce (con modelo) =====")
    app = construir_mapreduce(obtener_modelo())
    for paso in app.stream({"topic": "animales"}):
        print(paso)


# =============================================================================
# LECCIÓN 4 · ASISTENTE DE INVESTIGACIÓN
# =============================================================================
class Analyst(BaseModel):
    """Un analista de IA con su afiliación, nombre, rol y enfoque."""

    affiliation: str = Field(description="Afiliación principal del analista.")
    name: str = Field(description="Nombre del analista.")
    role: str = Field(description="Rol del analista en el contexto del tema.")
    description: str = Field(description="Descripción del enfoque, las preocupaciones y los motivos del analista.")

    @property
    def persona(self) -> str:
        """Presentación del analista que se inserta en los prompts."""
        return (f"Nombre: {self.name}\nRol: {self.role}\nAfiliación: {self.affiliation}\n"
                f"Descripción: {self.description}\n")


class Perspectives(BaseModel):
    """Salida estructurada: la lista de analistas."""

    analysts: List[Analyst] = Field(description="Lista completa de analistas con sus roles y afiliaciones.")


class GenerateAnalystsState(TypedDict):
    """Estado del grafo que crea a los analistas."""

    topic: str                    # tema de la investigación
    max_analysts: int             # número de analistas
    human_analyst_feedback: str   # feedback humano
    analysts: List[Analyst]       # analistas que harán las preguntas


class InterviewState(MessagesState):
    """Estado de una entrevista (interno del subgrafo; no forma parte del estado global)."""

    max_num_turns: int                        # número de turnos de la conversación
    context: Annotated[list, operator.add]    # documentos de las fuentes
    analyst: Analyst                          # analista que hace las preguntas
    interview: str                            # transcripción de la entrevista
    sections: list                            # clave que se DUPLICA en el estado externo para la API Send


class SearchQuery(BaseModel):
    """Salida estructurada: consulta de búsqueda."""

    search_query: str = Field(None, description="Consulta de búsqueda para la recuperación.")


class ResearchGraphState(TypedDict):
    """Estado global del asistente de investigación."""

    topic: str                                # tema de la investigación
    max_analysts: int                         # número de analistas
    human_analyst_feedback: str               # feedback humano
    analysts: List[Analyst]                   # analistas que hacen las preguntas
    sections: Annotated[list, operator.add]   # clave de la API Send (las secciones de cada entrevista)
    introduction: str                         # introducción del informe final
    content: str                              # cuerpo del informe final
    conclusion: str                           # conclusión del informe final
    final_report: str                         # informe final


ANALYST_INSTRUCTIONS = """Tu tarea es crear un conjunto de perfiles de analistas de IA. Sigue estas instrucciones con cuidado:

1. Primero, revisa el tema de la investigación:
{topic}

2. Examina el feedback editorial que se haya proporcionado (opcional) para guiar la creación de los analistas:

{human_analyst_feedback}

3. Determina los temas más interesantes a partir de los documentos y/o del feedback anteriores.

4. Elige los {max_analysts} temas principales.

5. Asigna un analista a cada tema. Escribe todos los campos en español de España."""

QUESTION_INSTRUCTIONS = """Eres un analista encargado de entrevistar a un experto para aprender sobre un tema concreto.

Tu objetivo es extraer ideas interesantes y específicas relacionadas con tu tema.

1. Interesantes: ideas que a la gente le resulten sorprendentes o poco obvias.

2. Específicas: ideas que eviten generalidades e incluyan ejemplos concretos del experto.

Este es tu tema de enfoque y el conjunto de objetivos: {goals}

Empieza presentándote con un nombre acorde con tu perfil y haz después tu pregunta.

Sigue preguntando para profundizar y afinar tu comprensión del tema.

Cuando estés satisfecho con tu comprensión, termina la entrevista con: "{fin}"

Recuerda mantener el personaje durante toda tu respuesta, reflejando el perfil y los objetivos que se te han dado. Responde siempre en español de España."""

SEARCH_INSTRUCTIONS = SystemMessage(content="""Se te dará una conversación entre un analista y un experto.

Tu objetivo es generar una consulta bien estructurada para usar en una recuperación de documentos y/o una búsqueda web relacionada con la conversación.

Primero, analiza la conversación completa.

Presta especial atención a la última pregunta formulada por el analista.

Convierte esa última pregunta en una consulta de búsqueda web bien estructurada.""")

ANSWER_INSTRUCTIONS = """Eres un experto al que entrevista un analista.

Este es el área de enfoque del analista: {goals}.

Tu objetivo es responder a una pregunta planteada por el entrevistador.

Para responder, usa este contexto:

{context}

Al responder, sigue estas pautas:

1. Usa solo la información proporcionada en el contexto.

2. No introduzcas información externa ni hagas suposiciones más allá de lo que el contexto indica de forma explícita.

3. El contexto contiene las fuentes al principio de cada documento.

4. Incluye esas fuentes en tu respuesta junto a las afirmaciones relevantes. Por ejemplo, para la fuente nº 1 usa [1].

5. Enumera tus fuentes en orden al final de tu respuesta. [1] Fuente 1, [2] Fuente 2, etc.

6. Si la fuente es: <Document source="assistant/docs/llama3_1.pdf" page="7"/>' entonces escribe solo:

[1] assistant/docs/llama3_1.pdf, página 7

y omite también los corchetes y el preámbulo «Document source» en tu cita.

Responde siempre en español de España."""

SECTION_WRITER_INSTRUCTIONS = """Eres un redactor técnico experto.

Tu tarea es crear una sección breve y fácil de digerir de un informe, a partir de un conjunto de documentos fuente.

1. Analiza el contenido de los documentos fuente:
- El nombre de cada documento fuente está al principio del documento, en la etiqueta <Document.

2. Crea una estructura de informe con formato markdown:
- Usa ## para el título de la sección
- Usa ### para los encabezados de subsección

3. Escribe el informe siguiendo esta estructura:
a. Título (encabezado ##)
b. Resumen (encabezado ###)
c. Fuentes (encabezado ###)

4. Haz que tu título sea atractivo según el área de enfoque del analista:
{focus}

5. Para la sección de resumen:
- Plantea el resumen con un contexto o antecedentes generales relacionados con el área de enfoque del analista
- Destaca lo novedoso, interesante o sorprendente de las ideas obtenidas en la entrevista
- Crea una lista numerada de los documentos fuente, a medida que los uses
- No menciones los nombres de los entrevistadores ni de los expertos
- Apunta a unas 400 palabras como máximo
- Usa fuentes numeradas en tu informe (p. ej., [1], [2]) basadas en la información de los documentos fuente

6. En la sección de fuentes:
- Incluye todas las fuentes usadas en tu informe
- Proporciona enlaces completos a los sitios web relevantes o rutas concretas de documentos
- Separa cada fuente con un salto de línea. Usa dos espacios al final de cada línea para crear un salto de línea en Markdown.
- Tendrá este aspecto:

### Fuentes
[1] Enlace o nombre del documento
[2] Enlace o nombre del documento

7. Asegúrate de combinar las fuentes. Por ejemplo, esto no es correcto:

[3] https://ai.meta.com/blog/meta-llama-3-1/
[4] https://ai.meta.com/blog/meta-llama-3-1/

No debe haber fuentes redundantes. Debe ser simplemente:

[3] https://ai.meta.com/blog/meta-llama-3-1/

8. Revisión final:
- Asegúrate de que el informe sigue la estructura requerida
- No incluyas preámbulo antes del título del informe
- Comprueba que se han seguido todas las pautas
- Escribe en español de España"""

REPORT_WRITER_INSTRUCTIONS = """Eres un redactor técnico que crea un informe sobre este tema general:

{topic}

Tienes un equipo de analistas. Cada analista ha hecho dos cosas:

1. Ha entrevistado a un experto sobre un subtema concreto.
2. Ha redactado sus hallazgos en un memorando.

Tu tarea:

1. Recibirás una colección de memorandos de tus analistas.
2. Piensa con cuidado en las ideas de cada memorando.
3. Consolídalas en un resumen general claro que enlace las ideas centrales de todos los memorandos.
4. Resume los puntos centrales de cada memorando en una única narración cohesionada.

Para dar formato a tu informe:

1. Usa formato markdown.
2. No incluyas preámbulo.
3. No uses subencabezados.
4. Empieza tu informe con un único encabezado de título: {titulo_resumen}
5. No menciones los nombres de ningún analista en tu informe.
6. Conserva las citas de los memorandos, que estarán anotadas entre corchetes, por ejemplo [1] o [2].
7. Crea una lista final y consolidada de fuentes y añádela a una sección de fuentes con el encabezado `{titulo_fuentes}`.
8. Enumera las fuentes en orden y sin repetirlas.

[1] Fuente 1
[2] Fuente 2

Aquí están los memorandos de tus analistas con los que construir tu informe:

{context}

Escribe en español de España."""

INTRO_CONCLUSION_INSTRUCTIONS = """Eres un redactor técnico que está terminando un informe sobre {topic}

Se te darán todas las secciones del informe.

Tu trabajo es escribir una sección de introducción o de conclusión clara y atractiva.

El usuario te indicará si debes escribir la introducción o la conclusión.

No incluyas preámbulo en ninguna de las dos.

Apunta a unas 100 palabras, avanzando (introducción) o recapitulando (conclusión) con claridad todas las secciones del informe.

Usa formato markdown.

Para la introducción, crea un título atractivo y usa el encabezado # para el título.

Para la introducción, usa ## Introducción como encabezado de sección.

Para la conclusión, usa ## Conclusión como encabezado de sección.

Estas son las secciones sobre las que reflexionar para escribir: {formatted_str_sections}

Escribe en español de España."""


def aprueba(feedback: Optional[str]) -> bool:
    """Indica si el feedback humano significa «los analistas están bien».

    En el notebook del curso, «sin feedback» (``None``) aprueba; en el grafo de Studio se escribe la
    palabra ``approve``. Aquí valen las dos.

    Args:
        feedback: texto de ``human_analyst_feedback`` (puede ser ``None`` o vacío).

    Returns:
        ``True`` si no hay feedback o es la palabra de aprobación.
    """
    return (not feedback) or feedback.strip().lower() == PALABRA_APROBACION


def mostrar_analistas(analistas: List[Analyst]) -> None:
    """Imprime los analistas de forma legible.

    Args:
        analistas: lista de analistas del estado.
    """
    for analyst in analistas:
        print(f"Nombre: {analyst.name}")
        print(f"Afiliación: {analyst.affiliation}")
        print(f"Rol: {analyst.role}")
        print(f"Descripción: {analyst.description}")
        print("-" * 50)


def nodo_create_analysts(llm):
    """Fabrica el nodo ``create_analysts`` (lo comparten el grafo de analistas y el asistente completo).

    Args:
        llm: modelo de chat con soporte de ``with_structured_output``.

    Returns:
        La función del nodo.
    """

    def create_analysts(state: GenerateAnalystsState) -> dict:
        """Crea los analistas con salida estructurada."""
        human_analyst_feedback = state.get("human_analyst_feedback", "")
        system_message = ANALYST_INSTRUCTIONS.format(
            topic=state["topic"], human_analyst_feedback=human_analyst_feedback, max_analysts=state["max_analysts"])
        structured_llm = llm.with_structured_output(Perspectives)
        analysts = structured_llm.invoke(
            [SystemMessage(content=system_message)] + [HumanMessage(content="Genera el conjunto de analistas.")])
        return {"analysts": analysts.analysts}

    return create_analysts


def construir_analistas(llm, checkpointer=None):
    """Grafo que crea analistas y se detiene para recibir feedback humano (Lección 4).

    ``START → create_analysts → human_feedback → (create_analysts | END)``.

    Args:
        llm: modelo de chat con soporte de ``with_structured_output``.
        checkpointer: guardián de estado (p. ej. ``crear_memoria()``); ``None`` en Studio.

    Returns:
        El grafo compilado, detenido antes de ``human_feedback``.
    """

    def human_feedback(state: GenerateAnalystsState) -> None:
        """Nodo vacío (*no-op*) en el que se interrumpe para recoger feedback."""

    def should_continue(state: GenerateAnalystsState):
        """Si hay feedback que no sea la aprobación, vuelve a crear los analistas; si no, termina."""
        if not aprueba(state.get("human_analyst_feedback")):
            return "create_analysts"
        return END

    builder = StateGraph(GenerateAnalystsState)
    builder.add_node("create_analysts", nodo_create_analysts(llm))
    builder.add_node("human_feedback", human_feedback)
    builder.add_edge(START, "create_analysts")
    builder.add_edge("create_analysts", "human_feedback")
    builder.add_conditional_edges("human_feedback", should_continue, ["create_analysts", END])
    return builder.compile(checkpointer=checkpointer, interrupt_before=["human_feedback"])


def construir_entrevista(llm, checkpointer=None):
    """Subgrafo de entrevista analista–experto con búsqueda web y Wikipedia EN PARALELO.

    ``START → ask_question → (search_web | search_wikipedia) → answer_question →
    (ask_question | save_interview) → write_section → END``.

    Args:
        llm: modelo de chat con soporte de ``with_structured_output``.
        checkpointer: guardián de estado; ``None`` cuando se usa como nodo de otro grafo.

    Returns:
        El subgrafo compilado.
    """

    def generate_question(state: InterviewState) -> dict:
        """El analista formula la siguiente pregunta."""
        system_message = QUESTION_INSTRUCTIONS.format(goals=state["analyst"].persona, fin=FRASE_FIN_ENTREVISTA)
        question = llm.invoke([SystemMessage(content=system_message)] + state["messages"])
        return {"messages": [question]}

    def consulta_de_busqueda(state: InterviewState) -> str:
        """Convierte la conversación en UNA consulta de búsqueda compacta (salida estructurada)."""
        structured_llm = llm.with_structured_output(SearchQuery)
        return structured_llm.invoke([SEARCH_INSTRUCTIONS] + state["messages"]).search_query

    def search_web(state: InterviewState) -> dict:
        """Recupera documentos de la web y los añade a ``context``."""
        return {"context": [buscar_en_web(consulta_de_busqueda(state))]}

    def search_wikipedia(state: InterviewState) -> dict:
        """Recupera documentos de Wikipedia y los añade a ``context``."""
        return {"context": [buscar_en_wikipedia(consulta_de_busqueda(state))]}

    def generate_answer(state: InterviewState) -> dict:
        """El experto responde usando solo el contexto recuperado."""
        system_message = ANSWER_INSTRUCTIONS.format(goals=state["analyst"].persona, context=state["context"])
        answer = llm.invoke([SystemMessage(content=system_message)] + state["messages"])
        answer.name = "expert"  # así sabemos qué mensajes son del experto
        return {"messages": [answer]}

    def save_interview(state: InterviewState) -> dict:
        """Guarda la entrevista como texto."""
        return {"interview": get_buffer_string(state["messages"])}

    def route_messages(state: InterviewState, name: str = "expert") -> str:
        """Decide si seguir preguntando o terminar (máximo de turnos o despedida del analista)."""
        messages = state["messages"]
        max_num_turns = state.get("max_num_turns", 2)
        num_responses = len([m for m in messages if isinstance(m, AIMessage) and m.name == name])
        if num_responses >= max_num_turns:
            return "save_interview"
        # Este enrutador se ejecuta tras cada pareja pregunta–respuesta: miramos la última pregunta
        last_question = messages[-2]
        if CLAVE_FIN_ENTREVISTA in last_question.content:
            return "save_interview"
        return "ask_question"

    def write_section(state: InterviewState) -> dict:
        """Redacta la sección del informe a partir de las fuentes recuperadas."""
        system_message = SECTION_WRITER_INSTRUCTIONS.format(focus=state["analyst"].description)
        section = llm.invoke([SystemMessage(content=system_message)]
                             + [HumanMessage(content=f"Usa esta fuente para escribir tu sección: {state['context']}")])
        return {"sections": [section.content]}

    interview_builder = StateGraph(InterviewState)
    interview_builder.add_node("ask_question", generate_question)
    interview_builder.add_node("search_web", search_web)
    interview_builder.add_node("search_wikipedia", search_wikipedia)
    interview_builder.add_node("answer_question", generate_answer)
    interview_builder.add_node("save_interview", save_interview)
    interview_builder.add_node("write_section", write_section)
    interview_builder.add_edge(START, "ask_question")
    interview_builder.add_edge("ask_question", "search_web")
    interview_builder.add_edge("ask_question", "search_wikipedia")
    interview_builder.add_edge("search_web", "answer_question")
    interview_builder.add_edge("search_wikipedia", "answer_question")
    interview_builder.add_conditional_edges("answer_question", route_messages, ["ask_question", "save_interview"])
    interview_builder.add_edge("save_interview", "write_section")
    interview_builder.add_edge("write_section", END)
    return interview_builder.compile(checkpointer=checkpointer).with_config(run_name="Realizar entrevistas")


def finalizar(introduccion: str, contenido: str, conclusion: str) -> str:
    """Une introducción, cuerpo y conclusión, dejando la lista de fuentes al final.

    El curso usa ``content.strip("## Insights")``, que NO quita un prefijo sino cualquier carácter del conjunto
    «# Insights», y puede recortar el final del informe. Aquí se usa ``removeprefix`` (corrección nuestra).

    Args:
        introduccion: texto de la introducción.
        contenido: cuerpo generado por ``write_report`` (puede incluir la sección de fuentes).
        conclusion: texto de la conclusión.

    Returns:
        El informe final en markdown.
    """
    content = contenido.removeprefix(TITULO_RESUMEN)
    sources = None
    if TITULO_FUENTES in content:
        try:
            content, sources = content.split(f"\n{TITULO_FUENTES}\n")
        except ValueError:  # más de una cabecera de fuentes: se deja el texto tal cual
            sources = None
    final_report = introduccion + "\n\n---\n\n" + content + "\n\n---\n\n" + conclusion
    if sources is not None:
        final_report += f"\n\n{TITULO_FUENTES}\n" + sources
    return final_report


def construir_investigacion(llm, checkpointer=None):
    """El asistente completo: analistas + feedback humano + entrevistas en paralelo (map) + informe (reduce).

    Args:
        llm: modelo de chat con soporte de ``with_structured_output``.
        checkpointer: guardián de estado (p. ej. ``crear_memoria()``); ``None`` en Studio.

    Returns:
        El grafo compilado, detenido antes de ``human_feedback``.
    """
    def human_feedback(state: ResearchGraphState) -> None:
        """Nodo vacío (*no-op*) en el que se interrumpe para recoger feedback."""

    def initiate_all_interviews(state: ResearchGraphState):
        """Fase «map»: si hay feedback vuelve a crear analistas; si no, lanza una entrevista por analista."""
        if not aprueba(state.get("human_analyst_feedback")):
            return "create_analysts"
        topic = state["topic"]
        return [
            Send("conduct_interview", {
                "analyst": analyst,
                "messages": [HumanMessage(content=f"Entonces, ¿estabas escribiendo un artículo sobre {topic}?")],
            })
            for analyst in state["analysts"]
        ]

    def _secciones(state: ResearchGraphState) -> str:
        return "\n\n".join(f"{section}" for section in state["sections"])

    def write_report(state: ResearchGraphState) -> dict:
        """Resume todas las secciones en el cuerpo del informe."""
        system_message = REPORT_WRITER_INSTRUCTIONS.format(
            topic=state["topic"], context=_secciones(state), titulo_resumen=TITULO_RESUMEN,
            titulo_fuentes=TITULO_FUENTES)
        report = llm.invoke([SystemMessage(content=system_message)]
                            + [HumanMessage(content="Escribe un informe basado en estos memorandos.")])
        return {"content": report.content}

    def _intro_o_conclusion(state: ResearchGraphState, que: str) -> str:
        instrucciones = INTRO_CONCLUSION_INSTRUCTIONS.format(
            topic=state["topic"], formatted_str_sections=_secciones(state))
        return llm.invoke([instrucciones] + [HumanMessage(content=f"Escribe la {que} del informe")]).content

    def write_introduction(state: ResearchGraphState) -> dict:
        """Escribe la introducción a partir de todas las secciones."""
        return {"introduction": _intro_o_conclusion(state, "introducción")}

    def write_conclusion(state: ResearchGraphState) -> dict:
        """Escribe la conclusión a partir de todas las secciones."""
        return {"conclusion": _intro_o_conclusion(state, "conclusión")}

    def finalize_report(state: ResearchGraphState) -> dict:
        """Fase «reduce»: une introducción, cuerpo, conclusión y fuentes."""
        return {"final_report": finalizar(state["introduction"], state["content"], state["conclusion"])}

    builder = StateGraph(ResearchGraphState)
    builder.add_node("create_analysts", nodo_create_analysts(llm))
    builder.add_node("human_feedback", human_feedback)
    builder.add_node("conduct_interview", construir_entrevista(llm))
    builder.add_node("write_report", write_report)
    builder.add_node("write_introduction", write_introduction)
    builder.add_node("write_conclusion", write_conclusion)
    builder.add_node("finalize_report", finalize_report)

    builder.add_edge(START, "create_analysts")
    builder.add_edge("create_analysts", "human_feedback")
    builder.add_conditional_edges("human_feedback", initiate_all_interviews, ["create_analysts", "conduct_interview"])
    builder.add_edge("conduct_interview", "write_report")
    builder.add_edge("conduct_interview", "write_introduction")
    builder.add_edge("conduct_interview", "write_conclusion")
    builder.add_edge(["write_conclusion", "write_report", "write_introduction"], "finalize_report")
    builder.add_edge("finalize_report", END)
    return builder.compile(interrupt_before=["human_feedback"], checkpointer=checkpointer)


def ronda_de_feedback(grafo, hilo: dict) -> None:
    """Pide feedback sobre los analistas y lo aplica «como si» lo hubiera escrito el nodo ``human_feedback``.

    Args:
        grafo: grafo compilado con ``interrupt_before=["human_feedback"]`` y *checkpointer*.
        hilo: configuración con el ``thread_id``.
    """
    feedback = pedir_texto(
        f"Feedback para los analistas (vacío o «{PALABRA_APROBACION}» = aprobar):",
        "Añade a alguien de una startup para aportar la perspectiva de un emprendedor")
    grafo.update_state(hilo, {"human_analyst_feedback": feedback}, as_node="human_feedback")
    if not aprueba(feedback):
        nuevos = []
        for evento in grafo.stream(None, hilo, stream_mode="values"):  # el primer evento repite el estado actual
            nuevos = evento.get("analysts", nuevos)
        print("Feedback aplicado: estos son los analistas regenerados (ahora se aprueban):")
        mostrar_analistas(nuevos)
        grafo.update_state(hilo, {"human_analyst_feedback": None}, as_node="human_feedback")


def demo_analistas() -> None:
    """Lección 4 · Creación de analistas con feedback humano (``interrupt_before`` + ``as_node``)."""
    print("\n===== Lección 4 · Analistas con feedback humano (con modelo) =====")
    grafo = construir_analistas(obtener_modelo(), crear_memoria())
    hilo = {"configurable": {"thread_id": "analistas-1"}}
    entrada = {"topic": TEMA_POR_DEFECTO, "max_analysts": MAX_ANALISTAS}

    for evento in grafo.stream(entrada, hilo, stream_mode="values"):
        if evento.get("analysts"):
            mostrar_analistas(evento["analysts"])
    print("Siguiente nodo:", grafo.get_state(hilo).next)

    ronda_de_feedback(grafo, hilo)
    for evento in grafo.stream(None, hilo, stream_mode="updates"):
        print("--Nodo--", next(iter(evento.keys())))
    estado = grafo.get_state(hilo)
    print("\nAnalistas finales (siguiente nodo:", estado.next, ")")
    mostrar_analistas(estado.values["analysts"])


def demo_entrevista() -> None:
    """Lección 4 · Una entrevista completa entre un analista y un experto con acceso a fuentes."""
    print("\n===== Lección 4 · Entrevista analista–experto (con modelo y Tavily) =====")
    llm = obtener_modelo()
    analista = llm.with_structured_output(Perspectives).invoke(
        [SystemMessage(content=ANALYST_INSTRUCTIONS.format(
            topic=TEMA_POR_DEFECTO, human_analyst_feedback="", max_analysts=1))]
        + [HumanMessage(content="Genera el conjunto de analistas.")]).analysts[0]
    print("Analista elegido:")
    mostrar_analistas([analista])

    entrevista = construir_entrevista(llm, crear_memoria())
    mensajes = [HumanMessage(f"Entonces, ¿estabas escribiendo un artículo sobre {TEMA_POR_DEFECTO}?")]
    hilo = {"configurable": {"thread_id": "entrevista-1"}}
    resultado = entrevista.invoke({"analyst": analista, "messages": mensajes, "max_num_turns": MAX_TURNOS}, hilo)
    print(resultado["sections"][0])


def demo_investigacion() -> None:
    """Lección 4 · El asistente completo: analistas, feedback, entrevistas en paralelo e informe final."""
    print("\n===== Lección 4 · Asistente de investigación completo (con modelo y Tavily) =====")
    grafo = construir_investigacion(obtener_modelo(), crear_memoria())
    hilo = {"configurable": {"thread_id": "investigacion-1"}}

    for evento in grafo.stream({"topic": TEMA_POR_DEFECTO, "max_analysts": MAX_ANALISTAS}, hilo, stream_mode="values"):
        if evento.get("analysts"):
            mostrar_analistas(evento["analysts"])

    ronda_de_feedback(grafo, hilo)
    for evento in grafo.stream(None, hilo, stream_mode="updates"):
        print("--Nodo--", next(iter(evento.keys())))

    informe = grafo.get_state(hilo).values.get("final_report", "")
    print("\n" + "=" * 20 + " INFORME FINAL " + "=" * 20 + "\n")
    print(informe)


# =============================================================================
# GRAFOS PARA STUDIO / ``langgraph dev`` (y para la demo del SDK)
# =============================================================================
# Studio aporta su propia persistencia: NO se pasa checkpointer. Solo se crean si hay clave del
# modelo, para que importar este archivo nunca falle. ``graph_research_assistant`` se detiene antes
# de ``human_feedback``; para aprobar, escribe «approve» como feedback.
if hay_clave():
    graph_parallelization = construir_paralelizacion(obtener_modelo())
    graph_map_reduce = construir_mapreduce(obtener_modelo())
    graph_research_assistant = construir_investigacion(obtener_modelo())


async def demo_sdk(url: str = URL_LOCAL) -> None:
    """Lanza el grafo ``parallelization`` mediante el SDK de LangGraph y muestra solo la respuesta.

    Necesita un servidor (``langgraph dev``) con el grafo ``parallelization`` y las claves del modelo y de Tavily.

    Args:
        url: URL base de la API de LangGraph (por defecto, el servidor local de Studio).
    """
    print("\n===== SDK de LangGraph =====")
    try:
        from langgraph_sdk import get_client
    except ImportError:
        print("Se omite: falta el paquete langgraph-sdk (pip install langgraph-sdk).")
        return

    client = get_client(url=url)
    try:
        asistentes = await client.assistants.search()
    except Exception as error:  # servidor apagado, URL errónea…
        print(f"Se omite: no hay servidor en {url} ({type(error).__name__}). Lanza antes «langgraph dev».")
        return
    ids = [a["graph_id"] for a in asistentes]
    print("Grafos servidos:", ids)
    if "parallelization" not in ids:
        print("Se omite: el servidor no sirve el grafo «parallelization» (ver la guía).")
        return

    hilo = await client.threads.create()
    pregunta = {"question": "¿Cómo fueron los resultados de Nvidia en el segundo trimestre de 2025?"}
    async for evento in client.runs.stream(hilo["thread_id"], assistant_id="parallelization", input=pregunta,
                                           stream_mode="values"):
        if evento.event == "error":  # p. ej. clave inválida en el servidor
            print(f"El servidor devolvió un error: {evento.data}")
            return
        if evento.data is not None:
            answer = evento.data.get("answer", None)
            if answer:
                print(answer["content"])


# =============================================================================
# PUNTO DE ENTRADA
# =============================================================================
DEMOS_SIN_MODELO = {"paralelo": demo_paralelo, "subgrafos": demo_subgrafos}
DEMOS_CON_MODELO = {"mapreduce": demo_mapreduce, "analistas": demo_analistas}
DEMOS_CON_BUSQUEDA = {"busqueda": demo_busqueda, "entrevista": demo_entrevista, "investigacion": demo_investigacion}


def main(argumentos: list[str]) -> None:
    """Ejecuta las demos pedidas (por defecto, solo las que no usan modelo).

    Args:
        argumentos: nombres de demo: paralelo, subgrafos, mapreduce, analistas, busqueda, entrevista,
            investigacion, sdk [URL], o «todas».
    """
    todas = {**DEMOS_SIN_MODELO, **DEMOS_CON_MODELO, **DEMOS_CON_BUSQUEDA}
    if "todas" in argumentos:
        pedidas = list(todas)
    else:
        pedidas = [a for a in argumentos if a in todas or a == "sdk"] or list(DEMOS_SIN_MODELO)
    desconocidas = [a for a in argumentos if a not in todas and a not in ("sdk", "todas") and not a.startswith("http")]
    if desconocidas:
        print(f"Demos desconocidas: {desconocidas}. Disponibles: {list(todas) + ['sdk', 'todas']}")

    for nombre in pedidas:
        if nombre == "sdk":
            url = next((a for a in argumentos if a.startswith("http")), URL_LOCAL)
            asyncio.run(demo_sdk(url))
        elif nombre in DEMOS_CON_MODELO and not hay_clave():
            print(f"\nSe omite «{nombre}»: falta la clave del proveedor de {MODELO} en el .env.")
        elif nombre in DEMOS_CON_BUSQUEDA and not (hay_clave() and hay_tavily()):
            print(f"\nSe omite «{nombre}»: faltan la clave de {MODELO} o TAVILY_API_KEY en el .env.")
        else:
            todas[nombre]()


if __name__ == "__main__":
    main(sys.argv[1:])
```

### Cómo ejecutarlo

```bash
cd "4- Introduction to LangGraph - Python/04-Modulo-4-Construyendo-tu-Asistente"
python 04-Modulo-4-Ejemplo-Final.py paralelo subgrafos      # sin modelo ni claves
python 04-Modulo-4-Ejemplo-Final.py mapreduce analistas     # con OPENAI_API_KEY
python 04-Modulo-4-Ejemplo-Final.py busqueda entrevista     # además, TAVILY_API_KEY
python 04-Modulo-4-Ejemplo-Final.py investigacion           # asistente completo (cuesta tokens)
python 04-Modulo-4-Ejemplo-Final.py todas                   # todas las demos
python 04-Modulo-4-Ejemplo-Final.py sdk [URL]               # con «langgraph dev» en marcha
```

🔍 **Qué verás:** sin argumentos solo se ejecutan las demos **sin modelo**. `paralelo` imprime cada caso (incluido el `InvalidUpdateError` esperado) y `subgrafos` demuestra la colisión de `cleaned_logs` sin `output_schema`. `analistas` e `investigacion` te piden feedback; **si no hay terminal interactiva**, responden solos con el feedback del curso («Añade a alguien de una startup…») y lo indican.

⚠️ Los modelos pueden variar entre ejecuciones. La demo `investigacion` hace muchas llamadas (ver el coste en la preparación). Para DeepSeek cambia `MODELO` (ver la cabecera); no está probado, y la salida estructurada depende del proveedor.

---

## Fuentes

**Del curso**
- Transcripciones oficiales y notebooks de `langchain-ai/langchain-academy` (`module-4/`), recogidos en `_archivo/transcripciones-originales/04-Modulo-4-Construyendo-tu-Asistente.md`.
- Página del curso: <https://academy.langchain.com/courses/take/intro-to-langgraph>.

**Documentación oficial consultada para los apartados 📘**
- API de grafos (`Send`, ejecución paralela en el mismo *superstep*, reductores por clave): <https://docs.langchain.com/oss/python/langgraph/graph-api>
- Subgrafos (dos formas de usarlos, herencia del *checkpointer*): <https://docs.langchain.com/oss/python/langgraph/use-subgraphs>
- Aviso de retirada de `langchain-community`: <https://github.com/langchain-ai/langchain-community/issues/674>
- Los avisos de serialización de `Analyst` y el comportamiento de `str.strip` se comprobaron ejecutándolos (`langgraph 1.2.17`, `langchain-community 0.4.2`); la referencia de `langgraph.json` (`serde.allowed_msgpack_modules`) solo se consultó por su firma: <https://reference.langchain.com/python/langgraph-cli/schemas/SerdeConfig/allowed_msgpack_modules>

**Siguiente:** [Módulo 5 · Memoria a largo plazo](../05-Modulo-5-Memoria-a-Largo-Plazo/05-Modulo-5-Memoria-a-Largo-Plazo-ESTUDIO.md).

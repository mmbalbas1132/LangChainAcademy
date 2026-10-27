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

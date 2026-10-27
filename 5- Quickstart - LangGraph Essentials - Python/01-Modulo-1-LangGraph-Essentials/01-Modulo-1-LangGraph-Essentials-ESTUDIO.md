# Módulo 1 · LangGraph Essentials — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** todos los *prompts*, mensajes de ejemplo y mensajes de salida de este documento y de su ejemplo final están en **español de España**, y los *prompts* piden al modelo que responda en ese idioma. Los **nombres** de funciones, nodos, esquemas y claves (`State`, `node_a`, `nlist`, `EmailAgentState`, `classify_intent`, `human_review`…) se mantienen en inglés porque son identificadores técnicos; también los valores `"question"`, `"bug"`, `"billing"`, `"feature"`, `"complex"` y `"low"`, `"medium"`, `"high"`, `"critical"` de la clasificación, que forman parte del esquema.

> 📁 **Dónde ejecutar:** los fragmentos de las lecciones asumen que los ejecutas desde la **carpeta raíz del curso** con el entorno activado; los notebooks originales se sustituyen por *scripts* de Python. El ejemplo final (`01-Modulo-1-Ejemplo-Final.py`) funciona **lanzado desde cualquier carpeta**. Guía de preparación: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> **Curso:** *Quickstart: LangGraph Essentials - Python* (LangChain Academy) · **Módulo 1** (el único del curso: el ejemplo final de este módulo hace también de ejemplo global)
> **Qué es este documento:** reorganización *práctica* de `01-Modulo-1-LangGraph-Essentials.md` (que se conserva intacto en `_archivo/transcripciones-originales/`, con las transcripciones completas y el código original en inglés). La transcripción del vídeo de introducción está en `_archivo/redundantes/00-Bienvenida-anterior.md`.
> **Fuentes:** transcripciones oficiales, cuadernos del repositorio `langchain-ai/lca-langgraph-essentials` (carpeta `python/`) y, donde se indica con 📘, la documentación oficial o lo comprobado ejecutándolo.
> **Idioma del código:** comentarios, docstrings, *prompts* y mensajes al modelo en español de España (en el curso original los *prompts* están en inglés).
> **Requisito previo:** ninguno. Para profundizar después: el curso 4, *Introduction to LangGraph* (esta guía es la versión «Essentials»).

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

> ⚠️ **De notebook a script.** Se han quitado `from IPython.display import Image, display` y `display(Image(...draw_mermaid_png()))` (se sustituye por `print(graph.get_graph().draw_mermaid())`, que no necesita Internet; ver 1.3) y las importaciones que cada notebook trae pero no usa. Los fragmentos de una misma lección **se acumulan**: cada bloque dice de cuál depende. Los notebooks repiten nombres (`State`, `node_a`, `builder`, `graph`…) con contenido distinto en cada lección: si ejecutas varias lecciones en el mismo intérprete, **vuelve a ejecutar** las definiciones de la lección en la que estés.
>
> ⚠️ **Los bucles usan `input()`.** Los de las lecciones 3 a 5 esperan que **escribas** en la terminal (`b`, `c`, `q`…), igual que en el curso. En el ejemplo final hay versiones con entradas simuladas.

### Índice

| # | Lección | Qué aprenderás |
|---|---|---|
| – | [Introducción · ¿Por qué LangGraph?](#introducción--por-qué-langgraph) | Latencia, fiabilidad y respuestas variables; dónde encaja LangGraph |
| 1 | [Nodes: estado y nodos](#lección-1--nodes-estado-y-nodos) | `StateGraph`, estado, nodos, `START`/`END`, compilar, dibujar e invocar |
| 2 | [Edges: aristas y ejecución paralela](#lección-2--edges-aristas-y-ejecución-paralela) | *Super steps*, reductores, ramas paralelas, «el control sigue a las aristas, los datos no» |
| 3 | [Conditional Edges](#lección-3--conditional-edges) | `add_conditional_edges` y `Command(update, goto)` |
| 4 | [Memory: checkpointers](#lección-4--memory-checkpointers) | `InMemorySaver`, `thread_id` y persistencia del estado |
| 5 | [Interrupt: human in the loop](#lección-5--interrupt-human-in-the-loop) | `interrupt`, `Command(resume=…)` y un manejador de interrupciones |
| 6 | [Application: flujo de soporte por correo](#lección-6--application-flujo-de-soporte-por-correo) | Todo lo anterior en un flujo de estilo producción |
| – | [Archivos de Studio](#archivos-de-studio) | `langgraph.json` y el grafo de correo en Studio |
| – | [Resumen](#resumen-del-módulo-1) | Chuleta, trampas y checklist |
| – | [Ejemplo final integrador](#ejemplo-final-integrador-del-módulo-1) | Un programa con todo lo visto |

---

## 0 · Preparación específica del Módulo 1

| Necesidad | Para qué |
|---|---|
| Entorno y `.env` de la [Bienvenida](../00-Bienvenida-y-preparacion.md) | Base |
| `OPENAI_API_KEY` | **Solo** la Lección 6 y las demos de correo del ejemplo final (el curso usa `gpt-5-mini`) |
| (Opcional) `LANGSMITH_API_KEY` | Trazas del flujo de correo |
| (Opcional) `langgraph-cli` | Servir el grafo de correo en Studio (apartado «Archivos de Studio») |

Las **lecciones 1 a 5 no usan modelo ni claves**. En el ejemplo final, el flujo de correo funciona **también sin clave** (con un clasificador y un redactor de reglas que son adaptación nuestra; no están en el curso).

⚠️ **Coste.** Cada correo de la Lección 6 hace **dos llamadas** al modelo (clasificar y redactar). El vídeo no da cifras de coste.

⚠️ **Python.** El curso pide Python 3.11 a 3.13 (ver la [Bienvenida](../00-Bienvenida-y-preparacion.md)). Las pruebas de este trabajo se hicieron con Python 3.13; **no se han probado con Python 3.14**.

---

## Mapa mental del módulo

```
 ESTADO (State) ── el dato que fluye ───────────────►  TypedDict / dataclass / Pydantic     (L1)
 NODOS          ── funciones: estado → actualización ►  builder.add_node("a", node_a)         (L1)
 ARISTAS        ── el flujo de control
     ├─ estáticas ──────►  add_edge(A, B)   (paralelas si salen varias de un nodo)           (L2)
     ├─ reductor ───────►  Annotated[list[str], operator.add]  (cómo se combinan escrituras) (L2)
     └─ condicionales ──►  add_conditional_edges(...)   |   Command(update=…, goto=…)       (L3)
 MEMORIA        ── checkpointer + thread_id ───────►  compile(checkpointer=InMemorySaver())   (L4)
 INTERRUPCIONES ── interrupt(...)  ⇄  Command(resume=…)  (el nodo se REEJECUTA entero)      (L5)
 APLICACIÓN     ── todo junto ─────────────────────►  correo: leer → clasificar → (buscar ∥ ticket)
                                                       → redactar → revisión humana → enviar (L6)
```

---

## Introducción · ¿Por qué LangGraph?

**Objetivo:** entender qué problemas resuelve LangGraph y dónde encaja en el ecosistema. Este vídeo **no tiene notebook**: es el marco conceptual (la transcripción completa está en `_archivo/redundantes/00-Bienvenida-anterior.md`).

### Los tres retos de las aplicaciones con LLM

🎓 **Teoría.** LangGraph es un *framework* que proporciona un ***runtime* duradero** para agentes y aplicaciones de IA. El equipo identificó tres retos propios de las aplicaciones con LLM y cómo los aborda:

| Reto | Por qué ocurre | Qué ofrece LangGraph |
|---|---|---|
| **Latencia** | Los LLM tardan segundos (no milisegundos); los modelos de razonamiento, aún más | **Ejecución paralela** de tareas (con *N* tareas en paralelo, la latencia puede dividirse por *N*) y ***streaming*** (lo que más importa suele ser el tiempo hasta el primer *token*) |
| **Fiabilidad** | Un agente de larga duración puede fallar y repetirlo entero es caro y lento | ***Checkpointing***: guarda el estado en cada paso y una aplicación reiniciada reanuda donde lo dejó |
| **Respuestas variables** | Cada llamada produce un resultado distinto y los modelos se reemplazan con el tiempo | ***Human in the loop*** (suspende el agente a la espera de una persona) y trazado y evaluación con LangSmith |

### Dónde encaja

🎓 **Teoría.** LangGraph tiene varios componentes: un ***runtime*** subyacente y, encima, dos SDK de usuario. El que se estudia aquí es **`StateGraph`**, la interfaz de grafo conocida, que a menudo se llama simplemente «LangGraph». El soporte de LLM, herramientas y muchos otros componentes lo aporta **LangChain**. Tu aplicación se ejecuta encima, puede alojarse en **LangSmith Deployment**, y **Studio** y **LangSmith** dan depuración, evaluación y pruebas.

🎓 Este es **LangGraph *Essentials***: estados, nodos y aristas, y luego una aplicación completa. Para profundizar, el curso completo es *Introduction to LangGraph* (curso 4 de tu carpeta).

### 📌 Conceptos de la Introducción

| Concepto | Idea clave |
|---|---|
| *Runtime* duradero | Ejecuta el grafo y guarda su estado para poder reanudarlo |
| Paralelismo y *streaming* | Reducen la latencia (total y hasta el primer *token*) |
| *Checkpointing* | Resiliencia ante fallos: se reanuda desde el último paso |
| *Human in the loop* | El agente se suspende a la espera de una persona |
| `StateGraph` | La interfaz de grafo sobre el *runtime* de LangGraph |

---

## Lección 1 · Nodes: estado y nodos

**Objetivo:** definir el estado de un grafo, escribir un nodo como función, y construir, compilar, dibujar e invocar un `StateGraph` (Lab 1: un grafo con un solo nodo y una lista de cadenas `nlist`). Notebook original: `L1_nodes.ipynb`.

### 1.1 Estado, nodos y aristas

🎓 **Teoría.** LangGraph es muy flexible: puedes pensar en él como un **lenguaje de programación**. Sus componentes, por analogía:

| Componente | Qué es |
|---|---|
| **Estado** (*state*) | El dato que fluye por el grafo |
| **Nodos** (*nodes*) | Funciones que operan sobre los datos |
| **Aristas** (*edges*) | El flujo de control: estáticas o condicionales, en paralelo o en serie |
| ***Checkpointing*** | Persiste el estado (Lección 4) |
| **Interrupciones** | Detienen y reanudan el flujo (Lección 5) |

`StateGraph` tiene, como su nombre indica, **estado y un grafo**. Los propios **grafos no tienen estado** (*stateless*): el estado se suministra al invocarlos, el grafo lo actualiza y se devuelve. Al definir un grafo defines **primero el estado**, compartido por todos los nodos. Suele ser una estructura de datos de Python; el curso usa un **diccionario tipado** (`TypedDict`) con un único campo, una lista de cadenas. También puede ser una `dataclass` o un `BaseModel` de Pydantic.

💻 **Código** — `L1_nodes.ipynb`: importaciones y estado.

```python
from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    """Estado del grafo: una lista de cadenas SIN reductor (cada escritura sobrescribe)."""

    nlist: list[str]
```

🔍 **Qué ha pasado.** `State` es solo el contrato de datos: nombra los campos que viajan por el grafo. Todavía no hay grafo. `START` y `END` son **constantes** importadas de LangGraph que marcan el inicio y el final.

### 1.2 Un nodo es una función

🎓 **Teoría.** Al ejecutar, el *runtime* elige un nodo, le suministra el **estado actual**, lo ejecuta y **actualiza el estado** con lo que devuelve. El argumento principal del nodo es el estado y su salida es una **actualización** del estado (aquí, de la lista de cadenas).

💻 **Código** — depende del bloque anterior.

```python
def node_a(state: State) -> State:
    """Primer nodo: imprime el estado que recibe y devuelve una actualización.

    Args:
        state: estado actual del grafo.

    Returns:
        Actualización del estado: ``nlist`` pasa a contener solo la nota nueva.
    """
    print(f"el nodo a recibe {state['nlist']}")  # depuración: lo que ve el nodo al entrar
    note = "Hola mundo desde el nodo a"
    return State(nlist=[note])
```

🔍 **Qué ha pasado.** El nodo no modifica el estado «en el sitio»: **devuelve** lo que quiere cambiar. Como `nlist` no tiene reductor, ese valor **sobrescribirá** al anterior (lo verás en 1.4).

### 1.3 Construir, compilar y dibujar

🎓 **Teoría.** Se instancia `StateGraph` con el estado, se añaden los nodos con un nombre (aquí `"a"`), se añade una arista de `START` al nodo y otra del nodo a `END`, y se compila con `builder.compile()`. Para comprobar que el grafo es el esperado se usan las utilidades Mermaid: `draw_mermaid_png` (imagen en el notebook) o `draw_mermaid` (el texto Mermaid, que puedes pegar en el editor web de Mermaid o incrustar en tu web).

💻 **Código** — depende de 1.1 y 1.2.

```python
builder = StateGraph(State)
builder.add_node("a", node_a)       # nombre del nodo, función
builder.add_edge(START, "a")        # arista estática START → a
builder.add_edge("a", END)          # arista estática a → END
graph = builder.compile()

# El curso muestra la imagen con display(Image(graph.get_graph().draw_mermaid_png())).
# En un script imprimimos el texto Mermaid:
print(graph.get_graph().draw_mermaid())
```

⚠️ **`draw_mermaid_png()` necesita Internet.** 📘 Comprobado en el código de `langchain-core 1.7.0`: por defecto dibuja llamando al servicio web **mermaid.ink** (`MermaidDrawMethod.API`). Sin conexión (o detrás de un *proxy*) falla; `draw_mermaid()` es texto y no necesita nada.

### 1.4 Invocar el grafo

🎓 **Teoría.** Se invoca con un **estado inicial**. El *runtime* inicializa el estado de entrada a partir de `invoke`, se lo suministra a los nodos, ejecuta los nodos y estos actualizan el estado con su valor de retorno; al terminar, el grafo devuelve el **valor final del estado**.

💻 **Código** — depende de 1.3.

```python
initial_state = State(nlist=["Hola nodo a, ¿cómo estás?"])
print(graph.invoke(initial_state))
```

🔍 **Qué verás.** El nodo imprime lo que vio al entrar (el valor inicial) y el grafo devuelve `{'nlist': ['Hola mundo desde el nodo a']}`: la lista se **sobrescribió**, porque sin reductor la escritura de un nodo reemplaza el valor de la clave.

🎓 **Conclusiones del vídeo.** Todos los nodos comparten el mismo estado; el estado puede ser un diccionario tipado, una `dataclass` o un `BaseModel`; los nodos son solo funciones. **Para probar después:** añade otro nodo, modifica el mensaje del estado inicial e incluso añade otro valor al estado (no tiene por qué ser uno solo). Lo siguiente es el flujo de control.

### 📌 Conceptos de la Lección 1

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Estado | El dato compartido que fluye por el grafo; `TypedDict`, `dataclass` o Pydantic | `class State(TypedDict): nlist: list[str]` |
| Nodo | Función: recibe el estado y devuelve una **actualización** | `def node_a(state: State) -> State:` |
| `StateGraph` | Constructor del grafo sobre un estado | `builder = StateGraph(State)` |
| `START` / `END` | Constantes del inicio y el final | `builder.add_edge(START, "a")` |
| `compile()` | Convierte el constructor en un grafo ejecutable | `graph = builder.compile()` |
| `invoke` | Ejecuta con un estado inicial y devuelve el final | `graph.invoke(initial_state)` |
| Sin reductor | La escritura **sobrescribe** la clave | (ver 1.4) |
| Dibujar | Mermaid: texto (`draw_mermaid`) o imagen (`draw_mermaid_png`, necesita Internet) | `graph.get_graph().draw_mermaid()` |

---

## Lección 2 · Edges: aristas y ejecución paralela

**Objetivo:** distinguir aristas estáticas y condicionales, entender los *super steps* y usar un **reductor** para fusionar escrituras paralelas (Lab 2: grafo `A → (B→BB, C→CC) → D` con ejecución paralela de B y C). Notebook original: `L2_edges.ipynb`.

### 2.1 Aristas y *super steps*

🎓 **Teoría.** Una **arista** pasa el control de un nodo al siguiente.

- En el caso **serie**, al final del primer paso el *runtime* inicializa y ejecuta el segundo nodo.
- En el caso **paralelo**, varios nodos siguientes se ejecutan a la vez. Como se pueden ejecutar varios pasos simultáneamente, a estos pasos de nodo a nodo se les llama ***super steps***.
- Las aristas **estáticas** siempre se toman. Las **condicionales** (líneas discontinuas en los diagramas) permiten decidir: el control pasa a un nodo según una condición. Un caso especial de arista condicional es **MapReduce**: se crea un número variable de nodos posteriores y a cada uno se le pasa un valor único.

🎓 **Super step:** todos los nodos activos de un paso han terminado **y guardado sus valores en el estado** antes de continuar con el siguiente. El estado de entrada de un nodo es, por tanto, el resultado de **todas** las actualizaciones de los nodos del paso anterior.

¿Y si las ramas tienen **longitudes distintas**? Normalmente un nodo se activa cuando termina el nodo anterior, pero puedes **diferir** la ejecución para que se ejecute más tarde (el vídeo lo menciona; el ejemplo con código está en 2.4).

### 2.2 Reductores

🎓 **Teoría.** ¿Qué pasa cuando varios nodos devuelven una actualización de la **misma** clave (`nlist`)? Por defecto, **gana la última escritura** (como en el laboratorio 1). Para controlarlo existe la ***función reductora*** (*reducer*): el nombre viene de MapReduce, y define **cómo se combinan** varias escrituras sobre la misma clave. En el ejemplo los valores se **añaden** a la lista porque el reductor es `operator.add`. Puedes crear tus propios reductores. Se declara anotando la variable de estado con `Annotated`: el **primer argumento es el tipo** y el **segundo son los metadatos** que LangGraph usa para la operación del reductor.

💻 **Código** — `L2_edges.ipynb`: importaciones y estado con reductor.

```python
import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    """Estado con reductor: ``operator.add`` CONCATENA las listas devueltas por los nodos."""

    nlist: Annotated[list[str], operator.add]
```

🔍 **Qué ha pasado.** Es el mismo estado que en la Lección 1 con una diferencia: la anotación. Ahora, cuando dos nodos escriban `nlist` a la vez, ninguna escritura se pierde: las listas se **concatenan**.

### 2.3 Laboratorio: ramas paralelas

🎓 **Teoría.** El grafo tiene dos ramas (`b → bb` y `c → cc`) que parten de `a` y se unen en `d`. Cada nodo recibe el estado, imprime su nombre y su entrada, y devuelve su etiqueta como actualización de `nlist`.

💻 **Código** — depende de 2.2.

```python
def node_a(state: State) -> State:
    """Nodo ``a``: añade «A» a la lista."""
    print(f"Añado 'A' a {state['nlist']}")
    return State(nlist=["A"])


def node_b(state: State) -> State:
    """Nodo ``b``: añade «B» a la lista."""
    print(f"Añado 'B' a {state['nlist']}")
    return State(nlist=["B"])


def node_c(state: State) -> State:
    """Nodo ``c``: añade «C» a la lista."""
    print(f"Añado 'C' a {state['nlist']}")
    return State(nlist=["C"])


def node_bb(state: State) -> State:
    """Nodo ``bb``: añade «BB» a la lista."""
    print(f"Añado 'BB' a {state['nlist']}")
    return State(nlist=["BB"])


def node_cc(state: State) -> State:
    """Nodo ``cc``: añade «CC» a la lista."""
    print(f"Añado 'CC' a {state['nlist']}")
    return State(nlist=["CC"])


def node_d(state: State) -> State:
    """Nodo ``d``: añade «D» a la lista."""
    print(f"Añado 'D' a {state['nlist']}")
    return State(nlist=["D"])
```

💻 **Código** — construir, compilar, dibujar e invocar (depende del bloque anterior).

```python
builder = StateGraph(State)

# Nodos
builder.add_node("a", node_a)
builder.add_node("b", node_b)
builder.add_node("c", node_c)
builder.add_node("bb", node_bb)
builder.add_node("cc", node_cc)
builder.add_node("d", node_d)

# Aristas
builder.add_edge(START, "a")
builder.add_edge("a", "b")      # de a salen DOS aristas → b y c se ejecutan en paralelo
builder.add_edge("a", "c")
builder.add_edge("b", "bb")
builder.add_edge("c", "cc")
builder.add_edge("bb", "d")     # a d llegan dos aristas de la misma longitud
builder.add_edge("cc", "d")
builder.add_edge("d", END)

# Compilar y mostrar
graph = builder.compile()
print(graph.get_graph().draw_mermaid())

initial_state = State(nlist=["Cadena inicial:"])
print(graph.invoke(initial_state))
```

🔍 **Qué ha pasado** (desglose del vídeo):

| Super step | Nodos | Qué ven |
|---|---|---|
| 1 | `a` | Solo el estado inicial (es el primero) |
| 2 | `b` y `c` (en paralelo) | **El mismo estado:** por eso uno no pudo ejecutarse antes que el otro |
| 3 | `bb` y `cc` | Las actualizaciones de **ambos** `b` y `c` (y las de `a`) |
| 4 | `d` | El estado con todas las adiciones previas; añade «D» |

El grafo devuelve el estado final fusionado con las etiquetas de todos los nodos. ⚠️ **El orden en que aparecen `b` y `c` (y `bb` y `cc`) en la lista no está garantizado por el vídeo:** son paralelos.

🎓 **La idea clave del vídeo:** **las aristas definen el flujo de control, pero no controlan los datos a los que tienen acceso los nodos.** Cuando un nodo se ejecuta tiene acceso al estado **actual** del grafo, incluso si incluye valores escritos en ramas paralelas: `bb` ve lo que escribió `b`, pero también lo de `c`. **El control sigue a las aristas, los datos no.**

🎓 **Conclusiones del vídeo.** Al configurar el estado puedes usar un reductor para influir en cómo se acumula; con `add_edge` creas una ruta paralela; durante la ejecución, `b` y `c` corren en paralelo, el reductor fusiona lo que devuelve cada nodo y los resultados de ambos se guardan en el estado **antes** de iniciar `bb` y `cc`. **Para probar después:** añade un tercer camino paralelo y, en lugar de unirlos en `d`, haz que `bb` y `cc` pasen el control a `END`: ¿se siguen fusionando los valores?

### 2.4 📘 Ramas de distinta longitud: `defer` y listas de orígenes

🎓 **Teoría.** El vídeo menciona que se puede **diferir** la ejecución de un nodo. 📘 La documentación oficial lo describe así: con `defer=True` el nodo **no se ejecuta hasta que todas las tareas pendientes han terminado** (no solo las de las ramas que llegan a él). Y lo comprobamos ejecutándolo con `langgraph 1.2.17`.

💻 **Código** — independiente (define su propio estado). El grafo tiene ramas de longitud distinta: `a → b → bb → d` y `a → c → d`.

```python
import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph


class EstadoRamas(TypedDict):
    """Estado con reductor para observar cuántas veces se ejecuta ``d``."""

    nlist: Annotated[list[str], operator.add]


def crear_nodo(nombre: str):
    """Fabrica un nodo que imprime lo que ve y añade su nombre a la lista.

    Args:
        nombre: etiqueta que el nodo escribe en el estado.

    Returns:
        La función de nodo.
    """

    def nodo(state: EstadoRamas) -> EstadoRamas:
        print(f"[{nombre}] ve {state['nlist']}")
        return EstadoRamas(nlist=[nombre])

    return nodo


def construir(modo: str):
    """Construye el grafo de ramas desiguales.

    Args:
        modo: ``"separadas"`` (dos ``add_edge`` hacia ``d``), ``"lista"`` (``add_edge([...], "d")``)
            o ``"diferido"`` (``defer=True`` en ``d``).

    Returns:
        El grafo compilado.
    """
    builder = StateGraph(EstadoRamas)
    for nombre in ["a", "b", "bb", "c"]:
        builder.add_node(nombre, crear_nodo(nombre))
    builder.add_node("d", crear_nodo("d"), defer=(modo == "diferido"))
    builder.add_edge(START, "a")
    builder.add_edge("a", "b")
    builder.add_edge("a", "c")
    builder.add_edge("b", "bb")
    if modo == "lista":
        builder.add_edge(["bb", "c"], "d")   # d espera a las DOS ramas
    else:
        builder.add_edge("bb", "d")
        builder.add_edge("c", "d")
    builder.add_edge("d", END)
    return builder.compile()


for modo in ["separadas", "lista", "diferido"]:
    resultado = construir(modo).invoke(EstadoRamas(nlist=["ini"]))
    print(f"{modo}: {resultado['nlist']}  →  «d» se ejecutó {resultado['nlist'].count('d')} vez/veces\n")
```

🔍 **Qué ha pasado** (comprobado con `langgraph 1.2.17`):

| Modo | Resultado | Por qué |
|---|---|---|
| `separadas` | `d` se ejecuta **dos veces** | `c → d` activa `d` en el super step 3 y `bb → d` lo vuelve a activar en el 4 |
| `lista` (`add_edge(["bb", "c"], "d")`) | **una vez** | `d` espera a que terminen **las dos** ramas |
| `diferido` (`defer=True`) | **una vez** | `d` espera a que no quede nada pendiente |

⚠️ **Trampa.** Dos `add_edge` hacia el mismo nodo **no** significan «espera a los dos» si las ramas tienen longitudes distintas. En el grafo del laboratorio 2 (y en el de la Lección 6) funciona porque las dos ramas miden **lo mismo**. Las líneas de nodos que corren en paralelo pueden aparecer mezcladas en la salida.

### 📌 Conceptos de la Lección 2

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Arista estática | Siempre se toma | `builder.add_edge("a", "b")` |
| Arista condicional | El control pasa a un nodo según una condición (Lección 3) | `add_conditional_edges` |
| Ejecución paralela | Varias aristas salen de un nodo | `add_edge("a","b")` + `add_edge("a","c")` |
| *Super step* | Todos los nodos activos terminan y guardan su estado antes del siguiente | – |
| Reductor | Define cómo se combinan varias escrituras sobre la misma clave | `Annotated[list[str], operator.add]` |
| `Annotated` | 1.º argumento: tipo; 2.º: metadatos con el reductor | – |
| «El control sigue a las aristas, los datos no» | Un nodo ve **todo** el estado actual, también lo escrito por ramas paralelas | – |
| 📘 `defer=True` | Retrasa un nodo hasta que no queden tareas pendientes | `builder.add_node("d", node_d, defer=True)` |
| 📘 Lista de orígenes | El nodo espera a **todos** los orígenes | `builder.add_edge(["bb", "c"], "d")` |

---

## Lección 3 · Conditional Edges

**Objetivo:** ramificar dinámicamente con `add_conditional_edges` y una función de arista, o con un `Command(update=…, goto=…)` devuelto por el nodo (Lab 3: bucle interactivo con entrada `b`, `c` o `q`). Notebook original: `L3-L4_cedges_memory.ipynb` (comparte notebook con la Lección 4).

### 3.1 Aristas condicionales con una función

🎓 **Teoría.** En el laboratorio anterior las aristas eran **estáticas**; ahora el grafo decide **dinámicamente** qué arista tomar. Hay tres nodos: `a` (que aquí solo retorna, **sin actualizar el estado**), `b` y `c` (que añaden su etiqueta). Una **función de arista condicional** recibe el estado y devuelve una cadena: **el nodo al que bifurcar**. Su tipo de retorno es un `Literal` con `"b"`, `"c"` o `END` (la constante importada de LangGraph, la etiqueta reservada para el nodo final). La lógica toma el **último valor escrito** en el estado: `"b"` → nodo `b`; `"c"` → nodo `c`; `"q"` → `END`; cualquier otra cosa → `END` (un *catch-all*). Se registra con `add_conditional_edges`.

⚠️ En el vídeo, **antes** de añadir la arista condicional el grafo se dibuja «raro», porque no hay ninguna arista estática desde o hacia `b` y `c`. Al añadirla, las aristas condicionales se identifican y dibujan bien.

💻 **Código** — `L3-L4_cedges_memory.ipynb`: estado, nodos y función de arista.

```python
import operator
from typing import Annotated, Literal, TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    """Estado con reductor: las órdenes del usuario se acumulan."""

    nlist: Annotated[list[str], operator.add]


def node_a(state: State) -> State:
    """Nodo ``a``: solo retorna; la decisión la toma la arista condicional.

    Args:
        state: estado actual.

    Returns:
        Un diccionario vacío (no actualiza el estado).
    """
    return {}


def node_b(state: State) -> State:
    """Nodo ``b``: añade «B»."""
    return State(nlist=["B"])


def node_c(state: State) -> State:
    """Nodo ``c``: añade «C»."""
    return State(nlist=["C"])


def conditional_edge(state: State) -> Literal["b", "c", END]:
    """Función de arista condicional: lee la última orden y devuelve el siguiente nodo.

    Args:
        state: estado actual.

    Returns:
        ``"b"``, ``"c"`` o ``END`` (con ``"q"`` o con cualquier otro valor).
    """
    select = state["nlist"][-1]
    if select == "b":
        return "b"
    elif select == "c":
        return "c"
    elif select == "q":
        return END
    else:
        return END
```

💻 **Código** — construir y dibujar (depende del bloque anterior).

```python
builder = StateGraph(State)

# Nodos
builder.add_node("a", node_a)
builder.add_node("b", node_b)
builder.add_node("c", node_c)

# Aristas: solo las estáticas; de «a» a b/c/END decide la función condicional
builder.add_edge(START, "a")
builder.add_edge("b", END)
builder.add_edge("c", END)
builder.add_conditional_edges("a", conditional_edge)

# Compilar y mostrar
graph = builder.compile()
print(graph.get_graph().draw_mermaid())
```

💻 **Código** — probarlo con una orden y con un bucle (**interactivo**: escribe `b`, `c` o `q`).

```python
user = input("b, c o q para salir: ")
input_state = State(nlist=[user])
print(graph.invoke(input_state))
```

```python
while True:
    user = input("b, c o q para salir: ")
    print(user)
    input_state = State(nlist=[user])
    result = graph.invoke(input_state)
    print(result)
    if result["nlist"][-1] == "q":
        print("salir")
        break
```

🔍 **Qué verás.** Con `b` el grafo va al nodo `b` y termina; con `c`, al nodo `c`; con `q` (o cualquier otra cosa) **va directamente a `END`** sin visitar ningún nodo. ⚠️ La comparación es **sensible a mayúsculas** (`select == "b"`): una `B` mayúscula cae en el *catch-all* y termina. ⚠️ Y **cada `invoke` empieza de cero**: el bucle no recuerda la orden anterior (de eso trata la Lección 4).

### 3.2 `Command`: el nodo decide

🎓 **Teoría.** Otra forma de bifurcar son los tipos de comando integrados: **`Command`**. En lugar de usar una función de arista, es el **propio nodo** quien elige el siguiente nodo: la lógica de selección vive en `node_a` y, en vez de devolver solo un valor que actualiza el estado, devuelve un **comando** con dos propiedades: **`update`** (actualiza el estado, como antes) y **`goto`** (a qué nodo saltar). Aquí el estado se actualiza **duplicando el último valor**. Ya no hace falta la función de arista condicional: si se quita esa línea de código, las aristas se dibujan igual.

Tres detalles que remarca el vídeo:

- El valor de `goto` **solo se comprueba en tiempo de ejecución**: hay que cuidar que la cadena coincida con el nombre de los nodos.
- `goto` **también puede ser una lista** de nodos y funciona igual.
- La anotación del tipo de retorno (`Command[Literal["b", "c", END]]`) **no afecta al funcionamiento**, pero permite que el paquete de dibujo cree un dibujo exacto. Sin ella el grafo se ejecuta igual pero **no se dibuja bien**. 📘 La documentación oficial lo confirma: la anotación «le dice a LangGraph que `node_a` puede navegar a `node_b` y `node_c`».

💻 **Código** — sustituye al `node_a` anterior (depende del estado, `node_b` y `node_c` de 3.1).

```python
from langgraph.types import Command


def node_a(state: State) -> Command[Literal["b", "c", END]]:
    """Nodo ``a`` con ``Command``: actualiza el estado Y decide el siguiente nodo.

    La anotación del retorno no cambia la ejecución, pero permite dibujar bien el grafo.

    Args:
        state: estado actual.

    Returns:
        Un ``Command`` con ``update`` (repite la última orden) y ``goto`` (lista con el destino).
    """
    select = state["nlist"][-1]
    if select == "b":
        next_node = "b"
    elif select == "c":
        next_node = "c"
    elif select == "q":
        next_node = END
    else:
        next_node = END

    return Command(
        update=State(nlist=[select]),
        goto=[next_node],
    )


builder = StateGraph(State)
builder.add_node("a", node_a)
builder.add_node("b", node_b)
builder.add_node("c", node_c)
builder.add_edge(START, "a")
builder.add_edge("b", END)
builder.add_edge("c", END)
# Sin add_conditional_edges: el Command ya decide el destino
graph = builder.compile()
print(graph.get_graph().draw_mermaid())
```

💻 **Código** — el bucle de prueba (**interactivo**; el mismo de antes).

```python
while True:
    user = input("b, c o q para salir: ")
    print(user)
    input_state = State(nlist=[user])
    result = graph.invoke(input_state)
    print(result)
    if result["nlist"][-1] == "q":
        print("salir")
        break
```

🔍 **Qué verás.** Con `b` el resultado es `{'nlist': ['b', 'b', 'B']}`: la entrada, la repetición que añade `update` (el reductor **añade**, no sustituye) y la `'B'` del nodo `b`. Con `q` o con cualquier otra cosa, `goto` apunta a `END` y el resultado es `['q', 'q']`. Ambos métodos son válidos: **usa el que prefieras**.

🎓 **Conclusiones del vídeo.** Puedes añadir aristas condicionales con una función que recibe el estado y decide el siguiente nodo; o usar `Command` en el `return` de los nodos para actualizar el estado con `update` y la ruta con `goto`. **Para probar después:** varía la cadena de entrada para cambiar la ruta y experimenta con `add_conditional_edges` y con `Command`. Lo siguiente: la memoria con *checkpointers*.

### 📌 Conceptos de la Lección 3

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Función de arista condicional | Recibe el estado y devuelve el nombre del siguiente nodo | `def conditional_edge(state) -> Literal["b","c",END]` |
| `add_conditional_edges` | Registra la función en un nodo origen | `builder.add_conditional_edges("a", conditional_edge)` |
| `Command` | El nodo actualiza el estado **y** elige el destino | `Command(update=…, goto=…)` |
| `goto` | Nombre del nodo (o lista de nombres); se valida **al ejecutar** | `goto=[next_node]` |
| Anotación `Command[Literal[...]]` | No afecta a la ejecución; hace falta para **dibujar** bien | `-> Command[Literal["b","c",END]]` |
| *Catch-all* | Rama final que atrapa cualquier valor inesperado | `else: return END` |

---

## Lección 4 · Memory: checkpointers

**Objetivo:** persistir el estado **entre invocaciones** con un *checkpointer* y un `thread_id` (Lab 4: ampliación del laboratorio 3 con el **mismo notebook**, `L3-L4_cedges_memory.ipynb`; las celdas de memoria están al final).

### 4.1 Qué es un *checkpointer*

🎓 **Teoría.** Ya has visto los nodos ejecutarse en secuencia, paso a paso (los *super steps*), con el estado compartido por todo el grafo: se suministra a los nodos al inicio de un super step y estos lo actualizan al final. Ahora se añade la **persistencia** para conservar el estado **entre ejecuciones**:

| Concepto | Qué es |
|---|---|
| ***Checkpointer*** | Guarda el estado en un almacenamiento más persistente **al final de cada paso**: una instantánea (*checkpoint*) del estado en ese punto |
| ***Thread*** (hilo) | La **colección de checkpoints** a lo largo del tiempo: el historial completo del estado en cada paso de la ejecución |

Beneficios (los cuatro del vídeo): **recuperarse de fallos** (si un nodo falla, se restaura el estado y se reanuda sin perder progreso); **volver a un punto anterior** (si un agente de larga duración se pierde, retrocedes a un punto sano); **estado persistente** (se conserva aunque el grafo no se esté ejecutando); y **reanudar en cualquier paso** (si la ejecución de un nodo se suspende, se retoma donde se dejó: lo verás con las interrupciones).

LangGraph ofrece **tres implementaciones** de serie: **`InMemorySaver`** (en memoria; la más sencilla, la que usa el curso), **`SqliteSaver`** y **`PostgresSaver`** (en esas bases de datos).

📘 **Ampliación oficial.** La documentación de persistencia recuerda que `InMemorySaver` guarda los *checkpoints* en RAM: **al reiniciar el proceso se pierden todos**. Recomienda un *checkpointer* persistente para producción: `PostgresSaver` (PostgreSQL) y describe `SqliteSaver` como almacenamiento local en archivo para desarrollo.

### 4.2 Añadir memoria al grafo

🎓 **Teoría.** Con el grafo de la Lección 3 (en cada iteración del bucle el valor anterior **no se conservaba**) basta con: instanciar el *checkpointer*, fijar un `thread_id` en la configuración (esa estructura de diccionario con la clave `configurable` es **cómo se pasa una configuración a un grafo**; el `thread_id` es arbitrario, aquí `"1"`) y **compilar el grafo con el *checkpointer***. Mientras uses el **mismo `thread_id`**, el estado persiste entre ejecuciones.

💻 **Código** — `L3-L4_cedges_memory.ipynb`: depende de la **versión con `Command`** de la Lección 3 (`State`, `node_a`, `node_b`, `node_c` y `builder`).

```python
from langgraph.checkpoint.memory import InMemorySaver

memory = InMemorySaver()
config = {"configurable": {"thread_id": "1"}}

# Se compila de nuevo el MISMO constructor, ahora con el checkpointer
graph = builder.compile(checkpointer=memory)
```

💻 **Código** — el bucle (**interactivo**): ahora se pasa también la `config`.

```python
while True:
    user = input("b, c o q para salir: ")
    input_state = State(nlist=[user])
    result = graph.invoke(input_state, config)
    print(result)
    if result["nlist"][-1] == "q":
        print("salir")
        break
```

🔍 **Qué verás.** Si escribes `b`, luego `c`, luego `b` otra vez y luego `q`, el estado **se acumula** entre iteraciones del bucle: cada resultado contiene las órdenes anteriores. Ahora el grafo tiene memoria.

🎓 **Conclusiones del vídeo.** Al configurar la memoria se instancia un *checkpointer* (aquí `InMemorySaver`, pero hay muchas opciones); al construir el grafo se compila con él; y al ejecutar se invoca con el `thread_id` en la configuración. **Para probar después:** ejecuta el grafo y observa la acumulación; mira qué pasa si usas un `thread_id` **distinto** y luego vuelves a un `thread_id` antiguo.

### 4.3 📘 Inspeccionar los hilos y los *checkpoints*

🎓 **Teoría.** El vídeo propone probar otro `thread_id` y volver al antiguo, y habla de «volver a un punto anterior». Este bloque no es del curso: usa dos métodos del grafo compilado para **ver** lo que hay guardado.

💻 **Código** — depende de 4.2 (usa `graph` y `config`).

```python
# Estado actual del hilo «1»
print(graph.get_state(config).values)

# Todos los checkpoints del hilo, del MÁS RECIENTE al más antiguo
for checkpoint in graph.get_state_history(config):
    print(checkpoint.next, checkpoint.values)

# Un hilo nuevo no hereda nada...
otro_hilo = {"configurable": {"thread_id": "2"}}
print(graph.invoke(State(nlist=["b"]), otro_hilo))

# ...y el hilo «1» sigue exactamente donde estaba
print(graph.invoke(State(nlist=["c"]), config))
```

🔍 **Qué verás.** `get_state_history` devuelve una instantánea **por paso** (`next` indica el nodo pendiente; vacío al final). Comprobado ejecutándolo con `langgraph 1.2.17`: el orden es del más reciente al más antiguo.

### 📌 Conceptos de la Lección 4

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| *Checkpointer* | Guarda una instantánea del estado al final de cada paso | `InMemorySaver()` |
| *Thread* | Colección de checkpoints de una conversación o ejecución | `{"configurable": {"thread_id": "1"}}` |
| Compilar con memoria | Activa la persistencia | `builder.compile(checkpointer=memory)` |
| Mismo `thread_id` | El estado persiste entre invocaciones | `graph.invoke(input_state, config)` |
| Implementaciones | `InMemorySaver`, `SqliteSaver`, `PostgresSaver` | – |
| 📘 `InMemorySaver` | RAM: se pierde al reiniciar el proceso | – |
| 📘 `get_state` / `get_state_history` | Ver el estado actual y los checkpoints de un hilo | `graph.get_state(config)` |

---

## Lección 5 · Interrupt: human in the loop

**Objetivo:** pausar un grafo con `interrupt(...)`, reanudarlo con `Command(resume=...)` y escribir un **manejador de interrupciones** (Lab 5: un valor ilegal lanza una interrupción; «continue» lleva a `b`). Notebook original: `L5_interrupt.ipynb`.

### 5.1 Por qué interrumpir

🎓 **Teoría.** Hasta ahora, en el bucle, se llamaba al grafo, se ejecutaba y se volvía al *runtime* de Python. Pero a veces el grafo necesita **leer entrada externa durante la ejecución**: un buen ejemplo es pedir **aprobación humana** antes de ejecutar una herramienta o de escribir en una base de datos. Una respuesta humana puede tardar, así que lo ideal es que la operación se **suspenda** mientras esperas y se **reanude** cuando llegue la información. Para eso sirve **`interrupt`**: pausa el grafo y continúa al reanudar. Guardar y restaurar es posible gracias al *checkpointer* (Lección 4).

### 5.2 Un nodo con `interrupt`

🎓 **Teoría.** Se usa el grafo de los dos laboratorios anteriores con tres cambios en el nodo `a`: un `print` al inicio (solo depuración, para ver cuándo se ejecuta), y, en lugar del *catch-all* hacia `END`, ante un valor **ilegal** se **lanza un `interrupt`** (importado de `langgraph.types`). Cuando se alcanza esa línea el grafo se detiene y devuelve el mensaje («Entrada inesperada» y el valor). Al reanudar, **el resultado se pone en la variable `admin`**: si es `"continue"` el siguiente nodo es `b` (y luego `END`); si no, directamente `END`.

💻 **Código** — `L5_interrupt.ipynb`: *checkpointer*, estado, nodos y grafo.

```python
import operator
from typing import Annotated, Literal, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

memory = InMemorySaver()
config = {"configurable": {"thread_id": "1"}}


class State(TypedDict):
    """Estado con reductor: las órdenes se acumulan."""

    nlist: Annotated[list[str], operator.add]


def node_a(state: State) -> Command[Literal["b", "c", END]]:
    """Nodo ``a``: enruta según la última orden y PIDE AYUDA humana si no la reconoce.

    Args:
        state: estado actual.

    Returns:
        Un ``Command`` con la actualización del estado y el destino.
    """
    print("Entro en el nodo 'a'")  # solo depuración: se verá que se REEJECUTA al reanudar
    select = state["nlist"][-1]
    if select == "b":
        next_node = "b"
    elif select == "c":
        next_node = "c"
    elif select == "q":
        next_node = END
    else:
        admin = interrupt(f"Entrada inesperada '{select}'")  # pausa; devuelve el valor del resume
        print(admin)
        if admin == "continue":
            next_node = "b"
        else:
            next_node = END
            select = "q"

    return Command(
        update=State(nlist=[select]),
        goto=next_node,
    )


def node_b(state: State) -> State:
    """Nodo ``b``: añade «B»."""
    return State(nlist=["B"])


def node_c(state: State) -> State:
    """Nodo ``c``: añade «C»."""
    return State(nlist=["C"])


builder = StateGraph(State)
builder.add_node("a", node_a)
builder.add_node("b", node_b)
builder.add_node("c", node_c)
builder.add_edge(START, "a")
builder.add_edge("b", END)
builder.add_edge("c", END)

graph = builder.compile(checkpointer=memory)
```

🔍 **Qué ha pasado.** Es el grafo de la Lección 3 con tres diferencias: el `print` de entrada, la rama `else` que llama a `interrupt(...)` y el *checkpointer* al compilar. Sin él no hay dónde guardar el estado de un grafo pausado.

### 5.3 El manejador de interrupciones

🎓 **Teoría.** Si se invoca el grafo con una entrada ilegal y se imprime el resultado, se ve que el `print` se ejecutó pero el resultado incluye además la clave **`__interrupt__`**: una **lista** con la interrupción lanzada (su valor es el mensaje) y un **ID**. Lo que falta es decirle al grafo **cómo manejarla**: si `__interrupt__` está en el resultado, se extrae el mensaje, se pide una entrada al humano y se forma una respuesta con `Command` indicando la propiedad **`resume`**; finalmente se invoca el grafo con esa respuesta **y la misma `config`** (para que el grafo restaure el estado, debe invocarse con el mismo `thread_id`).

💻 **Código** — el bucle con el manejador (**interactivo**): escribe `p`, y cuando pida respuesta, escribe `continue`.

```python
while True:
    user = input("b, c o q para salir: ")
    input_state = State(nlist=[user])
    result = graph.invoke(input_state, config)

    if "__interrupt__" in result:
        print(f"Interrupción: {result}")
        msg = result["__interrupt__"][-1].value
        print(msg)
        human = input(f"\n{msg}: ")

        human_response = Command(
            resume=human
        )
        result = graph.invoke(human_response, config)

    if result["nlist"][-1] == "q":
        print("salir")
        break
```

🔍 **Qué verás.** Con `p`: se imprime «Entro en el nodo 'a'», se lanza la interrupción («Entrada inesperada 'p'») y se te pide una entrada. Con `continue`, el grafo sigue al nodo `b` y el bucle empieza otra iteración. Escribe `q` para salir.

🎓 **Tres cosas que explica el vídeo al mirar los `print`:**

| Observación | Por qué |
|---|---|
| Al reanudar, el nodo **se reejecutó desde el principio** («Entro en el nodo» sale otra vez) | Los nodos pueden ser grandes; durante la interrupción se quiere poner el nodo **fuera de línea**, y reanudar a mitad exigiría mantener vivo todo el estado intermedio |
| ¿No volverá a saltar el `interrupt`? | LangGraph **guarda en *checkpoint* las respuestas** y las suministra cuando encuentra una interrupción ya vista; por eso puede haber **varios `interrupt` seguidos** y lleva la cuenta de en cuál estás |
| `__interrupt__` es una **lista** | Un grafo puede lanzar **varias** interrupciones a la vez (p. ej., dos nodos paralelos que lanzan ambos un `interrupt`) |

⚠️ **Por eso el `interrupt` conviene ponerlo al principio del nodo** (el código anterior se reejecuta al reanudar): lo verás en la Lección 6.

🎓 **Conclusiones del vídeo.** Se añade un `interrupt` en la lógica del nodo y un manejador para gestionarlo; al invocarse, la operación se pausa y el grafo devuelve un valor en el campo de interrupción; al invocar con un `Command` que contiene `resume`, ese valor vuelve al grafo y la operación continúa. **Para probar después:** devuelve datos más complejos en el `resume` e incluso añade interrupciones adicionales para confirmar el comportamiento de repetición.

### 5.4 📘 Reglas de las interrupciones

🎓 **Teoría.** La documentación oficial de interrupciones añade condiciones que el vídeo no menciona. Las dos primeras se comprobaron **ejecutándolas** (`langgraph 1.2.17`); el resto es lo que dice la documentación.

| Regla | Detalle |
|---|---|
| **`thread_id` obligatorio con *checkpointer*** | Comprobado: `invoke` sin `thread_id` lanza `ValueError: Checkpointer requires one or more of the following 'configurable' keys: thread_id, checkpoint_ns, checkpoint_id` |
| **El `thread_id` tiene que ser el mismo** | Comprobado: reanudar con `Command(resume=…)` en **otro** hilo no reanuda nada: el grafo arranca de nuevo con el estado vacío y vuelve a pedir la interrupción |
| **No envuelvas `interrupt` en un `try/except` desnudo** | La documentación avisa de que captura la excepción de pausa. Comprobado: con `except Exception` se capturó una `GraphInterrupt` y el nodo **nunca se pausó** |
| **No cambies el orden ni te saltes `interrupt` de un nodo** | Los valores de reanudación se asocian **por posición** |
| **Efectos secundarios antes del `interrupt`: idempotentes** | Se repiten al reanudar (el nodo se reejecuta entero); lo no repetible va **después** del `interrupt` o en otro nodo |
| **Valores serializables** | El valor que pasa a `interrupt` y el del `resume` deben ser serializables a JSON |
| Varias interrupciones a la vez | Al reanudarlas en una sola llamada, la documentación indica asociar el **ID** de cada interrupción a su valor (no probado aquí) |

📘 Nota de versión: la documentación actual recomienda `stream_events(..., version="v3")` para leer las interrupciones, aunque aclara que `graph.invoke(...)` sigue devolviéndolas en `result["__interrupt__"]` (es lo que usa el curso).

### 📌 Conceptos de la Lección 5

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| `interrupt` | Pausa el grafo y espera una entrada externa | `admin = interrupt("mensaje")` |
| `__interrupt__` | Clave del resultado: **lista** con el valor y el ID de cada interrupción | `result["__interrupt__"][-1].value` |
| `Command(resume=…)` | Reanuda el grafo; el valor llega a la variable que recibe `interrupt` | `graph.invoke(Command(resume=human), config)` |
| Manejador de interrupciones | Si hay `__interrupt__`, pregunta y reanuda | `if "__interrupt__" in result:` |
| Mismo `thread_id` | Imprescindible para restaurar el estado al reanudar | `graph.invoke(…, config)` |
| Reejecución del nodo | Al reanudar, el nodo vuelve a empezar; las respuestas previas se reutilizan | – |
| *Interrupt* al principio | Evita repetir código al reanudar | (ver Lección 6) |

---

## Lección 6 · Application: flujo de soporte por correo

**Objetivo:** reunir estado, nodos, aristas, memoria e interrupciones en un flujo **de estilo producción** (Lab 6: tutorial acumulativo). Notebook original: `L6_EmailAgent.ipynb`; también se puede ejecutar en Studio (apartado siguiente).

### 6.1 Qué vamos a construir

🎓 **Teoría.** Un agente que **ingiere correos en bruto** y los **clasifica**; después, **en paralelo**, busca respuestas en la documentación interna y **crea un ticket** de error en el sistema de seguimiento; luego **redacta una respuesta** para el remitente y, según la clasificación, pide **revisión humana** del borrador o lo **envía** de inmediato.

```
 START ─► read_email ─► classify_intent ─┬─► search_documentation ─┐
                                         │                         ├─► write_response ──┬─► human_review ─┬─► send_reply ─► END
                                         └─► bug_tracking ─────────┘   (Command)        │   (interrupt)   └─► END (rechazado)
                                                                                         └─► send_reply ─► END
```

### 6.2 El estado: un contrato claro

🎓 **Teoría.** Se define el estado **primero**, porque ayuda a fijar un **contrato claro** para entradas, intermedios y salidas. Cada clave sale de un nodo:

| Nodo | Claves del estado |
|---|---|
| `read_email` | `email_content`, `sender_email`, `email_id` (el ID es una cadena aquí, pero podría ser un identificador único) |
| `classify_intent` | `classification`: un `TypedDict` **aparte** (`EmailClassification`), por ser algo más complejo; `intent` (`question`, `bug`, `billing`, `feature` o, si no encaja, `complex`), `urgency` (`low`, `medium`, `high`, `critical`), `topic` y `summary` |
| `bug_tracking` | `ticket_id`: solo una referencia (el sistema de errores se gestiona en otro sitio y el agente consulta una API) |
| `search_documentation` | `search_results` (lista de cadenas: fragmentos recuperados) y `customer_history` (datos del cliente; sirve para que el LLM entienda interacciones previas: si un cliente escribe varias veces, probablemente interese elevar la urgencia) |
| `write_response` | `draft_response` |

🎓 **No hay reductores** en este estado, a propósito: la funcionalidad central se limita a **un solo correo** (no importan los correos ni los borradores anteriores), así que basta el reductor por defecto, que **reemplaza** el valor.

💻 **Código** — `L6_EmailAgent.ipynb`: importaciones y estado.

```python
import uuid
from typing import Literal, TypedDict

from dotenv import load_dotenv

load_dotenv()  # lee OPENAI_API_KEY (y, si quieres, LANGSMITH_*) del .env


class EmailClassification(TypedDict):
    """Resultado de clasificar un correo (esquema aparte para no complicar el estado principal)."""

    intent: Literal["question", "bug", "billing", "feature", "complex"]
    urgency: Literal["low", "medium", "high", "critical"]
    topic: str
    summary: str


class EmailAgentState(TypedDict):
    """Estado del agente de correo (sin reductores: solo importa un correo)."""

    # Datos en bruto del correo
    email_content: str
    sender_email: str
    email_id: str

    # Resultado de la clasificación
    classification: EmailClassification | None

    # Seguimiento de errores
    ticket_id: str | None

    # Resultados de búsqueda en bruto
    search_results: list[str] | None
    customer_history: dict | None

    # Contenido generado
    draft_response: str | None
```

### 6.3 Los nodos

🎓 **Teoría.** Cada nodo devuelve **actualizaciones mínimas** del estado, o un `Command` para enrutar al siguiente paso en el caso de las aristas condicionales.

**`read_email` y `classify_intent`.** En producción, `read_email` extraería y analizaría el correo con lógica de aplicación; aquí hace `pass` porque el correo se pasa directamente al agente. `classify_intent` crea un **LLM estructurado**: `with_structured_output` **automatiza el enlazado de un esquema a un modelo y el parseo de la salida** para que se ajuste a él. Se le pasa `EmailClassification` y el modelo responde con un diccionario con `intent`, `urgency`, `topic` y `summary`. El *prompt* repite las claves aunque el esquema ya las exige: es buena práctica ser muy claro cuando se pide una tarea algo complicada.

💻 **Código** — depende de 6.2. Necesita `OPENAI_API_KEY`.

```python
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

# Modelo del curso. Alternativa con DeepSeek (no probada):
#   from langchain.chat_models import init_chat_model
#   llm = init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)
llm = ChatOpenAI(model="gpt-5-mini")


def read_email(state: EmailAgentState) -> EmailAgentState:
    """Extrae y analiza el contenido del correo (en el curso no hace nada: el correo ya llega separado).

    Args:
        state: estado con los campos del correo.

    Returns:
        ``None``: no hay actualización de estado.
    """
    pass


def classify_intent(state: EmailAgentState) -> EmailAgentState:
    """Usa el LLM para clasificar la intención y la urgencia del correo.

    Args:
        state: estado con ``email_content`` y ``sender_email``.

    Returns:
        Actualización con ``classification``.
    """
    # LLM estructurado: devuelve un diccionario con las claves de EmailClassification
    structured_llm = llm.with_structured_output(EmailClassification)

    classification_prompt = f"""
    Analiza este correo de un cliente y clasifícalo:

    Correo: {state['email_content']}
    De: {state['sender_email']}

    Devuelve la clasificación con intención (intent), urgencia (urgency), tema (topic) y resumen (summary).
    Escribe el tema y el resumen en español de España.
    """

    # Respuesta estructurada directamente como diccionario
    classification = structured_llm.invoke(classification_prompt)

    # Se guarda la clasificación como un único diccionario en el estado
    return {"classification": classification}
```

🔍 **Qué ha pasado.** El nodo devuelve **solo** la clave que le toca. Las demás las ponen otros nodos.

**`search_documentation` y `bug_tracking`.** `search_documentation` obtiene la clasificación del estado (la fijó el nodo anterior) y construye una consulta con intención y tema; aquí iría la lógica de búsqueda real y se devuelven tres resultados arbitrarios. Todo va en un `try/except` porque el agente debe ser **robusto**: puede ejecutarse mucho tiempo y no debe caer por un error. El error se captura **como cadena** y se devuelve en los resultados de búsqueda: así el LLM, al redactar, ve que hubo un error al recuperar de la base de datos y, potencialmente, se podría **codificar lógica para reenrutar** al nodo de búsqueda y reintentar. `bug_tracking` ilustra la **separación de responsabilidades**: en producción llamaría a una API de seguimiento que devolvería un ticket; aquí se genera un UUID y se guarda la referencia.

💻 **Código** — depende de 6.2.

```python
class SearchAPIError(Exception):
    """Error del buscador de documentación (el notebook lo nombra pero no lo define)."""


def search_documentation(state: EmailAgentState) -> EmailAgentState:
    """Busca en la base de conocimiento información relevante.

    Args:
        state: estado con la clasificación.

    Returns:
        Actualización con ``search_results``: resultados en bruto, o el mensaje de error.
    """
    # Se construye la consulta a partir de la clasificación
    classification = state.get("classification", {})
    query = f"{classification.get('intent', '')} {classification.get('topic', '')}"

    try:
        # Aquí iría la lógica de búsqueda real
        search_results = [
            "--Resultado_de_busqueda_1--",
            "--Resultado_de_busqueda_2--",
            "--Resultado_de_busqueda_3--",
        ]
    except SearchAPIError as e:
        # Errores recuperables: se guarda el error y se continúa
        search_results = [f"Búsqueda no disponible temporalmente: {str(e)}"]

    return {"search_results": search_results}  # resultados en bruto o error


def bug_tracking(state: EmailAgentState) -> EmailAgentState:
    """Crea (simula) un ticket en el sistema de seguimiento de errores.

    Args:
        state: estado actual.

    Returns:
        Actualización con ``ticket_id``.
    """
    # Aquí se crearía el ticket en tu sistema de seguimiento
    ticket_id = f"BUG_{uuid.uuid4()}"

    return {"ticket_id": ticket_id}
```

⚠️ **Dos fallos del notebook, corregidos aquí.** El notebook captura `SearchAPIError` **sin definirla** (si saltara esa rama daría `NameError`) y escribe `str[e]` (con corchetes: `TypeError`) en lugar de `str(e)`. Con el código tal cual, la rama de error **nunca se ejecuta**, porque el `try` no falla; por eso no se nota. En el ejemplo final hay una demo (`error`) que fuerza el fallo para ver la rama funcionando.

**`write_response`.** Devuelve un `Command` que va a `human_review` o a `send_reply`: la anotación del retorno sirve para que la biblioteca de dibujo sepa que hay una arista condicional hacia ambos y las renderice bien (no afecta a la ejecución). Construye `context_sections` con los resultados en bruto y el historial, formateados como una lista de puntos, para que el LLM tenga **todo el contexto**. En el *prompt* de redacción incluye la intención y la urgencia **con valores por defecto**: es importante construir el agente de forma **resiliente**; «unknown» es mucho más claro para el LLM que una cadena vacía, y urgencia «medium» también. Luego decide si hace falta **revisión humana**: urgencia `high` o `critical`, o intención `complex` (un criterio algo arbitrario, pero ejemplo de agente flexible: la revisión humana puede ser deseable también cuando el LLM recibe una entrada fuera de lo esperado). Con `Command` se actualiza el estado (`update`) **y** se enruta (`goto`).

💻 **Código** — depende de 6.2 y del bloque anterior (usa `llm`).

```python
def write_response(state: EmailAgentState) -> Command[Literal["human_review", "send_reply"]]:
    """Genera la respuesta con el contexto y decide el siguiente nodo según la necesidad de revisión.

    Args:
        state: estado con la clasificación, la búsqueda y el historial del cliente.

    Returns:
        Un ``Command`` que guarda el borrador y salta a ``human_review`` o a ``send_reply``.
    """
    classification = state.get("classification", {})

    # Se da formato al contexto a partir de los datos en bruto, solo cuando hace falta
    context_sections = []

    if state.get("search_results"):
        # Formato de los resultados de búsqueda para el prompt
        formatted_docs = "\n".join([f"- {doc}" for doc in state["search_results"]])
        context_sections.append(f"Documentación relevante:\n{formatted_docs}")

    if state.get("customer_history"):
        # Formato de los datos del cliente para el prompt
        context_sections.append(f"Nivel del cliente: {state['customer_history'].get('tier', 'standard')}")

    # Se construye el prompt con el contexto formateado
    draft_prompt = f"""
    Redacta una respuesta a este correo de un cliente:
    {state['email_content']}

    Intención del correo: {classification.get('intent', 'unknown')}
    Nivel de urgencia: {classification.get('urgency', 'medium')}

    {chr(10).join(context_sections)}

    Pautas:
    - Sé profesional y servicial
    - Atiende su preocupación concreta
    - Usa la documentación proporcionada cuando sea relevante
    - Sé breve
    - Responde en español de España
    """

    response = llm.invoke(draft_prompt)

    # ¿Hace falta revisión humana? Según la urgencia y la intención
    needs_review = (
        classification.get("urgency") in ["high", "critical"]
        or classification.get("intent") == "complex"
    )

    # Se enruta al nodo siguiente
    if needs_review:
        goto = "human_review"
        print("Necesita aprobación")
    else:
        goto = "send_reply"

    return Command(
        update={"draft_response": response.content},
        goto=goto,
    )
```

⚠️ **Dos erratas del notebook, corregidas.** El valor por defecto de la intención está escrito `'unkown'` (errata) y la primera línea del docstring de `write_response` tiene unas comillas mal puestas; no afectan a la ejecución.

**`human_review` y `send_reply`.** `human_review` recibe el estado y devuelve un `Command` hacia `END` o `send_reply` (en el vídeo el instructor corrige en directo una errata: el tipo es `Literal`, y `END` es una constante importada, **no va entre comillas**). Pausa el grafo con `interrupt`, que va **primero** en el nodo: el grafo funcionaría igual si fuese al final, pero **cualquier código anterior se reejecutaría al reanudar**. El `interrupt` lleva la información completa para que el humano juzgue: ID del correo, el correo, el borrador, urgencia, intención y la acción que se le pide. Al reanudar: si el `resume` contiene `approved`, se actualiza `draft_response` con la respuesta **editada** (si la hay; si no, el borrador original del LLM) y se va a `send_reply`; si no se aprueba, no se actualiza el estado y se va a `END` (la gestionará una persona).

💻 **Código** — depende de 6.2.

```python
def human_review(state: EmailAgentState) -> Command[Literal["send_reply", END]]:
    """Pausa para la revisión humana con ``interrupt`` y enruta según la decisión.

    Args:
        state: estado con el borrador y la clasificación.

    Returns:
        Un ``Command``: ``send_reply`` si se aprueba (con el texto editado, si lo hay) o ``END`` si no.
    """
    classification = state.get("classification", {})

    # ¡interrupt() debe ir PRIMERO! Cualquier código anterior se reejecutará al reanudar
    human_decision = interrupt({
        "email_id": state["email_id"],
        "original_email": state["email_content"],
        "draft_response": state.get("draft_response", ""),
        "urgency": classification.get("urgency"),
        "intent": classification.get("intent"),
        "action": "Revisa y aprueba o edita esta respuesta",
    })

    # Ahora se procesa la decisión humana
    if human_decision.get("approved"):
        return Command(
            update={"draft_response": human_decision.get("edited_response", state["draft_response"])},
            goto="send_reply",
        )
    else:
        # El rechazo significa que una persona lo gestionará directamente
        return Command(update={}, goto=END)


def send_reply(state: EmailAgentState) -> EmailAgentState:
    """Envía (simula) la respuesta por correo.

    Args:
        state: estado con ``draft_response``.

    Returns:
        Un diccionario vacío: no hay nada que actualizar.
    """
    # Aquí se integraría un servicio de correo
    print(f"Enviando respuesta: {state['draft_response'][:60]}...")
    return {}
```

⚠️ **La respuesta humana debe ser un diccionario.** `human_decision.get(...)` falla si respondes con una cadena (`AttributeError: 'str' object has no attribute 'get'`; el propio curso lo anota para Studio: elige el formato **JSON** en la entrada de revisión humana). Responde, por ejemplo, `{"approved": True}` o `{"approved": True, "edited_response": "…"}`.

### 6.4 Construir el grafo

🎓 **Teoría.** Se instancia `StateGraph` con `EmailAgentState`, se añaden todos los nodos y las **aristas estáticas**: los dos caminos paralelos (`classify_intent` hacia `search_documentation` y hacia `bug_tracking`, que se reúnen en `write_response`). **No se declaran** las aristas de los tipos de retorno `Command` (`write_response` → `human_review`/`send_reply`, `human_review` → `send_reply`/`END`): se generan **dinámicamente**. Se usa `InMemorySaver` como *checkpointer* y se compila. En el vídeo, la primera imagen mostraba el nodo `bug_tracking` **mal conectado** porque faltaba esa arista; al añadirla y reconstruir, el grafo es el del diagrama.

⚠️ Las dos ramas paralelas miden lo mismo (un nodo cada una), así que `write_response` se ejecuta **una sola vez** con dos `add_edge` (ver 2.4 para ramas desiguales).

💻 **Código** — depende de los bloques anteriores.

```python
# Se crea el grafo
builder = StateGraph(EmailAgentState)

# Nodos
builder.add_node("read_email", read_email)
builder.add_node("classify_intent", classify_intent)
builder.add_node("search_documentation", search_documentation)
builder.add_node("bug_tracking", bug_tracking)
builder.add_node("write_response", write_response)
builder.add_node("human_review", human_review)
builder.add_node("send_reply", send_reply)

# Aristas estáticas (las de los Command se generan dinámicamente)
builder.add_edge(START, "read_email")
builder.add_edge("read_email", "classify_intent")
builder.add_edge("classify_intent", "search_documentation")
builder.add_edge("classify_intent", "bug_tracking")
builder.add_edge("search_documentation", "write_response")
builder.add_edge("bug_tracking", "write_response")
builder.add_edge("send_reply", END)

# Se compila con un checkpointer para la persistencia
from langgraph.checkpoint.memory import InMemorySaver

memory = InMemorySaver()
app = builder.compile(checkpointer=memory)

# En el curso: display(Image(app.get_graph().draw_mermaid_png()))
print(app.get_graph().draw_mermaid())
```

### 6.5 Probar un correo urgente

🎓 **Teoría.** Se simula un problema de facturación urgente (cobro doble de una suscripción) y se ejecuta con un `thread_id` para la persistencia. Si todo va bien, el correo se clasifica como **urgente** y pasa a **revisión humana**: el grafo queda interrumpido. Se reanuda con un `Command` cuyo `resume` es `{"approved": True}`, porque es lo que busca `human_review`.

💻 **Código** — depende de 6.4.

```python
# Prueba con un problema de facturación urgente
initial_state = {
    "email_content": "¡Me han cobrado dos veces la suscripción! ¡Es urgente!",
    "sender_email": "cliente@ejemplo.es",
    "email_id": "email_123",
}

# Se ejecuta con un thread_id para la persistencia
config = {"configurable": {"thread_id": "cliente_123"}}
result = app.invoke(initial_state, config)
```

```python
# El grafo se pausa en human_review
print(f"Borrador listo para revisar: {result['draft_response'][:60]}...\n")

# La entrada humana para reanudar
human_response = Command(
    resume={
        "approved": True,
    }
)

# Se reanuda la ejecución
final_result = app.invoke(human_response, config)
print("¡Correo enviado con éxito!")
```

🔍 **Qué verás.** `Necesita aprobación` (el `print` de `write_response`), el borrador y, tras reanudar, `Enviando respuesta: …`. La clasificación depende del modelo: el vídeo espera urgencia alta y revisión humana para este correo, pero no está garantizado.

### 6.6 Prueba por lotes

🎓 **Teoría.** Al final del notebook hay una prueba por lotes (el instructor la deja para que la ejecutes tú): cinco correos variados, cada uno con un **`thread_id` único**, y una lista `needs_approval` que recoge las ejecuciones que se pausan para aprobación.

💻 **Código** — depende de 6.4. Las preguntas están traducidas y el `thread_id` es una cadena.

```python
email_content = [
    "¡Me han cobrado dos veces la suscripción! ¡Es urgente!",
    "¿Estaría disponible en color azul?",
    "¿Podéis decirme hasta cuándo dura la oferta?",
    "¡La rueda no se queda en el coche!",
    "Mi suscripción terminará en unos meses, ¿cuál será la nueva tarifa?",
]
needs_approval = []

for i, content in enumerate(email_content):
    initial_state = {
        "email_content": content,
        "sender_email": "cliente@ejemplo.es",
        "email_id": f"email_{i}",
    }
    print(f"{initial_state['email_id']}: ", end="")

    thread_id = str(uuid.uuid4())  # en el curso es el objeto UUID; con InMemorySaver ambos funcionan
    config = {"configurable": {"thread_id": thread_id}}
    result = app.invoke(initial_state, config)
    if "__interrupt__" in result.keys():
        result["thread_id"] = thread_id
        needs_approval.append(result)
```

💻 **Ampliación nuestra (no está en el curso):** reanudar los pendientes, rechazando el primero y aprobando el resto.

```python
for posicion, pendiente in enumerate(needs_approval):
    decision = {"approved": posicion > 0}
    config = {"configurable": {"thread_id": pendiente["thread_id"]}}
    app.invoke(Command(resume=decision), config)
    print(f"{pendiente['email_id']}: decisión {decision}")
```

🔍 **Qué verás.** Los correos con urgencia `high`/`critical` o intención `complex` quedan en `needs_approval`; el resto se envía directamente. ⚠️ Cuáles son depende del clasificador (el modelo). 🎓 **Conclusión del vídeo:** con unas pocas líneas se ha creado un agente que realiza una tarea que habría sido extremadamente difícil con *software* convencional hace solo unos años. **Siguiente paso que propone el vídeo:** descargar los archivos fuente y construir algo propio.

### 📌 Conceptos de la Lección 6

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Estado como contrato | Se define primero: entradas, intermedios y salidas | `class EmailAgentState(TypedDict)` |
| Esquema aparte | Un `TypedDict` independiente para un resultado complejo | `classification: EmailClassification \| None` |
| Reductor por defecto | Si solo importa un correo, basta con que el valor se reemplace | (sin `Annotated`) |
| Salida estructurada | Enlaza un esquema al modelo y parsea la salida | `llm.with_structured_output(EmailClassification)` |
| Errores como cadena | El agente no cae: el error viaja en el estado y el LLM lo ve | `search_results = [f"…: {str(e)}"]` |
| Valores por defecto claros | `'unknown'` y `'medium'` en vez de cadenas vacías | `classification.get('intent', 'unknown')` |
| `Command` para enrutar | Actualiza el estado **y** elige el siguiente nodo | `Command(update=…, goto=goto)` |
| Revisión humana condicional | `high`/`critical` o `complex` → `human_review` | `needs_review = (…)` |
| `interrupt` primero | Evita repetir código al reanudar | `interrupt({…})` al inicio del nodo |
| Aristas de los `Command` | No se declaran: se generan dinámicamente | (solo `add_edge` estáticas) |
| Un hilo por correo | `thread_id` distinto para ejecuciones independientes | `str(uuid.uuid4())` |
| Reanudar con diccionario | `resume={"approved": True}` | `app.invoke(Command(resume=…), config)` |

---

## Archivos de Studio

El curso trae tres archivos en `studio/` (el original que se conserva en `_archivo/` incluye su contenido):

| Archivo original | Qué contiene | En este trabajo |
|---|---|---|
| `langgraph.json` | Declara un grafo `email-workflow` (`./email-agent.py:builder`), `dependencies: ["."]` y `env: ".env"` | Propuesta de abajo, que apunta al ejemplo final |
| `email-agent.py` | El código de la Lección 6 en un solo archivo; expone **`builder`** (el constructor **sin compilar**) | El ejemplo final expone `graph_email` (compilado, sin *checkpointer*) |
| `studio-examples.txt` | Entradas de ejemplo y una nota sobre la respuesta humana | Traducido aquí abajo |

**Entradas de ejemplo del curso** (campos *EmailContent*, *SenderEmail*, *EmailID*; los textos están traducidos):

| EmailContent | SenderEmail | EmailID |
|---|---|---|
| Mi suscripción terminará en unos meses, ¿cuál será la nueva tarifa? | `customer@example.com` | `email_456` |
| ¡Me han cobrado dos veces la suscripción! ¡Es urgente! | `customer@example.com` | `email_123` |

Para reanudar la revisión humana se responde en **JSON**: `{"approved": true}`. Si no le gusta lo que escribes, el curso anota el error `AttributeError: 'str' object has no attribute 'get'` en la tarea `human_review`: **asegúrate de elegir el formato JSON** en la entrada de revisión humana.

💻 **Cómo servir el ejemplo final** (adaptación nuestra; ver el recuadro de pruebas). El ejemplo deja el grafo como variable de módulo, **sin *checkpointer*** (Studio y `langgraph dev` aportan el suyo). Un `langgraph.json` colocado en esta carpeta (`01-Modulo-1-LangGraph-Essentials/`) podría ser:

```json
{
  "dependencies": ["."],
  "graphs": {
    "email-workflow": "./01-Modulo-1-Ejemplo-Final.py:graph_email"
  },
  "env": "../../.env"
}
```

Luego, desde esa carpeta: `langgraph dev` y abre la URL de Studio que imprime. `python 01-Modulo-1-Ejemplo-Final.py estudio` imprime este mismo `langgraph.json` y las entradas de ejemplo.

> **Qué se ha probado y qué no:** sin clave del modelo (el ejemplo cae a su clasificador de reglas), `langgraph dev` (`langgraph-api 0.16.6`) arrancó con este `langgraph.json` (sin la línea `env`, que apunta a una ruta de tu equipo) y el archivo real del ejemplo final, y el SDK (`langgraph-sdk 0.4.9`) ejecutó el grafo `email-workflow`: un correo urgente se **pausó** en `human_review` (`__interrupt__` con la petición de revisión y `next = ['human_review']`), se **reanudó** con `{"approved": true, "edited_response": …}` y el borrador quedó con el texto editado; responder con una **cadena** produjo el `ValueError` de `human_review` y el hilo siguió pendiente; un correo normal terminó sin pausa. La ruta **con modelo** (`with_structured_output` y redacción) se probó aparte, con un modelo **simulado** y sin servidor. **No se ha probado:** con claves reales de OpenAI, la interfaz web de Studio en un navegador, que el `builder` sin compilar del curso se sirva igual, la ruta `"env": "../../.env"` (suposición nuestra para esta estructura de carpetas) ni Python 3.14.

⚠️ **Trampas de Studio y del servidor local**

- **Ejecuta `langgraph dev` en la carpeta donde esté el `langgraph.json`.** Crea ahí una carpeta **`.langgraph_api/`** (comprobado): es donde guarda lo local.
- **No pases tu propio *checkpointer*** al grafo que sirves: la plataforma pone el suyo (el ejemplo lo deja en `None` para el grafo del servidor).
- La respuesta a la revisión humana tiene que ser **JSON** (un diccionario), no texto suelto.
- Si el puerto 2024 está ocupado, `langgraph dev` elige otro y lo avisa.
- Studio **no funciona en Google Colab**.

---

## Resumen del Módulo 1

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Definir el estado | `class State(TypedDict): nlist: list[str]` |
| Que las escrituras se **acumulen** | `nlist: Annotated[list[str], operator.add]` |
| Añadir un nodo / una arista | `builder.add_node("a", node_a)` / `builder.add_edge("a", "b")` |
| Entrar y salir del grafo | `builder.add_edge(START, "a")` · `builder.add_edge("a", END)` |
| Compilar e invocar | `graph = builder.compile()` · `graph.invoke(State(nlist=["…"]))` |
| Dibujar el grafo | `print(graph.get_graph().draw_mermaid())` (la imagen: `draw_mermaid_png()`, necesita Internet) |
| Ejecutar ramas en paralelo | Dos `add_edge` desde el mismo nodo |
| Esperar a varias ramas desiguales | `builder.add_edge(["bb", "c"], "d")` o `builder.add_node("d", node_d, defer=True)` |
| Ramificar con una función | `builder.add_conditional_edges("a", conditional_edge)` |
| Ramificar desde el propio nodo | `return Command(update=State(…), goto="b")` (anota `-> Command[Literal["b", END]]`) |
| Dar memoria al grafo | `builder.compile(checkpointer=InMemorySaver())` + `{"configurable": {"thread_id": "1"}}` |
| Ver el estado y los *checkpoints* | `graph.get_state(config)` · `graph.get_state_history(config)` |
| Pausar para pedir ayuda humana | `valor = interrupt("mensaje")` (al **principio** del nodo) |
| Detectar la pausa | `"__interrupt__" in result` → `result["__interrupt__"][-1].value` |
| Reanudar | `graph.invoke(Command(resume=valor), config)` (**mismo** `thread_id`) |
| Clasificar con salida estructurada | `llm.with_structured_output(EmailClassification)` |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| Mi valor inicial desaparece del estado | Sin reductor, la escritura de un nodo **sobrescribe**; usa `Annotated[…, operator.add]` |
| Un nodo se ejecuta dos veces | Ramas de **distinta longitud** con `add_edge` separados; usa una lista de orígenes o `defer=True` (2.4) |
| Orden de `b`/`c` o líneas mezcladas en la salida | Son paralelos: no hay orden garantizado |
| `goto` falla al ejecutar | Solo se valida en tiempo de ejecución: el nombre debe coincidir con el del nodo |
| El grafo se dibuja «raro» o sin aristas | Falta la anotación `Command[Literal[…]]` (o la arista condicional) |
| `draw_mermaid_png()` falla | Usa Internet (mermaid.ink); usa `draw_mermaid()` |
| El bucle no recuerda nada | Sin *checkpointer* o con otro `thread_id` en cada llamada |
| Perdí todo al reiniciar | `InMemorySaver` vive en RAM; usa `SqliteSaver` o `PostgresSaver` |
| `ValueError: Checkpointer requires one or more of the following 'configurable' keys…` | Falta el `thread_id` en la configuración |
| «Reanudar» no reanuda | El `resume` va con otro `thread_id`: empieza una ejecución nueva |
| El `print` de antes del `interrupt` sale dos veces | Es normal: el nodo se **reejecuta** entero; pon el `interrupt` primero |
| El `interrupt` nunca pausa | Está dentro de un `try/except Exception`: captura la pausa |
| `AttributeError: 'str' object has no attribute 'get'` | Respondiste a `human_review` con texto: debe ser un diccionario (JSON en Studio) |
| `NameError: SearchAPIError` / `TypeError` con `str[e]` | Errores del notebook en la rama de error (corregidos aquí) |
| Una letra mayúscula termina el grafo | Las comparaciones (`select == "b"`) distinguen mayúsculas |
| `langgraph dev` ensucia la carpeta | Crea `.langgraph_api/`; ejecútalo en la carpeta del `langgraph.json` |
| Python 3.14 | El curso pide 3.11–3.13; este trabajo se probó en 3.13 |

### ✅ Lista de comprobación

- [ ] Vídeos de bienvenida y de preparación vistos en la plataforma (el de preparación no tiene transcripción)
- [ ] Introducción: latencia, fiabilidad y respuestas variables; qué aporta cada componente
- [ ] L1: grafo mínimo construido, dibujado e invocado; sé por qué el estado se sobrescribe
- [ ] L2: reductor y ejecución paralela comprendidos; probado el tercer camino que propone el vídeo
- [ ] L3: probado `add_conditional_edges` y `Command`
- [ ] L4: probados varios `thread_id`
- [ ] L5: probado un `resume` con datos más complejos y una segunda interrupción
- [ ] L6: ejecutadas la prueba individual y la de lote
- [ ] (Opcional) Probado el grafo en Studio
- [ ] Diapositivas del curso (PDF), foro y encuesta de feedback (en la plataforma)
- [ ] Ejemplo final ejecutado (`todas`)

---

## Ejemplo final integrador del Módulo 1

Un único programa, **Buzón de soporte por correo**, que reúne todo lo explicado en este documento: estado y nodos, aristas paralelas con reductores (y `defer`), aristas condicionales y `Command`, memoria con *checkpointer*, interrupciones y el flujo de correo completo con revisión humana. Está guardado también como archivo ejecutable: `01-Modulo-1-Ejemplo-Final.py` (misma carpeta). **Como este curso tiene un solo módulo, este ejemplo hace también de ejemplo global.**

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| `EstadoSimple`, `recibir`, `construir_grafo_simple()`, `demo_nodos()` | 1 | Estado, nodo, compilar, dibujar e invocar (sin reductor) |
| `EstadoParalelo`, `crear_nodo()`, `construir_rombo()`, `demo_aristas()` | 2 | *Super steps* y reductor `operator.add` |
| `construir_ramas_desiguales()` | 2 (📘) | Dos `add_edge`, lista de orígenes y `defer=True` |
| `EstadoConsola`, `destino_para()`, `arista_condicional()`, `entrada_con_command()`, `construir_consola()`, `demo_condicionales()` | 3 | `add_conditional_edges` frente a `Command(update, goto)` |
| `demo_memoria()` | 4 | `InMemorySaver`, `thread_id`, `get_state_history` |
| `entrada_con_interrupt()`, `atender_interrupciones()`, `demo_interrupt()`, `demo_interactivo()` | 5 | `interrupt`, `Command(resume=…)` y el manejador |
| `EmailClassification`, `EmailAgentState`, `read_email()`, `classify_intent()`, `search_documentation()`, `bug_tracking()`, `write_response()`, `human_review()`, `send_reply()`, `construir_grafo_email()` | 6 | El flujo de soporte por correo |
| `clasificar_sin_modelo()`, `redactar_sin_modelo()` | 6 (adaptación) | Clasificador y redactor de reglas para probar sin modelo (no están en el curso) |
| `demo_email()`, `demo_lote()`, `demo_error_busqueda()` | 6 | Correo urgente con revisión, prueba por lotes y error recuperable |
| `LANGGRAPH_JSON`, `graph_email`, `demo_estudio()` | Studio | Archivos para servir el grafo |

### Código completo

```python
"""
EJEMPLO FINAL DEL MÓDULO 1 · Buzón de soporte por correo (LangGraph Essentials)
================================================================================

Un único programa que reúne TODO lo explicado en «Quickstart: LangGraph Essentials - Python»
(un solo módulo, por eso este ejemplo hace también de ejemplo global): estado, nodos, aristas,
ejecución paralela con reductores, aristas condicionales, ``Command``, memoria con *checkpointers*,
interrupciones (*human in the loop*) y el flujo completo de soporte por correo del laboratorio 6.

    Lección 1 · Nodes ................ ``EstadoSimple``, ``recibir``, ``demo_nodos``
    Lección 2 · Edges ................ ``EstadoParalelo``, ``construir_rombo``, ``demo_aristas``
                                       (super steps, reductor ``operator.add``, ``defer``)
    Lección 3 · Conditional Edges .... ``add_conditional_edges`` y ``Command(update, goto)``
                                       (``demo_condicionales``)
    Lección 4 · Memory ............... ``InMemorySaver`` + ``thread_id`` (``demo_memoria``)
    Lección 5 · Interrupt / HITL ..... ``interrupt`` + ``Command(resume=...)`` (``demo_interrupt``;
                                       ``demo_interactivo`` para probarlo con el teclado)
    Lección 6 · Application .......... flujo de soporte por correo (``demo_email``, ``demo_lote``,
                                       ``demo_error_busqueda``) y archivos de Studio (``demo_estudio``)

Requisitos
----------
* Paquetes: langgraph, langchain, langchain-openai, python-dotenv (opcional: langgraph-cli para Studio).
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY`` SOLO si quieres que el correo use
  un modelo real. **Sin clave, el flujo de correo funciona igualmente** con un clasificador y un redactor
  de reglas (es una adaptación nuestra para poder probar el grafo sin gastar nada; no está en el curso).
* Las demos de las lecciones 1 a 5 NO usan modelo. Todo se guarda en memoria: desaparece al terminar.

Uso
---
    python 01-Modulo-1-Ejemplo-Final.py                     # demos de las lecciones 1 a 5 (sin modelo)
    python 01-Modulo-1-Ejemplo-Final.py aristas memoria     # las que quieras, por nombre
    python 01-Modulo-1-Ejemplo-Final.py email lote          # correo (con modelo si hay clave)
    python 01-Modulo-1-Ejemplo-Final.py todas               # todas menos ``interactivo``
    python 01-Modulo-1-Ejemplo-Final.py interactivo         # tú escribes las órdenes (como en el curso)
"""

import operator
import os
import sys
import uuid
from typing import Annotated, Callable, Literal, TypedDict

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

load_dotenv()  # Busca el .env hacia arriba desde esta carpeta

# En Windows la consola puede no admitir ciertos símbolos: forzamos UTF-8.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# -----------------------------------------------------------------------------
# MODELO (se cambia en UNA sola línea; solo lo usa el flujo de correo, lección 6)
# -----------------------------------------------------------------------------
# Por defecto, el del curso: OpenAI gpt-5-mini.
# Alternativa con DeepSeek (requiere ``pip install langchain-deepseek`` y DEEPSEEK_API_KEY):
#     MODELO = "deepseek:deepseek-chat"
# Límites: no está probado con DeepSeek; el flujo usa ``with_structured_output`` (salida estructurada),
# cuyo soporte depende del proveedor.
MODELO = "openai:gpt-5-mini"

# Simula un fallo del buscador de documentación (lo activa ``demo_error_busqueda``).
SIMULAR_FALLO_BUSQUEDA = False

# Clientes «conocidos» del ejemplo (en producción saldrían de un CRM o una base de datos).
CLIENTES_DEMO = {"cliente@ejemplo.es": {"tier": "premium"}}

_modelo = None  # caché del modelo (se crea al primer uso, nunca al importar)


def hay_clave() -> bool:
    """Indica si existe la clave del proveedor del modelo configurado.

    Returns:
        ``True`` si la variable de entorno del proveedor (p. ej. ``OPENAI_API_KEY``) tiene valor.
    """
    return bool(os.getenv(f"{MODELO.split(':')[0].upper()}_API_KEY"))


def obtener_modelo():
    """Crea (una sola vez) el modelo de chat definido en ``MODELO``.

    Returns:
        Un modelo de chat de LangChain.
    """
    global _modelo
    if _modelo is None:
        _modelo = init_chat_model(MODELO, timeout=60, max_retries=2)
    return _modelo


def titulo(texto: str) -> None:
    """Imprime un título de sección legible.

    Args:
        texto: texto del título.
    """
    print(f"\n===== {texto} =====")


# =============================================================================
# LECCIÓN 1 · NODES — estado, nodos, grafo mínimo
# =============================================================================
class EstadoSimple(TypedDict):
    """Estado de la lección 1: una lista de cadenas SIN reductor (cada escritura sobrescribe)."""

    eventos: list[str]


def recibir(state: EstadoSimple) -> EstadoSimple:
    """Nodo único: recibe el estado y devuelve una actualización.

    Args:
        state: estado actual del grafo.

    Returns:
        Actualización del estado: ``eventos`` pasa a ser una lista con una sola cadena.
    """
    print(f"  el nodo «recibir» recibe {state['eventos']}")
    return EstadoSimple(eventos=["Hola desde el nodo recibir"])


def construir_grafo_simple():
    """Construye y compila el grafo mínimo ``START → recibir → END``.

    Returns:
        El grafo compilado.
    """
    builder = StateGraph(EstadoSimple)
    builder.add_node("recibir", recibir)
    builder.add_edge(START, "recibir")
    builder.add_edge("recibir", END)
    return builder.compile()


def demo_nodos() -> None:
    """Lección 1: estado, nodo, compilación, dibujo Mermaid e invocación (sin reductor)."""
    titulo("Lección 1 · Nodes: estado y nodos")
    grafo = construir_grafo_simple()
    # ``draw_mermaid()`` devuelve el texto Mermaid (no necesita Internet); ``draw_mermaid_png()`` sí.
    print(grafo.get_graph().draw_mermaid())
    resultado = grafo.invoke(EstadoSimple(eventos=["Hola nodo, ¿cómo estás?"]))
    print("  resultado:", resultado)
    print("  🔍 Sin reductor, el valor del nodo SOBRESCRIBE la clave: el valor inicial ha desaparecido.")


# =============================================================================
# LECCIÓN 2 · EDGES — ejecución paralela, super steps y reductores
# =============================================================================
class EstadoParalelo(TypedDict):
    """Estado de la lección 2: el reductor ``operator.add`` CONCATENA las escrituras de los nodos."""

    trazas: Annotated[list[str], operator.add]


def crear_nodo(nombre: str) -> Callable[[EstadoParalelo], EstadoParalelo]:
    """Fabrica un nodo que imprime lo que ve y añade su nombre a las trazas.

    Args:
        nombre: etiqueta que el nodo escribe en el estado.

    Returns:
        La función de nodo.
    """

    def nodo(state: EstadoParalelo) -> EstadoParalelo:
        # Un solo ``print`` con el salto de línea dentro: así las líneas de nodos paralelos no se entremezclan
        print(f"  [{nombre}] ve {state['trazas']}\n", end="")
        return EstadoParalelo(trazas=[nombre])

    nodo.__name__ = f"nodo_{nombre}"
    return nodo


def construir_rombo():
    """Construye el grafo del laboratorio 2: ``a → (b → bb ∥ c → cc) → d``.

    Returns:
        El grafo compilado. ``b`` y ``c`` se ejecutan en paralelo (mismo *super step*).
    """
    builder = StateGraph(EstadoParalelo)
    for nombre in ["a", "b", "c", "bb", "cc", "d"]:
        builder.add_node(nombre, crear_nodo(nombre))
    builder.add_edge(START, "a")
    builder.add_edge("a", "b")
    builder.add_edge("a", "c")
    builder.add_edge("b", "bb")
    builder.add_edge("c", "cc")
    builder.add_edge("bb", "d")
    builder.add_edge("cc", "d")
    builder.add_edge("d", END)
    return builder.compile()


def construir_ramas_desiguales(modo: str):
    """Construye un grafo con ramas de distinta longitud: ``a → b → bb → d`` y ``a → c → d``.

    Args:
        modo: ``"separadas"`` (dos ``add_edge`` hacia ``d``), ``"lista"`` (``add_edge([...], "d")``,
            espera a las dos ramas) o ``"diferido"`` (``defer=True`` en ``d``).

    Returns:
        El grafo compilado.
    """
    builder = StateGraph(EstadoParalelo)
    for nombre in ["a", "b", "bb", "c"]:
        builder.add_node(nombre, crear_nodo(nombre))
    builder.add_node("d", crear_nodo("d"), defer=(modo == "diferido"))
    builder.add_edge(START, "a")
    builder.add_edge("a", "b")
    builder.add_edge("a", "c")
    builder.add_edge("b", "bb")
    if modo == "lista":
        builder.add_edge(["bb", "c"], "d")
    else:
        builder.add_edge("bb", "d")
        builder.add_edge("c", "d")
    builder.add_edge("d", END)
    return builder.compile()


def demo_aristas() -> None:
    """Lección 2: super steps, «el control sigue a las aristas, los datos no» y ramas desiguales."""
    titulo("Lección 2 · Edges: ejecución paralela y reductores")
    resultado = construir_rombo().invoke(EstadoParalelo(trazas=["Cadena inicial:"]))
    print("  resultado:", resultado)
    print("  🔍 «b» y «c» ven el MISMO estado (mismo super step); «bb» y «cc» ven lo escrito por ambos.")

    for modo in ["separadas", "lista", "diferido"]:
        print(f"\n  — Ramas desiguales, modo «{modo}» —")
        resultado = construir_ramas_desiguales(modo).invoke(EstadoParalelo(trazas=["ini"]))
        print("  resultado:", resultado["trazas"], "| veces que corrió «d»:", resultado["trazas"].count("d"))
    print("  🔍 Con dos aristas separadas «d» corre dos veces; con una lista de orígenes o con defer=True, una.")


# =============================================================================
# LECCIÓN 3 · CONDITIONAL EDGES — add_conditional_edges y Command
# =============================================================================
class EstadoConsola(TypedDict):
    """Estado de las lecciones 3 a 5: las órdenes del operador se acumulan con ``operator.add``."""

    ordenes: Annotated[list[str], operator.add]


def destino_para(orden: str) -> str:
    """Traduce una orden del operador al nombre del siguiente nodo.

    Args:
        orden: ``"f"`` (facturación), ``"i"`` (incidencia), ``"q"`` (salir) u otra cosa.

    Returns:
        ``"facturacion"``, ``"incidencia"`` o ``END``.
    """
    if orden == "f":
        return "facturacion"
    if orden == "i":
        return "incidencia"
    return END  # «q» y cualquier valor desconocido terminan


def entrada_pasiva(state: EstadoConsola) -> EstadoConsola:
    """Nodo de entrada que NO actualiza el estado (la decisión la toma una arista condicional).

    Args:
        state: estado actual.

    Returns:
        Un diccionario vacío (sin actualizaciones).
    """
    return {}


def arista_condicional(state: EstadoConsola) -> Literal["facturacion", "incidencia", END]:
    """Función de arista condicional: lee la última orden y devuelve el nodo destino.

    Args:
        state: estado actual.

    Returns:
        Nombre del siguiente nodo (o ``END``).
    """
    return destino_para(state["ordenes"][-1])


def entrada_con_command(state: EstadoConsola) -> Command[Literal["facturacion", "incidencia", END]]:
    """Nodo de entrada que decide el destino él mismo con ``Command(update=..., goto=...)``.

    La anotación del tipo de retorno no cambia la ejecución, pero permite DIBUJAR bien las aristas.

    Args:
        state: estado actual.

    Returns:
        Un ``Command`` que repite la última orden en el estado y salta al nodo elegido.
    """
    orden = state["ordenes"][-1]
    return Command(update=EstadoConsola(ordenes=[orden]), goto=[destino_para(orden)])


def facturacion(state: EstadoConsola) -> EstadoConsola:
    """Nodo de destino «facturación»: añade su etiqueta.

    Args:
        state: estado actual.

    Returns:
        Actualización con la etiqueta ``"FACTURACIÓN"``.
    """
    return EstadoConsola(ordenes=["FACTURACIÓN"])


def incidencia(state: EstadoConsola) -> EstadoConsola:
    """Nodo de destino «incidencia»: añade su etiqueta.

    Args:
        state: estado actual.

    Returns:
        Actualización con la etiqueta ``"INCIDENCIA"``.
    """
    return EstadoConsola(ordenes=["INCIDENCIA"])


def construir_consola(variante: str, checkpointer=None, nodo_entrada=None):
    """Construye el grafo de la consola del operador.

    Args:
        variante: ``"arista"`` (``add_conditional_edges``) o ``"command"`` (el nodo decide con ``Command``).
        checkpointer: *checkpointer* opcional (lección 4).
        nodo_entrada: función del nodo de entrada; por defecto, la de la ``variante`` (lección 5 pasa la suya).

    Returns:
        El grafo compilado.
    """
    builder = StateGraph(EstadoConsola)
    if nodo_entrada is None:
        nodo_entrada = entrada_pasiva if variante == "arista" else entrada_con_command
    builder.add_node("entrada", nodo_entrada)
    builder.add_node("facturacion", facturacion)
    builder.add_node("incidencia", incidencia)
    builder.add_edge(START, "entrada")
    builder.add_edge("facturacion", END)
    builder.add_edge("incidencia", END)
    if variante == "arista":
        builder.add_conditional_edges("entrada", arista_condicional)
    return builder.compile(checkpointer=checkpointer)


def demo_condicionales() -> None:
    """Lección 3: las dos formas de ramificar, con órdenes simuladas (f, i, q y una desconocida)."""
    titulo("Lección 3 · Conditional Edges")
    for variante in ["arista", "command"]:
        print(f"\n  — Variante «{variante}» —")
        grafo = construir_consola(variante)
        for orden in ["f", "i", "q", "x"]:
            resultado = grafo.invoke(EstadoConsola(ordenes=[orden]))
            print(f"  orden {orden!r:>4} → {resultado['ordenes']}")
    print("\n  🔍 Misma lógica, dos estilos: la función de arista se registra al construir; el Command va en el return.")
    print("  ⚠️ El destino de ``goto`` solo se comprueba al EJECUTAR: una errata en el nombre falla en ejecución.")


# =============================================================================
# LECCIÓN 4 · MEMORY — checkpointer + thread_id
# =============================================================================
def demo_memoria() -> None:
    """Lección 4: el mismo grafo con ``InMemorySaver``; el estado se acumula por ``thread_id``."""
    titulo("Lección 4 · Memory: checkpointers e hilos")
    memoria = InMemorySaver()
    grafo = construir_consola("command", checkpointer=memoria)
    hilo_1 = {"configurable": {"thread_id": "turno-1"}}
    hilo_2 = {"configurable": {"thread_id": "turno-2"}}

    for orden in ["f", "i", "f"]:
        resultado = grafo.invoke(EstadoConsola(ordenes=[orden]), hilo_1)
        print(f"  hilo turno-1, orden {orden!r}: {resultado['ordenes']}")
    resultado = grafo.invoke(EstadoConsola(ordenes=["i"]), hilo_2)
    print(f"  hilo turno-2, orden 'i' : {resultado['ordenes']}   ← otro hilo, otra memoria")
    resultado = grafo.invoke(EstadoConsola(ordenes=["q"]), hilo_1)
    print(f"  vuelta a turno-1, orden 'q': {resultado['ordenes']}")

    historial = list(grafo.get_state_history(hilo_1))
    print(f"\n  El hilo turno-1 guarda {len(historial)} checkpoints (uno por paso). Los 4 primeros:")
    for punto in list(reversed(historial))[:4]:
        print(f"    siguiente={punto.next!s:<18} ordenes={punto.values['ordenes']}")
    print("  🔍 Mientras uses el mismo thread_id, el estado persiste entre invocaciones.")


# =============================================================================
# LECCIÓN 5 · INTERRUPT — human in the loop
# =============================================================================
def entrada_con_interrupt(state: EstadoConsola) -> Command[Literal["facturacion", "incidencia", END]]:
    """Nodo de entrada que PIDE AYUDA a un humano cuando la orden no se reconoce.

    Al reanudar, el nodo se reejecuta DESDE EL PRINCIPIO (por eso el ``print`` inicial se repite) y
    ``interrupt`` devuelve el valor del ``resume``.

    Args:
        state: estado actual.

    Returns:
        Un ``Command`` con la actualización y el destino.
    """
    print("  · entra en el nodo «entrada»")
    orden = state["ordenes"][-1]
    if orden in ("f", "i", "q"):
        destino = destino_para(orden)
    else:
        admin = interrupt(f"Entrada inesperada '{orden}'")  # pausa el grafo (requiere checkpointer)
        print(f"  · el humano respondió: {admin!r}")
        if admin == "continue":
            destino = "facturacion"
        else:
            destino = END
            orden = "q"
    return Command(update=EstadoConsola(ordenes=[orden]), goto=destino)


def atender_interrupciones(grafo, resultado: dict, config: dict, humano: Callable[[str], str]) -> dict:
    """Manejador básico de interrupciones: si el resultado trae ``__interrupt__``, pregunta y reanuda.

    Args:
        grafo: grafo compilado CON *checkpointer*.
        resultado: resultado de la última ``invoke``.
        config: configuración con el mismo ``thread_id`` de la invocación anterior.
        humano: función que recibe el mensaje de la interrupción y devuelve la respuesta humana.

    Returns:
        El resultado final tras reanudar (o el mismo si no hubo interrupción).
    """
    if "__interrupt__" in resultado:
        mensaje = resultado["__interrupt__"][-1].value  # es una LISTA: puede haber varias
        print(f"  ⏸  interrupción: {mensaje}")
        resultado = grafo.invoke(Command(resume=humano(mensaje)), config)
    return resultado


def demo_interrupt() -> None:
    """Lección 5: pausa y reanudación con respuestas humanas simuladas."""
    titulo("Lección 5 · Interrupt: human in the loop")
    grafo = construir_consola("command", checkpointer=InMemorySaver(), nodo_entrada=entrada_con_interrupt)
    config = {"configurable": {"thread_id": "hitl-1"}}

    for orden, respuesta in [("p", "continue"), ("z", "no"), ("q", None)]:
        print(f"\n  orden {orden!r}")
        resultado = grafo.invoke(EstadoConsola(ordenes=[orden]), config)
        resultado = atender_interrupciones(grafo, resultado, config, humano=lambda _msg, r=respuesta: r)
        print("  estado:", resultado["ordenes"])
    print("\n  🔍 Con 'continue' el grafo sigue a «facturacion»; con otra respuesta termina en END.")
    print("  🔍 Fíjate en que «entra en el nodo» se imprime DOS veces por interrupción: el nodo se reejecuta.")


def demo_interactivo() -> None:
    """Lección 5 con el teclado, como en el curso: escribes f, i, q u otra cosa."""
    titulo("Lección 5 · Interrupt (interactivo)")
    grafo = construir_consola("command", checkpointer=InMemorySaver(), nodo_entrada=entrada_con_interrupt)
    config = {"configurable": {"thread_id": "interactivo"}}
    while True:
        orden = input("f (facturación), i (incidencia) o q para salir: ")
        resultado = grafo.invoke(EstadoConsola(ordenes=[orden]), config)
        resultado = atender_interrupciones(
            grafo, resultado, config, humano=lambda msg: input(f"\n{msg} (escribe 'continue' para seguir): ")
        )
        print(resultado)
        if resultado["ordenes"][-1] == "q":
            print("fin")
            break


# =============================================================================
# LECCIÓN 6 · APPLICATION — flujo de soporte por correo
# =============================================================================
class EmailClassification(TypedDict):
    """Resultado de clasificar un correo (esquema aparte para no complicar el estado principal)."""

    intent: Literal["question", "bug", "billing", "feature", "complex"]
    urgency: Literal["low", "medium", "high", "critical"]
    topic: str
    summary: str


class EmailAgentState(TypedDict):
    """Estado del agente de correo. Sin reductores: solo importa UN correo (se reemplaza el valor)."""

    # Datos en bruto del correo
    email_content: str
    sender_email: str
    email_id: str

    # Resultado de la clasificación
    classification: EmailClassification | None

    # Seguimiento de errores
    ticket_id: str | None

    # Resultados de búsqueda en bruto
    search_results: list[str] | None
    customer_history: dict | None

    # Contenido generado
    draft_response: str | None


class SearchAPIError(Exception):
    """Error del buscador de documentación (en el curso se nombra pero no se define)."""


def read_email(state: EmailAgentState) -> EmailAgentState:
    """Extrae y normaliza el contenido del correo y recupera el historial del cliente.

    En el curso este nodo solo hace ``pass`` (el correo llega ya separado en campos). Aquí normalizamos
    el remitente y consultamos un historial de ejemplo.

    Args:
        state: estado con ``email_content``, ``sender_email`` y ``email_id``.

    Returns:
        Actualización con el remitente normalizado y el historial del cliente.
    """
    remitente = state["sender_email"].strip().lower()
    return {
        "sender_email": remitente,
        "customer_history": CLIENTES_DEMO.get(remitente, {"tier": "standard"}),
    }


def clasificar_sin_modelo(texto: str) -> EmailClassification:
    """Clasificador de REGLAS (solo para probar el grafo sin modelo; no está en el curso).

    Args:
        texto: contenido del correo.

    Returns:
        Una clasificación aproximada por palabras clave.
    """
    t = texto.lower()
    urgente = "urgente" in t
    if any(p in t for p in ["suscripci", "tarifa", "cobr", "factur"]):
        intent, topic = "billing", "facturación"
    elif any(p in t for p in ["no se queda", "no funciona", "error", "roto", "fallo"]):
        intent, topic = "bug", "incidencia técnica"
    elif "?" in t or "¿" in t:
        intent, topic = "question", "consulta general"
    else:
        intent, topic = "complex", "sin clasificar"
    urgency = "high" if (urgente or intent == "bug") else "low"
    return EmailClassification(intent=intent, urgency=urgency, topic=topic, summary=texto[:80])


def classify_intent(state: EmailAgentState) -> EmailAgentState:
    """Clasifica la intención y la urgencia del correo con el modelo (salida estructurada).

    Args:
        state: estado con el contenido y el remitente.

    Returns:
        Actualización con ``classification``.
    """
    if not hay_clave():
        return {"classification": clasificar_sin_modelo(state["email_content"])}

    # LLM estructurado: devuelve un diccionario con las claves de EmailClassification
    structured_llm = obtener_modelo().with_structured_output(EmailClassification)
    classification_prompt = f"""
    Analiza este correo de un cliente y clasifícalo:

    Correo: {state['email_content']}
    De: {state['sender_email']}

    Devuelve la clasificación con intención (intent), urgencia (urgency), tema (topic) y resumen (summary).
    Escribe el tema y el resumen en español de España.
    """
    return {"classification": structured_llm.invoke(classification_prompt)}


def search_documentation(state: EmailAgentState) -> EmailAgentState:
    """Busca en la base de conocimiento; si falla, guarda el ERROR como cadena y sigue.

    Args:
        state: estado con la clasificación.

    Returns:
        Actualización con ``search_results`` (resultados o mensaje de error).
    """
    classification = state.get("classification") or {}
    query = f"{classification.get('intent', '')} {classification.get('topic', '')}"
    try:
        # Aquí iría la búsqueda real; devolvemos tres resultados de ejemplo.
        if SIMULAR_FALLO_BUSQUEDA:
            raise SearchAPIError("tiempo de espera agotado")
        search_results = [
            f"--Resultado_1 para «{query.strip()}»--",
            "--Resultado_2--",
            "--Resultado_3--",
        ]
    except SearchAPIError as e:
        # Error recuperable: lo guardamos como cadena para que el LLM lo vea y el agente no caiga.
        # (El curso escribe ``str[e]``, que es un error; lo correcto es ``str(e)``.)
        search_results = [f"Búsqueda no disponible temporalmente: {str(e)}"]
    return {"search_results": search_results}


def bug_tracking(state: EmailAgentState) -> EmailAgentState:
    """Crea (simula) un ticket en el sistema de seguimiento de errores.

    Args:
        state: estado actual.

    Returns:
        Actualización con ``ticket_id``.
    """
    return {"ticket_id": f"BUG_{uuid.uuid4()}"}


def redactar_sin_modelo(state: EmailAgentState, contexto: str) -> str:
    """Redactor de PLANTILLA (solo para probar sin modelo; no está en el curso).

    Args:
        state: estado actual.
        contexto: secciones de contexto ya formateadas.

    Returns:
        Un borrador sencillo en español.
    """
    classification = state.get("classification") or {}
    return (
        f"Hola, gracias por escribirnos sobre {classification.get('topic', 'su consulta')}. "
        f"Hemos registrado su caso (urgencia {classification.get('urgency', 'medium')}) "
        "y le responderemos en breve."
    )


def write_response(state: EmailAgentState) -> Command[Literal["human_review", "send_reply"]]:
    """Redacta la respuesta con el contexto y decide si hace falta revisión humana.

    Args:
        state: estado con la clasificación, la búsqueda y el historial.

    Returns:
        Un ``Command`` que guarda el borrador y salta a ``human_review`` o a ``send_reply``.
    """
    classification = state.get("classification") or {}

    # Formateamos el contexto a partir de los datos en bruto, solo cuando hace falta
    context_sections = []
    if state.get("search_results"):
        formatted_docs = "\n".join([f"- {doc}" for doc in state["search_results"]])
        context_sections.append(f"Documentación relevante:\n{formatted_docs}")
    if state.get("customer_history"):
        context_sections.append(f"Nivel del cliente: {state['customer_history'].get('tier', 'standard')}")
    contexto = "\n".join(context_sections)

    if hay_clave():
        draft_prompt = f"""
        Redacta una respuesta a este correo de un cliente:
        {state['email_content']}

        Intención del correo: {classification.get('intent', 'unknown')}
        Nivel de urgencia: {classification.get('urgency', 'medium')}

        {contexto}

        Pautas:
        - Sé profesional y servicial
        - Atiende su preocupación concreta
        - Usa la documentación proporcionada cuando sea relevante
        - Sé breve
        - Responde en español de España
        """
        borrador = obtener_modelo().invoke(draft_prompt).content
    else:
        borrador = redactar_sin_modelo(state, contexto)

    # ¿Hace falta revisión humana? Urgencia alta/crítica o intención «complex»
    needs_review = (
        classification.get("urgency") in ["high", "critical"] or classification.get("intent") == "complex"
    )
    if needs_review:
        goto = "human_review"
        print("  Necesita aprobación")
    else:
        goto = "send_reply"
    return Command(update={"draft_response": borrador}, goto=goto)


def human_review(state: EmailAgentState) -> Command[Literal["send_reply", END]]:
    """Pausa el grafo para la revisión humana con ``interrupt`` y enruta según la decisión.

    Args:
        state: estado con el borrador y la clasificación.

    Returns:
        Un ``Command``: ``send_reply`` si se aprueba (con el texto editado, si lo hay) o ``END`` si se rechaza.

    Raises:
        ValueError: si la respuesta humana no es un diccionario (en Studio hay que elegir el formato JSON).
    """
    classification = state.get("classification") or {}

    # ¡interrupt() va PRIMERO! Todo el código anterior se reejecutaría al reanudar.
    human_decision = interrupt(
        {
            "email_id": state["email_id"],
            "original_email": state["email_content"],
            "draft_response": state.get("draft_response", ""),
            "urgency": classification.get("urgency"),
            "intent": classification.get("intent"),
            "action": "Revisa y aprueba o edita esta respuesta",
        }
    )

    if not isinstance(human_decision, dict):
        # El curso falla aquí con ``AttributeError: 'str' object has no attribute 'get'``.
        raise ValueError('La respuesta humana debe ser un diccionario, p. ej. {"approved": true}')

    if human_decision.get("approved"):
        return Command(
            update={"draft_response": human_decision.get("edited_response", state["draft_response"])},
            goto="send_reply",
        )
    # Rechazo: lo gestionará una persona directamente
    return Command(update={}, goto=END)


def send_reply(state: EmailAgentState) -> EmailAgentState:
    """Envía (simula) la respuesta.

    Args:
        state: estado con ``draft_response``.

    Returns:
        Un diccionario vacío (no hay nada que actualizar).
    """
    print(f"  Enviando respuesta: {state['draft_response'][:60]}...")
    return {}


def construir_grafo_email(checkpointer=None):
    """Construye el grafo del flujo de soporte por correo (laboratorio 6).

    Args:
        checkpointer: *checkpointer* para persistir el estado (imprescindible para ``interrupt``).
            Para servirlo con ``langgraph dev``/Studio se deja en ``None``: la plataforma pone el suyo.

    Returns:
        El grafo compilado.
    """
    builder = StateGraph(EmailAgentState)

    builder.add_node("read_email", read_email)
    builder.add_node("classify_intent", classify_intent)
    builder.add_node("search_documentation", search_documentation)
    builder.add_node("bug_tracking", bug_tracking)
    builder.add_node("write_response", write_response)
    builder.add_node("human_review", human_review)
    builder.add_node("send_reply", send_reply)

    # Las aristas de write_response → human_review/send_reply NO se declaran: las crea el Command
    builder.add_edge(START, "read_email")
    builder.add_edge("read_email", "classify_intent")
    builder.add_edge("classify_intent", "search_documentation")
    builder.add_edge("classify_intent", "bug_tracking")
    builder.add_edge("search_documentation", "write_response")
    builder.add_edge("bug_tracking", "write_response")
    builder.add_edge("send_reply", END)
    return builder.compile(checkpointer=checkpointer)


# Grafo para ``langgraph dev`` / Studio (sin checkpointer: lo aporta la plataforma).
graph_email = construir_grafo_email()


def entrada_correo(contenido: str, indice: int, remitente: str = "cliente@ejemplo.es") -> dict:
    """Crea el estado de entrada de un correo.

    Args:
        contenido: texto del correo.
        indice: número usado para el identificador del correo.
        remitente: dirección del remitente.

    Returns:
        El estado inicial con los tres campos de entrada.
    """
    return {"email_content": contenido, "sender_email": remitente, "email_id": f"email_{indice}"}


def demo_email() -> None:
    """Lección 6: un correo urgente (se pausa y se aprueba) y otro normal (se envía directamente)."""
    titulo("Lección 6 · Application: flujo de soporte por correo")
    if not hay_clave():
        print("  (sin clave del modelo: se usa el clasificador y el redactor de reglas)")
    app = construir_grafo_email(InMemorySaver())

    print("\n  — Correo urgente —")
    config = {"configurable": {"thread_id": "cliente_123"}}
    resultado = app.invoke(entrada_correo("¡Me han cobrado dos veces la suscripción! ¡Es urgente!", 123), config)
    print("  clasificación:", resultado["classification"])
    print("  nodo pendiente:", app.get_state(config).next)
    print("  borrador listo para revisar:", resultado["draft_response"][:60] + "...")
    print("  petición de revisión:", resultado["__interrupt__"][-1].value["action"])
    app.invoke(Command(resume={"approved": True}), config)
    print("  ¡Correo enviado con éxito!")

    print("\n  — Correo normal —")
    config = {"configurable": {"thread_id": "cliente_456"}}
    resultado = app.invoke(entrada_correo("¿Sabéis hasta cuándo dura la oferta?", 456), config)
    print("  ¿pausado?:", "__interrupt__" in resultado, "| ticket:", resultado["ticket_id"][:12] + "...")


CORREOS_LOTE = [
    "¡Me han cobrado dos veces la suscripción! ¡Es urgente!",
    "¿Estaría disponible en color azul?",
    "¿Podéis decirme hasta cuándo dura la oferta?",
    "¡La rueda no se queda en el coche!",
    "Mi suscripción terminará en unos meses, ¿cuál será la nueva tarifa?",
]


def demo_lote() -> None:
    """Lección 6: prueba por lotes con cinco correos y un ``thread_id`` distinto para cada uno."""
    titulo("Lección 6 · Prueba por lotes")
    app = construir_grafo_email(InMemorySaver())
    needs_approval = []
    for i, contenido in enumerate(CORREOS_LOTE):
        print(f"\n  email_{i}: {contenido}")
        thread_id = str(uuid.uuid4())  # un hilo por correo (una cadena: es lo que admiten todos los checkpointers)
        config = {"configurable": {"thread_id": thread_id}}
        resultado = app.invoke(entrada_correo(contenido, i), config)
        if "__interrupt__" in resultado:
            resultado["thread_id"] = thread_id
            needs_approval.append(resultado)
    print(f"\n  {len(needs_approval)} de {len(CORREOS_LOTE)} correos esperan aprobación.")
    for posicion, pendiente in enumerate(needs_approval):
        # Rechazamos el primero y aprobamos el resto, para ver los dos caminos
        decision = {"approved": posicion > 0}
        config = {"configurable": {"thread_id": pendiente["thread_id"]}}
        app.invoke(Command(resume=decision), config)
        print(f"  {pendiente['email_id']}: decisión {decision}")


def demo_error_busqueda() -> None:
    """Lección 6: un fallo del buscador se guarda como cadena y el agente sigue funcionando."""
    global SIMULAR_FALLO_BUSQUEDA
    titulo("Lección 6 · Error recuperable en la búsqueda")
    app = construir_grafo_email(InMemorySaver())
    SIMULAR_FALLO_BUSQUEDA = True
    try:
        config = {"configurable": {"thread_id": "error-1"}}
        resultado = app.invoke(entrada_correo("¿Cómo cambio mi contraseña?", 1), config)
    finally:
        SIMULAR_FALLO_BUSQUEDA = False
    print("  search_results:", resultado["search_results"])
    print("  🔍 El agente no cayó: el error viaja en el estado y el LLM puede verlo al redactar.")


LANGGRAPH_JSON = """{
  "dependencies": ["."],
  "graphs": {
    "email-workflow": "./01-Modulo-1-Ejemplo-Final.py:graph_email"
  },
  "env": "../../.env"
}"""

EJEMPLOS_STUDIO = """Entradas de ejemplo para Studio (EmailContent, SenderEmail, EmailID):

  Mi suscripción terminará en unos meses, ¿cuál será la nueva tarifa?
  cliente@ejemplo.es
  email_456

  ¡Me han cobrado dos veces la suscripción! ¡Es urgente!
  cliente@ejemplo.es
  email_123

  Para reanudar la revisión humana, responde en formato JSON:  {"approved": true}"""


def demo_estudio() -> None:
    """Lección 6: muestra el ``langgraph.json`` propuesto y las entradas de ejemplo para Studio."""
    titulo("Archivos de Studio (propuesta)")
    print("langgraph.json (colócalo en la carpeta de este ejemplo y ejecuta ``langgraph dev`` allí):\n")
    print(LANGGRAPH_JSON)
    print("\n" + EJEMPLOS_STUDIO)


DEMOS_SIN_MODELO = {
    "nodos": demo_nodos,
    "aristas": demo_aristas,
    "condicionales": demo_condicionales,
    "memoria": demo_memoria,
    "interrupt": demo_interrupt,
}
DEMOS_CORREO = {
    "email": demo_email,
    "lote": demo_lote,
    "error": demo_error_busqueda,
    "estudio": demo_estudio,
}
DEMOS_INTERACTIVAS = {"interactivo": demo_interactivo}


def main(argumentos: list) -> None:
    """Ejecuta las demos pedidas por la línea de comandos.

    Sin argumentos, ejecuta las de las lecciones 1 a 5 (no usan modelo). ``todas`` ejecuta todas menos
    ``interactivo``.

    Args:
        argumentos: nombres de demos (``nodos``, ``aristas``, ``condicionales``, ``memoria``, ``interrupt``,
            ``email``, ``lote``, ``error``, ``estudio``, ``interactivo``, ``todas``).
    """
    todas = {**DEMOS_SIN_MODELO, **DEMOS_CORREO, **DEMOS_INTERACTIVAS}
    pedidas = list(argumentos) or list(DEMOS_SIN_MODELO)
    if "todas" in pedidas:
        pedidas = [*DEMOS_SIN_MODELO, *DEMOS_CORREO]
    for nombre in pedidas:
        if nombre not in todas:
            print(f"Demo desconocida: «{nombre}». Opciones: {', '.join(todas)}, todas.")
            continue
        todas[nombre]()


if __name__ == "__main__":
    main(sys.argv[1:])
```

### Cómo ejecutarlo

```bash
cd "5- Quickstart - LangGraph Essentials - Python/01-Modulo-1-LangGraph-Essentials"
python 01-Modulo-1-Ejemplo-Final.py                 # lecciones 1 a 5 (sin modelo ni claves)
python 01-Modulo-1-Ejemplo-Final.py nodos aristas   # las que quieras, por nombre
python 01-Modulo-1-Ejemplo-Final.py email lote      # flujo de correo
python 01-Modulo-1-Ejemplo-Final.py todas           # todas menos «interactivo»
python 01-Modulo-1-Ejemplo-Final.py interactivo     # escribes tú las órdenes (como en el curso)
```

| Demo | Lección | Modelo / claves | Coste |
|---|---|---|---|
| `nodos` | 1 | No | Ninguno |
| `aristas` | 2 | No | Ninguno |
| `condicionales` | 3 | No | Ninguno |
| `memoria` | 4 | No | Ninguno |
| `interrupt` | 5 | No | Ninguno |
| `interactivo` | 5 | No (escribes tú) | Ninguno |
| `email`, `lote`, `error` | 6 | Opcional: con `OPENAI_API_KEY` usa `gpt-5-mini`; sin ella, reglas | Con clave: 2 llamadas por correo (`lote`: 10) |
| `estudio` | Studio | No | Ninguno (solo imprime) |

🔍 **Qué verás:** las demos 1–5 imprimen cada paso (qué ve cada nodo, qué estado queda). `email` ejecuta un correo urgente (se pausa en `human_review`, se reanuda con `{"approved": True}`) y otro normal (se envía directamente). `lote` procesa cinco correos con hilos distintos, rechaza el primer pendiente y aprueba el resto. `error` fuerza un fallo del buscador y muestra que el agente sigue.

⚠️ **Sin clave del modelo** el flujo de correo usa reglas por palabras clave: sirve para ver el **grafo** funcionando, no para valorar la calidad de un modelo. Con clave, la clasificación y el texto dependen del modelo y **pueden variar entre ejecuciones**. Para DeepSeek cambia `MODELO` (ver la cabecera del programa); no está probado.

---

## Fuentes

**Del curso**
- Transcripciones oficiales (`Course-Transcripts.txt`), texto «Getting Set Up» y cuadernos del repositorio `langchain-ai/lca-langgraph-essentials` (`python/`), recogidos en `_archivo/transcripciones-originales/01-Modulo-1-LangGraph-Essentials.md` y `_archivo/redundantes/00-Bienvenida-anterior.md`.
- Página del curso: <https://academy.langchain.com/courses/take/langgraph-essentials-python>.

**Documentación oficial consultada para los apartados 📘**
- Usar la API de grafos (`Command`, anotación de retorno, `defer=True`): <https://docs.langchain.com/oss/python/langgraph/use-graph-api>
- Persistencia (*checkpointers* y `thread_id`): <https://docs.langchain.com/oss/python/langgraph/persistence>
- Interrupciones (reglas, reejecución del nodo, `__interrupt__`, valores serializables): <https://docs.langchain.com/oss/python/langgraph/interrupts>
- Lo siguiente se comprobó **ejecutándolo** (`langgraph 1.2.17`, `langgraph-api 0.16.6`, `langgraph-sdk 0.4.9`, `langchain-core 1.7.0`): el comportamiento de `d` con ramas desiguales, `defer=True` y lista de orígenes; el orden de `get_state_history`; el `ValueError` sin `thread_id`; que `try/except Exception` captura la pausa; que reanudar en otro hilo no reanuda; que `draw_mermaid_png` usa por defecto `mermaid.ink`; y el servidor `langgraph dev` con el SDK.

**Siguiente:** este es el único módulo del curso. Después: la [Bienvenida](../00-Bienvenida-y-preparacion.md) (o, para profundizar, el curso 4: *Introduction to LangGraph*).

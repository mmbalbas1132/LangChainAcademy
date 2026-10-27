# Módulo 1 · Introducción a LangGraph — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** todos los *system prompts*, mensajes de ejemplo, descripciones de *tools* (docstrings) y mensajes de salida de este documento y de su ejemplo final están en **español de España**, y los prompts piden al modelo que responda en ese idioma. Los **nombres** de funciones, nodos, herramientas y campos del estado (`node_1`, `multiply`, `graph_state`, `messages`…) se mantienen en inglés porque son identificadores técnicos. Excepción inevitable: los resultados de servicios externos (p. ej. Tavily, en el Módulo 4) llegan en el idioma de cada fuente.

> 📁 **Dónde ejecutar:** los fragmentos de las lecciones asumen que los ejecutas desde la **carpeta raíz del curso** (`4- Introduction to LangGraph - Python/`) con el entorno activado; los notebooks originales se sustituyen por *scripts* de Python (ver la nota de la sección «Cómo usar esta guía»). El ejemplo final (`01-Modulo-1-Ejemplo-Final.py`) funciona lanzado **desde cualquier carpeta**. Guía de preparación: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> **Curso:** *Introduction to LangGraph - Python* (LangChain Academy) · **Módulo 1**
> **Qué es este documento:** reorganización *práctica* de `01-Modulo-1-Introduccion.md` (que se conserva intacto en `_archivo/transcripciones-originales/`, con las transcripciones completas y el código original en inglés).
> **Fuentes:** transcripciones oficiales, notebooks y carpeta `studio/` de `langchain-ai/langchain-academy` (`module-1/`) y, donde se indica con 📘, la documentación oficial de LangChain/LangGraph.
> **Idioma del código:** comentarios, docstrings, *prompts* y mensajes al modelo en español de España (en el curso original están en inglés).
> **Requisito previo:** [Bienvenida y preparación](../00-Bienvenida-y-preparacion.md) (entorno y claves). Es el primer módulo; no hay requisitos de módulos anteriores.

---

## Cómo usar esta guía

Cada lección sigue el mismo ritmo: `🎓 teoría → 💻 código inmediato → 🔍 lectura del resultado → 📌 tabla de conceptos`.

| Icono | Significado |
|---|---|
| 🎓 | Teoría basada en la transcripción del vídeo |
| 💻 | Código listo para copiar, comentado y con docstrings |
| 🔍 | Qué ha pasado / cómo leer el resultado |
| ⚠️ | Trampa frecuente o precaución |
| 📘 | **Ampliación oficial**: dato verificado en la documentación oficial que **no** aparece en el vídeo |
| 📌 | Tabla de conceptos de la lección |

> ⚠️ **De notebook a script.** El curso usa cuadernos de Jupyter. Aquí cada fragmento es **Python normal** (`python archivo.py`): se han quitado `%pip install` (las dependencias se instalan con `requirements.txt`), `getpass`/`_set_env` (las claves vienen del `.env` con `load_dotenv()`) y `display(Image(...draw_mermaid_png()))` (que descarga una imagen de un servicio web y solo luce en Jupyter). En su lugar se imprime el diagrama en texto con `draw_mermaid()`, que puedes pegar en <https://mermaid.live>. Si trabajas en Jupyter, puedes volver a la línea original.
>
> Los fragmentos de una misma lección **se acumulan**: cada bloque indica de cuál depende. Cuando un bloque dice «reutiliza `X`», X está definido en un bloque anterior de esa misma lección.

### Índice

| # | Lección | Qué aprenderás |
|---|---|---|
| 1 | [Motivación](#lección-1--motivación) | Cadenas vs. agentes, fiabilidad vs. control, pilares de LangGraph |
| 2 | [Simple Graph](#lección-2--simple-graph) | `StateGraph`, estado, nodos, aristas normales y condicionales |
| 3 | [LangSmith Studio](#lección-3--langsmith-studio) | `langgraph dev`, `langgraph.json`, hilos en Studio |
| 4 | [Chain](#lección-4--chain) | Mensajes, `bind_tools`, `MessagesState`, reductor `add_messages` |
| 5 | [Router](#lección-5--router) | `ToolNode`, `tools_condition`, el LLM como enrutador |
| 6 | [Agent](#lección-6--agent) | Arquitectura ReAct (actuar–observar–razonar), trazas en LangSmith |
| 7 | [Agent with Memory](#lección-7--agent-with-memory) | Checkpointers, `MemorySaver`, `thread_id` |
| 8 | [Introducción al despliegue (opcional)](#lección-8--introducción-al-despliegue-opcional) | API de LangGraph, SDK, despliegue en la nube |
| – | [Resumen](#resumen-del-módulo-1) | Chuleta, trampas y checklist |
| – | [Ejemplo final integrador](#ejemplo-final-integrador-del-módulo-1) | Un programa con todo lo visto |

---

## 0 · Preparación específica del Módulo 1

| Necesidad | Para qué |
|---|---|
| Entorno compartido activado y `pip install -r requirements.txt` | Paquetes (`langgraph`, `langchain-openai`…); ver la [Bienvenida](../00-Bienvenida-y-preparacion.md) |
| `OPENAI_API_KEY` en el `.env` de la raíz de `LangChainAcademy` | Todos los ejemplos con modelo usan `gpt-4o` (el modelo del curso) |
| `LANGSMITH_API_KEY` (opcional) | Trazas de la Lección 6 y despliegue de la Lección 8 |
| `langgraph-cli[inmem]` (ya en `requirements.txt`) | Studio local con `langgraph dev` (Lección 3) |
| Un navegador | Studio se abre en <https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024> |

Las demos `simple` y `mermaid` del ejemplo final **no necesitan clave**; el resto sí.

---

## Mapa mental del módulo

```
   CADENA (flujo fijo)            ROUTER (el LLM elige 1 paso)          AGENTE ReAct (bucle)
 START ─► LLM ─► END          START ─► LLM ──tool_call?──► tools ─► END     START ─► assistant ──tool_call?──► tools
                                                  │ no                                │ no                    │
                                                  ▼                                   ▼                       │
                                                 END                                 END   ◄──────────────────┘
                                                                                    (tools ─► assistant: BUCLE)

 Piezas de LangGraph:   ESTADO (TypedDict / MessagesState + reductor)   NODOS (funciones)   ARISTAS (normales / condicionales)
 Ejecución:             graph.invoke(estado_inicial)  ·  compile(checkpointer=…) + thread_id  → MEMORIA        (L.2 – L.7)
 Herramientas:          Studio (langgraph dev) · API + SDK (langgraph_sdk) · despliegue en la nube                (L.3, L.8)
```

---

## Lección 1 · Motivación

**Objetivo:** entender **por qué** existe LangGraph y cuál es la hoja de ruta del curso. (El vídeo no tiene notebook propio.)

### 1.1 Cadenas, agentes y el dilema fiabilidad–control

🎓 **Teoría.** Un modelo de lenguaje «solitario» es limitado: no accede a herramientas ni a contexto externo (documentación…) y por sí solo no ejecuta flujos de varios pasos. Por eso muchas aplicaciones montan un **flujo de control** con pasos antes y después de la llamada al LLM (llamadas a herramientas, pasos de *retrieval*…). Ese flujo es una **cadena** (*chain*): los mismos pasos ocurren **siempre** que se invoca, y por eso es muy **fiable**.

Para ciertos problemas interesa que el propio LLM **elija el flujo de control**. Definición sencilla de **agente**: *un flujo de control definido por un LLM*.

| | Quién define el flujo | Fiabilidad |
|---|---|---|
| **Cadena** | El desarrollador (fijo) | Alta |
| **Agente** | El LLM | Más baja cuanto más control se le da |

Hay un **gradiente** de control: en el extremo bajo está el **router** (un LLM controla *un único paso* y elige entre pocas opciones); en el extremo alto, un **agente totalmente autónomo** que elige cualquier secuencia de pasos o incluso se genera los suyos.

El inconveniente práctico: al subir el control que se da al LLM, **la fiabilidad cae**. **Esa es la motivación de LangGraph: «doblar» la curva de fiabilidad**, es decir, permitir agentes que mantengan la fiabilidad aunque tengan más control.

```
 fiabilidad ▲
            │ ● cadena (fija)
            │      ╲        sin LangGraph
            │        ╲___  ●  router
            │             ╲___
            │                  ╲___ ● agente autónomo
            └──────────────────────────────► control dado al LLM
            (LangGraph intenta «levantar» esta curva)
```

### 1.2 Grafos, pilares y relación con LangChain

🎓 **Teoría.** Se combina la **intuición del desarrollador** (pasos que quieres fijos: empezar → paso 1 → terminar en el paso 2) con el **control del LLM** (intercalarlo en puntos arbitrarios). Todo se expresa como **grafos**: **nodos** (los pasos: una llamada a herramienta, un paso de *retrieval*…) y **aristas** (*edges*, la conectividad entre nodos).

Pilares de LangGraph (cimientos de los módulos): **persistencia**, ***streaming***, ***human-in-the-loop*** y funciones avanzadas de **controlabilidad**. Además trae un **IDE visual** (Studio) para depurar y visualizar agentes.

LangGraph **encaja con LangChain** (integraciones de LLM, almacenes vectoriales…), pero **no es obligatorio usar LangChain con LangGraph**: LangChain aporta una interfaz común para invocar modelos y facilita cambiar de modelo.

### 1.3 Hoja de ruta del curso

| Módulo | Tema | Qué se construye |
|---|---|---|
| **1** | Fundamentos: Studio y abstracciones centrales | **Router** y **agente genérico** con llamada a herramientas |
| **2** | Memoria | **Chatbot con memoria** capaz de conversaciones largas (persistencia) |
| **3** | *Human-in-the-loop* y *streaming* | El agente del Módulo 1 con aprobación humana antes de la herramienta |
| **4** | Todo junto | **Asistente de investigación** personalizable (HITL, MapReduce, streaming, memoria) |
| **5** | Memoria a largo plazo | `Store`, perfil y colección, Trustcall, asistente de tareas |
| **6** | Despliegue | Plataforma, `langgraph.json`, *double texting*, *assistants* |

🎓 Los Módulos 1–3 sientan las bases; si ya eres un usuario avanzado, puedes ir más rápido y saltar al Módulo 4; si quieres asegurar los fundamentos, dedica más tiempo a los Módulos 1–3. (El vídeo original habla de «cuatro módulos»; el curso actual tiene seis.)

### 📌 Conceptos de la Lección 1

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Cadena** | Flujo de control fijo definido por el desarrollador; fiable | — |
| **Agente** | Flujo de control definido por un LLM | — |
| **Router** | Agente de bajo control: el LLM elige un paso entre pocas opciones | `tools_condition` (L.5) |
| **Fiabilidad vs. control** | Más control al LLM ⇒ menos fiabilidad; LangGraph busca mitigarlo | — |
| **Grafo** | Nodos (pasos) + aristas (conexiones) | `StateGraph` |
| **Pilares** | Persistencia, *streaming*, *human-in-the-loop*, controlabilidad | Módulos 2–6 |
| **LangGraph ≠ LangChain** | Se pueden usar juntos, pero no es obligatorio | — |

📘 **Ampliación oficial (documentación de LangGraph).** La documentación actual describe LangGraph como «*muy de bajo nivel y centrado por completo en la orquestación de agentes*» y destaca como beneficios: mezclar pasos deterministas y agénticos, persistencia, *human-in-the-loop*, memoria (corto y largo plazo), depuración con LangSmith y despliegue listo para producción. Además, con LangGraph **v1** la función prediseñada `create_react_agent` está **obsoleta** a favor de `create_agent` de LangChain (que añade un sistema de *middleware*); los grafos personalizados con `StateGraph`, los *checkpointers*, `interrupt()`, `Command`, `Send` y `MemorySaver` **siguen funcionando igual**. Este curso construye los agentes a mano con `StateGraph`, que es justo lo que sigue vigente. Fuentes: ver «Fuentes».

---

## Lección 2 · Simple Graph

**Objetivo:** construir un grafo mínimo con `StateGraph`: estado, nodos, aristas normales y condicionales; compilarlo e invocarlo.

### 2.1 Qué vamos a construir

🎓 **Teoría.** Un grafo simple con **tres nodos** (`node_1`, `node_2`, `node_3`) y un final:

```
 START ──► node_1 ──┬─(condicional)─► node_2 ──► END
   (arista normal)  └─(condicional)─► node_3 ──► END
```

- `START → node_1` es una **arista normal**: al iniciar siempre vamos al nodo 1.
- `node_1 → node_2 | node_3` es una **arista condicional**: una condición que definimos elige el siguiente nodo.
- Ambos acaban en `END`.

### 2.2 Estado y nodos

🎓 **Teoría.** El **estado** (*state*) es el objeto que se pasa entre los nodos y las aristas. Aquí es un diccionario (`TypedDict`) con **una clave**, `graph_state`. Los **nodos** son **funciones Python** que reciben el estado, leen `graph_state` (una cadena) y **la sobrescriben** con algo nuevo: el nodo 1 añade «soy», el 2 añade «feliz» y el 3 «triste».

💻 **Código** — `module-1/simple-graph.ipynb`

```python
"""Lección 2.2 · Estado y nodos del grafo simple."""
from typing_extensions import TypedDict


class State(TypedDict):
    """Estado del grafo: una única cadena que cada nodo va ampliando."""

    graph_state: str


def node_1(state: State) -> dict:
    """Primer nodo: añade «soy» a la frase.

    Args:
        state: estado actual del grafo.

    Returns:
        Actualización parcial del estado (por defecto sobrescribe la clave).
    """
    print("---Nodo 1---")
    return {"graph_state": state["graph_state"] + " soy"}


def node_2(state: State) -> dict:
    """Segundo nodo (rama «feliz»)."""
    print("---Nodo 2---")
    return {"graph_state": state["graph_state"] + " feliz."}


def node_3(state: State) -> dict:
    """Tercer nodo (rama «triste»)."""
    print("---Nodo 3---")
    return {"graph_state": state["graph_state"] + " triste."}
```

🔍 **Qué ha pasado.** Solo hay funciones normales: un nodo **devuelve un diccionario con las claves que quiere actualizar**; LangGraph lo aplica al estado. Como `graph_state` no tiene *reductor* (se verá en el Módulo 2 y en la Lección 4), **cada actualización sobrescribe** el valor anterior; por eso cada nodo lee primero el valor actual y le añade texto.

### 2.3 La arista condicional

🎓 **Teoría.** Una arista condicional es **una función más**: recibe el estado y **devuelve el nombre del siguiente nodo**. Aquí no se usa el estado (es un ejemplo de juguete): se reparte al **50 %** entre el nodo 2 y el 3 con un número aleatorio (si es menor que 0,5, nodo 2; si no, nodo 3). En ejemplos reales se razonaría sobre el estado. Idea clave: **los nodos son funciones que actualizan el estado; la arista condicional es una función que dice a qué nodo ir después**.

💻 **Código** (reutiliza `State` de 2.2)

```python
"""Lección 2.3 · Arista condicional: una función que devuelve el nombre del siguiente nodo."""
import random
from typing import Literal


def decide_mood(state: State) -> Literal["node_2", "node_3"]:
    """Decide el siguiente nodo (al azar al 50 %).

    Args:
        state: estado actual del grafo. Normalmente se leería para decidir;
            aquí no se usa porque es un ejemplo de juguete.

    Returns:
        El nombre del nodo al que ir: ``"node_2"`` o ``"node_3"``.
    """
    if random.random() < 0.5:
        return "node_2"   # el 50 % de las veces
    return "node_3"       # el otro 50 %
```

### 2.4 Construir, compilar e invocar

🎓 **Teoría.** Se junta todo con la clase **`StateGraph`**, inicializada con el esquema de estado (se suele llamar `builder`):

1. `add_node("nombre", función)` por cada nodo.
2. `add_edge(START, "node_1")`: arista normal desde el nodo inicial virtual `START`.
3. `add_conditional_edges("node_1", decide_mood)`: arista condicional con la función de arriba.
4. `add_edge("node_2", END)` y `add_edge("node_3", END)`.
5. **`compile()`**: realiza comprobaciones básicas de estructura y devuelve el grafo ejecutable.

Los grafos implementan el protocolo **runnable** (el estándar de LangChain), con métodos como **`invoke`**, que ejecuta **todo el grafo de forma síncrona** (espera a cada paso) y devuelve el **estado final**.

💻 **Código** (reutiliza `State`, `node_1/2/3` y `decide_mood`)

```python
"""Lección 2.4 · Construir, compilar e invocar el grafo simple."""
from langgraph.graph import END, START, StateGraph

# Construcción del grafo
builder = StateGraph(State)
builder.add_node("node_1", node_1)
builder.add_node("node_2", node_2)
builder.add_node("node_3", node_3)

# Lógica: aristas normales y condicional
builder.add_edge(START, "node_1")
builder.add_conditional_edges("node_1", decide_mood)
builder.add_edge("node_2", END)
builder.add_edge("node_3", END)

# Compilar (comprueba la estructura)
graph = builder.compile()

# Ver el grafo: en el notebook se usa display(Image(graph.get_graph().draw_mermaid_png()));
# en un script imprimimos el diagrama como texto Mermaid (pégalo en https://mermaid.live).
print(graph.get_graph().draw_mermaid())

# Invocar con un valor inicial para el estado
print(graph.invoke({"graph_state": "Hola, esto es Manuel;"}))
```

🔍 **Qué ha pasado.** Ejecútalo varias veces: unas veces el resultado acaba en «…soy feliz.» (pasó por el nodo 2) y otras en «…soy triste.» (nodo 3). Se imprime cada nodo por el que pasa. En el diagrama, la **línea discontinua** (`-.->`) marca la arista condicional.

⚠️ **Trampa: el nombre devuelto debe existir.** La función condicional devuelve **cadenas con nombres de nodo**; si escribes uno que no has añadido con `add_node`, falla al ejecutar. La anotación `Literal["node_2", "node_3"]` documenta las opciones y ayuda a que el diagrama muestre las ramas posibles.

📘 **Ampliación oficial (documentación de la Graph API).**

- El esquema de estado puede ser un **`TypedDict`** (el predeterminado), un **`dataclass`** (si quieres valores por defecto) o un modelo **Pydantic** (valida recursivamente los datos, pero es más lento). Este curso usa `TypedDict`.
- Cada clave del estado tiene su propio reductor; **sin reductor, una actualización sustituye el valor** guardado.
- La función de una arista condicional puede devolver el nombre del siguiente nodo o **una lista de nodos** (se ejecutan en paralelo en el siguiente *super-paso*); también se admite pasar un diccionario que traduzca los valores devueltos a nombres de nodo.
- **Es obligatorio compilar** el grafo antes de usarlo; `compile()` valida la estructura (por ejemplo, detecta nodos huérfanos) y es donde se pasan *checkpointers* y puntos de interrupción.

### 📌 Conceptos de la Lección 2

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Estado (*state*)** | Esquema compartido que circula por el grafo | `class State(TypedDict): …` |
| **Nodo** | Función que recibe el estado y devuelve una actualización parcial | `builder.add_node("n", fn)` |
| **Arista normal** | Conexión fija entre dos nodos | `builder.add_edge(A, B)` |
| **Arista condicional** | Función que devuelve el nombre del siguiente nodo | `builder.add_conditional_edges("n", fn)` |
| **`START` / `END`** | Nodos virtuales de entrada y salida | `from langgraph.graph import START, END` |
| **`StateGraph`** | Constructor del grafo a partir de un esquema de estado | `StateGraph(State)` |
| **`compile()`** | Valida la estructura y devuelve el grafo ejecutable | `graph = builder.compile()` |
| **Runnable / `invoke`** | Ejecuta el grafo completo y devuelve el estado final | `graph.invoke({...})` |
| **Sobrescritura por defecto** | Sin reductor, cada actualización sustituye el valor | — |

---

## Lección 3 · LangSmith Studio

**Objetivo:** usar **Studio** para visualizar, ejecutar y depurar grafos. (Sin notebook propio: se trabaja con la carpeta `studio/` del módulo.)

### 3.1 Qué es Studio y cómo se organiza

🎓 **Teoría.** Cada módulo del repositorio tiene su carpeta y, dentro, un directorio **`studio/`** con tres cosas:

- un `requirements.txt` con los paquetes necesarios,
- varios **scripts de Python**, uno por grafo (el mismo código que el notebook, «capturado» como script),
- un archivo **`.env`** con las claves de API (es lo único que hay que preparar a mano en cada módulo).

Todo está encapsulado y se puede cargar ese directorio como proyecto en Studio. Studio es un **IDE a medida** para ver y probar agentes de LangGraph: levanta un **servidor de desarrollo local** que se lanza con `langgraph dev` en esa carpeta. Desde la grabación original, Studio funciona en **Mac, Windows o Linux** (antes solo en Mac y con Docker).

💻 **Pasos** (terminal, dentro de la carpeta `studio/` del módulo del repositorio oficial)

```bash
langgraph dev
# → API:        http://127.0.0.1:2024        (documentación en /docs)
# → Studio UI:  https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024
```

🖱️ **Qué se hace en la interfaz** (según el vídeo)

| # | Acción | Resultado |
|---|---|---|
| 1 | Elegir el grafo `simple_graph` | Se dibuja el grafo y aparece el campo de entrada del estado |
| 2 | Escribir el estado inicial (como en el notebook) y pulsar enviar | Se ejecuta; se ve qué hizo cada nodo, su entrada y salida |
| 3 | Crear un **hilo nuevo** y repetir con otro nombre | Otra ejecución, que puede ir por el otro nodo (la arista es aleatoria) |
| 4 | Volver a un hilo anterior | Se consultan las invocaciones previas (el hilo captura el historial) |

🎓 Un **hilo** (*thread*) agrupa distintas invocaciones del grafo; por ahora piénsalo como «la captura del historial de cualquier ejecución». Se estudia en profundidad más adelante (Lección 7 y Módulo 2).

### 3.2 `langgraph.json`: qué grafos sirve Studio

🎓 **Teoría.** El archivo **`langgraph.json`** declara qué grafos están disponibles. Cada entrada apunta a **un archivo y a la variable que contiene el grafo compilado** (`./archivo.py:variable`). Los *scripts* de Studio **no necesitan un checkpointer**: la API de LangGraph que hay debajo de Studio aporta su propia capa de persistencia (Postgres), sin que tengas que preocuparte por ella.

💻 **Código** — `module-1/studio/langgraph.json` (original del curso)

```json
{
  "dockerfile_lines": [],
  "graphs": {
    "simple_graph": "./simple.py:graph",
    "router": "./router.py:graph",
    "agent": "./agent.py:graph"
  },
  "env": "./.env",
  "python_version": "3.11",
  "dependencies": ["."]
}
```

💻 **Cómo servir el ejemplo final de este módulo con Studio** (adaptación nuestra; ver el recuadro de pruebas)

El ejemplo final deja los grafos como variables de módulo (`graph_simple`, `graph_router`, `graph_agent`). Un `langgraph.json` colocado en esta carpeta (`01-Modulo-1-Introduccion/`) podría ser:

```json
{
  "graphs": {
    "simple_graph": "./01-Modulo-1-Ejemplo-Final.py:graph_simple",
    "router": "./01-Modulo-1-Ejemplo-Final.py:graph_router",
    "agent": "./01-Modulo-1-Ejemplo-Final.py:graph_agent"
  },
  "env": "../../.env",
  "dependencies": ["."]
}
```

> **Qué se ha probado y qué no:** con un `langgraph.json` equivalente (con `env` apuntando a un `.env` local), `langgraph dev` arrancó en un contenedor Linux con una clave falsa, listó los tres grafos (`agent`, `simple_graph`, `router`) y el SDK ejecutó `simple_graph` de principio a fin. **No** se ha probado la interfaz de Studio en el navegador ni con claves reales. La ruta `"../../.env"` (el `.env` compartido de la raíz) es una **sugerencia nuestra, no del curso**: si Studio no lo encuentra, copia el `.env` a esta carpeta, como hace el curso. Si el puerto 2024 está ocupado, `langgraph dev` elige otro y lo muestra en su salida.

⚠️ **Trampas de Studio**

- Hay que preparar el **`.env` de cada carpeta `studio/`** (en el repositorio oficial); el comando del README lo hace por ti (ver la [Bienvenida](../00-Bienvenida-y-preparacion.md)).
- Studio **no funciona en Google Colab** (los notebooks originales lo avisan con una excepción).
- Si lo lanzas desde otra carpeta, `langgraph dev` no encontrará `langgraph.json`: ejecútalo **donde esté ese archivo**.

📘 **Ampliación oficial (documentación de LangSmith).**

- La documentación actual llama a este entorno **LangSmith Studio**: «un IDE de agentes especializado que permite visualizar, interactuar y depurar sistemas agénticos».
- En `langgraph.json`, **`graphs`** asigna a cada identificador de grafo su ubicación con el formato `ruta/archivo.py:variable`; la variable puede ser **un grafo compilado o una función que lo construye**, y **un mismo archivo puede definir varios grafos**. Los clientes eligen el grafo pasando su identificador como `assistant_id` (se verá en la Lección 8).
- **`env`** acepta una **ruta a un archivo** (`"./.env"`) o un **objeto** con las variables en línea; para producción se recomienda definirlas en el entorno del despliegue y no en el archivo.
- `dependencies: ["."]` lee las dependencias del proyecto local; también admite nombres de paquetes.

### 📌 Conceptos de la Lección 3

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Studio** | IDE visual para ejecutar, ver y depurar grafos | `langgraph dev` |
| **Carpeta `studio/`** | `requirements.txt` + scripts por grafo + `.env` | — |
| **`langgraph.json`** | Declara los grafos servidos (`archivo.py:variable`) | `"graphs": {"agent": "./agent.py:graph"}` |
| **Hilo (*thread*)** | Colección de ejecuciones/estados de una conversación | Panel de hilos de Studio |
| **Persistencia en Studio** | La API aporta su propio almacenamiento: no hace falta `checkpointer` | — |

---

## Lección 4 · Chain

**Objetivo:** usar **mensajes como estado** (`MessagesState`) y **enlazar herramientas a un modelo de chat**; construir una cadena sencilla.

### 4.1 Mensajes y modelos de chat

🎓 **Teoría.** Los **modelos de chat** interactúan con **mensajes**. Se crea una lista de mensajes (aquí, una conversación entre una IA y un humano) y cada mensaje puede llevar un **nombre** además del contenido. Esa lista se pasa directamente al modelo (`ChatOpenAI`, modelo `gpt-4o`) y se obtiene un **`AIMessage`**: su `content` (una cadena) y sus **metadatos de respuesta** (tokens del *prompt*, nombre del modelo…).

💻 **Código** — `module-1/chain.ipynb`

```python
"""Lección 4.1 · Mensajes y modelo de chat."""
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage
from langchain_openai import ChatOpenAI

load_dotenv()  # OPENAI_API_KEY desde el .env de la raíz

# Una conversación: la IA y el humano, con nombres opcionales
messages = [AIMessage(content="¿Así que estabas investigando mamíferos marinos?", name="Modelo")]
messages.append(HumanMessage(content="Sí, exacto.", name="Manuel"))
messages.append(AIMessage(content="Genial, ¿sobre qué quieres aprender?", name="Modelo"))
messages.append(HumanMessage(content="Quiero saber cuál es el mejor sitio de España para ver orcas.", name="Manuel"))

for m in messages:
    m.pretty_print()   # formato legible: tipo de mensaje + contenido

# El modelo del curso. Se le pasa la lista de mensajes completa.
llm = ChatOpenAI(model="gpt-4o")
result = llm.invoke(messages)

print(type(result))              # <class 'langchain_core.messages.ai.AIMessage'>
print(result.content)            # el texto de la respuesta
print(result.response_metadata)  # token_usage, model_name, finish_reason…
```

🔍 **Qué ha pasado.** `invoke` devuelve un **`AIMessage`**. Su `content` es la respuesta; `response_metadata` contiene datos como el **uso de tokens** y el **nombre del modelo**. La interfaz (`invoke`, `stream`…) es la misma para todos los modelos de chat de LangChain.

### 4.2 Enlazar herramientas (`bind_tools`)

🎓 **Teoría.** A veces queremos conectar el modelo a una **herramienta externa** (p. ej. una API que exige un *payload* concreto). Se define una función (`multiply`, con tipos y docstring) y se llama a **`llm.bind_tools([multiply])`**: el modelo «conoce» la función y puede convertir **lenguaje natural en la carga útil** para ejecutarla. Al preguntar «¿cuánto es 2 multiplicado por 3?» **no obtenemos contenido**, sino una **llamada a herramienta** (*tool call*) con el **nombre** de la función y sus **argumentos**. La herramienta **no se ejecuta**: el modelo solo prepara la llamada.

💻 **Código** (reutiliza `llm` de 4.1)

```python
"""Lección 4.2 · Enlazar una herramienta al modelo."""


def multiply(a: int, b: int) -> int:
    """Multiplica a por b.

    Args:
        a: primer entero.
        b: segundo entero.

    Returns:
        El producto de a y b.
    """
    return a * b


# El modelo lee el nombre, los tipos y el docstring de la función
llm_with_tools = llm.bind_tools([multiply])

tool_call = llm_with_tools.invoke([HumanMessage(content="¿Cuánto es 2 multiplicado por 3?", name="Manuel")])
print(tool_call.tool_calls)
# → [{'name': 'multiply', 'args': {'a': 2, 'b': 3}, 'id': '…', 'type': 'tool_call'}]
```

🔍 **Qué ha pasado.** El `AIMessage` llega con el `content` vacío y la lista **`tool_calls`**. Cada elemento trae `name`, `args` y un `id` que luego sirve para emparejar la respuesta de la herramienta.

### 4.3 Mensajes como estado y el reductor `add_messages`

🎓 **Teoría.** ¿Cómo usar mensajes como **estado del grafo**? Con un `TypedDict` con una clave `messages` que es una lista de mensajes. Pero recuerda: **por defecto LangGraph sobrescribe** el valor de la clave al actualizar. Aquí queremos **añadir** a la lista cada vez (para conservar el historial). Eso motiva las funciones **reductoras** (*reducers*): al anotar la clave con un reductor, el grafo **añade** en vez de sobrescribir. `add_messages` es un reductor integrado, tan común que LangGraph trae el estado **`MessagesState`** ya listo (clave `messages` + `add_messages`). Se puede **heredar** de él para añadir más claves.

💻 **Código**

```python
"""Lección 4.3 · Tres formas de definir el estado de mensajes."""
from typing import Annotated

from langchain_core.messages import AIMessage, AnyMessage, HumanMessage
from langgraph.graph import MessagesState
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict


# (a) Sin reductor: cada actualización SOBRESCRIBE la lista de mensajes.
class MessagesStateSinReductor(TypedDict):
    messages: list[AnyMessage]


# (b) Con el reductor add_messages: cada actualización AÑADE a la lista.
class MessagesStateConReductor(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]


# (c) El estado prediseñado (equivale a (b)); se hereda para añadir más claves si hace falta.
class MessagesState(MessagesState):
    """Clave ``messages`` + reductor ``add_messages`` ya incluidos."""


# Probar el reductor por separado: añade el mensaje nuevo a la lista inicial.
initial_messages = [
    AIMessage(content="¡Hola! ¿En qué puedo ayudarte?", name="Modelo"),
    HumanMessage(content="Busco información sobre biología marina.", name="Manuel"),
]
new_message = AIMessage(content="Claro. ¿Qué te interesa en concreto?", name="Modelo")

print(add_messages(initial_messages, new_message))   # lista con los 3 mensajes
```

📘 **Ampliación oficial (documentación de la Graph API).** `MessagesState` es un estado prediseñado con una sola clave `messages` y el reductor `add_messages`; puedes **heredar** de él para añadir campos (el ejemplo oficial añade `documents: list[str]`). `add_messages` además **actualiza por identificador**: si un mensaje nuevo tiene el mismo `id` que uno existente, lo reemplaza (se aprovecha en el Módulo 2 para borrar y editar mensajes).

> **Aviso de verificación:** la parte sobre «actualiza por `id`» es comportamiento conocido de `add_messages` que se estudia en el Módulo 2; aquí solo se anticipa.

### 4.4 La cadena como grafo

🎓 **Teoría.** Se define `MessagesState`, **un único nodo** (la llamada al modelo con herramientas, que recibe los mensajes del estado) y las aristas `START → LLM con herramientas → END`. Se compila, se visualiza y se invoca con **dos tipos de entrada**: un simple «hola» (respuesta en lenguaje natural) y un mensaje que debe provocar una **llamada a herramienta** (el último mensaje es un `AIMessage` con `tool_calls`; igual que en aislamiento, pero dentro de LangGraph).

💻 **Código** (reutiliza `llm_with_tools` y `MessagesState`)

```python
"""Lección 4.4 · La cadena: START → LLM con herramientas → END."""
from langgraph.graph import END, START, StateGraph


def tool_calling_llm(state: MessagesState) -> dict:
    """Nodo: invoca al modelo (con herramientas) con los mensajes del estado.

    Args:
        state: estado con la clave ``messages``.

    Returns:
        ``{"messages": [respuesta]}``; el reductor ``add_messages`` la añade al historial.
    """
    return {"messages": [llm_with_tools.invoke(state["messages"])]}


builder = StateGraph(MessagesState)
builder.add_node("tool_calling_llm", tool_calling_llm)
builder.add_edge(START, "tool_calling_llm")
builder.add_edge("tool_calling_llm", END)
graph = builder.compile()

print(graph.get_graph().draw_mermaid())   # en Jupyter: display(Image(graph.get_graph().draw_mermaid_png()))

# Entrada 1: un saludo → respuesta en lenguaje natural
messages = graph.invoke({"messages": HumanMessage(content="¡Hola!")})
for m in messages["messages"]:
    m.pretty_print()

# Entrada 2: debe provocar una llamada a herramienta
messages = graph.invoke({"messages": HumanMessage(content="Multiplica 2 y 3")})
for m in messages["messages"]:
    m.pretty_print()
```

🔍 **Qué ha pasado.** En el segundo caso el último mensaje es un `AIMessage` con **`Tool Calls: multiply (…) Args: a: 2, b: 3`**. **Nadie ejecuta la herramienta**: esta cadena solo llega hasta la *petición*. Ejecutarla es el trabajo del siguiente paso (el router).

⚠️ **Trampa: `invoke` acepta un mensaje suelto.** `{"messages": HumanMessage(...)}` funciona porque el reductor `add_messages` convierte un mensaje individual en lista; con el esquema sin reductor (a) necesitarías pasar una lista.

### 📌 Conceptos de la Lección 4

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Mensaje (`HumanMessage`, `AIMessage`)** | Unidad de conversación con rol, `content` y `name` opcional | `HumanMessage(content="…", name="Manuel")` |
| **Modelo de chat** | Recibe mensajes y devuelve un `AIMessage` | `ChatOpenAI(model="gpt-4o")` |
| **`response_metadata`** | Tokens, modelo, motivo de parada… | `result.response_metadata` |
| **Herramienta (*tool*)** | Función con tipos y docstring que el modelo puede pedir ejecutar | `def multiply(a: int, b: int) -> int` |
| **`bind_tools`** | Enlaza herramientas al modelo | `llm.bind_tools([multiply])` |
| **`tool_calls`** | Petición estructurada (nombre + argumentos + id) | `msg.tool_calls` |
| **Reductor (*reducer*)** | Función que combina el valor antiguo con el nuevo en vez de sobrescribir | `Annotated[list, add_messages]` |
| **`add_messages`** | Reductor que añade mensajes al historial | `from langgraph.graph.message import add_messages` |
| **`MessagesState`** | Estado prediseñado con `messages` + `add_messages` | `from langgraph.graph import MessagesState` |

---

## Lección 5 · Router

**Objetivo:** enrutar según si el modelo **llama o no a una herramienta**.

### 5.1 La idea: el LLM como router

🎓 **Teoría.** Se construye un grafo con mensajes como estado y un modelo con herramientas que hace **una de dos cosas**: devolver una **llamada a herramienta** (si la entrada es relevante para ella) o devolver una **respuesta en lenguaje natural**. Es un **router simple**: el modelo enruta entre dos opciones y dirige el flujo de control de la aplicación; es un tipo sencillo de **agente**.

Dos ideas nuevas respecto a la cadena:

1. Un nodo que **realmente ejecute** la herramienta (el **`ToolNode`** integrado, al que se le pasa la lista de funciones).
2. Una arista condicional que **mira la salida del modelo** y enruta al nodo de herramientas si es una llamada a herramienta, o **termina** si no: la **`tools_condition`** integrada.

```
 START ─► tool_calling_llm ──(tools_condition)──► tools ─► END     (si el último mensaje trae tool_calls)
                      └────────────────────────────► END           (si es una respuesta normal)
```

### 5.2 Construir el router

💻 **Código** — `module-1/router.ipynb`

```python
"""Lección 5 · Router con ToolNode y tools_condition."""
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

load_dotenv()


def multiply(a: int, b: int) -> int:
    """Multiplica a por b.

    Args:
        a: primer entero.
        b: segundo entero.

    Returns:
        El producto de a y b.
    """
    return a * b


llm = ChatOpenAI(model="gpt-4o")
llm_with_tools = llm.bind_tools([multiply])


def tool_calling_llm(state: MessagesState) -> dict:
    """Nodo: el modelo decide entre responder o pedir una herramienta."""
    return {"messages": [llm_with_tools.invoke(state["messages"])]}


builder = StateGraph(MessagesState)
builder.add_node("tool_calling_llm", tool_calling_llm)
builder.add_node("tools", ToolNode([multiply]))          # ejecuta las herramientas pedidas
builder.add_edge(START, "tool_calling_llm")
builder.add_conditional_edges(
    "tool_calling_llm",
    # Si el último mensaje del asistente es una llamada a herramienta → va a "tools".
    # Si NO lo es → va a END.
    tools_condition,
)
builder.add_edge("tools", END)
graph = builder.compile()

print(graph.get_graph().draw_mermaid())
```

### 5.3 Invocarlo con dos entradas

🎓 **Teoría.** Con una entrada relevante para la herramienta («multiplica 3 y 4»): el modelo responde con la llamada, la arista condicional lo detecta, se **ejecuta la herramienta** y se devuelve un **mensaje de herramienta** (`ToolMessage`). Con un simple «hello world»: el modelo contesta en lenguaje natural y el grafo **va directo a `END`** sin pasar por `tools`.

💻 **Código** (reutiliza `graph`)

```python
# Entrada relevante: el modelo pide la herramienta y el ToolNode la ejecuta
messages = graph.invoke({"messages": [HumanMessage(content="Hola, ¿cuánto es 2 multiplicado por 2?")]})
for m in messages["messages"]:
    m.pretty_print()

# Entrada irrelevante: respuesta directa, sin pasar por "tools"
messages = graph.invoke({"messages": [HumanMessage(content="Hola, ¿qué tal?")]})
for m in messages["messages"]:
    m.pretty_print()
```

🔍 **Qué ha pasado.** En el primer caso verás tres mensajes: el humano, el `AIMessage` con `Tool Calls` y el **`Tool Message`** con el resultado (`4`). En el segundo, solo el humano y la respuesta del modelo. **Observa que, tras la herramienta, el grafo termina**: el usuario recibe el mensaje de herramienta, no una frase del modelo. Esa limitación es la que corrige la Lección 6.

### 5.4 El router en Studio

🖱️ **Pasos** (según el vídeo, carpeta `studio/` del módulo, archivo `router.py` = mismo código que el notebook)

| # | Acción | Resultado |
|---|---|---|
| 1 | Abrir el grafo `router` y escribir «Hi, I'm Lance» (o «Hola, soy Manuel») | No hay llamada a herramienta: respuesta directa |
| 2 | Crear un **hilo nuevo** y escribir «multiply 2 and 3» | El flujo pasa por el nodo `tools`; Studio muestra el nombre de la herramienta y sus argumentos bien formateados |
| 3 | Entrar en el paso de herramienta | Se ve el `ToolMessage` con el resultado |
| 4 | Comparar con el hilo anterior | Las salidas directas del LLM van a `END`; las llamadas a herramienta, al nodo de herramientas y luego al usuario |

⚠️ **Trampa: `Google Colab`.** El notebook original lanza una excepción si detecta Colab, porque Studio no funciona allí.

📘 **Ampliación oficial (referencia de LangGraph).** `ToolNode` y `tools_condition` residen en el paquete **`langgraph-prebuilt`**, que se instala con `langgraph`; este curso los importa de `langgraph.prebuilt`. Con LangGraph **v1** la documentación recomienda `create_agent` (de LangChain) para los agentes de uso común, mientras que `StateGraph` + `ToolNode` es el camino «a mano» que enseña este curso.

### 📌 Conceptos de la Lección 5

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Router** | El LLM elige entre responder o llamar a una herramienta | — |
| **`ToolNode`** | Nodo prediseñado que ejecuta las herramientas pedidas y devuelve `ToolMessage` | `builder.add_node("tools", ToolNode([multiply]))` |
| **`tools_condition`** | Arista condicional: `tools` si hay `tool_calls`, `END` si no | `builder.add_conditional_edges("llm", tools_condition)` |
| **`ToolMessage`** | Resultado de ejecutar una herramienta | Aparece en `messages` |
| **Control de flujo por el LLM** | La salida del modelo decide la ruta | — |

---

## Lección 6 · Agent

**Objetivo:** convertir el router en un **agente ReAct** con bucle.

### 6.1 La idea: ReAct

🎓 **Teoría.** En el router, tras ejecutar la herramienta devolvíamos su mensaje al usuario. **¿Y si ese mensaje de herramienta volviera al modelo?** Esa es la idea clave de **ReAct**, con tres componentes:

| Componente | Qué hace |
|---|---|
| **Act** (actuar) | El modelo llama a herramientas |
| **Observe** (observar) | La salida de la herramienta se pasa de vuelta al modelo |
| **Reason** (razonar) | El modelo razona sobre esa salida y decide: otra herramienta o terminar |

El bucle continúa **mientras el modelo siga llamando a herramientas**; cuando responde en lenguaje natural, termina. En la práctica se añaden otras condiciones, como un **límite máximo de recursión**. La modificación es mínima: **una arista de `tools` de vuelta al asistente**.

```
 START ─► assistant ──tool_call?──► tools ──┐
              ▲  │ no                        │
              │  ▼                           │
              │ END                          │
              └──────────────────────────────┘   ← la arista nueva (tools → assistant)
```

### 6.2 Herramientas, mensaje de sistema y nodo

💻 **Código** — `module-1/agent.ipynb`

```python
"""Lección 6.2 · Tres herramientas aritméticas y el nodo asistente."""
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import MessagesState

load_dotenv()


def multiply(a: int, b: int) -> int:
    """Multiplica a por b.

    Args:
        a: primer entero.
        b: segundo entero.
    """
    return a * b


def add(a: int, b: int) -> int:
    """Suma a y b.

    Args:
        a: primer entero.
        b: segundo entero.
    """
    return a + b


def divide(a: int, b: int) -> float:
    """Divide a entre b.

    Args:
        a: dividendo.
        b: divisor.
    """
    return a / b


tools = [add, multiply, divide]
llm = ChatOpenAI(model="gpt-4o")

# El notebook desactiva la llamada paralela a herramientas porque las operaciones son
# secuenciales (OpenAI las hace en paralelo por defecto, por eficiencia). Pruébalo a tu gusto.
llm_with_tools = llm.bind_tools(tools, parallel_tool_calls=False)

# Mensaje de sistema: instrucciones generales del «agente» (en el curso, en inglés)
sys_msg = SystemMessage(content="Eres un asistente útil encargado de hacer cálculos aritméticos con un conjunto de datos.")


def assistant(state: MessagesState) -> dict:
    """Nodo asistente: mensaje de sistema + historial → modelo con herramientas.

    Args:
        state: estado con el historial de mensajes.

    Returns:
        ``{"messages": [respuesta]}``.
    """
    return {"messages": [llm_with_tools.invoke([sys_msg] + state["messages"])]}
```

### 6.3 Cerrar el bucle y ejecutarlo

🎓 **Teoría.** El grafo es como el del router, pero el nodo del modelo se llama **`assistant`** y hay un enlace **`tools → assistant`**. Al pedirle «suma 3 y 4, multiplica ese resultado por 2, divide ese resultado final entre 5» se ven tres llamadas **secuenciales**: `add(3,4)` = 7 → vuelve al modelo → `multiply(7,2)` = 14 → vuelve → `divide(14,5)` = 2,8 → respuesta final en lenguaje natural.

💻 **Código** (reutiliza `tools`, `assistant`)

```python
"""Lección 6.3 · El agente ReAct: la arista tools → assistant cierra el bucle."""
from langgraph.graph import START, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

builder = StateGraph(MessagesState)

# Nodos: hacen el trabajo
builder.add_node("assistant", assistant)
builder.add_node("tools", ToolNode(tools))

# Aristas: determinan cómo se mueve el flujo de control
builder.add_edge(START, "assistant")
builder.add_conditional_edges(
    "assistant",
    # Si el último mensaje del asistente es una llamada a herramienta → "tools"; si no → END
    tools_condition,
)
builder.add_edge("tools", "assistant")   # ← LA pieza nueva respecto al router
react_graph = builder.compile()

print(react_graph.get_graph(xray=True).draw_mermaid())

messages = [HumanMessage(content="Suma 3 y 4. Multiplica el resultado por 2. Divide el resultado entre 5.")]
messages = react_graph.invoke({"messages": messages})
for m in messages["messages"]:
    m.pretty_print()
```

🔍 **Qué ha pasado.** Lee la salida en orden: humano → `AIMessage` con `add(3,4)` → `ToolMessage` «7» → `AIMessage` con `multiply(7,2)` → `ToolMessage` «14» → `AIMessage` con `divide(14,5)` → `ToolMessage` «2.8» → respuesta final. Cada `ToolMessage` vuelve al modelo (**observar**), que **razona** y decide el siguiente paso.

⚠️ **Trampa: el bucle no tiene freno propio.** Mientras el modelo siga llamando herramientas, el grafo sigue girando. LangGraph tiene un límite de recursión que lanza `GraphRecursionError` al superarse. 📘 En LangGraph ≥ 1.0.6 el límite por defecto es de **1000 pasos**; se cambia con `graph.invoke(entrada, {"recursion_limit": N})` (clave independiente, **no** va dentro de `configurable`).

### 6.4 Trazas con LangSmith

🎓 **Teoría.** **LangSmith** es la plataforma de LangChain para **trazabilidad y evaluación** (gratuita para empezar). Basta con definir unas variables de entorno: la clave de API y **el proyecto** donde registrar (`langchain-academy`). Al ejecutar el agente, en <https://smith.langchain.com> → proyectos aparece la traza completa: la invocación del asistente (`ChatOpenAI`), el *prompt* (mensaje de sistema + entrada humana), las llamadas a herramienta con sus *payloads*, el paso por `tools_condition`, los nodos de herramientas (`add`, `multiply`, `divide`) y la respuesta final, con metadatos útiles como **tokens y latencia**. Es un complemento muy bueno de Studio.

💻 **Código** (en el `.env` de la raíz; no hace falta en el script)

```dotenv
LANGSMITH_API_KEY=lsv2_...           # tu clave de LangSmith
LANGSMITH_TRACING=true               # activa el trazado (solo con clave válida)
LANGSMITH_PROJECT=langchain-academy  # nombre del proyecto donde se registran las trazas
# Cuenta en la UE (España): LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com
```

⚠️ **Trampas del trazado**

- El vídeo menciona las variables antiguas (`LANGCHAIN_API_KEY`, `LANGCHAIN_TRACING_V2`, `LANGCHAIN_PROJECT`); el curso actual usa las **`LANGSMITH_*`**.
- Con `LANGSMITH_TRACING=true` y una clave vacía o inválida, verás errores de envío de trazas: ponla en `false` si no usas LangSmith.
- Si tu cuenta está en la UE y no defines `LANGSMITH_ENDPOINT`, la clave no autentica. Ver [`../../Configuracion-inicial-de-entornos.md`](../../Configuracion-inicial-de-entornos.md).

### 📌 Conceptos de la Lección 6

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **ReAct** | Arquitectura de agente: actuar → observar → razonar, en bucle | `builder.add_edge("tools", "assistant")` |
| **Mensaje de sistema** | Instrucciones generales antepuestas al historial | `[SystemMessage(...)] + state["messages"]` |
| **Llamada paralela** | El modelo pide varias herramientas a la vez | `bind_tools(tools, parallel_tool_calls=False)` |
| **`xray=True`** | Dibuja también el interior de subgrafos | `get_graph(xray=True)` |
| **Límite de recursión** 📘 | Freno del bucle (1000 pasos por defecto desde 1.0.6) | `invoke(..., {"recursion_limit": 25})` |
| **LangSmith (trazas)** | Registro paso a paso, con tokens y latencia | `LANGSMITH_TRACING`, `LANGSMITH_PROJECT` |

---

## Lección 7 · Agent with Memory

**Objetivo:** dar **memoria** al agente con un **checkpointer** y usar `thread_id` para conservar el estado entre invocaciones.

### 7.1 El problema: el estado es transitorio

🎓 **Teoría.** ReAct = **actuar** (llamar herramientas), **observar** (devolver la salida al LLM) y **razonar** (decidir la siguiente acción). Ahora lo extendemos con memoria. Se ejecuta el agente: «suma 3 y 4» → 7. Después, **otra invocación**: «multiplica eso por 2». El agente **no sabe qué es «eso»** y hace 2 × 2: **no conserva memoria del 7**, porque **el estado es transitorio para una única ejecución del grafo**; la segunda ejecución es independiente, con un estado nuevo.

💻 **Código** — `module-1/agent-memory.ipynb` (reutiliza el agente de la Lección 6, **sin** `parallel_tool_calls=False`, como en este notebook)

```python
"""Lección 7.1 · Sin memoria, cada invocación empieza de cero."""
# Reutiliza `builder` (agente de la Lección 6), compilado SIN checkpointer.
react_graph = builder.compile()

messages = react_graph.invoke({"messages": [HumanMessage(content="Suma 3 y 4.")]})
for m in messages["messages"]:
    m.pretty_print()

# Segunda invocación independiente: no sabe qué es «eso».
messages = react_graph.invoke({"messages": [HumanMessage(content="Multiplica eso por 2.")]})
for m in messages["messages"]:
    m.pretty_print()   # hace 2 × 2 = 4, no 7 × 2
```

### 7.2 Checkpointers y `MemorySaver`

🎓 **Teoría.** LangGraph usa **checkpointers** para **guardar el estado del grafo tras cada paso**, y eso da memoria. Uno de los más fáciles es **`MemorySaver`**, un almacén clave-valor **en memoria**: se importa y se compila el grafo con `checkpointer=memory`. Cada paso escribe un **checkpoint**: contiene el **estado**, pero también **el siguiente nodo a ejecutar, metadatos y un identificador de checkpoint** (`checkpoint_id`). Los checkpoints se asocian entre sí en un **hilo** (*thread*): una **colección de checkpoints**.

```
 paso 1 ──► checkpoint(estado, siguiente=node_2, id=…) ──► paso 2 ──► checkpoint(…) ──► …
 └──────────────── todos agrupados bajo un thread_id ───────────────────────────────────┘
```

💻 **Código**

```python
"""Lección 7.2 · Compilar el agente con un checkpointer."""
from langgraph.checkpoint.memory import MemorySaver

memory = MemorySaver()                                   # almacén en memoria
react_graph_memory = builder.compile(checkpointer=memory)
```

### 7.3 Usar el `thread_id`

🎓 **Teoría.** Se proporciona una configuración (`configurable`) con un **`thread_id`**. Al invocar con ese `thread_id`, todos los checkpoints se escriben bajo ese hilo común. En la **segunda** invocación se pasa **el mismo `thread_id`**: el agente recibe el estado de ese hilo (incluido el resultado previo), continúa donde lo dejó y entiende que «eso» es 7 → obtiene **14**. Se imprime el estado completo: lo anterior (sumar 3 y 4 = 7) más lo nuevo.

💻 **Código** (reutiliza `react_graph_memory`)

```python
"""Lección 7.3 · Memoria entre invocaciones con thread_id."""
# Especificar un hilo
config = {"configurable": {"thread_id": "1"}}

# Primera invocación
messages = react_graph_memory.invoke({"messages": [HumanMessage(content="Suma 3 y 4.")]}, config)
for m in messages["messages"]:
    m.pretty_print()

# Segunda invocación, MISMO thread_id: recuerda el 7
messages = react_graph_memory.invoke({"messages": [HumanMessage(content="Multiplica eso por 2.")]}, config)
for m in messages["messages"]:
    m.pretty_print()

# Un hilo distinto es otra conversación: no sabe nada del 7
otro = {"configurable": {"thread_id": "2"}}
react_graph_memory.invoke({"messages": [HumanMessage(content="Multiplica eso por 2.")]}, otro)
```

🔍 **Qué ha pasado.** El segundo `invoke` imprime **todo el historial** (los mensajes de la primera ejecución más los nuevos), porque el reductor `add_messages` **añade** a lo que el checkpointer recuperó. Cada `thread_id` es una conversación independiente.

### 7.4 Memoria en Studio

🖱️ **Pasos** (según el vídeo, `agent.py` de la carpeta `studio/` del módulo)

| # | Acción | Resultado |
|---|---|---|
| 1 | Abrir `agent.py`: el grafo se compila **sin** checkpointer | Studio lo sustituye por su propia persistencia (la API usa Postgres) |
| 2 | Abrir el grafo `agent` y escribir «multiply 2 and 3» en un hilo nuevo | El asistente genera la llamada (argumentos 2 y 3), el nodo `tools` devuelve 6 y el asistente responde en lenguaje natural |
| 3 | Consultar los pasos | Se ve cómo el lenguaje natural se convierte en una llamada estructurada |

📘 **Ampliación oficial (documentación de persistencia).**

- `MemorySaver` e **`InMemorySaver`** son **el mismo almacén en RAM** (en el entorno de este curso, `MemorySaver is InMemorySaver` es verdadero): se pierden todos los checkpoints al reiniciar el proceso.
- Para **producción** la documentación recomienda **`PostgresSaver`** (y `AsyncPostgresSaver` para asíncrono); para desarrollo local, **`SqliteSaver`**. Con Postgres, mantén los `thread_id` por debajo de 255 caracteres y llama a `setup()` para crear las tablas.
- Un checkpointer da «memoria a corto plazo, limitada al hilo»; la memoria **entre hilos** requiere el `Store` (Módulo 5).
- Los checkpoints se acumulan en conversaciones largas y pueden aumentar latencia y almacenamiento si no se podan (en el Módulo 2 se ve cómo recortar y resumir).

### 📌 Conceptos de la Lección 7

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **Estado transitorio** | Sin persistencia, cada `invoke` empieza con estado nuevo | — |
| **Checkpointer** | Guarda el estado tras cada paso | `builder.compile(checkpointer=memory)` |
| **`MemorySaver`** | Checkpointer en memoria (para aprender y probar) | `from langgraph.checkpoint.memory import MemorySaver` |
| **Checkpoint** | Instantánea: estado + siguiente nodo + metadatos + id | — |
| **Hilo (*thread*)** | Colección de checkpoints de una conversación | `{"configurable": {"thread_id": "1"}}` |
| **`get_state(config)`** | Lee la última instantánea de un hilo | `graph.get_state(config)` |

---

## Lección 8 · Introducción al despliegue (opcional)

**Objetivo:** ver el panorama del despliegue (se profundiza en el [Módulo 6](../06-Modulo-6-Despliegue/06-Modulo-6-Despliegue-ESTUDIO.md)).

### 8.1 Cuatro conceptos

🎓 **Teoría.** Lo construido en un notebook se puede llevar a producción. Cuatro piezas que conviene distinguir:

| Pieza | Qué es |
|---|---|
| **LangGraph** | La biblioteca de Python con la que se crean los agentes |
| **API de LangGraph** | Empaqueta tu código (el grafo) y añade una **cola de tareas** y **persistencia** |
| **Despliegue en la nube** | Alojar esa API (en el vídeo, «LangGraph Cloud»; hoy, **LangSmith Deployment**): se conecta con tu repositorio de GitHub; ofrece monitorización, trazas y documentación, y se accede por **URL** |
| **SDK de LangGraph** | Biblioteca de Python para interactuar **programáticamente** con grafos, locales o en la nube |

🎓 **Studio usa la API como backend**, así que ya la estabas usando sin saberlo; Studio puede funcionar con el servidor local o con un despliegue en la nube.

```
 tu código (grafo) ──► API de LangGraph (+ cola + persistencia) ──► Studio (IDE)
                                  │                          └──► SDK (langgraph_sdk) desde Python
                                  └─ local: langgraph dev  ·  nube: despliegue por GitHub (LangSmith)
```

### 8.2 Probar contra el servidor local

🎓 **Teoría.** Con Studio en marcha (`langgraph dev`) hay una URL de la API local. Con `langgraph_sdk.get_client(url=…)` se obtiene un cliente, se listan los **grafos servidos** (`assistants.search()`), se **crea un hilo** (el estado se gestiona en el servidor) y se ejecuta con **`runs.stream`** pasando el `thread_id` y el identificador del grafo (`"agent"`, el nombre en `langgraph.json`).

💻 **Código** — `module-1/deployment.ipynb` (usa `await`: en un script va dentro de `asyncio.run`)

```python
"""Lección 8.2 · Cliente del SDK contra el servidor local de ``langgraph dev``."""
import asyncio

from langchain_core.messages import HumanMessage
from langgraph_sdk import get_client

URL = "http://127.0.0.1:2024"   # servidor local de Studio


async def main() -> None:
    client = get_client(url=URL)

    # Lista de todos los grafos servidos
    assistants = await client.assistants.search()
    print([a["graph_id"] for a in assistants])

    # Un hilo para gestionar el estado de la ejecución (vive en el servidor)
    thread = await client.threads.create()

    entrada = {"messages": [HumanMessage(content="Multiplica 3 por 2.")]}
    async for chunk in client.runs.stream(
        thread["thread_id"],
        "agent",                 # identificador del grafo en langgraph.json
        input=entrada,
        stream_mode="values",    # emite el estado completo tras cada paso
    ):
        if chunk.data and chunk.event != "metadata":
            print(chunk.data["messages"][-1])


asyncio.run(main())
```

⚠️ El servidor **debe estar en marcha** (`langgraph dev` en la carpeta con el `langgraph.json`); si no, el cliente falla al conectar. En el ejemplo final, la demo `sdk` lo comprueba y se omite con un aviso. Además, si la ejecución falla en el servidor (p. ej. clave del modelo inválida), el flujo emite un evento `error` cuyo `data` **no** contiene `messages`: el fragmento del curso (`chunk.data['messages']`) daría `KeyError`; el ejemplo final lo controla con `if trozo.event == "error"`.

### 8.3 Probar contra un despliegue en la nube

🖱️ **Pasos** (según el vídeo, interfaz de LangSmith)

| # | Acción | Resultado |
|---|---|---|
| 1 | En LangSmith, pestaña **Deployments** → **New deployment** | Asistente de creación |
| 2 | Conectar el repositorio de GitHub y darle nombre | El despliegue empaqueta el código con la API |
| 3 | Esperar a que esté en ejecución | Se obtiene una **URL**, trazas recientes y monitorización |
| 4 | Abrir Studio desde el despliegue y probar «multiply 2 and 3» | Funciona igual que en local |
| 5 | Copiar la URL de la API | Se usa en el SDK |

💻 **Código** (solo cambia la URL; requiere `LANGSMITH_API_KEY` en el entorno)

```python
"""Lección 8.3 · El mismo cliente apuntando a un despliegue remoto."""
import asyncio

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langgraph_sdk import get_client

load_dotenv()   # LANGSMITH_API_KEY del .env

# Sustituye por la URL de TU despliegue (la del curso era de ejemplo y ya no te sirve)
URL = "https://tu-despliegue.default.us.langgraph.app"


async def main() -> None:
    client = get_client(url=URL)
    assistants = await client.assistants.search()
    agent = assistants[0]            # en el vídeo, el primero es el agente
    print(agent)

    thread = await client.threads.create()
    entrada = {"messages": [HumanMessage(content="Multiplica 3 por 2.")]}
    async for chunk in client.runs.stream(thread["thread_id"], "agent", input=entrada, stream_mode="values"):
        if chunk.data and chunk.event != "metadata":
            print(chunk.data["messages"][-1])


asyncio.run(main())
```

⚠️ **Trampas del despliegue**

- La URL del notebook original es **de ejemplo**: no funcionará para ti. Despliega tu propio repositorio.
- **Desplegar en la nube requiere plan de pago de LangSmith** (se trata en el Módulo 6; verifica los requisitos actuales en tu cuenta).
- El notebook original mezcla `await` a nivel superior (válido en Jupyter, **no** en un script): por eso aquí va dentro de `asyncio.run`.

### 📌 Conceptos de la Lección 8

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| **API de LangGraph** | Servidor que empaqueta el grafo con cola de tareas y persistencia | `langgraph dev` |
| **SDK de LangGraph** | Cliente programático de la API (local o nube) | `from langgraph_sdk import get_client` |
| **`assistants.search()`** | Lista los grafos servidos | `await client.assistants.search()` |
| **Hilo en el servidor** | Estado gestionado por la API | `await client.threads.create()` |
| **`runs.stream`** | Ejecuta un grafo en un hilo y emite resultados | `client.runs.stream(thread_id, "agent", input=…, stream_mode="values")` |
| **Despliegue en la nube** | Alojar la API conectando GitHub (LangSmith Deployment) | Módulo 6 |

---

## Resumen del Módulo 1

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Definir el estado | `class State(TypedDict): campo: str` |
| Estado de mensajes (con reductor) | `from langgraph.graph import MessagesState` |
| Añadir un nodo | `builder.add_node("nombre", función)` |
| Arista normal | `builder.add_edge(START, "nodo")` · `builder.add_edge("nodo", END)` |
| Arista condicional | `builder.add_conditional_edges("nodo", función_que_devuelve_nombre)` |
| Compilar | `graph = builder.compile()` |
| Ejecutar y ver el resultado | `graph.invoke({"clave": valor})` |
| Ver el diagrama (script) | `print(graph.get_graph().draw_mermaid())` |
| Dar herramientas al modelo | `llm.bind_tools([f1, f2])` |
| Ejecutar las herramientas pedidas | `builder.add_node("tools", ToolNode([f1, f2]))` |
| Ir a herramientas o terminar | `builder.add_conditional_edges("llm", tools_condition)` |
| Convertir el router en agente | `builder.add_edge("tools", "assistant")` |
| Dar memoria al grafo | `builder.compile(checkpointer=MemorySaver())` + `{"configurable": {"thread_id": "1"}}` |
| Probar en Studio | `langgraph dev` (donde esté `langgraph.json`) |
| Llamar a un servidor desde Python | `get_client(url=…)` + `client.runs.stream(…)` |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| Una actualización borra lo anterior | Sin reductor, el valor se **sobrescribe**; usa `Annotated[..., add_messages]` o `MessagesState` |
| La arista condicional falla al ejecutar | Devuelve un nombre de nodo inexistente; revisa los nombres de `add_node` |
| La «cadena» no ejecuta la herramienta | Solo genera la `tool_call`; falta el `ToolNode` (router) |
| El router termina tras la herramienta | Falta `tools → assistant` (agente ReAct) |
| El agente «no recuerda» | Falta `checkpointer` al compilar o cambia el `thread_id` |
| `display(Image(...draw_mermaid_png()))` falla en un script | Solo luce en Jupyter y necesita red; usa `print(graph.get_graph().draw_mermaid())` |
| `SyntaxError` con `await` en un script | `await` a nivel superior solo vale en Jupyter; usa `asyncio.run(main())` |
| Studio no encuentra grafos | `langgraph dev` se lanzó fuera de la carpeta del `langgraph.json` |
| Errores de trazas al ejecutar | `LANGSMITH_TRACING=true` con clave vacía; ponla en `false` o añade la clave |
| El agente cae en bucle infinito | Pon un límite: `invoke(..., {"recursion_limit": N})` (`GraphRecursionError` al superarlo) |
| `parallel_tool_calls` da error con otro proveedor | Es un parámetro de OpenAI; quítalo si cambias de modelo |

### ✅ Lista de comprobación

- [ ] Vídeos «Course Overview» y «Getting Set Up» vistos en la plataforma (no tienen transcripción)
- [ ] Notebook/script del módulo 0 (`basics`) ejecutado: modelo de chat, mensajes, Tavily (ver la [Bienvenida](../00-Bienvenida-y-preparacion.md))
- [ ] L1 Motivación · L2 Simple Graph ejecutado varias veces (rama aleatoria)
- [ ] L3 Studio levantado con `langgraph dev` y probado el grafo simple
- [ ] L4 Chain · L5 Router (con herramienta y sin ella) · L6 Agent (tres llamadas encadenadas)
- [ ] L6 Traza vista en LangSmith (opcional, con clave)
- [ ] L7 Agent with Memory: el «eso» se resuelve con el mismo `thread_id`
- [ ] L8 Despliegue (opcional) · Encuesta del módulo
- [ ] Ejemplo final ejecutado (`simple`, `mermaid`, `agente`, `memoria`) y modificado a tu gusto

---

## Ejemplo final integrador del Módulo 1

Un único programa, **Asistente de presupuestos con LangGraph**, que reúne todo lo explicado en este documento. Está guardado también como archivo ejecutable: `01-Modulo-1-Ejemplo-Final.py` (misma carpeta).

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| Cabecera y bloque *Uso* | 1 | Cadena frente a agente; hoja de ruta |
| `State`, `node_1/2/3`, `decide_mood`, `construir_grafo_simple()` | 2 | Estado, nodos, aristas normal y condicional, `compile()`, `invoke()` |
| `graph_simple`, `graph_router`, `graph_agent` (nivel de módulo) | 3 | Variables listas para `langgraph.json` / Studio |
| `demo_cadena()` y `construir_cadena()` | 4 | Mensajes con nombre, `bind_tools`, `tool_calls`, `add_messages`, `MessagesState` |
| `demo_router()` y `construir_router()` | 5 | `ToolNode` + `tools_condition` |
| `demo_agente()` y `construir_agente()` | 6 | Arista `tools → assistant` (ReAct), mensaje de sistema, `parallel_tool_calls` |
| `demo_memoria()` | 7 | `MemorySaver`, `thread_id`, `get_state` |
| `demo_sdk()` | 8 | `get_client`, `assistants.search`, `threads.create`, `runs.stream` |
| `demo_mermaid()` | 2 / 6 | Diagramas en texto |

### Código completo

```python
"""
EJEMPLO FINAL DEL MÓDULO 1 · Asistente de presupuestos con LangGraph
=====================================================================

Un único programa que reúne TODO lo explicado en el Módulo 1 de «Introduction to
LangGraph - Python». El hilo conductor es un pequeño asistente que ayuda a calcular
presupuestos con tres herramientas aritméticas (``add``, ``multiply``, ``divide``):

    Lección 1 · Motivación ........ cadena (flujo fijo) frente a agente (flujo que decide el LLM).
    Lección 2 · Simple Graph ...... ``StateGraph``, estado ``TypedDict``, nodos, aristas
                                    normales y condicionales, ``compile()`` e ``invoke()``.
    Lección 3 · Studio ............ las variables ``graph_*`` quedan a nivel de módulo para
                                    poder servirlas con ``langgraph dev`` (ver la guía).
    Lección 4 · Chain ............. mensajes, ``bind_tools``, ``MessagesState`` y el reductor
                                    ``add_messages``.
    Lección 5 · Router ............ ``ToolNode`` + ``tools_condition``: responder o llamar a
                                    una herramienta y terminar.
    Lección 6 · Agent (ReAct) ..... la arista ``tools -> assistant`` cierra el bucle
                                    actuar → observar → razonar.
    Lección 7 · Agent with Memory . ``MemorySaver`` + ``thread_id``: memoria entre invocaciones.
    Lección 8 · Despliegue ........ cliente ``langgraph_sdk`` contra un servidor local/remoto
                                    (opcional: solo si hay un ``langgraph dev`` en marcha).

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY`` para las demos con modelo.
  Las demos ``simple`` y ``mermaid`` NO necesitan clave.
* Paquetes: langgraph, langgraph-prebuilt, langchain, langchain-openai, python-dotenv y,
  solo para la demo ``sdk``, langgraph-sdk.
* Opcional: ``LANGSMITH_API_KEY`` + ``LANGSMITH_TRACING=true`` para ver las trazas.

Uso
---
    python 01-Modulo-1-Ejemplo-Final.py                 # todas las demos baratas (sin sdk)
    python 01-Modulo-1-Ejemplo-Final.py simple          # grafo simple (sin clave)
    python 01-Modulo-1-Ejemplo-Final.py mermaid         # imprime los diagramas (sin clave)
    python 01-Modulo-1-Ejemplo-Final.py cadena router   # varias demos seguidas
    python 01-Modulo-1-Ejemplo-Final.py agente memoria  # agente ReAct y memoria
    python 01-Modulo-1-Ejemplo-Final.py sdk [URL]       # cliente del SDK (opcional)
"""

import asyncio
import os
import random
import sys
from typing import Literal

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import AIMessage, AnyMessage, HumanMessage, SystemMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from typing_extensions import TypedDict

load_dotenv()  # Busca el .env hacia arriba desde esta carpeta (OPENAI_API_KEY, LANGSMITH_*…)

# En Windows la consola puede no admitir ciertos símbolos: forzamos UTF-8.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# -----------------------------------------------------------------------------
# MODELO (se cambia en UNA sola línea)
# -----------------------------------------------------------------------------
# Por defecto, el del curso: OpenAI gpt-4o.
# Alternativa con DeepSeek (requiere ``pip install langchain-deepseek`` y DEEPSEEK_API_KEY):
#     MODELO = "deepseek:deepseek-chat"
# Límites: con DeepSeek, ``parallel_tool_calls`` (propio de OpenAI) puede no aceptarse y
# la salida estructurada / ``tool_choice`` puede comportarse de otro modo. No está probado.
MODELO = "openai:gpt-4o"

# Mensaje de sistema del agente (en el curso estaba en inglés).
INSTRUCCIONES = (
    "Eres un asistente útil encargado de hacer cálculos aritméticos para presupuestos. "
    "Usa siempre las herramientas disponibles y responde en español de España."
)


def obtener_modelo():
    """Crea el modelo de chat definido en ``MODELO``.

    Returns:
        Un modelo de chat de LangChain (interfaz común: ``invoke``, ``stream``, ``bind_tools``).
    """
    return init_chat_model(MODELO, temperature=0)


def hay_clave() -> bool:
    """Indica si existe la clave del proveedor del modelo configurado.

    Returns:
        ``True`` si la variable de entorno del proveedor está definida y no está vacía.
    """
    proveedor = MODELO.split(":")[0].upper()
    return bool(os.getenv(f"{proveedor}_API_KEY"))


# =============================================================================
# 1. HERRAMIENTAS (Lecciones 4-6): funciones normales con tipos y docstring
# =============================================================================
# El modelo lee el nombre, los tipos y el docstring para decidir cuándo y cómo
# llamarlas. Los nombres se dejan en inglés porque son identificadores técnicos.
def multiply(a: int, b: int) -> int:
    """Multiplica a por b.

    Args:
        a: primer entero.
        b: segundo entero.

    Returns:
        El producto de a y b.
    """
    return a * b


def add(a: int, b: int) -> int:
    """Suma a y b.

    Args:
        a: primer entero.
        b: segundo entero.

    Returns:
        La suma de a y b.
    """
    return a + b


def divide(a: int, b: int) -> float:
    """Divide a entre b.

    Args:
        a: dividendo.
        b: divisor (no puede ser 0).

    Returns:
        El cociente de a entre b.

    Raises:
        ZeroDivisionError: si b es 0 (el ``ToolNode`` lo convierte en un mensaje de error).
    """
    return a / b


TOOLS = [add, multiply, divide]


# =============================================================================
# 2. LECCIÓN 2 · GRAFO SIMPLE: estado, nodos, arista condicional
# =============================================================================
class State(TypedDict):
    """Estado del grafo simple: una única cadena que cada nodo va ampliando."""

    graph_state: str


def node_1(state: State) -> dict:
    """Primer nodo: añade «soy» a la frase (sobrescribe el valor de la clave).

    Args:
        state: estado actual del grafo.

    Returns:
        Actualización parcial del estado.
    """
    print("---Nodo 1---")
    return {"graph_state": state["graph_state"] + " soy"}


def node_2(state: State) -> dict:
    """Segundo nodo (rama «feliz»).

    Args:
        state: estado actual del grafo.

    Returns:
        Actualización parcial del estado.
    """
    print("---Nodo 2---")
    return {"graph_state": state["graph_state"] + " feliz."}


def node_3(state: State) -> dict:
    """Tercer nodo (rama «triste»).

    Args:
        state: estado actual del grafo.

    Returns:
        Actualización parcial del estado.
    """
    print("---Nodo 3---")
    return {"graph_state": state["graph_state"] + " triste."}


def decide_mood(state: State) -> Literal["node_2", "node_3"]:
    """Arista condicional: elige el siguiente nodo (aquí, al azar al 50 %).

    En un caso real se leería el estado para decidir; aquí solo se ilustra que una
    arista condicional es una simple función que devuelve el NOMBRE del siguiente nodo.

    Args:
        state: estado actual del grafo (no se usa en este ejemplo de juguete).

    Returns:
        ``"node_2"`` o ``"node_3"``.
    """
    return "node_2" if random.random() < 0.5 else "node_3"


def construir_grafo_simple():
    """Construye y compila el grafo de tres nodos con una arista condicional.

    Returns:
        El grafo compilado (un *runnable*: ``invoke``, ``stream``…).
    """
    builder = StateGraph(State)
    builder.add_node("node_1", node_1)
    builder.add_node("node_2", node_2)
    builder.add_node("node_3", node_3)
    builder.add_edge(START, "node_1")                  # arista normal
    builder.add_conditional_edges("node_1", decide_mood)  # arista condicional
    builder.add_edge("node_2", END)
    builder.add_edge("node_3", END)
    return builder.compile()                           # comprueba la estructura


# =============================================================================
# 3. LECCIONES 4-7 · CADENA, ROUTER, AGENTE ReAct y MEMORIA
# =============================================================================
def construir_nodo_llm(llm_con_herramientas, con_sistema: bool):
    """Crea el nodo que invoca al modelo con las herramientas enlazadas.

    Args:
        llm_con_herramientas: modelo devuelto por ``llm.bind_tools(...)``.
        con_sistema: si es ``True`` antepone el mensaje de sistema (agente, Lección 6).

    Returns:
        Función-nodo que recibe el estado y devuelve ``{"messages": [respuesta]}``.
    """

    def nodo(state: MessagesState) -> dict:
        mensajes = state["messages"]
        if con_sistema:
            mensajes = [SystemMessage(content=INSTRUCCIONES)] + mensajes
        # El reductor ``add_messages`` AÑADE la respuesta a la lista (no la sobrescribe).
        return {"messages": [llm_con_herramientas.invoke(mensajes)]}

    return nodo


def construir_cadena(llm):
    """Lección 4 · Cadena: START → LLM con herramientas → END (flujo fijo).

    Args:
        llm: modelo de chat.

    Returns:
        Grafo compilado. Si el modelo decide usar una herramienta, el resultado es un
        ``AIMessage`` con ``tool_calls`` (la herramienta NO se ejecuta aquí).
    """
    llm_con_herramientas = llm.bind_tools([multiply])
    builder = StateGraph(MessagesState)
    builder.add_node("tool_calling_llm", construir_nodo_llm(llm_con_herramientas, False))
    builder.add_edge(START, "tool_calling_llm")
    builder.add_edge("tool_calling_llm", END)
    return builder.compile()


def construir_router(llm):
    """Lección 5 · Router: el LLM decide entre responder y llamar a una herramienta.

    Args:
        llm: modelo de chat.

    Returns:
        Grafo compilado: ``tools_condition`` envía a ``tools`` si hay ``tool_calls`` y a
        ``END`` si no; tras ejecutar la herramienta el grafo TERMINA (no hay bucle).
    """
    llm_con_herramientas = llm.bind_tools([multiply])
    builder = StateGraph(MessagesState)
    builder.add_node("tool_calling_llm", construir_nodo_llm(llm_con_herramientas, False))
    builder.add_node("tools", ToolNode([multiply]))
    builder.add_edge(START, "tool_calling_llm")
    builder.add_conditional_edges("tool_calling_llm", tools_condition)
    builder.add_edge("tools", END)
    return builder.compile()


def construir_agente(llm, checkpointer=None):
    """Lecciones 6 y 7 · Agente ReAct (con memoria opcional).

    La ÚNICA diferencia con el router es la arista ``tools -> assistant``, que devuelve
    la salida de la herramienta al modelo: actuar → observar → razonar, en bucle.

    Args:
        llm: modelo de chat.
        checkpointer: guardián de estado (p. ej. ``MemorySaver()``). Con él, el estado se
            guarda tras cada paso y se recupera con el mismo ``thread_id``.

    Returns:
        Grafo compilado.
    """
    # En el notebook de la Lección 6 se desactiva la llamada paralela a herramientas
    # porque los cálculos son secuenciales (parámetro propio de OpenAI).
    llm_con_herramientas = llm.bind_tools(TOOLS, parallel_tool_calls=False)
    builder = StateGraph(MessagesState)
    builder.add_node("assistant", construir_nodo_llm(llm_con_herramientas, True))
    builder.add_node("tools", ToolNode(TOOLS))
    builder.add_edge(START, "assistant")
    builder.add_conditional_edges("assistant", tools_condition)
    builder.add_edge("tools", "assistant")  # ← el bucle ReAct
    return builder.compile(checkpointer=checkpointer)


# -----------------------------------------------------------------------------
# Variables a nivel de módulo para Studio (Lección 3): ``langgraph dev`` las importa.
# Studio aporta su propia persistencia, así que NO se pasa checkpointer aquí.
# Solo se crean si hay clave: así importar este archivo nunca falla.
# -----------------------------------------------------------------------------
graph_simple = construir_grafo_simple()
if hay_clave():
    graph_router = construir_router(obtener_modelo())
    graph_agent = construir_agente(obtener_modelo())


def mostrar(mensajes: list[AnyMessage]) -> None:
    """Imprime una lista de mensajes con el formato legible de LangChain.

    Args:
        mensajes: mensajes del estado del grafo.
    """
    for m in mensajes:
        m.pretty_print()


# =============================================================================
# 4. DEMOS (una por función; se eligen por línea de comandos)
# =============================================================================
def demo_simple() -> None:
    """Lección 2: ejecuta el grafo simple varias veces (la rama cambia al azar)."""
    print("\n===== Lección 2 · Grafo simple (sin modelo) =====")
    grafo = construir_grafo_simple()
    for _ in range(3):
        print(grafo.invoke({"graph_state": "Hola, esto es Manuel;"}))


def demo_mermaid() -> None:
    """Lección 2/6: imprime los diagramas en formato Mermaid (texto, sin red).

    En Jupyter el curso usa ``display(Image(grafo.get_graph().draw_mermaid_png()))``;
    ese método descarga la imagen de un servicio web, por eso aquí se imprime el texto,
    que puedes pegar en https://mermaid.live.
    """
    print("\n===== Diagramas Mermaid =====")
    print("--- grafo simple ---")
    print(construir_grafo_simple().get_graph().draw_mermaid())
    if hay_clave():
        print("--- agente ReAct (xray) ---")
        print(construir_agente(obtener_modelo()).get_graph(xray=True).draw_mermaid())
    else:
        print("(Falta la clave del modelo: se omite el diagrama del agente.)")


def demo_cadena() -> None:
    """Lección 4: mensajes, ``bind_tools``, ``add_messages`` y la cadena con herramientas."""
    print("\n===== Lección 4 · Cadena =====")
    llm = obtener_modelo()

    # 4.1 Mensajes con nombre (la IA y el humano) → el modelo devuelve un AIMessage.
    mensajes = [
        AIMessage(content="¿Así que estabas investigando mamíferos marinos?", name="Modelo"),
        HumanMessage(content="Sí, exacto.", name="Manuel"),
        AIMessage(content="Genial, ¿sobre qué quieres aprender?", name="Modelo"),
        HumanMessage(content="Quiero saber cuál es el mejor sitio de España para ver orcas.", name="Manuel"),
    ]
    resultado = llm.invoke(mensajes)
    print(type(resultado).__name__, "→", resultado.content[:200])
    print("Metadatos:", resultado.response_metadata.get("token_usage"))

    # 4.2 Con herramientas enlazadas, el modelo devuelve una LLAMADA (tool_call), no texto.
    llamada = llm.bind_tools([multiply]).invoke([HumanMessage(content="¿Cuánto es 2 multiplicado por 3?")])
    print("tool_calls:", llamada.tool_calls)

    # 4.3 El reductor add_messages AÑADE mensajes a una lista (no la sobrescribe).
    inicial = [AIMessage(content="¡Hola! ¿En qué puedo ayudarte?", name="Modelo"),
               HumanMessage(content="Busco información sobre biología marina.", name="Manuel")]
    nuevo = AIMessage(content="Claro. ¿Qué te interesa en concreto?", name="Modelo")
    print("add_messages →", [m.content for m in add_messages(inicial, nuevo)])

    # 4.4 La cadena como grafo: dos entradas, una sin y otra con llamada a herramienta.
    cadena = construir_cadena(llm)
    for texto in ("¡Hola!", "Multiplica 2 y 3"):
        print(f"\n> Entrada: {texto}")
        mostrar(cadena.invoke({"messages": HumanMessage(content=texto)})["messages"])


def demo_router() -> None:
    """Lección 5: el router ejecuta la herramienta o responde directamente."""
    print("\n===== Lección 5 · Router =====")
    router = construir_router(obtener_modelo())
    for texto in ("Hola, ¿qué tal?", "Hola, ¿cuánto es 2 multiplicado por 2?"):
        print(f"\n> Entrada: {texto}")
        mostrar(router.invoke({"messages": [HumanMessage(content=texto)]})["messages"])


def demo_agente() -> None:
    """Lección 6: el agente ReAct encadena varias herramientas en bucle."""
    print("\n===== Lección 6 · Agente ReAct =====")
    agente = construir_agente(obtener_modelo())
    pregunta = "Suma 3 y 4. Multiplica el resultado por 2. Divide el resultado entre 5."
    print(f"> Entrada: {pregunta}")
    mostrar(agente.invoke({"messages": [HumanMessage(content=pregunta)]})["messages"])

    # Sin memoria, una segunda invocación NO recuerda la primera (el estado es transitorio).
    print("\n> Segunda invocación, sin memoria:")
    mostrar(agente.invoke({"messages": [HumanMessage(content="Multiplica eso por 2.")]})["messages"])


def demo_memoria() -> None:
    """Lección 7: con ``MemorySaver`` y el mismo ``thread_id`` el agente recuerda."""
    print("\n===== Lección 7 · Agente con memoria =====")
    agente = construir_agente(obtener_modelo(), checkpointer=MemorySaver())
    hilo_1 = {"configurable": {"thread_id": "1"}}

    mostrar(agente.invoke({"messages": [HumanMessage(content="Suma 3 y 4.")]}, hilo_1)["messages"])
    print("\n> Mismo hilo: «eso» se refiere al 7 anterior")
    mostrar(agente.invoke({"messages": [HumanMessage(content="Multiplica eso por 2.")]}, hilo_1)["messages"])

    # Otro thread_id = otra conversación independiente (no sabe nada del 7).
    print("\n> Hilo distinto: no hay memoria compartida")
    hilo_2 = {"configurable": {"thread_id": "2"}}
    mostrar(agente.invoke({"messages": [HumanMessage(content="Multiplica eso por 2.")]}, hilo_2)["messages"])

    # El checkpointer guarda una instantánea por paso: se puede inspeccionar el hilo.
    instantanea = agente.get_state(hilo_1)
    print(f"\nHilo 1 → mensajes guardados: {len(instantanea.values['messages'])}; "
          f"siguiente nodo: {instantanea.next or 'ninguno (terminó)'}")


async def demo_sdk(url: str = "http://127.0.0.1:2024") -> None:
    """Lección 8 (opcional): usa el SDK de LangGraph contra un servidor ya en marcha.

    Primero lanza ``langgraph dev`` en una carpeta con ``langgraph.json`` (ver la guía).
    Para un despliegue en la nube pasa su URL y define ``LANGSMITH_API_KEY``.

    Args:
        url: URL base de la API de LangGraph (por defecto, el servidor local de Studio).
    """
    print("\n===== Lección 8 · SDK de LangGraph =====")
    try:
        from langgraph_sdk import get_client
    except ImportError:
        print("Se omite: falta el paquete langgraph-sdk (pip install langgraph-sdk).")
        return

    client = get_client(url=url)
    try:
        asistentes = await client.assistants.search()
    except Exception as error:  # servidor apagado, URL errónea, clave inválida…
        print(f"Se omite: no hay servidor en {url} ({type(error).__name__}). "
              "Lanza antes «langgraph dev» o pasa la URL de tu despliegue.")
        return

    print("Grafos servidos:", [a["graph_id"] for a in asistentes])
    hilo = await client.threads.create()  # el servidor guarda el estado del hilo
    entrada = {"messages": [HumanMessage(content="Multiplica 3 por 2.")]}
    async for trozo in client.runs.stream(hilo["thread_id"], "agent", input=entrada, stream_mode="values"):
        if trozo.event == "error":  # p. ej. clave del modelo inválida en el servidor
            print(f"El servidor devolvió un error: {trozo.data}")
            break
        if trozo.event == "values" and trozo.data.get("messages"):
            print(trozo.data["messages"][-1])


# =============================================================================
# 5. PUNTO DE ENTRADA
# =============================================================================
DEMOS_CON_MODELO = {"cadena": demo_cadena, "router": demo_router, "agente": demo_agente, "memoria": demo_memoria}
DEMOS_SIN_MODELO = {"simple": demo_simple, "mermaid": demo_mermaid}


def main(argumentos: list[str]) -> None:
    """Ejecuta las demos pedidas (o todas las baratas si no se indica ninguna).

    Args:
        argumentos: nombres de demo: simple, mermaid, cadena, router, agente, memoria, sdk [URL].
    """
    todas = {**DEMOS_SIN_MODELO, **DEMOS_CON_MODELO}
    pedidas = [a for a in argumentos if a in todas or a == "sdk"] or list(todas)
    desconocidas = [a for a in argumentos if a not in todas and a != "sdk" and not a.startswith("http")]
    if desconocidas:
        print(f"Demos desconocidas: {desconocidas}. Disponibles: {list(todas) + ['sdk']}")

    for nombre in pedidas:
        if nombre == "sdk":
            url = next((a for a in argumentos if a.startswith("http")), "http://127.0.0.1:2024")
            asyncio.run(demo_sdk(url))
        elif nombre in DEMOS_CON_MODELO and not hay_clave():
            print(f"\nSe omite «{nombre}»: falta la clave del proveedor de {MODELO} en el .env.")
        else:
            todas[nombre]()


if __name__ == "__main__":
    main(sys.argv[1:])
```

### Cómo ejecutarlo

```bash
cd "4- Introduction to LangGraph - Python/01-Modulo-1-Introduccion"
python 01-Modulo-1-Ejemplo-Final.py simple            # sin clave: grafo simple
python 01-Modulo-1-Ejemplo-Final.py mermaid           # diagramas en texto
python 01-Modulo-1-Ejemplo-Final.py cadena router     # con OPENAI_API_KEY
python 01-Modulo-1-Ejemplo-Final.py agente memoria    # agente ReAct y memoria
python 01-Modulo-1-Ejemplo-Final.py                   # todas las demos (menos sdk)
python 01-Modulo-1-Ejemplo-Final.py sdk http://127.0.0.1:2024   # opcional, con un servidor en marcha
```

🔍 **Qué verás:** `simple` imprime los nodos por los que pasa y la frase final (rama aleatoria). `cadena` muestra una llamada a herramienta **sin ejecutar**; `router` ejecuta la herramienta y **termina**; `agente` encadena **add → multiply → divide** y responde (≈ 2,8); `memoria` demuestra que «eso» se resuelve con el mismo `thread_id` y no con otro.

⚠️ Los modelos pueden variar entre ejecuciones (el propio curso lo avisa). Para usar DeepSeek, cambia la constante `MODELO` (ver la cabecera del archivo) y quita `parallel_tool_calls=False` si tu proveedor lo rechaza; **no está probado**.

---

## Fuentes

**Del curso**
- Transcripciones oficiales, notebooks y carpeta `studio/` de `langchain-ai/langchain-academy` (`module-1/`), recogidos en `_archivo/transcripciones-originales/01-Modulo-1-Introduccion.md`.
- Página del curso: <https://academy.langchain.com/courses/take/intro-to-langgraph>.

**Documentación oficial consultada para los apartados 📘**
- Visión general de LangGraph: <https://docs.langchain.com/oss/python/langgraph/overview>
- Graph API (estado, reductores, aristas, `recursion_limit`, compilación): <https://docs.langchain.com/oss/python/langgraph/graph-api>
- Persistencia (checkpointers, hilos, Postgres/SQLite): <https://docs.langchain.com/oss/python/langgraph/persistence>
- Migración a LangGraph v1 (`create_react_agent` → `create_agent`): <https://docs.langchain.com/oss/python/migrate/langgraph-v1>
- LangSmith Studio: <https://docs.langchain.com/langsmith/studio>
- Estructura de la aplicación y `langgraph.json`: <https://docs.langchain.com/langsmith/application-structure>

**Siguiente:** [Módulo 2 · Estado y memoria](../02-Modulo-2-Estado-y-Memoria/02-Modulo-2-Estado-y-Memoria-ESTUDIO.md).
